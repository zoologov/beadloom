"""Materialise explicit Git blobs and seal a stopped worker's proposed bytes."""
# beadloom:domain=infrastructure
# beadloom:component=work-host

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import unicodedata
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath

# Bound the amount of untrusted content held by one in-memory proposal.
_BYTES = 64 * 1024 * 1024
_FILES = 4096


class TreeError(ValueError):
    """A proposal cannot be read safely or is outside the authorised manifest."""


@dataclass(frozen=True)
class File:
    name: str
    mode: int
    content: bytes


@dataclass(frozen=True)
class Tree:
    revision: str
    files: tuple[File, ...]
    changes: tuple[str, ...]

    @property
    def digest(self) -> str:
        rows = [(f.name, f.mode, hashlib.sha256(f.content).hexdigest()) for f in self.files]
        body = json.dumps([self.revision, rows, self.changes], separators=(",", ":"))
        return "sha256:" + hashlib.sha256(body.encode()).hexdigest()


def validate_paths(names: tuple[str, ...]) -> None:
    if len(names) > _FILES:
        raise TreeError("too_many_paths")
    seen = set()
    for name in names:
        folded = unicodedata.normalize("NFC", name).casefold()
        if (
            not name.isprintable()
            or "\\" in name
            or PureWindowsPath(name).drive
            or any(
                part in {"", ".", "..", ".git", ".beads", ".beadloom"}
                for part in folded.split("/")
            )
            or folded in seen
        ):
            raise TreeError("unsafe_path")
        seen.add(folded)


def _git(root: Path, *args: str) -> bytes:
    # Read objects directly. Never invoke checkout filters or copy a repository's Git metadata.
    search = os.pathsep.join(p for p in os.defpath.split(os.pathsep) if Path(p).is_absolute())
    executable = shutil.which("git", path=search)
    if not executable or not Path(executable).is_absolute():
        raise TreeError("git_unavailable")
    try:
        result = subprocess.run(  # noqa: S603 - fixed plumbing commands, literal paths
            [
                executable,
                "--no-replace-objects",
                "--literal-pathspecs",
                "-c",
                "core.fsmonitor=false",
                *args,
            ],
            cwd=root,
            env={
                "PATH": search,
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_NO_LAZY_FETCH": "1",
                "GIT_TERMINAL_PROMPT": "0",
                "GIT_OPTIONAL_LOCKS": "0",
                "GIT_ALLOW_PROTOCOL": "",
            },
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=15,
            check=True,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise TreeError("unavailable_git_object") from exc
    return result.stdout


def _blob(root: Path, commit: str, name: str, remaining: int) -> File:
    listing = _git(root, "ls-tree", "--full-tree", "-z", "-l", commit, "--", name)
    details, _, path = listing.partition(b"\t")
    fields = details.split()
    if (
        len(fields) != 4
        or path != name.encode() + b"\x00"
        or fields[1] != b"blob"
        or fields[0] not in (b"100644", b"100755")
    ):
        raise TreeError("expected_regular_blob")
    size = int(fields[3])
    if size > remaining:
        raise TreeError("proposal_too_large")
    content = _git(root, "cat-file", "blob", fields[2].decode("ascii"))
    if len(content) != size:
        raise TreeError("blob_size_mismatch")
    return File(name, int(fields[0], 8), content)


def provision(root: Path, work: Path, revision: str, inputs: tuple[str, ...]) -> Tree:
    """Only materialise approved regular files from an exact commit, never a moving ref."""
    if not re.fullmatch(r"git:(?:[0-9a-f]{40}|[0-9a-f]{64})", revision):
        raise TreeError("immutable_commit_required")
    if not work.is_dir() or work.resolve(strict=True) != work or any(work.iterdir()):
        raise TreeError("workspace_not_empty")
    if root.is_relative_to(work) or work.is_relative_to(root):
        raise TreeError("overlapping_workspace")
    validate_paths(inputs)
    commit = revision.removeprefix("git:")
    if (
        Path(os.fsdecode(_git(root, "rev-parse", "--show-toplevel").rstrip(b"\n"))) != root
        or _git(root, "cat-file", "-t", commit) != b"commit\n"
    ):
        raise TreeError("wrong_repository_or_revision")
    remaining = _BYTES
    files = []
    for name in sorted(inputs):
        item = _blob(root, commit, name, remaining)
        remaining -= len(item.content)
        files.append(item)
    for item in files:
        target = work / item.name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(item.content)
        target.chmod(item.mode & 0o777)
    return Tree(revision, tuple(files), ())


def seal(work: Path, original: Tree, outputs: tuple[str, ...]) -> Tree:
    """Call only after confirmed termination. Keep the returned bytes separate from the tree."""
    validate_paths(outputs)
    if not work.is_dir() or work.resolve(strict=True) != work:
        raise TreeError("invalid_workspace")
    previous = {f.name: f for f in original.files}
    permitted = set(previous).union(outputs)
    validate_paths(tuple(permitted))
    directories = {str(parent.as_posix()) for name in permitted for parent in Path(name).parents}
    pending = [work]
    remaining = _BYTES
    files: dict[str, File] = {}
    while pending:
        for path in pending.pop().iterdir():
            name = path.relative_to(work).as_posix()
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode) and name in directories:
                pending.append(path)
                continue
            if (
                name not in permitted
                or not stat.S_ISREG(info.st_mode)
                or info.st_nlink != 1
                or info.st_mode & (stat.S_ISUID | stat.S_ISGID | stat.S_ISVTX)
            ):
                raise TreeError("unexpected_output")
            if info.st_size > remaining:
                raise TreeError("proposal_too_large")
            content = path.read_bytes()
            if len(content) != info.st_size:
                raise TreeError("changed_output")
            remaining -= len(content)
            mode = 0o100755 if info.st_mode & stat.S_IXUSR else 0o100644
            files[name] = File(name, mode, content)
    changed = {p for p in permitted if previous.get(p) != files.get(p)}
    if not changed.issubset(outputs):
        raise TreeError("unauthorised_change")
    return Tree(original.revision, tuple(files[k] for k in sorted(files)), tuple(sorted(changed)))


def _changed_paths(root: Path, base: str, candidate: str) -> tuple[str, ...]:
    raw = _git(
        root,
        "diff-tree",
        "--no-commit-id",
        "-r",
        "--raw",
        "-z",
        "--no-renames",
        "--no-ext-diff",
        "--no-textconv",
        "--ignore-submodules=none",
        base,
        candidate,
        "--",
    )
    if not raw:
        return ()
    rows = raw.split(b"\0")
    if rows.pop() or len(rows) % 2:
        raise TreeError("unreadable_diff")
    names = []
    modes = {b"000000", b"100644", b"100755"}
    for i in range(0, len(rows), 2):
        fields = rows[i].removeprefix(b":").split()
        if len(fields) != 5 or fields[0] not in modes or fields[1] not in modes:
            raise TreeError("unsafe_changed_file")
        names.append(rows[i + 1].decode("utf-8"))
    paths = tuple(sorted(names))
    validate_paths(paths)
    return paths


def _check_local(root: Path, paths: tuple[str, ...]) -> None:
    if not paths:
        return
    if _git(
        root, "diff-index", "--cached", "--name-only", "-z", "--no-renames", "HEAD", "--", *paths
    ):
        raise TreeError("overlapping_local_edits")
    remaining = _BYTES
    for name in paths:
        path = root
        for part in Path(name).parts:
            path = path / part
            if path.is_symlink():
                raise TreeError("overlapping_local_edits")
        if not _git(root, "ls-tree", "-z", "--full-tree", "HEAD", "--", name):
            if path.exists():
                raise TreeError("overlapping_local_edits")
            continue
        expected = _blob(root, "HEAD", name, remaining)
        if not path.is_file() or path.stat().st_size != len(expected.content):
            raise TreeError("overlapping_local_edits")
        executable = bool(path.stat().st_mode & stat.S_IXUSR)
        if executable != (expected.mode == 0o100755) or path.read_bytes() != expected.content:
            raise TreeError("overlapping_local_edits")
        remaining -= len(expected.content)


def verify_inputs(
    root: Path, revision: str, definitions: tuple[tuple[str, str], ...], policy: tuple[str, ...]
) -> dict[str, bytes]:
    """Verify a trusted runner's fixed policy inputs and pinned CI blobs without executing them."""
    if not (root / ".git").is_dir() or (root / ".git").is_symlink():
        raise TreeError("trusted_checkout_required")
    if current_commit(root) != revision:
        raise TreeError("head_changed")
    names = tuple(name for name, _ in definitions)
    validate_paths(names)
    _check_local(root, names + policy)
    pinned: dict[str, bytes] = {}
    remaining = _BYTES
    for name, expected in definitions:
        blob = _blob(root, revision[4:], name, remaining)
        if "sha256:" + hashlib.sha256(blob.content).hexdigest() != expected:
            raise TreeError("unapproved_workflow")
        pinned[name] = blob.content
        remaining -= len(blob.content)
    return pinned


def current_commit(root: Path) -> str:
    """Resolve the immutable commit checked out by the trusted CI runner."""
    revision = _git(root, "rev-parse", "--verify", "HEAD^{commit}").strip().decode("ascii")
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", revision):
        raise TreeError("immutable_commit_required")
    return "git:" + revision


def verified_diff(
    root: Path,
    base: str,
    previous: str,
    candidate: str,
    allowed: tuple[str, ...],
) -> tuple[str, ...]:
    """Prove ancestry, both sides of the change and the absence of local overlap.

    Read raw tree entries and blobs so a checked-out project's content filters
    never run with the authority's credentials. No index or worktree refresh.
    """
    if Path(os.fsdecode(_git(root, "rev-parse", "--show-toplevel").rstrip(b"\n"))) != root:
        raise TreeError("wrong_repository")
    validate_paths(allowed)
    for ref in {base, previous, candidate}:
        if not re.fullmatch(r"git:(?:[0-9a-f]{40}|[0-9a-f]{64})", ref):
            raise TreeError("immutable_commit_required")
        if _git(root, "cat-file", "-t", ref[4:]) != b"commit\n":
            raise TreeError("immutable_commit_required")
    _git(root, "merge-base", "--is-ancestor", base[4:], previous[4:])
    _git(root, "merge-base", "--is-ancestor", previous[4:], candidate[4:])
    paths = _changed_paths(root, base[4:], candidate[4:])
    delta = _changed_paths(root, previous[4:], candidate[4:]) if previous != base else paths
    union = tuple(sorted(set(paths) | set(delta)))
    validate_paths(union)
    if not set(union) <= set(allowed):
        raise TreeError("unauthorised_change")
    _check_local(root, union)
    return paths
