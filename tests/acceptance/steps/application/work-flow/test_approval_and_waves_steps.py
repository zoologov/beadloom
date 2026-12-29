"""Resume the approved plan, its role graph and its limits across fresh sessions."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from dataclasses import replace

import pytest
from pytest_bdd import given, scenarios, then, when
from tests.support.in_memory_graph import add_node
from tests.support.project_records import book
from tests.support.role_authority import B, Scenario
from tests.support.transfer_authority import prepared
from tests.support.work_protocol import cli, mcp, role_host

from beadloom.application.work.bridge import WorkHost
from beadloom.application.work.plan_model import route
from beadloom.application.work.role_model import Finish, Repair
from beadloom.application.work.tracker import TrackerError
from beadloom.application.work.wire import creation_body

scenarios("../../../application/work-flow/approval_and_waves.feature")


def _approve(project, *stages):
    rig = project.rig
    for stage in stages:
        session = rig.service()
        session.apply(rig.draft(session, stage, "submit-" + stage))
        session.apply(rig.approve(session, stage, "approve-" + stage))


def _planner(project):
    rig = project.rig
    return WorkHost(
        rig.journal, rig.controls.channel(), project.ports(), b"k" * 32, planner=rig.service()
    )


def _project(tmp_path, kind):
    project = prepared(tmp_path, kind, issues=(), approve=False)
    project.records = book(project.rig)
    project.records.initialise()
    return project


@given("Explore produced a scope with two participating nodes", target_fixture="project")
def _scope(tmp_path):
    project = _project(tmp_path, "feature")
    rig = project.rig
    with closing(sqlite3.connect(rig.controls.root / ".beadloom/beadloom.db")) as db:
        add_node(db, "search", "feature")
        db.commit()
    refs = ("orders", "search")
    for stage in route("feature"):
        original = rig.artifacts[stage]
        docs = tuple(
            (
                name,
                body.replace(
                    b"\n\n## Intent",
                    b"\n| branches | search | observed | none | yes | approved |\n\n## Intent",
                ),
            )
            for name, body in original.documents
        )
        rig.artifacts[stage] = replace(
            original,
            refs=refs,
            documents=docs,
            graph=tuple(replace(node, refs=refs) for node in original.graph),
        )
    return project


@given("the owner approved the scope, PRD and RFC in Claude Code")
def _full(project):
    _approve(project, "scope", "prd", "rfc")


@when("Codex invokes task-init for the same key", target_fixture="resumed")
def _resume(project):
    return cli(
        project.rig.controls.root, {"key": "ORD-17", "entry": "task-init"}, _planner(project)
    )


@then("Codex resumes at CONTEXT and PLAN without creating assignments")
def _next(project, resumed):
    assert [a["stage"] for a in resumed["approvals"]] == ["scope", "prd", "rfc"]
    assert resumed["next_stage"] == "context_plan" and "create" not in resumed["allowed_actions"]
    assert not project.tracker.read()


def _direct(project, stage):
    rig = project.rig
    host = _planner(project)
    view = cli(rig.controls.root, {"key": "ORD-17"}, host)
    fields = creation_body(rig.artifacts[stage], view["base"], host.planner.digest(stage))
    forged = dict(
        view["requests"]["submit_plan"], request_id="premature", action="create", input=fields
    )
    return mcp(rig.controls.root, forged, host, write=True)


@when(
    "a client tries to create the graph before both documents are approved", target_fixture="early"
)
def _early(project):
    return _direct(project, "context_plan")


@then("the operation is refused without creating any assignment")
@then("the authority refuses creation without an authenticated owner decision")
def _no_early(project, early):
    assert early["reason"] == "action_not_allowed" and early["outcome"] == "refused"
    assert not project.tracker.read() and not project.folder.exists()


@when("the owner approves the exact CONTEXT and PLAN together")
def _approve_pair(project):
    _approve(project, "context_plan")


@when("the same creation request reaches the CLI and MCP", target_fixture="ids")
def _create(project):
    root = project.rig.controls.root
    view = mcp(root, {"key": "ORD-17"}, _planner(project))
    assert view["approved_input"]["refs"] == ["orders", "search"]
    req = dict(view["requests"]["create"], request_id="allocate")
    answer = cli(root, req, _planner(project), write=True)
    assert answer["outcome"] == "ok" and mcp(root, req, _planner(project), write=True) == answer
    ids = answer["tasks"]
    assert answer["dependencies"] == {
        ids["parent"]: [],
        **{
            ids[n.key]: [ids[k] for k in n.depends_on]
            for n in project.rig.artifacts["context_plan"].graph
        },
    }
    assert sorted(answer["documents"]) == [
        f"development/docs/features/ORD-17/{name}.md"
        for name in ("ACTIVE", "CONTEXT", "PLAN", "PRD", "RFC")
    ]
    return ids


@then("the tracker holds one parent and the approved children and edges")
def _items(project, ids):
    rows = {r["id"]: r for r in project.tracker.read()}
    assert len(rows) == len(project.tracker.read()) == len(ids) == 5
    assert rows[ids["parent"]]["issue_type"] == "feature"
    for node in project.rig.artifacts["context_plan"].graph:
        row = rows[ids[node.key]]
        assert row["metadata"]["beadloom_role"] == node.role
        assert {(d["type"], d["depends_on_id"]) for d in row["dependencies"]} == {
            ("parent-child", ids["parent"]),
            *(("blocks", ids[key]) for key in node.depends_on),
        }
    for name, body in project.rig.artifacts["context_plan"].documents:
        assert (project.folder / f"{name}.md").read_bytes() == body


@then("ACTIVE contains the allocated IDs exactly once")
def _one_each(project, ids):
    active = (project.folder / "ACTIVE.md").read_text(encoding="utf-8")
    assert all(active.count(task) == 1 for task in ids.values())


@given("the selected route uses a BRIEF", target_fixture="project")
def _brief(tmp_path):
    project = _project(tmp_path, "task")
    _approve(project, "scope")
    return project


@when("an agent writes Approved in the BRIEF and sends create directly", target_fixture="early")
def _pretend(project):
    rig = project.rig
    brief = rig.artifacts["brief"]
    rig.artifacts["brief"] = replace(
        brief, documents=(("BRIEF", brief.documents[0][1] + b"\nApproved\n"),)
    )
    return _direct(project, "brief")


@when("the owner approves the actual BRIEF and the task scope changes", target_fixture="stale")
def _edit(project):
    _approve(project, "brief")
    rig = project.rig
    view = cli(rig.controls.root, {"key": "ORD-17"}, _planner(project))
    req = dict(view["requests"]["create"], request_id="edited")
    original = rig.artifacts["brief"]
    changed = replace(original.delivery, allowed_paths=("src/other.py",))
    rig.artifacts["brief"] = replace(original, delivery=changed)
    return mcp(rig.controls.root, req, _planner(project), write=True)


@then("the old approval cannot activate the edited task")
def _blocked(project, stale):
    assert stale["outcome"] in {"conflict", "refused"} and stale["reason"] in {
        "stale_context",
        "approval_changed",
        "action_not_allowed",
        "stale_approval",
    }
    assert not project.tracker.read()


def _lead(case, call=mcp):
    return call(case.rig.controls.root, {"key": "ORD-17"}, role_host(case))


@given(
    'the approved parent has Dev assignments "dev-search" and "dev-orders"', target_fixture="case"
)
def _two(tmp_path):
    project = prepared(tmp_path, "feature", extra_dev=True, issues=(), approve=False)
    plan = project.rig.artifacts["context_plan"]
    keys = {"dev": "dev-search", "second": "dev-orders"}
    graph = tuple(
        replace(
            node,
            key=keys.get(node.key, node.key),
            depends_on=tuple(keys.get(k, k) for k in node.depends_on),
        )
        for node in plan.graph
    )
    project.rig.artifacts["context_plan"] = replace(plan, graph=graph)
    _approve(project, *route("feature"))
    s = Scenario(tmp_path, project=project)
    # The fixture driver's two role aliases point to the actual allocated IDs.
    s.ids = {**s.ids, **{alias: s.ids[k] for alias, k in keys.items()}}
    return s


@given("Test depends on both Dev assignments")
def _dependencies(case):
    rows = _lead(case)["assignments"]
    test = next(row for row in rows if row["role"] == "test")
    assert set(test["dependencies"]) == {case.ids["dev-search"], case.ids["dev-orders"]}


@when('the coordinator resumes after "dev-search" closes', target_fixture="wave")
def _one_done(case):
    case.finish("dev", at=B)
    return _lead(case)


@then('both Dev IDs are recovered separately and only "dev-orders" is ready among the children')
def _remaining(case, wave):
    ids = wave["tasks"]
    assert ids["dev-search"] == case.ids["dev"] != ids["dev-orders"] == case.ids["second"]
    assert wave["ready"] == [ids["dev-orders"]] and wave["finished"] == [ids["dev-search"]]


@then('Test becomes eligible only after "dev-orders" also closes')
def _ready(case):
    case.finish("second", principal="second-developer")
    assert _lead(case)["ready"] == [case.ids["test"]]


@given(
    "a Dev assignment is already claimed and an independent assignment is ready",
    target_fixture="case",
)
def _one_active(tmp_path):
    s = Scenario(tmp_path, "feature", extra=True)
    s.take("dev", at=B)
    return s


@given("both assignments appear in the approved plan", target_fixture="previous")
def _previous(case):
    view = _lead(case, cli)
    assert set(view["tasks"]) >= {"dev", "second"}
    return view


@when("a new session resumes the coordinator without native subagents", target_fixture="wave")
def _restart(case):
    return _lead(case)


@then("it preserves the current claim and verification owner")
def _owner(wave, previous, case):
    assert wave["verification_owner"] == previous["verification_owner"] == case.ids["dev"]
    assert wave["active"] == previous["active"] == [[case.ids["dev"], "dev"]]


@then("it offers only permitted sequential work")
def _sequential(wave, case):
    assert wave["ready"] == [case.ids["second"]]
    assert set(wave["blocked"]) >= {case.ids["test"], case.ids["review"]}


@then("Test cannot start before all required Dev work completes")
def _both(case):
    case.finish("second", principal="other")
    with pytest.raises(TrackerError):
        case.take("test")
    session = case.coordinator("dev")
    session.apply(session.inspect(), Finish(B), "finish-dev")
    assert _lead(case)["ready"] == [case.ids["test"]]


@then("Review cannot start before Test")
def _review(case):
    with pytest.raises(TrackerError):
        case.take("review")
    case.finish("test")
    assert _lead(case)["ready"] == [case.ids["review"]]


@then("the local Tech Writer can start after independent approval without the retired CI bot")
def _docs(case):
    case.review(principal="independent")
    assert _lead(case)["ready"] == [case.ids["tech-writer"]]
    case.take("tech-writer", principal="local-editor")
    assert _lead(case)["active"] == [[case.ids["tech-writer"], "local-editor"]]


@given("the initial documentation check failed", target_fixture="case")
def _initial(tmp_path):
    s = Scenario(tmp_path)
    s.through_test()
    s.review()
    s.take("tech-writer")
    s.missing.add("documents.check")
    writer = s.coordinator("tech-writer")
    with pytest.raises(TrackerError, match=r"documents\.check"):
        writer.apply(writer.inspect(), Finish(B), "docs-failed")
    return s


def _repair(s, n):
    s.failure = f"drift-{n}"
    session = s.coordinator()
    session.apply(session.inspect(), Repair(B, s.failure), s.request())


@given("two of the three allowed documentation repair attempts were consumed")
def _twice(case):
    _repair(case, 1)
    _repair(case, 2)
    assert len(_lead(case, cli)["repairs"]) == 2


@when(
    "the coordinator resumes in another client and the third attempt fails", target_fixture="wave"
)
def _third(case):
    _repair(case, 3)
    return _lead(case)


@then("the failed refs and evidence remain visible")
def _history(wave):
    assert [r["candidate"] for r in wave["repairs"]] == [B] * 3
    for i, repair in enumerate(wave["repairs"], 1):
        assert repair["refs"] == ["orders"]
        assert repair["evidence"] == [
            {"reference": f"drift-{i}", "rule": "documents.failure", "result": "failed"}
        ]


@then("no fourth automatic attempt or push is permitted")
def _exhausted(case, wave):
    with pytest.raises(TrackerError, match="repair_exhausted"):
        _repair(case, 4)
    assert "push" not in wave["allowed_actions"] and "complete" not in wave["allowed_actions"]
    assert _lead(case)["repairs"] == wave["repairs"]


@given(
    "the project requires a checkpoint after five observable work steps or thirty minutes",
    target_fixture="case",
)
def _clock(tmp_path):
    s = Scenario(tmp_path)
    s.take("dev", at=B)
    return s


@given("the client cannot deliver a timer event")
def _untimed(case):
    assert case.steps == 0 and len(case.project.tracker.comments(case.ids["dev"])) == 1


@when(
    "the next managed write arrives thirty-one minutes after the last checkpoint",
    target_fixture="late",
)
def _late(case):
    rig = case.rig.controls
    rig.now += 31 * 60
    for name in ("transitions", "integration", "isolation"):
        old = getattr(rig, name)
        setattr(
            rig,
            name,
            replace(
                old,
                observation=replace(old.observation, observed_at=rig.now, expires_at=rig.now + 60),
            ),
        )
    root = rig.root
    host = role_host(case, "dev")
    view = cli(root, {"task": case.ids["dev"]}, host)
    req = dict(view["requests"]["finish_role"], request_id="late")
    return mcp(root, req, host, write=True)


@then("the authority requires a checkpoint before further progress")
def _blocked_until_checkpoint(case, late):
    assert (late["outcome"], late["reason"]) == ("refused", "checkpoint_due")
    assert "close" not in case.project.tracker.events


@then("it reports the unobserved interval")
def _gap(late):
    assert late["elapsed_seconds"] == 31 * 60


@then("a successful checkpoint opens the next permitted action once")
def _ack(case):
    root = case.rig.controls.root
    host = role_host(case, "dev")
    task = case.ids["dev"]
    view = cli(root, {"task": task}, host)
    req = dict(view["requests"]["checkpoint"], request_id="resume")
    req["input"].update(
        done=["Documented the gap"],
        decisions=[],
        questions=[],
        blockers=[],
        issues=[],
        next_action="Finish",
    )
    result = mcp(root, req, host, write=True)
    assert result["checkpoint"] == 2 and cli(root, req, host, write=True) == result
    view = mcp(root, {"task": task}, host)
    finish = dict(view["requests"]["finish_role"], request_id="done")
    first = cli(root, finish, host, write=True)
    assert first["outcome"] == "ok" and mcp(root, finish, host, write=True) == first
    assert (
        case.project.tracker.events.count("close") == 1
        and len(case.project.tracker.comments(task)) == 2
    )
