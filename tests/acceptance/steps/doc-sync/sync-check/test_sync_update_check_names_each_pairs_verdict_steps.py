"""Steps for `doc-sync/sync-check/sync_update_check_names_each_pairs_verdict.feature`.

BDL-083 S4, BDL-UX #394, ``beadloom-9r6o``. Every step runs the real commands through the CLI
— ``sync-check`` and ``sync-update <ref> --check`` — over
:mod:`tests.support.every_verdict_project`, where each verdict is produced the way an adopter
produces it.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../doc-sync/sync-check/sync_update_check_names_each_pairs_verdict.feature")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _rows(output: str) -> list[str]:
    return [line for line in output.splitlines() if line.startswith("  [")]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a project holding one node in each verdict sync-check prints")
def _the_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@when(parsers.parse("sync-update --check is run over the node in {verdict}"))
def _check_the_node(world: dict[str, Any], verdict: str) -> None:
    ref_id = project.REFS[verdict]
    result = _cli(world["root"], "sync-update", ref_id, "--check")
    assert result.exit_code == 0, result.output
    world["ref_id"] = ref_id
    world["output"] = result.output


@then("its rows are the rows sync-check prints for that node")
def _the_sync_check_rows(world: dict[str, Any]) -> None:
    ref_id = world["ref_id"]
    printed = _rows(_cli(world["root"], "sync-check").output)
    expected = [row for row in printed if f"] {ref_id}: " in row]
    assert expected, printed
    assert _rows(world["output"]) == expected, world["output"]


@then(parsers.parse("a row is marked {marker}"))
def _a_row_marked(world: dict[str, Any], marker: str) -> None:
    prefix = f"  {marker} {world['ref_id']}: "
    assert any(row.startswith(prefix) for row in _rows(world["output"])), world["output"]


@then(parsers.parse("its closing line counts 1 {verdict}"))
def _the_closing_line(world: dict[str, Any], verdict: str) -> None:
    lead = f"Sync check of {world['ref_id']}: "
    lines = [line for line in world["output"].splitlines() if line.startswith(lead)]
    assert len(lines) == 1, world["output"]
    clause = lines[0].split(" row(s): ", 1)[1].split(";", 1)[0]
    counts = {name: int(count) for count, name in re.findall(r"(\d+) (\w+)", clause)}
    assert counts[verdict] == 1, lines[0]
    assert "measured by beadloom" in lines[0], lines[0]


@then("no row is marked [ok]")
def _no_ok_row(world: dict[str, Any]) -> None:
    assert "[ok]" not in world["output"], world["output"]
