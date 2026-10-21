"""Steps for `onboarding/doc-generator/a_test_edge_is_shown_apart_by_docs_polish.feature`.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``. ``docs polish`` runs
through the CLI over a copy of the monorepo fixture, whose one test edge is
``app-styles -> entities-metric`` (only ``base.spec.ts`` imports the metric entity).
"""

from __future__ import annotations

import json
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

scenarios("../../../onboarding/doc-generator/a_test_edge_is_shown_apart_by_docs_polish.feature")


def _cli(root: Path, *args: str) -> str:
    result: Any = CliRunner().invoke(main, [*args, "--project", str(root)])
    assert result.exit_code == 0, result.output
    return str(result.stdout)


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"tmp": tmp_path}


@given("the monorepo fixture indexed in full")
def _the_fixture(world: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(world["tmp"])
    _cli(root, "reindex", "--full")
    world["root"] = root


@when("the polish data is read as JSON")
def _polish_json(world: dict[str, Any]) -> None:
    data = json.loads(_cli(world["root"], "docs", "polish", "--format", "json"))
    world["data"] = data
    world["nodes"] = {str(node["ref_id"]): node for node in data["nodes"]}


@when("the polish data is read as text")
def _polish_text(world: dict[str, Any]) -> None:
    world["out"] = _cli(world["root"], "docs", "polish")


@then("app-styles depends on nothing in code and on entities-metric in tests")
def _styles_deps(world: dict[str, Any]) -> None:
    styles = world["nodes"]["app-styles"]
    assert (styles["depends_on"], styles.get("test_depends_on")) == ([], ["entities-metric"])


@then("entities-metric is used in tests by app-styles and not in code by it")
def _metric_users(world: dict[str, Any]) -> None:
    metric = world["nodes"]["entities-metric"]
    assert "app-styles" not in metric["used_by"]
    assert metric.get("test_used_by") == ["app-styles"]


@then("the instructions ask for the test dependencies under a heading of their own")
def _instructions(world: dict[str, Any]) -> None:
    assert "under a heading of their own" in world["data"]["instructions"]
    assert "test_depends_on" in world["data"]["instructions"]


@then(parsers.parse('the block of {ref_id} reads "{line}"'))
def _block_line(world: dict[str, Any], ref_id: str, line: str) -> None:
    blocks = world["out"].split("\n## ")
    [block] = [b for b in blocks if b.startswith(f"{ref_id} (")]
    assert line in [row.strip() for row in block.splitlines()], block
