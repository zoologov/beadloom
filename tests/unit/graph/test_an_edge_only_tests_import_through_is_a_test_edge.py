"""A derived ``depends_on`` edge whose importers are all test files records ``from_tests``.

BDL-083 S4, BDL-UX #338, ``beadloom-rq15``, the owner's ruling of 2026-10-21. A test is what
``repository.read_recorded_tests`` answers, the one reader the pairs and the coverage read
too (``beadloom-evgb``, #338 with #366): a row of ``test_files``, or any file under a
recorded test root, a helper no test pattern matched included. The root's cases read a
recorded layout and are pinned in
``tests/integration/graph/import_resolver/test_an_edge_reads_the_tests_the_pairs_read.py``.
One importer that is not a test makes the edge a code edge, because the code dependency
exists whatever the tests do. An edge the graph YAML declares is never marked, whatever
imports also derive it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.graph.edge_origin import edges_from_tests_only
from beadloom.graph.import_resolver import create_import_edges, mark_test_edges
from tests.support.in_memory_graph import open_graph

if TYPE_CHECKING:
    import sqlite3

NODES = {"styles": "src/styles/", "metric": "src/metric/", "panel": "src/panel/"}
CODE = "src/styles/base.ts"
SPEC = "src/styles/base.spec.ts"
PANEL_CODE = "src/panel/panel.ts"


def _graph() -> sqlite3.Connection:
    conn = open_graph()
    for ref_id, source in NODES.items():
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


def _from_tests(conn: sqlite3.Connection, src: str, dst: str) -> int:
    row = conn.execute(
        "SELECT from_tests FROM edges WHERE src_ref_id = ? AND dst_ref_id = ? "
        "AND kind = 'depends_on'",
        (src, dst),
    ).fetchone()
    assert row is not None
    return int(row[0])


class TestTheDecision:
    def test_an_edge_every_importer_of_which_is_a_test_is_from_tests(self) -> None:
        importers = {("styles", "metric"): [SPEC], ("panel", "metric"): [PANEL_CODE]}
        assert edges_from_tests_only(importers, {SPEC}) == frozenset({("styles", "metric")})

    def test_one_importer_that_is_not_a_test_makes_a_code_edge(self) -> None:
        importers = {("styles", "metric"): [SPEC, CODE]}
        assert edges_from_tests_only(importers, {SPEC}) == frozenset()

    def test_an_edge_with_no_importer_is_not_from_tests(self) -> None:
        assert edges_from_tests_only({("styles", "metric"): []}, {SPEC}) == frozenset()


class TestTheIndex:
    def test_create_marks_the_edge_a_recorded_test_alone_imports_through(self) -> None:
        conn = _graph()
        _test_file(conn, SPEC)
        _import(conn, SPEC, "metric")
        _import(conn, PANEL_CODE, "metric")

        create_import_edges(conn)

        assert _from_tests(conn, "styles", "metric") == 1
        assert _from_tests(conn, "panel", "metric") == 0

    def test_a_code_importer_beside_the_test_makes_it_a_code_edge(self) -> None:
        conn = _graph()
        _test_file(conn, SPEC)
        _import(conn, SPEC, "metric")
        _import(conn, CODE, "metric")

        create_import_edges(conn)

        assert _from_tests(conn, "styles", "metric") == 0

    def test_marking_after_the_test_index_reads_the_tests_recorded_since(self) -> None:
        conn = _graph()
        _import(conn, SPEC, "metric")
        create_import_edges(conn)
        assert _from_tests(conn, "styles", "metric") == 0

        _test_file(conn, SPEC)
        assert mark_test_edges(conn) == 1

        assert _from_tests(conn, "styles", "metric") == 1

    def test_marking_clears_an_edge_whose_importer_stopped_being_a_test(self) -> None:
        conn = _graph()
        _test_file(conn, SPEC)
        _import(conn, SPEC, "metric")
        create_import_edges(conn)

        conn.execute("DELETE FROM test_files")
        assert mark_test_edges(conn) == 0

        assert _from_tests(conn, "styles", "metric") == 0

    def test_an_index_without_the_test_table_marks_no_edge(self) -> None:
        conn = _graph()
        conn.execute("DROP TABLE test_files")
        _import(conn, SPEC, "metric")

        create_import_edges(conn)

        assert _from_tests(conn, "styles", "metric") == 0

    def test_a_declared_edge_a_test_also_derives_is_never_marked(self) -> None:
        conn = _graph()
        conn.execute(
            "INSERT INTO edges (src_ref_id, dst_ref_id, kind, extra) "
            "VALUES ('styles', 'metric', 'depends_on', '{}')"
        )
        _test_file(conn, SPEC)
        _import(conn, SPEC, "metric")

        create_import_edges(conn)

        assert _from_tests(conn, "styles", "metric") == 0
