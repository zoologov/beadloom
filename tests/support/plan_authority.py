"""An isolated project with a private journal and independent decision source."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.application.work.catalog import templates
from beadloom.application.work.plan_model import (
    Artifact,
    DecisionProof,
    Delivery,
    PlanNode,
    PlanRequest,
    Ruling,
    Submission,
)
from beadloom.application.work.planning import Planner
from beadloom.infrastructure.work_host.journal import Journal
from tests.support.flow_controls import control_rig

if TYPE_CHECKING:
    from pathlib import Path

    from tests.support.flow_controls import ControlRig


@dataclass
class PlanningRig:
    controls: ControlRig
    journal: Journal
    artifacts: dict[str, Artifact]
    decisions: dict[str, DecisionProof]

    def service(self) -> Planner:
        return Planner(
            self.journal,
            self.controls.channel(),
            owner="shop-owner",
            artifact=self.artifacts.get,
            decision=self.decisions.get,
            permissions=lambda _: frozenset({"submit_plan", "decide_plan", "create"}),
        )

    def request(self, service: Planner, body: Submission | Ruling, token: str) -> PlanRequest:
        view = service.inspect()
        return PlanRequest(
            project="shop",
            authority_epoch="epoch-1",
            key="ORD-17",
            request_id=token,
            expected_version=view.version,
            context_receipt=view.context_receipt,
            body=body,
        )

    def draft(self, service: Planner, stage: str, token: str) -> PlanRequest:
        digest = service.digest(stage)
        return self.request(service, Submission(stage, stage, digest), token)

    def approve(
        self, service: Planner, stage: str, token: str, decision: str = "approve"
    ) -> PlanRequest:
        digest = service.inspect().draft.digest
        self.decisions[token] = DecisionProof(
            project="shop",
            key="ORD-17",
            stage=stage,
            digest=digest,
            decision=decision,
            owner="shop-owner",
            reference=token,
        )
        return self.request(service, Ruling(stage, digest, decision, token), token)


def planning_rig(root: Path, kind: str = "task", *, issue_log: bool = False) -> PlanningRig:
    controls = control_rig(root, issue_log=issue_log)
    journal = Journal.initialise(root.resolve() / "private", "shop", "epoch-1")
    stages = {
        "scope": ("SCOPE",),
        "prd": ("PRD",),
        "rfc": ("RFC",),
        "context_plan": ("CONTEXT", "PLAN"),
        "brief": ("BRIEF",),
    }
    roles = ("dev", "test", "review", "tech-writer")
    graph = tuple(
        PlanNode(role, role, ("orders",), (roles[i - 1],) if i else ())
        for i, role in enumerate(roles)
    )
    delivery = Delivery(
        goal="Count all orders.",
        acceptance=("Keep repeated IDs.",),
        constraints=(),
        allowed_paths=("src/orders.py",),
        required_checks=("regression",),
    )
    specs = templates()
    artifacts = {
        name: Artifact(
            key="ORD-17",
            stage=name,
            kind=kind,
            outcome="accurate-order-counts",
            refs=("orders",),
            issues=(42,),
            documents=tuple((doc, specs.get(doc, "SCOPE original").encode()) for doc in docs),
            graph=graph if name in ("brief", "context_plan") else (),
            delivery=delivery if name in ("brief", "context_plan") else None,
        )
        for name, docs in stages.items()
    }
    return PlanningRig(controls, journal, artifacts, {})
