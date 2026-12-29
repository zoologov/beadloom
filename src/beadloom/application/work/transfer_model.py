"""Task-scoped operations and the host's independent change and workspace proofs."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from beadloom.application.work.authority import Approval, Evidence
    from beadloom.application.work.protection import HostBinding
    from beadloom.infrastructure.work_host.journal import Absent


@dataclass(frozen=True)
class Take:
    candidate: str


@dataclass(frozen=True)
class Issue:
    summary: str
    surface: str
    observed: str
    expected: str
    impact: str
    severity: str
    evidence_id: str
    number: int | None = None
    workaround: str | None = None


@dataclass(frozen=True, kw_only=True)
class Save:
    candidate: str
    previous: int
    done: tuple[str, ...]
    decisions: tuple[str, ...]
    questions: tuple[str, ...]
    blockers: tuple[str, ...]
    issues: tuple[Issue, ...]
    next_action: str
    offer_to: str | None = None


@dataclass(frozen=True)
class Offer:
    checkpoint: int
    recipient: str


@dataclass(frozen=True)
class Accept:
    checkpoint: int
    candidate: str


@dataclass(frozen=True)
class Withdraw:
    checkpoint: int
    reason: str


@dataclass(frozen=True)
class RecordCheck:
    candidate: str
    evidence_id: str


Change = Take | Save | Offer | Accept | Withdraw | RecordCheck
ACTIONS = {
    Take: "claim",
    RecordCheck: "record_check",
    Save: "checkpoint",
    Offer: "offer",
    Accept: "accept",
    Withdraw: "withdraw",
}


@dataclass(frozen=True)
class Candidate:
    revision: str
    changed_paths: tuple[str, ...]
    evidence: tuple[Evidence, ...]
    pending: tuple[tuple[str, str], ...]
    implementers: tuple[str, ...] = ()


@dataclass(frozen=True)
class Freeze:
    key: str
    task: str
    owner: str
    generation: int
    lease: str
    checkpoint: int
    candidate: str
    recipient: str


class Workspaces(Protocol):
    """Trusted host. Verify the base, bytes and overlap before returning a candidate."""

    def verify(
        self, binding: HostBinding, candidate: str, approval: Approval
    ) -> Candidate | None: ...
    def observe(self, token: str, seal: Freeze) -> str | Absent | None: ...
    def freeze(self, token: str, seal: Freeze) -> None: ...


@dataclass(frozen=True)
class TaskView:
    key: str
    task: str
    version: int
    claim_version: int
    candidate: str
    owner: str | None
    checkpoint: int
    offered_to: str | None
    actions: tuple[str, ...]
    context_receipt: str
    pending: str | None
    effects: tuple[tuple[str, bool], ...]
    record_digest: str = ""
    rework_findings: tuple[str, ...] = ()
    measured: Candidate | None = None


@dataclass(frozen=True)
class Receipt:
    request_id: str
    task: str
    version: int
    claim_version: int
    candidate: str
    owner: str | None
    checkpoint: int
    offered_to: str | None
    measurement: dict[str, object] | None = None
    record_digests: dict[str, str] | None = None


def recovered_change(intent: str) -> Change:
    """Reconstruct a previously reserved command, never a new actor or approval."""
    import json

    from beadloom.application.work.tracker import TrackerError

    try:
        raw = json.loads(intent)
        attrs = raw["input"]
        action = raw["action"]
        if action == "record_check":
            return RecordCheck(**attrs)
        if action == "checkpoint":
            for field in ("done", "decisions", "questions", "blockers"):
                attrs[field] = tuple(attrs[field])
            attrs["issues"] = tuple(Issue(**entry) for entry in attrs["issues"])
            return Save(**attrs)
        if action == "accept":
            return Accept(**attrs)
        if action == "withdraw":
            return Withdraw(**attrs)
        if action == "offer":
            return Offer(**attrs)
        if action == "claim":
            return Take(**attrs)
    except (TypeError, KeyError, ValueError) as exc:
        raise TrackerError("invalid_pending_command") from exc
    raise TrackerError("invalid_pending_command")
