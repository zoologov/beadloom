"""Disposable planning sources, independent tracker and project-record observer."""

from __future__ import annotations

import copy
import sqlite3
from contextlib import closing
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from beadloom.application.work.activation import activate
from beadloom.application.work.authority import Decision
from beadloom.application.work.plan_model import Delivery
from beadloom.application.work.tracker import ProjectChange, TrackerError, WorkflowPorts
from beadloom.infrastructure.db import create_schema
from beadloom.infrastructure.work_host.journal import ABSENT
from tests.support.in_memory_graph import add_node
from tests.support.plan_authority import planning_rig

if TYPE_CHECKING:
    from pathlib import Path

    from beadloom.application.work.tracker import NewTask
    from tests.support.plan_authority import PlanningRig


@dataclass
class MemoryTracker:
    identity: str = "authority-1"
    rows: list[dict] = field(default_factory=list)
    events: list[str] = field(default_factory=list)
    unavailable: bool = False
    lose_after: str = ""
    partial: bool = False

    def _complete(self, step: str) -> None:
        self.events.append(step)
        if self.lose_after == step:
            self.lose_after = ""
            raise ConnectionError("response interrupted")

    def read(self) -> list[dict]:
        if self.unavailable:
            raise TrackerError("tracker_offline")
        return copy.deepcopy(self.rows)

    def ready(self) -> set[str]:
        return {row["id"] for row in self.rows if row["status"] == "open"}

    def allocate(self, nodes: tuple[NewTask, ...]) -> dict[str, str]:
        ids = {n.key: f"shop-{len(self.rows) + i + 1}" for i, n in enumerate(nodes)}
        for n in nodes:
            edges = [{"type": "blocks", "depends_on_id": ids[dep]} for dep in n.depends_on]
            if n.parent:
                edges.append({"type": "parent-child", "depends_on_id": n.parent})
            self.rows.append(
                {
                    "id": ids[n.key],
                    "status": "open",
                    "issue_type": n.kind,
                    "title": n.title,
                    "description": n.description,
                    "metadata": dict(n.metadata),
                    "dependencies": edges,
                }
            )
            if self.partial:
                self.partial = False
                raise ConnectionError("only the first record reached the tracker")
        self._complete("allocate")
        return ids

    def _task(self, task: str) -> dict:
        return next(row for row in self.rows if row["id"] == task)

    def link(self, task: str, blocker: str) -> None:
        self._task(task)["dependencies"].append({"type": "blocks", "depends_on_id": blocker})
        self._complete("link")

    def assign(self, task: str, owner: str, marker: str, *, claim: bool) -> None:
        row = self._task(task)
        if claim and row.get("assignee"):
            raise TrackerError("already_claimed")
        row.update(status="in_progress", assignee=owner)
        row["metadata"]["beadloom_effect"] = marker
        self._complete("claim" if claim else "accept")

    def transition(self, task, marker, *, closed):
        row = self._task(task)
        row["metadata"]["beadloom_effect"] = marker
        row["status"] = "closed" if closed else "open"
        if not closed:
            row.pop("assignee", None)
        self._complete("close" if closed else "reopen")

    def comments(self, task: str) -> tuple[str, ...]:
        return tuple(self._task(task).get("messages", []))

    def comment(self, task: str, text: str) -> None:
        self._task(task).setdefault("messages", []).append(text)
        self._complete("comment")


@dataclass
class Records:
    confirmed: dict[str, ProjectChange] = field(default_factory=dict)
    fail: bool = False

    def preflight(self, tx, change):
        pass

    def report(self, tx, key):
        from beadloom.application.work.project_model import Report

        return Report(
            next(c.issues for c in self.confirmed.values() if c.key == key), (), "observed"
        )

    def observe(self, tx, token: str, change: ProjectChange):
        if token not in self.confirmed:
            return ABSENT
        return token if self.confirmed[token] == change else None

    def publish(self, tx, token: str, change: ProjectChange, authorise) -> None:
        if self.fail:
            raise OSError("projection failed")
        assert token not in self.confirmed
        self.confirmed[token] = change


@dataclass
class Fixture:
    rig: PlanningRig
    tracker: MemoryTracker = field(default_factory=MemoryTracker)
    records: Records = field(default_factory=Records)
    settled: bool = True

    def ports(self):
        return WorkflowPorts(self.tracker, self.records, lambda _: self.settled)

    @property
    def folder(self):
        return self.rig.controls.root / "development/docs/features/ORD-17"

    def activate(self, request_id="create-1"):
        planner = self.rig.service()
        view = planner.inspect()
        return activate(planner, view, view.approvals[-1].digest, request_id, self.ports())


def prepared(
    tmp_path: Path,
    kind: str = "task",
    *,
    versioned: bool = False,
    issue_log: bool = False,
    issues: tuple[int, ...] = (42,),
    extra_dev: bool = False,
    approve: bool = True,
) -> Fixture:
    rig = planning_rig(tmp_path, kind, issue_log=issue_log)
    if versioned:
        from tests.support.committed_project import commit_project

        root = rig.controls.root
        (root / "src").mkdir()
        (root / "src/orders.py").write_text(
            "def count(rows): return len(rows)\n", encoding="utf-8"
        )
        base = "git:" + commit_project(root)
        controls = rig.controls
        binding = replace(controls.binding, base=base)
        controls.binding = binding
        for name in ("transitions", "integration", "isolation"):
            item = getattr(controls, name)
            item = replace(item, observation=replace(item.observation, subject=binding))
            if name == "integration":
                item = replace(item, head=base)
            setattr(controls, name, item)
    with closing(sqlite3.connect(rig.controls.root / ".beadloom/beadloom.db")) as db:
        create_schema(db)
        add_node(db, "orders", "feature")
        db.commit()
    axes = (
        b"| Axis | Node | Sites | Owns unread | In scope | Why |\n"
        b"|---|---|---|---|---|---|\n"
        b"| branches | orders | observed | none | yes | approved |\n"
        b"\n## Intent\nKeep every row except cancelled orders.\n"
    )
    terminal = "brief" if kind == "task" else "context_plan"
    stage = "brief" if kind == "task" else "rfc"
    spec = rig.artifacts[stage]
    name, template = spec.documents[0]
    body = template.replace(b"## Axes\n\n", b"## Axes\n\n" + axes)
    rig.artifacts[stage] = replace(spec, documents=((name, body),))
    rig.artifacts[terminal] = replace(
        rig.artifacts[terminal],
        delivery=Delivery(
            goal="Count rows except cancelled orders.",
            acceptance=("Keep repeated IDs.",),
            constraints=("No signature change.",),
            allowed_paths=("src/orders.py", "tests/test_orders.py"),
            required_checks=("regression", "suite"),
            decisions=(
                Decision("D1", "Keep repeated IDs.", "Imports reuse IDs.", "shop-owner", "scope"),
            ),
        ),
    )
    if extra_dev:
        from beadloom.application.work.plan_model import PlanNode

        plan = rig.artifacts[terminal]
        graph = tuple(
            replace(n, depends_on=(*n.depends_on, "second")) if n.role == "test" else n
            for n in plan.graph
        )
        rig.artifacts[terminal] = replace(
            plan, graph=(*graph, PlanNode("second", "dev", ("orders",), ()))
        )
    service = rig.service()
    for name in ("scope", "brief") if kind == "task" else ("scope", "prd", "rfc", "context_plan"):
        rig.artifacts[name] = replace(rig.artifacts[name], issues=issues)
        if not approve:
            continue
        service.apply(rig.draft(service, name, "submit-" + name))
        service.apply(rig.approve(service, name, "approve-" + name))
    return Fixture(rig)


@dataclass
class Workspaces:
    frozen: dict = field(default_factory=dict)
    available: bool = True
    candidate_ok: bool = True

    def verify(self, binding, candidate, approval):
        if not self.candidate_ok:
            return None
        from beadloom.application.work.authority import Evidence
        from beadloom.application.work.transfer_model import Candidate

        result = Evidence(
            reference="regression",
            check="regression",
            candidate=candidate,
            policy=binding.policy,
            environment="Python",
            command="pytest tests/test_orders.py",
            scope="orders",
            outcome="failed",
            expected="2",
            actual="3",
        )
        return Candidate(candidate, ("tests/test_orders.py",), (result,), (("suite", "waiting"),))

    def observe(self, token, seal):
        if not self.available:
            return None
        if token not in self.frozen:
            return ABSENT
        return token if self.frozen[token] == seal else None

    def freeze(self, token, seal):
        assert token not in self.frozen
        self.frozen[token] = seal


def executor(
    fixture,
    task,
    *,
    name="dev-A",
    generation="lease-A",
    claim=1,
    role="dev",
    candidate=None,
    workspaces=None,
    ports=None,
):
    from beadloom.application.work.transfer import Transfers

    rig = fixture.rig
    original = rig.controls
    binding = replace(
        original.binding,
        task=task,
        principal=name,
        role=role,
        generation=generation,
        claim=claim,
        candidate=candidate or original.binding.base,
    )
    current = replace(original, binding=binding)
    for field_name in ("transitions", "integration", "isolation"):
        old = getattr(original, field_name)
        if old is not None:
            setattr(
                current,
                field_name,
                replace(old, observation=replace(old.observation, subject=binding)),
            )
    return Transfers(
        rig.journal, current.channel(), ports or fixture.ports(), workspaces or Workspaces()
    )


def checkpoint(base, recipient=None, previous=0):
    from beadloom.application.work.transfer_model import Save

    return Save(
        candidate=base,
        previous=previous,
        done=("Added failing test",),
        decisions=("D1",),
        questions=(),
        blockers=(),
        issues=(),
        next_action="Reproduce the failure.",
        offer_to=recipient,
    )
