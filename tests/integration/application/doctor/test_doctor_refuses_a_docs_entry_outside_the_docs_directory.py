"""``doctor`` refuses a ``docs:`` entry outside the docs directory and words its node truly.

BDL-083 S4, BDL-UX #449, ``beadloom-3x0f``. ``doctor`` said ``Node 'added' has no doc
linked.`` of a node declaring two documents. The owner's ruling: that word is said only of a
node that declares none. A refused entry is an ERROR row carrying the sentence the reindex
printed; a node whose declarations the index holds none of is named with what it declares.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

from beadloom.application.doctor import Severity, run_checks
from beadloom.application.reindex import reindex
from beadloom.infrastructure.db import open_db
from tests.support import docs_outside_docs_dir_project as project

if TYPE_CHECKING:
    from pathlib import Path

    from beadloom.application.doctor import Check


def _checks(root: Path, name: str) -> list[Check]:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        return [c for c in run_checks(conn) if c.name == name]
    finally:
        conn.close()


def test_the_refusal_is_an_error_row_and_the_node_is_named_with_its_declarations(
    tmp_path: Path,
) -> None:
    root = project.build(
        tmp_path / "p", [project.OUTSIDE, project.DOCS_RELATIVE], files=["NOTES.md"]
    )
    errors = reindex(root).errors
    (refusal,) = _checks(root, "docs_inside_docs_dir")
    assert refusal.severity is Severity.ERROR
    assert [refusal.description] == errors
    (row,) = [c for c in _checks(root, "nodes_without_docs") if "'added'" in c.description]
    assert row.severity is Severity.WARNING
    assert row.description == (
        "Node 'added' declares 2 doc(s) and none of them is indexed: docs/README.md, "
        "../NOTES.md (refused: outside docs/)."
    )


def test_no_doc_linked_is_said_only_of_a_node_that_declares_none(tmp_path: Path) -> None:
    root = project.build(tmp_path / "p", [])
    reindex(root)
    (row,) = [c for c in _checks(root, "nodes_without_docs") if "'added'" in c.description]
    assert row.description == "Node 'added' has no doc linked."
    (clean,) = _checks(root, "docs_inside_docs_dir")
    assert clean.severity is Severity.OK
    assert clean.description == "Every docs: entry resolves inside the docs directory."


def test_an_index_written_before_the_table_reads_as_no_refusal(tmp_path: Path) -> None:
    root = project.build(tmp_path / "p", ["README.md"], files=["docs/README.md"])
    reindex(root)
    db = root / ".beadloom" / "beadloom.db"
    with sqlite3.connect(db) as conn:
        conn.execute("DROP TABLE refused_docs")
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    try:
        checks = run_checks(conn)
    finally:
        conn.close()
    (row,) = [c for c in checks if c.name == "docs_inside_docs_dir"]
    assert row.severity is Severity.OK
    assert not [c for c in checks if c.name == "nodes_without_docs" and "'added'" in c.description]
