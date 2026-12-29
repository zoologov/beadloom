"""Candidate-specific stage rules shared by the authority and detached verifier."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import math
from dataclasses import replace
from typing import TYPE_CHECKING

from beadloom.application.work.item import Claim
from beadloom.application.work.records import BindingError
from beadloom.application.work.resume import check_evidence
from beadloom.application.work.role_model import (
    COMMON,
    DUTY_RULES,
    NAMES,
    Complete,
    Decision,
    Finish,
    Repair,
    Review,
    Rework,
    Subject,
)
from beadloom.application.work.tracker import CheckpointDueError, TrackerError
from beadloom.infrastructure.work_host.tree import validate_paths

if TYPE_CHECKING:
    from beadloom.application.work.item import Item
    from beadloom.application.work.protection import HostBinding
    from beadloom.application.work.role_model import Command, RoleSource, Witness
    from beadloom.application.work.transfer_model import Candidate


def subject(b: HostBinding, item: Item) -> Subject:
    claim = item.claims[b.task] if b.task else Claim()
    return Subject(
        b.project,
        b.key,
        b.epoch,
        item.created.digest,
        b.policy,
        b.base,
        item.candidate,
        item.round,
        b.task or "",
        b.role,
        b.principal,
        b.generation,
        claim.generation,
        claim.checkpoint,
    )


def measured(source: RoleSource, who: Subject, rule: str, outcome: str = "passed") -> Witness:
    return _verified(source, source.measure(who, rule), who, rule, outcome)


def _verified(
    source: RoleSource, proof: Witness | None, who: Subject, rule: str, outcome: str
) -> Witness:
    if (
        not proof
        or proof.subject != who
        or proof.rule != rule
        or not proof.reference.strip()
        or proof.result != outcome
        or type(proof.sequence) is not int
        or proof.sequence < 1
        or source.verified(proof) is not True
    ):
        raise TrackerError("unverified:" + rule)
    return proof


def verify_candidate(item: Item, candidate: Candidate | None, *, suite: bool) -> Candidate:
    if candidate is None or candidate.revision != item.candidate:
        raise TrackerError("candidate_unavailable")
    validate_paths(candidate.changed_paths)
    if not set(candidate.changed_paths) <= set(item.approval.allowed_paths):
        raise TrackerError("scope_conflict")
    try:
        check_evidence(
            item.candidate,
            item.policy,
            item.approval.required_checks,
            candidate.evidence,
            candidate.pending,
        )
    except BindingError as exc:
        raise TrackerError(str(exc)) from exc
    if suite:
        passed = {e.check for e in candidate.evidence if e.outcome == "passed"}
        for name in item.approval.required_checks:
            if name not in passed:
                raise TrackerError("required_check:" + name)
    return candidate


def permitted(b: HostBinding, item: Item) -> tuple[str, ...]:
    if item.completion:
        return ()
    if b.role == "coordinator" and b.task is None:
        if item.current("request_changes"):
            return ("rework",)
        if all(
            item.claims[s.task].closed
            for s in item.approval.assignments
            if s.role != "coordinator"
        ):
            return ("complete",)
        if any(
            s.role == "tech-writer"
            and item.claims[s.task].owner
            and not item.claims[s.task].closed
            and not item.blockers(s.task)
            for s in item.approval.assignments
        ):
            return ("repair",)
        return ()
    if not b.task or b.task not in item.claims or item.current("request_changes"):
        raise TrackerError("wrong_role")
    spec = next(s for s in item.approval.assignments if s.task == b.task)
    state = item.claims[b.task]
    if (
        spec.role != b.role
        or state.owner != b.principal
        or state.lease != b.generation
        or b.claim != state.generation
        or b.candidate != item.candidate
        or state.closed
        or state.offered_to
        or item.blockers(b.task)
    ):
        raise TrackerError("stale_claim")
    if not state.checkpoint or state.revision != item.candidate or state.blockers:
        raise TrackerError("checkpoint_required")
    if b.role == "review" and not any(e.subject.task == b.task for e in item.current("approve")):
        return ("review",)
    return ("finish_role",)


def require_current_checkpoint(
    source: RoleSource, b: HostBinding, state: Claim, now: float, *, reserved: bool = False
) -> None:
    """The deadline governs admission. An exact retry still needs valid observations."""
    steps = source.steps_since(b, state.checkpoint)
    elapsed = now - state.measured_at
    if (
        type(steps) is not int
        or steps < 0
        or not math.isfinite(elapsed)
        or elapsed < 0
        or (not reserved and (steps >= 5 or elapsed >= 1800))
    ):
        raise CheckpointDueError(elapsed)


def active_seals(
    source: RoleSource, who: Subject, item: Item, saved: tuple[Witness, ...] | None = None
) -> tuple[Witness, ...]:
    """Every live workspace in the previous round needs a verified retirement."""
    seals = []
    for spec in item.approval.assignments:
        old = item.claims[spec.task]
        if old.owner and not old.closed:
            previous = replace(
                who,
                task=spec.task,
                role=spec.role,
                principal=old.owner,
                generation=old.lease,
                claim=old.generation,
                checkpoint=old.checkpoint,
            )
            if saved is None:
                seals.append(measured(source, previous, "workspace.seal"))
            else:
                if len(seals) >= len(saved):
                    raise TrackerError("missing_retirement")
                seals.append(
                    _verified(source, saved[len(seals)], previous, "workspace.seal", "passed")
                )
    if saved is not None and len(seals) != len(saved):
        raise TrackerError("unexpected_retirement")
    return tuple(seals)


def decide(
    source: RoleSource,
    b: HostBinding,
    item: Item,
    command: Command,
    request: str,
    now: float,
    candidate: Candidate,
    *,
    reserved: bool = False,
) -> Decision:
    action = NAMES[type(command)]
    if (
        command.candidate != item.candidate
        or action not in permitted(b, item)
        or source.permit(b, action) is not True
    ):
        raise TrackerError("action_not_allowed")
    who = subject(b, item)
    if isinstance(command, Rework):
        rejected = item.current("request_changes")
        if not rejected or command.review_id != rejected[-1].request:
            raise TrackerError("wrong_review")
        if any(source.verified(v) is not True for v in rejected[-1].evidence):
            raise TrackerError("stale_review")
        return Decision(
            request, action, who, active_seals(source, who, item), refs=(command.review_id,)
        )
    if isinstance(command, Repair):
        attempts = item.current("repair")
        if len(attempts) >= 3:
            raise TrackerError("repair_exhausted")
        proof = measured(source, who, "documents.failure", "failed")
        if (
            not proof.detail.strip()
            or command.failure_id != proof.reference
            or any(proof.reference == e.evidence[0].reference for e in attempts)
        ):
            raise TrackerError("invalid_failure")
        return Decision(request, action, who, (proof,), refs=(proof.detail,))
    if isinstance(command, Complete):
        return Decision(request, action, who, ())
    state = item.claims[who.task]
    require_current_checkpoint(source, b, state, now, reserved=reserved)
    if b.role == "review" and (
        not item.authors
        or b.principal in {*item.authors, *candidate.implementers}
        or source.isolated_reviewer(b) is not True
    ):
        raise TrackerError("independent_review_required")
    if isinstance(command, Review):
        if (
            command.decision not in {"approve", "request_changes"}
            or (command.decision == "request_changes") != bool(command.findings)
            or not all(f.strip() for f in command.findings)
        ):
            raise TrackerError("invalid_verdict")
        separation = measured(source, who, "review.separation")
        verdict = measured(source, who, "review.verdict", command.decision)
        if command.evidence_ids != (verdict.reference,) or command.findings != verdict.findings:
            raise TrackerError("invalid_verdict")
        refs = item.required_resolutions(who.task)
        findings_proof = (separation, verdict)
        if command.decision == "approve" and refs:
            resolved = measured(source, who, "review.resolved")
            if resolved.findings != refs:
                raise TrackerError("unresolved_review_findings")
            return Decision(request, command.decision, who, (*findings_proof, resolved), refs=refs)
        return Decision(request, command.decision, who, findings_proof, command.findings)
    if not isinstance(command, Finish):
        raise TrackerError("invalid_command")
    proofs = [measured(source, who, name) for name in COMMON]
    if b.role == "review":
        approval = next(e for e in item.current("approve") if e.subject.task == who.task)
        if approval.subject != who or not all(
            source.verified(v) is True for v in approval.evidence
        ):
            raise TrackerError("stale_review")
        proofs.extend(approval.evidence)
    else:
        for name in DUTY_RULES[b.role]:
            proofs.append(measured(source, who, name, "failed" if name == "dev.red" else "passed"))
    if b.role == "dev" and proofs[-3].sequence >= proofs[-2].sequence:
        raise TrackerError("red_after_implementation")
    return Decision(request, action, who, tuple(proofs))


def restart_round(item: Item, marker: str) -> Item:
    """Reopen the original assignments and invalidate previous verification."""
    claims = item.claims.copy()
    for key, claim in claims.items():
        if claim.owner or claim.closed:
            claims[key] = Claim(generation=claim.generation + 1, marker=marker)
    return replace(
        item, claims=claims, round=item.round + 1, wave=(), gate_owner="", measurements=()
    )


def advance_role(item: Item, event: Decision, marker: str) -> Item:
    if event.action == "rework":
        return restart_round(replace(item, history=(*item.history, event)), marker)
    claims = item.claims.copy()
    task = event.subject.task
    completion = item.completion
    if event.action == "finish_role":
        claims[task] = replace(claims[task], closed=True, marker=marker)
    elif event.action == "complete":
        completion = event.request
        parent = item.created.tasks.get("parent")
        if parent:
            claims[parent] = replace(claims[parent], closed=True, marker=marker)
    return replace(
        item,
        claims=claims,
        history=(*item.history, event),
        completion=completion,
    )
