"""Detached Gate evidence is evaluated before the independent protected-head checks."""

from __future__ import annotations

from dataclasses import replace

import pytest
from tests.support.role_authority import B, C, Scenario, green, publication

from beadloom.application.gate_boundary import run_bounded
from beadloom.application.gate_workflow import workflow_step
from beadloom.application.work.role_model import Complete
from beadloom.application.work.tracker import PartialOperationError, TrackerError


@pytest.fixture(scope="module")
def published(tmp_path_factory):
    scenario = Scenario(tmp_path_factory.mktemp("published"))
    return scenario.rig.controls.root, scenario.through_docs()


def _step(root, channel):
    return run_bounded("workflow", lambda: workflow_step(root, channel))


def test_detached_verification_has_no_remote_or_tracker_dependency(published, tmp_path):
    root, cert = published
    control = tmp_path / ".beadloom"
    control.mkdir()
    (control / "config.yml").write_bytes((root / ".beadloom/config.yml").read_bytes())
    result = _step(tmp_path, publication(cert))
    assert result.passed and not result.skipped and not result.error
    assert not (tmp_path / ".beads").exists()
    assert not (tmp_path / "private").exists()
    (control / "config.yml").unlink()
    assert not _step(tmp_path, publication(cert)).passed


@pytest.mark.parametrize(
    "field",
    [
        "sequence",
        "issuer",
        "epoch",
        "base",
        "candidate",
        "records",
        "active",
        "fingerprint",
        "policy",
        "paths",
    ],
)
def test_independently_observed_target_must_match_every_binding(published, field):
    root, cert = published
    target = publication(cert).current(root)
    changed = replace(target, **{field: 999 if field == "sequence" else "other"})
    result = _step(root, publication(cert, current=lambda root: changed))
    assert not result.passed and not result.error


def test_untrusted_or_unavailable_evidence_is_an_error(published):
    root, cert = published
    for channel in (
        None,
        publication(cert, load=lambda _: None),
        publication(cert, verified=lambda _: False),
    ):
        result = _step(root, channel)
        assert not result.passed and result.error


def test_in_scope_checks_do_not_excuse_stale_review_or_missing_isolation(published):
    root, cert = published
    for broken in (
        replace(cert, paths=("outside",)),
        replace(cert, authors=("review",)),
        replace(cert, reviews=()),
        replace(cert, round=cert.round + 1),
    ):
        assert not _step(root, publication(broken)).passed
    missing = replace(cert, obligations=cert.obligations[:-1])
    assert _step(root, publication(missing)).error


def test_local_gate_pass_does_not_complete_work(tmp_path):
    s = Scenario(tmp_path)
    cert = s.through_docs()
    s.channel = publication(cert)
    assert _step(s.rig.controls.root, s.channel).passed
    with pytest.raises(TrackerError, match="stale_head"):
        c = s.coordinator()
        c.apply(c.inspect(), Complete(B), "early")
    target = green(cert)
    gate, suite = target.checks
    for broken in (
        replace(target, base=C),
        replace(target, candidate=C),
        replace(target, checks=(gate,)),
        replace(target, checks=(gate, replace(suite, candidate=C))),
        replace(target, checks=(gate, replace(suite, issuer="unknown"))),
        replace(target, checks=(gate, gate, suite)),
        *(
            replace(target, checks=(replace(gate, outcome=v), suite))
            for v in ("neutral", "skipped", "failure", "pending")
        ),
    ):
        s.remote = broken
        c = s.coordinator()
        with pytest.raises(TrackerError):
            c.apply(c.inspect(), Complete(B), "premature")
    assert not any("WORK COMPLETE" in str(row) for row in s.project.tracker.read())
    s.remote = target
    c = s.coordinator()
    view = c.inspect()
    answer = c.apply(view, Complete(B), "final")
    assert s.coordinator().apply(view, Complete(B), "final") == answer
    assert s.coordinator().inspect().actions == ()
    assert sum(str(row).count("WORK COMPLETE") for row in s.project.tracker.read()) == 1


def test_full_route_closes_parent_once_and_recovers_the_marker(tmp_path):
    s = Scenario(tmp_path, "feature")
    cert = s.through_docs()
    s.channel = publication(cert)
    s.remote = green(cert)
    s.project.tracker.lose_after = "comment"
    c = s.coordinator()
    with pytest.raises(PartialOperationError):
        c.apply(c.inspect(), Complete(B), "done")
    assert s.coordinator().retry_pending().action == "complete"
    parent = s.project.tracker._task(s.ids["parent"])
    assert parent["status"] == "closed"
    assert len(parent["messages"]) == 1


def test_beadloom_ci_includes_the_workflow_step_only_for_bound_projects(published):
    from beadloom.application.gate import run_ci_gate

    root, cert = published
    for channel in (None, publication(cert)):
        result = run_ci_gate(root, fail_on=None, no_reindex=True, hub_exports=[], workflow=channel)
        steps = [s for s in result.steps if s.name == "workflow"]
        assert len(steps) == 1 and steps[0].passed == (channel is not None)
        if channel is None:
            assert not result.ok


def test_cli_gate_reports_a_missing_or_untrusted_issuer_without_loading_checkout_evidence(
    published, tmp_path
):
    import json

    from click.testing import CliRunner

    from beadloom.services.cli import main

    root, cert = published
    config = tmp_path / ".beadloom"
    config.mkdir()
    (config / "config.yml").write_bytes((root / ".beadloom/config.yml").read_bytes())
    (config / "receipt.json").write_text('{"verdict":"pass"}', encoding="utf-8")
    for host, expected in (
        ({}, "ERROR"),
        ({"work_gate": publication(cert)}, "PASS"),
        ({"work_gate": publication(cert, verified=lambda _: False)}, "ERROR"),
    ):
        result = CliRunner().invoke(
            main, ["ci", "--project", str(tmp_path), "--format", "json"], obj=host
        )
        report = json.loads(result.stdout)
        step = next(s for s in report["steps"] if s["name"] == "workflow")
        assert step["status"] == expected
        if expected != "PASS":
            assert not report["ok"] and result.exit_code == 1


def test_named_success_cannot_compensate_for_an_unpinned_required_issuer(published):
    from beadloom.application.work.acceptance import require_protected

    _, cert = published
    with pytest.raises(TrackerError, match="unverified_issuer:suite"):
        require_protected(cert, green(cert), (("workflow", "trusted-ci"), ("suite", "")))


@pytest.mark.parametrize("role", ("dev", "test", "review", "tech-writer"))
def test_publication_cannot_reduce_the_approved_role_population(published, role):
    root, cert = published
    reduced = replace(
        cert,
        assignments=tuple(s for s in cert.assignments if s.role != role),
        finished=tuple(e for e in cert.finished if e.subject.role != role),
        reviews=tuple(e for e in cert.reviews if e.subject.role != role),
    )
    assert _step(root, publication(reduced)).status == "FAIL"


@pytest.mark.parametrize(
    "change",
    [
        dict(principal="review"),
        dict(principal="stranger"),
        dict(claim=True),
        dict(checkpoint=2),
        dict(generation=" "),
        dict(candidate=C),
    ],
)
def test_role_and_all_its_proofs_cannot_disagree_with_the_authority(published, change):
    root, cert = published
    dev, *others = cert.finished
    who = replace(dev.subject, **change)
    dev = replace(dev, subject=who, evidence=tuple(replace(p, subject=who) for p in dev.evidence))
    broken = replace(cert, finished=(dev, *others))
    assert _step(root, publication(broken)).status == "FAIL"


def test_an_unrelated_author_list_cannot_hide_a_contributor(published):
    root, cert = published
    assert _step(root, publication(replace(cert, authors=("someone-else",)))).status == "FAIL"


def test_final_proof_identifies_the_actual_writer_and_boundary(published):
    root, cert = published
    last = cert.obligations[-1]
    who = replace(last.subject, role="dev", generation="old")
    broken = replace(cert, obligations=(*cert.obligations[:-1], replace(last, subject=who)))
    assert _step(root, publication(broken)).status == "FAIL"


def test_the_approved_tests_require_exactly_one_current_reference_per_check(published):
    root, cert = published
    first, second = cert.tests
    for bad in (
        (first,),
        (first, second, first),
        (first, ("unapproved", second[1])),
        (first, ("", second[1])),
        (first, (second[0], "  ")),
        (first, (second[0], "invented")),
        (first, (second[0],)),
        (first, (second[0], second[1], "extra")),
        (first, (second[0], None)),
    ):
        result = _step(root, publication(replace(cert, tests=bad)))
        assert not result.passed and "test" in result.summary.lower(), bad


def test_a_short_approved_brief_can_legitimately_have_one_assignment(tmp_path):
    from tests.support.transfer_authority import prepared

    project = prepared(tmp_path, issues=(), approve=False)
    rig = project.rig
    brief = rig.artifacts["brief"]
    rig.artifacts["brief"] = replace(brief, graph=brief.graph[:1])
    service = rig.service()
    for stage in ("scope", "brief"):
        service.apply(rig.draft(service, stage, "submit-" + stage))
        service.apply(rig.approve(service, stage, "approve-" + stage))
    case = Scenario(tmp_path, project=project)
    case.finish("dev", at=B)
    cert = case.coordinator().certificate()
    assert len(cert.assignments) == 1
    assert _step(rig.controls.root, publication(cert)).status == "PASS"


def test_adding_a_mandatory_rule_invalidates_the_policy_before_another_write(
    published, monkeypatch
):
    from beadloom.application.work import role_model
    from beadloom.application.work.policy import read_policy

    root, cert = published
    assert read_policy(root).digest == cert.policy
    for attr in ("COMMON", "FINAL"):
        with monkeypatch.context() as patch:
            patch.setattr(role_model, attr, (*getattr(role_model, attr), "extra"))
            assert read_policy(root).digest != cert.policy
            assert not _step(root, publication(cert)).passed
    duties = role_model.DUTY_RULES
    monkeypatch.setitem(duties, "dev", (*duties["dev"], "dev.aftercare"))
    assert read_policy(root).digest != cert.policy
    assert not _step(root, publication(cert)).passed


def test_a_local_legacy_declaration_is_diagnostic_and_a_bound_target_always_blocks(
    published, tmp_path
):
    from beadloom.application.gate import run_ci_gate

    _, cert = published
    config = tmp_path / ".beadloom"
    config.mkdir()
    (config / "flow.yml").write_text("tools: [claude]\n", encoding="utf-8")
    for channel, expected in ((None, "SKIP"), (publication(cert), "FAIL")):
        result = run_ci_gate(
            tmp_path, fail_on=None, no_reindex=True, hub_exports=[], workflow=channel
        )
        (step,) = (s for s in result.steps if s.name == "workflow")
        assert step.status == expected and "migration_required" in step.summary
        if channel:
            assert not result.ok


def test_a_second_developer_cannot_disappear_even_if_every_role_remains(tmp_path):
    s = Scenario(tmp_path, "feature", extra=True)
    s.finish("dev", at=B)
    s.finish("second", principal="second-author")
    s.finish("test")
    s.review()
    s.finish("tech-writer")
    cert = s.coordinator().certificate()
    root = s.rig.controls.root
    assert _step(root, publication(cert)).status == "PASS"
    task = s.ids["second"]
    reduced = replace(
        cert,
        assignments=tuple(
            replace(spec, dependencies=tuple(k for k in spec.dependencies if k != task))
            for spec in cert.assignments
            if spec.task != task
        ),
        finished=tuple(e for e in cert.finished if e.subject.task != task),
    )
    assert _step(root, publication(reduced)).status == "FAIL"


def test_recomputed_outer_fingerprint_does_not_replace_pinned_requirements(published):
    root, cert = published
    source = publication(cert)
    target = source.current(root)
    altered = replace(cert, required=replace(cert.required, tests="invented"))
    current = replace(target, fingerprint=altered.fingerprint)
    step = _step(root, publication(altered, current=lambda _: current))
    assert step.status == "FAIL" and "mismatch:required" in step.summary


def test_a_single_result_id_cannot_identify_two_different_checks(tmp_path):
    s = Scenario(tmp_path)
    s.through_docs()
    collect = s.rooms.verify

    def ambiguous(*args):
        candidate = collect(*args)
        return replace(
            candidate, evidence=tuple(replace(e, reference="same") for e in candidate.evidence)
        )

    s.rooms.verify = ambiguous
    with pytest.raises(TrackerError, match="duplicate_test"):
        s.coordinator().certificate()


@pytest.fixture(scope="module")
def reviewed(tmp_path_factory):
    """Two approved review tasks, each with its own findings on earlier candidates."""
    from tests.support.transfer_authority import prepared

    from beadloom.application.work.role_model import Finish, Review, Rework

    tmp_path = tmp_path_factory.mktemp("reviews")
    project = prepared(tmp_path, issues=(), approve=False)
    rig = project.rig
    brief = rig.artifacts["brief"]
    dev, test, reviewer, writer = brief.graph
    peer = replace(reviewer, key="peer")
    writer = replace(writer, depends_on=(reviewer.key, peer.key))
    rig.artifacts["brief"] = replace(brief, graph=(dev, test, reviewer, peer, writer))
    service = rig.service()
    for stage in ("scope", "brief"):
        service.apply(rig.draft(service, stage, "submit-" + stage))
        service.apply(rig.approve(service, stage, "approve-" + stage))
    s = Scenario(tmp_path, project=project)
    expected = {s.ids["review"]: ("R1", "R2"), s.ids["peer"]: ("R3",)}

    def decide(key, claim, findings):
        def measure(who, rule):
            proof = s.measure(who, rule)
            if rule == "review.verdict":
                return replace(proof, findings=findings)
            if rule == "review.resolved":
                return replace(proof, findings=expected[who.task])
            return proof

        s.sources = replace(s.sources, measure=measure)
        s.verdict = "request_changes" if findings else "approve"
        session = s.take(key, principal=key, claim=claim, lease=f"{key}-{claim}")
        review = Review(s.revision, s.verdict, findings, ("proof-review.verdict",))
        result = session.apply(session.inspect(), review, s.request())
        if findings:
            c = s.coordinator()
            c.apply(c.inspect(), Rework(s.revision, result.request), s.request())
        else:
            session.apply(session.inspect(), Finish(s.revision), s.request())

    for turn, head in enumerate((B, C, "git:" + "d" * 40, "git:" + "e" * 40), start=1):
        s.finish("dev", at=head, claim=turn, lease=f"dev-{turn}")
        s.finish("test", claim=turn, lease=f"test-{turn}")
        if turn == 1:
            decide("review", 1, ("R1",))
        elif turn == 2:
            decide("peer", 1, ("R3",))
        elif turn == 3:
            decide("review", 2, ("R2", "R1"))
        else:
            decide("review", 3, ())
            decide("peer", 2, ())
    s.finish("tech-writer")
    cert = s.coordinator().certificate()
    assert {e.subject.task: e.refs for e in cert.reviews} == expected
    assert _step(rig.controls.root, publication(cert)).status == "PASS"
    return rig.controls.root, cert


def _replace_approvals(cert, decisions):
    """Change the decision and its copy in the matching finish record together."""
    from beadloom.application.work.role_model import COMMON

    evidence = {d.subject.task: d.evidence for d in decisions}
    return replace(
        cert,
        reviews=decisions,
        finished=tuple(
            replace(e, evidence=e.evidence[: len(COMMON)] + evidence[e.subject.task])
            if e.subject.role == "review"
            else e
            for e in cert.finished
        ),
    )


def test_a_first_approval_cannot_invent_a_resolution_obligation(published):
    root, cert = published
    (review,) = cert.reviews
    assert not review.refs
    proof = replace(
        review.evidence[-1],
        rule="review.resolved",
        result="passed",
        reference="extra-proof",
        findings=("invented",),
    )
    decision = replace(review, refs=proof.findings, evidence=(*review.evidence, proof))
    result = _step(root, publication(_replace_approvals(cert, (decision,))))
    assert result.status == "FAIL" and "approved_roles_changed" in result.summary


@pytest.mark.parametrize("change", ["drop", "partial", "swap", "reorder", "duplicate", "invent"])
def test_prior_findings_belong_to_one_review_task_even_after_several_rounds(reviewed, change):
    root, cert = reviewed
    first, peer = cert.reviews
    refs = {
        "drop": ((), ()),
        "partial": (("R2",), peer.refs),
        "swap": (peer.refs, first.refs),
        "reorder": (("R2", "R1"), peer.refs),
        "duplicate": (("R1", "R2", "R1"), peer.refs),
        "invent": (first.refs, ("R4",)),
    }[change]
    decisions = []
    for original, required in zip(cert.reviews, refs, strict=True):
        *proofs, resolution = original.evidence
        assert resolution.rule == "review.resolved"
        if required:
            proofs.append(replace(resolution, findings=required))
        decisions.append(replace(original, refs=required, evidence=tuple(proofs)))
    broken = _replace_approvals(cert, tuple(decisions))
    target = replace(publication(cert).current(root), fingerprint=broken.fingerprint)
    result = _step(root, publication(broken, current=lambda _: target))
    assert result.status == "FAIL" and "approved_roles_changed" in result.summary


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ("verdict", "invalid_verdict"),
        ("findings", "unresolved_review_findings"),
        ("wrong-task", "stale_evidence"),
        ("wrong-role", "stale_evidence"),
        ("old-head", "stale_evidence"),
        ("old-round", "stale_evidence"),
        ("failed", "failed:review.resolved"),
    ],
)
def test_resolution_proof_must_match_the_verdict_and_current_subject(reviewed, change, reason):
    root, cert = reviewed
    first, peer = cert.reviews
    separation, verdict, proof = first.evidence
    if change == "verdict":
        verdict = replace(verdict, findings=("not-resolved",))
    elif change == "findings":
        proof = replace(proof, findings=peer.refs)
    elif change == "failed":
        proof = replace(proof, result="failed")
    else:
        subject = {
            "wrong-task": peer.subject,
            "wrong-role": replace(first.subject, role="dev"),
            "old-head": replace(first.subject, candidate=B),
            "old-round": replace(first.subject, round=1),
        }[change]
        proof = replace(proof, subject=subject)
    altered = replace(first, evidence=(separation, verdict, proof))
    broken = _replace_approvals(cert, (altered, peer))
    result = _step(root, publication(broken))
    assert result.status == "FAIL" and reason in result.summary


def test_missing_resolution_proof_blocks_even_when_the_approval_keeps_its_refs(reviewed):
    root, cert = reviewed
    first, peer = cert.reviews
    changed = replace(peer, evidence=peer.evidence[:-1])
    broken = _replace_approvals(cert, (first, changed))
    result = _step(root, publication(broken))
    assert result.status == "ERROR" and "incomplete_role_duties" in result.summary


@pytest.mark.parametrize("name", ["config", "flow"])
def test_a_uniformly_indented_work_declaration_cannot_disappear(tmp_path, name):
    from beadloom.application.gate import run_ci_gate
    from beadloom.application.work.policy import read_policy, workflow_state
    from beadloom.infrastructure.mcp_tools import declared_work

    config = tmp_path / ".beadloom"
    config.mkdir()
    path = config / f"{name}.yml"
    path.write_text("  language: en\n  work: {version: 1, project_id: shop}\n", encoding="utf-8")
    assert declared_work(tmp_path)
    assert workflow_state(tmp_path) == "required"
    assert read_policy(tmp_path).project == "shop"
    gate = run_ci_gate(tmp_path, fail_on=None, no_reindex=True, hub_exports=[])
    (step,) = (s for s in gate.steps if s.name == "workflow")
    assert step.status == "ERROR" and not gate.ok
    assert "workflow_provider_unavailable" in str(step.error)


@pytest.mark.parametrize("broken", ["null", "[]", "work: ["])
def test_malformed_first_config_cannot_hide_workflow_in_second_file(tmp_path, broken):
    from beadloom.application.gate import run_ci_gate
    from beadloom.application.work.policy import workflow_state

    config = tmp_path / ".beadloom"
    config.mkdir()
    (config / "config.yml").write_text(broken, encoding="utf-8")
    (config / "flow.yml").write_text("work: {version: 1, project_id: shop}\n", encoding="utf-8")
    assert workflow_state(tmp_path) == "required"
    gate = run_ci_gate(tmp_path, fail_on=None, no_reindex=True, hub_exports=[])
    (step,) = (s for s in gate.steps if s.name == "workflow")
    assert not gate.ok and not step.passed and not step.skipped
