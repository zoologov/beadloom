"""Negative cases across host boundaries, retries and independent review."""

from __future__ import annotations

from dataclasses import replace

import pytest
from tests.support.role_authority import B, C, Scenario, green, publication
from tests.support.transfer_authority import checkpoint

from beadloom.application.work.role_model import Complete, Finish, Rework
from beadloom.application.work.tracker import PartialOperationError, TrackerError
from beadloom.application.work.transfer import Transfers
from beadloom.application.work.transfer_model import Offer, Take


def test_missing_wave_and_scheduling_conflicts_are_not_dispatchable(tmp_path):
    s = Scenario(tmp_path, extra=True)
    plan = s.sources.schedule
    s.sources = replace(s.sources, schedule=lambda ready: None)
    with pytest.raises(TrackerError, match="unverified_wave"):
        s.coordinator().inspect()
    s.sources = replace(
        s.sources, schedule=lambda ready: replace(plan(ready), findings=("conflict",))
    )
    with pytest.raises(TrackerError, match="unverified_wave"):
        s.take("dev")
    assert s.project.tracker.events == ["allocate"]


def test_wave_owner_is_preserved_until_all_members_finish(tmp_path):
    s = Scenario(tmp_path, extra=True)
    owner = s.coordinator().inspect().owner
    s.finish("dev", at=B)
    assert s.coordinator().inspect().owner == owner
    s.finish("second")
    assert s.coordinator().inspect().owner == s.ids["test"]


def test_same_reviewer_cannot_reuse_a_stale_resolution(tmp_path):
    s = Scenario(tmp_path)
    s.through_test()
    old = s.review("request_changes")
    c = s.coordinator()
    c.apply(c.inspect(), Rework(B, old.request), "return")
    s.finish("dev", at=C, claim=2, lease="new-dev")
    s.finish("test", claim=2, lease="new-test")
    s.missing.add("review.resolved")
    with pytest.raises(TrackerError, match=r"review\.resolved"):
        s.review(claim=2, lease="new-review")
    assert [r.action for r in s.coordinator().inspect().reviews] == ["request_changes"]
    assert not s.coordinator().inspect().ready


def test_forged_finish_or_a_stale_grant_cannot_close_a_task(tmp_path):
    s = Scenario(tmp_path)
    actor = s.take("dev", at=B)
    view = actor.inspect()
    with pytest.raises(TrackerError, match="stale_context"):
        actor.apply(replace(view, context_receipt="1.forged"), Finish(B), "forged")
    with pytest.raises(TrackerError):
        actor.apply(view, Finish(C), "stale")
    s.denied.add("finish_role")
    with pytest.raises(TrackerError):
        actor.apply(view, Finish(B), "denied")
    assert "close" not in s.project.tracker.events


@pytest.mark.parametrize("withdraw", ["dev", "records", "checkpoint"])
def test_dev_cannot_read_after_revocation_during_final_report(tmp_path, monkeypatch, withdraw):
    from tests.support.project_records import problem
    from tests.support.work_protocol import role_host

    from beadloom.application.work import bridge
    from beadloom.application.work.protocol import dispatch
    from beadloom.application.work.tracker import ProjectChange

    s = Scenario(tmp_path)
    s.take("dev")
    s.records.intake(
        "notice",
        ProjectChange(
            "shop", "ORD-17", "accurate-order-counts", (), "intake", observations=(problem(),)
        ),
    )
    host = role_host(s, "dev")
    live = True
    channel = host.controls if withdraw == "dev" else s.records.controls
    revocable = replace(channel, current=lambda: channel.current() if live else None)
    if withdraw == "dev":
        host = replace(host, controls=revocable)
    elif withdraw == "records":
        monkeypatch.setattr(s.records, "controls", revocable)
    report = s.records.report
    instructions = bridge.instructions

    def revoke_during_report(tx, key):
        nonlocal live
        result = report(tx, key)
        live = False
        if withdraw == "checkpoint":
            s.denied.add("checkpoint")
        return result

    def before_final_read(*args):
        monkeypatch.setattr(s.records, "report", revoke_during_report)
        return instructions(*args)

    monkeypatch.setattr(bridge, "instructions", before_final_read)
    answer = dispatch(
        s.rig.controls.root, {"task": s.ids["dev"]}, write=False, tracker=lambda _: (), host=host
    )
    assert not live
    assert answer["outcome"] == ("refused" if withdraw == "checkpoint" else "conflict")
    assert (
        answer["reason"]
        == {
            "dev": "stale_binding",
            "records": "authority_mismatch",
            "checkpoint": "not_authorised",
        }[withdraw]
    )
    assert not answer["allowed_actions"]
    assert {"issue_records", "checkpoint", "decisions", "requests", "context_receipt"}.isdisjoint(
        answer
    )


def test_repair_after_partial_reopen_preserves_the_review_and_all_ids(tmp_path):
    s = Scenario(tmp_path)
    s.through_test()
    rejection = s.review("request_changes")
    c = s.coordinator()
    s.project.tracker.lose_after = "reopen"
    with pytest.raises(PartialOperationError):
        c.apply(c.inspect(), Rework(B, rejection.request), "return")
    assert s.coordinator().retry_pending().round == 2
    assert s.project.tracker.events.count("reopen") == 3
    assert s.coordinator().inspect().ready == (s.ids["dev"],)


def test_unauthorised_and_overdue_handoffs_only_allow_a_checkpoint(tmp_path):
    s = Scenario(tmp_path)
    actor = Transfers(s.rig.journal, s.controls("dev"), s.ports(), s.rooms)
    s.denied.add("claim")
    with pytest.raises(TrackerError, match="not_authorised"):
        actor.apply(actor.inspect(), Take(s.revision), "denied")
    s.denied.clear()
    actor.apply(actor.inspect(), Take(s.revision), "claim")
    actor.apply(actor.inspect(), checkpoint(s.revision), "save")
    s.steps = 5
    with pytest.raises(TrackerError, match="checkpoint_due"):
        actor.apply(actor.inspect(), Offer(1, "receiver"), "late")
    actor.apply(actor.inspect(), checkpoint(s.revision, previous=1), "fresh")
    assert actor.inspect().checkpoint == 2


def test_late_red_test_does_not_establish_prior_evidence(tmp_path):
    s = Scenario(tmp_path)
    s.sources = replace(
        s.sources, measure=lambda who, rule: replace(s.measure(who, rule), sequence=3)
    )
    with pytest.raises(TrackerError, match="red_after_implementation"):
        s.finish("dev", at=B)


def test_skipped_suite_cannot_unlock_review(tmp_path):
    s = Scenario(tmp_path)
    s.finish("dev", at=B)
    actor = s.take("test")
    original = s.rooms.verify

    def incomplete(*args):
        report = original(*args)
        return replace(
            report,
            evidence=tuple(
                replace(e, outcome="skipped", omission_reason="no runner")
                if e.check == "suite"
                else e
                for e in report.evidence
            ),
        )

    s.rooms.verify = incomplete
    with pytest.raises(TrackerError, match="required_check:suite"):
        actor.apply(actor.inspect(), Finish(B), "skip")
    assert not s.coordinator().inspect().ready


def test_revocation_while_the_remote_checks_are_pending_stops_completion(tmp_path):
    s = Scenario(tmp_path)
    cert = s.through_docs()
    s.channel = publication(cert)
    s.remote = green(cert)
    actor = s.coordinator()
    view = actor.inspect()
    s.stale.add("proof-workspace.seal")
    with pytest.raises(TrackerError, match=r"workspace\.seal"):
        actor.apply(view, Complete(B), "end")
    assert "complete" in s.coordinator().inspect().actions
    assert not any("WORK COMPLETE" in str(r) for r in s.project.tracker.rows)


def test_rework_needs_the_rejected_workspace_to_be_retired(tmp_path):
    s = Scenario(tmp_path)
    s.through_test()
    decision = s.review("request_changes")
    s.missing.add("workspace.seal")
    c = s.coordinator()
    with pytest.raises(TrackerError, match=r"workspace\.seal"):
        c.apply(c.inspect(), Rework(B, decision.request), "return")
    assert not s.project.tracker.events.count("reopen")


@pytest.mark.parametrize("operation", ["offer", "record_check"])
def test_overdue_reservation_is_recoverable_only_with_live_authority(tmp_path, operation):
    from beadloom.application.work.transfer_model import RecordCheck

    s = Scenario(tmp_path)
    s.take("dev")
    actor = Transfers(s.rig.journal, s.controls("dev"), s.ports(), s.rooms)
    command = Offer(1, "next") if operation == "offer" else RecordCheck(s.revision, "run-suite")
    s.project.settled = False
    with pytest.raises(PartialOperationError):
        actor.apply(actor.inspect(), command, "interrupted")
    assert not s.rooms.frozen
    s.project.settled = True
    s.steps = 5
    s.denied.add(operation)
    with pytest.raises(TrackerError):
        actor.retry_pending()
    s.denied.clear()
    s.steps = None
    with pytest.raises(PartialOperationError):
        actor.retry_pending()
    assert not s.rooms.frozen
    s.steps = 5
    fresh = Transfers(s.rig.journal, s.controls("dev"), s.ports(), s.rooms)
    result = fresh.retry_pending()
    assert result.request_id == "interrupted"
    assert not fresh.inspect().pending
    if operation == "offer":
        assert len(s.rooms.frozen) == 1
    else:
        assert result.measurement["reference"] == "run-suite"


def test_pending_check_pins_measurement_across_processes(tmp_path):
    from beadloom.application.work.transfer_model import RecordCheck

    s = Scenario(tmp_path)
    s.take("dev")
    actor = Transfers(s.rig.journal, s.controls("dev"), s.ports(), s.rooms)
    s.project.settled = False
    command = RecordCheck(s.revision, "run-suite")
    with pytest.raises(PartialOperationError):
        actor.apply(actor.inspect(), command, "interrupted")
    s.project.settled = True
    verify = s.rooms.verify

    def changed(*args):
        proof = verify(*args)
        return replace(
            proof,
            evidence=tuple(
                replace(m, command="other") if m.reference == "run-suite" else m
                for m in proof.evidence
            ),
        )

    s.rooms.verify = changed
    fresh = Transfers(s.rig.journal, s.controls("dev"), s.ports(), s.rooms)
    with pytest.raises(PartialOperationError) as err:
        fresh.retry_pending()
    assert str(err.value.__cause__) == "evidence_changed"
    assert fresh.inspect().pending == "interrupted"
    s.rooms.verify = verify
    assert fresh.retry_pending().request_id == "interrupted"
    assert not fresh.inspect().pending


def test_permission_revoked_during_settlement_prevents_claim(tmp_path):
    s = Scenario(tmp_path)

    def settled(_):
        s.denied.add("claim")
        return True

    ports = replace(s.ports(), settled=settled)
    actor = Transfers(s.rig.journal, s.controls("dev"), ports, s.rooms)
    before = list(s.project.tracker.events)
    with pytest.raises(PartialOperationError) as err:
        actor.apply(actor.inspect(), Take(s.revision), "claim-revoked")
    assert str(err.value.__cause__) == "not_authorised"
    assert s.project.tracker.events == before


def _long_lived_controls(rig):
    for name in ("transitions", "integration", "isolation"):
        proof = getattr(rig.controls, name)
        setattr(
            rig.controls,
            name,
            replace(proof, observation=replace(proof.observation, expires_at=900)),
        )


@pytest.mark.parametrize("action", ["create", "finish_role"])
def test_settlement_must_fit_remaining_client_lifetime(tmp_path, action):
    from tests.support.work_protocol import planning_host, role_host

    from beadloom.application.work.inspection import Selection

    if action == "create":
        project, host = planning_host(tmp_path)
        selector = Selection(key="ORD-17")
    else:
        s = Scenario(tmp_path)
        s.take("dev", at=B)
        project = s.project
        _long_lived_controls(project.rig)
        host = role_host(s, "dev")
        # Role sessions copy the rig. Drive the session and the record source together.
        host = replace(
            host, controls=replace(host.controls, clock=lambda: project.rig.controls.now)
        )
        selector = Selection(task=s.ids["dev"])
    rig = project.rig
    _long_lived_controls(rig)
    root = rig.controls.root
    before = host.inspect(root, selector)
    command = dict(before["requests"][action], request_id="late-effect")
    deadline = int(command["context_receipt"].partition(".")[0])
    rig.controls.now = deadline - 1
    events = list(project.tracker.events)

    def settle(_):
        rig.controls.now = deadline
        return True

    delayed = replace(host, ports=replace(host.ports, settled=settle))
    with pytest.raises(PartialOperationError):
        delayed.apply(root, command)
    assert rig.controls.now == deadline
    assert project.tracker.events == events
    pending = host.inspect(root, selector)
    assert pending["pending_request"] == "late-effect"
    assert host.apply(root, pending["requests"][action])["outcome"] == "ok"
    assert (
        project.tracker.events[len(events) :].count("allocate" if action == "create" else "close")
        == 1
    )


def test_activated_creator_loses_read_permission_during_last_report(tmp_path, monkeypatch):
    from tests.support.work_protocol import planning_host

    from beadloom.application.work import bridge
    from beadloom.application.work.inspection import Selection

    project, host = planning_host(tmp_path)
    root = project.rig.controls.root
    key = Selection(key="ORD-17")
    create = host.inspect(root, key)["requests"]["create"]
    host.apply(root, dict(create, request_id="make"))
    assert host.inspect(root, key)["tasks"]
    report = project.records.report
    instructions = bridge.instructions

    def revoke(tx, item):
        result = report(tx, item)
        monkeypatch.setattr(host.planner, "_permissions", lambda _: frozenset())
        return result

    def arm(*args):
        monkeypatch.setattr(project.records, "report", revoke)
        return instructions(*args)

    monkeypatch.setattr(bridge, "instructions", arm)
    with pytest.raises(TrackerError, match="not_authorised"):
        host.inspect(root, key)


def test_plan_cannot_extend_public_deadline_under_a_fresh_native_ticket(tmp_path, monkeypatch):
    from tests.support.project_records import book
    from tests.support.transfer_authority import prepared

    from beadloom.application.work.bridge import WorkHost
    from beadloom.application.work.inspection import Selection
    from beadloom.application.work.plan_model import PlanningError

    f = prepared(tmp_path, issues=(), approve=False)
    f.records = book(f.rig)
    f.records.initialise()
    rig = f.rig
    _long_lived_controls(rig)
    planner = rig.service()
    host = WorkHost(rig.journal, rig.controls.channel(), f.ports(), b"k" * 32, planner=planner)
    root = rig.controls.root
    selector = Selection(key="ORD-17")
    view = host.inspect(root, selector)
    command = dict(
        view["requests"]["submit_plan"],
        request_id="late-plan",
        input=dict(
            key="ORD-17", stage="scope", artifact_id="scope", digest=planner.digest("scope")
        ),
    )
    deadline = int(command["context_receipt"].partition(".")[0])
    rig.controls.now = deadline - 1
    advance = planner._advance

    def slow(*args):
        result = advance(*args)
        rig.controls.now = deadline
        return result

    monkeypatch.setattr(planner, "_advance", slow)
    with pytest.raises(PlanningError, match="stale_context"):
        host.apply(root, command)
    assert rig.controls.now == deadline
    assert host.inspect(root, selector)["version"] == view["version"]


def test_no_allocation_after_revocation_inside_final_artifact_lookup(tmp_path, monkeypatch):
    from tests.support.work_protocol import planning_host

    from beadloom.application.work.inspection import Selection

    project, host = planning_host(tmp_path)
    root = project.rig.controls.root
    selector = Selection(key="ORD-17")
    create = host.inspect(root, selector)["requests"]["create"]
    original = host.planner._artifact
    permissions = host.planner._permissions
    revoked = False

    def lookup(name):
        nonlocal revoked
        artifact = original(name)
        revoked = True
        monkeypatch.setattr(host.planner, "_permissions", lambda _: frozenset())
        return artifact

    validate = host.planner._context

    def after_context(*args):
        expiry = validate(*args)
        monkeypatch.setattr(host.planner, "_artifact", lookup)
        return expiry

    def settle(_):
        monkeypatch.setattr(host.planner, "_context", after_context)
        return True

    delayed = replace(host, ports=replace(host.ports, settled=settle))
    with pytest.raises(PartialOperationError):
        delayed.apply(root, dict(create, request_id="withdraw-create"))
    assert revoked and not project.tracker.events
    monkeypatch.setattr(host.planner, "_context", validate)
    monkeypatch.setattr(host.planner, "_artifact", original)
    monkeypatch.setattr(host.planner, "_permissions", permissions)
    retry = host.inspect(root, selector)["requests"]["create"]
    assert host.apply(root, retry)["outcome"] == "ok"
    assert project.tracker.events == ["allocate"]


@pytest.mark.parametrize("damage", ["expiry", "binding", "permission", "certify"])
@pytest.mark.parametrize("read_number", [1, 2])
def test_completion_final_marker_read_cannot_outlive_grant(
    tmp_path, monkeypatch, damage, read_number
):
    s = Scenario(tmp_path)
    cert = s.through_docs()
    s.channel = publication(cert)
    s.remote = green(cert)
    actor = s.coordinator()
    view = actor.inspect()
    expiry = int(view.context_receipt.partition(".")[0])
    tracker = s.project.tracker
    events = list(tracker.events)
    original = tracker.comments
    confirm = actor._confirm_access
    settled = actor.ports.settled
    ready = False
    fired = False

    def settle(token):
        nonlocal ready
        ready = True
        return settled(token)

    def verify(*args, **kwargs):
        confirm(*args, **kwargs)
        if ready:
            monkeypatch.setattr(tracker, "comments", delayed)

    reads = 0

    def delayed(task):
        nonlocal fired, reads
        result = original(task)
        reads += 1
        if reads != read_number:
            return result
        fired = True
        if damage in {"permission", "certify"}:
            s.denied.add("complete" if damage == "permission" else "certify")
        elif damage == "expiry":
            actor.controls = replace(actor.controls, clock=lambda: expiry)
        else:
            actor.controls = replace(actor.controls, current=lambda: None)
        return result

    monkeypatch.setattr(actor, "_confirm_access", verify)
    actor.ports = replace(actor.ports, settled=settle)
    with pytest.raises(PartialOperationError):
        actor.apply(view, Complete(B), "end")
    assert fired
    assert tracker.events == events
    monkeypatch.setattr(tracker, "comments", original)
    s.denied.clear()
    fresh = s.coordinator()
    assert fresh.retry_pending().action == "complete"
    assert tracker.events == [*events, "comment"]


@pytest.mark.parametrize("appearance", ["matching", "duplicate", "mismatched"])
def test_completion_visible_during_last_grant_read_is_never_appended(
    tmp_path, monkeypatch, appearance
):
    s = Scenario(tmp_path)
    cert = s.through_docs()
    s.channel = publication(cert)
    s.remote = green(cert)
    actor = s.coordinator()
    view = actor.inspect()
    tracker = s.project.tracker
    events = list(tracker.events)
    original = tracker.comments
    confirm = actor._confirm_access
    permit = actor.source.permit
    settled = actor.ports.settled
    token = None
    target = None
    revealed = False

    def settle(value):
        nonlocal token
        token = value
        return settled(value)

    def verify(*args, **kwargs):
        confirm(*args, **kwargs)
        if token:
            monkeypatch.setattr(tracker, "comments", remember)

    def remember(task):
        nonlocal target
        target = task
        return original(task)

    def grant(binding, action):
        nonlocal revealed
        if target and action == "complete" and not revealed:
            revealed = True
            marker = f"WORK COMPLETE [flow:{token}] ORD-17 {cert.candidate}"
            messages = tracker._task(target).setdefault("messages", [])
            messages.append(marker + " altered" if appearance == "mismatched" else marker)
            if appearance == "duplicate":
                messages.append(marker)
        return permit(binding, action)

    monkeypatch.setattr(actor, "_confirm_access", verify)
    actor.ports = replace(actor.ports, settled=settle)
    actor.source = replace(actor.source, permit=grant)
    if appearance == "matching":
        assert actor.apply(view, Complete(B), "end").action == "complete"
    else:
        with pytest.raises(PartialOperationError):
            actor.apply(view, Complete(B), "end")
    assert revealed
    assert tracker.events == events


def test_completion_requires_a_revocable_local_grant_even_with_valid_permissions(tmp_path):
    s = Scenario(tmp_path)
    cert = s.through_docs()
    s.channel = publication(cert)
    s.remote = green(cert)
    actor = s.coordinator()
    view = actor.inspect()
    events = list(s.project.tracker.events)
    actor.source = replace(actor.source, completion_grant=None)
    with pytest.raises(TrackerError, match="not_authorised"):
        actor.inspect()
    with pytest.raises(TrackerError, match="not_authorised"):
        actor.apply(view, Complete(B), "end")
    assert s.project.tracker.events == events
    assert s.coordinator().inspect().pending is None


def test_completion_grant_is_bound_revocable_and_spent_before_an_uncertain_reply(tmp_path):
    s = Scenario(tmp_path)
    b = s.coordinator().b
    seen = []

    def send():
        seen.append("sent")
        raise OSError("lost reply")

    grant = s.sources.completion_grant(b, "end")
    assert not grant.consume(replace(b, generation="other"), "end", lambda: None, send)
    assert not grant.consume(b, "other", lambda: None, send)
    s.denied.add("certify")
    s.denied.clear()
    assert not grant.consume(b, "end", lambda: None, send)
    replacement = s.sources.completion_grant(b, "end")
    with pytest.raises(OSError, match="lost reply"):
        replacement.consume(b, "end", lambda: None, send)
    assert not replacement.consume(b, "end", lambda: None, send)
    assert seen == ["sent"]


@pytest.mark.parametrize("damage", ["result", "head", "merge"])
def test_direct_completion_rechecks_protection_after_settlement(tmp_path, damage):
    s = Scenario(tmp_path)
    cert = s.through_docs()
    s.channel = publication(cert)
    s.remote = green(cert)
    actor = s.coordinator()
    assert actor.controls.readback is None and not actor.controls.integration().requires_merge
    view = actor.inspect()
    events = list(s.project.tracker.events)
    settled = actor.ports.settled
    integration = actor.controls.integration
    waited = False

    def settle(token):
        nonlocal waited
        waited = True
        if damage == "result":
            workflow, suite = s.remote.checks
            s.remote = replace(s.remote, checks=(workflow, replace(suite, outcome="failure")))
        elif damage == "head":
            s.remote = replace(s.remote, candidate=C)
        else:
            actor.controls = replace(
                actor.controls, integration=lambda: replace(integration(), requires_merge=True)
            )
        return settled(token)

    actor.ports = replace(actor.ports, settled=settle)
    with pytest.raises(PartialOperationError):
        actor.apply(view, Complete(B), "end")
    assert waited and s.project.tracker.events == events
    with actor.store.locked() as tx:
        assert tx.read(view.key).version == view.version
        assert tx.pending(view.key).effects == (("completion", None),)
    s.remote = green(cert)
    fresh = s.coordinator()
    done = fresh.retry_pending()
    assert done.action == "complete" and done.version == view.version + 1
    assert actor.apply(view, Complete(B), "end") == done
    assert s.project.tracker.events == [*events, "comment"]


def test_direct_completion_observes_late_marker_during_last_remote_read(tmp_path):
    s = Scenario(tmp_path)
    cert = s.through_docs()
    s.channel = publication(cert)
    actor = s.coordinator()
    view = actor.inspect()
    tracker = s.project.tracker
    events = list(tracker.events)
    pending = None
    samples = []

    def settle(token):
        nonlocal pending
        pending = token
        return True

    def remote():
        samples.append(pending)
        if pending and samples.count(pending) == 1:
            tracker.comment(
                view.finished[-1], f"WORK COMPLETE [flow:{pending}] ORD-17 {cert.candidate}"
            )
        return green(cert)

    actor.ports = replace(actor.ports, settled=settle)
    actor.remote = remote
    done = actor.apply(view, Complete(B), "end")
    assert pending and samples == [None] * 3 + [pending] * 3
    assert done.action == "complete" and tracker.events == [*events, "comment"]


@pytest.mark.parametrize("during", ["remote", "marker", "renew"])
def test_direct_completion_keeps_integration_fresh_through_dispatch(tmp_path, monkeypatch, during):
    s = Scenario(tmp_path)
    cert = s.through_docs()
    s.channel = publication(cert)
    s.remote = green(cert)
    actor = s.coordinator()
    view = actor.inspect()
    waiting = False
    elapsed = False
    now = actor.controls.clock()
    integration = actor.controls.integration()
    settled = actor.ports.settled
    tracker = s.project.tracker
    original = tracker.comments
    events = list(tracker.events)
    confirm = actor._confirm_access

    def settle(token):
        nonlocal waiting
        waiting = True
        return settled(token)

    def remote():
        nonlocal elapsed
        if waiting and during in {"remote", "renew"}:
            elapsed = True
        return s.remote

    def marker(task):
        nonlocal elapsed
        result = original(task)
        elapsed = True
        return result

    def checked(*args, **kwargs):
        confirm(*args, **kwargs)
        if waiting and during == "marker":
            monkeypatch.setattr(tracker, "comments", marker)

    def proof():
        if elapsed and during == "renew":
            return integration
        return replace(
            integration, observation=replace(integration.observation, expires_at=now + 1)
        )

    actor.controls = replace(actor.controls, integration=proof, clock=lambda: now + int(elapsed))
    actor.ports = replace(actor.ports, settled=settle)
    actor.remote = remote
    monkeypatch.setattr(actor, "_confirm_access", checked)
    with pytest.raises(PartialOperationError):
        actor.apply(view, Complete(B), "end")
    assert elapsed and tracker.events == events
    monkeypatch.setattr(tracker, "comments", original)
    assert s.coordinator().retry_pending().action == "complete"
    assert tracker.events == [*events, "comment"]
