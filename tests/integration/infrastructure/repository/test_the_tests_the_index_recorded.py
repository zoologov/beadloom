"""Which files the index recorded as tests, wherever they lie (BDL-UX #349, #366).

``beadloom-fvi6`` named the recorded test files outside every test root, the tests beside
the code. ``beadloom-ba9w.30`` applies the owner's ruling of 2026-10-20: a file under a
declared test root is a test wherever the root lies, a root inside a source included, and a
helper under the root is a test although no test pattern recorded it. The read below is the
population doc-sync leaves out of a document's pairs, its untracked files and its modules,
so it is pinned against rows written straight into an index.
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
    read_recorded_tests,
)

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterator
    from pathlib import Path

SPEC = "frontend/src/panel/ui/Panel.spec.ts"
CODE = "frontend/src/panel/ui/Panel.ts"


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


def test_a_recorded_test_beside_the_code_is_a_test(conn: sqlite3.Connection) -> None:
    _layout(conn, "backend/tests")
    _test_file(conn, SPEC, PLACEMENT_BESIDE_CODE)

    tests = read_recorded_tests(conn)

    assert SPEC in tests
    assert CODE not in tests


def test_a_declaration_binding_a_test_beside_the_code_leaves_it_a_test(
    conn: sqlite3.Connection,
) -> None:
    """A node's ``tests:`` list binds a test beside the code as ``override``."""
    _layout(conn, "backend/tests")
    _test_file(conn, SPEC, PLACEMENT_OVERRIDE)

    assert SPEC in read_recorded_tests(conn)


def test_a_test_under_a_root_inside_the_code_is_a_test(conn: sqlite3.Connection) -> None:
    """This repository's site e2e specs: a declared root inside a scan path."""
    _layout(conn, "tests", "src/site/e2e")
    _test_file(conn, "src/site/e2e/card.spec.js", PLACEMENT_OVERRIDE)

    assert "src/site/e2e/card.spec.js" in read_recorded_tests(conn)


def test_a_helper_under_a_root_no_pattern_recorded_is_a_test(
    conn: sqlite3.Connection,
) -> None:
    _layout(conn, "tests", "src/site/e2e/")

    tests = read_recorded_tests(conn)

    assert "src/site/e2e/support/viewer.js" in tests
    assert "src/site/e2e/playwright.config.js" in tests


def test_a_root_holds_its_own_directory_and_not_a_sibling_sharing_its_prefix(
    conn: sqlite3.Connection,
) -> None:
    _layout(conn, "src/site/e2e")

    tests = read_recorded_tests(conn)

    assert "src/site/e2e-tools/run.js" not in tests
    assert "src/site/theme/index.js" not in tests


def test_a_file_under_a_mirrored_build_tree_is_a_test(conn: sqlite3.Connection) -> None:
    _layout(conn, "tests", mirror_roots=("src/test/java",))

    tests = read_recorded_tests(conn)

    assert "src/test/java/app/AppTest.java" in tests
    assert "src/main/java/app/App.java" not in tests


def test_an_index_that_recorded_no_layout_reads_its_test_files(
    conn: sqlite3.Connection,
) -> None:
    _test_file(conn, SPEC, PLACEMENT_BESIDE_CODE)
    _test_file(conn, "tests/unit/test_digest.py", PLACEMENT_MIRROR)

    tests = read_recorded_tests(conn)

    assert SPEC in tests
    assert "tests/unit/test_digest.py" in tests
    assert CODE not in tests


def test_an_index_without_the_test_tables_holds_no_test(conn: sqlite3.Connection) -> None:
    conn.execute("DROP TABLE test_files")

    assert SPEC not in read_recorded_tests(conn)
