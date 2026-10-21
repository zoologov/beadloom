"""The MCP ``why`` tool keeps the mark on a node reached through an edge from tests.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``: the tool flattens the trees
of ``why --json`` and kept four keys of each node, so ``edge_from_tests`` was lost on the way to
an agent. A flattened node reached through a test edge carries ``"edge_from_tests": true``, one
reached through a code edge carries no such key, and ``impact_summary`` counts the test edges
as ``impact.test_edges`` does.
"""

from __future__ import annotations

from beadloom.services.mcp_server import handle_why
from tests.support.in_memory_graph import add_edge, add_node, open_graph


def test_the_flattened_trees_keep_the_mark_and_the_summary_counts_it() -> None:
    conn = open_graph()
    for ref_id in ("styles", "metric", "panel"):
        add_node(conn, ref_id, "component")
    add_edge(conn, "panel", "metric", "depends_on")
    conn.execute(
        "INSERT INTO edges (src_ref_id, dst_ref_id, kind, from_tests) "
        "VALUES ('styles', 'metric', 'depends_on', 1)"
    )

    result = handle_why(conn, ref_id="metric")

    by_ref = {node["ref_id"]: node for node in result["downstream"]}
    assert by_ref["styles"].get("edge_from_tests") is True
    assert "edge_from_tests" not in by_ref["panel"]
    assert result["impact_summary"]["test_edges"] == 1
