"""``ctx``'s markdown and ``graph``'s Mermaid show an edge only tests import through apart.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``: an edge dict carries
``from_tests: True`` when only tests import through it (``beadloom-rq15``). ``ctx`` lists such
an edge under ``### Test edges`` and leaves it out of ``### Edges``; it has no population line,
so the heading appears only when a test edge exists. The Mermaid graph draws it dotted with
the label ``depends_on, from tests``. A bundle or an edge list in, text out, so unit.
"""

from __future__ import annotations

from beadloom.services.cli import _format_markdown
from beadloom.services.commands.query import _format_mermaid

_CODE_EDGE = {"src": "panel", "dst": "metric", "kind": "depends_on"}
_TEST_EDGE = {"src": "styles", "dst": "metric", "kind": "depends_on", "from_tests": True}


def _bundle(edges: list[dict[str, object]]) -> dict[str, object]:
    return {
        "version": 2,
        "focus": {"ref_id": "styles", "kind": "component", "summary": "Styles"},
        "graph": {"nodes": [], "edges": edges},
        "text_chunks": [],
        "code_symbols": [],
        "sync_status": {"stale_docs": [], "last_reindex": None},
        "constraints": [],
        "warning": None,
    }


def _section(text: str, heading: str) -> list[str]:
    """The lines under *heading* up to the next blank line or the end; none without it."""
    lines = [*text.splitlines(), ""]
    if heading not in lines:
        return []
    start = lines.index(heading) + 1
    return lines[start : lines.index("", start)]


def test_ctx_lists_a_test_edge_under_its_own_heading_and_not_with_the_code_edges() -> None:
    md = _format_markdown(_bundle([_CODE_EDGE, _TEST_EDGE]))

    assert _section(md, "### Edges") == ["- panel —[depends_on]→ metric"]
    assert _section(md, "### Test edges") == ["- styles —[depends_on]→ metric"]
    assert md.index("### Edges") < md.index("### Test edges")


def test_ctx_prints_no_test_edges_heading_when_none_exists() -> None:
    md = _format_markdown(_bundle([_CODE_EDGE]))

    assert "### Test edges" not in md
    assert _section(md, "### Edges") == ["- panel —[depends_on]→ metric"]


def test_ctx_with_test_edges_only_prints_no_code_edges_heading() -> None:
    md = _format_markdown(_bundle([_TEST_EDGE]))

    assert "### Edges" not in md
    assert _section(md, "### Test edges") == ["- styles —[depends_on]→ metric"]


def test_the_mermaid_graph_draws_a_test_edge_dotted_and_labelled() -> None:
    mermaid = _format_mermaid([], [_CODE_EDGE, _TEST_EDGE])

    assert mermaid.splitlines()[1:] == [
        "    panel -->|depends_on| metric",
        "    styles -.->|depends_on, from tests| metric",
    ]
