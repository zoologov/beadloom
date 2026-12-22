"""A disposable embedded Beads authority can close and reopen the same assignments."""

from __future__ import annotations

import json
import shutil
from dataclasses import replace

import pytest

from beadloom.application.work.role_model import Complete, Rework
from beadloom.services.bd_seam.work import BeadsTracker
from tests.support.bd_rig import bd_in
from tests.support.committed_project import git
from tests.support.role_authority import Scenario, green, publication
from tests.support.transfer_authority import prepared


def test_rejection_then_approval_on_the_same_live_ids(tmp_path, monkeypatch):
    if not shutil.which("bd"):
        pytest.skip("Requires local Beads")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("BD_NON_INTERACTIVE", "1")
    for name in ("BEADS_DIR", "BEADS_DB", "BD_DB"):
        monkeypatch.delenv(name, raising=False)
    project = prepared(tmp_path, issues=())
    root = project.rig.controls.root
    git(root, "init", "-q")
    init = bd_in(
        root,
        "init",
        "--sandbox",
        "--skip-hooks",
        "--skip-agents",
        "--non-interactive",
        "-p",
        "shop",
    )
    assert init.returncode == 0, init.stderr
    identity = json.loads((root / ".beads/metadata.json").read_text(encoding="utf-8"))[
        "project_id"
    ]
    project.tracker = BeadsTracker(root, tracker_id=identity)

    def commit_orders(code):
        path = root / "src/orders.py"
        path.parent.mkdir(exist_ok=True)
        path.write_text(code + "\n", encoding="utf-8")
        git(root, "add", "--", "src/orders.py")
        git(
            root,
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "orders",
            "--only",
            "--",
            "src/orders.py",
        )
        return "git:" + git(root, "rev-parse", "HEAD")

    baseline = commit_orders("def count(rows): return len(rows)")
    controls = project.rig.controls
    controls.binding = replace(controls.binding, base=baseline)
    for name in ("transitions", "integration", "isolation"):
        old = getattr(controls, name)
        setattr(
            controls,
            name,
            replace(old, observation=replace(old.observation, subject=controls.binding)),
        )
    controls.integration = replace(controls.integration, head=baseline)
    planner = project.rig.service()
    for stage in ("scope", "brief"):
        planner.apply(project.rig.draft(planner, stage, "base-draft-" + stage))
        planner.apply(project.rig.approve(planner, stage, "base-approval-" + stage))
    s = Scenario(tmp_path, project=project)
    first = commit_orders("def count(rows): return sum(r in ('paid','pending') for r in rows)")
    s.finish("dev", at=first)
    s.finish("test")
    rejected = s.review("request_changes")
    c = s.coordinator()
    c.apply(c.inspect(), Rework(first, rejected.request), "return")
    assert s.coordinator().inspect().ready == (s.ids["dev"],)
    assert all(not row.get("assignee") for row in project.tracker.read())
    fixed = commit_orders("def count(rows): return sum(r != 'cancelled' for r in rows)")
    s.finish("dev", at=fixed, claim=2, lease="new-dev")
    s.finish("test", claim=2, lease="new-test")
    s.review(claim=2, lease="new-review")
    s.finish("tech-writer")
    cert = s.coordinator().certificate()
    s.channel = publication(cert)
    s.remote = green(cert)
    coordinator = s.coordinator()
    view = coordinator.inspect()
    receipt = coordinator.apply(view, Complete(fixed), "accepted")
    assert s.coordinator().apply(view, Complete(fixed), "accepted") == receipt
    rows = project.tracker.read()
    assert {row["id"] for row in rows} == set(s.ids.values())
    assert all(row["status"] == "closed" for row in rows)
    assert (
        sum(
            "WORK COMPLETE" in c for task in s.ids.values() for c in project.tracker.comments(task)
        )
        == 1
    )
