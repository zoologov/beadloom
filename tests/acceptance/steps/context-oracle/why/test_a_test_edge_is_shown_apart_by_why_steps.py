"""Steps for `context-oracle/why/a_test_edge_is_shown_apart_by_why.feature`.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``. ``why`` runs through the
CLI with ``--format tree`` over a copy of the monorepo fixture, whose one test edge is
``app-styles -> entities-metric`` (only ``base.spec.ts`` imports the metric entity).
"""

from __future__ import annotations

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

scenarios("../../../context-oracle/why/a_test_edge_is_shown_apart_by_why.feature")

#: The Impact Summary's line that counts the test edges shown apart.
_TEST_EDGE_COUNT = re.compile(r"^\s+Test edges:\s+(\d+)$")


def _cli(root: Path, *args: str) -> str:
    result: Any = CliRunner().invoke(main, [*args, "--project", str(root)])
    assert result.exit_code == 0, result.output
    return str(result.stdout)


def _section(text: str, heading: str) -> list[str]:
    """The lines under *heading* up to the next blank line, stripped, the heading left out."""
    lines = text.splitlines()
    assert heading in lines, f"no {heading!r} heading in:\n{text}"
    section: list[str] = []
    for line in lines[lines.index(heading) + 1 :]:
        if not line.strip():
            break
        section.append(line.strip())
    return section


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"tmp": tmp_path}


@given("the monorepo fixture indexed in full")
def _the_fixture(world: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(world["tmp"])
    _cli(root, "reindex", "--full")
    world["root"] = root


@when(parsers.parse("why is read for {ref_id} as a tree"))
def _why(world: dict[str, Any], ref_id: str) -> None:
    world["out"] = _cli(world["root"], "why", ref_id, "--format", "tree")


@then(parsers.parse('the tree line of {ref_id} reads its edge as "{bracket}"'))
def _tree_line(world: dict[str, Any], ref_id: str, bracket: str) -> None:
    lines = [line for line in world["out"].splitlines() if f" {ref_id} (" in line]
    assert lines, world["out"]
    assert all(bracket in line for line in lines), lines


@then(parsers.parse('"{edge}" is listed under "{heading}"'))
def _listed(world: dict[str, Any], edge: str, heading: str) -> None:
    assert f"- {edge}" in _section(world["out"], heading)


@then(parsers.parse('no "{heading}" heading is printed'))
def _no_heading(world: dict[str, Any], heading: str) -> None:
    assert heading not in world["out"].splitlines()


@then(parsers.re(r"the impact summary counts (?P<count>\d+) test edges?"))
def _counted(world: dict[str, Any], count: str) -> None:
    found = [
        m.group(1) for line in world["out"].splitlines() if (m := _TEST_EDGE_COUNT.match(line))
    ]
    assert found == [count], world["out"]
