"""Durable decisions, typed role evidence and coordinator commands."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

from dataclasses import dataclass
from threading import RLock
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from beadloom.application.waves.models import WavePlan
    from beadloom.application.work.protection import HostBinding

DUTY_RULES = {
    "dev": ("dev.red", "dev.implementation", "dev.clean-room"),
    "test": ("test.suite", "test.coverage", "test.omissions"),
    "review": ("review.separation", "review.verdict"),
    "tech-writer": ("documents.refs", "documents.check"),
}
COMMON = ("assignment.scope", "assignment.checkpoint", "workspace.seal")
FINAL = ("plan.approval", "combined-tree", "records.reconciled", "isolation.history")


@dataclass(frozen=True)
class Review:
    candidate: str
    decision: str
    findings: tuple[str, ...]
    evidence_ids: tuple[str, ...]


@dataclass(frozen=True)
class Rework:
    candidate: str
    review_id: str


@dataclass(frozen=True)
class Finish:
    candidate: str


@dataclass(frozen=True)
class Complete:
    candidate: str


@dataclass(frozen=True)
class Repair:
    """A failed documentation check observed by the trusted coordinator."""

    candidate: str
    failure_id: str


Command = Review | Rework | Finish | Complete | Repair
NAMES = {
    Review: "review",
    Rework: "rework",
    Finish: "finish_role",
    Complete: "complete",
    Repair: "repair",
}


@dataclass(frozen=True)
class Subject:
    project: str
    key: str
    epoch: str
    plan: str
    policy: str
    base: str
    candidate: str
    round: int
    task: str
    role: str
    principal: str
    generation: str
    claim: int
    checkpoint: int


@dataclass(frozen=True)
class Witness:
    """Resolved by an independent authority using the complete subject, never by a client."""

    subject: Subject
    rule: str
    reference: str
    result: str
    sequence: int
    detail: str = ""
    findings: tuple[str, ...] = ()


@dataclass(frozen=True)
class Decision:
    request: str
    action: str
    subject: Subject
    evidence: tuple[Witness, ...]
    findings: tuple[str, ...] = ()
    refs: tuple[str, ...] = ()


class CompletionGrant:
    """One local writer admission, invalidated by loss of either required role right.

    The trusted role provider issues this for one binding and request under
    its policy lock. It must revoke outstanding grants synchronously on any
    withdrawal, including a revoke followed by a regrant. No remote permission
    lookup may run between the last marker read and this local admission.
    """

    def __init__(self, binding: HostBinding, request: str) -> None:
        self._binding = binding
        self._request = request
        self._lock = RLock()
        self._live = True

    def revoke(self) -> None:
        with self._lock:
            self._live = False

    def consume(
        self,
        binding: HostBinding,
        request: str,
        check: Callable[[], None],
        publish: Callable[[], None],
    ) -> bool:
        with self._lock:
            if not self._live or binding != self._binding or request != self._request:
                return False
            check()
            if not self._live:
                return False
            # Spend before dispatch, including on an uncertain reply.
            self._live = False
            publish()
            return True


@dataclass(frozen=True)
class RoleSource:
    permit: Callable[[HostBinding, str], bool]
    measure: Callable[[Subject, str], Witness | None]
    verified: Callable[[Witness], bool]
    isolated_reviewer: Callable[[HostBinding], bool]
    steps_since: Callable[[HostBinding, int], int | None]
    schedule: Callable[[tuple[str, ...]], WavePlan | None]
    completion_grant: Callable[[HostBinding, str], CompletionGrant | None] | None = None


@dataclass(frozen=True)
class Wave:
    key: str
    version: int
    candidate: str
    round: int
    ready: tuple[str, ...]
    active: tuple[tuple[str, str], ...]
    blocked: tuple[str, ...]
    finished: tuple[str, ...]
    owner: str
    reviews: tuple[Decision, ...]
    repairs: tuple[Decision, ...]
    issues: tuple[int, ...]
    actions: tuple[str, ...]
    context_receipt: str
    pending: str | None


@dataclass(frozen=True)
class Result:
    request: str
    key: str
    candidate: str
    action: str
    version: int
    round: int
    task: str
