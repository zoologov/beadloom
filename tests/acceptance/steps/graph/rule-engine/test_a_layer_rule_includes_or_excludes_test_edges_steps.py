"""Steps for `graph/rule-engine/a_layer_rule_includes_or_excludes_test_edges.feature`.

BDL-083 S4, BDL-UX #338, ``beadloom-rq15``. Every step runs the real commands through the
CLI — ``reindex`` and ``lint --strict`` — over a copy of the monorepo fixture taken from the
checkout the package under test ships from. The fixture's ``fsd-layers`` rule is the last
rule of its rules file, so a key appended to the file belongs to that rule.
"""

from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.package_under_test import SHIPPED_FROM

if TYPE_CHECKING:
    from pathlib import Path

#: The spec files and their code are TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../graph/rule-engine/a_layer_rule_includes_or_excludes_test_edges.feature")

#: The suffix a fixture file named like one of this repository's tests is stored under.
_STORED_SUFFIX = ".fixture"
RULES = ".beadloom/_graph/rules.yml"
PANEL_SPEC = "frontend/src/widgets/kpi-panel/ui/KpiPanel.spec.ts"
#: The last line of the fixture's `fsd-layers` rule, the last rule of the file.
_FSD_LAST_LINE = "    edge_kind: depends_on\n"


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _commit(root: Path, message: str) -> None:
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", message)


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "project"}


@given("the monorepo fixture indexed and committed")
def _the_fixture(world: dict[str, Any]) -> None:
    root = world["root"]
    shutil.copytree(SHIPPED_FROM / "tests" / "fixtures" / "monorepo", root)
    for stored in sorted(root.rglob(f"*{_STORED_SUFFIX}")):
        stored.rename(stored.with_name(stored.name.removesuffix(_STORED_SUFFIX)))
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    _commit(root, "the fixture")
    result = _cli(root, "reindex", "--full")
    assert result.exit_code == 0, result.output


def _declare_test_edges(root: Path, value: str) -> None:
    rules = root / RULES
    text = rules.read_text(encoding="utf-8")
    assert text.endswith(_FSD_LAST_LINE), "fsd-layers is no longer the file's last rule"
    rules.write_text(text + f"    test_edges: {value}\n", encoding="utf-8")


@given(parsers.parse("fsd-layers declares test_edges {value}"))
@when(parsers.parse("fsd-layers declares test_edges {value}"))
def _declares(world: dict[str, Any], value: str) -> None:
    _declare_test_edges(world["root"], value)


@given("the KPI panel's spec file imports the app styles")
def _spec_imports_styles(world: dict[str, Any]) -> None:
    root = world["root"]
    spec = root / PANEL_SPEC
    spec.write_text(
        spec.read_text(encoding="utf-8").replace(
            "import { kpiLine } from './KpiPanel'\n",
            "import { kpiLine } from './KpiPanel'\nimport { metricColour } from '@/app/styles'\n",
        ),
        encoding="utf-8",
    )
    assert "@/app/styles" in spec.read_text(encoding="utf-8")
    _commit(root, "the panel's spec reads a colour")
    result = _cli(root, "reindex")
    assert result.exit_code == 0, result.output


@when("the project is linted")
def _lint(world: dict[str, Any]) -> None:
    root = world["root"]
    world["lint"] = _cli(root, "lint", "--strict", "--format", "json")


def _population(world: dict[str, Any], rule: str) -> dict[str, Any]:
    result = world["lint"]
    assert result.exit_code in (0, 1), result.output
    summary = json.loads(result.stdout)["summary"]
    found = [p for p in summary["layer_populations"] if p["rule"] == rule]
    assert len(found) == 1, summary["layer_populations"]
    return dict(found[0])


@then(
    parsers.parse(
        "{rule} judged {evaluated:d} of {total:d} live depends_on edges, "
        "{from_tests:d} from tests only, {excluded:d} excluded"
    )
)
def _judged(
    world: dict[str, Any], rule: str, evaluated: int, total: int, from_tests: int, excluded: int
) -> None:
    population = _population(world, rule)
    assert (
        population["evaluated"],
        population["total"],
        population["from_tests"],
        population["excluded_tests"],
    ) == (evaluated, total, from_tests, excluded)
    plain = _cli(world["root"], "lint", "--strict", "--format", "rich").output
    assert (
        f"{rule} judged {evaluated} of {total} live depends_on edge(s), "
        f"{from_tests} from tests only, {excluded} test edge(s) excluded"
    ) in plain, plain


@then(parsers.parse("the edge from {src} to {dst} is still in the graph"))
def _still_in_graph(world: dict[str, Any], src: str, dst: str) -> None:
    with sqlite3.connect(world["root"] / ".beadloom" / "beadloom.db") as conn:
        row = conn.execute(
            "SELECT from_tests FROM edges WHERE src_ref_id = ? AND dst_ref_id = ? "
            "AND kind = 'depends_on'",
            (src, dst),
        ).fetchone()
    assert row == (1,)


@then(parsers.parse("lint exits 1 with fsd-layers finding against {src} to {dst}"))
def _finding(world: dict[str, Any], src: str, dst: str) -> None:
    result = world["lint"]
    assert result.exit_code == 1, result.output
    violations = json.loads(result.stdout)["violations"]
    found = [
        v
        for v in violations
        if v["rule_name"] == "fsd-layers" and (v["from_ref_id"], v["to_ref_id"]) == (src, dst)
    ]
    assert found, violations


@then("lint exits 0")
def _exits_zero(world: dict[str, Any]) -> None:
    result = world["lint"]
    assert result.exit_code == 0, result.output


@then("lint fails naming fsd-layers and the values include and exclude")
def _load_error(world: dict[str, Any]) -> None:
    result = world["lint"]
    assert result.exit_code != 0, result.output
    assert "fsd-layers" in result.output
    assert "include" in result.output
    assert "exclude" in result.output
    assert "sometimes" in result.output
