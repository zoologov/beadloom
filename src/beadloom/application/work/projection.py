"""The sole writer for a managed working document. No implicit edits to human plans."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import os
import sys
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from beadloom.application.work.policy import competing_root, project_file
from beadloom.application.work.tracker import TrackerError
from beadloom.infrastructure.work_host.journal import ABSENT

if TYPE_CHECKING:
    from beadloom.application.work.item import Item
    from beadloom.infrastructure.work_host.journal import Absent


def digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def active(item: Item) -> bytes:
    """Project current ownership and a task-specific, independently verifiable note."""
    lines = [
        f"# ACTIVE: {item.created.key}",
        "",
        "## Progress",
        "",
        *item.notes,
        "## Results",
        "",
        "| Bead | Status | Details |",
        "|---|---|---|",
    ]
    for spec in item.approval.assignments:
        claim = item.claims[spec.task]
        status = (
            "✓ done"
            if claim.closed
            else "in progress"
            if claim.owner
            else "ready"
            if item.ready(spec.task)
            else "blocked"
        )
        if spec.role == "coordinator":
            status = "tracking"
        detail = spec.role
        if claim.checkpoint:
            detail += f" · checkpoint {claim.checkpoint}"
        if claim.offered_to:
            detail += " · transfer pending"
        lines.append(f"| `{spec.task}` | {status} | {detail} |")
    return ("\n".join(lines) + "\n").encode()


def read_exact(path: Path) -> bytes | None:
    if path.is_symlink():
        raise TrackerError("document_conflict")
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_nlink != 1:
        raise TrackerError("document_conflict")
    return path.read_bytes()


def _install_new(staged: Path, target: Path) -> None:
    """Atomically publish without replacing a file that appeared during staging.

    Python's POSIX rename replaces the destination. Linking and then unlinking
    instead leaves two names after a crash, indistinguishable from a foreign link.
    """
    import ctypes

    libc = ctypes.CDLL(None, use_errno=True)
    source, destination = os.fsencode(staged), os.fsencode(target)
    if sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        # Darwin RENAME_EXCL.
        result = libc.renamex_np(source, destination, 0x00000004)
    elif sys.platform == "linux" and hasattr(libc, "renameat2"):
        # Linux AT_FDCWD, RENAME_NOREPLACE.
        result = libc.renameat2(-100, source, -100, destination, 1)
    else:
        raise TrackerError("exclusive_rename_unavailable")
    if result != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))


def publish_exact(path: Path, previous: bytes | None, desired: bytes) -> None:
    """Publish only under the host's exclusive writer lock after resolving the path."""
    if read_exact(path) != previous:
        raise TrackerError("document_conflict")
    # The Issues directory is an exact set. An interrupted staging write
    # must never leave another name in the collection.
    directory = path.parent.parent if path.parent.name == "Issues" else path.parent
    with tempfile.NamedTemporaryFile(dir=directory, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(desired)
            stream.flush()
            os.fsync(stream.fileno())
            if previous is None:
                _install_new(temporary, path)
            elif read_exact(path) == previous:
                temporary.replace(path)
            else:
                raise TrackerError("document_conflict")
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise


class WorkingFiles:
    def __init__(self, root: Path, planning: str, key: str) -> None:
        self.root = root
        self.folder = f"{planning}/{key}"
        if competing_root(root, planning, key):
            raise TrackerError("ambiguous_root")
        directory = project_file(root, self.folder)
        if directory.exists() and not directory.is_dir():
            raise TrackerError("document_conflict")

    def bindings(self, item: Item, *, include_active: bool) -> dict[str, str]:
        """Only issue the recorded, project-relative paths below the selected root."""
        kinds = [name for name, _ in item.approval.documents]
        if not kinds or not set(kinds) <= {"BRIEF", "PRD", "RFC", "CONTEXT", "PLAN"}:
            raise TrackerError("document_conflict")
        paths = {
            kind: self.path(kind).relative_to(self.root).as_posix() for kind in (*kinds, "ACTIVE")
        }
        if len(paths) != len(item.created.documents) or set(paths.values()) != set(
            item.created.documents
        ):
            raise TrackerError("document_conflict")
        if not include_active:
            del paths["ACTIVE"]
        return paths

    def path(self, kind: str) -> Path:
        return project_file(self.root, f"{self.folder}/{kind}.md")

    def read(self, kind: str) -> bytes | None:
        return read_exact(self.path(kind))

    def observe(self, kind: str, desired: bytes, previous: bytes | None = None) -> str | Absent:
        content = self.read(kind)
        if content == desired:
            return digest(content)
        if content == previous:
            return ABSENT
        raise TrackerError("document_conflict")

    def publish(self, kind: str, desired: bytes, previous: bytes | None = None) -> None:
        if self.observe(kind, desired, previous) is not ABSENT:
            return
        self.path(kind).parent.mkdir(parents=True, exist_ok=True)
        publish_exact(self.path(kind), previous, desired)
