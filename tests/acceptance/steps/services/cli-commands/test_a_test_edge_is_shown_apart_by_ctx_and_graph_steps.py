"""Steps for `services/cli-commands/a_test_edge_is_shown_apart_by_ctx_and_graph.feature`.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``. Every step runs the real
commands through the CLI over a copy of the monorepo fixture, where
``frontend/src/app/styles/base.spec.ts`` is the only file that imports the metric entity from
the app styles' node, so ``app-styles -> entities-metric`` is the fixture's one test edge.
"""

from __future__ import annotations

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

scenarios("../../../services/cli-commands/a_test_edge_is_shown_apart_by_ctx_and_graph.feature")


def _cli(root: Path, *args: str) -> str:
    result: Any = CliRunner().invoke(main, [*args, "--project", str(root)])
    assert result.exit_code == 0, result.output
    return str(result.stdout)


def _section(text: str, heading: str) -> list[str]:
    """The lines under *heading* up to the next blank line, the heading itself left out."""
    lines = text.splitlines()
    assert heading in lines, f"no {heading!r} heading in:\n{text}"
    start = lines.index(heading) + 1
    section: list[str] = []
    for line in lines[start:]:
        if not line.strip():
            break
        section.append(line)
    return section


def _edge_line(src: str, dst: str) -> str:
    return f"- {src} —[depends_on]→ {dst}"


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"tmp": tmp_path}


@given("the monorepo fixture indexed in full")
def _the_fixture(world: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(world["tmp"])
    _cli(root, "reindex", "--full")
    world["root"] = root


@when(parsers.parse("ctx is read for {ref_id}"))
def _ctx(world: dict[str, Any], ref_id: str) -> None:
    world["out"] = _cli(world["root"], "ctx", ref_id)


@when("the graph is drawn as Mermaid")
def _mermaid(world: dict[str, Any]) -> None:
    world["out"] = _cli(world["root"], "graph")


@then(parsers.parse('the edge from {src} to {dst} is listed under "{heading}"'))
def _listed_under(world: dict[str, Any], src: str, dst: str, heading: str) -> None:
    assert _edge_line(src, dst) in _section(world["out"], heading)


@then(parsers.parse('the edge from {src} to {dst} is not listed under "{heading}"'))
def _not_listed_under(world: dict[str, Any], src: str, dst: str, heading: str) -> None:
    assert _edge_line(src, dst) not in _section(world["out"], heading)


@then(parsers.parse('the line from {src} to {dst} reads "{line}"'))
def _mermaid_line(world: dict[str, Any], src: str, dst: str, line: str) -> None:
    lines = [row.strip() for row in world["out"].splitlines()]
    safe_src, safe_dst = src.replace("-", "_"), dst.replace("-", "_")
    drawn = [
        row for row in lines if row.startswith(f"{safe_src} ") and row.endswith(f" {safe_dst}")
    ]
    assert drawn == [line]
