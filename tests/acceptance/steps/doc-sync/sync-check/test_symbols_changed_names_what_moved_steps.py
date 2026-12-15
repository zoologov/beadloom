"""Steps for `doc-sync/sync-check/symbols_changed_names_what_moved.feature`.

BDL-083 S4, BDL-UX #346, ``beadloom-qvmp``. Every step runs the real commands through
the CLI — ``reindex``, ``sync-update`` and ``sync-check`` in both its JSON and its plain
shape — over a copy of the monorepo fixture taken from the checkout the package under
test ships from. The copy reproduces the entry's measurement: the metric entity's two
TypeScript files annotated with the entity's ``ref_id`` and attested, then a new exported
function in the model and a line in the document naming it, one ``reindex`` and three
``sync-check`` runs.

The re-attestation the last scenario runs is read from the line ``sync-check`` printed,
so the scenario holds the printed instruction to the command it names.
"""

from __future__ import annotations

import json
import re
import shlex
import shutil
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main
from tests.support.package_under_test import SHIPPED_FROM

if TYPE_CHECKING:
    from pathlib import Path

#: The annotations sit in TypeScript files, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../doc-sync/sync-check/symbols_changed_names_what_moved.feature")

REF = "entities-metric"
ENTITY = "frontend/src/entities/metric"
MODEL = f"{ENTITY}/model/metric.ts"
INDEX = f"{ENTITY}/index.ts"
DOC = "docs/frontend/entities-metric.md"
NEW_FUNCTION = "under"
RUNS = 3

#: The suffix a fixture file named like one of this repository's tests is stored under.
_STORED_SUFFIX = ".fixture"

#: The command a plain ``symbols_changed`` line names, in backticks.
_REATTEST = re.compile(r"`(beadloom sync-update [^`]*--yes[^`]*)`")


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "project", "runs": []}


@given("the monorepo fixture with the metric entity's two files annotated and attested")
def _the_fixture(world: dict[str, Any]) -> None:
    root = world["root"]
    shutil.copytree(SHIPPED_FROM / "tests" / "fixtures" / "monorepo", root)
    for stored in sorted(root.rglob(f"*{_STORED_SUFFIX}")):
        stored.rename(stored.with_name(stored.name.removesuffix(_STORED_SUFFIX)))
    for rel in (INDEX, MODEL):
        path = root / rel
        path.write_text(
            f"// beadloom:component={REF}\n" + path.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "the entity annotated")
    assert _cli(root, "reindex", "--full").exit_code == 0
    assert _cli(root, "sync-update", REF, "--yes", "--all-pairs").exit_code == 0


@when("the model gains an exported function the document then names")
def _the_edit(world: dict[str, Any]) -> None:
    root = world["root"]
    with (root / MODEL).open("a", encoding="utf-8") as model:
        model.write(
            f"\nexport function {NEW_FUNCTION}(metric: Metric): boolean {{\n"
            "  return metric.value < metric.target\n}\n"
        )
    with (root / DOC).open("a", encoding="utf-8") as doc:
        doc.write(f"- `{NEW_FUNCTION}`: says whether the value is below its target.\n")


@when("the index is rebuilt and sync-check runs three times")
def _three_runs(world: dict[str, Any]) -> None:
    root = world["root"]
    assert _cli(root, "reindex").exit_code == 0
    for _ in range(RUNS):
        as_json = _cli(root, "sync-check", "--json")
        plain = _cli(root, "sync-check")
        world["runs"].append((json.loads(as_json.stdout), plain.output))


@when("the re-attestation the line names is run")
def _reattest(world: dict[str, Any]) -> None:
    _, plain = world["runs"][-1]
    named = _REATTEST.search(_model_line(plain))
    assert named, _model_line(plain)
    argv = shlex.split(named.group(1))
    assert argv[:2] == ["beadloom", "sync-update"]
    result = _cli(world["root"], *argv[1:])
    assert result.exit_code == 0, result.output


def _entity_pairs(report: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        str(p["code_path"]): p for p in report["pairs"] if p["ref_id"] == REF and p["code_path"]
    }


def _model_line(plain: str) -> str:
    lines = [ln for ln in plain.splitlines() if f"<-> {MODEL}" in ln]
    assert len(lines) == 1, plain
    return lines[0]


@then("every run reports the model's pair stale on symbols_changed naming the function")
def _model_stale(world: dict[str, Any]) -> None:
    assert len(world["runs"]) == RUNS
    for report, plain in world["runs"]:
        model = _entity_pairs(report)[MODEL]
        assert (model["status"], model["reason"]) == ("stale", "symbols_changed")
        assert NEW_FUNCTION in model.get("details", "")
        assert NEW_FUNCTION in _model_line(plain)


@then("the model's line says a document edit does not clear it and names the re-attestation")
def _model_line_names_the_action(world: dict[str, Any]) -> None:
    for _, plain in world["runs"]:
        line = _model_line(plain)
        assert "does not clear" in line
        assert f"`beadloom sync-update {REF} --yes" in line


@then("the entity's index pair is not verified because a sibling moved, naming the model")
def _index_sibling(world: dict[str, Any]) -> None:
    for report, plain in world["runs"]:
        index = _entity_pairs(report)[INDEX]
        assert (index["status"], index["reason"]) == ("unverified", "sibling_symbols_changed")
        assert index.get("details") == "metric.ts"
        lines = [ln for ln in plain.splitlines() if f"<-> {INDEX}" in ln]
        assert len(lines) == 1
        assert lines[0].startswith("  [not verified]")
        assert "metric.ts" in lines[0]


@then("no pair of the entity other than the model's is stale")
def _only_the_model_stale(world: dict[str, Any]) -> None:
    for report, _ in world["runs"]:
        stale = sorted(p for p, row in _entity_pairs(report).items() if row["status"] == "stale")
        assert stale == [MODEL]


@then("sync-check reports every pair of the entity ok")
def _all_ok(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check", "--json")
    statuses = {p: row["status"] for p, row in _entity_pairs(json.loads(result.stdout)).items()}
    assert statuses
    assert set(statuses.values()) == {"ok"}, statuses
