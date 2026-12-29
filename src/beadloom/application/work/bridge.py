"""One authenticated workflow service. Callers supply selectors, never an identity."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import hmac
import re
from dataclasses import asdict, dataclass, field
from typing import TYPE_CHECKING, Any

from beadloom.application.work.activation import activate, creation_replay
from beadloom.application.work.allocation import related
from beadloom.application.work.coordinator import Coordinator, check_squash
from beadloom.application.work.inspection import Selection, inspect_work
from beadloom.application.work.item import Item
from beadloom.application.work.plan_model import canonical
from beadloom.application.work.policy import instructions, read_policy
from beadloom.application.work.project_model import identifier
from beadloom.application.work.project_records import snapshot_report
from beadloom.application.work.projection import WorkingFiles, active, digest
from beadloom.application.work.protection import read_phase
from beadloom.application.work.protocol import OWNERS, effects
from beadloom.application.work.resume import confirmed_snapshot
from beadloom.application.work.role_graph import verified_graph
from beadloom.application.work.snapshot import resolve_item
from beadloom.application.work.tracker import (
    AcceptedElsewhereError,
    PartialOperationError,
    SnapshotConflictError,
    TrackerError,
)
from beadloom.application.work.transfer import Transfers, completion_guard
from beadloom.application.work.wire import (
    PLANNING,
    ROLE_ACTIONS,
    assignment_command,
    creation_body,
    envelope,
    input_hint,
    original,
    plan_request,
    public_action,
    receipt,
    role_command,
)
from beadloom.infrastructure.work_host.journal import JournalError

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from beadloom.application.work.acceptance import GateSource, ProtectedHead
    from beadloom.application.work.plan_model import PlanView
    from beadloom.application.work.planning import Planner
    from beadloom.application.work.protection import ControlChannel, Squash
    from beadloom.application.work.role_model import Wave
    from beadloom.application.work.tracker import WorkflowPorts
    from beadloom.application.work.transfer_model import TaskView, Workspaces
    from beadloom.infrastructure.work_host.journal import Journal, Operation


@dataclass
class _Snapshot:
    data: dict[str, Any]
    plan: PlanView | None = None
    worker: Transfers | None = None
    task: TaskView | None = None
    coordinator: Coordinator | None = None
    wave: Wave | None = None
    recovery: dict[str, Any] | None = None
    verified: Squash | None = None


@dataclass(frozen=True)
class WorkHost:
    """Provisioned by a trusted launcher for one project, key and authenticated actor.

    The secret is shared by the host adapters, outside the project. Public
    receipts bind the named read facts. Native tickets never cross this boundary.
    """

    journal: Journal
    controls: ControlChannel
    ports: WorkflowPorts
    secret: bytes = field(repr=False)
    planner: Planner | None = None
    rooms: Workspaces | None = None
    gate: GateSource | None = None
    remote: Callable[[], ProtectedHead | None] | None = None
    maintainer: bool = False

    def _guard(self, root: Path, phase: ControlChannel | None = None) -> Squash | None:
        b = self.controls.binding
        if root.resolve() != b.root or not isinstance(self.secret, bytes) or len(self.secret) < 32:
            raise TrackerError("binding_mismatch")
        _, proof = completion_guard(self.journal, phase or self.controls)
        if proof:
            with self.journal.locked() as tx:
                item = Item.unpack(tx.read(b.key).payload)
                if not item or item.tracker_id != self.ports.tracker.identity:
                    raise TrackerError("binding_mismatch")
                check_squash(tx, item, proof, self.ports.tracker)
        if self.planner and not self.planner.bound_to(self.journal, self.controls):
            raise TrackerError("binding_mismatch")
        return proof

    def _permitted(self, action: str) -> bool:
        if self.controls.readback is not None and action != "complete":
            return False
        if action in PLANNING:
            return self.planner is not None and self.planner.permitted(action)
        roles = self.ports.roles
        internal = "rework" if action == "return_for_changes" else action
        return roles is not None and roles.permit(self.controls.binding, internal) is True

    def _load(self, selector: Selection) -> tuple[_Snapshot, Item | None, Operation | None]:
        b = self.controls.binding
        if selector.key and selector.key != b.key:
            raise TrackerError("binding_mismatch")
        with self.journal.locked() as tx:
            state = tx.read(b.key)
            pending = tx.pending(b.key)
            item = Item.unpack(state.payload)
            if pending and pending.request.principal != b.principal:
                raise TrackerError("item_busy")
            resume = original(pending, b.role) if pending else None
            if item:
                if (
                    item.tracker_id != self.ports.tracker.identity
                    or item.policy != b.policy
                    or item.base != b.base
                ):
                    raise TrackerError("binding_mismatch")
                if selector.task and (
                    selector.task not in item.claims or (b.task and b.task != selector.task)
                ):
                    raise TrackerError("binding_mismatch")
            else:
                rows = self.ports.tracker.read()
                if selector.task:
                    key, assigned = resolve_item(rows, b.project, None, selector.task)
                    if (
                        not pending
                        or key != b.key
                        or assigned[selector.task].operation != pending.token
                    ):
                        raise TrackerError("binding_mismatch")
                if not pending and related(rows, b.key):
                    raise TrackerError("unbound_work_item")
            data: dict[str, Any] = {
                "contract_version": 1,
                "outcome": "ok",
                "trust": "managed",
                "project": b.project,
                "authority_epoch": b.epoch,
                "key": b.key,
                "policy_digest": b.policy,
                "version": state.version,
                "role": b.role,
                "base": b.base,
                "pending_request": pending.request.id if pending else None,
                "effects": effects(pending.effects) if pending else [],
                "may_close": False,
                "controls": dict.fromkeys(("transitions", "integration", "isolation"), "pass"),
                "missing": [name for name, proof in pending.effects if not proof]
                if pending
                else [],
            }
            return _Snapshot(data, recovery=resume), item, pending

    def _planning(self, view: _Snapshot) -> tuple[str, ...]:
        planner = self.planner
        if not planner:
            raise TrackerError("missing_capability")
        plan = planner.inspect()
        if plan.version != view.data["version"]:
            raise TrackerError("stale_version")
        view.plan = plan
        view.data.update(
            next_stage=plan.next_stage,
            draft=asdict(plan.draft) if plan.draft else None,
            approvals=[asdict(v) for v in plan.approvals],
            last_rejection=asdict(plan.last_rejection) if plan.last_rejection else None,
        )
        if view.recovery:
            if view.recovery["action"] != "create":
                raise TrackerError("item_busy")
            return ("create",)
        if plan.delivery_gap:
            view.data.update(
                missing=[plan.delivery_gap.field], delivery_error=plan.delivery_gap.reason
            )
        if "create" in plan.actions:
            approved = plan.approvals[-1].digest
            source = planner.authorise_creation(plan, approved)
            view.data["approved_input"] = creation_body(
                source, self.controls.binding.base, approved
            )
        return plan.actions

    def _work(
        self, view: _Snapshot, item: Item, selector: Selection, phase: ControlChannel
    ) -> tuple[str, ...]:
        b = self.controls.binding
        if not self.rooms or not self.ports.roles:
            raise TrackerError("role_source_required")
        data = view.data
        possible: list[str] = []
        data.update(
            tasks=item.created.tasks,
            type=item.approval.work_type,
            approval=item.approval.reference,
            refs=sorted({r for a in item.approval.assignments for r in a.refs}),
            assignments=[asdict(a) for a in item.approval.assignments],
            candidate=item.candidate,
            review_round=item.round,
            goal=item.approval.goal,
            acceptance=item.approval.acceptance,
            decisions=[asdict(v) for v in item.approval.decisions],
            constraints=item.approval.constraints,
            roadmap_outcome=item.approval.outcome,
            allowed_paths=item.approval.allowed_paths,
            required_checks=item.approval.required_checks,
            documents=dict(item.approval.documents),
        )
        if b.role == "review":
            required = item.required_resolutions(b.task)
            own = {
                finding
                for event in item.history
                if event.action == "request_changes"
                and event.subject.task == b.task
                and event.subject.principal == b.principal
                for finding in event.findings
            }
            data["required_resolutions"] = [ref for ref in required if ref in own]
        role_pending = view.recovery and view.recovery["action"] in ROLE_ACTIONS
        control = b.role == "coordinator" and not b.task
        if not control and (not b.task or b.task not in item.claims):
            raise TrackerError("binding_mismatch")
        if control:
            rejection = item.current("request_changes")
            anchor = (
                rejection[-1].subject.task
                if rejection
                else item.created.tasks.get("parent") or sorted(item.claims)[-1]
            )
            task = selector.task or anchor
            if task != anchor:
                raise TrackerError("binding_mismatch")
        else:
            assert b.task is not None
            task = b.task
        claim = item.claims[task]
        blockers = item.blockers(task)
        data.update(
            status="closed" if claim.closed else "in_progress" if claim.owner else "open",
            blockers=list(blockers),
            task=task,
            claim_version=claim.generation,
            checkpoint_number=claim.checkpoint,
            owner=claim.owner,
            offered_to=claim.offered_to,
        )
        if not control and not role_pending:
            worker = Transfers(
                self.journal, self.controls, self.ports, self.rooms, maintainer=self.maintainer
            )
            task_view = worker.inspect()
            if task_view.version != data["version"]:
                raise TrackerError("stale_version")
            view.task = task_view
            view.worker = worker
            possible.extend(task_view.actions)
            data.update(
                record_digest=task_view.record_digest, rework_findings=task_view.rework_findings
            )
            # New assignments and rework need the measured diff before claiming.
            # Do not expose implementer identities or another role's progress.
            proof = task_view.measured
            if proof is not None and not view.recovery:
                data.update(
                    changed_paths=list(proof.changed_paths),
                    evidence=[asdict(result) for result in proof.evidence],
                    pending=dict(proof.pending),
                )
            # A maintainer can recover the verified seal. The author narrative
            # is reserved for the owner and the named recipient.
            if (
                claim.checkpoint
                and claim.revision == item.candidate
                and not view.recovery
                and b.principal in (claim.owner, claim.offered_to)
            ):
                safe = confirmed_snapshot(
                    b.root, read_policy(b.root), worker.reader(), key=b.key, task=task
                )
                for key in (
                    "checkpoint",
                    "evidence",
                    "pending",
                    "changed_paths",
                    "issues",
                    "unresolved_issues",
                    "next",
                ):
                    if key in safe:
                        data[key] = safe[key]
        if (
            control
            or role_pending
            or (
                not view.recovery
                and claim.owner == b.principal
                and not claim.offered_to
                and claim.checkpoint
                and claim.revision == item.candidate
                and not claim.blockers
                and not blockers
            )
        ):
            coordinator = Coordinator(
                self.journal,
                self.controls,
                self.ports,
                self.rooms,
                gate=self.gate,
                remote=self.remote,
            )
            wave = coordinator._inspect(phase)
            if wave.version != data["version"]:
                raise TrackerError("stale_version")
            view.coordinator = coordinator
            view.wave = wave
            possible.extend(
                public_action(action) for action in wave.actions if public_action(action) in OWNERS
            )
            if control:
                data.update(
                    item_status="completed" if item.completion else "open",
                    document_checks=[
                        {
                            "candidate": event.subject.candidate,
                            "rule": proof.rule,
                            "reference": proof.reference if identifier(proof.reference) else None,
                            "result": proof.result,
                        }
                        for event in item.current("finish_role")
                        if event.subject.role == "tech-writer"
                        for proof in event.evidence
                        if proof.rule in {"documents.refs", "documents.check"}
                    ],
                    ready=wave.ready,
                    active=wave.active,
                    blocked=wave.blocked,
                    finished=wave.finished,
                    verification_owner=wave.owner,
                    issues=wave.issues,
                    repairs=[
                        {
                            "candidate": attempt.subject.candidate,
                            "refs": attempt.refs,
                            "evidence": [
                                {"reference": p.reference, "rule": p.rule, "result": p.result}
                                for p in attempt.evidence
                            ],
                        }
                        for attempt in wave.repairs
                    ],
                    reviews=[
                        {
                            "request": r.request,
                            "decision": r.action,
                            "reviewer": r.subject.principal,
                            "refs": r.refs,
                            "evidence_ids": [
                                e.reference for e in r.evidence if identifier(e.reference)
                            ],
                            "findings": r.findings,
                            "round": r.subject.round,
                            "candidate": r.subject.candidate,
                        }
                        for r in wave.reviews
                    ],
                )
        if blockers and not control:
            data["next"] = [
                "Wait for the listed predecessors to finish, then inspect this task again."
            ]
        return tuple(possible)

    def _snapshot(self, selector: Selection, first: Squash | None) -> _Snapshot:
        phase = read_phase(self.controls, first)
        view, item, pending = self._load(selector)
        b = self.controls.binding
        creator_read = bool(item and self.planner and not b.task and b.role == "explore")
        if item and creator_read:
            if item.creator != b.principal or pending or not self._permitted("create"):
                raise TrackerError("binding_mismatch")
            verified_graph(self.ports.tracker, b.project, item)
            view.data.update(
                tasks=item.created.tasks,
                candidate=item.candidate,
                phase="activated",
                dependencies=item.dependencies(),
                documents=item.created.documents,
                goal=item.approval.goal,
                roadmap_outcome=item.approval.outcome,
                next=["inspect_assignment"],
            )
            names: tuple[str, ...] = ()
        else:
            names = self._work(view, item, selector, phase) if item else self._planning(view)
        actions = [name for name in names if name in OWNERS and self._permitted(name)]
        if view.recovery:
            if view.recovery["action"] not in actions:
                raise TrackerError("action_not_allowed")
            actions = [view.recovery["action"]]
        policy = read_policy(b.root)
        if policy.digest != b.policy or policy.project != b.project:
            raise TrackerError("policy_changed")
        if item and not pending:
            files = WorkingFiles(b.root, policy.root, b.key)
            paths = files.bindings(
                item,
                include_active=b.role != "review" and not self.maintainer,
            )
            if view.data.get("phase") == "activated":
                for kind, expected in item.approval.documents:
                    body = files.read(kind)
                    if body is None or digest(body) != expected:
                        raise TrackerError("approval_changed")
                if files.read("ACTIVE") != active(item):
                    raise TrackerError("document_conflict")
            else:
                view.data["document_paths"] = paths
        entries = {OWNERS[a] for a in actions}
        if b.role == "coordinator":
            entries.add("coordinator")
        elif b.role == "explore":
            entries.add("task-init")
        view.data.update(instructions(policy, b.role, entries))
        if "checkpoint" in actions:
            view.data["proposed_destinations"] = (
                [name for name, _ in pending.effects]
                if pending
                else ["comment", "records", "active"]
            )
        view.data["commands"] = {
            a: f"beadloom flow {OWNERS[a]} --request - --json" for a in actions
        }
        view.data["allowed_actions"] = actions
        view.data.setdefault("next", actions)
        self._guard(b.root, phase)
        with self.journal.locked() as tx:
            if tx.read(b.key).version != view.data["version"] or pending != tx.pending(b.key):
                raise TrackerError("stale_version")
            if item and (
                not pending or (view.recovery and view.recovery["action"] in ROLE_ACTIONS)
            ):
                current = snapshot_report(self.ports.records, self.controls, phase, tx, b.key)
                if view.data.get("record_digest", current.digest) != current.digest:
                    raise TrackerError("stale_context")
                view.data.update(
                    record_digest=current.digest,
                    issues=current.numbers,
                    unresolved_issues=current.blocking,
                )
                if (
                    not pending
                    and b.role == "dev"
                    and b.task
                    and not self.maintainer
                    and (actions or item.claims[b.task].owner == b.principal)
                ):
                    view.data["issue_records"] = [asdict(record) for record in current.records]
        if phase is not self.controls:
            # Bracket the entire local snapshot with independent forge observations.
            last = self._guard(b.root)
            if not last or not last.matches(first):
                raise TrackerError("protection_changed")
            if "complete" in actions:
                if not item or not view.coordinator:
                    raise TrackerError("binding_mismatch")
                view.coordinator._confirm_access(item, pending, last)
            else:
                completion_guard(self.journal, read_phase(self.controls, last))
            view.verified = last
        elif item:
            # The report can stay identical while a grant or action is revoked.
            if (creator_read and not self._permitted("create")) or any(
                not self._permitted(name) for name in actions
            ):
                raise TrackerError("not_authorised")
            self._guard(b.root)
        if item or phase is not self.controls:
            # A concurrent confirmation can change only the pending effects,
            # leaving the sealed prefix and the visible item version intact.
            with self.journal.locked() as tx:
                if tx.read(b.key).version != view.data["version"] or pending != tx.pending(b.key):
                    raise TrackerError("stale_version")
        return view

    def _ticket(self, view: _Snapshot, expiry: int) -> str:
        b = self.controls.binding
        fields = (
            b.principal,
            b.role,
            b.generation,
            b.claim,
            b.task,
            b.target,
            self.ports.tracker.identity,
            expiry,
            view.data,
        )
        token = f"{expiry}." + hmac.digest(self.secret, canonical(fields).encode(), "sha256").hex()
        if "accept" in view.data["allowed_actions"]:
            token += "." + self._offer_proof(
                token, view.data["version"], input_hint("accept", view.data)
            )
        return token

    def _offer_proof(self, ticket: str, version: int, inputs: dict[str, Any]) -> str:
        # Keep a verifiable binding to the offered checkpoint after its signed
        # view has advanced. This suffix alone can never authorise an effect.
        b = self.controls.binding
        fields = (
            "accept",
            ticket,
            b.project,
            b.epoch,
            b.policy,
            b.key,
            b.task,
            b.role,
            b.principal,
            b.generation,
            b.claim,
            b.target,
            self.ports.tracker.identity,
            version,
            inputs,
        )
        return hmac.digest(self.secret, canonical(fields).encode(), "sha256").hex()

    def _check_competing_accept(self, body: dict[str, Any]) -> None:
        b = self.controls.binding
        token = body["context_receipt"]
        version = body["expected_version"]
        if (
            not b.task
            or b.claim != body["expected_claim_version"]
            or not re.fullmatch(r"[0-9]{1,16}\.[a-f0-9]{64}\.[a-f0-9]{64}", token)
        ):
            return
        ticket, _, proof = token.rpartition(".")
        if int(ticket.partition(".")[0]) <= self.controls.clock() or not hmac.compare_digest(
            proof, self._offer_proof(ticket, version, body["input"])
        ):
            return
        with self.journal.locked() as tx:
            state = tx.read(b.key)
            item = Item.unpack(state.payload)
            if (
                state.version != version + 1
                or tx.pending(b.key)
                or not item
                or item.policy != b.policy
                or item.base != b.base
                or item.candidate != b.candidate
                or b.task not in item.claims
            ):
                return
            claim = item.claims[b.task]
            if (
                claim.owner != b.principal
                or claim.generation != body["expected_claim_version"] + 1
                or claim.checkpoint != body["input"]["checkpoint"]
                or claim.lease == b.generation
                or claim.offered_to
                or claim.closed
            ):
                return
            verified_graph(self.ports.tracker, b.project, item)
            self._guard(b.root)
            if self._permitted("accept"):
                raise AcceptedElsewhereError(b.principal, state.version)

    def _protected_checks(
        self, candidate: str, verified: Squash | None = None
    ) -> list[dict[str, str]]:
        """Report current, pinned provider results without issuing proof of acceptance."""
        b = self.controls.binding
        if self.controls.readback is not None:
            proof = verified or self._guard(b.root)
            if not proof or proof.certificate.candidate != candidate:
                raise TrackerError("protection_changed")
            return [asdict(check) for check in proof.verified.checks]
        policy = self.controls.integration()
        if (
            not policy
            or policy.observation.subject != b
            or policy.target != b.target
            or policy.head != b.base
            or policy.bypass
            or (b.check, b.verifier) not in policy.required
        ):
            raise TrackerError("protection_unavailable")
        try:
            head = self.remote() if self.remote else None
        except (OSError, RuntimeError, ValueError):
            head = None
        checks = head.checks if head and (head.base, head.candidate) == (b.base, candidate) else ()
        results = []
        for name, issuer in policy.required:
            matches = [check for check in checks if check.name == name]
            outcome = "pending"
            if (
                name.strip()
                and issuer.strip()
                and len(matches) == 1
                and matches[0].candidate == candidate
                and matches[0].issuer == issuer
                and matches[0].outcome in {"success", "failure", "failed", "cancelled", "skipped"}
            ):
                outcome = matches[0].outcome
            results.append(
                {"name": name, "issuer": issuer, "candidate": candidate, "outcome": outcome}
            )
        self._guard(b.root)
        return results

    def inspect(self, root: Path, selector: Selection) -> dict[str, object]:
        if not selector.key and not selector.task:
            try:
                self._guard(root)
            except TrackerError as exc:
                # A missing control blocks work, but the live audience may still
                # inspect the bound policy. Never downgrade a revoked session.
                if (
                    not re.fullmatch(
                        r"(transitions|integration|isolation)_(failed|unverified)", str(exc)
                    )
                    or self.controls.current() != self.controls.binding
                    or (self.planner and not self.planner.bound_to(self.journal, self.controls))
                ):
                    raise
                preview = inspect_work(root, selector, controls=self.controls)
                gaps = preview.get("control_gaps")
                if not isinstance(gaps, dict) or str(exc) not in gaps.values():
                    raise
                return preview
            return inspect_work(root, selector, tracker=lambda _: (), controls=self.controls) | {
                "authority_epoch": self.journal.epoch,
                "enrolment": "verified",
            }
        first = self._guard(root)
        view = self._snapshot(selector, first)
        data = view.data
        report = data | {"entry": selector.entry, "enrolment": "verified"}
        if "item_status" in data:
            # Final checks are mutable observations. Completion independently
            # verifies them again on the current head inside the guarded write.
            report["protected_checks"] = self._protected_checks(data["candidate"], view.verified)
        report.setdefault(
            "phase", data.get("next_stage") or ("assignment" if "task" in data else "planning")
        )
        if selector.target:
            report["impact_argv"] = ["beadloom", "impact", "--section", "--", selector.target]
        if data["allowed_actions"]:
            token = self._ticket(view, int(self.controls.clock()) + 300)
            common = {
                "contract_version": 1,
                "project": data["project"],
                "authority_epoch": data["authority_epoch"],
                "expected_version": data["version"],
                "context_receipt": token,
            }
            if "task" in data:
                common.update(task=data["task"], expected_claim_version=data["claim_version"])
            requests = (
                {
                    name: {**common, "action": name, "input": input_hint(name, data)}
                    for name in data["allowed_actions"]
                }
                if not view.recovery
                else {view.recovery["action"]: {**view.recovery, "context_receipt": token}}
            )
            report.update(context_receipt=token, requests=requests)
        return report

    def _prior(self, body: dict[str, Any]) -> Operation | None:
        b = self.controls.binding
        with self.journal.locked() as tx:
            prior = tx.recorded(b.key, b.principal, body["request_id"])
            if body["action"] == "create":
                item = Item.unpack(tx.read(b.key).payload)
                if item:
                    return creation_replay(
                        tx,
                        b,
                        item,
                        self.ports.tracker.identity,
                        body["input"]["approved_plan_digest"],
                        body["request_id"],
                        envelope(body, b.role),
                    )
            if prior and original(prior, b.role) != {
                k: v for k, v in body.items() if k != "context_receipt"
            }:
                raise TrackerError("intent_mismatch")
            return prior

    def apply(self, root: Path, body: dict[str, Any]) -> dict[str, object]:
        first = self._guard(root)
        b = self.controls.binding
        name = body["action"]
        if (
            body["project"] != b.project
            or body["authority_epoch"] != b.epoch
            or (name in PLANNING and body["input"]["key"] != b.key)
            or (b.task and body.get("task") != b.task)
        ):
            raise TrackerError("authority_mismatch")
        if not self._permitted(name):
            raise TrackerError("action_not_allowed")
        prior = self._prior(body)
        if prior and prior.receipt:
            return receipt(prior, body)
        try:
            return self._apply(body, first)
        except (JournalError, TrackerError) as exc:
            if name == "accept" and str(exc) in {"stale_version", "stale_claim"}:
                self._check_competing_accept(body)
            raise

    def _apply(self, body: dict[str, Any], first: Squash | None) -> dict[str, object]:
        name = body["action"]
        selector = (
            Selection(task=body["task"])
            if "task" in body
            else Selection(key=self.controls.binding.key)
        )
        view = self._snapshot(selector, first)
        if view.recovery and body["request_id"] != view.recovery["request_id"]:
            raise TrackerError("item_busy")
        version = view.data["version"]
        if body["expected_version"] != version:
            raise SnapshotConflictError("stale_version", version)
        if body.get("expected_claim_version") != view.data.get("claim_version"):
            raise SnapshotConflictError("stale_claim", version)
        if name not in view.data["allowed_actions"]:
            raise TrackerError("action_not_allowed")
        token = body["context_receipt"]
        raw = token.partition(".")[0]
        if (
            not raw.isdecimal()
            or len(raw) > 16
            or int(raw) <= self.controls.clock()
            or not hmac.compare_digest(token, self._ticket(view, int(raw)))
        ):
            raise SnapshotConflictError("stale_context", version)
        try:
            self._execute(view, body, int(raw))
        except PartialOperationError:
            raise
        except Exception as exc:
            # Even an unexpected provider error can arrive after an external
            # effect. Only the matching journal entry can disambiguate it.
            recorded = self._prior(body)
            if not recorded:
                raise
            if recorded.receipt:
                return receipt(recorded, body)
            raise PartialOperationError(
                body["request_id"],
                tuple(k for k, v in recorded.effects if v is not None),
                tuple(k for k, v in recorded.effects if v is None),
            ) from exc
        committed = self._prior(body)
        if not committed:
            raise TrackerError("unconfirmed_effects")
        return receipt(committed, body)

    def _execute(self, view: _Snapshot, body: dict[str, Any], client_expiry: int) -> None:
        action = body["action"]
        fields = body["input"]
        request_id = body["request_id"]
        wire = envelope(body, self.controls.binding.role)
        if view.plan and self.planner:
            if action == "create":
                if not view.recovery and fields != view.data["approved_input"]:
                    raise TrackerError("intent_mismatch")
                activate(
                    self.planner,
                    view.plan,
                    fields["approved_plan_digest"],
                    request_id,
                    self.ports,
                    wire=wire,
                    client_expiry=client_expiry,
                )
            else:
                self.planner.apply(
                    plan_request(body, view.plan.context_receipt),
                    wire=wire,
                    client_expiry=client_expiry,
                )
        elif action in ROLE_ACTIONS and view.coordinator and view.wave:
            view.coordinator.apply(
                view.wave,
                role_command(action, fields),
                request_id,
                wire=wire,
                client_expiry=client_expiry,
            )
        elif view.worker and view.task:
            view.worker._apply(
                view.task,
                assignment_command(action, fields),
                request_id,
                wire=wire,
                client_expiry=client_expiry,
            )
        else:
            raise TrackerError("action_not_allowed")
