"""A C4 relationship built from an edge only tests import through says so in its label.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``: ``beadloom graph --format
c4`` and ``c4-plantuml`` print each ``depends_on`` edge as a ``Rel`` labelled by its kind, so a
test edge read as one more code dependency. Its label is ``depends_on, from tests``.
"""

from __future__ import annotations

from beadloom.graph.c4 import map_to_c4
from tests.support.in_memory_graph import add_edge, add_node, open_graph


def test_the_relationship_of_a_test_edge_is_labelled_from_tests() -> None:
    conn = open_graph()
    for ref_id in ("styles", "metric", "panel"):
        add_node(conn, ref_id, "component")
    add_edge(conn, "panel", "metric", "depends_on")
    conn.execute(
        "INSERT INTO edges (src_ref_id, dst_ref_id, kind, from_tests) "
        "VALUES ('styles', 'metric', 'depends_on', 1)"
    )

    _nodes, relationships = map_to_c4(conn)

    assert sorted((r.src, r.dst, r.label) for r in relationships) == [
        ("panel", "metric", "depends_on"),
        ("styles", "metric", "depends_on, from tests"),
    ]
