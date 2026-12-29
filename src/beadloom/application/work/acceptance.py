"""Offline evidence evaluation and separate final protected-head checks."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from typing import TYPE_CHECKING

from beadloom.application.work.plan_model import canonical
from beadloom.application.work.projection import active, digest
from beadloom.application.work.role_model import COMMON, DUTY_RULES, FINAL
from beadloom.application.work.role_rules import measured, subject
from beadloom.application.work.tracker import TrackerError
from beadloom.infrastructure.work_host.tree import TreeError, current_commit, verified_diff

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from beadloom.application.work.authority import AssignmentSpec
    from beadloom.application.work.item import Item
    from beadloom.application.work.protection import HostBinding
    from beadloom.application.work.role_model import Decision, RoleSource, Witness
    from beadloom.application.work.transfer_model import Candidate


@dataclass(frozen=True)
class Requirements:
    """Pinned by the writer from approved work, live claims and the verified test run."""

    roles: str
    tests: str


@dataclass(frozen=True)
class Certificate:
    issuer: str
    sequence: int
    project: str
    key: str
    epoch: str
    plan: str
    policy: str
    base: str
    candidate: str
    round: int
    allowed: tuple[str, ...]
    paths: tuple[str, ...]
    authors: tuple[str, ...]
    assignments: tuple[AssignmentSpec, ...]
    finished: tuple[Decision, ...]
    reviews: tuple[Decision, ...]
    obligations: tuple[Witness, ...]
    records: str
    active: str
    tests: tuple[tuple[str, str], ...]
    required: Requirements

    @property
    def fingerprint(self) -> str:
        return digest(canonical(asdict(self)).encode())


@dataclass(frozen=True)
class Target:
    """Facts resolved outside the submitted tree. Pin the latest non-revoked publication."""

    project: str
    key: str
    epoch: str
    issuer: str
    sequence: int
    base: str
    candidate: str
    policy: str
    fingerprint: str
    paths: tuple[str, ...]
    records: str
    active: str
    required: Requirements


@dataclass(frozen=True)
class GateSource:
    """Trusted, read-only service. Never construct callbacks or trust roots from the PR."""

    current: Callable[[Path], Target | None]
    load: Callable[[Target], Certificate | None]
    verified: Callable[[Witness], bool]


@dataclass(frozen=True)
class Check:
    name: str
    issuer: str
    candidate: str
    outcome: str


@dataclass(frozen=True)
class ProtectedHead:
    base: str
    candidate: str
    checks: tuple[Check, ...]


class MissingEvidenceError(TrackerError):
    """A mandatory fact could not be verified independently."""


def _roles(
    plan: str,
    allowed: tuple[str, ...],
    authors: tuple[str, ...],
    assignments: tuple[AssignmentSpec, ...],
    claims: dict[str, tuple[str, str, int, int, str]],
    *,
    candidate: str,
    round_id: int,
    resolutions: dict[str, tuple[str, ...]],
) -> str:
    expected = (
        plan,
        allowed,
        authors,
        [asdict(spec) for spec in assignments],
        claims,
        candidate,
        round_id,
        resolutions,
    )
    return digest(canonical(expected).encode())


def _tests(plan: str, candidate: str, tests: tuple[tuple[str, str], ...]) -> str:
    if not tests or any(
        not isinstance(pair, tuple)
        or len(pair) != 2
        or any(not isinstance(s, str) or not s.strip() or s.strip() != s for s in pair)
        for pair in tests
    ):
        raise MissingEvidenceError("invalid_test_evidence")
    if len(dict(tests)) != len(tests) or len({ref for _, ref in tests}) != len(tests):
        raise TrackerError("duplicate_test")
    return digest(canonical((plan, candidate, sorted(tests))).encode())


def _requirements(item: Item, candidate: Candidate) -> Requirements:
    approval = item.approval
    assignments = tuple(s for s in approval.assignments if s.role != "coordinator")
    claims = {}
    for spec in assignments:
        claim = item.claims[spec.task]
        if not claim.closed or not claim.owner:
            raise TrackerError("roles_incomplete")
        claims[spec.task] = (
            claim.owner,
            claim.lease,
            claim.generation,
            claim.checkpoint,
            claim.revision,
        )
    plan = item.created.digest
    authors = tuple(sorted({*item.authors, *candidate.implementers}))
    runs = {e.check: e.reference for e in candidate.evidence if e.outcome == "passed"}
    tests = tuple((name, runs.get(name, "")) for name in approval.required_checks)
    # Pin every review task, including those with no prior findings. A current
    # approval cannot decide which of its own obligations the Gate will verify.
    resolutions = {
        s.task: item.required_resolutions(s.task) for s in assignments if s.role == "review"
    }
    return Requirements(
        _roles(
            plan,
            approval.allowed_paths,
            authors,
            assignments,
            claims,
            candidate=item.candidate,
            round_id=item.round,
            resolutions=resolutions,
        ),
        _tests(plan, item.candidate, tests),
    )


def certify(
    b: HostBinding,
    item: Item,
    source: RoleSource,
    version: int,
    record_digest: str,
    candidate: Candidate,
) -> Certificate:
    """Prepare a detached snapshot. No check in the remote CI graph is consulted here."""
    who = replace(subject(b, item), principal=b.writer, generation=b.epoch)
    obligations = tuple(measured(source, who, name) for name in FINAL)
    cert = Certificate(
        b.writer,
        version,
        b.project,
        b.key,
        b.epoch,
        item.created.digest,
        b.policy,
        b.base,
        item.candidate,
        item.round,
        item.approval.allowed_paths,
        tuple(sorted(candidate.changed_paths)),
        tuple(sorted({*item.authors, *candidate.implementers})),
        tuple(s for s in item.approval.assignments if s.role != "coordinator"),
        item.current("finish_role"),
        item.current("approve"),
        obligations,
        record_digest,
        digest(active(item)),
        tuple(
            (e.check, e.reference)
            for e in candidate.evidence
            if e.check in item.approval.required_checks and e.outcome == "passed"
        ),
        _requirements(item, candidate),
    )
    evaluate(cert, source.verified)
    return cert


def evaluate(cert: Certificate, verified: Callable[[Witness], bool]) -> None:
    """Validate the authority's claim structure even when the provider knows the exact bytes."""
    if (
        not all(
            isinstance(value, str) and value.strip() and value.strip() == value
            for value in (
                cert.issuer,
                cert.project,
                cert.key,
                cert.plan,
                cert.policy,
                cert.epoch,
                cert.base,
                cert.candidate,
                cert.records,
                cert.active,
                *cert.authors,
            )
        )
        or any(type(n) is not int or n < 1 for n in (cert.sequence, cert.round))
        or not cert.assignments
    ):
        raise MissingEvidenceError("incomplete_certificate")
    if not set(cert.paths) <= set(cert.allowed):
        raise TrackerError("scope_conflict")
    if _tests(cert.plan, cert.candidate, cert.tests) != cert.required.tests:
        raise TrackerError("test_obligations_changed")
    if {v.rule for v in cert.obligations} != set(FINAL) or len(cert.obligations) != len(FINAL):
        raise MissingEvidenceError("missing_final_duty")
    current = (cert.project, cert.key, cert.epoch, cert.plan, cert.policy, cert.base, cert.round)
    required = {s.task: s.role for s in cert.assignments}
    if (
        len(required) != len(cert.assignments)
        or len({s.logical_id for s in cert.assignments}) != len(required)
        or any(not s.task.strip() or not s.logical_id.strip() for s in cert.assignments)
        or len(cert.finished) != len(required)
        or {v.subject.task for v in cert.finished} != set(required)
    ):
        raise TrackerError("roles_incomplete")
    claims = {
        s.task: (s.principal, s.generation, s.claim, s.checkpoint, s.candidate)
        for s in (e.subject for e in cert.finished)
    }
    reviewed = {e.subject.task: e for e in cert.reviews}
    if set(reviewed) != {k for k, role in required.items() if role == "review"} or len(
        reviewed
    ) != len(cert.reviews):
        raise TrackerError("review_missing")
    roles = _roles(
        cert.plan,
        cert.allowed,
        cert.authors,
        cert.assignments,
        claims,
        candidate=cert.candidate,
        round_id=cert.round,
        resolutions={task: decision.refs for task, decision in reviewed.items()},
    )
    if roles != cert.required.roles:
        raise TrackerError("approved_roles_changed")
    for event in cert.finished:
        who = event.subject
        if (
            event.action != "finish_role"
            or required[who.task] != who.role
            or who.role not in DUTY_RULES
            or not who.principal.strip()
            or who.principal == cert.issuer
            or not who.generation.strip()
            or any(type(n) is not int or n < 1 for n in (who.claim, who.checkpoint))
            or (who.role == "dev" and who.principal not in cert.authors)
        ):
            raise TrackerError("invalid_role_proof")
        if who.role != "dev" and who.candidate != cert.candidate:
            raise TrackerError("stale_role")
        if who.role == "review":
            decision = reviewed[who.task]
            if (
                who.principal in cert.authors
                or not cert.authors
                or decision.action != "approve"
                or decision.subject != who
                or decision.findings
                or event.findings
                or event.refs
                or decision.evidence != event.evidence[len(COMMON) :]
            ):
                raise TrackerError("independent_review_required")
            for witness in decision.evidence:
                if witness.rule == "review.verdict" and witness.findings != decision.findings:
                    raise TrackerError("invalid_verdict")
                if witness.rule == "review.resolved" and witness.findings != decision.refs:
                    raise TrackerError("unresolved_review_findings")
        expected = (*COMMON, *DUTY_RULES[who.role])
        if who.role == "review" and reviewed[who.task].refs:
            expected = (*expected, "review.resolved")
        if tuple(p.rule for p in event.evidence) != expected:
            raise MissingEvidenceError("incomplete_role_duties")
        if any(p.subject != who for p in event.evidence):
            raise TrackerError("stale_evidence")
        if who.role == "dev" and event.evidence[-3].sequence >= event.evidence[-2].sequence:
            raise TrackerError("red_after_implementation")
    for proof in (*cert.obligations, *(p for e in cert.finished for p in e.evidence)):
        s = proof.subject
        if (s.project, s.key, s.epoch, s.plan, s.policy, s.base, s.round) != current:
            raise TrackerError("stale_evidence")
        if proof.rule in FINAL and (
            s.candidate != cert.candidate
            or s.principal != cert.issuer
            or s.generation != cert.epoch
            or s.role != "coordinator"
            or s.task != ""
            or s.claim != 0
            or s.checkpoint != 0
        ):
            raise TrackerError("stale_final_duty")
        expected_result = {"dev.red": "failed", "review.verdict": "approve"}.get(
            proof.rule, "passed"
        )
        if proof.result != expected_result:
            raise TrackerError("failed:" + proof.rule)
        if (
            type(proof.sequence) is not int
            or proof.sequence < 1
            or not proof.reference.strip()
            or verified(proof) is not True
        ):
            raise MissingEvidenceError("unverified:" + proof.rule)


def verify_publication(root: Path, channel: GateSource) -> Certificate:
    """A runner needs no tracker or SQLite journal. Refuse a changed or revoked publication."""
    target = channel.current(root)
    if not target:
        raise MissingEvidenceError("target_unavailable")
    if (root / ".git").exists() or (root / ".git").is_symlink():
        try:
            actual = current_commit(root)
            if actual != target.candidate:
                raise TrackerError("head_changed")
            paths = verified_diff(root, target.base, target.base, actual, target.paths)
            if tuple(sorted(paths)) != target.paths:
                raise TrackerError("diff_changed")
        except TreeError as exc:
            raise TrackerError("candidate_diff_conflict") from exc
    cert = channel.load(target)
    if not cert:
        raise MissingEvidenceError("certificate_unavailable")
    for field in (
        "project",
        "key",
        "epoch",
        "issuer",
        "sequence",
        "base",
        "candidate",
        "policy",
        "records",
        "active",
        "paths",
        "required",
    ):
        if getattr(cert, field) != getattr(target, field):
            raise TrackerError("mismatch:" + field)
    if cert.fingerprint != target.fingerprint:
        raise TrackerError("publication_changed")
    evaluate(cert, channel.verified)
    if channel.current(root) != target or (
        (root / ".git").exists() and current_commit(root) != target.candidate
    ):
        raise TrackerError("publication_changed")
    return cert


def require_protected(
    cert: Certificate, head: ProtectedHead | None, required: tuple[tuple[str, str], ...]
) -> None:
    if not head or (head.base, head.candidate) != (cert.base, cert.candidate):
        raise TrackerError("stale_head")
    if not required or len(dict(required)) != len(required):
        raise TrackerError("invalid_protection")
    for name, issuer in required:
        if not name.strip() or not issuer.strip():
            raise TrackerError("unverified_issuer:" + name)
        checks = [check for check in head.checks if check.name == name]
        if len(checks) != 1 or checks[0] != Check(name, issuer, cert.candidate, "success"):
            raise TrackerError("protected_check:" + name)
