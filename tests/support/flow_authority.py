"""A host-owned, read-only ORD-17 fixture. All identifiers are synthetic."""

from __future__ import annotations

import hashlib
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.application.work.authority import (
    Access,
    Approval,
    AssignmentSpec,
    Checkpoint,
    Decision,
    Evidence,
    Handoff,
    ReadChannel,
    Revision,
)
from beadloom.application.work.policy import read_policy
from beadloom.infrastructure.db import create_schema
from tests.support.in_memory_graph import add_node

if TYPE_CHECKING:
    from pathlib import Path


@dataclass
class Host:
    """The transport controls the audience. Nothing is loaded from client arguments."""

    access: Access
    records: list[dict[str, object]]
    handoff: Handoff

    def channel(self) -> ReadChannel:
        return ReadChannel(
            access=self.access,
            current=lambda: self.access,
            tracker=lambda: self.records,
            load=lambda: self.handoff,
        )


def order_host(root: Path, *, review: bool = False) -> Host:
    local = root / ".beadloom"
    local.mkdir()
    (local / "config.yml").write_text("work: {project_id: shop, version: 1}\n", encoding="utf-8")
    with closing(sqlite3.connect(local / "beadloom.db")) as conn:
        create_schema(conn)
        add_node(conn, "shop-order", "feature")
        conn.commit()
    folder = root / "development/docs/features/ORD-17"
    folder.mkdir(parents=True)
    document = folder / "BRIEF.md"
    document.write_text(
        "# BRIEF\n\n## Axes\n\n"
        "| Axis | Node | Sites | Owns unread | In scope | Why |\n"
        "|---|---|---|---|---|---|\n"
        "| branches | shop-order | measured | none | yes | approved |\n"
        "\n## Decisions\n\n" + "Earlier text. " * 230 + "\nD1. Keep rows with equal IDs.\n",
        encoding="utf-8",
    )
    digest = "sha256:" + hashlib.sha256(document.read_bytes()).hexdigest()
    principal = "review-C" if review else "dev-B"
    owner = principal if review else "dev-A"
    selected = "shop-s3t" if review else "shop-93c"
    (folder / "ACTIVE.md").write_text(
        "| Bead | Status | Notes |\n|---|---|---|\n"
        f"| {selected} | in progress | WITHHELD summary |\n",
        encoding="utf-8",
    )
    refs = ("shop-order",)
    tasks = [
        ("dev", "shop-93c"),
        ("test", "shop-7nl"),
        ("review", "shop-s3t"),
        ("tech-writer", "shop-d0g"),
    ]
    specs = []
    records: list[dict[str, object]] = []
    for i, (role, task) in enumerate(tasks):
        dependencies = (tasks[i - 1][1],) if i else ()
        specs.append(AssignmentSpec(task, role, role, refs, dependencies))
        records.append(
            {
                "id": task,
                "status": "in_progress"
                if task == selected
                else "closed"
                if review and i < 2
                else "open",
                "assignee": owner if task == selected else None,
                "description": "feature: ORD-17\nrefs: shop-order",
                "comments": [{"text": "WITHHELD summary"}],
                "metadata": {
                    "beadloom_role": role,
                    "beadloom_format": "1",
                    "beadloom_assignment": role,
                    "beadloom_operation": "created-17",
                    "beadloom_project": "shop",
                    "beadloom_item": "ORD-17",
                },
                "dependencies": [{"type": "blocks", "depends_on_id": d} for d in dependencies],
            }
        )
    revision = Revision(
        project="shop",
        key="ORD-17",
        operation="created-17",
        epoch="epoch-A",
        task=selected,
        role="review" if review else "dev",
        policy=read_policy(root).digest,
        version=27,
        claim=4,
        checkpoint=12,
        base="git:" + "0" * 40,
        candidate="git:" + ("b" if review else "a") * 40,
        review_round=2 if review else 0,
    )
    paths = ("src/shop/order/orders.py", "tests/test_orders.py")
    approved = Approval(
        reference="decision-17",
        work_type="task",
        goal="Count every row except cancelled orders.",
        acceptance=("Count separate rows with repeated IDs.",),
        decisions=(
            Decision("D1", "Keep equal IDs.", "Imports reuse IDs.", "shop-owner", "BRIEF#D1"),
        ),
        documents=(("BRIEF", digest),),
        assignments=tuple(specs),
        allowed_paths=paths,
        constraints=("Preserve the public signature.", "Do not change stored data."),
        required_checks=("order-count", "suite", "review", "docs", "ci"),
        outcome="accurate-order-totals",
    )
    checkpoint = Checkpoint(
        number=12,
        owner=owner,
        offered_to=None if review else principal,
        done=("WITHHELD summary",),
        questions=("WITHHELD question",),
        blockers=(),
        next_action="WITHHELD instruction"
        if review
        else "Accept checkpoint 12 and reproduce the failure.",
    )
    check = Evidence(
        reference="run-17",
        check="order-count",
        candidate=revision.candidate,
        policy=revision.policy,
        environment="CPython 3.13",
        command="python -m pytest -q tests/test_orders.py",
        scope="tests/test_orders.py::test_cancelled_and_repeated_ids",
        outcome="passed" if review else "failed",
        expected="2",
        actual="2" if review else "3",
    )
    item = Handoff(
        revision=revision,
        approval=approved,
        checkpoint=checkpoint,
        changed_paths=(paths[1],),
        evidence=(check,),
        pending=(
            ("suite", "targeted check first"),
            ("review", "await verdict"),
            ("docs", "await review"),
            ("ci", "await submission"),
        ),
        implementers=("dev-A", "dev-B"),
    )
    return Host(Access(root.resolve(), principal, revision), records, item)
