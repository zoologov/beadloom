"""Blocked transitions and restart after loss of a live, authorised writer."""

from __future__ import annotations

from dataclasses import replace

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.role_authority import Scenario
from tests.support.transfer_authority import checkpoint
from tests.support.work_protocol import cli, role_host

from beadloom.application.work.destinations import Destinations
from beadloom.application.work.leases import LeaseRegistry
from beadloom.application.work.projection import WorkingFiles
from beadloom.application.work.role_model import Finish
from beadloom.application.work.tracker import PartialOperationError, TrackerError
from beadloom.application.work.transfer import Transfers
from beadloom.application.work.transfer_model import Take
from beadloom.infrastructure.work_host.journal import Operations

scenarios("../../../application/work-flow/enforced_guards.feature")


@given("the caller has no hooks or client plugin", target_fixture="case")
def _scenario(tmp_path):
    s = Scenario(tmp_path)
    assert not (s.rig.controls.root / ".git").exists()
    return s


@given(
    parsers.re(
        r"(?P<condition>(?:the task|a direct|mandatory pre|the caller|a required|a mandatory).+)"
    ),
    target_fixture="attempt",
)
def _prepare(case, condition):
    root = case.rig.controls.root
    role, action, body, entry = "dev", "claim", dict(candidate=case.revision), None
    if condition.startswith("the caller reports"):
        case.take("dev")
        action = "record_check"
        body["evidence_id"] = "unverified-client-success"
    if condition.startswith("the caller submits"):
        case.through_test()
        case.take("review")
        role, action, entry = "review", "review", "checkpoint"
        body = dict(
            candidate=case.revision,
            decision="approve",
            findings=[],
            evidence_ids=["proof-review.verdict"],
        )
    host = role_host(case, role)
    view = cli(root, {"task": case.ids[role]}, host)
    command = dict(view["requests"][action], request_id="attempt", input=body)
    if condition.startswith("the task"):
        case.project.tracker.rows[0].update(status="in_progress", assignee="other")
    elif condition.startswith("a direct"):
        folder = host.controls.binding.workspace
        (folder / "outside").write_bytes(b"proposed")
        verify = case.rooms.verify
        case.rooms.verify = lambda *args: replace(
            verify(*args), changed_paths=tuple(p.name for p in folder.iterdir())
        )
    elif condition.startswith("mandatory pre"):
        host = replace(host, controls=replace(host.controls, isolation=lambda: None))
    elif condition.startswith("a required"):
        host = replace(host, rooms=None)
    elif condition.startswith("a mandatory"):

        def timeout():
            raise TimeoutError("private diagnostic")

        host = replace(host, controls=replace(host.controls, transitions=timeout))
    return host, command, entry


@when("the caller requests the next managed transition", target_fixture="report")
def _attempt(case, attempt):
    host, command, entry = attempt
    tracker = case.project.tracker
    before = tracker.read()
    path = case.project.folder / "ACTIVE.md"
    active = path.read_bytes()
    reply = cli(case.rig.controls.root, command, host, write=True, entry=entry)
    assert before == tracker.read() and active == path.read_bytes()
    assert "private diagnostic" not in str(reply)
    with case.rig.journal.locked() as tx:
        assert tx.pending("ORD-17") is None
        assert tx.read("ORD-17").version == command["expected_version"]
    return reply


@then(parsers.parse("the result is {result}"))
def _result(report, result):
    expected = {
        "a claim conflict": ("conflict", "stale_claim"),
        "refused on candidate comparison": ("refused", "scope_conflict"),
        "write role unavailable": ("unavailable", "isolation_unverified"),
        "missing verified evidence": ("refused", "unverified_evidence"),
        "blocked with missing capability": ("unavailable", "role_source_required"),
        "an error with no advancement": ("unavailable", "transitions_unverified"),
        "rejected before any write": ("invalid", "wrong_command"),
    }
    assert (report["outcome"], report["reason"]) == expected[result], report
    assert not report["allowed_actions"]


@then("the report names the rule, coverage and enforcement point")
def _guard(report, attempt):
    guard = report["guard"]
    assert guard["rule"] == report["reason"]
    assert guard["coverage"] == attempt[1]["action"]
    assert guard["enforcement_point"] == ("command" if attempt[2] else "transition")


def _worker(s, controls):
    return Transfers(s.rig.journal, controls, s.ports(), s.rooms)


@given(
    "a tracker comment was persisted and the required ACTIVE hook failed",
    target_fixture="interrupted",
)
def _interrupt(tmp_path, monkeypatch):
    s = Scenario(tmp_path)
    actor = _worker(s, s.controls("dev"))
    actor.apply(actor.inspect(), Take(s.revision), "claim")

    def fail(*args):
        raise OSError("projection unavailable")

    with monkeypatch.context() as patch:
        patch.setattr(WorkingFiles, "publish", fail)
        with pytest.raises(PartialOperationError) as err:
            actor.apply(actor.inspect(), checkpoint(s.revision), "save")
    assert err.value.missing == ("active",)
    assert len(s.project.tracker.comments(s.ids["dev"])) == 1
    assert b"Added failing test" not in (s.project.folder / "ACTIVE.md").read_bytes()
    return s


def _retry(s, channel, monkeypatch):
    actor = _worker(s, channel)
    observed = []
    written = []
    observe, write = Destinations.observe, Destinations.write

    def read(self, change, token, name):
        observed.append(name)
        return observe(self, change, token, name)

    def publish(self, change, token, name, authorise):
        if name == "active":
            assert "comment" in observed
        written.append(name)
        write(self, change, token, name, authorise)

    with monkeypatch.context() as patch:
        patch.setattr(Destinations, "observe", read)
        patch.setattr(Destinations, "write", publish)
        assert actor.inspect().actions == ("checkpoint",)
        answer = actor.retry_pending()
    assert answer.request_id == "save" and answer.checkpoint == 1
    return written


@when(
    "the operator restarts the coordinator and retries the same request", target_fixture="writes"
)
def _restart(interrupted, monkeypatch):
    return _retry(interrupted, interrupted.controls("dev"), monkeypatch)


@then("the writer reconciles the recorded comment before projecting ACTIVE")
def _reconciled(writes):
    assert writes == ["active"]


def _one(s):
    assert len(s.project.tracker.comments(s.ids["dev"])) == 1
    assert (s.project.folder / "ACTIVE.md").read_bytes().count(b"Added failing test") == 1
    with s.rig.journal.locked() as tx:
        assert tx.pending("ORD-17") is None


@then("one checkpoint is confirmed and the next role becomes eligible only once")
def _release(interrupted):
    s = interrupted
    _one(s)
    assert not s.coordinator().inspect().ready
    actor = s.coordinator("dev")
    view = actor.inspect()
    result = actor.apply(view, Finish(s.revision), "finish")
    assert actor.apply(view, Finish(s.revision), "finish") == result
    assert s.coordinator().inspect().ready == (s.ids["test"],)
    assert s.project.tracker.events.count("close") == 1


@given(
    "an enrolled assignment with a confirmed comment and a pending ACTIVE update",
    target_fixture="operation",
)
def _enrolled(tmp_path):
    s = Scenario(tmp_path)
    registry = LeaseRegistry(authenticate=lambda: "dev")
    stopped = []
    grant = registry.issue(s.controls("dev").binding, stop=lambda b: stopped.append(b) is None)
    return s, registry, stopped, grant


@when(
    parsers.parse("the authority loses {control} before writing ACTIVE"), target_fixture="partial"
)
def _lose(operation, control, monkeypatch):
    s, registry, _, grant = operation
    channel = s.controls("dev", lease=grant.generation)
    name = {
        "transition authority": "transitions",
        "protected integration": "integration",
        "isolation": "isolation",
    }[control]
    lost = False

    def probe():
        return None if lost else getattr(channel, name)()

    def retire(binding):
        registry.revoke(binding, lambda _: True)

    isolated = replace(
        channel, current=lambda: registry.current(grant), retire=retire, **{name: probe}
    )
    actor = _worker(s, isolated)
    actor.apply(actor.inspect(), Take(s.revision), "claim")
    confirm = Operations.confirm

    def interrupted(tx, request_id, step, proof):
        nonlocal lost
        confirm(tx, request_id, step, proof)
        if request_id == "save" and step == "records":
            assert len(s.project.tracker.comments(s.ids["dev"])) == 1
            lost = True

    with monkeypatch.context() as patch:
        patch.setattr(Operations, "confirm", interrupted)
        view = actor.inspect()
        with pytest.raises(PartialOperationError) as err:
            actor.apply(view, checkpoint(s.revision), "save")
    return actor, view, err.value


@then("the operation stays partial and further work is frozen")
def _frozen(operation, partial):
    s, _, _, _ = operation
    actor, view, error = partial
    assert error.missing == ("active",) and "comment" in error.verified
    with pytest.raises(TrackerError):
        actor.apply(view, checkpoint(s.revision), "other")
    assert b"Added failing test" not in (s.project.folder / "ACTIVE.md").read_bytes()


@then("the authority preserves the comment and revokes existing write access")
def _retired(operation):
    s, registry, stopped, grant = operation
    assert registry.current(grant) is None and stopped == [grant]
    assert len(s.project.tracker.comments(s.ids["dev"])) == 1


@when(
    "all three controls are restored and the operator reconciles the recorded effects",
    target_fixture="recovered",
)
def _restore(operation, partial, monkeypatch):
    s, registry, stopped, old = operation
    new = registry.issue(old)
    assert new.generation != old.generation
    controls = replace(
        s.controls("dev", lease=new.generation), current=lambda: registry.current(new)
    )
    with pytest.raises(TrackerError, match="stale_claim"):
        _worker(s, controls).inspect()

    def replaces(grant, previous, request_id):
        return (
            grant == new
            and stopped == [old]
            and previous == old.generation
            and request_id == "save"
            and registry.current(new) == new
        )

    approved = replace(controls, replaces=replaces)
    actor = _worker(s, approved)
    with pytest.raises(TrackerError, match="stale_context"):
        actor.apply(partial[1], checkpoint(s.revision), "save")
    writes = _retry(s, approved, monkeypatch)
    assert _worker(s, controls).inspect().checkpoint == 1
    with pytest.raises(TrackerError, match="stale_binding"):
        partial[0].inspect()
    return writes


@then("fresh inspection and authorisation allow only the missing effect to run")
def _only_active(recovered):
    assert recovered == ["active"]


@then("exactly one checkpoint is confirmed")
def _confirmed(operation):
    _one(operation[0])
