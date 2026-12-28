"""Install only recognised hooks at a destination resolved and probed by Git."""
# beadloom:component=cli-commands

from __future__ import annotations

import os
import secrets
import stat
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from beadloom.services.commands.hook_templates import (
    HOOK_ENCODING,
    HOOK_TEMPLATE_PRE_PUSH,
    pre_commit_hook_body,
)


class HookError(RuntimeError):
    """The selected installation cannot be verified safely."""


def _git(root: Path, *args: str) -> str:
    # Do not let a parent Git invocation redirect this project to its own checkout.
    redirects = {"GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"}
    result = subprocess.run(  # noqa: S603 - fixed Git subcommands and disposable probe data
        ["git", *args],  # noqa: S607 - use the operator's Git
        cwd=root,
        env={k: v for k, v in os.environ.items() if k not in redirects},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=10,
        check=True,
    )
    return os.fsdecode(result.stdout).rstrip("\n")


def hook_directory(root: Path) -> Path:
    """Recognise ordinary and linked worktrees without redirecting core.hooksPath."""
    if (root / ".git").is_symlink() or not (root / ".git").exists():
        raise HookError("unavailable — no git repository at the project root")
    if _git(root, "rev-parse", "--show-toplevel") != str(root):
        raise HookError("unavailable — expected the git repository root")
    # A config-defined hook might run alongside the file we are probing.
    # Ask for key names only. Exit 1 means no matching setting exists.
    try:
        _git(root, "config", "--name-only", "--get-regexp", r"^hook\.")
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 1:
            raise
    else:
        raise HookError("unavailable — configured hook commands left untouched")
    common = Path(_git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    selected = Path(_git(root, "rev-parse", "--path-format=absolute", "--git-path", "hooks"))
    if selected != common / "hooks":
        raise HookError(f"unavailable — custom core.hooksPath at {selected} left untouched")
    if selected.is_symlink() or not selected.is_dir():
        raise HookError(f"unavailable — missing or linked hooks directory at {selected}")
    if (root / ".git").is_file():
        entries = _git(root, "worktree", "list", "--porcelain", "-z").split("\x00")
        if f"worktree {root}" not in entries:
            raise HookError("unavailable — worktree is not registered")
    return selected


def check_ownership(path: Path) -> None:
    """An edited or foreign hook retains its bytes, even on --remove."""
    if path.is_symlink():
        raise HookError(f"conflict — symbolic link at {path}")
    if not path.exists():
        return
    templates = (
        (HOOK_TEMPLATE_PRE_PUSH,)
        if path.name == "pre-push"
        else tuple(pre_commit_hook_body(blocking=b) for b in (False, True))
    )
    known = tuple(body.encode(HOOK_ENCODING) for body in templates)
    info = path.stat()
    if (
        not path.is_file()
        or info.st_nlink != 1
        or info.st_size > max(map(len, known))
        or path.read_bytes() not in known
    ):
        raise HookError(f"conflict — unrecognised hook at {path}")


def _unchanged(path: Path, expected: os.stat_result, body: bytes, *, links: int = 1) -> bool:
    """Do not verify or undo another writer's replacement, edit or chmod."""
    try:
        current = path.lstat()
        return (
            os.path.samestat(current, expected)
            and current.st_mode == expected.st_mode
            and current.st_mtime_ns == expected.st_mtime_ns
            and current.st_nlink == links
            and current.st_size == len(body)
            and path.read_bytes() == body
        )
    except FileNotFoundError:
        return False


def _probe(root: Path, path: Path, installed: os.stat_result, body: bytes) -> None:
    if hook_directory(root) != path.parent or not _unchanged(path, installed, body):
        raise HookError(f"conflict — hook location or content changed at {path}")
    token = secrets.token_hex(16)
    reply = _git(root, "hook", "run", path.name, "--", "beadloom-install-probe", path.name, token)
    if reply != f"{path.name} {token}" or not _unchanged(path, installed, body):
        raise HookError(f"unavailable — git hook run probe failed for {path}")


def install(root: Path, path: Path, template: str) -> None:
    """Probe the real Git destination and roll back a failed installation."""
    check_ownership(path)
    body = template.encode(HOOK_ENCODING)
    before = path.lstat() if path.exists() else None
    original = path.read_bytes() if before else b""
    if before and original == body and before.st_mode & 0o111 == 0o111:
        _probe(root, path, before, body)
        return

    # Prepare a complete executable beside the destination. Keep the old
    # inode in a private directory until Git has acknowledged this hook.
    with TemporaryDirectory(dir=path.parent, prefix=".beadloom-") as directory:
        candidate = Path(directory) / "candidate"
        previous = Path(directory) / "previous"
        candidate.write_bytes(body)
        mode = stat.S_IMODE(before.st_mode if before else candidate.stat().st_mode)
        candidate.chmod(mode | 0o111)
        installed = candidate.stat()
        if before:
            check_ownership(path)
            os.link(path, previous, follow_symlinks=False)
            if not _unchanged(path, before, original, links=2):
                raise HookError(f"conflict — hook changed at {path}")
            candidate.replace(path)
        else:
            # Exclusive creation: never replace a file that appeared meanwhile.
            path.hardlink_to(candidate)
            candidate.unlink()
        verified = False
        try:
            _probe(root, path, installed, body)
            verified = True
        finally:
            if not verified and _unchanged(path, installed, body):
                if before:
                    previous.replace(path)
                else:
                    path.unlink()
