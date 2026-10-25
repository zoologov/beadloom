"""``declared_docs`` counts every ``docs:`` entry: the documents and the refused entries.

BDL-083 S4, BDL-UX #449, ``beadloom-3x0f``. The coordinator measured ``declared_docs: 3`` over
a graph whose third entry, ``../NOTES.md``, produced no row and no word. The owner's ruling:
``declared_docs`` equals the documents the check judges plus the refusals named by reindex,
doctor and lint. The refused entry stays in the count — the graph declares it — and is no
longer among the documents.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.reindex import reindex
from beadloom.doc_sync.declared_docs import count_declared_docs, find_missing_declared_docs
from beadloom.infrastructure.db import open_db
from beadloom.infrastructure.declared_doc_path import read_refused_docs
from tests.support import docs_outside_docs_dir_project as project

if TYPE_CHECKING:
    from pathlib import Path


def test_the_count_is_the_documents_plus_the_refusals(tmp_path: Path) -> None:
    root = project.build(
        tmp_path / "p",
        [project.OUTSIDE, project.DOCS_RELATIVE],
        files=["NOTES.md", "README.md"],
    )
    reindex(root)
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        documents = [
            str(row[0]) for row in conn.execute("SELECT declared_path FROM declared_docs")
        ]
        refused = read_refused_docs(conn)
        assert sorted(documents) == ["docs/README.md", "docs/steady.md"]
        assert [(r.ref_id, r.entry) for r in refused] == [(project.NODE, project.OUTSIDE)]
        assert count_declared_docs(conn) == len(documents) + len(refused) == 3
        # README.md keeps its docs-relative reading: docs/README.md, which is not on disk.
        missing = find_missing_declared_docs(conn, root)
        assert [m["doc_path"] for m in missing] == ["docs/README.md"]
    finally:
        conn.close()
