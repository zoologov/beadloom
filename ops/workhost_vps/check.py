"""Read one private operator profile offline. Never launch, enrol or modify a host."""
# beadloom:component=work-host

from __future__ import annotations

import hashlib
import json
import os
import stat
import sys
import time
from pathlib import Path

from beadloom.application.work.protection import CONTROLS
from beadloom.application.work.tracker import TrackerError

from .profile import Profile, template, validate

_LIMIT = 65536


def _unique(items: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("duplicate")
    return result


def _private(path: Path) -> bytes:
    if (
        os.name != "posix"
        or not path.is_absolute()
        or path.resolve(strict=True) != path
        or path.is_relative_to(Path(__file__).resolve().parents[2])
    ):
        raise ValueError("location")
    for parent in path.parents:
        directory = parent.lstat()
        marker = parent / ".git"
        if (
            not stat.S_ISDIR(directory.st_mode)
            or directory.st_uid not in (0, os.geteuid())
            or (directory.st_mode & 0o022 and not directory.st_mode & stat.S_ISVTX)
            or marker.exists()
            or marker.is_symlink()
        ):
            raise ValueError("parent")
    folder = path.parent.stat()
    if folder.st_uid != os.geteuid() or stat.S_IMODE(folder.st_mode) != 0o700:
        raise ValueError("directory")
    with open(path, "rb", opener=_open_file) as stream:
        info = os.fstat(stream.fileno())
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) != 0o600
            or info.st_nlink != 1
            or info.st_size > _LIMIT
        ):
            raise ValueError("file")
        raw = stream.read(_LIMIT + 1)
        if len(raw) != info.st_size:
            raise ValueError("size")
        return raw


def _open_file(filename: str, flags: int) -> int:
    return os.open(filename, flags | os.O_NOFOLLOW | os.O_NONBLOCK)


def _review(
    path: Path, approved: str, now: float | None = None
) -> tuple[str, list[str], Profile | None]:
    """The expected raw SHA-256 comes from the operator's external trust channel."""
    try:
        raw = _private(path)
    except (OSError, RuntimeError, ValueError):
        return "unsafe_input", [], None
    if approved != hashlib.sha256(raw).hexdigest():
        return "digest_mismatch", [], None
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
        status, missing = validate(data, time.time() if now is None else now)
    except (ValueError, RecursionError, TrackerError, OverflowError):
        return "invalid_profile", [], None
    return status, missing, data if status == "offline_profile_valid" else None


def inspect_profile(path: Path, approved: str, *, now: float | None = None) -> dict[str, object]:
    status, missing, _ = _review(path, approved, now)
    return {
        "activation": "blocked",
        "allowed_actions": [],
        "controls": dict.fromkeys(CONTROLS, "unverified"),
        "status": status,
        "missing": missing,
    }


def main(args: list[str]) -> int:
    if args == ["--template"]:
        sys.stdout.write(json.dumps(template(), indent=2) + "\n")
        return 0
    if len(args) != 3 or args[0] != "--check":
        sys.stderr.write("Use --template or --check ABSOLUTE_PATH APPROVED_SHA256\n")
        return 2
    report = inspect_profile(Path(args[1]), args[2])
    sys.stdout.write(json.dumps(report, sort_keys=True) + "\n")
    return 0 if report["status"] == "offline_profile_valid" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
