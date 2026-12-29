"""Pure planning values and the digest an owner decision must name."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING

from markdown_it import MarkdownIt

from beadloom.application.waves.scope import declared_refs
from beadloom.application.work.authority import Decision
from beadloom.infrastructure.work_host.tree import TreeError, validate_paths

if TYPE_CHECKING:
    from beadloom.application.work.protection import HostBinding

MAX_SPEC_BYTES = 8_388_608

_DOCUMENTS = {
    "scope": ("SCOPE",),
    "prd": ("PRD",),
    "rfc": ("RFC",),
    "context_plan": ("CONTEXT", "PLAN"),
    "brief": ("BRIEF",),
}
_FULL = ("scope", "prd", "rfc", "context_plan")
_SMALL = ("scope", "brief")


class PlanningError(ValueError):
    """Planning cannot advance. Messages are stable reason codes."""


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def route(kind: str) -> tuple[str, ...]:
    if kind in ("epic", "feature"):
        return _FULL
    if kind in ("task", "bug", "chore"):
        return _SMALL
    raise PlanningError("invalid_route")


@dataclass(frozen=True)
class PlanNode:
    key: str
    role: str
    refs: tuple[str, ...]
    depends_on: tuple[str, ...]


@dataclass(frozen=True, kw_only=True)
class Delivery:
    """Structured facts bound to the terminal plan before a task can be allocated."""

    goal: str
    acceptance: tuple[str, ...]
    constraints: tuple[str, ...]
    allowed_paths: tuple[str, ...]
    required_checks: tuple[str, ...]
    decisions: tuple[Decision, ...] = ()


@dataclass(frozen=True, kw_only=True)
class Artifact:
    """Resolved by the host from approved paths, never from a caller-supplied path."""

    key: str
    stage: str
    kind: str
    outcome: str
    refs: tuple[str, ...]
    issues: tuple[int, ...]
    documents: tuple[tuple[str, bytes], ...]
    graph: tuple[PlanNode, ...] = ()
    delivery: Delivery | None = None


@dataclass(frozen=True)
class Submission:
    stage: str
    artifact_id: str
    digest: str


@dataclass(frozen=True)
class Ruling:
    stage: str
    digest: str
    decision: str
    decision_id: str


@dataclass(frozen=True, kw_only=True)
class PlanRequest:
    project: str
    authority_epoch: str
    key: str
    request_id: str
    expected_version: int
    context_receipt: str
    body: Submission | Ruling
    contract_version: int = 1


@dataclass(frozen=True, kw_only=True)
class DecisionProof:
    project: str
    key: str
    stage: str
    digest: str
    decision: str
    owner: str
    reference: str


@dataclass(frozen=True)
class Endorsement:
    stage: str
    artifact_id: str
    digest: str
    decision_id: str


@dataclass(frozen=True)
class PlanReceipt:
    request_id: str
    key: str
    version: int
    stage: str
    digest: str
    outcome: str


@dataclass(frozen=True)
class Chain:
    approvals: tuple[Endorsement, ...] = ()
    draft: Submission | None = None
    last_rejection: Ruling | None = None

    @classmethod
    def unpack(cls, text: str) -> Chain:
        try:
            data = json.loads(text)
            draft = data.get("draft")
            rejection = data.get("last_rejection")
            return cls(
                tuple(Endorsement(**a) for a in data.get("approvals", ())),
                Submission(**draft) if draft is not None else None,
                Ruling(**rejection) if rejection is not None else None,
            )
        except (TypeError, ValueError, AttributeError) as exc:
            raise PlanningError("invalid_journal_state") from exc


@dataclass(frozen=True)
class DeliveryGap:
    field: str
    reason: str


@dataclass(frozen=True)
class PlanView:
    key: str
    version: int
    approvals: tuple[Endorsement, ...]
    draft: Submission | None
    next_stage: str | None
    actions: tuple[str, ...]
    context_receipt: str
    pending_request: str | None
    last_rejection: Ruling | None = None
    delivery_gap: DeliveryGap | None = None


def _wire_list(values: tuple[str, ...]) -> bool:
    """The create schema requires distinct, nonblank strings, even for optional lists."""
    return all(isinstance(v, str) and v.strip() for v in values) and len(set(values)) == len(
        values
    )


def complete_criteria(acceptance: tuple[str, ...], decisions: tuple[Decision, ...]) -> bool:
    """Approval and confirmed read-back need the same nonblank facts."""
    return (
        bool(acceptance)
        and _wire_list(acceptance)
        and all(
            isinstance(decision, Decision)
            and all(isinstance(v, str) and v.strip() for v in asdict(decision).values())
            for decision in decisions
        )
    )


def delivery_gap(delivery: Delivery | None) -> DeliveryGap | None:
    """Return one stable reason for both creation previews and actual allocation."""
    if (
        not delivery
        or not delivery.goal.strip()
        or not delivery.acceptance
        or not delivery.allowed_paths
    ):
        return DeliveryGap("delivery", "delivery_missing")
    checks = delivery.required_checks
    if not checks:
        return DeliveryGap("required_checks", "delivery_missing")
    if any(not isinstance(name, str) or not name or name != name.strip() for name in checks):
        return DeliveryGap("required_checks", "invalid_test_evidence")
    if len(set(checks)) != len(checks):
        return DeliveryGap("required_checks", "duplicate_test")
    try:
        validate_paths(delivery.allowed_paths)
    except TreeError as exc:
        reason = "too_many_paths" if str(exc) == "too_many_paths" else "unsafe_path"
        return DeliveryGap("allowed_paths", reason)
    return None


def _sections(text: str) -> set[str]:
    """Only document-level Markdown sections count, excluding fenced and quoted examples."""
    tokens = MarkdownIt("commonmark").disable("inline").parse(text)
    return {
        tokens[index + 1].content.strip().casefold()
        for index, token in enumerate(tokens)
        if token.type == "heading_open" and token.tag == "h2" and token.level == 0
    }


def check_sections(artifact: Artifact, templates: dict[str, str]) -> None:
    """Compare published specifications with their effective preview, including extensions."""
    for name, body in artifact.documents:
        if name == "SCOPE":
            continue
        try:
            sections = _sections(body.decode("utf-8"))
        except UnicodeDecodeError as exc:
            raise PlanningError("incomplete_documents") from exc
        if not _sections(templates[name]) <= sections:
            raise PlanningError("incomplete_documents")


def _validate_graph(artifact: Artifact) -> None:
    graph = artifact.graph
    nodes = {node.key: node for node in graph}
    if not graph or len(nodes) != len(graph) or "parent" in nodes:
        raise PlanningError("invalid_graph")
    for node in graph:
        if (
            not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", node.key)
            or node.role not in {"dev", "test", "review", "tech-writer"}
            or not node.refs
            or len(set(node.refs)) != len(node.refs)
            or not set(node.refs) <= set(artifact.refs)
            or len(set(node.depends_on)) != len(node.depends_on)
            or not set(node.depends_on) <= nodes.keys()
        ):
            raise PlanningError("invalid_graph")
    ready: set[str] = set()
    while len(ready) < len(graph):
        new = {n.key for n in graph if set(n.depends_on) <= ready} - ready
        if not new:
            raise PlanningError("invalid_graph")
        ready.update(new)
    if artifact.stage == "brief":
        # A BRIEF has no parent assignment to retain otherwise unallocated refs.
        if {ref for node in graph for ref in node.refs} != set(artifact.refs):
            raise PlanningError("invalid_graph")
        earlier: set[str] = set()
        for role in ("dev", "test", "review", "tech-writer"):
            group = [n for n in graph if n.role == role]
            if role == "review" and group and not any(n.role == "dev" for n in graph):
                # Review is read-only and requires an independent author.
                raise PlanningError("invalid_graph")
            if group and not all(earlier <= set(n.depends_on) for n in group):
                raise PlanningError("invalid_graph")
            if group:
                earlier = {n.key for n in group}
    if artifact.stage == "context_plan":
        required = {n.key for n in graph if n.role == "dev"}
        if not required:
            raise PlanningError("invalid_graph")
        for role in ("test", "review", "tech-writer"):
            current = [n for n in graph if n.role == role]
            if not current or not all(required <= set(n.depends_on) for n in current):
                raise PlanningError("invalid_graph")
            required = {n.key for n in current}


def digest_of(
    binding: HostBinding,
    artifact: Artifact,
    parents: tuple[Endorsement, ...],
) -> str:
    """Hash ordered parent decisions, scope, graph and the complete source bytes."""
    stages = route(artifact.kind)
    if (
        artifact.key != binding.key
        or len(parents) >= len(stages)
        or stages[len(parents)] != artifact.stage
        or tuple(a.stage for a in parents) != stages[: len(parents)]
    ):
        raise PlanningError("stage_mismatch")
    if (
        not artifact.outcome.strip()
        or not artifact.refs
        or any(declared_refs(f"refs: {r}") != (r,) for r in artifact.refs)
        or len(set(artifact.refs)) != len(artifact.refs)
        or any(type(i) is not int or i < 1 for i in artifact.issues)
        or len(set(artifact.issues)) != len(artifact.issues)
    ):
        raise PlanningError("incomplete_scope")
    if tuple(sorted(name for name, _ in artifact.documents)) != _DOCUMENTS[artifact.stage] or any(
        not content.strip() for _, content in artifact.documents
    ):
        raise PlanningError("incomplete_documents")
    if any(len(data) > MAX_SPEC_BYTES for name, data in artifact.documents if name != "SCOPE"):
        raise PlanningError("oversized_document")
    if artifact.stage == stages[-1]:
        _validate_graph(artifact)
        delivery = artifact.delivery
        if delivery and (
            not complete_criteria(delivery.acceptance, delivery.decisions)
            or not _wire_list(delivery.constraints)
            or not delivery.allowed_paths
            or not _wire_list(delivery.allowed_paths)
            or not delivery.goal.strip()
        ):
            raise PlanningError("incomplete_approval")
    elif artifact.graph or artifact.delivery is not None:
        raise PlanningError("premature_graph")
    payload = {
        "project": binding.project,
        "policy": binding.policy,
        "key": artifact.key,
        "stage": artifact.stage,
        "type": artifact.kind,
        "outcome": artifact.outcome,
        "refs": artifact.refs,
        "issues": artifact.issues,
        "documents": {name: hashlib.sha256(body).hexdigest() for name, body in artifact.documents},
        "graph": [asdict(n) for n in artifact.graph],
        "parents": [asdict(a) for a in parents],
        "base": binding.base,
        "delivery": asdict(artifact.delivery) if artifact.delivery else None,
    }
    return "sha256:" + hashlib.sha256(canonical(payload).encode()).hexdigest()
