"""Recovery at the boundary between the wire protocol and the host services."""

from __future__ import annotations

from dataclasses import replace

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.project_records import book
from tests.support.role_authority import Scenario
from tests.support.transfer_authority import prepared
from tests.support.work_protocol import cli, mcp, planning_host, role_host

from beadloom.application.work.activation import resume_activation
from beadloom.application.work.project_model import Historical
from beadloom.application.work.tracker import TrackerError
from beadloom.application.work.transfer import Transfers

scenarios("../../../application/work-flow/recovery_boundaries.feature")


@given("an approved brief that requires the same check twice", target_fixture="plan")
def duplicate(tmp_path):
    project = prepared(tmp_path, approve=False)
    rig = project.rig
    plan = rig.artifacts["brief"]
    rig.artifacts["brief"] = replace(
        plan, delivery=replace(plan.delivery, required_checks=("suite", "suite"))
    )
    planner = rig.service()
    for name in ("scope", "brief"):
        planner.apply(rig.draft(planner, name, "submit-" + name))
        planner.apply(rig.approve(planner, name, "approve-" + name))
    return project


@when("the host tries to allocate the assignments")
def invalid(plan):
    with pytest.raises(TrackerError, match="duplicate_test"):
        plan.activate()


@then("it refuses the plan before reserving a graph or writing a file")
def untouched(plan):
    assert not plan.tracker.events and not plan.folder.exists()
    with plan.rig.journal.locked() as tx:
        assert tx.pending("ORD-17") is None


@given("a CLI creation interrupted after tracker allocation", target_fixture="creation")
def create(tmp_path):
    project, host = planning_host(tmp_path)
    root = project.rig.controls.root
    view = cli(root, {"key": "ORD-17"}, host)
    body = dict(view["requests"]["create"], request_id="create")
    project.tracker.lose_after = "allocate"
    assert cli(root, body, host, write=True)["outcome"] == "partial"
    ids = {r["id"] for r in project.tracker.read()}
    assert len(ids) == 4
    pending = mcp(root, {"task": min(ids)}, host)["requests"]["create"]
    changed = dict(pending, input={**pending["input"], "goal": "Changed goal"})
    assert cli(root, changed, host, write=True)["reason"] == "intent_mismatch"
    other = dict(pending, request_id="other")
    assert mcp(root, other, host, write=True)["reason"] == "item_busy"
    assert project.tracker.events == ["allocate"]
    return project, host, body, ids


@when("a fresh planning authority resumes directly by one assignment", target_fixture="created")
def resume(creation):
    project, _, _, ids = creation
    return resume_activation(project.rig.service(), min(ids), project.ports())


@then("MCP and the tracker confirm the same four IDs with no new allocation")
def allocated(creation, created):
    project, host, body, ids = creation
    replay = mcp(project.rig.controls.root, body, host, write=True)
    assert replay["tasks"] == created.tasks
    assert set(created.tasks.values()) == ids == {r["id"] for r in project.tracker.read()}
    assert project.tracker.events == ["allocate"]


@given("MCP lost the reply after writing a checkpoint comment", target_fixture="lost")
def save(tmp_path):
    s = Scenario(tmp_path)
    root = s.rig.controls.root
    host = role_host(s, "dev")
    task = s.ids["dev"]
    view = cli(root, {"task": task}, host)
    claim = dict(view["requests"]["claim"], request_id="take", input={"candidate": s.revision})
    assert cli(root, claim, host, write=True)["outcome"] == "ok"
    fields = dict(
        candidate=s.revision,
        previous=0,
        done=["Reproduced"],
        decisions=["D1"],
        questions=[],
        blockers=[],
        issues=[],
        next_action="Check the fix",
    )
    view = mcp(root, {"task": task}, host)
    body = dict(view["requests"]["checkpoint"], request_id="save", input=fields)
    s.project.tracker.lose_after = "comment"
    assert mcp(root, body, host, write=True)["outcome"] == "partial"
    assert len(s.project.tracker.comments(task)) == 1
    pending = cli(root, {"task": task}, host)["requests"]["checkpoint"]
    changed = dict(pending, input={**pending["input"], "next_action": "Different input"})
    assert mcp(root, changed, host, write=True)["reason"] == "intent_mismatch"
    other = dict(pending, request_id="another")
    assert cli(root, other, host, write=True)["reason"] == "item_busy"
    assert len(s.project.tracker.comments(task)) == 1
    return s, body, task


@when("a fresh assignment authority resumes the pending command", target_fixture="receipt")
def retry(lost):
    s, _, _ = lost
    return Transfers(s.rig.journal, s.controls("dev"), s.ports(), s.rooms).retry_pending()


@then("the CLI replays the original checkpoint without a second comment")
def complete(lost, receipt):
    s, body, task = lost
    replay = cli(s.rig.controls.root, body, role_host(s, "dev"), write=True)
    assert replay["outcome"] == "ok"
    assert replay["checkpoint"] == receipt.checkpoint == 1
    assert len(s.project.tracker.comments(task)) == 1
    with pytest.raises(TrackerError, match="no_pending"):
        Transfers(s.rig.journal, s.controls("dev"), s.ports(), s.rooms).retry_pending()


@given("a retired number with a historical link to the work item", target_fixture="archived")
def history(tmp_path):
    project = prepared(tmp_path, issues=())
    project.records = book(project.rig)
    retired = Historical(42, "Archive", "low", "retired", "Original report", ("ORD-17",))
    project.records.initialise(history=(retired,))
    return project


@when("the work is created without claiming the retired number")
def allocate(archived):
    assert len(archived.activate().tasks) == 4


@then("the original number remains reserved and does not prevent closure")
def preserved(archived):
    assert archived.records.check("ORD-17").numbers == (42,)
    archived.records.require_close("ORD-17", archived.rig.controls.binding.base)
    path = archived.rig.controls.root / "development/Issues/0042.md"
    assert "Original report" in path.read_text(encoding="utf-8")


@given("a project ready to record its first issue", target_fixture="records")
def fresh(tmp_path):
    project = prepared(tmp_path, issues=())
    project.records = book(project.rig)
    project.records.initialise()
    return project


@when("the publishing process stops as soon as the issue appears", target_fixture="interrupted")
def interrupted(records, monkeypatch):
    import subprocess
    import sys

    from tests.support.project_records import problem

    from beadloom.application.work.tracker import ProjectChange

    child = """
import os
import sys
from pathlib import Path
from beadloom.application.work.projection import publish_exact
link = os.link
def stop_after_link(*args, **kwargs):
    link(*args, **kwargs)
    os._exit(47)
os.link = stop_after_link
publish_exact(Path(sys.argv[1]), None, sys.stdin.buffer.read())
os._exit(47)
"""
    root = records.rig.controls.root
    path = root / "development/Issues/0001.md"
    change = ProjectChange("shop", "ORD-17", "delivery", (), "intake", observations=(problem(),))

    def stop(name, old, new):
        assert name == "Issues/0001.md" and old is None
        proc = subprocess.run(  # noqa: S603 - fixed local child writing a synthetic issue
            [sys.executable, "-c", child, str(path)],
            input=new,
            cwd=root,
            capture_output=True,
            timeout=20,
            check=False,
        )
        assert proc.returncode == 47, proc.stderr
        raise ConnectionError("writer stopped")

    with monkeypatch.context() as ctx:
        ctx.setattr(records.records, "write", stop)
        with pytest.raises(ConnectionError):
            records.records.intake("notice", change)
    return path, path.stat().st_ino, change


@then("retry verifies the same file without a second record")
def replay_issue(records, interrupted):
    path, inode, change = interrupted
    restarted = book(records.rig)
    restarted.intake("notice", change)
    assert path.stat().st_ino == inode and path.stat().st_nlink == 1
    assert restarted.check().numbers == (1,)
    assert list(path.parent.iterdir()) == [path]


@given("the CLI lost a role completion reply", target_fixture="closing")
def closing(tmp_path):
    s = Scenario(tmp_path)
    s.take("dev")
    host = role_host(s, "dev")
    view = cli(s.rig.controls.root, {"task": s.ids["dev"]}, host)
    body = dict(
        view["requests"]["finish_role"], request_id="close", input=dict(candidate=s.revision)
    )
    s.project.tracker.lose_after = "close"
    assert cli(s.rig.controls.root, body, host, write=True)["outcome"] == "partial"
    return s, body


@when("a fresh role authority resumes the pending close", target_fixture="closed")
def retry_role(closing):
    return closing[0].coordinator("dev").retry_pending()


@then("the original close receipt replays once through MCP")
def replay_role(closing, closed):
    s, body = closing
    replay = mcp(s.rig.controls.root, body, role_host(s, "dev"), write=True)
    assert replay["outcome"] == "ok" and replay["version"] == closed.version
    assert s.project.tracker.events.count("close") == 1


@given(parsers.parse("a proposed BRIEF with {defect}"), target_fixture="plan")
def invalid_brief(tmp_path, defect):
    project = prepared(tmp_path, approve=False)
    rig = project.rig
    planner = rig.service()
    planner.apply(rig.draft(planner, "scope", "submit"))
    planner.apply(rig.approve(planner, "scope", "approve"))
    brief = rig.artifacts["brief"]
    delivery = brief.delivery
    if defect == "an extra byte above 8 MiB":
        body = brief.documents[0][1].ljust(8_388_609, b"x")
        brief = replace(brief, documents=(("BRIEF", body),))
    elif defect == "an empty decision reason":
        decision = replace(delivery.decisions[0], reason="")
        brief = replace(brief, delivery=replace(delivery, decisions=(decision,)))
    elif defect == "a partial decision record":
        brief = replace(brief, delivery=replace(delivery, decisions=({"id": "D1"},)))
    else:
        assert defect == "a blank acceptance criterion"
        brief = replace(brief, delivery=replace(delivery, acceptance=(" ",)))
    rig.artifacts["brief"] = brief
    return project


@when(parsers.parse("the planner checks the draft and reports {reason}"))
def refuse_draft(plan, reason):
    from beadloom.application.work.plan_model import PlanningError

    planner = plan.rig.service()
    with pytest.raises(PlanningError, match=reason):
        planner.digest("brief")
    assert planner.inspect().draft is None
