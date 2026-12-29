"""Host-side fixture for neutral roadmap and issue record tests."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from beadloom.application.work.project_model import Outcome
from beadloom.application.work.project_records import ProjectBook
from beadloom.application.work.transfer_model import Issue

if TYPE_CHECKING:
    from tests.support.plan_authority import PlanningRig


def book(rig: PlanningRig, key: str = "ORD-17") -> ProjectBook:
    controls = replace(rig.controls, binding=replace(rig.controls.binding, key=key))
    for name in ("transitions", "integration", "isolation"):
        item = getattr(controls, name)
        setattr(
            controls,
            name,
            replace(item, observation=replace(item.observation, subject=controls.binding)),
        )
    return ProjectBook(
        rig.journal,
        controls.channel(),
        outcomes=(
            Outcome("accurate-order-counts", "Accurate totals", "P0", "owner-1"),
            Outcome("delivery", "Delivery windows", "P1", "owner-2"),
        ),
        resolve=lambda key, issue, candidate: (
            "test environment" if issue.evidence_id.startswith("verified-") else None
        ),
        findings=lambda key, candidate: frozenset(),
        verify=lambda decision: decision.evidence.startswith("verified-"),
        permit=lambda action, subject: subject == key,
    )


def problem(number: int | None = None) -> Issue:
    return Issue(
        summary="Refunds excluded",
        surface="Order report",
        observed="0",
        expected="1",
        impact="Under-counted orders",
        severity="high",
        evidence_id="verified-regression",
        number=number,
    )
