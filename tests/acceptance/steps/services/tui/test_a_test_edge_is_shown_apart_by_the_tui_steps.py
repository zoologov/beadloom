"""Steps for `services/tui/a_test_edge_is_shown_apart_by_the_tui.feature`.

BDL-083 S4, BDL-UX #371, ``beadloom-1mpi``. The terminal dashboard runs under Textual's
pilot over a copy of the monorepo fixture, whose one test edge is
``app-styles -> entities-metric`` (only ``frontend/src/app/styles/base.spec.ts`` imports the
metric entity). What each step reads is the text the widget renders, as the operator sees it.
"""

from __future__ import annotations

import asyncio
import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The spec files and their code are TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")
#: The dashboard is the `tui` extra; a job that does not sync it skips this module.
pytest.importorskip("textual")

from beadloom.tui.app import BeadloomApp
from beadloom.tui.widgets.dependency_path import DependencyPathWidget
from beadloom.tui.widgets.graph_tree import GraphTreeWidget
from beadloom.tui.widgets.node_detail_panel import NodeDetailPanel
from beadloom.tui.widgets.status_bar import StatusBarWidget

scenarios("../../../services/tui/a_test_edge_is_shown_apart_by_the_tui.feature")

#: The dependency tree's summary line, and the count of test edges on it.
_TEST_EDGE_COUNT = re.compile(r"Test edges: (\d+)")

#: The terminal size the dashboard is run in; wide enough that no label is cut.
_SIZE = (200, 60)


def _labels(node: Any) -> list[str]:
    """Every label of a Textual tree, depth first."""
    found = [str(node.label)]
    for child in node.children:
        found.extend(_labels(child))
    return found


async def _explore(root: Path, ref_id: str) -> dict[str, Any]:
    """Open the dashboard on *root*, then the Explorer on *ref_id*; return what they render."""
    app = BeadloomApp(root / ".beadloom" / "beadloom.db", root, no_watch=True)
    seen: dict[str, Any] = {}
    async with app.run_test(size=_SIZE) as pilot:
        await pilot.pause()
        seen["tree"] = _labels(app.screen.query_one("#graph-tree", GraphTreeWidget).root)
        seen["status"] = app.screen.query_one("#status-bar", StatusBarWidget).render().plain
        app.open_explorer(ref_id)
        await pilot.pause()
        detail = app.screen.query_one("#node-detail-panel", NodeDetailPanel)
        seen["detail"] = detail.rendered_text.plain
        dependencies = app.screen.query_one("#dependency-path", DependencyPathWidget)
        dependencies.show_upstream(ref_id)
        seen["upstream"] = dependencies.rendered_text.plain
        dependencies.show_downstream(ref_id)
        seen["downstream"] = dependencies.rendered_text.plain
        await pilot.press("q")
    return seen


def _section(text: str, heading: str) -> list[str]:
    """The lines under *heading* up to the next blank line, stripped, the heading left out."""
    lines = [line.strip() for line in text.splitlines()]
    assert heading in lines, f"no {heading!r} heading in:\n{text}"
    section: list[str] = []
    for line in lines[lines.index(heading) + 1 :]:
        if not line:
            break
        section.append(line)
    return section


def _summary_counts(text: str) -> list[str]:
    return [m.group(1) for line in text.splitlines() if (m := _TEST_EDGE_COUNT.search(line))]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"tmp": tmp_path}


@given("the monorepo fixture indexed in full")
def _the_fixture(world: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(world["tmp"])
    result: Any = CliRunner().invoke(main, ["reindex", "--full", "--project", str(root)])
    assert result.exit_code == 0, result.output
    world["root"] = root


@when(parsers.parse("the terminal dashboard explores {ref_id}"))
def _explores(world: dict[str, Any], ref_id: str) -> None:
    world["seen"] = asyncio.run(_explore(world["root"], ref_id))


@then(parsers.parse('the {direction} tree line of {ref_id} reads its edge as "{bracket}"'))
def _tree_line(world: dict[str, Any], direction: str, ref_id: str, bracket: str) -> None:
    text = world["seen"][direction]
    lines = [line for line in text.splitlines() if f" {ref_id} (" in line]
    assert lines, text
    assert all(line.endswith(f" {bracket}") for line in lines), lines


@then(parsers.parse('"{edge}" is listed under the {direction} tree\'s "{heading}"'))
def _listed_in_tree(world: dict[str, Any], edge: str, direction: str, heading: str) -> None:
    assert f"- {edge}" in _section(world["seen"][direction], heading)


@then(
    parsers.re(r"the (?P<direction>upstream|downstream) summary counts (?P<count>\d+) test edges?")
)
def _counted(world: dict[str, Any], direction: str, count: str) -> None:
    text = world["seen"][direction]
    assert _summary_counts(text) == [count], text


@then(parsers.parse('the {direction} tree has no "{heading}" heading'))
def _no_tree_heading(world: dict[str, Any], direction: str, heading: str) -> None:
    text = world["seen"][direction]
    assert heading not in [line.strip() for line in text.splitlines()], text


@then(parsers.parse('the node detail\'s connections read "{line}"'))
def _connections(world: dict[str, Any], line: str) -> None:
    assert _section(world["seen"]["detail"], "Connections") == [line], world["seen"]["detail"]


@then(parsers.parse('"{edge}" is listed under the node detail\'s "{heading}"'))
def _listed_in_detail(world: dict[str, Any], edge: str, heading: str) -> None:
    assert _section(world["seen"]["detail"], heading) == [f"- {edge}"], world["seen"]["detail"]


@then(parsers.parse('the node detail has no "{heading}" heading'))
def _no_detail_heading(world: dict[str, Any], heading: str) -> None:
    lines = [line.strip() for line in world["seen"]["detail"].splitlines()]
    assert not [line for line in lines if line.startswith(heading)], world["seen"]["detail"]


@then(parsers.parse('the status bar reads "{phrase}"'))
def _status_bar(world: dict[str, Any], phrase: str) -> None:
    assert f"  {phrase}  " in world["seen"]["status"], world["seen"]["status"]


@then(parsers.parse('the graph tree labels {ref_id} "{badge}"'))
def _tree_badge(world: dict[str, Any], ref_id: str, badge: str) -> None:
    labels = [label for label in world["seen"]["tree"] if f" {ref_id} [" in label]
    assert labels, world["seen"]["tree"]
    assert all(label.endswith(f" {ref_id} {badge}") for label in labels), labels
