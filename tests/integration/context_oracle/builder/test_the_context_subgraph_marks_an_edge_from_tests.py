"""``ctx`` and ``graph`` carry ``from_tests`` on an edge only tests import through.

BDL-083 S4, BDL-UX #338, ``beadloom-rq15``, the owner's ruling of 2026-10-21: the readers
read the attribute from the index and pass it through their data, so the presentation
(``beadloom-ba9w.31``) reads it instead of deriving it again. Additive, as the export is:
an edge from code has no ``from_tests`` key.
"""

from __future__ import annotations

import sqlite3

from beadloom.context_oracle.builder import bfs_subgraph, read_all_edges
from tests.support.in_memory_graph import add_edge, add_node, open_graph


def _graph() -> sqlite3.Connection:
    conn = open_graph()
    for ref_id in ("styles", "metric", "panel"):
        add_node(conn, ref_id, "component")
    add_edge(conn, "panel", "metric", "depends_on")
    conn.execute(
        "INSERT INTO edges (src_ref_id, dst_ref_id, kind, from_tests) "
        "VALUES ('styles', 'metric', 'depends_on', 1)"
    )
    return conn


def test_the_subgraph_marks_the_edge_only_tests_import_through() -> None:
    _nodes, edges = bfs_subgraph(_graph(), ["metric"])

    assert {"src": "styles", "dst": "metric", "kind": "depends_on", "from_tests": True} in edges
    assert {"src": "panel", "dst": "metric", "kind": "depends_on"} in edges


def test_every_edge_of_the_index_reads_with_its_origin() -> None:
    edges = read_all_edges(_graph())

    assert sorted(edges, key=lambda e: str(e["src"])) == [
        {"src": "panel", "dst": "metric", "kind": "depends_on"},
        {"src": "styles", "dst": "metric", "kind": "depends_on", "from_tests": True},
    ]


def test_an_index_without_the_column_reads_every_edge_as_from_code() -> None:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE nodes (ref_id, kind, summary)")
    conn.execute("CREATE TABLE edges (src_ref_id, dst_ref_id, kind)")
    conn.execute("INSERT INTO nodes VALUES ('a', 'component', ''), ('b', 'component', '')")
    conn.execute("INSERT INTO edges VALUES ('a', 'b', 'depends_on')")

    _nodes, edges = bfs_subgraph(conn, ["a"])

    assert edges == [{"src": "a", "dst": "b", "kind": "depends_on"}]
    assert read_all_edges(conn) == edges
