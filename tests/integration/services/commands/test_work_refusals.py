"""Failure, interruption and replay on either side of the managed boundary."""

from __future__ import annotations

import json
from dataclasses import replace

import pytest
from click.testing import CliRunner

from beadloom.application.work.catalog import ENTRIES
from beadloom.application.work.protocol import schema
from beadloom.services.cli import main
from tests.support.role_authority import Scenario
from tests.support.work_protocol import catalog, cli, mcp, role_host


@pytest.fixture
def fresh(tmp_path):
    s = Scenario(tmp_path)
    root = s.rig.controls.root
    host = role_host(s, "dev")
    selector = {"task": s.ids["dev"]}
    view = cli(root, selector, host)
    return s, root, host, dict(view["requests"]["claim"], request_id="claim")


def test_catalog_is_complete_and_the_host_does_not_expose_unscoped_tools(fresh):
    _, root, host, _ = fresh
    assert {t.name for t in catalog(root, host)} == {"work_inspect", "work_apply"}
    assert mcp(root, {}, host, name="get_context")["outcome"] == "refused"
    actions = [a for entry in ENTRIES.values() for a in entry.actions]
    assert len(set(actions)) == len(actions) == 13
    assert set(actions) == {r["properties"]["action"]["const"] for r in schema("apply")["oneOf"]}


@pytest.mark.parametrize(
    "field,value",
    [
        ("contract_version", 2),
        ("contract_version", True),
        ("expected_version", 1.0),
        ("expected_claim_version", False),
        ("expected_claim_version", -1),
        ("expected_version", 2**63),
        ("actor", "owner"),
        ("input", {"candidate": "B"}),
        ("input", {"candidate": "git:" + "a" * 40, "approved": True}),
        ("input", {}),
        ("request_id", "bad\n"),
        ("task", ""),
        ("action", "force"),
        ("project", "other"),
        ("authority_epoch", "retired"),
        ("context_receipt", "x"),
        ("expected_version", 999),
        ("expected_claim_version", 9),
        ("task", "other-32"),
    ],
)
def test_bad_calls_never_reach_the_tracker(fresh, field, value):
    s, root, host, request = fresh
    bad = request | {field: value}
    before = s.project.tracker.read()
    report = cli(root, bad, host, write=True, entry="coordinator")
    assert report == mcp(root, bad, host, write=True)
    assert report["outcome"] in {"invalid", "conflict"}
    assert report["allowed_actions"] == [] and "context_receipt" not in report
    assert s.project.tracker.read() == before


def test_a_second_transport_cannot_claim_another_actor_or_change_the_intent(fresh):
    s, root, host, req = fresh
    assert cli(root, req, host, write=True, entry="checkpoint")["reason"] == "wrong_command"
    assert cli(root, req, host, write=True, entry="task-init")["reason"] == "wrong_command"
    other = role_host(s, "dev", principal="stranger")
    assert mcp(root, req, other, write=True)["outcome"] == "conflict"
    first = mcp(root, req, host, write=True)
    assert first["outcome"] == "ok"
    assert cli(root, req, other, write=True)["outcome"] == "conflict"
    altered = req | {"input": {"candidate": "git:" + "d" * 40}}
    assert mcp(root, altered, host, write=True)["reason"] == "intent_mismatch"
    assert cli(root, req, role_host(s, "dev"), write=True) == first
    assert s.project.tracker.events.count("claim") == 1


def test_missing_observations_and_unverified_measurements_do_not_edit_beads(fresh):
    s, root, host, req = fresh
    cli(root, req, host, write=True)
    view = mcp(root, {"task": req["task"]}, host)
    point = dict(view["requests"]["checkpoint"], request_id="save")
    point["input"].update(done=[], decisions=[], questions=[], blockers=[], next_action="Measure")
    assert cli(root, point, host, write=True)["outcome"] == "invalid"
    assert mcp(root, point, host, write=True)["outcome"] == "invalid"
    assert not s.project.tracker.comments(req["task"])


def test_lost_comment_acknowledgement_resumes_from_a_fresh_mcp_session(fresh):
    s, root, host, req = fresh
    cli(root, req, host, write=True)
    view = cli(root, {"task": req["task"]}, host)
    point = dict(view["requests"]["checkpoint"], request_id="save")
    point["input"].update(
        done=["First step"],
        decisions=[],
        questions=[],
        blockers=[],
        issues=[],
        next_action="Measure",
    )
    s.project.tracker.lose_after = "comment"
    partial = cli(root, point, host, write=True)
    assert partial["outcome"] == "partial" and "comment" in partial["missing"]
    restart = role_host(s, "dev")
    recovery = mcp(root, {"task": req["task"]}, restart)
    assert recovery["pending_request"] == "save"
    assert recovery["allowed_actions"] == ["checkpoint"]
    retry = recovery["requests"]["checkpoint"]
    assert retry["input"] == point["input"] and retry["request_id"] == "save"
    finished = mcp(root, retry, restart, write=True)
    assert finished["outcome"] == "ok"
    assert cli(root, point, host, write=True) == finished
    assert len(s.project.tracker.comments(req["task"])) == 1


@pytest.mark.parametrize("control", ["transitions", "integration", "isolation"])
def test_a_revoked_control_never_downgrades_to_local_state(fresh, control):
    s, root, host, req = fresh
    broken = replace(host, controls=replace(host.controls, **{control: lambda: None}))
    report = cli(root, req, broken, write=True)
    assert report == mcp(root, req, broken, write=True)
    assert report["outcome"] != "ok" and "context_receipt" not in report
    assert s.project.tracker.events == ["allocate"]


def test_wrong_workspace_and_channel_do_not_leak_the_goal(fresh, tmp_path):
    s, root, host, req = fresh
    for target in (tmp_path, host.controls.binding.workspace):
        result = mcp(target, {"task": req["task"]}, host)
        assert result["outcome"] == "conflict" and "goal" not in result
    broken = replace(host, secret=b"different" * 5)
    assert cli(root, req, broken, write=True)["reason"] == "stale_context"
    assert s.project.tracker.events == ["allocate"]


@pytest.mark.parametrize(
    "payload",
    ["", "[]", "null", "{", '{"action":"x","action":"claim"}', '{"x":NaN}', "a" * 1048577],
)
def test_stdin_must_contain_one_bounded_json_object(fresh, payload):
    s, root, host, _ = fresh
    result = CliRunner().invoke(
        main,
        ["flow", "--project", str(root), "coordinator", "--request", "-", "--json"],
        obj={"work_host": host},
        input=payload,
    )
    assert result.exit_code == 2
    assert json.loads(result.stdout)["outcome"] == "invalid"
    assert s.project.tracker.events == ["allocate"]


def test_unknown_provider_failure_after_commit_is_a_partial_not_an_empty_failure(
    fresh, monkeypatch
):
    s, root, host, req = fresh
    original = s.project.tracker.assign

    def lost(*args, **kwargs):
        original(*args, **kwargs)
        raise RuntimeError("sensitive provider transcript")

    with monkeypatch.context() as context:
        context.setattr(s.project.tracker, "assign", lost)
        result = cli(root, req, host, write=True)
    assert result["outcome"] == "partial"
    assert result["request_id"] == "claim" and "owner" in result["missing"]
    assert "sensitive" not in str(result)
    pending = mcp(root, {"task": req["task"]}, role_host(s, "dev"))
    assert mcp(root, pending["requests"]["claim"], host, write=True)["outcome"] == "ok"
    assert s.project.tracker.events.count("claim") == 1


def test_preclaim_read_contains_the_approved_binding(fresh):
    s, root, host, req = fresh
    task = req["task"]
    read = cli(root, {"task": task}, host)
    assert read["type"] == "task" and read["refs"] == ["orders"]
    assert read["assignments"][0]["task"] == task
    assert {row["role"] for row in read["assignments"]} == {"dev", "test", "review", "tech-writer"}
    assert (
        read["approval"]
        and read["commands"]["claim"] == "beadloom flow coordinator --request - --json"
    )
    assert "BRIEF" in read["documents"]
    assert read["status"] == "open"
    assert not s.project.tracker.comments(task)


@pytest.mark.parametrize("action", [name for e in ENTRIES.values() for name in e.actions])
def test_every_action_rejects_an_undeclared_input_field(fresh, action):
    s, root, host, req = fresh
    bad = req | {"action": action, "input": {"force": True}}
    if action in ENTRIES["task-init"].actions:
        del bad["task"], bad["expected_claim_version"]
    answer = cli(root, bad, host, write=True)
    assert answer == mcp(root, bad, host, write=True)
    assert answer["outcome"] == "invalid" and s.project.tracker.events == ["allocate"]


def test_identical_creation_on_a_new_transport_reuses_only_the_verified_intent(tmp_path):
    from tests.support.work_protocol import planning_host

    project, host = planning_host(tmp_path)
    root = project.rig.controls.root
    before = cli(root, {"key": "ORD-17"}, host)
    initial = dict(before["requests"]["create"], request_id="first")
    binding = cli(root, initial, host, write=True)
    again = dict(initial, request_id="retry")
    assert binding["outcome"] == "ok" and len(binding["tasks"]) == 4
    assert mcp(root, again, host, write=True) == binding
    for extra in (
        {"authority_epoch": "other"},
        {"project": "other"},
        {"expected_version": before["version"] + 1},
        {"request_id": "submit-scope"},
        {"input": dict(initial["input"], goal="Different goal")},
        {"input": dict(initial["input"], refs=["another"])},
        {"input": dict(initial["input"], constraints=["invented"])},
        {"input": dict(initial["input"], allowed_paths=["src/foreign.py"])},
    ):
        result = mcp(root, again | extra, host, write=True)
        assert result["outcome"] == "conflict" and "tasks" not in result, result
    assert project.tracker.events == ["allocate"]
    with host.journal.locked() as tx:
        assert tx.read("ORD-17").version == binding["version"]
        assert tx.pending("ORD-17") is None


def test_scoped_context_is_filtered_and_present_in_the_terminal(tmp_path, monkeypatch):
    from beadloom.application.work.policy import read_policy
    from tests.support import flow_controls

    def overlays(root):
        for name in (
            "project",
            "roles/dev",
            "roles/review",
            "commands/coordinator",
            "commands/task-init",
        ):
            file = root / ".beadloom/flow" / (name + ".md")
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("custom-" + name, encoding="utf-8")
        return read_policy(root)

    monkeypatch.setattr(flow_controls, "read_policy", overlays)
    s = Scenario(tmp_path)
    root = s.rig.controls.root
    task = s.ids["dev"]
    host = role_host(s, "dev")
    view = cli(root, {"task": task}, host)
    assert view == mcp(root, {"task": task}, host)
    assert view["guidance"] == "custom-project"
    assert list(view["roles"]) == ["dev"]
    assert "custom-roles/dev" in view["roles"]["dev"]
    assert "custom-commands/coordinator" in view["purposes"]["coordinator"]
    sources = view["sources"]
    assert ".beadloom/flow/roles/dev.md" in sources["roles"]["dev"]
    assert ".beadloom/flow/commands/coordinator.md" in sources["commands"]["coordinator"]
    terminal = CliRunner().invoke(
        main, ["flow", "--task", task, "--project", str(root)], obj={"work_host": host}
    )
    assert terminal.exit_code == 0
    for text in (
        "custom-project",
        "custom-roles/dev",
        ".beadloom/flow/project.md",
        "custom-commands/coordinator",
    ):
        assert text in terminal.output
    for text in ("custom-roles/review", "custom-commands/task-init"):
        assert text not in terminal.output and text not in json.dumps(view)
    assert view["context_receipt"] not in terminal.output


def test_only_the_other_valid_recipient_session_can_see_the_confirmed_owner(tmp_path):
    s = Scenario(tmp_path)
    s.take("dev")
    root = s.rig.controls.root
    task = s.ids["dev"]
    host = role_host(s, "dev")
    offer = cli(root, {"task": task}, host)["requests"]["offer"]
    offer["input"]["recipient"] = "next"
    assert cli(root, dict(offer, request_id="offer"), host, write=True)["outcome"] == "ok"
    a, b = [role_host(s, "dev", principal="next", lease=name) for name in ("first", "second")]
    win = cli(root, {"task": task}, a)["requests"]["accept"]
    lose = mcp(root, {"task": task}, b)["requests"]["accept"]
    assert cli(root, dict(win, request_id="winner"), a, write=True)["outcome"] == "ok"
    req = dict(lose, request_id="loser")
    result = mcp(root, req, b, write=True)
    assert result["outcome"] == "conflict" and result["ownership_verified"]
    assert result["owner"] == "next" and "context_receipt" not in result
    assert result["version"] == win["expected_version"] + 1
    revoked = replace(b, controls=replace(b.controls, current=lambda: None))
    stranger = role_host(s, "dev", principal="stranger", lease="other")
    for caller, altered in (
        (revoked, {}),
        (stranger, {}),
        (b, {"context_receipt": "forged"}),
        (b, {"context_receipt": win["context_receipt"]}),
        (b, {"task": s.ids["test"]}),
        (b, {"input": dict(lose["input"], checkpoint=12)}),
    ):
        denied = cli(root, req | altered, caller, write=True)
        assert denied["outcome"] != "ok" and "owner" not in denied, denied
    assert s.project.tracker.events.count("accept") == 1


@pytest.mark.parametrize("action", ["finish_role", "record_check"])
def test_elapsed_time_comes_from_the_denied_boundary_not_the_signed_read(tmp_path, action):
    s = Scenario(tmp_path)
    s.take("dev")
    root = s.rig.controls.root
    controls = s.rig.controls
    controls.now += 1859
    for name in ("integration", "isolation", "transitions"):
        old = getattr(controls, name)
        setattr(
            controls,
            name,
            replace(old, observation=replace(old.observation, observed_at=1900, expires_at=1920)),
        )
    host = role_host(s, "dev")
    view = cli(root, {"task": s.ids["dev"]}, host)
    body = dict(view["requests"][action], request_id="due")
    if action == "record_check":
        body["input"]["evidence_id"] = "run-suite"
    controls.now += 1
    later = role_host(s, "dev")
    result = mcp(root, body, later, write=True)
    assert result["reason"] == "checkpoint_due" and result["elapsed_seconds"] == 1860
    assert result["guard"]["coverage"] == action
    assert "checkpoint" in result["message"]


def test_only_the_coordinator_receives_repair_refs_and_failure_evidence(tmp_path):
    from beadloom.application.work.role_model import Repair

    s = Scenario(tmp_path)
    s.through_test()
    s.review()
    s.take("tech-writer")
    s.failure = "private-failure"
    session = s.coordinator()
    session.apply(session.inspect(), Repair(s.revision, s.failure), s.request())
    root = s.rig.controls.root
    report = mcp(root, {"key": "ORD-17"}, role_host(s))
    assert report["repairs"] == [
        {
            "candidate": s.revision,
            "refs": ["orders"],
            "evidence": [
                {"reference": s.failure, "rule": "documents.failure", "result": "failed"}
            ],
        }
    ]
    scoped = cli(root, {"task": s.ids["tech-writer"]}, role_host(s, "tech-writer"))
    assert scoped["outcome"] == "ok"
    assert "repairs" not in scoped and s.failure not in json.dumps(scoped)


@pytest.mark.parametrize("role", ["test", "review", "tech-writer"])
def test_claimed_role_with_reopened_predecessors_remains_inspectable_but_blocked(tmp_path, role):
    from beadloom.application.work.transfer import Transfers
    from beadloom.application.work.transfer_model import Take
    from tests.support.role_authority import B
    from tests.support.work_migration import assigned, reconnect

    s = Scenario(tmp_path / "assigned")
    s.finish("dev", at=B)
    if role != "test":
        s.finish("test")
    if role == "tech-writer":
        s.review()
    t = Transfers(s.rig.journal, s.controls(role), s.ports(), s.rooms)
    t.apply(t.inspect(), Take(s.revision), s.request())
    task = s.ids[role]
    old = cli(s.rig.controls.root, {"task": task}, role_host(s, role))
    run = assigned(tmp_path, s.project)
    root = run.apply(run.preview().digest).root
    item = reconnect(run, s)
    claim = item.claims[task]
    host = role_host(s, role, claim=claim.generation, lease=claim.lease)
    view = cli(root, {"task": task}, host)
    assert view == mcp(root, {"task": task}, host)
    assert view["outcome"] == "ok" and view["owner"] == claim.owner
    assert view["blockers"] and view["allowed_actions"] == []
    assert "context_receipt" not in view and "requests" not in view
    blocked = Transfers(host.journal, host.controls, host.ports, s.rooms).inspect()
    assert not blocked.actions and not blocked.context_receipt
    before = s.project.tracker.read()
    active = root / "development/docs/features/ORD-17/ACTIVE.md"
    contents = active.read_bytes()
    req = dict(
        old["requests"]["record_check"],
        request_id="premature",
        expected_version=view["version"],
        expected_claim_version=claim.generation,
        authority_epoch=view["authority_epoch"],
    )
    req["input"]["evidence_id"] = "run-suite"
    assert mcp(root, req, host, write=True)["reason"] == "action_not_allowed"
    assert s.project.tracker.read() == before and active.read_bytes() == contents
    with host.journal.locked() as tx:
        assert tx.pending("ORD-17") is None
        assert tx.read("ORD-17").version == view["version"]


def test_unavailable_changed_and_overlapping_work_give_distinct_recovery_steps(fresh):
    from unittest.mock import patch

    from beadloom.application.work.git_handoff import GitWorkspaces, Measurements
    from beadloom.infrastructure.work_host.tree import TreeError

    s, root, host, req = fresh
    changed = dict(req, input={"candidate": "git:" + "d" * 40})
    result = cli(root, changed, host, write=True)
    assert result["reason"] == "candidate_changed" and "approved revision" in result["message"]
    rooms = GitWorkspaces(host.journal, lambda *_: Measurements((), (), ()), lambda *_: None)
    git = replace(host, rooms=rooms)
    for reason, expected, message in (
        ("immutable_commit_required", "candidate_unavailable", "Restore the missing change set"),
        ("overlapping_local_edits", "overlapping_local_edits", "Preserve the local edits"),
    ):
        with patch(
            "beadloom.application.work.git_handoff.verified_diff", side_effect=TreeError(reason)
        ):
            denied = mcp(root, req, git, write=True)
            assert denied["reason"] == expected and message in denied["message"]
            assert denied["effects"] == [] and "owner" not in denied
    assert s.project.tracker.events == ["allocate"]


def test_unresolved_ref_names_remain_scoped_to_the_current_live_grant(fresh):
    import sqlite3
    from contextlib import closing

    s, root, host, req = fresh
    with closing(sqlite3.connect(root / ".beadloom/beadloom.db")) as db:
        db.execute("DELETE FROM nodes WHERE ref_id = ?", ("orders",))
        db.commit()
    task = {"task": req["task"]}
    result = cli(root, task, host)
    assert result == mcp(root, task, host)
    assert result["reason"] == "unresolved_refs" and result["unresolved_refs"] == ["orders"]
    assert "context_receipt" not in result and "goal" not in result
    assert "unresolved_refs" not in cli(root, req, host, write=True)
    revoked = replace(host, controls=replace(host.controls, current=lambda: None))
    assert "unresolved_refs" not in mcp(root, task, revoked)
    s.project.tracker.rows[0]["metadata"]["beadloom_project"] = "other"
    assert "unresolved_refs" not in cli(root, task, host)


def test_refuse_competing_live_roots_before_read_or_write_but_ignore_archive(fresh):
    import shutil

    s, root, host, req = fresh
    archive = root / ".claude/development/archive/docs/features/ORD-17"
    shutil.copytree(s.project.folder, archive)
    assert cli(root, {"task": req["task"]}, host)["outcome"] == "ok"
    duplicate = root / ".claude/development/docs/features/ORD-17"
    shutil.copytree(s.project.folder, duplicate)
    (duplicate / "BRIEF.md").write_text("conflicting intent", encoding="utf-8")
    for transport in (cli, mcp):
        read = transport(root, {"task": req["task"]}, host)
        write = transport(root, req, host, write=True)
        for response in (read, write):
            assert response["reason"] == "ambiguous_root" and response["outcome"] == "conflict"
            assert "context_receipt" not in response and "document_paths" not in response
    assert s.project.tracker.events == ["allocate"]


def test_project_id_must_fit_the_wire_contract(tmp_path):
    from beadloom.application.work.policy import InvalidPolicyError, read_policy
    from beadloom.infrastructure.doc_roots import resolve_doc_spaces

    path = tmp_path / ".beadloom/config.yml"
    path.parent.mkdir()
    longest = "a" * schema("apply")["$defs"]["id"]["maxLength"]
    prefix = "work:\n  version: 1\n  project_id: "
    path.write_text(prefix + longest, encoding="utf-8")
    assert read_policy(tmp_path).project == longest
    assert not resolve_doc_spaces(tmp_path).config_errors
    path.write_text(prefix + longest + "a", encoding="utf-8")
    with pytest.raises(InvalidPolicyError, match="project_id"):
        read_policy(tmp_path)
    assert "invalid_binding" in resolve_doc_spaces(tmp_path).config_errors[0]


@pytest.mark.parametrize("field", ["context_receipt", "input", "input.candidate", "task", None])
def test_invalid_requests_report_missing_inputs_without_suggesting_a_replay(fresh, field):
    s, root, host, req = fresh
    if field is None:
        req.clear()
    elif field.startswith("input."):
        del req["input"]["candidate"]
    else:
        del req[field]
    result = cli(root, req, host, write=True, entry="coordinator")
    assert result == mcp(root, req, host, write=True)
    assert result["outcome"] == "invalid" and result["reason"] == "invalid_request"
    assert result["effects"] == [] and result["missing"] and result["next"]
    assert result["allowed_actions"] == [] and result.get("request_id") is None
    if field is None:
        assert set(result["missing"]) == set(schema("apply")["required"])
    else:
        assert result["missing"] == [field]
    if field == "context_receipt":
        assert req["task"] in result["next"][0]
    assert s.project.tracker.events == ["allocate"]
    with host.journal.locked() as tx:
        assert tx.pending(host.controls.binding.key) is None


@pytest.mark.parametrize("control", ["transitions", "integration", "isolation"])
@pytest.mark.parametrize("state", ["unverified", "fail"])
def test_host_preserves_only_authorised_diagnostics_when_a_control_is_missing(
    fresh, control, state
):
    s, root, host, req = fresh
    probe = getattr(host.controls, control)()
    invalid = {
        "transitions": {"guards": frozenset()},
        "integration": {"required": ()},
        "isolation": {"revocable": False},
    }
    proof = None if state == "unverified" else replace(probe, **invalid[control])
    broken = replace(host, controls=replace(host.controls, **{control: lambda: proof}))
    for query in ({"entry": "start"}, {"entry": "templates", "document": "BRIEF"}):
        view = cli(root, query, broken)
        assert view == mcp(root, query, broken)
        assert view["outcome"] == "ok" and view["preflight"] == "blocked"
        assert view["controls"][control] == state
        assert view["allowed_actions"] == [] and "context_receipt" not in view
        if "document" in query:
            assert view["content"] and view["document"] == "BRIEF"
    unknown = {"entry": "templates", "document": "OTHER"}
    assert mcp(root, unknown, broken)["reason"] == "invalid_selection"
    revoked = replace(broken, controls=replace(broken.controls, current=lambda: None))
    assert "content" not in cli(root, query, revoked)
    for call in (cli, mcp):
        assert "goal" not in call(root, {"task": req["task"]}, broken)
        expected = "unavailable" if state == "unverified" else "refused"
        assert call(root, req, broken, write=True)["outcome"] == expected
    assert s.project.tracker.events == ["allocate"]


def test_unclaimed_review_can_inspect_its_blockers_but_cannot_claim(fresh):
    from tests.support.role_authority import B

    s, root, _, req = fresh
    s.finish("dev", at=B)
    host = role_host(s, "review")
    query = {"task": s.ids["review"]}
    before = s.project.tracker.read()
    view = cli(root, query, host)
    assert view == mcp(root, query, host)
    assert view["outcome"] == "ok" and view["status"] == "open"
    assert view["blockers"] == [s.ids["test"]] and not view["allowed_actions"]
    assert "context_receipt" not in view and "requests" not in view and "checkpoint" not in view
    assert "implementers" not in view and "ACTIVE" not in view["document_paths"]
    assert cli(root, req | query, host, write=True)["outcome"] != "ok"
    assert s.project.tracker.read() == before
    s.separated = False
    assert mcp(root, query, host)["reason"] == "independent_review_required"
    s.separated = True
    s.project.tracker._task(s.ids["test"])["status"] = "closed"
    assert "goal" not in cli(root, query, host)


def test_claim_preserves_measurements_for_the_owner_without_disclosing_other_roles(fresh):
    from tests.support.role_authority import B

    s, root, _, _ = fresh
    s.finish("dev", at=B)
    query = {"task": s.ids["test"]}
    host = role_host(s, "test")
    before = cli(root, query, host)
    request = dict(before["requests"]["claim"], request_id="claim-test")
    assert mcp(root, request, host, write=True)["outcome"] == "ok"
    current = mcp(root, query, host)
    assert current == cli(root, query, host)
    assert current["owner"] == "test" and current["checkpoint_number"] == 0
    assert "checkpoint" not in current and current["candidate"] == B
    assert before["evidence"] and before["changed_paths"]
    for field in ("evidence", "changed_paths", "pending"):
        assert current[field] == before[field]
    assert "implementers" not in current and "Added failing test" not in str(current)
    other = role_host(s, "test", principal="unassigned")
    assert "evidence" not in cli(root, query, other)


def test_partial_text_distinguishes_confirmed_and_pending_destinations(fresh, monkeypatch):
    from beadloom.application.work.projection import WorkingFiles

    s, root, host, req = fresh
    assert cli(root, req, host, write=True)["outcome"] == "ok"
    task = req["task"]
    view = cli(root, {"task": task}, host)
    point = dict(view["requests"]["checkpoint"], request_id="save")
    point["input"].update(
        done=["First step"],
        decisions=[],
        questions=[],
        blockers=[],
        issues=[],
        next_action="Measure",
    )
    active = s.project.folder / "ACTIVE.md"
    before = active.read_bytes()

    def unavailable(*args, **kwargs):
        raise OSError("unavailable")

    monkeypatch.setattr(WorkingFiles, "publish", unavailable)
    result = CliRunner().invoke(
        main,
        ["flow", "--project", str(root), "checkpoint", "--request", "-"],
        input=json.dumps(point),
        obj={"work_host": host},
    )
    assert result.exit_code == 1, (result.exception, result.output)
    assert len(s.project.tracker.comments(task)) == 1 and active.read_bytes() == before
    assert "comment  verified" in result.output and "active  pending" in result.output
    assert "inspect_pending" in result.output and "save" in result.output


@pytest.mark.parametrize("encoding", ["ascii", "iso-8859-1"])
def test_json_after_checkpoint_has_utf8_bytes_on_a_non_utf8_stdout(fresh, monkeypatch, encoding):
    from tests.support.work_process import cli_once

    _, root, host, req = fresh
    task = req["task"]
    assert cli(root, req, host, write=True)["outcome"] == "ok"
    view = cli(root, {"task": task}, host)
    point = dict(view["requests"]["checkpoint"], request_id="save")
    note = "café \U0001f4dd"
    point["input"].update(
        done=[note], decisions=[], questions=[], blockers=[], issues=[], next_action="Measure"
    )
    monkeypatch.setenv("LC_ALL", "C")
    monkeypatch.setenv("PYTHONUTF8", "0")
    monkeypatch.setenv("PYTHONIOENCODING", encoding)
    assert cli_once(host, "checkpoint", "--request", "-", body=point)["outcome"] == "ok"
    answer = cli_once(host, "--task", task)
    assert answer == mcp(root, {"task": task}, host)
    assert answer["checkpoint"]["done"] == [note]


@pytest.mark.parametrize("lost_on", [1, 2])
def test_managed_checkpoint_loses_its_tracker_without_leaking_progress(
    fresh, monkeypatch, lost_on
):
    from unittest.mock import Mock

    from beadloom.application.work.tracker import TrackerError
    from beadloom.application.work.transfer import Transfers

    s, root, host, req = fresh
    s.take("dev")
    original = Transfers.reader
    events = list(s.project.tracker.events)

    def with_interruption(worker):
        reader = original(worker)
        replies = [reader.tracker()] * (lost_on - 1) + [TrackerError("tracker_offline")]
        return replace(reader, tracker=Mock(side_effect=replies))

    monkeypatch.setattr(Transfers, "reader", with_interruption)
    query = {"task": req["task"]}
    result = cli(root, query, host)
    assert result == mcp(root, query, host)
    assert result["outcome"] == "unavailable" and result["reason"] == "tracker_offline"
    assert result["allowed_actions"] == [] and "checkpoint" not in result and "goal" not in result
    assert s.project.tracker.events == events


@pytest.mark.parametrize("client", [cli, mcp])
@pytest.mark.parametrize("when", ["send", "reply"])
def test_lost_host_reply_after_checkpoint_is_an_uncertain_write(fresh, client, when, monkeypatch):
    import socket

    from beadloom.application.work.protocol import dispatch
    from beadloom.infrastructure.work_host import channel

    s, root, host, req = fresh
    cli(root, req, host, write=True)
    view = cli(root, {"task": req["task"]}, host)
    point = dict(view["requests"]["checkpoint"], request_id="save")
    point["input"].update(
        done=["First step"], decisions=[], questions=[], blockers=[], issues=[], next_action="Next"
    )
    server, caller = socket.socketpair()
    receive = channel._receive
    committed = []

    def lost(_peer):
        packet = receive(server)
        answer = dispatch(
            root,
            packet["body"].encode(),
            write=True,
            entry=packet["entry"],
            tracker=lambda _: (),
            host=host,
        )
        assert answer["outcome"] == "ok"
        committed.append(answer)
        raise TimeoutError

    with server, caller, monkeypatch.context() as patch:
        server.settimeout(2)
        patch.setenv("BEADLOOM_WORK_FD", str(caller.fileno()))
        if when == "reply":
            patch.setattr(channel, "_receive", lost)
        else:
            send = channel._send

            def uncertain_send(peer, packet):
                send(peer, packet)
                lost(peer)

            patch.setattr(channel, "_send", uncertain_send)
        result = client(root, point, write=True)
        assert result["outcome"] == "partial" and not result["may_close"]
        assert result["request_id"] == "save"
        assert result["version"] == point["expected_version"]
        assert result["effects"] == [{"destination": "host", "state": "pending"}]
        assert not result["allowed_actions"]
        assert client(root, point, write=True)["outcome"] == "unavailable"
    assert committed == [client(root, point, role_host(s, "dev"), write=True)]
    assert len(s.project.tracker.comments(req["task"])) == 1


@pytest.mark.parametrize("reason", ["stale_version", "stale_claim", "stale_context"])
def test_conflict_reports_the_authorised_version_on_both_transports(fresh, reason):
    s, root, host, req = fresh
    expected = req["expected_version"]
    changes = {
        "stale_version": {"expected_version": expected - 1},
        "stale_claim": {"expected_claim_version": req["expected_claim_version"] + 1},
        "stale_context": {"context_receipt": "expired"},
    }
    request = req | changes[reason]
    report = cli(root, request, host, write=True)
    assert report == mcp(root, request, host, write=True)
    assert report["outcome"] == "conflict" and report["reason"] == reason
    assert report["version"] == expected
    assert report["next"] == [f"beadloom flow --task {req['task']} --json"]
    assert not report["effects"] and not report["allowed_actions"]
    assert "context_receipt" not in report and "goal" not in report
    unauthorized = mcp(root, dict(request, project="other"), host, write=True)
    assert unauthorized["reason"] == "authority_mismatch" and "version" not in unauthorized
    assert s.project.tracker.events == ["allocate"]
    with host.journal.locked() as tx:
        assert tx.read("ORD-17").version == expected and tx.pending("ORD-17") is None


def test_connected_cli_and_mcp_share_the_compact_body_limit(tmp_path, monkeypatch):
    import socket
    from concurrent.futures import ThreadPoolExecutor

    from beadloom.application.work.plan_model import canonical
    from beadloom.application.work.protocol import MAX_BODY, serve

    s = Scenario(tmp_path)
    s.take("dev")
    root = s.rig.controls.root
    selector = {"task": s.ids["dev"]}
    host = role_host(s, "dev")
    offer = cli(root, selector, host)["requests"]["offer"]
    offer.update(request_id="offer", input={"checkpoint": 1, "recipient": "gone"})
    assert cli(root, offer, host, write=True)["outcome"] == "ok"
    host = role_host(s, "dev", lease="renewed")
    withdraw = cli(root, selector, host)["requests"]["withdraw"]
    withdraw.update(request_id="withdraw", input={"checkpoint": 1, "reason": ""})
    withdraw["input"]["reason"] = "x" * (MAX_BODY - len(canonical(withdraw).encode()))
    body = canonical(withdraw).encode()
    assert len(body) == MAX_BODY == 1_048_576
    workspace = host.controls.binding.workspace
    args = ["flow", "--project", str(workspace), "checkpoint", "--request", "-", "--json"]
    server, caller = socket.socketpair()
    with server, ThreadPoolExecutor(max_workers=1) as pool, caller:
        worker = pool.submit(serve, server, host)
        monkeypatch.setenv("BEADLOOM_WORK_FD", str(caller.fileno()))
        oversized = body.replace(b"xxx", b"xxxx", 1)
        assert len(oversized) == MAX_BODY + 1
        refused = CliRunner().invoke(main, args, input=oversized)
        assert refused.exit_code == 2
        invalid = mcp(workspace, json.loads(oversized), write=True)
        assert invalid == json.loads(refused.stdout) and invalid["reason"] == "invalid_request"
        accepted = mcp(workspace, withdraw, write=True)
        result = CliRunner().invoke(main, args, input=body)
        assert result.exit_code == 0, result.stdout
        assert accepted == json.loads(result.stdout)
        assert accepted["outcome"] == "ok" and accepted["claim_version"] == 2
    worker.result()
    with host.journal.locked() as tx:
        assert tx.read("ORD-17").version == withdraw["expected_version"] + 1
