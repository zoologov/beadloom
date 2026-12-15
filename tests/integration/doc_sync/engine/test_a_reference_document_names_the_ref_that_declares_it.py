"""A reference row names the ref whose document it is, as that ref's pair rows spell it.

BDL-083 S4, BDL-UX #445, ``beadloom-f4ij``. A document the graph declares for a node can carry
a ``watches`` line, which makes it a reference document as well; the reference rows named the
document alone, so nothing downstream could tell a ref's own document from the project's
overview. The fact is the graph's declaration, cached in ``declared_docs`` on reindex.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

from beadloom.doc_sync.engine import check_reference_drift
from tests.support import reference_document_project

if TYPE_CHECKING:
    from pathlib import Path


def _rows(root: Path) -> dict[str, dict[str, object]]:
    conn = sqlite3.connect(root / ".beadloom" / "beadloom.db")
    conn.row_factory = sqlite3.Row
    try:
        return {str(r["doc_path"]): r for r in check_reference_drift(conn, root)}
    finally:
        conn.close()


def test_a_declared_reference_document_names_its_ref_and_its_pair_document(
    tmp_path: Path,
) -> None:
    rows = _rows(reference_document_project.build(tmp_path / "p", declared_reference=True))
    declared = rows[reference_document_project.DECLARED]
    assert declared["status"] == "surface_drift"
    assert declared["declared_by"] == "steady"
    assert declared["pair_doc_path"] == "steady.md"


def test_a_reference_document_no_node_declares_names_no_ref(tmp_path: Path) -> None:
    rows = _rows(reference_document_project.build(tmp_path / "p", declared_reference=True))
    for doc_path in (reference_document_project.DRIFTED, reference_document_project.CLEAN):
        assert rows[doc_path]["declared_by"] is None
        assert rows[doc_path]["pair_doc_path"] is None
