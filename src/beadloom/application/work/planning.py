"""Host-side planning decisions. No operation here allocates tracker assignments."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import hmac
import json
import math
import secrets
from contextlib import contextmanager
from dataclasses import asdict
from typing import TYPE_CHECKING

from beadloom.application.work.catalog import VERSION
from beadloom.application.work.plan_model import (
    Artifact,
    Chain,
    DecisionProof,
    DeliveryGap,
    Endorsement,
    PlanningError,
    PlanReceipt,
    PlanRequest,
    PlanView,
    Ruling,
    Submission,
    canonical,
    check_sections,
    delivery_gap,
    digest_of,
    route,
)
from beadloom.application.work.policy import read_policy
from beadloom.application.work.protection import assess
from beadloom.application.work.tracker import TrackerError
from beadloom.infrastructure.work_host.journal import JournalError, Request

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from beadloom.application.work.protection import ControlChannel, HostBinding
    from beadloom.infrastructure.work_host.journal import Journal, Operations


class Planner:
    """Serve one authenticated planning session. A restart requires fresh context.

    Only the host resolves artifact and decision references, verifies the
    approval issuer and determines which actions this caller may request.
    """

    def __init__(
        self,
        journal: Journal,
        controls: ControlChannel,
        *,
        owner: str,
        artifact: Callable[[str], Artifact | None],
        decision: Callable[[str], DecisionProof | None],
        permissions: Callable[[HostBinding], frozenset[str]],
    ) -> None:
        self._journal = journal
        self._controls = controls
        self._binding = controls.binding
        self._owner = owner
        self._artifact = artifact
        self._decision = decision
        self._permissions = permissions
        self._secret = secrets.token_bytes(32)
        self._checked_sections: dict[str, str] = {}

    def _authenticate(self) -> None:
        b = self._binding
        store = self._journal.directory
        if (
            not self._owner.strip()
            or b.task is not None
            or self._journal.project != b.project
            or self._journal.epoch != b.epoch
            or self._controls.current() != b
            or any(
                store.is_relative_to(p) or p.is_relative_to(store) for p in (b.root, b.workspace)
            )
        ):
            raise PlanningError("authority_mismatch")

    def _guard(self) -> None:
        self._authenticate()
        result = assess(self._controls)
        if not result.eligible:
            raise PlanningError(next(iter(result.reasons.values())))
        policy = read_policy(self._binding.root)
        if policy.digest != self._binding.policy or policy.project != self._binding.project:
            raise PlanningError("policy_changed")
        self._templates = policy.documents

    def _proof(self, ruling: Ruling) -> None:
        if ruling.decision not in {"approve", "request_changes"} or not ruling.decision_id.strip():
            raise PlanningError("decision_unverified")
        expected = DecisionProof(
            project=self._binding.project,
            key=self._binding.key,
            stage=ruling.stage,
            digest=ruling.digest,
            decision=ruling.decision,
            reference=ruling.decision_id,
            owner=self._owner,
        )
        if self._decision(ruling.decision_id) != expected:
            raise PlanningError("decision_unverified")

    def _resolve(self, reference: str) -> Artifact:
        artifact = self._artifact(reference)
        if not reference.strip() or artifact is None:
            raise PlanningError("unknown_artifact")
        return artifact

    def _digest(self, artifact: Artifact, parents: tuple[Endorsement, ...]) -> str:
        if parents:
            scope = self._resolve(parents[0].artifact_id)
            if (
                artifact.kind != scope.kind
                or artifact.outcome != scope.outcome
                or artifact.refs != scope.refs
                or artifact.issues != scope.issues
            ):
                raise PlanningError("scope_changed")
        digest = digest_of(self._binding, artifact, parents)
        # Re-hash the exact bytes at every guard. Reuse the Markdown parse only for
        # an identical digest (including policy) in this authenticated session.
        if self._checked_sections.get(artifact.stage) != digest:
            check_sections(artifact, self._templates)
            self._checked_sections[artifact.stage] = digest
        return digest

    def _current_chain(self, stored: Chain) -> Chain:
        """Retain the verified prefix. Changed inputs invalidate all dependent approvals."""
        prior: tuple[Endorsement, ...] = ()
        try:
            for parent in stored.approvals:
                source = self._resolve(parent.artifact_id)
                if parent.stage != source.stage or parent.digest != self._digest(source, prior):
                    return Chain(prior, last_rejection=stored.last_rejection)
                self._proof(Ruling(parent.stage, parent.digest, "approve", parent.decision_id))
                prior = (*prior, parent)
            if stored.draft:
                doc = self._resolve(stored.draft.artifact_id)
                if (
                    doc.stage != stored.draft.stage
                    or self._digest(doc, prior) != stored.draft.digest
                ):
                    return Chain(prior, last_rejection=stored.last_rejection)
        except PlanningError:
            return Chain(prior, last_rejection=stored.last_rejection)
        return stored

    def _next(self, state: Chain) -> str | None:
        if not state.approvals:
            return "scope"
        stages = route(self._resolve(state.approvals[0].artifact_id).kind)
        return stages[len(state.approvals)] if len(state.approvals) < len(stages) else None

    def _actions(self, state: Chain) -> tuple[tuple[str, ...], DeliveryGap | None]:
        permitted = self._permissions(self._binding)
        actions = ["submit_plan"]
        if state.draft:
            actions.append("decide_plan")
        gap = None
        if "create" in permitted and self._next(state) is None:
            gap = delivery_gap(self._resolve(state.approvals[-1].artifact_id).delivery)
            if not gap:
                actions.append("create")
        return tuple(a for a in actions if a in permitted), gap

    def _sign(self, version: int, state: Chain, actions: tuple[str, ...], expiry: int) -> str:
        b = self._binding
        fields = (
            b.project,
            b.key,
            b.principal,
            b.role,
            b.epoch,
            b.policy,
            b.generation,
            b.target,
            b.base,
            version,
            asdict(state),
            actions,
            expiry,
        )
        digest = hmac.digest(self._secret, canonical(fields).encode(), "sha256").hex()
        return f"{expiry}.{digest}"

    def _context(self, version: int, state: Chain, token: str, action: str) -> int:
        actions, gap = self._actions(state)
        if action == "create" and gap:
            raise TrackerError(gap.reason)
        if action not in actions:
            raise PlanningError("action_not_allowed")
        raw = token.partition(".")[0]
        if not raw.isascii() or not raw.isdecimal() or len(raw) > 16 or not token.isascii():
            raise PlanningError("stale_context")
        expiry = int(raw)
        expected = self._sign(version, state, actions, expiry)
        if self._controls.clock() >= expiry or not hmac.compare_digest(expected, token):
            raise PlanningError("stale_context")
        return expiry

    def _live(self, expiry: int, client_expiry: int | None) -> None:
        # A fresh native plan cannot renew an older public receipt.
        deadline = expiry if client_expiry is None else min(expiry, client_expiry)
        if not self._controls.clock() < deadline:
            raise PlanningError("stale_context")

    def inspect(self) -> PlanView:
        """Return scoped context without reserving a key or modifying journal records."""
        self._authenticate()
        key = self._binding.key
        with self._journal.locked() as tx:
            self._guard()
            current = tx.read(key)
            state = self._current_chain(Chain.unpack(current.payload))
            pending = tx.pending(key)
            if pending and pending.request.principal != self._binding.principal:
                raise PlanningError("item_busy")
            if "work" in json.loads(current.payload):
                return PlanView(key, current.version, state.approvals, None, None, (), "", None)
            actions, gap = self._actions(state)
            self._guard()
            token = self._sign(
                current.version, state, actions, math.ceil(self._controls.clock() + 300)
            )
            return PlanView(
                key,
                current.version,
                state.approvals,
                state.draft,
                state.approvals[-1].stage if gap else self._next(state),
                actions,
                token,
                pending.request.id if pending else None,
                state.last_rejection,
                gap,
            )

    def _parents(self, chain: Chain, stage: str) -> tuple[Endorsement, ...]:
        for i, parent in enumerate(chain.approvals):
            if parent.stage == stage:
                return chain.approvals[:i]
        if self._next(chain) != stage:
            raise PlanningError("stage_mismatch")
        return chain.approvals

    def digest(self, artifact_id: str) -> str:
        """Preview the digest for the proposed stage against its current parents."""
        self._authenticate()
        with self._journal.locked() as tx:
            self._guard()
            state = self._current_chain(Chain.unpack(tx.read(self._binding.key).payload))
            artifact = self._resolve(artifact_id)
            return self._digest(artifact, self._parents(state, artifact.stage))

    def _advance(self, state: Chain, body: Submission | Ruling) -> Chain:
        if isinstance(body, Submission):
            parents = self._parents(state, body.stage)
            artifact = self._resolve(body.artifact_id)
            if artifact.stage != body.stage or body.digest != self._digest(artifact, parents):
                raise PlanningError("artifact_changed")
            return Chain(parents, body, state.last_rejection)
        draft = state.draft
        if not draft or draft.stage != body.stage or draft.digest != body.digest:
            raise PlanningError("decision_mismatch")
        self._proof(body)
        if body.decision == "request_changes":
            return Chain(state.approvals, last_rejection=body)
        new = Endorsement(body.stage, draft.artifact_id, draft.digest, body.decision_id)
        return Chain((*state.approvals, new), last_rejection=state.last_rejection)

    def bound_to(self, store: Journal, controls: ControlChannel) -> bool:
        return self._journal == store and self._binding == controls.binding

    def permitted(self, action: str) -> bool:
        self._guard()
        return action in self._permissions(self._binding)

    def apply(
        self, call: PlanRequest, *, wire: str = "", client_expiry: int | None = None
    ) -> PlanReceipt:
        """Replay immutable receipts before comparing versions. Never replay their effects."""
        b = self._binding
        self._authenticate()
        if (call.project, call.authority_epoch, call.key) != (b.project, b.epoch, b.key):
            raise PlanningError("authority_mismatch")
        if (
            type(call.contract_version) is not int
            or call.contract_version != VERSION
            or type(call.expected_version) is not int
            or call.expected_version < 0
            or not call.request_id.strip()
            or not isinstance(call.body, (Submission, Ruling))
        ):
            raise PlanningError("invalid_request")
        action = "submit_plan" if isinstance(call.body, Submission) else "decide_plan"
        intent = canonical((VERSION, b.project, b.epoch, b.policy, action, asdict(call.body)))
        if wire:
            intent = canonical({"plan": intent, "wire": wire})
        request = Request(call.request_id, b.key, b.principal, call.expected_version, intent)
        with self._journal.locked() as tx:
            previous = tx.find(request)
            if previous and previous.receipt:
                return PlanReceipt(**json.loads(previous.receipt))
            return self._apply_new(tx, request, call, action, client_expiry)

    def _apply_new(
        self,
        tx: Operations,
        request: Request,
        call: PlanRequest,
        action: str,
        client_expiry: int | None,
    ) -> PlanReceipt:
        self._guard()
        current = tx.read(request.key)
        if "work" in json.loads(current.payload):
            raise PlanningError("already_activated")
        if current.version != request.version:
            raise JournalError("stale_version")
        state = self._current_chain(Chain.unpack(current.payload))
        self._context(current.version, state, call.context_receipt, action)
        updated = self._advance(state, call.body)
        receipt = PlanReceipt(
            request.id,
            request.key,
            current.version + 1,
            call.body.stage,
            call.body.digest,
            "submitted" if isinstance(call.body, Submission) else call.body.decision,
        )
        self._guard()
        if self._current_chain(updated) != updated:
            raise PlanningError("approval_changed")
        expiry = self._context(current.version, state, call.context_receipt, action)
        self._guard()
        self._live(expiry, client_expiry)
        tx.publish(request, canonical(asdict(updated)), canonical(asdict(receipt)))
        return receipt

    @contextmanager
    def creation_lock(self) -> Iterator[tuple[HostBinding, Operations]]:
        """Serialise project allocation and read-back under the planning authority."""
        self._authenticate()
        with self._journal.locked() as tx:
            self._guard()
            if "create" not in self._permissions(self._binding):
                raise PlanningError("action_not_allowed")
            yield self._binding, tx

    def approved_inputs(
        self,
        tx: Operations,
        view: PlanView,
        digest: str,
        request_id: str | None = None,
        *,
        client_expiry: int | None = None,
    ) -> tuple[Artifact, ...]:
        """Resolve and verify the complete chain under the caller's creation lock."""
        self._guard()
        current = tx.read(self._binding.key)
        if "work" in json.loads(current.payload):
            raise PlanningError("already_activated")
        stored = Chain.unpack(current.payload)
        state = self._current_chain(stored)
        if stored != state:
            raise PlanningError("approval_changed")
        if self._next(state) is not None or state.draft:
            raise PlanningError("approval_required")
        pending = tx.pending(view.key)
        if (
            view.key != self._binding.key
            or view.approvals != state.approvals
            or view.draft != state.draft
            or view.version != current.version
            or (
                pending
                and (
                    pending.request.id != request_id
                    or pending.request.principal != self._binding.principal
                )
            )
            or digest != state.approvals[-1].digest
        ):
            raise PlanningError("approval_changed")
        expiry = self._context(current.version, state, view.context_receipt, "create")
        artifacts = []
        for i, approval in enumerate(state.approvals):
            source = self._resolve(approval.artifact_id)
            if approval.digest != self._digest(source, state.approvals[:i]):
                raise PlanningError("approval_changed")
            artifacts.append(source)
        # Artifact resolution may outlive the permission checked by _context.
        if not self.permitted("create"):
            raise PlanningError("action_not_allowed")
        self._live(expiry, client_expiry)
        return tuple(artifacts)

    def authorise_creation(self, view: PlanView, digest: str) -> Artifact:
        """Validate terminal approval. A writer must check again before each effect."""
        with self.creation_lock() as (_, tx):
            return self.approved_inputs(tx, view, digest)[-1]
