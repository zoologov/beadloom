"""A node page lists the edges only tests import through under a heading of their own.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``: the page's
``## Relationships`` listed a test edge as one more ``depends_on`` and ``Used by``. An edge
whose ``edges.from_tests`` is 1 leaves Relationships for ``## Test dependencies``, outgoing
under ``depends_on`` and incoming under ``Used by``; a page with no such edge has no such
heading, because a node page prints no population line.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.site.node_pages import NodeRow, render_node_page
from tests.support.in_memory_graph import add_edge, add_node, open_graph

if TYPE_CHECKING:
    import sqlite3

_KINDS = {"app": "service", "styles": "component", "metric": "component", "panel": "component"}


def _graph() -> sqlite3.Connection:
    conn = open_graph()
    for ref_id, kind in _KINDS.items():
        add_node(conn, ref_id, kind)
    for ref_id in ("styles", "metric", "panel"):
        add_edge(conn, ref_id, "app", "part_of")
    add_edge(conn, "panel", "metric", "depends_on")
    conn.execute(
        "INSERT INTO edges (src_ref_id, dst_ref_id, kind, from_tests) "
        "VALUES ('styles', 'metric', 'depends_on', 1)"
    )
    return conn


def _page(conn: sqlite3.Connection, ref_id: str) -> str:
    node = NodeRow(ref_id=ref_id, kind=_KINDS[ref_id], summary="", source=None)
    return render_node_page(conn, node, _KINDS).body


def _section(page: str, heading: str) -> list[str]:
    lines = page.splitlines()
    if heading not in lines:
        return []
    section: list[str] = []
    for line in lines[lines.index(heading) + 1 :]:
        if line.startswith("## "):
            break
        if line.strip():
            section.append(line)
    return section


def test_an_outgoing_test_edge_is_listed_under_test_dependencies_only() -> None:
    page = _page(_graph(), "styles")

    assert _section(page, "## Relationships") == ["- **part_of**: [app](../services/app.md)"]
    assert _section(page, "## Test dependencies") == [
        "_Only test files import through these edges._",
        "- **depends_on**: [metric](../other/metric.md)",
    ]
    assert page.index("## Relationships") < page.index("## Test dependencies")


def test_an_incoming_test_edge_is_listed_under_test_dependencies_only() -> None:
    page = _page(_graph(), "metric")

    assert _section(page, "## Relationships") == [
        "- **part_of**: [app](../services/app.md)",
        "- **Used by**: [panel](../other/panel.md)",
    ]
    assert _section(page, "## Test dependencies") == [
        "_Only test files import through these edges._",
        "- **Used by**: [styles](../other/styles.md)",
    ]


def test_a_page_with_no_test_edge_has_no_such_heading() -> None:
    page = _page(_graph(), "panel")

    assert "## Test dependencies" not in page
    assert "- **depends_on**: [metric](../other/metric.md)" in _section(page, "## Relationships")
