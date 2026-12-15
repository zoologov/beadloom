"""What one sync-check run hands the surfaces that report it: its rows, and what it read.

The engine's rows carry keys of their own beside the verdict. ``untracked`` and ``unread``
take the files an ``untracked_files`` row names to its remedy (BDL-UX #348, #375), and no
surface publishes them. A surface publishes a row through :func:`public_row`, the one key
selection ``sync-check --json`` and the MCP ``sync_check`` tool share, so the two cannot come
to name different keys: until ``beadloom-j93v`` the tool returned the engine's rows unchanged
and carried both internal keys to its client (the pbi2 verdict, Major).

A run also keeps the reads its untracked-file check was judged from, :class:`SyncRun`, so the
population a surface states, and the doctor step of the Gate, read the files the verdict read
rather than walking the scan paths again (the pbi2 verdict, Minor 3).
"""

# beadloom:domain=doc-sync
# beadloom:feature=sync-check

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from beadloom.doc_sync.source_reach import SourceRead, UntrackedReach

if TYPE_CHECKING:
    from collections.abc import Mapping


def public_row(row: Mapping[str, Any], *, with_baseline: bool = True) -> dict[str, str]:
    """*row* in the keys a surface publishes, and no other key the engine put on it.

    The keys are ``status``, ``ref_id``, ``doc_path``, ``code_path``, ``reason``, then
    ``baseline`` unless *with_baseline* is false (the ``--since`` mode, whose row shape is a
    fixed contract), then ``details`` on a row that has any.
    """
    published: dict[str, str] = {
        "status": str(row["status"]),
        "ref_id": str(row["ref_id"]),
        "doc_path": str(row["doc_path"]),
        "code_path": str(row["code_path"]),
        "reason": str(row.get("reason", "ok")),
    }
    if with_baseline:
        published["baseline"] = str(row.get("baseline", "index"))
    if row.get("details"):
        published["details"] = str(row["details"])
    return published


@dataclass(frozen=True)
class SyncRun:
    """The rows of one sync-check run, and every node its untracked-file check read."""

    rows: list[dict[str, Any]]
    reads: tuple[SourceRead, ...]

    @property
    def reach(self) -> UntrackedReach:
        """The population the untracked-file check read over the whole run."""
        return UntrackedReach.of(self.reads)

    def read_of(self, ref_id: str) -> SourceRead | None:
        """What the check read for *ref_id*, or ``None`` for a node it did not judge."""
        return next((read for read in self.reads if read.ref_id == ref_id), None)
