"""The portal's data file carries ``from_tests: true`` on an edge only tests import through.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``: the viewer draws such an
edge as a kind of its own with a legend entry, and it reads the edge from this file. The key
is present only when true, as ``via`` is, so a project without test edges ships the file it
shipped before; the layer verdict on the edge stays the rules'.
"""

from __future__ import annotations

from typing import Any

from beadloom.application.site.architecture_view import build_architecture_view_data
from tests.support.in_memory_graph import add_edge, add_node, open_graph


def _edges() -> dict[str, dict[str, Any]]:
    conn = open_graph()
    for ref_id in ("styles", "metric", "panel"):
        add_node(conn, ref_id, "component")
    add_edge(conn, "panel", "metric", "depends_on")
    conn.execute(
        "INSERT INTO edges (src_ref_id, dst_ref_id, kind, from_tests) "
        "VALUES ('styles', 'metric', 'depends_on', 1)"
    )
    data = build_architecture_view_data(conn, pages={})
    edges = data["edges"]
    assert isinstance(edges, list)
    return {f"{e['src']}->{e['dst']}": e for e in edges}


def test_an_edge_only_tests_import_through_carries_from_tests() -> None:
    assert _edges()["styles->metric"].get("from_tests") is True


def test_a_code_edge_carries_no_from_tests_key() -> None:
    assert "from_tests" not in _edges()["panel->metric"]
