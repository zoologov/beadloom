"""The TUI shows an edge only tests import through apart from a code edge (BDL-UX #371).

BDL-083 S4, ``beadloom-1mpi``. The owner's ruling on entry 338, item (5): every reader shows a
test edge apart, and the TUI is a reader. A list holds a test edge under a heading of its own,
only when one exists; a count of edges (the status bar, a graph tree badge, the dependency
tree's summary) says how many of them come from tests. With no test edge every surface reads
as before, apart from the counts that print zero.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import pytest

from beadloom.application.graph_reads import StaleCount
from beadloom.context_oracle.why import ImpactSummary, NodeInfo, TreeNode, WhyResult
from beadloom.infrastructure.db import connection

# The widgets import textual, the `tui` extra; a job that does not sync it skips this module.
textual = pytest.importorskip("textual")

from beadloom.tui.data_providers import GraphDataProvider  # noqa: E402 - after the guard
from beadloom.tui.widgets.dependency_path import _render_dependency_tree  # noqa: E402
from beadloom.tui.widgets.graph_tree import _build_node_label  # noqa: E402
from beadloom.tui.widgets.node_detail_panel import _render_node_detail  # noqa: E402
from beadloom.tui.widgets.status_bar import StatusBarWidget  # noqa: E402

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def _write_index(root: Path, *, test_edge: bool) -> None:
    """A component `app` depending on `metric`, through tests only when *test_edge*."""
    from beadloom.infrastructure.db import create_schema

    db_path = root / ".beadloom" / "beadloom.db"
    db_path.parent.mkdir(parents=True)
    with connection(db_path) as conn:
        create_schema(conn)
        conn.executemany(
            "INSERT INTO nodes (ref_id, kind, summary) VALUES (?, ?, ?)",
            [("ui", "service", "UI"), ("app", "component", "App"), ("metric", "component", "M")],
        )
        conn.executemany(
            "INSERT INTO edges (src_ref_id, dst_ref_id, kind, from_tests) VALUES (?, ?, ?, ?)",
            [
                ("app", "ui", "part_of", 0),
                ("metric", "ui", "part_of", 0),
                ("app", "metric", "depends_on", int(test_edge)),
            ],
        )
        conn.commit()


@pytest.fixture(params=[True, False], ids=["a test edge", "no test edge"])
def provider(request: pytest.FixtureRequest, tmp_path: Path) -> Iterator[GraphDataProvider]:
    _write_index(tmp_path, test_edge=request.param)
    with connection(tmp_path / ".beadloom" / "beadloom.db") as conn:
        yield GraphDataProvider(conn=conn, project_root=tmp_path)


def _with_test_edge(provider: GraphDataProvider) -> bool:
    return bool(provider.conn.execute("SELECT max(from_tests) FROM edges").fetchone()[0])


class TestTheGraphProviderSaysWhichEdgesComeFromTests:
    def test_the_test_edges_are_the_edges_only_tests_import_through(
        self, provider: GraphDataProvider
    ) -> None:
        expected = (
            [{"src": "app", "dst": "metric", "kind": "depends_on"}]
            if _with_test_edge(provider)
            else []
        )
        assert provider.get_test_edges() == expected

    def test_the_code_edges_are_the_rest(self, provider: GraphDataProvider) -> None:
        code = {(e["src"], e["dst"]) for e in provider.get_code_edges()}
        assert (("app", "metric") in code) is not _with_test_edge(provider)
        assert len(provider.get_code_edges()) + len(provider.get_test_edges()) == len(
            provider.get_edges()
        )

    def test_every_edge_is_still_an_edge(self, provider: GraphDataProvider) -> None:
        assert len(provider.get_edges()) == 3
        assert provider.get_edge_counts()["app"] == 2

    def test_the_test_edges_are_counted_per_node(self, provider: GraphDataProvider) -> None:
        counts = provider.get_test_edge_counts()
        if _with_test_edge(provider):
            assert counts == {"app": 1, "metric": 1}
        else:
            assert counts == {}


class TestTheGraphTreeBadge:
    def test_a_node_with_a_test_edge_says_how_many_of_its_edges_come_from_tests(self) -> None:
        label = _build_node_label(
            "app",
            doc_ref_ids={"app"},
            stale_ref_ids=set(),
            edge_counts={"app": 2},
            test_edge_counts={"app": 1},
        )
        assert label == "● app [2 edges, 1 from tests]"

    def test_a_node_whose_one_edge_comes_from_tests(self) -> None:
        label = _build_node_label(
            "app",
            doc_ref_ids={"app"},
            stale_ref_ids=set(),
            edge_counts={"app": 1},
            test_edge_counts={"app": 1},
        )
        assert label == "● app [1 edge, 1 from tests]"

    def test_a_node_without_one_reads_as_before(self) -> None:
        label = _build_node_label(
            "app",
            doc_ref_ids={"app"},
            stale_ref_ids=set(),
            edge_counts={"app": 2},
            test_edge_counts={},
        )
        assert label == "● app [2 edges]"


class TestTheStatusBarCountsTheEdgesFromTests:
    @pytest.mark.parametrize(
        ("test_edges", "phrase"), [(1, "20 edges, 1 from tests"), (0, "20 edges, 0 from tests")]
    )
    def test_the_count_is_printed_zero_included(self, test_edges: int, phrase: str) -> None:
        bar = StatusBarWidget()
        bar.refresh_data(node_count=12, edge_count=20, test_edge_count=test_edges, doc_count=3)
        assert f"  {phrase}  3 docs" in bar.render().plain


class TestTheNodeDetailGroupsATestEdgeApart:
    def test_the_connections_hold_the_code_edges(self, provider: GraphDataProvider) -> None:
        text = _render_node_detail("app", provider).plain
        if _with_test_edge(provider):
            assert "→ 1 outgoing: part_of(1)\n" in text
        else:
            assert "→ 2 outgoing: depends_on(1), part_of(1)\n" in text

    def test_a_test_edge_is_listed_under_a_heading_of_its_own(
        self, provider: GraphDataProvider
    ) -> None:
        text = _render_node_detail("metric", provider).plain
        lines = [line.strip() for line in text.splitlines()]
        if _with_test_edge(provider):
            heading = lines.index("Test edges (1)")
            assert lines[heading + 1] == "- app —[depends_on]→ metric"
            assert "← 1 incoming" not in text
        else:
            assert not [line for line in lines if line.startswith("Test edges")]
            assert "← 1 incoming: depends_on(1)" in text

    def test_a_node_with_test_edges_only_says_it_has_no_code_connections(
        self, tmp_path: Path
    ) -> None:
        _write_index(tmp_path, test_edge=True)
        with connection(tmp_path / ".beadloom" / "beadloom.db") as conn:
            conn.execute("DELETE FROM edges WHERE kind = 'part_of'")
            conn.commit()
            text = _render_node_detail("app", GraphDataProvider(conn, tmp_path)).plain
        assert "(no code connections)" in text
        assert "Test edges (1)" in text


@dataclass
class _Why:
    """A why provider answering one fixed result."""

    result: WhyResult
    asked: list[tuple[str, bool]] = field(default_factory=list)

    def analyze(self, ref_id: str, *, reverse: bool = False) -> WhyResult:
        self.asked.append((ref_id, reverse))
        return self.result


def _why_result(*, from_tests: bool) -> WhyResult:
    metric = TreeNode("metric", "component", "M", "depends_on", edge_from_tests=from_tests)
    ui = TreeNode("ui", "service", "UI", "part_of")
    page = TreeNode("page", "component", "P", "depends_on")
    impact = ImpactSummary(1, 0, 100.0, StaleCount.of_pairs(0, recorded=True))
    return WhyResult(NodeInfo("app", "component", "App"), (ui, metric), (page,), impact)


class TestTheDependencyTreeShowsATestEdgeApart:
    def test_the_tree_line_is_marked(self) -> None:
        text = _render_dependency_tree(
            "app", _Why(_why_result(from_tests=True)), direction="upstream"
        ).plain
        assert "  metric (component) [depends_on, from tests]\n" in text
        assert "  ui (service) [part_of]\n" in text

    def test_the_test_edges_are_listed_under_a_heading_and_counted(self) -> None:
        text = _render_dependency_tree(
            "app", _Why(_why_result(from_tests=True)), direction="upstream"
        ).plain
        lines = [line.strip() for line in text.splitlines()]
        heading = lines.index("Test edges")
        assert lines[heading + 1] == "- app —[depends_on]→ metric"
        assert lines[-1].endswith("  Test edges: 1")

    def test_no_test_edge_has_no_heading_and_counts_zero(self) -> None:
        text = _render_dependency_tree(
            "app", _Why(_why_result(from_tests=False)), direction="upstream"
        ).plain
        lines = [line.strip() for line in text.splitlines()]
        assert "Test edges" not in lines
        assert "[depends_on]" in text
        assert lines[-1] == "Direct: 1  Transitive: 0  Recorded stale pairs: 0  Test edges: 0"

    def test_the_count_is_of_the_tree_shown(self) -> None:
        """The downstream view of a node whose test edge is upstream counts none."""
        text = _render_dependency_tree(
            "app", _Why(_why_result(from_tests=True)), direction="downstream"
        ).plain
        assert "Test edges" not in [line.strip() for line in text.splitlines()]
        assert text.splitlines()[-1].endswith("  Test edges: 0")
