"""Run the three-control matrix without a native agent, hook or credential."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.flow_controls import control_rig

from beadloom.application.work.protection import assess

if TYPE_CHECKING:
    from pathlib import Path

    from tests.support.flow_controls import ControlRig

    from beadloom.application.work.protection import Assessment

scenarios("../../../application/work-flow/control_preflight.feature")


@given("a planning assignment with a bound host", target_fixture="rig")
def _host(tmp_path: Path) -> ControlRig:
    return control_rig(tmp_path)


@given(
    parsers.parse(
        "observations for transitions {transitions}, integration {integration} "
        "and isolation {isolation}"
    )
)
def _observations(rig: ControlRig, transitions: str, integration: str, isolation: str) -> None:
    if transitions == "no":
        rig.transitions = None
    if integration == "no":
        rig.integration = None
    if isolation == "no":
        rig.isolation = None


@when("the authority evaluates the host prerequisites", target_fixture="result")
def _assess(rig: ControlRig) -> Assessment:
    return assess(rig.channel())


@then(parsers.parse("preflight is {decision} and no project file is created"))
def _result(rig: ControlRig, result: Assessment, decision: str) -> None:
    assert decision == ("eligible" if result.eligible else "blocked")
    assert not (rig.root / "development").exists()
    assert not (rig.root / ".beads").exists()
