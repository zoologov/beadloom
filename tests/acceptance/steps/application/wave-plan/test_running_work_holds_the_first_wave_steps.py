"""Steps for a bead serialised against running work, over the plans #453 measured.

The command is run for real over a real graph index; only the ``bd`` seam is
replaced, by :class:`~tests.support.running_bead_plans.MeasuredTracker`.

The module is named ``test_*`` so default pytest collection picks the scenarios up.
"""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.running_bead_plans import (
    IN_PROGRESS,
    MeasuredTracker,
    a_measured_project,
)

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/wave-plan/running_work_holds_the_first_wave.feature")


@pytest.fixture()
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    tracker = MeasuredTracker()
    monkeypatch.setattr("beadloom.services.bd_seam.run_bd", tracker, raising=True)
    return {"tracker": tracker, "root": tmp_path}


@given("the project and the three beads BDL-UX 453 was measured on")
def given_measured_project(world: dict[str, Any]) -> None:
    world["project"] = a_measured_project(world["root"])


@given(parsers.parse('the bead "{bead}" is in progress'))
def given_in_progress(world: dict[str, Any], bead: str) -> None:
    world["tracker"].statuses[bead] = IN_PROGRESS


@when(parsers.re(r"the plan is asked about the measured beads (?P<beads>.+)"))
def when_asked(world: dict[str, Any], beads: str) -> None:
    ids = re.findall(r'"([^"]+)"', beads)
    project = str(world["project"])
    human = CliRunner().invoke(main, ["waves", *ids, "--project", project])
    as_json = CliRunner().invoke(main, ["waves", *ids, "--json", "--project", project])
    assert human.exit_code in (0, 1), human.output
    world["lines"] = human.stdout.splitlines()
    world["payload"] = json.loads(as_json.stdout)


@then(parsers.parse('the plan\'s first line begins "{prefix}"'))
def then_first_line(world: dict[str, Any], prefix: str) -> None:
    assert world["lines"][0].startswith(prefix), world["lines"][0]


@then(parsers.parse('wave 1 holds no bead of the plan and names "{running}" as in progress'))
def then_running_wave(world: dict[str, Any], running: str) -> None:
    lines: list[str] = world["lines"]
    first = lines.index("Wave 1: no bead of this plan")
    assert lines[first + 1] == f"  in progress, not in this plan: {running}"
    assert all(wave["index"] != 1 for wave in world["payload"]["waves"])


@then(
    parsers.parse(
        '"{first}" is placed in wave {first_wave:d} and "{second}" in wave {second_wave:d}'
    )
)
def then_placed(
    world: dict[str, Any], first: str, first_wave: int, second: str, second_wave: int
) -> None:
    placed = {bead: wave["index"] for wave in world["payload"]["waves"] for bead in wave["beads"]}
    assert placed == {first: first_wave, second: second_wave}
    assert f"Wave {first_wave}: {first}" in world["lines"]
    assert f"Wave {second_wave}: {second}" in world["lines"]


@then("the serialisations against running work follow the plan's own, in the plan's words")
def then_running_rows(world: dict[str, Any]) -> None:
    lines: list[str] = world["lines"]
    own = lines.index("Serialised because:")
    assert lines[own + 1 : own + 6] == [
        "  beadloom-3x0f | beadloom-tek4 — shared_node: sync-check",
        "",
        "Serialised against running work:",
        "  beadloom-3x0f | beadloom-m0eg — shared_node: axes-section",
        "  beadloom-m0eg | beadloom-tek4 — shared_node: cli",
    ]


@then(parsers.parse('the plan serialises "{row}"'))
def then_plan_row(world: dict[str, Any], row: str) -> None:
    lines: list[str] = world["lines"]
    own = lines.index("Serialised because:")
    assert lines[own + 1] == f"  {row}"
    assert "Serialised against running work:" not in lines
