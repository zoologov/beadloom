"""Read, retry and refuse the same requests through the published transport handlers."""

from __future__ import annotations

from dataclasses import replace

from pytest_bdd import given, scenarios, then, when
from tests.support.role_authority import Scenario
from tests.support.work_protocol import cli, mcp, planning_host, role_host

scenarios("../../../application/work-flow/work_protocol.feature")


@given("an approved order plan with no assigned tasks", target_fixture="project")
def _project(tmp_path):
    return planning_host(tmp_path)


@when(
    "the CLI loses the reply after the tracker allocates the graph", target_fixture="request_body"
)
def _lost(project):
    project, host = project
    root = project.rig.controls.root
    before = cli(root, {"key": "ORD-17"}, host)
    body = dict(before["requests"]["create"], request_id="initial")
    project.tracker.lose_after = "allocate"
    partial = cli(root, body, host, write=True)
    assert partial["outcome"] == "partial" and partial["request_id"] == "initial"
    return body


@when(
    "the MCP client inspects one allocated task and resumes the pending request",
    target_fixture="result",
)
def _resume(project):
    project, host = project
    root = project.rig.controls.root
    resumed = replace(host, planner=project.rig.service())
    pending = mcp(root, {"task": project.tracker.rows[0]["id"]}, resumed)
    assert pending["pending_request"] == "initial"
    return mcp(root, pending["requests"]["create"], resumed, write=True)


@then("the CLI returns the original four task IDs on replay")
def _repeat(project, result, request_body):
    project, host = project
    assert result == cli(project.rig.controls.root, request_body, host, write=True)
    assert len(result["tasks"]) == 4


@then("the tracker allocated only one graph")
def _once(project):
    assert project[0].tracker.events == ["allocate"]


@given("a scoped developer with a ready order task", target_fixture="ready")
def _ready(tmp_path):
    s = Scenario(tmp_path)
    root = s.rig.controls.root
    view = mcp(root, {"task": s.ids["dev"]}, role_host(s, "dev"))
    return s, root, dict(view["requests"]["claim"], request_id="claim")


@when("the CLI submits a claim under the checkpoint command", target_fixture="denied")
def _wrong(ready):
    s, root, body = ready
    return cli(root, body, role_host(s, "dev"), entry="checkpoint", write=True)


@when("the MCP client adds an actor to that same claim", target_fixture="denied")
def _actor(ready):
    s, root, body = ready
    return mcp(root, dict(body, actor="owner"), role_host(s, "dev"), write=True)


@then("the request is invalid and has no effects")
def _refusal(ready, denied):
    assert denied["outcome"] == "invalid"
    assert ready[0].project.tracker.events == ["allocate"]


@when("the CLI submits the valid claim to the coordinator", target_fixture="receipt")
def _claim(ready):
    s, root, body = ready
    return cli(root, body, role_host(s, "dev"), write=True)


@then("a fresh MCP call returns the same committed receipt")
def _same(ready, receipt):
    s, root, body = ready
    assert receipt["outcome"] == "ok"
    assert receipt == mcp(root, body, role_host(s, "dev"), write=True)
    assert s.project.tracker.events == ["allocate", "claim"]
