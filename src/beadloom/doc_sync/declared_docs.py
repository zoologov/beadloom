# beadloom:domain=doc-sync
# beadloom:feature=sync-check
"""The declared documentation surface, checked against what is on disk.

**Why this module exists.** The gate's promise is "no code reaches ``main``
without current docs", and the cheapest way to satisfy it used to be to DELETE
the document instead of updating it: the ``docs`` table indexes files *found on
disk*, so a deleted doc stopped being indexed, its pairs stopped existing, and
every check reported clean about a surface that had silently shrunk (BDL-UX
#174, measured: ``275 → 269 pair(s) fresh``, gate exit 0).

The fix is to compare against what the graph DECLARES rather than against what
survives on disk. A declaration lives in the committed graph YAML and cannot be
removed by deleting a file — so a declared doc that does not exist is a
FAILURE, not an absence, and it is named rather than counted.

A declaration can also hold no row while its file is on disk: the reindex refused
it as outside the docs directory, it is no document type the index reads, or the
last reindex ran before it was written. :func:`find_declared_docs_without_row`
names each, so the count ``sync-check`` prints is the documents its rows show
plus the entries it names (BDL-UX #455).

One responsibility: read the declared surface and say which declarations the
tree no longer satisfies, and which ones no check row can show.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from beadloom.doc_sync.doc_indexer import DOCUMENT_PATTERN
from beadloom.infrastructure.declared_doc_path import read_refused_docs

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

#: The reindex refused the entry: it resolves outside the docs directory (BDL-UX #449).
REASON_REFUSED = "refused_outside_docs_dir"
#: The entry is inside the docs directory and matches no file the index reads as a document.
REASON_NOT_A_DOCUMENT_TYPE = "not_a_document_type"
#: The entry is a document on disk that the last reindex did not read: it came afterwards.
REASON_NOT_INDEXED = "not_indexed"

#: The words of the two reasons an accepted entry can have; a refusal words itself.
_WHY = {
    REASON_NOT_A_DOCUMENT_TYPE: "not a document type the index reads",
    REASON_NOT_INDEXED: "on disk, not read by the last reindex; run `beadloom reindex`",
}


@dataclass(frozen=True)
class DeclaredWithoutRow:
    """A ``docs:`` entry ``declared_docs`` counts and no ``sync-check`` row shows."""

    ref_id: str
    #: A refused entry as the graph wrote it; an accepted one project-relative.
    entry: str
    #: The reason token, for a machine reader.
    reason: str
    #: The reason in the reader's words, the ones every output prints.
    why: str


def count_declared_docs(conn: sqlite3.Connection) -> int:
    """How many docs the graph declares (existing or not), the refused entries among them.

    A ``docs:`` entry that resolves outside the docs directory is refused by name at
    reindex, doctor and lint, and it is still a declaration of the graph: the count is the
    documents in ``declared_docs`` plus the refusals in ``refused_docs`` (BDL-UX #449), so
    it adds up to what those three name and does not move when a refused entry is fixed.
    """
    row = conn.execute("SELECT COUNT(*) FROM declared_docs").fetchone()
    documents = int(row[0]) if row else 0
    return documents + len(read_refused_docs(conn))


def find_missing_declared_docs(
    conn: sqlite3.Connection, project_root: Path
) -> list[dict[str, str]]:
    """Declared docs whose file does not exist, in declaration order.

    Each entry carries ``ref_id``, ``doc_path`` (as the graph declared it, so the
    reader can find the declaration) and ``index_path`` (the docs-dir-relative
    key the rest of the sync machinery uses).
    """
    rows = conn.execute(
        "SELECT declared_path, doc_path, ref_id FROM declared_docs "
        "ORDER BY declared_path"
    ).fetchall()
    return [
        {
            "ref_id": str(row["ref_id"]),
            "doc_path": str(row["declared_path"]),
            "index_path": str(row["doc_path"]),
        }
        for row in rows
        if not (project_root / str(row["declared_path"])).is_file()
    ]


def find_declared_docs_without_row(
    conn: sqlite3.Connection, project_root: Path
) -> list[DeclaredWithoutRow]:
    """Every declared entry no ``sync-check`` row shows, with its reason, by node then entry.

    The refusals are the reindex's, read from ``refused_docs`` (the one rule, BDL-UX #449). An
    accepted entry absent from the disk has a ``missing`` row of its own and is left out; one on
    disk that the index holds no document for is named, as no document type the index reads or
    as a document written after the last reindex.
    """
    named = [
        DeclaredWithoutRow(refusal.ref_id, refusal.entry, REASON_REFUSED, refusal.reason)
        for refusal in read_refused_docs(conn)
    ]
    indexed = {str(row[0]) for row in conn.execute("SELECT path FROM docs")}
    for row in conn.execute("SELECT declared_path, doc_path, ref_id FROM declared_docs"):
        declared_path = str(row["declared_path"])
        if str(row["doc_path"]) in indexed or not (project_root / declared_path).is_file():
            continue
        is_document = PurePosixPath(declared_path).match(DOCUMENT_PATTERN)
        reason = REASON_NOT_INDEXED if is_document else REASON_NOT_A_DOCUMENT_TYPE
        named.append(DeclaredWithoutRow(str(row["ref_id"]), declared_path, reason, _WHY[reason]))
    return sorted(named, key=lambda entry: (entry.ref_id, entry.entry))
