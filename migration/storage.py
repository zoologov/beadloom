"""Private recovery storage for the offline release kit. Never extract an input archive."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import tempfile
import unicodedata
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterator


class MigrationError(RuntimeError):
    """A missing proof, changed preimage or unsafe destination."""


def unique_fields(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject duplicate keys at every level before hashing a JSON record."""
    data = dict(pairs)
    if len(data) != len(pairs):
        raise MigrationError("duplicate_field")
    return data


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fingerprint(value: object) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def folded(path: str) -> str:
    return unicodedata.normalize("NFC", path).casefold()


def relative(name: str) -> str:
    if (
        not name
        or not name.isprintable()
        or "\\" in name
        or ":" in name
        or any(p in {"", ".", ".."} for p in name.split("/"))
    ):
        raise MigrationError("unsafe_path")
    return name


def root(path: Path) -> Path:
    if not path.is_absolute() or path.resolve(strict=True) != path or not path.is_dir():
        raise MigrationError("unsafe_root")
    return path


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            value.update(chunk)
    return value.hexdigest()


def tree(path: Path) -> dict[str, str]:
    """Include modes, empty directories, Git metadata and all local and ignored files."""
    result: dict[str, str] = {}
    names = set()

    def visit(folder: Path) -> None:
        for entry in sorted(folder.iterdir()):
            name = relative(entry.relative_to(path).as_posix())
            key = folded(name)
            if key in names:
                raise MigrationError("case_collision")
            names.add(key)
            mode = entry.lstat().st_mode
            if stat.S_ISDIR(mode):
                result[name] = f"d:{stat.S_IMODE(mode):o}"
                visit(entry)
            elif stat.S_ISREG(mode):
                result[name] = f"f:{stat.S_IMODE(mode):o}:" + file_hash(entry)
            else:
                raise MigrationError("unsupported_file:" + name)

    visit(root(path))
    return result


def copy_verified(src: Path, dst: Path, expected: dict[str, str]) -> None:
    if tree(src) != expected:
        raise MigrationError("source_changed")
    if not dst.exists() and not dst.is_symlink():
        shutil.copytree(src, dst, symlinks=True)
    if tree(dst) != expected or tree(src) != expected:
        raise MigrationError("copy_mismatch")


def atomic(path: Path, data: bytes, mode: int = 0o600) -> None:
    """Replace only private state or an already checked staged file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            os.fchmod(fd, mode)
            stream.flush()
            os.fsync(stream.fileno())
        Path(name).replace(path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        Path(name).unlink(missing_ok=True)


def record(path: Path, payload: object) -> None:
    atomic(path, (json.dumps(payload, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


@contextmanager
def locked(vault: Path) -> Iterator[None]:
    import fcntl

    root(vault.parent)
    vault.mkdir(mode=0o700, exist_ok=True)
    info = root(vault).stat()
    if info.st_uid != os.geteuid() or info.st_mode & 0o077:
        raise MigrationError("unsafe_vault")
    path = vault / "writer.lock"
    with os.fdopen(os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600), "r+b") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise MigrationError("conversion_busy") from exc
        yield
