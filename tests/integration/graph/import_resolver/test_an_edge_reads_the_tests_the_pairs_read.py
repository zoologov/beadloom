"""The edge flag reads which files are tests from the reader the pairs read (``beadloom-evgb``).

BDL-083 S4R, BDL-UX #338 with #366. ``repository.read_recorded_tests`` is the one answer to
whether a file is a test: a row of ``test_files``, and every file under a recorded test root,
a helper no test pattern matched included. Before ``beadloom-evgb`` the edge flag kept a
reader of its own over the rows alone, so a helper under a test root inside a source left
its node's pairs while the edge it derived read from code; and that reader answered every
operational error, a locked database included, with "no test recorded" (S4R Minor 6).

A lock taken by another connection blocks the import read before the test read is reached,
so the lock cases use a connection that fails the test read alone, with the error SQLite
raises for a lock.
"""

from __future__ import annotations

import sqlite3
from typing import Any

import pytest

from beadloom.graph.edge_origin import edges_from_tests_only
from beadloom.graph.import_resolver import create_import_edges, mark_test_edges
from beadloom.infrastructure.db import create_schema, set_meta
from beadloom.infrastructure.repository import TEST_LAYOUT_KEY, RecordedTestLayout, RecordedTests

SPEC = "src/styles/base.spec.ts"
PANEL_CODE = "src/panel/panel.ts"
#: A test root declared inside the styles' source, and a helper under it no pattern names.
ROOT = "src/styles/checks"
HELPER = f"{ROOT}/support.ts"


class _TestFilesLocked(sqlite3.Connection):
    """A connection whose every read of ``test_files`` meets a locked database once set."""

    locked = False

    def execute(self, sql: str, parameters: Any = (), /) -> sqlite3.Cursor:
        if self.locked and "FROM test_files" in sql:
            msg = "database is locked"
            raise sqlite3.OperationalError(msg)
        return super().execute(sql, parameters)


def _graph() -> _TestFilesLocked:
    conn = sqlite3.connect(":memory:", factory=_TestFilesLocked)
    conn.row_factory = sqlite3.Row
    create_schema(conn)
    for ref_id, source in (
        ("styles", "src/styles/"),
        ("metric", "src/metric/"),
        ("panel", "src/panel/"),
    ):
        conn.execute(
            "INSERT INTO nodes (ref_id, kind, summary, source) VALUES (?, 'component', '', ?)",
            (ref_id, source),
        )
    return conn


def _import(conn: sqlite3.Connection, importer: str, target: str) -> None:
    conn.execute(
        "INSERT INTO code_imports (file_path, line_number, import_path, resolved_ref_id,"
        " file_hash) VALUES (?, 1, ?, ?, '')",
        (importer, f"@/{target}", target),
    )


def _test_file(conn: sqlite3.Connection, path: str) -> None:
    conn.execute(
        "INSERT INTO test_files (path, kind, ref_id, placement, test_count, file_hash)"
        " VALUES (?, 'vitest', NULL, 'beside_code', 1, '')",
        (path,),
    )


def _test_root(conn: sqlite3.Connection, root: str) -> None:
    """Record a test layout whose one root is *root*, as the reindex records it in ``meta``."""
    layout = RecordedTestLayout(
        kind_prefixes={},
        declared_kinds=frozenset(),
        beside_code=False,
        roots=(root,),
        frameworks=("vitest",),
    )
    set_meta(conn, TEST_LAYOUT_KEY, layout.encode())


def _from_tests(conn: sqlite3.Connection, src: str, dst: str) -> int:
    row = conn.execute(
        "SELECT from_tests FROM edges WHERE src_ref_id = ? AND dst_ref_id = ? "
        "AND kind = 'depends_on'",
        (src, dst),
    ).fetchone()
    assert row is not None
    return int(row[0])


class TestATestRoot:
    def test_a_file_under_a_recorded_root_is_a_test_though_no_row_records_it(self) -> None:
        tests = RecordedTests(files=frozenset({SPEC}), roots=(f"{ROOT}/",))
        importers = {("styles", "metric"): [HELPER], ("panel", "metric"): [PANEL_CODE]}

        assert edges_from_tests_only(importers, tests) == frozenset({("styles", "metric")})

    def test_a_helper_under_a_test_root_inside_a_source_makes_a_test_edge(self) -> None:
        conn = _graph()
        _test_root(conn, ROOT)
        _import(conn, HELPER, "metric")

        create_import_edges(conn)

        assert _from_tests(conn, "styles", "metric") == 1

    def test_marking_reads_a_root_recorded_after_the_edges_were_derived(self) -> None:
        conn = _graph()
        _import(conn, HELPER, "metric")
        create_import_edges(conn)
        assert _from_tests(conn, "styles", "metric") == 0

        _test_root(conn, ROOT)
        assert mark_test_edges(conn) == 1

        assert _from_tests(conn, "styles", "metric") == 1

    def test_a_code_file_beside_the_root_sharing_its_prefix_is_code(self) -> None:
        conn = _graph()
        _test_root(conn, ROOT)
        _import(conn, "src/styles/checks-tools/run.ts", "metric")

        create_import_edges(conn)

        assert _from_tests(conn, "styles", "metric") == 0


class TestADatabaseError:
    def test_the_edge_is_from_tests_while_the_test_read_succeeds(self) -> None:
        conn = _graph()
        _test_file(conn, SPEC)
        _import(conn, SPEC, "metric")
        create_import_edges(conn)

        assert mark_test_edges(conn) == 1

    def test_marking_the_test_edges_over_a_locked_test_read_raises(self) -> None:
        conn = _graph()
        _test_file(conn, SPEC)
        _import(conn, SPEC, "metric")
        create_import_edges(conn)
        conn.locked = True

        with pytest.raises(sqlite3.OperationalError, match="locked"):
            mark_test_edges(conn)
