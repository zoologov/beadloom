"""Which recorded test files sit beside the code, outside every test root (BDL-UX #349).

``beadloom-fvi6``. A test beside the code is read by the code scan, so ``file_index``
holds it as code; ``test_files`` is where the index says it is a test. The read below is
the population doc-sync leaves out of a document's pairs, so it is pinned against rows
written straight into an index.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.infrastructure.db import create_schema, open_db, set_meta
from beadloom.infrastructure.repository import (
    PLACEMENT_BESIDE_CODE,
    PLACEMENT_MIRROR,
    PLACEMENT_OVERRIDE,
    TEST_LAYOUT_KEY,
    RecordedTestLayout,
    get_beside_code_test_files,
)

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterator
    from pathlib import Path


@pytest.fixture()
def conn(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    c = open_db(tmp_path / "test.db")
    create_schema(c)
    try:
        yield c
    finally:
        c.close()


def _layout(conn: sqlite3.Connection, *roots: str, mirror_roots: tuple[str, ...] = ()) -> None:
    layout = RecordedTestLayout(
        kind_prefixes={},
        declared_kinds=frozenset(),
        beside_code=True,
        roots=roots,
        frameworks=("vitest",),
        mirror_roots=mirror_roots,
    )
    set_meta(conn, TEST_LAYOUT_KEY, layout.encode())


def _test_file(conn: sqlite3.Connection, path: str, placement: str) -> None:
    conn.execute(
        "INSERT INTO test_files (path, kind, ref_id, placement, test_count, file_hash) "
        "VALUES (?, NULL, 'panel', ?, 1, 'h')",
        (path, placement),
    )


def test_a_test_outside_every_root_is_beside_the_code(conn: sqlite3.Connection) -> None:
    _layout(conn, "backend/tests")
    _test_file(conn, "frontend/src/panel/ui/Panel.spec.ts", PLACEMENT_BESIDE_CODE)
    _test_file(conn, "backend/tests/unit/test_digest.py", PLACEMENT_MIRROR)

    assert get_beside_code_test_files(conn) == {"frontend/src/panel/ui/Panel.spec.ts"}


def test_a_declaration_does_not_move_a_test_under_a_root(conn: sqlite3.Connection) -> None:
    """A node's ``tests:`` list binds a test beside the code as ``override``; it is still
    outside every root, so it is still beside the code."""
    _layout(conn, "backend/tests")
    _test_file(conn, "frontend/src/panel/ui/Panel.spec.ts", PLACEMENT_OVERRIDE)

    assert get_beside_code_test_files(conn) == {"frontend/src/panel/ui/Panel.spec.ts"}


def test_a_test_under_a_root_inside_the_code_is_not_beside_it(conn: sqlite3.Connection) -> None:
    """This repository's site e2e specs: a declared root inside a scan path."""
    _layout(conn, "tests", "src/site/e2e")
    _test_file(conn, "src/site/e2e/card.spec.js", PLACEMENT_OVERRIDE)

    assert get_beside_code_test_files(conn) == frozenset()


def test_a_test_under_a_mirrored_build_tree_is_not_beside_the_code(
    conn: sqlite3.Connection,
) -> None:
    _layout(conn, "tests", mirror_roots=("src/test/java",))
    _test_file(conn, "src/test/java/app/AppTest.java", PLACEMENT_MIRROR)

    assert get_beside_code_test_files(conn) == frozenset()


def test_an_index_that_recorded_no_layout_reads_the_placement(
    conn: sqlite3.Connection,
) -> None:
    _test_file(conn, "frontend/src/panel/ui/Panel.spec.ts", PLACEMENT_BESIDE_CODE)
    _test_file(conn, "tests/unit/test_digest.py", PLACEMENT_MIRROR)

    assert get_beside_code_test_files(conn) == {"frontend/src/panel/ui/Panel.spec.ts"}


def test_an_index_without_the_test_tables_has_none(conn: sqlite3.Connection) -> None:
    conn.execute("DROP TABLE test_files")

    assert get_beside_code_test_files(conn) == frozenset()
