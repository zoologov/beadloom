"""Create one recoverable assignment graph from a verified terminal plan."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import json
from dataclasses import replace
from typing import TYPE_CHECKING

from beadloom.application.work.allocation import Allocation, related
from beadloom.application.work.authority import Approval, AssignmentSpec
from beadloom.application.work.item import Claim, Creation, Item
from beadloom.application.work.plan_model import canonical
from beadloom.application.work.policy import read_policy
from beadloom.application.work.projection import WorkingFiles, active, digest
from beadloom.application.work.records import check_graph
from beadloom.application.work.tracker import EFFECT_FAILURES, ProjectChange, TrackerError, partial
from beadloom.application.work.wire import recovery_wire
from beadloom.doc_sync.axes_section import read_axes_section
from beadloom.infrastructure.work_host.journal import Request
from beadloom.infrastructure.work_host.tree import validate_paths

if TYPE_CHECKING:
    from collections.abc import Callable

    from beadloom.application.work.plan_model import Artifact, PlanView
    from beadloom.application.work.planning import Planner
    from beadloom.application.work.protection import HostBinding
    from beadloom.application.work.tracker import WorkflowPorts
    from beadloom.infrastructure.work_host.journal import Absent, Operation, Operations


def _validate(binding: HostBinding, plan: Artifact, documents: dict[str, bytes]) -> None:
    delivery = plan.delivery
    if (
        not delivery
        or not delivery.goal.strip()
        or not delivery.acceptance
        or not delivery.allowed_paths
        or not delivery.required_checks
    ):
        raise TrackerError("delivery_missing")
    checks = delivery.required_checks
    if any(not isinstance(name, str) or not name or name != name.strip() for name in checks):
        raise TrackerError("invalid_test_evidence")
    if len(set(checks)) != len(checks):
        raise TrackerError("duplicate_test")
    validate_paths(delivery.allowed_paths)
    for body in documents.values():
        body.decode("utf-8")
    section = read_axes_section(
        documents["BRIEF" if plan.stage == "brief" else "RFC"].decode("utf-8")
    )
    if (
        not section
        or not set(plan.refs) <= {a.node for a in section.kept}
        or any(a.node in plan.refs and not a.in_scope for a in section.axes)
    ):
        raise TrackerError("scope_conflict")
    if check_graph(binding.root, list(plan.refs))["status"] != "indexed":
        raise TrackerError("unresolved_refs")


class _Activation:
    def __init__(
        self,
        binding: HostBinding,
        plan: Artifact,
        documents: dict[str, bytes],
        request: Request,
        approved: str,
        reference: str,
        ports: WorkflowPorts,
    ) -> None:
        self.binding = binding
        self.plan = plan
        self.specifications = documents
        self.request = request
        self.digest = approved
        self.reference = reference
        self.ports = ports
        self.graph = Allocation(ports.tracker, binding.project, plan)
        policy = read_policy(binding.root)
        self.files = WorkingFiles(binding.root, policy.root, binding.key)
        self.change = ProjectChange(
            binding.project,
            binding.key,
            plan.outcome,
            plan.issues,
            "create",
            candidate=binding.base,
        )
        self.steps = (("parent",) if self.graph.full else ()) + (
            "graph",
            *documents,
            "records",
            "active",
        )

    def preflight(self, retry: bool) -> None:
        _validate(self.binding, self.plan, self.specifications)
        for kind in ("PRD", "RFC", "CONTEXT", "PLAN", "BRIEF"):
            current = self.files.read(kind)
            if current is not None and current != self.specifications.get(kind):
                raise TrackerError("document_conflict")
        if not retry and self.files.read("ACTIVE") is not None:
            raise TrackerError("document_conflict")
        existing = related(self.ports.tracker.read(), self.binding.key)
        if existing and not retry:
            raise TrackerError("unbound_work_item")

    def item(self, token: str) -> Item:
        ids, _ = self.graph.read(token)
        if set(ids) != set(self.graph.nodes):
            raise TrackerError("incomplete_graph")
        delivery = self.plan.delivery
        if delivery is None:
            raise TrackerError("delivery_missing")
        approval = Approval(
            reference=self.reference,
            work_type=self.plan.kind,
            goal=delivery.goal,
            acceptance=delivery.acceptance,
            decisions=delivery.decisions,
            documents=tuple((name, digest(data)) for name, data in self.specifications.items()),
            assignments=tuple(
                AssignmentSpec(
                    ids[key], key, node.role, node.refs, tuple(ids[d] for d in node.depends_on)
                )
                for key, node in self.graph.nodes.items()
            ),
            allowed_paths=delivery.allowed_paths,
            constraints=delivery.constraints,
            required_checks=delivery.required_checks,
            outcome=self.plan.outcome,
            issues=self.plan.issues,
        )
        paths = tuple(
            f"{self.files.folder}/{kind}.md" for kind in (*self.specifications, "ACTIVE")
        )
        created = Creation(self.binding.key, self.request.version + 1, self.digest, ids, paths)
        return Item(
            created,
            token,
            self.ports.tracker.identity,
            self.binding.principal,
            self.binding.policy,
            self.binding.base,
            self.binding.base,
            approval,
            {task: Claim() for task in ids.values()},
            creation_request=self.request.id,
        )

    def run(self, tx: Operations, check: Callable[[], bool]) -> Creation:
        if not tx.pending(self.request.key):
            self.ports.records.preflight(tx, self.change)

        def records(token: str) -> ProjectChange:
            return replace(self.change, tasks=tuple(sorted(self.item(token).claims)))

        def observe(token: str, name: str) -> str | Absent | None:
            if name in ("parent", "graph"):
                return self.graph.observe(token, name)
            if name == "records":
                return self.ports.records.observe(tx, token, records(token))
            if name == "active":
                return self.files.observe("ACTIVE", active(self.item(token)))
            return self.files.observe(name, self.specifications[name])

        def write(token: str, name: str) -> None:
            if self.ports.settled(token) is not True:
                raise TrackerError("earlier_writer_unknown")
            if name in ("parent", "graph"):
                self.graph.write(token, name, check)
            elif name == "records":
                change = records(token)
                if check() is not True:
                    raise TrackerError("authority_lost")
                self.ports.records.publish(tx, token, change, check)
            else:
                # Building ACTIVE also awaits the tracker. Validate after that read.
                kind = "ACTIVE" if name == "active" else name
                body = active(self.item(token)) if name == "active" else self.specifications[name]
                if check() is not True:
                    raise TrackerError("authority_lost")
                self.files.publish(kind, body)

        operation = tx.recover(
            self.request, self.steps, authorise=check, observe=observe, write=write
        )
        item = self.item(operation.token)
        for name, proof in operation.effects:
            if observe(operation.token, name) != proof:
                raise TrackerError("effect_conflict")
        state = tx.read(self.binding.key)
        tx.commit(
            self.request,
            item.pack(state.payload),
            item.allocation_receipt(),
            authorise=check,
        )
        return item.created


def _intent(binding: HostBinding, tracker: str, approved: str, wire: str) -> str:
    intent = canonical(
        ("create", binding.project, binding.epoch, binding.policy, binding.base, tracker, approved)
    )
    return canonical({"activation": intent, "wire": wire}) if wire else intent


def creation_replay(
    tx: Operations,
    binding: HostBinding,
    item: Item,
    tracker: str,
    approved: str,
    request_id: str,
    wire: str,
) -> Operation:
    """Match the original committed allocation. Only the transport ID may differ."""
    if (
        item.tracker_id != tracker
        or item.creator != binding.principal
        or item.policy != binding.policy
        or item.base != binding.base
        or item.created.key != binding.key
        or item.created.digest != approved
        or not item.creation_request
    ):
        raise TrackerError("intent_mismatch")
    current = tx.recorded(binding.key, binding.principal, request_id)
    if current and current.request.id != item.creation_request:
        raise TrackerError("intent_mismatch")
    if wire:
        saved = json.loads(wire)
        if saved["request"]["request_id"] != request_id:
            raise TrackerError("intent_mismatch")
        saved["request"]["request_id"] = item.creation_request
        wire = canonical(saved)
    prior = tx.find(
        Request(
            item.creation_request,
            binding.key,
            binding.principal,
            item.created.version - 1,
            _intent(binding, tracker, approved, wire),
        )
    )
    if not prior or prior.token != item.operation or prior.receipt != item.allocation_receipt():
        raise TrackerError("intent_mismatch")
    return prior


def activate(
    planner: Planner,
    view: PlanView,
    approved_digest: str,
    request_id: str,
    ports: WorkflowPorts,
    *,
    wire: str = "",
    client_expiry: int | None = None,
) -> Creation:
    """Allocate the graph once. An unverified earlier effect always stops recovery."""
    with planner.creation_lock() as (binding, tx):
        intent = _intent(binding, ports.tracker.identity, approved_digest, wire)
        current = tx.read(binding.key)
        existing = Item.unpack(current.payload)
        if view.key != binding.key or not request_id.strip():
            raise TrackerError("intent_mismatch")
        if existing:
            creation_replay(
                tx, binding, existing, ports.tracker.identity, approved_digest, request_id, wire
            )
            return existing.created
        request = Request(request_id, view.key, binding.principal, view.version, intent)
        previous = tx.find(request)
        try:

            def read_inputs() -> tuple[Artifact, ...]:
                return planner.approved_inputs(
                    tx, view, approved_digest, request_id, client_expiry=client_expiry
                )

            inputs = read_inputs()

            def check() -> bool:
                return read_inputs() == inputs

            docs = {kind: data for item in inputs[1:] for kind, data in item.documents}
            activation = _Activation(
                binding,
                inputs[-1],
                docs,
                request,
                approved_digest,
                view.approvals[-1].decision_id,
                ports,
            )
            activation.preflight(previous is not None)
            return activation.run(tx, check)
        except EFFECT_FAILURES as exc:
            partial(tx, view.key, request_id, exc)
            raise


def resume_activation(planner: Planner, task: str, ports: WorkflowPorts) -> Creation:
    """Recover by one known assignment. The title or a guessed key is never enough."""
    from beadloom.application.work.snapshot import resolve_item

    with planner.creation_lock() as (binding, tx):
        key, items = resolve_item(ports.tracker.read(), binding.project, None, task)
        if key != binding.key:
            raise TrackerError("binding_mismatch")
        pending = tx.pending(key)
        if not pending:
            item = Item.unpack(tx.read(key).payload)
            if (
                not item
                or item.operation != items[task].operation
                or item.tracker_id != ports.tracker.identity
                or task not in item.claims
                or item.creator != binding.principal
            ):
                raise TrackerError("binding_mismatch")
            return item.created
        if (
            pending.token != items[task].operation
            or pending.request.principal != binding.principal
        ):
            raise TrackerError("binding_mismatch")
    view = planner.inspect()
    if not view.approvals or view.pending_request != pending.request.id:
        raise TrackerError("approval_changed")
    return activate(
        planner,
        view,
        view.approvals[-1].digest,
        pending.request.id,
        ports,
        wire=recovery_wire(pending, binding.role),
    )
