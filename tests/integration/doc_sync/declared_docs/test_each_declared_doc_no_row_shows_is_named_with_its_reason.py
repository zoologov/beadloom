"""Every ``docs:`` entry ``declared_docs`` counts and no ``sync-check`` row shows, with its reason.

BDL-083 S4, BDL-UX #455, ``beadloom-gy2n``. Measured at ``af7019d6``: ``declared_docs: 3`` over
two rows with ``../NOTES.md`` named nowhere, and ``declared_docs: 2`` over one row with
``docs/x.txt`` named nowhere. The owner's rulings of 2026-10-25 and 2026-10-27: a ``docs:``
entry is never dropped silently, and the count adds up to the rows plus the entries named.

A declared entry has no row for one of three reasons, and each is named apart: the reindex
refused it as outside the docs directory (read from #449's ``refused_docs``, the one rule), it
is no document type the index reads, or it is a document the last reindex did not read because
it reached the disk afterwards. A declared document absent from the disk has a ``missing`` row
of its own and is not named here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.reindex import reindex
from beadloom.doc_sync.declared_docs import (
    REASON_NOT_A_DOCUMENT_TYPE,
    REASON_NOT_INDEXED,
    REASON_REFUSED,
    DeclaredWithoutRow,
    count_declared_docs,
    find_declared_docs_without_row,
)
from beadloom.infrastructure.db import open_db
from tests.support import docs_outside_docs_dir_project as project

if TYPE_CHECKING:
    from pathlib import Path


def _named(root: Path) -> list[DeclaredWithoutRow]:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        return find_declared_docs_without_row(conn, root)
    finally:
        conn.close()


def test_an_entry_refused_as_outside_the_docs_directory_is_named_with_the_refusal(
    tmp_path: Path,
) -> None:
    # Arrange
    root = project.build(
        tmp_path / "p", [project.OUTSIDE, project.DOCS_RELATIVE], files=["NOTES.md", "README.md"]
    )
    reindex(root)

    # Act
    named = _named(root)

    # Assert: docs/README.md is absent and has its own `missing` row, so it is not named here.
    assert named == [
        DeclaredWithoutRow(
            ref_id=project.NODE,
            entry=project.OUTSIDE,
            reason=REASON_REFUSED,
            why="refused: outside docs/",
        )
    ]


def test_an_accepted_entry_no_index_reads_is_named_as_no_document_type(tmp_path: Path) -> None:
    # Arrange
    root = project.build(tmp_path / "p", ["x.txt"], files=["docs/x.txt"])
    reindex(root)

    # Act
    named = _named(root)

    # Assert
    assert named == [
        DeclaredWithoutRow(
            ref_id=project.NODE,
            entry="docs/x.txt",
            reason=REASON_NOT_A_DOCUMENT_TYPE,
            why="not a document type the index reads",
        )
    ]


def test_a_document_written_after_the_reindex_is_named_as_not_read_by_it(tmp_path: Path) -> None:
    # Arrange: the reindex reads the declaration while the file is absent; then it is written.
    root = project.build(tmp_path / "p", ["late.md"])
    reindex(root)
    (root / "docs" / "late.md").write_text("# late\n", encoding="utf-8")

    # Act
    named = _named(root)

    # Assert
    assert named == [
        DeclaredWithoutRow(
            ref_id=project.NODE,
            entry="docs/late.md",
            reason=REASON_NOT_INDEXED,
            why="on disk, not read by the last reindex; run `beadloom reindex`",
        )
    ]


def test_the_refusal_names_the_configured_docs_directory(tmp_path: Path) -> None:
    # Arrange: the same project with its documents under `documentation/`.
    root = project.build(tmp_path / "p", ["../NOTES.md"], files=["NOTES.md"])
    (root / "docs").rename(root / "documentation")
    (root / ".beadloom" / "config.yml").write_text("docs_dir: documentation\n", encoding="utf-8")
    reindex(root)

    # Act
    named = _named(root)

    # Assert
    assert [(n.entry, n.why) for n in named] == [
        ("../NOTES.md", "refused: outside documentation/")
    ]


def test_a_project_whose_every_declared_document_has_a_row_names_none(tmp_path: Path) -> None:
    # Arrange
    root = project.build(tmp_path / "p", [project.DOCS_RELATIVE], files=["docs/README.md"])
    reindex(root)

    # Act
    named = _named(root)

    # Assert
    assert named == []


def test_every_named_refusal_is_counted_in_declared_docs(tmp_path: Path) -> None:
    # Arrange
    root = project.build(
        tmp_path / "p", [project.OUTSIDE, "x.txt"], files=["NOTES.md", "docs/x.txt"]
    )
    reindex(root)
    conn = open_db(root / ".beadloom" / "beadloom.db")

    # Act
    try:
        declared = count_declared_docs(conn)
        named = find_declared_docs_without_row(conn, root)
    finally:
        conn.close()

    # Assert: steady.md has a row; the other two are the entries named, in node-then-entry order.
    assert [(n.entry, n.reason) for n in named] == [
        ("../NOTES.md", REASON_REFUSED),
        ("docs/x.txt", REASON_NOT_A_DOCUMENT_TYPE),
    ]
    assert declared == 1 + len(named)
