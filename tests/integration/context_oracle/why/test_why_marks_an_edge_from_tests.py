"""``why`` carries whether the edge to each node of its trees comes from tests only.

BDL-083 S4, BDL-UX #338, ``beadloom-rq15``: :class:`TreeNode` holds ``edge_from_tests``
beside ``edge_kind``, and its JSON carries the key only when it is true, as the export and
``ctx`` carry ``from_tests``. How it is shown is ``beadloom-ba9w.31``'s.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from beadloom.context_oracle.why import analyze_node, result_to_dict
from tests.support.in_memory_graph import add_edge, add_node, open_graph

if TYPE_CHECKING:
    import sqlite3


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


def test_the_upstream_node_reached_through_a_test_edge_says_so() -> None:
    result = analyze_node(_graph(), "styles")

    [metric] = result.upstream
    assert (metric.ref_id, metric.edge_from_tests) == ("metric", True)
    assert result_to_dict(result)["upstream"] == [
        {
            "ref_id": "metric",
            "kind": "component",
            "summary": "metric summary.",
            "edge_kind": "depends_on",
            "edge_from_tests": True,
            "children": [],
        }
    ]


def test_a_node_reached_through_a_code_edge_carries_no_key() -> None:
    result = analyze_node(_graph(), "metric")

    by_ref = {node.ref_id: node for node in result.downstream}
    assert by_ref["panel"].edge_from_tests is False
    assert by_ref["styles"].edge_from_tests is True
    downstream: Any = result_to_dict(result)["downstream"]
    serialized = {str(node["ref_id"]): node for node in downstream}
    assert "edge_from_tests" not in serialized["panel"]
    assert serialized["styles"]["edge_from_tests"] is True
