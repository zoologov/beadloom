"""Executable candidate, review and final acceptance boundaries."""

from __future__ import annotations

from dataclasses import replace

import pytest
from pytest_bdd import given, scenarios, then, when
from tests.support.role_authority import B, C, Scenario, green, publication

from beadloom.application.gate_workflow import workflow_step
from beadloom.application.work.role_model import Complete, Rework
from beadloom.application.work.tracker import TrackerError

scenarios("../../../application/work-flow/protected_roles.feature")


@given("the implementation and test roles finished on revision B", target_fixture="work")
def _project(tmp_path):
    work = Scenario(tmp_path)
    work.through_test()
    return work


@when("an independent reviewer requests changes for R1", target_fixture="verdict")
def _reject(work):
    return work.review("request_changes")


@when("the coordinator resumes and returns the work")
def _return(work, verdict):
    actor = work.coordinator()
    actor.apply(actor.inspect(), Rework(B, verdict.request), "return")


@then("the original developer task is ready and Test is still blocked")
def _check(work):
    wave = work.coordinator().inspect()
    assert wave.ready == (work.ids["dev"],)
    assert work.ids["test"] in wave.blocked
    assert wave.reviews[-1].findings == ("R1",)


@when("the same assignments verify revision C and resolve R1")
def _fix(work):
    work.finish("dev", at=C, claim=2, lease="second-dev")
    work.finish("test", claim=2, lease="second-test")
    work.review(claim=2, lease="second-review")
    work.finish("tech-writer")


@then("both rounds survive and the approved revision is C")
def _recheck(work):
    assert [r.subject.candidate for r in work.coordinator().inspect().reviews] == [B, C]
    proof = work.coordinator().certificate()
    assert proof.candidate == C and proof.reviews[0].refs == ("R1",)
    root = work.rig.controls.root
    source = publication(proof)
    assert workflow_step(root, source).status == "PASS"
    # A provider drops R1 and its witness from both copies of the approval.
    # Every remaining witness is genuine. The trusted requirements are unchanged.
    (review,) = proof.reviews
    assert review.evidence[-1].rule == "review.resolved"
    reduced = replace(
        proof,
        reviews=(replace(review, refs=(), evidence=review.evidence[:-1]),),
        finished=tuple(
            replace(e, evidence=e.evidence[:-1]) if e.subject == review.subject else e
            for e in proof.finished
        ),
    )
    trusted = replace(source.current(root), fingerprint=reduced.fingerprint)
    genuine = {*proof.obligations, *(p for e in proof.finished for p in e.evidence)}
    channel = publication(reduced, current=lambda _: trusted, verified=genuine.__contains__)
    assert workflow_step(root, channel).status == "FAIL"


@when("review and documentation finish without changing B", target_fixture="certificate")
def _approved(work):
    work.review()
    work.finish("tech-writer")
    proof = work.coordinator().certificate()
    work.channel = publication(proof)
    return proof


@then("the detached workflow check passes before the remote suite reports")
def _offline(work):
    assert work.remote is None
    assert workflow_step(work.rig.controls.root, work.channel).passed


@then("a skipped remote suite prevents completion")
def _denied(work, certificate):
    target = green(certificate)
    gate, suite = target.checks
    work.remote = replace(target, checks=(gate, replace(suite, outcome="skipped")))
    c = work.coordinator()
    with pytest.raises(TrackerError, match="protected_check:suite"):
        c.apply(c.inspect(), Complete(B), "too-soon")


@when("all protected checks pass and the maintainer submits completion twice")
def _complete(work, certificate):
    work.remote = green(certificate)
    c = work.coordinator()
    view = c.inspect()
    assert c.apply(view, Complete(B), "final") == work.coordinator().apply(
        view, Complete(B), "final"
    )


@then("exactly one work receipt exists for the original assignments")
def _once(work):
    rows = work.project.tracker.read()
    assert {r["id"] for r in rows} == set(work.ids.values())
    assert sum(str(row).count("WORK COMPLETE") for row in rows) == 1
