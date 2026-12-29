"""Fresh application sessions share only the private journal and host-owned sources."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.plan_authority import planning_rig

from beadloom.application.work.plan_model import PlanningError

if TYPE_CHECKING:
    from pathlib import Path

    from tests.support.plan_authority import PlanningRig

    from beadloom.application.work.plan_model import PlanReceipt, PlanRequest, PlanView

scenarios("../../../application/work-flow/plan_recovery.feature")


@dataclass(frozen=True)
class Final:
    request: PlanRequest
    receipt: PlanReceipt
    view: PlanView


@given(parsers.parse("an isolated {kind} planning session"), target_fixture="rig")
def _session(tmp_path: Path, kind: str) -> PlanningRig:
    return planning_rig(tmp_path, kind)


@when(
    parsers.parse("the host approves {stages} and restarts after every decision"),
    target_fixture="final",
)
def _approve(rig: PlanningRig, stages: str) -> Final:
    for stage in stages.split(","):
        service = rig.service()
        assert service.inspect().next_stage == stage
        service.apply(rig.draft(service, stage, "submit-" + stage))
        assert "create" not in service.inspect().actions
        request = rig.approve(service, stage, "approve-" + stage)
        receipt = service.apply(request)
    return Final(request, receipt, service.inspect())


@then("the complete chain authorises exactly the submitted graph")
def _authorise(rig: PlanningRig, final: Final) -> None:
    service = rig.service()
    current = service.inspect()
    assert current.version == final.receipt.version
    assert current.approvals[-1].digest == final.receipt.digest
    plan = service.authorise_creation(current, final.receipt.digest)
    assert plan == rig.artifacts[final.receipt.stage]


@then("no tracker assignment has yet been created")
def _unallocated(rig: PlanningRig) -> None:
    assert not (rig.controls.root / ".beads").exists()


@when("the BRIEF changes after approval")
def _edit(rig: PlanningRig) -> None:
    rig.artifacts["brief"] = replace(rig.artifacts["brief"], documents=(("BRIEF", b"new scope"),))


@then("the old receipt remains historical and allocation needs a new decision")
def _replay(rig: PlanningRig, final: Final) -> None:
    service = rig.service()
    assert service.apply(final.request) == final.receipt
    with pytest.raises(PlanningError, match="approval_changed"):
        service.authorise_creation(final.view, final.receipt.digest)
    assert service.inspect().next_stage == "brief"
    assert "create" not in service.inspect().actions
