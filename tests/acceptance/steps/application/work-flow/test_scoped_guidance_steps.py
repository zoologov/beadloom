"""The approved agent-flow.feature scenarios 8-76 use real CLI and MCP handlers.

Shell names describe the calling surface. No vendor application or live account
is required. The fixture alias shop-93c always resolves to an allocated task ID.
"""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.project_records import book
from tests.support.role_authority import B, Scenario
from tests.support.transfer_authority import prepared
from tests.support.work_protocol import cli, mcp, role_host

from beadloom.application.work.bridge import WorkHost
from beadloom.application.work.catalog import DUTIES, ENTRIES
from beadloom.application.work.policy import read_policy
from beadloom.onboarding.config_sync import refresh_agentic_flow_files
from beadloom.services.cli import main

scenarios("../../../application/work-flow/scoped_guidance.feature")


def _files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def _bind(controls, **changes):
    controls.binding = replace(controls.binding, **changes)
    for name in ("transitions", "integration", "isolation"):
        provider = getattr(controls, name)
        sample = replace(provider.observation, subject=controls.binding)
        setattr(controls, name, replace(provider, observation=sample))


def _clock(controls, now):
    controls.now = now
    for name in ("transitions", "integration", "isolation"):
        provider = getattr(controls, name)
        sample = replace(provider.observation, observed_at=now - 1, expires_at=now + 10)
        setattr(controls, name, replace(provider, observation=sample))


def _explore(project):
    rig = project.rig
    return WorkHost(
        rig.journal, rig.controls.channel(), project.ports(), b"k" * 32, planner=rig.service()
    )


@pytest.fixture
def case(tmp_path):
    return SimpleNamespace(path=tmp_path)


@given("the trusted project binding determines enrolment independently of the caller")
def _enrolment(case):
    case.unbound = case.path / "unbound"
    case.unbound.mkdir()
    assert cli(case.unbound, {"entry": "start"})["enrolment"] == "unbound"


@given("the contract separates guidance, required transitions and advisory checks")
def _advice(case):
    (case.unbound / "AGENTS.md").write_text("Claim work immediately.", encoding="utf-8")
    bare = mcp(case.unbound, {"entry": "start"})
    assert not bare["allowed_actions"] and "context_receipt" not in bare
    assert set(bare["controls"].values()) == {"unverified"}


def _approved_and_new(path):
    # Two real item keys under one journal. The ORD-17 planner keeps its grant.
    project = prepared(path, issues=(), approve=False)
    initial = _explore(project)
    rig = project.rig
    original = rig.artifacts.copy()
    rig.controls = replace(rig.controls)
    _bind(rig.controls, key="ORD-18")
    rig.artifacts = {k: replace(v, key="ORD-18") for k, v in original.items()}
    service = rig.service()
    for stage in ("scope", "brief"):
        service.apply(replace(rig.draft(service, stage, stage), key="ORD-18"))
        approval = rig.approve(service, stage, "approve-" + stage)
        reference = approval.body.decision_id
        rig.decisions[reference] = replace(rig.decisions[reference], key="ORD-18")
        service.apply(replace(approval, key="ORD-18"))
    s = Scenario(path, project=project, activate=False)
    project.records = book(rig, "ORD-18")
    s.ids = project.activate().tasks
    return s, initial


@given("a new enrolled project with one verified authority and a pinned policy")
def _enrolled(case):
    case.s, case.initial = _approved_and_new(case.path / "subject")
    case.root = case.s.rig.controls.root
    case.digest = read_policy(case.root).digest
    assert case.initial.controls.binding.policy == case.digest
    assert case.initial.journal == case.s.rig.journal


@given("all three mandatory controls pass without editor or skill configuration")
def _protected(case):
    start = cli(case.root, {"entry": "start"}, case.initial)
    assert start["enrolment"] == "verified"
    assert start["controls"] == dict.fromkeys(("integration", "transitions", "isolation"), "pass")
    case.config = _files(case.root / ".beadloom")


@given(parsers.parse('the caller is "{surface}"'))
def _surface(case, surface, monkeypatch):
    # Exercise shell callers with their respective environment but identical CLI args.
    env = {
        "Claude Code shell": "CLAUDECODE",
        "Codex shell": "CODEX_CI",
        "Cursor terminal": "CURSOR_TRACE_ID",
        "unknown shell tool": "UNKNOWN_TOOL",
        "human terminal": None,
        "optional MCP only": None,
    }
    case.client_flags = tuple(filter(None, env.values()))
    for key in case.client_flags:
        monkeypatch.delenv(key, raising=False)
    if env[surface]:
        monkeypatch.setenv(env[surface], "1")
    case.surface = mcp if surface == "optional MCP only" else cli


def _exercise(s, initial, call):
    root = s.rig.controls.root
    task = s.ids["dev"]
    host = role_host(s, "dev")
    init = call(root, {"entry": "task-init", "key": "ORD-17", "target": "src/orders.py"}, initial)
    assert init["role"] == "explore" and init["next_stage"] == "scope"
    assert init["impact_argv"][-1] == "src/orders.py"
    submit = dict(init["requests"]["submit_plan"], request_id="new-scope")
    submit["input"].update(artifact_id="scope", digest=initial.planner.digest("scope"))
    planned = call(root, submit, initial, write=True)
    assert planned["outcome"] == "ok" and planned["stage"] == "scope"
    wave = call(root, {"entry": "coordinator", "key": "ORD-18"}, role_host(s))
    assert wave["ready"] == [task] and wave["verification_owner"] == task
    claim = call(root, {"task": task}, host)["requests"]["claim"]
    broken = dict(claim, request_id="bad", context_receipt="forged")
    refused = call(root, broken, host, write=True)
    assert refused["outcome"] == "conflict" and not refused["effects"]
    taken = call(root, dict(claim, request_id="take"), host, write=True)
    assert taken["owner"] == "dev"
    point = call(root, {"entry": "checkpoint", "task": task}, host)
    assert point["version"] == taken["version"]
    assert point["proposed_destinations"] == ["comment", "records", "active"]
    req = dict(point["requests"]["checkpoint"], request_id="save")
    req["input"].update(
        done=["Observed"],
        decisions=[],
        questions=[],
        blockers=[],
        issues=[],
        next_action="Measure",
    )
    saved = call(root, req, host, write=True)
    assert saved["outcome"] == "ok" and saved["checkpoint"] == 1
    assert saved == call(root, req, host, write=True)
    preview = call(root, {"entry": "templates", "document": "BRIEF"}, initial)
    assert "## Axes" in preview["content"] and preview["source_version"] == 1
    comments = s.project.tracker.comments(task)
    active = (root / "development/docs/features/ORD-18/ACTIVE.md").read_text(encoding="utf-8")
    assert len(comments) == 1 and "Observed" in comments[0] and "Observed" in active
    with initial.journal.locked() as tx:
        assert tx.read("ORD-17").version == planned["version"]
        assert tx.read("ORD-18").version == saved["version"]
    return SimpleNamespace(
        policies={v["policy_digest"] for v in (init, wave, point, preview)},
        effects=(planned["effects"], taken["effects"], saved["effects"], s.project.tracker.events),
        reason=refused["reason"],
    )


@when("the caller requests the following four operations")
def _four(case, datatable, monkeypatch):
    assert [row[0] for row in datatable[1:]] == list(ENTRIES)
    case.observed = _exercise(case.s, case.initial, case.surface)
    with monkeypatch.context() as reference:
        for key in case.client_flags:
            reference.delenv(key, raising=False)
        case.reference = _exercise(*_approved_and_new(case.path / "reference"), cli)


@then("all four use the same policy digest as the portable reference")
def _digest(case):
    assert case.observed.policies == case.reference.policies == {case.digest}


@then("each authorised transition gives the same durable effects as the reference")
def _durable(case):
    assert case.observed.effects == case.reference.effects
    assert case.observed.effects[-1] == ["allocate", "claim", "comment"]


@then("the same blocked action has the same reason on every route")
def _reason(case):
    assert case.observed.reason == case.reference.reason == "stale_context"


@then("no operation installs or modifies a client configuration")
def _unchanged(case):
    assert _files(case.root / ".beadloom") == case.config
    assert {p.name for p in case.root.iterdir()} == {".beadloom", "development"}


def _ready(case, *, extra=False):
    case.s = Scenario(case.path / "work", extra=extra)
    case.host = role_host(case.s, "dev")
    case.root = case.s.rig.controls.root
    case.task = case.s.ids["dev"]


@given("the caller ignored AGENTS.md and has no editor hooks")
def _ignored(case):
    _ready(case)
    assert not (case.root / "AGENTS.md").exists()
    assert not (case.root / ".git/hooks").exists()


@when("the caller submits a claim without a context receipt")
def _missing(case):
    b = case.host.controls.binding
    with case.host.journal.locked() as tx:
        version = tx.read(b.key).version
    raw = dict(
        contract_version=1,
        project=b.project,
        authority_epoch=b.epoch,
        task=case.task,
        expected_version=version,
        expected_claim_version=0,
        request_id="without-context",
        action="claim",
        input={"candidate": b.candidate},
    )
    case.before = _files(case.root)
    case.refused = cli(case.root, raw, case.host, write=True)
    assert case.refused == mcp(case.root, raw, case.host, write=True)


@then("no claim or file changes and the refusal names the scoped flow invocation")
def _unclaimed(case):
    assert case.refused["outcome"] == "invalid" and _files(case.root) == case.before
    assert case.s.project.tracker.events == ["allocate"]
    assert f"beadloom flow --task {case.task}" in case.refused["message"]


@when("the caller reads the project and task by ID")
def _read(case):
    case.view = cli(case.root, {"task": case.task}, case.host)
    assert case.view == mcp(case.root, {"task": case.task}, case.host)


@then("Beadloom returns the current obligations and a bound receipt")
def _issued(case):
    assert case.view["roles"] == {"dev": DUTIES["dev"]}
    assert "coordinator" in case.view["purposes"]
    req = dict(case.view["requests"]["claim"], request_id="with-context")
    assert req["context_receipt"] == case.view["context_receipt"]
    assert cli(case.root, req, case.host, write=True)["owner"] == "dev"


@then("the receipt makes no claim that the caller understood the text")
def _issuance(case):
    assert {"read", "understood", "comprehension"}.isdisjoint(case.view)
    assert DUTIES["dev"] not in case.view["context_receipt"]


@given("several ready assignments and no selected task")
def _several(case):
    _ready(case, extra=True)
    assert len(case.s.coordinator().inspect().ready) == 2
    case.before = _files(case.root)


@when("the operator invokes beadloom flow and each of the four bare verbs in JSON mode")
def _bare(case):
    case.reports = {
        name: cli(case.root, {"entry": name}, case.host) for name in ("start", *ENTRIES)
    }


@then("the root reports the project, capabilities and command registry")
def _root(case):
    report = case.reports["start"]
    assert report["project"] == "shop" and set(report["controls"].values()) == {"pass"}
    assert report["commands"] == list(ENTRIES)


@then("task-init, coordinator and checkpoint report the missing selectors")
def _selectors(case):
    for name in ("task-init", "coordinator", "checkpoint"):
        assert case.reports[name]["reason"] == "needs_input"
        assert case.reports[name]["missing"] == list(ENTRIES[name].selectors)


@then("templates lists the available forms")
def _forms(case):
    assert case.reports["templates"]["documents"] == sorted(read_policy(case.root).documents)


@then("the commands neither wait for input nor claim the first task")
def _safe(case):
    assert _files(case.root) == case.before and case.s.project.tracker.events == ["allocate"]
    assert all("context_receipt" not in r and r["outcome"] == "ok" for r in case.reports.values())


@given("a scoped read of shop-93c under the current policy")
def _scoped(case):
    _ready(case, extra=True)
    _read(case)


@when(parsers.parse("a new mutation presents {receipt}"))
def _foreign(case, receipt):
    s, root, host = case.s, case.root, case.host
    req = dict(case.view["requests"]["claim"], request_id="attempt")
    if receipt == "another actor's receipt":
        other = role_host(s, "dev", principal="other")
        req["context_receipt"] = cli(root, {"task": case.task}, other)["context_receipt"]
    elif receipt == "a receipt for a different task":
        other = role_host(s, "second", principal="dev", lease="lease-dev")
        req["context_receipt"] = mcp(root, {"task": s.ids["second"]}, other)["context_receipt"]
    elif receipt == "a receipt for a retired policy":
        file = root / ".beadloom/flow/project.md"
        file.parent.mkdir()
        file.write_text("A revised policy.", encoding="utf-8")
        assert read_policy(root).digest != case.view["policy_digest"]
    elif receipt == "an expired receipt":
        _clock(s.rig.controls, 351)
        host = role_host(s, "dev")
    elif receipt == "a forged reference":
        req["context_receipt"] = "350." + "a" * 64
    elif receipt == "a receipt from an old claim":
        s.take("dev")
        point = cli(root, {"task": case.task}, host)
        offer = dict(point["requests"]["offer"], request_id="offer")
        offer["input"]["recipient"] = "next"
        assert cli(root, offer, host, write=True)["outcome"] == "ok"
        recipient = role_host(s, "dev", principal="next", lease="new-session")
        accept = mcp(root, {"task": case.task}, recipient)["requests"]["accept"]
        result = mcp(root, dict(accept, request_id="accept"), recipient, write=True)
        assert result["claim_version"] == 2
        req = dict(point["requests"]["record_check"], request_id="attempt")
        req["input"]["evidence_id"] = "run-suite"
    elif receipt == "a revoked workspace's receipt":
        host = replace(host, controls=replace(host.controls, current=lambda: None))
    else:
        pytest.fail(receipt)
    case.before = _files(root), s.project.tracker.read(), list(s.project.tracker.events)
    case.refused = cli(root, req, host, write=True)
    assert case.refused == mcp(root, req, host, write=True)


@then("Beadloom refuses the operation before any external write")
def _denied(case):
    assert case.refused["outcome"] in {"refused", "conflict"}
    assert not case.refused["effects"] and "context_receipt" not in case.refused
    tracker = case.s.project.tracker
    assert case.before == (_files(case.root), tracker.read(), tracker.events)
    with case.host.journal.locked() as tx:
        assert tx.pending("ORD-17") is None


@then("the caller is told how to obtain the permitted context")
def _refresh(case):
    assert case.refused["next"] == [f"beadloom flow --task {case.task} --json"]


@given("all five roles have the project duty to record skipped checks")
def _shared_duty(case):
    case.project = prepared(case.path / "work", issues=(), approve=False)
    case.root = case.project.rig.controls.root
    case.layer = case.root / ".beadloom/flow/project.md"
    case.layer.parent.mkdir()
    case.layer.write_text("Record skipped checks.", encoding="utf-8")
    initial = cli(case.root, {"entry": "start"})
    assert set(initial["roles"]) == set(DUTIES)
    assert initial["guidance"] == case.layer.read_text(encoding="utf-8")
    case.digest = initial["policy_digest"]


@when("the maintainer changes that duty once in the common layer")
def _change_once(case):
    case.layer.write_text("Record skipped checks with their reasons.", encoding="utf-8")
    rig = case.project.rig
    policy = read_policy(case.root)
    assert policy.digest != case.digest
    _bind(rig.controls, policy=policy.digest)
    case.digest = policy.digest


def _check_duty(case, host, selector):
    view = cli(case.root, selector, host)
    assert view == mcp(case.root, selector, host)
    assert view["policy_digest"] == case.digest
    assert view["guidance"] == case.layer.read_text(encoding="utf-8")
    assert view["sources"]["project"] == [".beadloom/flow/project.md"]
    assert set(view["roles"]) == {host.controls.binding.role}
    return view


@then("each caller resolves the new obligation and its source")
def _read_roles(case):
    _check_duty(case, _explore(case.project), {"key": "ORD-17"})
    rig = case.project.rig
    plan = rig.service()
    for stage in ("scope", "brief"):
        plan.apply(rig.draft(plan, stage, "submit-" + stage))
        plan.apply(rig.approve(plan, stage, "approve-" + stage))
    s = Scenario(case.path, project=case.project)
    for role in ("dev", "test", "review", "tech-writer"):
        selector = {"task": s.ids[role]}
        host = role_host(s, role)
        _check_duty(case, host, selector)
        if role == "dev":
            s.finish("dev", at=B)
        elif role == "test":
            s.take("test")
            case.request = dict(
                _check_duty(case, host, selector)["requests"]["finish_role"], request_id="missing"
            )
            s.missing.add("test.omissions")
            case.denials = [
                channel(case.root, case.request, host, write=True) for channel in (cli, mcp)
            ]
            case.pending_status = s.project.tracker._task(s.ids["test"])["status"]
            s.missing.clear()
            assert cli(case.root, case.request, host, write=True)["outcome"] == "ok"
        elif role == "review":
            s.review()


@then("omitting the evidence prevents role completion on CLI and MCP")
def _omitted(case):
    assert case.pending_status == "in_progress"
    for denied in case.denials:
        assert denied["reason"] == "unverified:test.omissions"
        assert denied["outcome"] == "refused" and not denied["effects"]


@given("a user-owned CLAUDE.md, AGENTS.md and existing editor settings")
def _owned(case, monkeypatch):
    case.root = case.path / "user"
    case.home = case.path / "home"
    case.home.mkdir()
    monkeypatch.setenv("HOME", str(case.home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(case.home / ".config"))
    case.root.mkdir()
    (case.root / ".cursor").mkdir()
    (case.root / ".cursor/settings.json").write_bytes(b"{}\n")
    for name in ("CLAUDE.md", "AGENTS.md"):
        (case.root / name).write_bytes(
            b"# Owner\r\n<!-- BEGIN BEADS -->\r\nKeep this.\r\n<!-- END BEADS -->\r\n"
        )
    (case.root / "app.py").write_text("answer = 42\n", encoding="utf-8")
    case.before = _files(case.root)


@when("portable setup, refresh and config-check repair each run twice")
def _setup(case):
    for _ in range(2):
        result = CliRunner().invoke(
            main, ["init", "--bootstrap", "--yes", "--project", str(case.root)]
        )
        assert result.exit_code == 0, result.output
        assert not refresh_agentic_flow_files(case.root)
        repair = CliRunner().invoke(main, ["config-check", "--fix", "--project", str(case.root)])
        assert repair.exit_code == 0, repair.output


@then("no vendor directory, skill registration or home-directory file is written")
def _neutral(case):
    assert not _files(case.home)
    assert not any(
        (case.root / name).exists()
        for name in (".claude", ".codex", ".mcp.json", ".agents", ".cursorrules")
    )
    assert set(_files(case.root / ".cursor")) == {"settings.json"}


@then("original human instructions and Beads sections are byte-identical")
def _preserved(case):
    for name, body in case.before.items():
        assert (case.root / name).read_bytes() == body


@then("a CLI-only caller can start with none of those files present")
def _empty(case):
    empty = case.path / "empty"
    empty.mkdir()
    start = cli(empty, {"entry": "start"})
    assert start["commands"] == list(ENTRIES)
    assert start["outcome"] == "ok" and not list(empty.iterdir())
