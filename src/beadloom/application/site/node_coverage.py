# beadloom:domain=application
# beadloom:feature=site-generation
"""The coverage figure a published document's badge carries, and the words it is printed in.

BDL-UX #413 (``beadloom-ect0``), under the #181/#187 wording rule: a number names what it
counted. The figure is taken over the files the index holds for the badge's node — the code
files ``reindex`` read, in every language it reads and at any depth — and counts how many of
them the node's document is held to. Before it, the figure counted the ``*.py`` files directly
in the node's source directory on the disk and read 100% when it found none, so a node whose
code is Vue or TypeScript, sits a folder down or is absent read ``coverage 100%``.

The index holds a file for a node in two ways, the two ways a document is paired with code
(:func:`beadloom.doc_sync.engine.build_sync_state`): the node's ``source`` owns it, by the
most-specific-source rule, unless an annotation decides it for another node (BDL-UX #342); or a
symbol in it carries an annotation naming the node. Two kinds of file are left out, as the
untracked-file check leaves them out: a test, which pairs with no document (BDL-UX #349,
#366), and the boilerplate a document need not describe (``__init__.py``, ``__main__.py``,
``conftest.py``) unless the document is held to it, since then it is a file the document is
paired with. A file counts as documented when the index records a pair of the node's document
with it, or an annotation naming the node.

When the index holds no file for the node, there is no figure, and the badge says why instead
of printing one (:data:`NO_INDEXED_FILES`).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from beadloom.infrastructure.file_owner import decided_owners
from beadloom.infrastructure.repository import get_owned_code_files, read_recorded_tests

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Mapping

    from beadloom.infrastructure.repository import RecordedTests

#: The boilerplate a document need not describe, left out of the count (the doc_sync engine's
#: exclusions, and the figure's since it was introduced).
_BOILERPLATE = frozenset({"__init__.py", "__main__.py", "conftest.py"})

#: Why a badge carries no coverage figure: the index holds no file for its node.
NO_INDEXED_FILES = "no indexed files"


@dataclass(frozen=True)
class NodeCoverage:
    """How many of the files the index holds for *ref_id* its document is held to."""

    ref_id: str
    documented: int
    indexed: int

    @property
    def pct(self) -> float | None:
        """The documented share in percent, to one decimal; ``None`` over no indexed file."""
        if not self.indexed:
            return None
        return round(self.documented / self.indexed * 100.0, 1)

    def phrase(self) -> str:
        """The figure as the badge prints it, naming the population it counted."""
        pct = self.pct
        if pct is None:
            return f"coverage — {NO_INDEXED_FILES} (`{self.ref_id}`)"
        return (
            f"coverage {pct:.0f}% — {self.documented} of {self.indexed} indexed files "
            f"documented (`{self.ref_id}`)"
        )


def _annotated_files(conn: sqlite3.Connection, ref_id: str) -> set[str]:
    """The files holding a symbol whose annotation names *ref_id*."""
    rows = conn.execute(
        "SELECT DISTINCT cs.file_path FROM code_symbols cs, json_each(cs.annotations) je "
        "WHERE je.value = ?",
        (ref_id,),
    ).fetchall()
    return {str(row[0]) for row in rows}


def _paired_files(conn: sqlite3.Connection, ref_id: str) -> set[str]:
    """The code files the index records a pair of *ref_id*'s document with."""
    rows = conn.execute("SELECT code_path FROM sync_state WHERE ref_id = ?", (ref_id,))
    return {str(row[0]) for row in rows.fetchall()}


@dataclass(frozen=True)
class CoverageReader:
    """What every figure of one build reads beside the node's own rows, read from the index once.

    *claimed* are the files an annotation decides for one node (BDL-UX #342), and *tests* the
    tests the index recorded; both are whole-index reads, so a build of many badges takes them
    once rather than once per document.
    """

    conn: sqlite3.Connection
    claimed: Mapping[str, str | None]
    tests: RecordedTests

    @classmethod
    def read(cls, conn: sqlite3.Connection) -> CoverageReader:
        """The reader over *conn*'s index."""
        return cls(conn, decided_owners(conn), read_recorded_tests(conn))

    def _indexed_files(self, ref_id: str, annotated: set[str], paired: set[str]) -> set[str]:
        """The files the index holds for *ref_id*: owned by its source, or annotated for it.

        A test is left out, and so is boilerplate the node's document is not held to.
        """
        owned = {
            path
            for path, _hash in get_owned_code_files(self.conn, ref_id)
            if self.claimed.get(path, ref_id) == ref_id
        }
        return {
            path
            for path in owned | annotated
            if path not in self.tests
            and (PurePosixPath(path).name not in _BOILERPLATE or path in paired)
        }

    def of(self, ref_id: str) -> NodeCoverage:
        """The coverage of *ref_id* over the files the index holds for it (read-only)."""
        if not ref_id:
            return NodeCoverage(ref_id, 0, 0)
        annotated = _annotated_files(self.conn, ref_id)
        paired = _paired_files(self.conn, ref_id)
        indexed = self._indexed_files(ref_id, annotated, paired)
        documented = indexed & (paired | annotated)
        return NodeCoverage(ref_id, len(documented), len(indexed))
