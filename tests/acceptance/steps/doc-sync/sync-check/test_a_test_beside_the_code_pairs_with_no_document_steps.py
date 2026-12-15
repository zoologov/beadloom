"""Steps for `doc-sync/sync-check/a_test_beside_the_code_pairs_with_no_document.feature`.

BDL-083 S4, BDL-UX #349, ``beadloom-fvi6``. Every step runs the real commands through the
CLI — ``reindex``, ``sync-check`` and ``sync-update`` — over a copy of the monorepo fixture
taken from the checkout the package under test ships from. The fixture declares
``tests.beside_code: true`` and holds ``KpiPanel.spec.ts`` beside ``KpiPanel.ts`` under the
``widgets-kpi-panel`` node, the layout the entry was measured on.
"""

from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main
from tests.support.package_under_test import SHIPPED_FROM

if TYPE_CHECKING:
    from pathlib import Path

#: The spec file and its code are TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../doc-sync/sync-check/a_test_beside_the_code_pairs_with_no_document.feature")

REF = "widgets-kpi-panel"
PANEL = "frontend/src/widgets/kpi-panel/ui"
SPEC = f"{PANEL}/KpiPanel.spec.ts"
CODE = f"{PANEL}/KpiPanel.ts"
DOC = "frontend/widgets-kpi-panel.md"

#: The suffix a fixture file named like one of this repository's tests is stored under.
_STORED_SUFFIX = ".fixture"
#: The prefix each attested pair is printed under.
_ATTESTED_PREFIX = "  attested: "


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
    assert _cli(root, "reindex", "--full").exit_code == 0


@when("one expectation is added to the KPI panel's spec file and the index is rebuilt")
def _the_spec_edit(world: dict[str, Any]) -> None:
    root = world["root"]
    with (root / SPEC).open("a", encoding="utf-8") as spec:
        spec.write(
            "\nit('marks a metric below target as not met', () => {\n"
            "  expect(kpiLine({ name: 'uploads', value: 5, target: 10 }))"
            ".toBe('uploads 50% not met')\n})\n"
        )
    _commit(root, "one more expectation")
    assert _cli(root, "reindex").exit_code == 0


@when("the KPI panel's code changes and the index is rebuilt")
def _the_code_edit(world: dict[str, Any]) -> None:
    root = world["root"]
    with (root / CODE).open("a", encoding="utf-8") as code:
        code.write("\n// the share is rounded down\n")
    _commit(root, "a comment in the panel")
    assert _cli(root, "reindex").exit_code == 0


@when("the KPI panel's document is attested with --pair")
def _attest(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-update", REF, "--yes", "--pair", DOC)
    assert result.exit_code == 0, result.output
    world["attest_output"] = result.output


@then("sync-check exits 0")
def _exits_zero(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check")
    assert result.exit_code == 0, result.output


@then("no pair and no untracked file of the KPI panel names the spec file")
def _spec_unpaired(world: dict[str, Any]) -> None:
    report = json.loads(_cli(world["root"], "sync-check", "--json").stdout)
    rows = [p for p in report["pairs"] if p["ref_id"] == REF]
    assert rows
    assert not [p for p in rows if p["code_path"] == SPEC]
    assert not [p for p in rows if "KpiPanel.spec.ts" in str(p.get("details", ""))]
    assert {p["code_path"] for p in rows} >= {CODE}


@then("the spec file is still bound to the KPI panel as its test")
def _spec_bound(world: dict[str, Any]) -> None:
    db = world["root"] / ".beadloom" / "beadloom.db"
    with sqlite3.connect(db) as conn:
        row = conn.execute("SELECT ref_id FROM test_files WHERE path = ?", (SPEC,)).fetchone()
    assert row == (REF,)


@then("the output names each pair it attested, one per line, as many as it counted")
def _names_each(world: dict[str, Any]) -> None:
    output = world["attest_output"]
    named = [
        ln.removeprefix(_ATTESTED_PREFIX)
        for ln in output.splitlines()
        if ln.startswith(_ATTESTED_PREFIX)
    ]
    assert f"Re-baselined {REF}: attested {len(named)} pair(s)." in output, output
    assert named
    assert f"{DOC} <-> {CODE}" in named
    world["named"] = named


@then("the spec file is not among them")
def _spec_not_named(world: dict[str, Any]) -> None:
    assert not [pair for pair in world["named"] if SPEC in pair]
