"""A test file beside the code pairs with no document and is no untracked file (BDL-UX #349).

``beadloom-fvi6``. Before, ``build_sync_state`` paired every file ``file_index`` holds as
code under a node's source with the node's document, a spec file beside the code included,
so a one-line test edit read ``stale (hash_changed)`` on a document that does not describe
the test. These tests pin both readers of a node's files — the pairing and the coverage
backstop — against rows written straight into an index, with no parser involved.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.doc_sync.engine import build_sync_state, check_source_coverage
from beadloom.infrastructure.db import create_schema, open_db, set_meta
from beadloom.infrastructure.repository import (
    PLACEMENT_BESIDE_CODE,
    PLACEMENT_OVERRIDE,
    TEST_LAYOUT_KEY,
    RecordedTestLayout,
)

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterator
    from pathlib import Path

REF = "panel"
SOURCE = "frontend/src/panel/"
CODE = f"{SOURCE}ui/Panel.ts"
SPEC = f"{SOURCE}ui/Panel.spec.ts"


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    proj = tmp_path / "proj"
    (proj / "docs").mkdir(parents=True)
    (proj / ".beadloom").mkdir(parents=True)
    return proj


@pytest.fixture()
def conn(project: Path) -> Iterator[sqlite3.Connection]:
    c = open_db(project / ".beadloom" / "test.db")
    create_schema(c)
    c.execute(
        "INSERT INTO nodes (ref_id, kind, summary, source) VALUES (?, 'component', ?, ?)",
        (REF, REF, SOURCE),
    )
    c.execute(
        "INSERT INTO docs (path, kind, ref_id, hash) VALUES ('panel.md', 'other', ?, 'd')",
        (REF,),
    )
    (project / "docs" / "panel.md").write_text("# Panel\n", encoding="utf-8")
    try:
        yield c
    finally:
        c.close()


def _layout(conn: sqlite3.Connection, *roots: str) -> None:
    layout = RecordedTestLayout(
        kind_prefixes={},
        declared_kinds=frozenset(),
        beside_code=True,
        roots=roots,
        frameworks=("vitest",),
    )
    set_meta(conn, TEST_LAYOUT_KEY, layout.encode())


def _code_file(conn: sqlite3.Connection, project: Path, path: str) -> None:
    on_disk = project / path
    on_disk.parent.mkdir(parents=True, exist_ok=True)
    on_disk.write_text("export const x = 1\n", encoding="utf-8")
    conn.execute(
        "INSERT INTO file_index (path, hash, kind, indexed_at) VALUES (?, ?, 'code', 'now')",
        (path, f"hash-of-{path}"),
    )


def _test_file(conn: sqlite3.Connection, path: str, placement: str) -> None:
    conn.execute(
        "INSERT INTO test_files (path, kind, ref_id, placement, test_count, file_hash) "
        "VALUES (?, NULL, ?, ?, 1, 'h')",
        (path, REF, placement),
    )


def _pairs(conn: sqlite3.Connection) -> set[str]:
    return {p.code_path for p in build_sync_state(conn) if p.ref_id == REF}


def _record_pair(conn: sqlite3.Connection, code_path: str) -> None:
    """One pair of the document, written as a reindex writes it."""
    conn.execute(
        "INSERT INTO sync_state (doc_path, code_path, ref_id, code_hash_at_sync, "
        "doc_hash_at_sync, synced_at, status) VALUES ('panel.md', ?, ?, 'c', 'd', 'now', 'ok')",
        (code_path, REF),
    )


def test_a_spec_beside_the_code_is_not_a_pair_of_the_document(
    conn: sqlite3.Connection, project: Path
) -> None:
    _layout(conn, "backend/tests")
    _code_file(conn, project, CODE)
    _code_file(conn, project, SPEC)
    _test_file(conn, SPEC, PLACEMENT_BESIDE_CODE)

    assert _pairs(conn) == {CODE}


def test_a_test_under_a_root_inside_the_source_keeps_its_pair(
    conn: sqlite3.Connection, project: Path
) -> None:
    """The rule is a test BESIDE the code; a root a project declared inside a source is
    left as it pairs today, so this repository's surface does not move."""
    _layout(conn, f"{SOURCE}e2e")
    rooted = f"{SOURCE}e2e/panel.spec.js"
    _code_file(conn, project, CODE)
    _code_file(conn, project, rooted)
    _test_file(conn, rooted, PLACEMENT_OVERRIDE)

    assert _pairs(conn) == {CODE, rooted}


def test_a_spec_beside_the_code_is_no_untracked_file_of_the_node(
    conn: sqlite3.Connection, project: Path
) -> None:
    _layout(conn, "backend/tests")
    _code_file(conn, project, CODE)
    _code_file(conn, project, SPEC)
    _test_file(conn, SPEC, PLACEMENT_BESIDE_CODE)
    _record_pair(conn, CODE)

    assert check_source_coverage(conn, project) == []


def test_a_beside_code_python_test_on_disk_is_no_untracked_file(
    conn: sqlite3.Connection, project: Path
) -> None:
    """The backstop also reads ``*.py`` directly in a source directory from the disk."""
    conn.execute("UPDATE nodes SET source = 'backend/src/digest/' WHERE ref_id = ?", (REF,))
    _layout(conn, "backend/tests")
    module = "backend/src/digest/sections.py"
    beside = "backend/src/digest/test_sections.py"
    _code_file(conn, project, module)
    _code_file(conn, project, beside)
    _test_file(conn, beside, PLACEMENT_BESIDE_CODE)
    _record_pair(conn, module)

    assert check_source_coverage(conn, project) == []
