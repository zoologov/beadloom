"""Authenticated, recoverable assignment transitions bound to one authority."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import hmac
import json
import re
import secrets
from dataclasses import asdict, replace
from typing import TYPE_CHECKING

from beadloom.application.work.authority import Access, Checkpoint, Handoff, ReadChannel, Revision
from beadloom.application.work.destinations import Destinations
from beadloom.application.work.item import Item, unpack_decision
from beadloom.application.work.plan_model import canonical
from beadloom.application.work.policy import read_policy
from beadloom.application.work.projection import WorkingFiles, digest
from beadloom.application.work.protection import assess, assess_writer
from beadloom.application.work.records import BindingError
from beadloom.application.work.resume import check_evidence
from beadloom.application.work.role_graph import schedule, verified_graph
from beadloom.application.work.role_model import Decision
from beadloom.application.work.role_rules import active_seals, require_current_checkpoint, subject
from beadloom.application.work.tracker import (
    EFFECT_FAILURES,
    TrackerError,
    UnresolvedRefsError,
    partial,
)
from beadloom.application.work.transfer_model import (
    ACTIONS,
    Accept,
    Offer,
    Receipt,
    RecordCheck,
    Save,
    Take,
    TaskView,
    Withdraw,
    recovered_change,
)
from beadloom.application.work.transitions import actions, advance, effects
from beadloom.application.work.wire import recovery_wire
from beadloom.infrastructure.work_host.journal import JournalError, Request
from beadloom.infrastructure.work_host.tree import validate_paths

if TYPE_CHECKING:
    from collections.abc import Callable

    from beadloom.application.work.protection import ControlChannel, Squash
    from beadloom.application.work.tracker import WorkflowPorts
    from beadloom.application.work.transfer_model import Candidate, Change, Workspaces
    from beadloom.infrastructure.work_host.journal import Journal, Operation, Operations


def guard(store: Journal, controls: ControlChannel) -> str:
    return _guard_binding(store, controls)[0]


def completion_guard(store: Journal, controls: ControlChannel) -> tuple[str, Squash | None]:
    """Only coordinator inspection and completion may use a post-merge observation."""
    return _guard_binding(store, controls, completion=True)


def _guard_binding(
    store: Journal,
    controls: ControlChannel,
    *,
    sealed: Callable[[], bool] | None = None,
    completion: bool = False,
) -> tuple[str, Squash | None]:
    b = controls.binding
    if controls.readback is not None and not completion:
        raise TrackerError("action_not_allowed")
    if (
        b.project != store.project
        or b.epoch != store.epoch
        or any(
            store.directory.is_relative_to(p) or p.is_relative_to(store.directory)
            for p in (b.root, b.workspace)
        )
    ):
        raise TrackerError("authority_mismatch")
    report = assess_writer(controls, sealed) if sealed else assess(controls)
    if not report.eligible:
        if not sealed and controls.retire and controls.current() == b:
            try:
                controls.retire(b)
            except (OSError, ValueError, RuntimeError) as exc:
                raise TrackerError("revocation_unverified") from exc
        raise TrackerError(next(iter(report.reasons.values())))
    policy = read_policy(b.root)
    if b.project != policy.project or b.policy != policy.digest:
        raise TrackerError("policy_changed")
    return policy.root, report.squash


class Transfers:
    """One host-authenticated session. A fresh process inspects again before changing state."""

    def __init__(
        self,
        journal: Journal,
        controls: ControlChannel,
        ports: WorkflowPorts,
        workspaces: Workspaces,
        *,
        maintainer: bool = False,
    ) -> None:
        self._store = journal
        self._controls = controls
        self._actor = controls.binding
        self._ports = ports
        self._rooms = workspaces
        self._maintainer = maintainer
        self._secret = secrets.token_bytes(32)
        if self._actor.task is None:
            raise TrackerError("assignment_required")
        self.task = self._actor.task

    def _guard(self) -> str:
        return guard(self._store, self._controls)

    def _resolve(self, tx: Operations, *, inspect: bool = False) -> Destinations:
        b = self._actor
        planning = self._guard()
        item = Item.unpack(tx.read(b.key).payload)
        if (
            not item
            or item.tracker_id != self._ports.tracker.identity
            or item.policy != b.policy
            or item.base != b.base
            or self.task not in item.claims
        ):
            raise TrackerError("binding_mismatch")
        spec = next(s for s in item.approval.assignments if s.task == self.task)
        if b.role != spec.role or spec.role == "coordinator":
            raise TrackerError("wrong_role")
        if item.claims[self.task].closed or item.completion or item.current("request_changes"):
            raise TrackerError("role_unavailable")
        review_candidate = None
        if b.role == "review":
            source = self._ports.roles
            if (
                not source
                or b.principal in item.authors
                or source.isolated_reviewer(b) is not True
            ):
                raise TrackerError("independent_review_required")
            review_candidate = self._candidate(item, item.candidate)
            if b.principal in review_candidate.implementers:
                raise TrackerError("independent_review_required")
        result = Destinations(
            b,
            self.task,
            item,
            WorkingFiles(b.root, planning, b.key),
            self._ports,
            self._rooms,
            tx,
            review_candidate=review_candidate,
        )
        try:
            result.check_scope(planning, explain=inspect)
        except UnresolvedRefsError as exc:
            if inspect and not tx.pending(b.key) and self._ports.roles:
                allowed = self._allowed(item, None)
                if any(self._ports.roles.permit(b, action) is True for action in allowed):
                    result.verify_tracker()
                    self._guard()
                    raise UnresolvedRefsError(
                        tuple(r for r in exc.refs if r in spec.refs)
                    ) from exc
            raise TrackerError("unresolved_refs") from exc
        return result

    def _sign(self, version: int, allowed: tuple[str, ...], expiry: int, records: str) -> str:
        b = self._actor
        payload = canonical(
            (
                b.project,
                b.key,
                b.epoch,
                b.principal,
                b.role,
                b.task,
                b.claim,
                b.candidate,
                b.policy,
                b.generation,
                version,
                allowed,
                expiry,
                records,
            )
        )
        return f"{expiry}." + hmac.digest(self._secret, payload.encode(), "sha256").hex()

    def _candidate(self, item: Item, revision: str) -> Candidate:
        if not re.fullmatch(
            r"git:(?:[0-9a-f]{40}|[0-9a-f]{64})|patch:sha256:[0-9a-f]{64}", revision
        ):
            raise TrackerError("invalid_revision")
        proof = self._rooms.verify(self._actor, revision, item.approval)
        if not proof or proof.revision != revision:
            raise TrackerError("candidate_unavailable")
        validate_paths(proof.changed_paths)
        if not set(proof.changed_paths) <= set(item.approval.allowed_paths):
            raise TrackerError("scope_conflict")
        try:
            check_evidence(
                revision, item.policy, item.approval.required_checks, proof.evidence, proof.pending
            )
        except BindingError as exc:
            raise TrackerError(str(exc)) from exc
        return proof

    def _allowed(self, item: Item, pending: Operation | None) -> tuple[str, ...]:
        """A new lease may recover only an operation the authority already reserved."""
        actor = self._actor
        claim = item.claims[self.task]
        if (
            pending
            and pending.request.principal == actor.principal == claim.owner
            and actor.claim == claim.generation
            and actor.candidate == item.candidate
        ):
            intent = json.loads(pending.request.intent)
            if intent.get("task") == self.task:
                steps = dict(pending.effects)
                action = intent.get("action")
                if "freeze" in steps and action in {"offer", "checkpoint"}:
                    return (action,)
                if (
                    action == "checkpoint"
                    # The append may have succeeded before confirmation was durable.
                    # Only the exact reserved request can be recovered by its replacement.
                    and "comment" in steps
                    and actor.generation != claim.lease
                    and self._replacement(claim.lease, pending.request.id)
                ):
                    return ("checkpoint",)
        allowed = actions(actor, item, self.task, maintainer=self._maintainer)
        if claim.owner and actor.principal not in (claim.owner, claim.offered_to):
            roles = self._ports.roles
            if not allowed or not roles or roles.permit(actor, allowed[0]) is not True:
                raise TrackerError("not_authorised")
        # A conversion may preserve a claim while reopening a predecessor.
        # Check the audience first, then allow inspection without a write ticket.
        if item.blockers(self.task):
            return ()
        return allowed

    def _replacement(self, retired: str, request_id: str) -> bool:
        proof = self._controls.replaces
        return (
            bool(retired) and proof is not None and proof(self._actor, retired, request_id) is True
        )

    def inspect(self) -> TaskView:
        self._guard()
        with self._store.locked() as tx:
            d = self._resolve(tx, inspect=True)
            state = d.item.claims[self.task]
            version = tx.read(self._actor.key).version
            pending = tx.pending(self._actor.key)
            allowed = self._allowed(d.item, pending)
            offered_actions = allowed
            if pending:
                intent = json.loads(pending.request.intent)
                if (
                    pending.request.principal != self._actor.principal
                    or not isinstance(intent, dict)
                    or intent.get("task") != self.task
                    or intent.get("action") not in allowed
                ):
                    raise TrackerError("item_busy")
                offered_actions = (intent["action"],)
            else:
                if not allowed and not state.owner and d.item.blockers(self.task):
                    # An authenticated blocked reader gets no claim ticket. Verify
                    # the complete live graph without requiring readiness to write.
                    verified_graph(d.ports.tracker, self._actor.project, d.item)
                else:
                    d.verify_tracker()
                d.check_active()
                if state.offered_to or state.retirement:
                    d.check_seal()
            recovery = bool(
                state.owner and self._actor.principal not in (state.owner, state.offered_to)
            )
            measured = d.review_candidate
            if (
                not pending
                and not measured
                and (
                    recovery
                    or (state.checkpoint and state.revision != d.item.candidate)
                    or (
                        d.item.candidate != d.item.base
                        and (not state.owner or not state.checkpoint)
                    )
                )
            ):
                measured = self._candidate(d.item, d.item.candidate)
            self._guard()
            records = "" if pending else d.ports.records.report(tx, self._actor.key).digest
            expiry = int(self._controls.clock()) + 300
            return TaskView(
                self._actor.key,
                self.task,
                version,
                state.generation,
                d.item.candidate,
                state.owner,
                state.checkpoint,
                state.offered_to,
                offered_actions,
                self._sign(version, allowed, expiry, records) if allowed else "",
                pending.request.id if pending else None,
                tuple((n, v is not None) for n, v in pending.effects) if pending else (),
                records,
                () if recovery else d.item.rework_findings(self._actor.role),
                measured,
            )

    def retry_pending(self) -> Receipt:
        """Read a fresh ticket and replay the authority's exact pending intent."""
        view = self.inspect()
        if not view.pending:
            raise TrackerError("no_pending")
        with self._store.locked() as tx:
            self._guard()
            pending = tx.pending(view.key)
            if (
                not pending
                or pending.request.id != view.pending
                or pending.request.principal != self._actor.principal
            ):
                raise TrackerError("pending_changed")
            command = recovered_change(pending.request.intent)
        return self.apply(
            view, command, view.pending, wire=recovery_wire(pending, self._actor.role)
        )

    def apply(self, view: TaskView, change: Change, request_id: str, *, wire: str = "") -> Receipt:
        return self._apply(view, change, request_id, wire=wire, client_expiry=None)

    def _apply(
        self,
        view: TaskView,
        change: Change,
        request_id: str,
        *,
        wire: str,
        client_expiry: int | None,
    ) -> Receipt:
        self._guard()
        b = self._actor
        if (
            view.task != self.task
            or view.key != b.key
            or not request_id.strip()
            or type(change) not in ACTIONS
        ):
            raise TrackerError("invalid_request")
        action = ACTIONS[type(change)]
        intent = canonical(
            {
                "project": b.project,
                "epoch": b.epoch,
                "policy": b.policy,
                "task": self.task,
                "action": action,
                "claim": view.claim_version,
                "input": asdict(change),
                **({"wire": wire} if wire else {}),
            }
        )
        req = Request(request_id, b.key, b.principal, view.version, intent)
        with self._store.locked() as tx:
            if isinstance(change, RecordCheck):
                saved = tx.recorded(b.key, b.principal, request_id)
                if saved and "measurement" in (original := json.loads(saved.request.intent)):
                    # Compare all caller-controlled fields, retaining the host-only pin.
                    payload = dict(json.loads(intent), measurement=original["measurement"])
                    req = replace(req, intent=canonical(payload))
            prior = tx.find(req)
            if prior and prior.receipt:
                return Receipt(**json.loads(prior.receipt))
            if tx.read(b.key).version != view.version:
                raise JournalError("stale_version")
            destinations = self._resolve(tx)
            state = destinations.item
            if (
                view.claim_version != state.claims[self.task].generation
                or view.candidate != state.candidate
            ):
                raise TrackerError("stale_claim")
            allowed = self._allowed(state, prior)
            if action not in allowed:
                raise TrackerError("action_not_allowed")
            token = view.context_receipt
            number = token.partition(".")[0]
            if (
                not number.isascii()
                or not number.isdecimal()
                or len(number) > 16
                or not token.isascii()
            ):
                raise TrackerError("stale_context")
            expiry = int(number)
            if (
                not prior
                and view.record_digest != destinations.ports.records.report(tx, b.key).digest
            ):
                raise TrackerError("stale_context")
            if not hmac.compare_digest(
                self._sign(view.version, allowed, expiry, view.record_digest), token
            ):
                raise TrackerError("stale_context")
            # A native ticket minted during apply cannot extend the caller's receipt.
            if client_expiry is not None:
                expiry = min(expiry, client_expiry)
            try:
                return self._execute(tx, destinations, req, change, expiry)
            except EFFECT_FAILURES as exc:
                partial(tx, req.key, req.id, exc)
                raise

    def _execute(
        self, tx: Operations, d: Destinations, request: Request, change: Change, expiry: int
    ) -> Receipt:
        actor = self._actor
        before = d.item
        chosen = schedule(before, self._ports.roles) if isinstance(change, Take) else None
        if chosen and self.task not in chosen[0]:
            raise TrackerError("not_ready")
        prior = tx.pending(request.key)
        if prior and prior.request != request:
            raise JournalError("item_busy")
        target = advance(before, actor, self.task, change, prior.token if prior else "preflight")
        revision = target.candidate
        measurement = None
        if isinstance(change, RecordCheck):
            matches = [
                m
                for m in self._candidate(before, revision).evidence
                if m.reference == change.evidence_id
            ]
            if len(matches) != 1 or matches[0].check not in before.approval.required_checks:
                raise TrackerError("unverified_evidence")
            measurement = matches[0]
            pin = digest(canonical(asdict(measurement)).encode())
            payload = json.loads(request.intent)
            if prior:
                if payload.get("measurement") != pin:
                    raise TrackerError("evidence_changed")
            else:
                request = replace(request, intent=canonical(dict(payload, measurement=pin)))
            if any(
                m.reference == measurement.reference and m != measurement
                for m in before.measurements
            ):
                raise TrackerError("evidence_changed")
        reoffer = isinstance(change, Offer) and before.claims[self.task].retirement is not None
        if reoffer or isinstance(change, (Accept, Withdraw)):
            d.check_seal()
        if not prior:
            d.check_active()
            d.verify_tracker()
            d.ports.records.preflight(tx, d.projection(change))

        steps = effects(change, before, target, reoffer=reoffer)
        old_lease = before.claims[self.task].lease
        seal_step = "retire" if "retire" in steps else "freeze"
        if "retire" in steps:
            if not self._ports.roles:
                raise TrackerError("role_source_required")
            saved = dict(prior.effects).get("retire") if prior else None
            if saved:
                event = unpack_decision(json.loads(saved))
                d = replace(
                    d,
                    retirement=Decision(
                        request.id,
                        "revision",
                        replace(subject(actor, before), generation=old_lease),
                        event.evidence,
                        refs=(revision,),
                    ),
                )
        rotated = (
            prior is not None
            and isinstance(change, Save)
            and "freeze" not in steps
            and actor.generation != old_lease
        )

        def sealed() -> bool:
            op = tx.find(request)
            if not op or op.receipt or tuple(name for name, _ in op.effects) != steps:
                return False
            observed = d.observe(change, op.token, seal_step)
            proof = dict(op.effects)[seal_step]
            if proof is not None and proof != observed:
                raise TrackerError("sender_not_frozen")
            return isinstance(observed, str) and bool(observed.strip())

        def authorisation() -> str:
            # Only the writer may finish after retirement. A retry in a fresh
            # session must also keep that session's own authentication live.
            if (
                seal_step in steps
                and sealed()
                and actor.generation == before.claims[self.task].lease
            ):
                return _guard_binding(self._store, self._controls, sealed=sealed)[0]
            return self._guard()

        def check() -> bool:
            authorisation()
            if rotated and not self._replacement(old_lease, request.id):
                raise TrackerError("stale_claim")
            if self._controls.clock() >= expiry:
                raise TrackerError("stale_context")
            roles = self._ports.roles
            if roles:
                if roles.permit(actor, ACTIONS[type(change)]) is not True:
                    raise TrackerError("not_authorised")
                if isinstance(change, RecordCheck) or (
                    isinstance(change, Offer) and not reoffer and not sealed()
                ):
                    require_current_checkpoint(
                        roles,
                        actor,
                        before.claims[self.task],
                        self._controls.clock(),
                        reserved=prior is not None,
                    )
            verified = self._candidate(before, revision)
            if measurement and measurement not in verified.evidence:
                raise TrackerError("evidence_changed")
            if actor.role == "review" and (
                not roles
                or roles.isolated_reviewer(actor) is not True
                or actor.principal in verified.implementers
            ):
                raise TrackerError("independent_review_required")
            if reoffer or isinstance(change, (Accept, Withdraw)):
                d.check_seal()
            # A slow candidate or seal read can outlive a permission or a
            # control even when the binding and both tickets are still valid.
            if roles and roles.permit(actor, ACTIONS[type(change)]) is not True:
                raise TrackerError("not_authorised")
            authorisation()
            if seal_step not in steps and self._controls.current() != actor:
                return False
            # Candidate, seal and binding providers can all block.
            if not self._controls.clock() < expiry:
                raise TrackerError("stale_context")
            return True

        def write(token: str, name: str) -> None:
            nonlocal d
            if name != "retire":
                d.write(change, token, name, check)
                return
            # Only recover() invokes this after reserving the whole operation.
            # A replacement grant authenticates the retry, never the old seal.
            source = d.ports.roles
            if not source or d.ports.settled(token) is not True:
                raise TrackerError("earlier_writer_unknown")
            d.verify_tracker()
            if check() is not True:
                raise TrackerError("authority_lost")
            who = replace(subject(actor, before), generation=old_lease)
            proofs = active_seals(source, who, before)
            d = replace(
                d, retirement=Decision(request.id, "revision", who, proofs, refs=(revision,))
            )

        if not check():
            raise TrackerError("stale_context")
        op = tx.recover(
            request,
            steps,
            authorise=check,
            observe=lambda token, name: d.observe(change, token, name),
            write=write,
        )
        after = d.verify(change, op)
        if measurement and measurement not in before.measurements:
            after = replace(after, measurements=(*after.measurements, measurement))
        if chosen:
            after = replace(after, wave=chosen[0], gate_owner=chosen[1])
        if d.retirement:
            after = replace(after, history=(*after.history, d.retirement))
        elif isinstance(change, (Take, Save)):
            measured = replace(after.claims[self.task], measured_at=self._controls.clock())
            if rotated:
                measured = replace(measured, lease=actor.generation)
            after = replace(after, claims={**after.claims, self.task: measured})
        d.check_scope(authorisation())
        claim = after.claims[self.task]
        if not claim.owner and not d.retirement:
            raise TrackerError("missing_owner")
        answer = Receipt(
            request.id,
            self.task,
            request.version + 1,
            claim.generation,
            revision,
            claim.owner,
            before.claims[self.task].checkpoint + 1 if d.retirement else claim.checkpoint,
            claim.offered_to,
            asdict(measurement) if measurement else None,
            dict(d.ports.records.report(tx, request.key).versions)
            if isinstance(change, Save)
            else None,
        )
        tx.commit(
            request,
            after.pack(tx.read(request.key).payload),
            canonical(asdict(answer)),
            authorise=check,
        )
        return answer

    def _snapshot(self) -> tuple[Access, Handoff]:
        b = self._actor
        self._guard()
        with self._store.locked() as tx:
            d = self._resolve(tx)
            item = d.item
            actions(b, item, self.task)
            state = item.claims[self.task]
            if (
                tx.pending(b.key)
                or not state.owner
                or not state.checkpoint
                or state.revision != item.candidate
            ):
                raise TrackerError("checkpoint_unavailable")
            d.verify_tracker()
            d.check_active()
            if state.offered_to:
                d.check_seal()
            evidence = self._candidate(item, item.candidate)
            stamp = Revision(
                project=b.project,
                key=b.key,
                operation=item.operation,
                epoch=b.epoch,
                task=self.task,
                role=b.role,
                policy=item.policy,
                version=tx.read(b.key).version,
                claim=state.generation,
                checkpoint=state.checkpoint,
                base=b.base,
                candidate=item.candidate,
                review_round=item.round,
            )
            point = Checkpoint(
                number=state.checkpoint,
                author=state.checkpoint_author,
                owner=state.owner,
                offered_to=state.offered_to,
                done=state.done,
                questions=state.questions,
                blockers=state.blockers,
                next_action=state.next_action,
            )
            report = d.ports.records.report(tx, b.key)
            data = Handoff(
                revision=stamp,
                approval=replace(item.approval, issues=report.numbers),
                record_digest=report.digest,
                unresolved_issues=report.blocking,
                rework_findings=item.rework_findings(b.role),
                checkpoint=point,
                changed_paths=evidence.changed_paths,
                evidence=evidence.evidence,
                pending=evidence.pending,
                implementers=tuple(sorted({*evidence.implementers, *item.authors})),
            )
            self._guard()
            return Access(b.root, b.principal, stamp), data

    def reader(self) -> ReadChannel:
        """Bridge the durable checkpoint to the existing role-filtered inspection path."""
        grant, data = self._snapshot()

        def current() -> Access | None:
            try:
                latest, new_data = self._snapshot()
                return latest if latest == grant and data == new_data else None
            except EFFECT_FAILURES:
                return None

        return ReadChannel(
            access=grant, current=current, tracker=self._ports.tracker.read, load=lambda: data
        )
