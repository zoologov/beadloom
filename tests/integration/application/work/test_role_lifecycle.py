"""Transitions cannot be manufactured from a tracker edit or a previous review round."""

from __future__ import annotations

import pytest
from tests.support.role_authority import B, C, Scenario

from beadloom.application.work.role_model import Finish, Repair, Review, Rework
from beadloom.application.work.tracker import PartialOperationError, TrackerError


def test_multiple_dev_tasks_survive_restart_and_release_one_test(tmp_path):
    s = Scenario(tmp_path, "feature", extra=True)
    assert set(s.coordinator().inspect().ready) == {s.ids["dev"], s.ids["second"]}
    s.finish("dev", at=B)
    view = s.coordinator().inspect()
    assert view.ready == (s.ids["second"],)
    assert view.finished == (s.ids["dev"],)
    other = s.take("second", principal="author2")
    assert s.coordinator().inspect().active == ((s.ids["second"], "author2"),)
    other.apply(other.inspect(), Finish(B), "finish2")
    assert s.coordinator().inspect().ready == (s.ids["test"],)


def test_rework_keeps_ids_and_history_but_invalidates_every_old_claim(tmp_path):
    s = Scenario(tmp_path)
    ids = s.ids.copy()
    s.through_test()
    result = s.review("request_changes")
    assert s.coordinator().inspect().ready == ()
    c = s.coordinator()
    with pytest.raises(TrackerError):
        c.apply(c.inspect(), Rework(B, "invented"), "bad")
    c.apply(c.inspect(), Rework(B, result.request), "return")
    after = s.coordinator().inspect()
    assert after.round == 2 and after.ready == (ids["dev"],)
    assert after.reviews[-1].findings == ("R1",)
    assert all(not row.get("assignee") for row in s.project.tracker.read())
    with pytest.raises(TrackerError):
        s.take("dev")
    from beadloom.application.work.transfer import Transfers

    recipient = Transfers(
        s.rig.journal, s.controls("dev", claim=2, lease="new-dev"), s.ports(), s.rooms
    )
    assert recipient.inspect().rework_findings == ("R1",)
    s.finish("dev", at=C, claim=2, lease="new-dev")
    s.finish("test", claim=2, lease="new-test")
    s.review(claim=2, lease="new-review")
    s.finish("tech-writer")
    proof = s.coordinator().certificate()
    assert proof.candidate == C
    assert [r.subject.candidate for r in s.coordinator().inspect().reviews] == [B, C]
    assert {r["id"] for r in s.project.tracker.read()} == set(ids.values())


def test_role_closure_survives_lost_response(tmp_path):
    s = Scenario(tmp_path)
    actor = s.take("dev", at=B)
    view = actor.inspect()
    s.project.tracker.lose_after = "close"
    with pytest.raises(PartialOperationError):
        actor.apply(view, Finish(B), "finish")
    with pytest.raises(TrackerError):
        s.take("test")
    from beadloom.application.work.transfer import Transfers

    with pytest.raises(TrackerError, match="item_busy"):
        Transfers(s.rig.journal, s.controls("dev"), s.ports(), s.rooms).inspect()
    recovered = s.coordinator("dev").retry_pending()
    assert recovered == actor.apply(view, Finish(B), "finish")
    assert s.project.tracker.events.count("close") == 1
    assert s.coordinator().inspect().ready == (s.ids["test"],)


@pytest.mark.parametrize("relation", ["unrelated", "shared", "duplicate"])
def test_pending_finish_role_tracks_only_relevant_project_records(tmp_path, relation):
    from dataclasses import replace

    from tests.support.project_records import book, problem

    from beadloom.application.work.project_model import Resolution
    from beadloom.application.work.tracker import ProjectChange

    s = Scenario(tmp_path)
    actor = s.take("dev", at=B)
    other = book(s.rig, "ORD-18")
    notice = ProjectChange(
        "shop", "ORD-17", "accurate-order-counts", (), "intake", observations=(problem(),)
    )
    s.records.intake("first", notice)
    second = replace(notice, key="ORD-18", outcome="delivery")
    if relation == "shared":
        second = replace(second, issues=(1,), observations=(problem(1),))
    else:
        second = replace(second, observations=(replace(problem(), summary="Delivery delay"),))
    other.intake("second", second)
    if relation == "duplicate":
        s.records.decide(
            "duplicate",
            Resolution(
                1, "duplicate", "Same inputs", "owner", "verified-match", B, duplicate_of=2
            ),
        )

    view = actor.inspect()
    s.project.tracker.lose_after = "close"
    with pytest.raises(PartialOperationError):
        actor.apply(view, Finish(B), "finish")
    before = s.records.check("ORD-17")
    updated = replace(
        second.observations[0], number=1 if relation == "shared" else 2, observed="Late"
    )
    other.intake("new", replace(second, observations=(updated,)))
    after = s.records.check("ORD-17")
    assert before.digest != after.digest
    assert before.blocking == after.blocking
    with pytest.raises(TrackerError, match="stale_context"):
        actor.apply(view, Finish(B), "finish")
    fresh = s.coordinator("dev")
    if relation == "unrelated":
        result = fresh.retry_pending()
        assert result == actor.apply(view, Finish(B), "finish")
        assert s.coordinator().inspect().ready == (s.ids["test"],)
    else:
        with pytest.raises(PartialOperationError) as error:
            fresh.retry_pending()
        assert str(error.value.__cause__) == "intent_mismatch"
        assert fresh.inspect().pending == "finish"
    assert s.project.tracker.events.count("close") == 1
    assert s.records.check("ORD-17") == after


def test_review_requires_a_distinct_identity_and_isolated_view(tmp_path):
    s = Scenario(tmp_path)
    s.through_test()
    for principal in ("dev", "author"):
        with pytest.raises(TrackerError, match="independent_review"):
            s.take("review", principal=principal)
    s.separated = False
    with pytest.raises(TrackerError, match="independent_review"):
        s.take("review")
    assert "assignee" not in s.project.tracker._task(s.ids["review"])


def test_a_checkpoint_is_not_a_verdict(tmp_path):
    s = Scenario(tmp_path)
    s.through_test()
    session = s.take("review")
    with pytest.raises(TrackerError):
        session.apply(session.inspect(), Finish(B), "unsupported")
    s.verdict = "request_changes"
    with pytest.raises(TrackerError):
        session.apply(
            session.inspect(), Review(B, "approve", (), ("proof-review.verdict",)), "fake"
        )
    assert not s.coordinator().inspect().reviews


@pytest.mark.parametrize(
    "rule", ["dev.red", "dev.implementation", "workspace.seal", "assignment.scope"]
)
def test_required_duty_cannot_be_waived(tmp_path, rule):
    s = Scenario(tmp_path)
    session = s.take("dev", at=B)
    s.missing.add(rule)
    with pytest.raises(TrackerError, match=rule):
        session.apply(session.inspect(), Finish(B), "bad")
    assert s.project.tracker.events.count("close") == 0


def test_due_checkpoint_blocks_advancement(tmp_path):
    s = Scenario(tmp_path)
    session = s.take("dev", at=B)
    s.steps = 5
    with pytest.raises(TrackerError, match="checkpoint_due"):
        session.apply(session.inspect(), Finish(B), "late")


def test_repair_budget_does_not_reset_with_the_client(tmp_path):
    s = Scenario(tmp_path)
    s.through_test()
    s.review()
    s.take("tech-writer")
    for i in range(3):
        s.failure = f"drift-{i}"
        service = s.coordinator()
        service.apply(service.inspect(), Repair(B, s.failure), s.request())
    c = s.coordinator()
    assert len(c.inspect().repairs) == 3
    s.failure = "drift-3"
    with pytest.raises(TrackerError, match="repair_exhausted"):
        c.apply(c.inspect(), Repair(B, s.failure), "overflow")


def test_overdue_approved_reviewer_can_refresh_and_repeat_the_verdict(tmp_path):
    from tests.support.transfer_authority import checkpoint

    from beadloom.application.work.transfer import Transfers

    s = Scenario(tmp_path)
    s.through_test()
    session = s.take("review")
    s.verdict = "approve"
    verdict = Review(B, "approve", (), ("proof-review.verdict",))
    session.apply(session.inspect(), verdict, "approve")
    s.steps = 5
    with pytest.raises(TrackerError, match="checkpoint_due"):
        session.apply(session.inspect(), Finish(B), "late")
    reviewer = Transfers(s.rig.journal, s.controls("review"), s.ports(), s.rooms)
    assert reviewer.inspect().actions == ("checkpoint",)
    with pytest.raises(TrackerError):
        reviewer.apply(reviewer.inspect(), checkpoint(B, "other", previous=1), "offer")
    reviewer.apply(reviewer.inspect(), checkpoint(B, previous=1), "refresh")
    s.steps = 0
    assert session.inspect().actions == ("review",)
    session.apply(session.inspect(), verdict, "reapprove")
    session.apply(session.inspect(), Finish(B), "finish")
    assert [r.subject.checkpoint for r in s.coordinator().inspect().reviews] == [1, 2]
    s.finish("tech-writer")
    assert [r.subject.checkpoint for r in s.coordinator().certificate().reviews] == [2]


@pytest.mark.parametrize("decision", ["approve", "request_changes"])
def test_exact_pending_review_survives_the_checkpoint_boundary(tmp_path, decision):
    from dataclasses import replace

    s = Scenario(tmp_path)
    s.through_test()
    s.take("review")
    s.verdict = decision
    steps = iter((0, 0))
    s.sources = replace(s.sources, steps_since=lambda *_: next(steps, 5))
    reviewer = s.coordinator("review")
    findings = ("R1",) if decision == "request_changes" else ()
    verdict = Review(B, decision, findings, ("proof-review.verdict",))
    with pytest.raises(PartialOperationError):
        reviewer.apply(reviewer.inspect(), verdict, "decision")
    reopened = s.coordinator("review")
    with pytest.raises(TrackerError, match="intent_mismatch"):
        reopened.apply(reopened.inspect(), replace(verdict, evidence_ids=("other",)), "decision")
    s.separated = False
    with pytest.raises(TrackerError, match="independent_review_required"):
        reopened.apply(reopened.inspect(), verdict, "decision")
    s.separated = True
    resume = reopened.inspect()
    resumed = reopened.apply(resume, verdict, "decision")
    assert len(s.coordinator().inspect().reviews) == 1
    assert resumed == reopened.apply(resume, verdict, "decision")
    if decision == "request_changes":
        with pytest.raises(TrackerError, match="wrong_role"):
            reopened.inspect()
        return
    with pytest.raises(TrackerError, match="checkpoint_due"):
        reopened.apply(reopened.inspect(), Finish(B), "finish")
