"""Attest a writer checkpoint without distributing SQLite, tokens or tracker comments."""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass, replace
from typing import TYPE_CHECKING

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from beadloom.application.gate import run_ci_gate
from beadloom.application.work.acceptance import ProtectedHead, verify_publication
from beadloom.application.work.coordinator import check_squash
from beadloom.application.work.item import Item
from beadloom.application.work.projection import digest
from beadloom.application.work.protection import Observation, Squash, SquashReader
from beadloom.application.work.transfer import completion_guard
from beadloom.infrastructure.work_host.journal import JournalSeal

from .integration import _timestamp
from .primary import canonical, require

if TYPE_CHECKING:
    from collections.abc import Callable

    from beadloom.application.work.acceptance import Certificate
    from beadloom.application.work.coordinator import Coordinator
    from beadloom.application.work.protection import ControlChannel
    from beadloom.application.work.verifier import GitHubVerifier

    from .integration import Boundary, MergeDecision

DOMAIN = b"beadloom-journal-checkpoint-v1\0"
RESULT_DOMAIN = b"beadloom-squash-readback-v1\0"
RESULT_LIFETIME = 300


def _claims(cert, seal, *, repository, number, generation, issued, expires):
    require(
        all(type(v) is int and v > 0 for v in (repository, number, generation, issued, expires))
        and issued < expires <= issued + 86400,
        "invalid_checkpoint_scope",
    )
    return dict(
        repository=repository,
        number=number,
        generation=generation,
        project=cert.project,
        epoch=cert.epoch,
        writer=cert.issuer,
        work=cert.key,
        policy=cert.policy,
        base=cert.base,
        head=cert.candidate,
        fingerprint=cert.fingerprint,
        seal=asdict(seal),
        issued=issued,
        expires=expires,
    )


def export(coordinator, secret, *, repository, number, generation, issued, expires):
    """Run on the actual writer. Never accept a certificate supplied by a PR."""
    with coordinator.publication() as (cert, seal):
        body = _claims(
            cert,
            seal,
            repository=repository,
            number=number,
            generation=generation,
            issued=issued,
            expires=expires,
        )
        key = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(secret))
        return {
            "claims": body,
            "signature": key.sign(DOMAIN + canonical(body)).hex(),
            "certificate": asdict(cert),
        }


def attach(verifier, *, public, generation, current, clock=time.time):
    """Combine the independent evidence service with the writer's signed live checkpoint."""
    key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(public))
    require(verifier.journal is None, "already_attached")
    root = verifier.binding.root
    expected = verify_publication(root, verifier.gate)

    def read():
        value = current()
        require(
            isinstance(value, dict) and set(value) == {"claims", "certificate", "signature"},
            "checkpoint_unavailable",
        )
        body = value["claims"]
        try:
            key.verify(bytes.fromhex(value["signature"]), DOMAIN + canonical(body))
        except InvalidSignature as exc:
            raise ValueError("untrusted_checkpoint") from exc
        seal = JournalSeal(**body["seal"])
        scope = _claims(
            expected,
            seal,
            repository=verifier.target.repository_id,
            number=verifier.number,
            generation=generation,
            issued=body["issued"],
            expires=body["expires"],
        )
        require(
            canonical(body) == canonical(scope)
            and canonical(value["certificate"]) == canonical(asdict(expected))
            and seal.sequence == expected.sequence
            and body["issued"] <= clock() < body["expires"],
            "checkpoint_changed",
        )
        return seal, generation

    pinned = read()

    def live():
        observed = read()
        require(observed == pinned, "checkpoint_changed")
        return observed

    return replace(verifier, journal=live)


@dataclass(frozen=True)
class Landing:
    commit: str
    receipt: str
    verified: ProtectedHead
    generation: int
    attempt: int


def trusted_gate(verifier):
    """Run the entire installed Gate on the verifier's checkout with the detached input."""
    require(verifier.journal is not None, "journal_required")
    start = verifier.journal()
    result = run_ci_gate(
        verifier.binding.root,
        fail_on=None,
        hub_exports=[],
        no_reindex=False,
        workflow=verifier.gate,
    )
    decisions = [step for step in result.steps if step.name == "workflow"]
    require(
        result.ok
        and len(decisions) == 1
        and decisions[0].passed
        and not decisions[0].skipped
        and not decisions[0].not_verified
        and decisions[0].error is None
        and verifier.journal() == start,
        "gate_refused",
    )
    return result


def _target(verifier: GitHubVerifier, b: Boundary) -> Callable[[], tuple[JournalSeal, int]]:
    if verifier.journal is None:
        raise ValueError("wrong_merge_target")
    require(
        verifier.target.repository_id == b.repository
        and verifier.target.repo == b.repo
        and verifier.policy.app_id == b.verifier
        and verifier.binding.target == "refs/heads/" + b.branch
        and verifier.number > 0,
        "wrong_merge_target",
    )
    return verifier.journal


def _policy(
    verifier: GitHubVerifier, cert: Certificate, b: Boundary, enrollment: Callable[[], object]
) -> dict[str, object]:
    checks = verifier.policy.required()
    rules: dict[str, object] = dict(
        mode="managed",
        automatic=True,
        project=cert.project,
        epoch=cert.epoch,
        policy=cert.policy,
        writer=cert.issuer,
        branch=b.branch,
        repository=b.repository,
        verifier=b.verifier,
        merger=b.merger,
        ruleset=b.ruleset,
        checks=checks,
    )
    require(
        len(checks) == 9 and canonical(enrollment()) == canonical(rules),
        "automatic_policy_required",
    )
    return rules


def _decision(
    cert: Certificate,
    live: JournalSeal,
    generation: int,
    run_id: int,
    receipt: str,
    ids: tuple[int, ...],
) -> dict[str, object]:
    return dict(
        certificate=cert.fingerprint,
        seal=asdict(live),
        generation=generation,
        run=run_id,
        receipt=receipt,
        identities=ids,
    )


def integrate(coordinator, verifier, merger, *, run_id, enrollment):
    """Run on a trusted host. The enrollment reader is outside the candidate checkout."""
    b = merger.boundary
    _target(verifier, b)
    with coordinator.publication() as (cert, live):
        require(cert.reviews and cert.sequence == live.sequence, "missing_review")
        observed, generation = verifier.journal()
        require(observed == live, "journal_diverged")
        rules = _policy(verifier, cert, b, enrollment)
        intent = merger.candidate(verifier.number)
        require(
            "git:" + intent["head"] == cert.candidate and "git:" + intent["base"] == cert.base,
            "target_changed",
        )
        trusted_gate(verifier)
        start = time.monotonic()
        final: list[tuple[str, ProtectedHead, tuple[int, ...]]] = []

        def verify() -> bool:
            candidate, receipt, checks, identities = verifier.final_evidence(run_id=run_id)
            require(candidate == cert and len(checks.checks) == 9, "certificate_changed")
            final.append((receipt, checks, identities))
            return True

        def fresh() -> bool:
            require(
                canonical(enrollment()) == canonical(rules)
                and verify_publication(verifier.binding.root, verifier.gate) == cert
                # Publication can outlive a checkpoint even inside the 30s window.
                and verifier.journal() == (live, generation)
                and time.monotonic() - start < 30,
                "stale_integration",
            )
            return True

        verify()

        def authorize() -> bool:
            verify()
            return final[-1] == final[0] and fresh()

        receipt, checks, ids = final[0]
        sha = merger.apply(
            intent,
            authorize,
            before_send=fresh,
            final_sources=authorize,
            managed=_decision(cert, live, generation, run_id, receipt, ids),
        )
        return Landing(sha, receipt, checks, generation, ids[0])


@dataclass(frozen=True, kw_only=True)
class ResultSource:
    """Trusted service ports for one already-integrated PR. No signing material."""

    public: str
    current: Callable[[], object]
    generation: Callable[[], int | None]
    clock: Callable[[], float] = time.time


def _recorded_history(snapshot: MergeDecision, generation: int | None) -> tuple[JournalSeal, int]:
    """The live revocation authority must still cover the original merge generation."""
    evidence = snapshot[2]
    raw = evidence.get("seal")
    if (
        type(generation) is not int
        or generation <= 0
        or type(evidence.get("generation")) is not int
        or evidence["generation"] != generation
        or not isinstance(raw, dict)
    ):
        raise ValueError("unavailable_merge_history")
    return JournalSeal(**raw), generation


def _result_claims(snapshot: MergeDecision, generation: int, issued: int) -> dict[str, object]:
    # The private snapshot includes the entire intent, confirmed SHA,
    # original certificate fingerprint, seal, App receipt and job identities.
    return {
        "purpose": "squash-readback",
        "decision": digest(canonical(snapshot)),
        "generation": generation,
        "issued": issued,
        "expires": issued + RESULT_LIFETIME,
    }


def attest_result(
    coordinator: Coordinator,
    verifier: GitHubVerifier,
    boundary: Boundary,
    secret: str,
    *,
    generation: Callable[[], int | None],
    decision: Callable[[int], MergeDecision],
    enrollment: Callable[[], object],
    pinned: dict[str, object] | None = None,
    clock: Callable[[], float] = time.time,
) -> dict[str, object]:
    """On the writer, attest the verified journal prefix for an existing squash only.

    Obtain the historical commitment from the authenticated merge service,
    never from an expired checkpoint. It is provisional until the independent
    observations and the writer's actual history agree under the writer lock.
    """
    require(verifier.journal is None, "already_attached")
    snapshot = decision(verifier.number)
    seal, original = _recorded_history(snapshot, generation())
    channel = readback(
        coordinator.controls,
        replace(verifier, journal=lambda: _recorded_history(snapshot, generation())),
        boundary,
        decision=decision,
        enrollment=enrollment,
        pinned=pinned,
    )
    with coordinator.store.locked() as tx:
        _, proof = completion_guard(coordinator.store, channel)
        item = Item.unpack(tx.read(coordinator.b.key).payload)
        if (
            proof is None
            or item is None
            or item.tracker_id != coordinator.ports.tracker.identity
            or proof.decision != digest(canonical(snapshot))
            or proof.seal != seal
        ):
            raise ValueError("wrong_merge_result")
        check_squash(tx, item, proof, coordinator.ports.tracker)
        require(
            _recorded_history(snapshot, generation()) == (seal, original)
            and channel.current() == coordinator.b
            and channel.clock() < proof.observation.expires_at,
            "stale_integration",
        )
        claims = _result_claims(snapshot, original, int(clock()))
        key = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(secret))
        return {
            "claims": claims,
            "signature": key.sign(RESULT_DOMAIN + canonical(claims)).hex(),
        }


def _result_history(source: ResultSource, snapshot: MergeDecision) -> tuple[JournalSeal, int]:
    packet = source.current()
    if not isinstance(packet, dict) or set(packet) != {"claims", "signature"}:
        raise ValueError("result_unavailable")
    body = packet["claims"]
    signature = packet["signature"]
    if not isinstance(body, dict) or not isinstance(signature, str):
        raise ValueError("invalid_result")
    key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(source.public))
    try:
        key.verify(bytes.fromhex(signature), RESULT_DOMAIN + canonical(body))
    except InvalidSignature as exc:
        raise ValueError("untrusted_result") from exc
    seal, generation = _recorded_history(snapshot, source.generation())
    issued = body.get("issued")
    require(
        type(issued) is int
        and issued > 0
        and canonical(body) == canonical(_result_claims(snapshot, generation, issued))
        and issued <= source.clock() < issued + RESULT_LIFETIME,
        "stale_result",
    )
    return seal, generation


def readback(
    controls: ControlChannel,
    verifier: GitHubVerifier,
    boundary: Boundary,
    *,
    decision: Callable[[int], MergeDecision],
    enrollment: Callable[[], object],
    pinned: dict[str, object] | None = None,
    result: ResultSource | None = None,
) -> ControlChannel:
    """Bind the host to authenticated readers, never to a worker's merge response.

    The private decision service alone can reconcile an uncertain reservation.
    All forge observations here use the independent verifier's read credential.
    """
    if result is not None:
        # This reader never escapes to the App publisher or the merge path.
        require(verifier.journal is None, "already_attached")
        number = verifier.number
        verifier = replace(verifier, journal=lambda: _result_history(result, decision(number)))
    journal = _target(verifier, boundary)
    binding = controls.binding
    require(
        binding.role == "coordinator"
        and binding.task is None
        and binding.target == verifier.binding.target
        and binding.check == verifier.policy.check
        and binding.verifier == f"github-app:{boundary.verifier}",
        "wrong_merge_target",
    )

    def get(path: str) -> object:
        return verifier.target.get(f"repos/{boundary.repo}{path}")

    def confirm(intent: dict[str, object], commit: str) -> None:
        rules = boundary.verify(get, pinned, observer=True)
        version = _timestamp(rules["updated_at"]).timestamp()
        require(
            intent["boundary"] == asdict(boundary)
            and intent["number"] == verifier.number
            and intent["rules_version"] == version
            and boundary.confirm(get, intent) == commit,
            "wrong_merge_result",
        )

    def observe() -> Squash:
        started = controls.clock()
        intent, commit, evidence = decision(verifier.number)
        snapshot = canonical((intent, commit, evidence))
        confirm(intent, commit)
        live, generation = journal()
        run_id = evidence["run"]
        if type(run_id) is not int or run_id < 1:
            raise ValueError("invalid_run")
        cert, receipt, verified, ids, protection = verifier.merged_evidence(
            run_id=run_id, commit=commit
        )
        _policy(verifier, cert, boundary, enrollment)
        require(
            intent["head"] == cert.candidate.removeprefix("git:")
            and intent["base"] == cert.base.removeprefix("git:")
            and canonical(_decision(cert, live, generation, run_id, receipt, ids))
            == canonical(evidence),
            "managed_decision_changed",
        )
        confirm(intent, commit)
        require(
            canonical(decision(verifier.number)) == snapshot
            and journal() == (live, generation)
            and started <= controls.clock() < started + 30,
            "stale_integration",
        )
        return Squash(
            observation=Observation(
                binding, protection.observation.reference, started, started + 30
            ),
            target=protection.target,
            head=protection.head,
            required=protection.required,
            bypass=protection.bypass,
            requires_merge=True,
            certificate=cert,
            seal=live,
            verified=verified,
            decision=digest(snapshot),
        )

    def revalidate(proof: Squash) -> None:
        # Re-read the authenticated decision and signed live history, including
        # generation and expiry. A phase never renews its initial forge observation.
        snapshot = decision(verifier.number)
        history = journal()
        require(
            digest(canonical(snapshot)) == proof.decision
            and history == _recorded_history(snapshot, history[1])
            and history[0] == proof.seal
            and verify_publication(verifier.binding.root, verifier.gate) == proof.certificate,
            "stale_integration",
        )
        _policy(verifier, proof.certificate, boundary, enrollment)
        require(
            journal() == history
            and digest(canonical(decision(verifier.number))) == proof.decision,
            "stale_integration",
        )

    return replace(controls, readback=SquashReader(observe, revalidate))
