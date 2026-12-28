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
