"""Steps for a plan finding its work item by the parent-child edge (BDL-UX #458).

The command is run for real over a real graph index; only the ``bd`` seam is
replaced, by :class:`~tests.support.work_item_census.EdgeTracker`.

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
from tests.support.running_bead_plans import a_measured_project
from tests.support.work_item_census import EdgeTracker

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/wave-plan/a_plan_finds_its_work_item_by_the_parent_edge.feature")


@pytest.fixture()
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    monkeypatch.setattr("beadloom.services.bd_seam.run_bd", EdgeTracker(), raising=True)
    return {"root": tmp_path}


@given("the tracker BDL-UX 458 was measured on")
def given_measured_tracker(world: dict[str, Any]) -> None:
    world["project"] = a_measured_project(world["root"])


@when(parsers.re(r"the plan is asked about the beads (?P<beads>.+)"))
def when_asked(world: dict[str, Any], beads: str) -> None:
    ids = re.findall(r'"([^"]+)"', beads)
    project = str(world["project"])
    human = CliRunner().invoke(main, ["waves", *ids, "--project", project])
    as_json = CliRunner().invoke(main, ["waves", *ids, "--json", "--project", project])
    assert human.exit_code in (0, 1), human.output
    world["lines"] = human.stdout.splitlines()
    world["payload"] = json.loads(as_json.stdout)


@then(parsers.parse('the plan\'s population is held against "{work_item}"'))
def then_population(world: dict[str, Any], work_item: str) -> None:
    assert world["payload"]["population"]["work_item"] == work_item
    assert any(f"under {work_item} are ready)" in line for line in world["lines"])


@then(parsers.parse('the plan is compared against the running beads "{running}"'))
def then_running(world: dict[str, Any], running: str) -> None:
    assert world["payload"]["running"]["compared"] == running.split(", ")
    assert "running work not compared" not in world["lines"][0]


@then(parsers.parse('the plan names its beads "{beads}"'))
def then_named(world: dict[str, Any], beads: str) -> None:
    planned = sorted(bead for wave in world["payload"]["waves"] for bead in wave["beads"])
    assert planned == beads.split(", ")


@then(parsers.parse('no line of the plan speaks of a bead under "{bead}"'))
def then_not_a_work_item(world: dict[str, Any], bead: str) -> None:
    assert not [line for line in world["lines"] if f"under {bead}" in line]
