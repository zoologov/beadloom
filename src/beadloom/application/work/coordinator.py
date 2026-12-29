"""Journal-backed role transitions and candidate acceptance for a trusted host."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import hmac
import json
import math
import secrets
from contextlib import contextmanager
from dataclasses import asdict, replace
from typing import TYPE_CHECKING

from beadloom.application.work.acceptance import certify, require_protected, verify_publication
from beadloom.application.work.destinations import Destinations
from beadloom.application.work.item import Claim, Item
from beadloom.application.work.plan_model import canonical
from beadloom.application.work.project_records import ClosureReads, closure_reads, record_reads
from beadloom.application.work.projection import WorkingFiles, digest
from beadloom.application.work.protection import read_phase
from beadloom.application.work.role_effects import (
    completion_anchor,
    completion_marker,
    reconcile,
    verify_completion,
)
from beadloom.application.work.role_graph import released, verified_graph
from beadloom.application.work.role_model import (
    NAMES,
    Complete,
    CompletionGrant,
    Decision,
    Result,
    Review,
    Wave,
)
from beadloom.application.work.role_rules import (
    advance_role,
    decide,
    permitted,
    subject,
    verify_candidate,
)
from beadloom.application.work.tracker import (
    EFFECT_FAILURES,
    TrackerError,
    partial,
)
from beadloom.application.work.transfer import completion_guard, guard
from beadloom.application.work.wire import envelope, recovery_wire
from beadloom.infrastructure.work_host.journal import Request

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from beadloom.application.work.acceptance import Certificate, GateSource, ProtectedHead
    from beadloom.application.work.protection import (
        ControlChannel,
        HostBinding,
        Observation,
        Squash,
    )
    from beadloom.application.work.role_model import Command
    from beadloom.application.work.tracker import Tracker, WorkflowPorts
    from beadloom.application.work.transfer_model import Workspaces
    from beadloom.infrastructure.work_host.journal import (
        Journal,
        JournalSeal,
        Operation,
        Operations,
    )


def _intent(b: HostBinding, cmd: Command, wire: str) -> dict[str, object]:
    fields: dict[str, object] = {
        "role_action": NAMES[type(cmd)],
        "input": asdict(cmd),
        "task": b.task,
        "epoch": b.epoch,
        "generation": b.generation,
        "claim": b.claim,
        "role": b.role,
    }
    if wire:
        fields["wire"] = wire
    return fields


def _completion_wire(b: HostBinding, item: Item, request_id: str, version: int) -> str:
    """Direct and transport calls must leave the same replayable request."""
    task = completion_anchor(item)
    return envelope(
        {
            "contract_version": 1,
            "project": b.project,
            "authority_epoch": b.epoch,
            "request_id": request_id,
            "expected_version": version,
            "task": task,
            "expected_claim_version": item.claims[task].generation,
            "action": "complete",
            "input": asdict(Complete(item.candidate)),
        },
        "coordinator",
    )


def _completion_event(item: Item, proof: Squash, op: Operation) -> Decision:
    """Reconstruct the original coordinator's request even under a replacement grant."""
    cert = proof.certificate
    req = op.request
    saved = json.loads(req.intent)
    lease = saved.get("generation") if isinstance(saved, dict) else None
    if not isinstance(lease, str) or not lease.strip() or req.version != cert.sequence:
        raise TrackerError("completion_conflict")
    actor = replace(proof.observation.subject, principal=req.principal, generation=lease)
    event = Decision(req.id, "complete", subject(actor, item), ())
    wire = _completion_wire(actor, item, req.id, cert.sequence)
    expected = _intent(actor, Complete(item.candidate), wire)
    expected.update(
        evidence=digest(canonical(asdict(event)).encode()),
        records=cert.records,
        publication=proof.decision,
    )
    if canonical(expected) != req.intent:
        raise TrackerError("completion_conflict")
    return event


def check_squash(tx: Operations, item: Item, proof: Squash, tracker: Tracker) -> None:
    """Match the sealed version, its own outbox or its one committed successor."""
    cert = proof.certificate
    key = cert.key
    state = tx.read(key)
    pending = tx.pending(key)
    if (
        cert.key != item.created.key
        or cert.candidate != item.candidate
        or cert.base != item.base
        or cert.plan != item.created.digest
        or state.version != cert.sequence + int(bool(item.completion))
    ):
        raise TrackerError("binding_mismatch")
    require_protected(cert, proof.verified, proof.required)
    previous = item
    if item.completion:
        completed = item.current("complete")
        if pending or len(completed) != 1 or completed[0].request != item.completion:
            raise TrackerError("completion_conflict")
        op = tx.recorded(key, completed[0].subject.principal, item.completion)
        if not op or not op.receipt:
            raise TrackerError("completion_conflict")
        # Complete only appends its decision and closes the optional tracking parent.
        claims = item.claims.copy()
        if parent := item.created.tasks.get("parent"):
            claims[parent] = Claim()
        previous = replace(item, history=item.history[:-1], completion="", claims=claims)
    else:
        op = pending
    if op:
        tx.verify_prefix(op, previous.pack(state.payload), proof.seal)
        event = _completion_event(previous, proof, op)
        after = advance_role(previous, event, op.token)
        if item.completion:
            expected = Result(
                item.completion, key, item.candidate, "complete", state.version, item.round, ""
            )
            if after.pack(state.payload) != state.payload or op.receipt != canonical(
                asdict(expected)
            ):
                raise TrackerError("completion_conflict")
        verify_completion(tracker, previous, after, op)
        if (
            not item.completion
            and event.subject.generation != proof.observation.subject.generation
            and completion_marker(tracker, previous, op.token) != op.token
        ):
            raise TrackerError("completion_unconfirmed")
    elif tx.seal(key) != proof.seal:
        raise TrackerError("journal_changed")
    else:
        completion_marker(tracker, item, None)


class Coordinator:
    """Actor and gate bindings come only from the host. Commands carry no authority."""

    def __init__(
        self,
        journal: Journal,
        controls: ControlChannel,
        ports: WorkflowPorts,
        rooms: Workspaces,
        *,
        gate: GateSource | None = None,
        remote: Callable[[], ProtectedHead | None] | None = None,
    ) -> None:
        self.store = journal
        self.controls = controls
        self.b = controls.binding
        self.ports = ports
        self.rooms = rooms
        self.gate = gate
        self.remote = remote
        if not ports.roles:
            raise TrackerError("role_source_required")
        self.source = ports.roles
        self.secret = secrets.token_bytes(32)

    def _open(
        self, tx: Operations, *, completion: bool = False, phase: ControlChannel | None = None
    ) -> Destinations:
        b = self.b
        planning, squash = (
            completion_guard(self.store, phase or self.controls)
            if completion
            else (guard(self.store, self.controls), None)
        )
        item = Item.unpack(tx.read(b.key).payload)
        if (
            not item
            or item.tracker_id != self.ports.tracker.identity
            or item.base != b.base
            or item.policy != b.policy
        ):
            raise TrackerError("binding_mismatch")
        if squash:
            check_squash(tx, item, squash, self.ports.tracker)
        d = Destinations(
            b,
            b.task or "",
            item,
            WorkingFiles(b.root, planning, b.key),
            self.ports,
            self.rooms,
            tx,
        )
        d.check_scope(planning)
        if b.role == "review" and (
            b.principal in item.authors
            or self.source.isolated_reviewer(b) is not True
            or b.principal
            in verify_candidate(
                item, self.rooms.verify(b, item.candidate, item.approval), suite=True
            ).implementers
        ):
            raise TrackerError("independent_review_required")
        return d

    def _seal(self, version: int, allowed: tuple[str, ...], records: str, expiry: int) -> str:
        b = self.b
        raw = canonical(
            (
                b.project,
                b.epoch,
                b.key,
                b.policy,
                b.principal,
                b.role,
                b.task,
                b.claim,
                b.generation,
                version,
                allowed,
                records,
                expiry,
            )
        )
        return f"{expiry}." + hmac.digest(self.secret, raw.encode(), "sha256").hex()

    def _retired_completion(self, item: Item, pending: Operation) -> str | None:
        """A new lease may confirm a settled marker, never act for the retired writer."""
        if self.controls.readback is None or pending.receipt is not None:
            return None
        b = self.b
        intent = json.loads(pending.request.intent)
        old = intent.get("generation")
        if old == b.generation:
            return None
        replaces = self.controls.replaces
        if (
            not isinstance(old, str)
            or not old.strip()
            or b.role != "coordinator"
            or b.task is not None
            or pending.request.principal != b.principal
            or intent.get("role_action") != "complete"
            or replaces is None
            or replaces(b, old, pending.request.id) is not True
        ):
            raise TrackerError("stale_binding")
        if self.ports.settled(pending.token) is not True:
            raise TrackerError("earlier_writer_unknown")
        if completion_marker(self.ports.tracker, item, pending.token) != pending.token:
            raise TrackerError("completion_unconfirmed")
        return old

    def _completion_access(
        self, item: Item, pending: Operation | None, *, certify: bool = False
    ) -> None:
        """A current session alone does not authorise recovery or completion."""
        if pending:
            self._retired_completion(item, pending)
        if certify and self.source.permit(self.b, "certify") is not True:
            raise TrackerError("not_authorised")
        if self.source.permit(self.b, "complete") is not True:
            raise TrackerError("not_authorised")

    def _confirm_access(
        self,
        item: Item,
        pending: Operation | None,
        proof: Squash | None,
        *,
        certify: bool = False,
    ) -> None:
        """Check withdrawal on both sides of publication and enrollment verification."""
        self._completion_access(item, pending, certify=certify)
        if not proof:
            return
        final = read_phase(self.controls, proof)
        if final is self.controls:
            return
        completion_guard(self.store, final)
        self._completion_access(item, pending, certify=certify)
        sample = proof.observation
        if self.controls.current() != self.b or not (
            sample.observed_at <= self.controls.clock() < sample.expires_at
        ):
            raise TrackerError("stale_binding")

    def inspect(self) -> Wave:
        return self._inspect(self.controls)

    def _inspect(self, phase: ControlChannel) -> Wave:
        b = self.b
        with self.store.locked() as tx:
            d = self._open(tx, completion=True, phase=phase)
            item = d.item
            pending = tx.pending(b.key)
            allowed = tuple(
                name for name in permitted(b, item) if self.source.permit(b, name) is True
            )
            if pending:
                intent = json.loads(pending.request.intent)
                if (
                    pending.request.principal != b.principal
                    or not isinstance(intent, dict)
                    or intent.get("role_action") not in allowed
                ):
                    raise TrackerError("item_busy")
                retired = self._retired_completion(item, pending)
                allowed = (intent["role_action"],)
                if "complete" in allowed and not retired and self.source.completion_grant is None:
                    raise TrackerError("not_authorised")
                ready: tuple[str, ...] = ()
                owner = item.gate_owner
            else:
                if "complete" in allowed and self.source.completion_grant is None:
                    raise TrackerError("not_authorised")
                verified_graph(self.ports.tracker, b.project, item)
                d.check_active()
                ready, owner = released(self.ports.tracker, item, self.source)
            report = record_reads(self.ports.records, self.controls, phase).report(tx, b.key)
            version = tx.read(b.key).version
            finished = tuple(sorted(k for k, v in item.claims.items() if v.closed))
            running = tuple(
                sorted((k, v.owner) for k, v in item.claims.items() if v.owner and not v.closed)
            )
            blocked = tuple(
                sorted(
                    k
                    for k, v in item.claims.items()
                    if not v.owner
                    and not v.closed
                    and k not in ready
                    and k != item.created.tasks.get("parent")
                )
            )
            reviews = tuple(e for e in item.history if e.action in {"approve", "request_changes"})
            if b.role == "review":
                reviews = tuple(e for e in reviews if e.subject.principal == b.principal)
            _, proof = completion_guard(self.store, phase)
            if proof and phase is self.controls and "complete" in allowed:
                # Direct inspection ends here. A WorkHost phase instead closes
                # around the entire snapshot, after its own final observation.
                self._confirm_access(item, pending, proof)
            return Wave(
                b.key,
                version,
                item.candidate,
                item.round,
                ready,
                running,
                blocked,
                finished,
                owner or item.gate_owner,
                reviews,
                item.current("repair") if b.role == "coordinator" else (),
                report.blocking,
                allowed,
                self._seal(version, allowed, report.digest, int(self.controls.clock()) + 300),
                pending.request.id if pending else None,
            )

    def retry_pending(self) -> Result:
        view = self.inspect()
        if not view.pending:
            raise TrackerError("no_pending")
        with self.store.locked() as tx:
            self._open(tx, completion=True)
            op = tx.pending(view.key)
            if not op or op.request.id != view.pending or op.request.principal != self.b.principal:
                raise TrackerError("pending_changed")
            intent = json.loads(op.request.intent)
            kind = next(k for k, name in NAMES.items() if name == intent["role_action"])
            values = intent["input"]
            if kind is Review:
                values["findings"] = tuple(values["findings"])
                values["evidence_ids"] = tuple(values["evidence_ids"])
            command = kind(**values)
        return self.apply(view, command, view.pending, wire=recovery_wire(op, self.b.role))

    def _certificate(self, d: Destinations, reads: ClosureReads | None = None) -> Certificate:
        b = self.b
        item = d.item
        if (
            b.role != "coordinator"
            or b.task
            or item.completion
            or "complete" not in permitted(b, item)
            or self.source.permit(b, "certify") is not True
        ):
            raise TrackerError("roles_incomplete")
        records = reads or ClosureReads(d.ports.records, d.ports.records)
        records.opening.verify_closure(d.tx, b.key, item.candidate)
        current = records.closing.report(d.tx, b.key)
        candidate = verify_candidate(
            item, self.rooms.verify(b, item.candidate, item.approval), suite=True
        )
        return certify(b, item, self.source, d.tx.read(b.key).version, current.digest, candidate)

    def certificate(self) -> Certificate:
        with self.store.locked() as tx:
            d = self._open(tx)
            if tx.pending(self.b.key):
                raise TrackerError("item_busy")
            verified_graph(d.ports.tracker, self.b.project, d.item)
            d.check_active()
            snapshot = self._certificate(d)
            guard(self.store, self.controls)
            return snapshot

    @contextmanager
    def publication(self) -> Iterator[tuple[Certificate, JournalSeal]]:
        """Pin the live journal while handing an independently measured revision to integration."""
        with self.store.locked() as tx:
            seal = tx.seal(self.b.key)
            d = self._open(tx)
            verified_graph(d.ports.tracker, self.b.project, d.item)
            d.check_active()
            snapshot = self._certificate(d)
            guard(self.store, self.controls)
            if snapshot.sequence != seal.sequence or tx.seal(self.b.key) != seal:
                raise TrackerError("journal_changed")
            yield snapshot, seal

    @staticmethod
    def _check_window(samples: tuple[Observation, ...], now: float) -> None:
        for sample in samples:
            if (
                not sample.reference.strip()
                or not all(
                    type(t) in (float, int) and math.isfinite(t)
                    for t in (sample.observed_at, now, sample.expires_at)
                )
                or not sample.observed_at <= now < sample.expires_at
            ):
                raise TrackerError("protection_changed")

    def _complete(
        self, d: Destinations, phase: ControlChannel | None, reads: ClosureReads
    ) -> tuple[str, Squash | None, tuple[Observation, ...]]:
        cert = self._certificate(d, reads)
        if not self.gate or verify_publication(self.b.root, self.gate) != cert:
            raise TrackerError("publication_required")
        if self.controls.readback is not None:
            _, squash = completion_guard(self.store, phase or self.controls)
            if not squash or squash.certificate != cert:
                raise TrackerError("publication_changed")
            check_squash(d.tx, d.item, squash, d.ports.tracker)
            return squash.decision, squash, ()
        integration = self.controls.integration()
        if (
            not integration
            or integration.requires_merge
            or not self.remote
            or integration.observation.subject != self.b
            or integration.target != self.b.target
            or integration.head != self.b.base
            or integration.bypass
            or (self.b.check, self.b.verifier) not in integration.required
        ):
            raise TrackerError("protection_unavailable")
        require_protected(cert, self.remote(), integration.required)
        latest = self.controls.integration()
        if (
            not latest
            or latest.observation.subject != self.b
            or latest.observation.reference != integration.observation.reference
            or replace(latest, observation=integration.observation) != integration
        ):
            raise TrackerError("protection_changed")
        # A newer matching observation cannot renew the one that authorised
        # the remote read. Keep both windows until this effect is dispatched.
        samples = (integration.observation, latest.observation)
        self._check_window(samples, self.controls.clock())
        return cert.fingerprint, None, samples

    def _evaluate(
        self,
        d: Destinations,
        cmd: Command,
        request_id: str,
        *,
        reads: ClosureReads,
        phase: ControlChannel | None = None,
        reserved: bool = False,
    ) -> tuple[Decision, str, Squash | None, tuple[Observation, ...]]:
        item = d.item
        b = self.b
        candidate = verify_candidate(
            item,
            self.rooms.verify(b, item.candidate, item.approval),
            suite=b.role in {"review", "test", "tech-writer"},
        )
        event = decide(
            self.source,
            b,
            item,
            cmd,
            request_id,
            self.controls.clock(),
            candidate,
            reserved=reserved,
        )
        if isinstance(cmd, Complete):
            publication, proof, samples = self._complete(d, phase, reads)
            return event, publication, proof, samples
        if event.action == "approve" or (
            event.action == "finish_role" and b.role in {"review", "tech-writer"}
        ):
            d.ports.records.verify_closure(d.tx, b.key, item.candidate)
        return event, "", None, ()

    def apply(
        self,
        view: Wave,
        cmd: Command,
        request_id: str,
        *,
        wire: str = "",
        client_expiry: int | None = None,
    ) -> Result:
        b = self.b
        if type(cmd) not in NAMES or view.key != b.key or not request_id.strip():
            raise TrackerError("invalid_request")
        action = NAMES[type(cmd)]
        with self.store.locked() as tx:
            phase = read_phase(self.controls) if isinstance(cmd, Complete) else self.controls
            d = self._open(tx, completion=isinstance(cmd, Complete), phase=phase)
            earlier = tx.recorded(b.key, b.principal, request_id)
            if isinstance(cmd, Complete) and self.controls.readback is not None:
                expected_wire = _completion_wire(b, d.item, request_id, view.version)
                if wire not in ("", expected_wire):
                    raise TrackerError("intent_mismatch")
                wire = expected_wire
            intent = _intent(b, cmd, wire)
            retired = None
            if earlier:
                retired = self._retired_completion(d.item, earlier)
                if retired:
                    if view.pending != request_id or tx.pending(b.key) != earlier:
                        raise TrackerError("pending_changed")
                    intent["generation"] = retired
                saved = json.loads(earlier.request.intent)
                if (
                    not isinstance(saved, dict)
                    or earlier.request.version != view.version
                    or any(canonical(saved.get(k)) != canonical(v) for k, v in intent.items())
                ):
                    raise TrackerError("intent_mismatch")
                if earlier.receipt:
                    if self.source.permit(b, action) is not True:
                        raise TrackerError("not_authorised")
                    return Result(**json.loads(earlier.receipt))
            if tx.pending(b.key) and not earlier:
                raise TrackerError("item_busy")
            if isinstance(cmd, Complete) and not retired and self.source.completion_grant is None:
                raise TrackerError("not_authorised")
            if (
                view.version != tx.read(b.key).version
                or view.candidate != d.item.candidate
                or action not in view.actions
            ):
                raise TrackerError("action_not_allowed")
            initial = closure_reads(d.ports.records, self.controls, phase)
            report = initial.opening.report(tx, b.key)
            token = view.context_receipt
            raw = token.partition(".")[0]
            if not token.isascii() or not raw.isdecimal() or len(raw) > 16:
                raise TrackerError("stale_context")
            expires = int(raw)
            if not hmac.compare_digest(
                self._seal(view.version, view.actions, report.digest, expires), token
            ):
                raise TrackerError("stale_context")
            # Verify the original native ticket before restricting its lifetime.
            if client_expiry is not None:
                expires = min(expires, client_expiry)
            if not earlier:
                verified_graph(self.ports.tracker, b.project, d.item)
                d.check_active()
            # Only the matching pending intent can resume without a new checkpoint.
            reserved = earlier is not None and action in {"finish_role", "review"}
            event, publication, _, _ = self._evaluate(
                d, cmd, request_id, reads=initial, reserved=reserved
            )
            # The historical intent describes who performed the external
            # effect. Only the live subject below authorises its confirmation.
            historical = (
                replace(event, subject=replace(event.subject, generation=retired))
                if retired
                else event
            )
            # Fresh tickets above and the publication certificate always cover
            # the full book. Only an unsealed role operation is item-scoped.
            records = report.item_digest or report.digest
            if isinstance(cmd, Complete) or (earlier and saved.get("records") == report.digest):
                records = report.digest
            intent.update(
                evidence=digest(canonical(asdict(historical)).encode()),
                records=records,
                publication=publication,
            )
            req = Request(request_id, b.key, b.principal, view.version, canonical(intent))

            direct_samples: tuple[Observation, ...] = ()

            def check() -> bool:
                nonlocal direct_samples
                if self.controls.readback is None:
                    guard(self.store, self.controls)
                if self.controls.clock() >= expires:
                    raise TrackerError("stale_context")
                # Every authorisation starts a new read. No sample crosses a
                # reserve, observation, write, confirmation or commit.
                opening = read_phase(self.controls)
                reads = closure_reads(d.ports.records, self.controls, opening)
                if reads.opening.report(tx, b.key) != report:
                    raise TrackerError("records_changed")
                decision, observed, proof, direct_samples = self._evaluate(
                    d,
                    cmd,
                    request_id,
                    reads=reads,
                    phase=opening if retired else None,
                    reserved=reserved,
                )
                if (decision, observed) != (event, publication):
                    raise TrackerError("evidence_changed")
                if retired and earlier:
                    self._completion_access(d.item, earlier)
                    # Check the target after all replacement and settlement callbacks.
                    # A retired lease can only confirm a still-present marker.
                    _, latest = completion_guard(self.store, self.controls)
                    if not latest or not latest.matches(proof):
                        raise TrackerError("protection_changed")
                    check_squash(tx, d.item, latest, d.ports.tracker)
                    proof = latest
                if proof:
                    self._confirm_access(d.item, earlier, proof, certify=True)
                if self.controls.current() != b:
                    return False
                now = self.controls.clock()
                self._check_window(direct_samples, now)
                return now < expires

            def before_completion_write(
                absent: Callable[[], bool],
                missing_marker: Callable[[], bool] | None,
                publish: Callable[[], None],
            ) -> None:
                # Only a new effect reaches this point. Settlement can span
                # expiry or a target change. Check absence again after the
                # network read so a late reply never causes a second write.
                proof = None
                if self.controls.readback is not None:
                    _, proof = completion_guard(self.store, self.controls)
                    if not proof or proof.decision != publication:
                        raise TrackerError("protection_changed")
                    check_squash(tx, d.item, proof, d.ports.tracker)
                    if not absent():
                        return
                self._confirm_access(d.item, earlier, proof, certify=True)

                def live() -> None:
                    if self.controls.current() != b:
                        raise TrackerError("stale_context")
                    now = self.controls.clock()
                    self._check_window(direct_samples, now)
                    if not now < expires or (
                        proof
                        and not (
                            proof.observation.observed_at <= now < proof.observation.expires_at
                        )
                    ):
                        raise TrackerError("stale_context")

                if missing_marker is None:
                    live()
                    publish()
                    return
                if not missing_marker():
                    return
                self._completion_access(d.item, None, certify=True)
                issue = self.source.completion_grant
                grant = issue(b, req.id) if issue else None
                if type(grant) is not CompletionGrant:
                    raise TrackerError("not_authorised")
                # The last remote permission call may reveal an old reply.
                # A withdrawal during this lookup invalidates the grant. Use
                # only the local binding, clock and grant at dispatch.
                if not missing_marker():
                    return
                if not grant.consume(b, req.id, live, publish):
                    raise TrackerError("not_authorised")

            try:
                after = reconcile(
                    d,
                    historical,
                    req,
                    check,
                    observe_only=retired is not None,
                    direct_completion=isinstance(cmd, Complete) and self.controls.readback is None,
                    before_write=before_completion_write if isinstance(cmd, Complete) else None,
                )
                d.check_scope(completion_guard(self.store, self.controls)[0])
                result = Result(
                    req.id,
                    b.key,
                    after.candidate,
                    action,
                    view.version + 1,
                    after.round,
                    b.task or "",
                )
                tx.commit(
                    req,
                    after.pack(tx.read(b.key).payload),
                    canonical(asdict(result)),
                    authorise=check,
                )
                return result
            except EFFECT_FAILURES as exc:
                partial(tx, b.key, request_id, exc)
                raise
