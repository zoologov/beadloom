"""``why`` shows an edge only tests import through apart from a code edge, and counts it.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``: a tree line reached through
a test edge reads ``[depends_on, from tests]``; the edges the trees reach through tests are
listed under ``Test edges:`` when one exists; the Impact Summary, the population ``why``
prints, counts them always, zero included, and so does the JSON's ``impact.test_edges``.
"""

from __future__ import annotations

import io
from typing import TYPE_CHECKING

from rich.console import Console

from beadloom.context_oracle.why import (
    analyze_node,
    render_why,
    render_why_tree,
    result_to_dict,
    tree_test_edges,
)
from tests.support.in_memory_graph import add_edge, add_node, open_graph

if TYPE_CHECKING:
    import sqlite3


def _graph() -> sqlite3.Connection:
    """``styles -> metric`` from tests, ``panel -> metric`` and ``metric -> base`` from code."""
    conn = open_graph()
    for ref_id in ("styles", "metric", "panel", "base"):
        add_node(conn, ref_id, "component")
    add_edge(conn, "panel", "metric", "depends_on")
    add_edge(conn, "metric", "base", "depends_on")
    conn.execute(
        "INSERT INTO edges (src_ref_id, dst_ref_id, kind, from_tests) "
        "VALUES ('styles', 'metric', 'depends_on', 1)"
    )
    return conn


def _section(text: str, heading: str) -> list[str]:
    lines = [*text.splitlines(), ""]
    if heading not in lines:
        return []
    start = lines.index(heading) + 1
    return [line.strip() for line in lines[start : lines.index("", start)]]


def _rich(conn: sqlite3.Connection, ref_id: str) -> str:
    buffer = io.StringIO()
    render_why(analyze_node(conn, ref_id), Console(file=buffer, width=200, color_system=None))
    return buffer.getvalue()


def test_the_tree_marks_a_test_edge_and_lists_it_under_its_own_heading() -> None:
    text = render_why_tree(analyze_node(_graph(), "styles"))

    assert "└── metric (component) [depends_on, from tests] metric summary." in text
    assert "    └── base (component) [depends_on] base summary." in text
    assert _section(text, "Test edges:") == ["- styles —[depends_on]→ metric"]
    assert "  Test edges:            1" in text.splitlines()


def test_a_downstream_test_edge_is_listed_in_the_direction_it_points() -> None:
    text = render_why_tree(analyze_node(_graph(), "base"))

    assert _section(text, "Test edges:") == ["- styles —[depends_on]→ metric"]
    assert "  Test edges:            1" in text.splitlines()


def test_no_heading_and_a_count_of_zero_without_a_test_edge() -> None:
    text = render_why_tree(analyze_node(_graph(), "panel"))

    assert "Test edges:" not in text.splitlines()
    assert "  Test edges:            0" in text.splitlines()
    assert "from tests" not in text


def test_the_rich_render_marks_lists_and_counts_the_same_edges() -> None:
    conn = _graph()

    marked = _rich(conn, "styles")
    assert "metric (component) --[depends_on, from tests]--" in marked
    assert "styles —[depends_on]→ metric" in marked
    assert "Test edges:            1" in marked

    unmarked = _rich(conn, "panel")
    assert "from tests" not in unmarked
    assert "Test edges:            0" in unmarked


def test_the_json_impact_counts_the_test_edges_zero_included() -> None:
    conn = _graph()

    counts = []
    for ref_id in ("styles", "panel"):
        impact = result_to_dict(analyze_node(conn, ref_id))["impact"]
        assert isinstance(impact, dict)
        counts.append(impact.get("test_edges"))

    assert counts == [1, 0]


def test_an_edge_both_trees_reach_is_counted_once() -> None:
    conn = open_graph()
    for ref_id in ("target", "a", "b"):
        add_node(conn, ref_id, "component")
    add_edge(conn, "target", "a", "depends_on")
    add_edge(conn, "b", "target", "depends_on")
    conn.execute(
        "INSERT INTO edges (src_ref_id, dst_ref_id, kind, from_tests) "
        "VALUES ('a', 'b', 'depends_on', 1)"
    )

    edges = tree_test_edges(analyze_node(conn, "target"))

    assert [(e.src, e.dst, e.kind) for e in edges] == [("a", "b", "depends_on")]
