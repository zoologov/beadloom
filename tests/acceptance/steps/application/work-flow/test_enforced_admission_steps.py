"""Measure controls before invoking the planner, both through and below transports."""

from __future__ import annotations

from dataclasses import replace

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.committed_project import commit_project, git
from tests.support.role_authority import Scenario
from tests.support.transfer_authority import prepared
from tests.support.work_protocol import cli, mcp, role_host

from beadloom.application.work.activation import activate
from beadloom.application.work.inspection import Selection, inspect_work
from beadloom.application.work.plan_model import PlanningError
from beadloom.application.work.protection import assess

scenarios("../../../application/work-flow/enforced_admission.feature")


@given(
    "a project configured for managed work with an authorised planner", target_fixture="project"
)
@given("all three controls pass and the owner has not approved the plan", target_fixture="project")
def _planner(tmp_path):
    p = prepared(tmp_path, issues=(), approve=False)
    assert assess(p.rig.controls.channel()).eligible
    return p


@given(
    parsers.parse(
        "transitions are {transitions}, integration is {integration} and isolation is {isolation}"
    )
)
def _controls(project, transitions, integration, isolation):
    c = project.rig.controls
    if transitions == "FAIL":
        c.transitions = replace(c.transitions, guards=frozenset())
    if integration == "FAIL":
        c.integration = replace(c.integration, required=())
    if isolation == "FAIL":
        c.isolation = replace(c.isolation, revocable=False)


@when("the planner requests admission to submit a first scope draft", target_fixture="admission")
def _admit(project):
    c = project.rig.controls
    return inspect_work(c.root, Selection(entry="task-init", request=True), controls=c.channel())


@then(parsers.parse('the authority reports "{expected}" before any planning or tracker effect'))
def _observed(project, admission, expected):
    assert admission["preflight"] == expected
    assert (expected == "eligible") == (set(admission["controls"].values()) == {"pass"})
    with project.rig.journal.locked() as tx:
        assert tx.read("ORD-17").version == 0 and tx.pending("ORD-17") is None
    assert not project.tracker.events


@then("only an eligible request may proceed to action-specific checks")
def _eligible(project, admission):
    planner = project.rig.service()
    if admission["preflight"] == "eligible":
        draft = project.rig.draft(planner, "scope", "draft")
        assert planner.apply(draft).version == 1
        assert planner.inspect().draft.stage == "scope"
    else:
        with pytest.raises(PlanningError, match="_failed"):
            planner.inspect()
        with project.rig.journal.locked() as tx:
            assert tx.read("ORD-17").version == 0


@then("diagnostics and authorised template previews remain available")
def _diagnose(project, admission):
    c = project.rig.controls
    preview = inspect_work(
        c.root, Selection(entry="templates", document="BRIEF"), controls=c.channel()
    )
    assert preview["controls"] == admission["controls"]
    assert preview["content"] and preview["allowed_actions"] == []


def _snapshot(s):
    root = s.rig.controls.root
    files = {f.relative_to(root): f.read_bytes() for f in root.rglob("*") if f.is_file()}
    with s.rig.journal.locked() as tx:
        return files, s.project.tracker.read(), tx.read("ORD-17"), tx.pending("ORD-17")


@given(parsers.parse("a configured project where {gap}"), target_fixture="attempt")
def _gap(tmp_path, gap):
    s = Scenario(tmp_path)
    root = s.rig.controls.root
    host = role_host(s, "dev")
    view = cli(root, {"task": s.ids["dev"]}, host)
    req = dict(view["requests"]["claim"], request_id="first")
    c = host.controls
    a, b, d = c.transitions(), c.integration(), c.isolation()
    if gap == "a required transition guard is skipped":
        a = replace(a, guards=a.guards - {"identity"})
        reason = "transitions_failed"
    elif gap == "the protected verifier is disabled":
        b = replace(b, required=())
        reason = "integration_failed"
    elif gap == "Git is missing in v1":
        assert not (root / ".git").exists()
        b = None
        reason = "integration_unverified"
    elif gap.startswith("a linked worktree"):
        commit_project(root)
        linked = tmp_path / "linked"
        git(root, "worktree", "add", "--detach", "-q", str(linked), "HEAD")
        assert (linked / ".git").is_file()
        d = replace(d, workspace=linked, writers=frozenset({"dev", c.binding.writer}))
        reason = "isolation_failed"
    elif gap == "the executor holds publication credentials":
        d = replace(d, exposed_credentials=frozenset({"publish"}))
        reason = "isolation_failed"
    elif gap == "the client supplies its own isolation confirmation":
        req["isolation"] = "pass"
        d = None
        reason = "invalid_request"
    elif gap == "a required host proof is stale":
        d = replace(d, observation=replace(d.observation, expires_at=c.clock()))
        reason = "isolation_unverified"
    else:
        assert gap == "the provider cannot verify revocation"
        d = replace(d, revocable=False)
        reason = "isolation_failed"
    broken = replace(c, transitions=lambda: a, integration=lambda: b, isolation=lambda: d)
    return s, replace(host, controls=broken), req, reason, _snapshot(s)


@when(
    "a client attempts to submit a plan or claim an assignment through CLI or MCP",
    target_fixture="replies",
)
def _attempt(attempt):
    s, host, req, _, _ = attempt
    return [transport(s.rig.controls.root, req, host, write=True) for transport in (cli, mcp)]


@then("the authority names the gap and issues no writable action")
def _blocked(attempt, replies):
    assert replies[0] == replies[1]
    result = replies[0]
    assert result["reason"] == attempt[3] and result["allowed_actions"] == []
    assert "context_receipt" not in result


@then("no draft, claim, tracker record or project file is changed")
def _unchanged(attempt):
    assert _snapshot(attempt[0]) == attempt[-1]


@when("the caller submits a direct creation request", target_fixture="creation")
def _direct(project):
    planner = project.rig.service()
    submitted = planner.apply(project.rig.draft(planner, "scope", "draft"))
    with pytest.raises(PlanningError) as err:
        activate(planner, planner.inspect(), submitted.digest, "premature", project.ports())
    return str(err.value)


@then("the authority refuses allocation and names the missing decision")
def _refusal(creation):
    assert creation == "approval_required"


@then("no tracker assignment exists")
def _no_effect(project):
    assert not project.tracker.read() and not project.tracker.events
    assert not project.folder.exists()
