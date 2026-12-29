"""Narrow authority-side ports for the tracker and shared project records."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

from beadloom.infrastructure.work_host.journal import JournalError

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

    from beadloom.application.work.project_model import Report
    from beadloom.application.work.role_model import RoleSource
    from beadloom.application.work.transfer_model import Issue
    from beadloom.infrastructure.work_host.journal import Absent, Operations


# The embedded Beads tracker accepts at most this many bytes in one comment.
MAX_COMMENT_BYTES = 65_535


class TrackerError(RuntimeError):
    """A live answer could not be obtained or disagreed with the approved work."""


class SnapshotConflictError(TrackerError):
    """Report only the version of an already authorised, consistent snapshot."""

    def __init__(self, reason: str, version: int) -> None:
        super().__init__(reason)
        self.version = version


class UnresolvedRefsError(TrackerError):
    """Only indexed gaps from the authenticated task specification may be reported."""

    def __init__(self, refs: tuple[str, ...]) -> None:
        super().__init__("unresolved_refs")
        self.refs = refs


class CheckpointDueError(TrackerError):
    """Elapsed time belongs to the rejected transition, never a signed read."""

    def __init__(self, elapsed: float) -> None:
        super().__init__("checkpoint_due")
        self.elapsed = elapsed


class AcceptedElsewhereError(SnapshotConflictError):
    """A competing session of the designated recipient acquired the same task."""

    def __init__(self, owner: str, version: int) -> None:
        super().__init__("stale_claim", version)
        self.owner = owner


class PartialOperationError(TrackerError):
    """Only names of destinations are public. The journal retains the private intent."""

    def __init__(
        self, request_id: str, verified: tuple[str, ...], missing: tuple[str, ...]
    ) -> None:
        super().__init__("partial_operation")
        self.request_id = request_id
        self.verified = verified
        self.missing = missing


@dataclass(frozen=True)
class NewTask:
    key: str
    kind: str
    title: str
    description: str
    metadata: tuple[tuple[str, str], ...]
    depends_on: tuple[str, ...]
    parent: str = ""


class Tracker(Protocol):
    """All reads are live. An export must never implement this port."""

    @property
    def identity(self) -> str: ...
    def read(self) -> Sequence[Mapping[str, object]]: ...
    def ready(self) -> set[str]: ...
    def allocate(self, nodes: tuple[NewTask, ...]) -> Mapping[str, str]: ...
    def link(self, task: str, blocker: str) -> None: ...
    def assign(self, task: str, owner: str, marker: str, *, claim: bool) -> None: ...
    def transition(self, task: str, marker: str, *, closed: bool) -> None: ...
    def comments(self, task: str) -> tuple[str, ...]: ...
    def comment(self, task: str, text: str) -> None: ...


@dataclass(frozen=True)
class ProjectChange:
    project: str
    key: str
    outcome: str
    issues: tuple[int, ...]
    action: str
    task: str | None = None
    observations: tuple[Issue, ...] = ()
    tasks: tuple[str, ...] = ()
    candidate: str = ""
    blocked: bool = False


class ProjectRecords(Protocol):
    """Confirm the roadmap and issue destinations, including verified no-change results."""

    def preflight(self, tx: Operations, change: ProjectChange) -> None: ...
    def verify_closure(self, tx: Operations, key: str, candidate: str) -> None: ...
    def report(self, tx: Operations, key: str) -> Report: ...
    def observe(
        self, tx: Operations, token: str, change: ProjectChange
    ) -> str | Absent | None: ...
    def publish(
        self, tx: Operations, token: str, change: ProjectChange, authorise: Callable[[], bool]
    ) -> None: ...


@dataclass(frozen=True)
class WorkflowPorts:
    tracker: Tracker
    records: ProjectRecords
    settled: Callable[[str], bool]
    roles: RoleSource | None = None


def partial(tx: Operations, key: str, request_id: str, exc: Exception) -> None:
    pending = tx.pending(key)
    if pending and pending.request.id == request_id:
        raise PartialOperationError(
            request_id,
            tuple(name for name, proof in pending.effects if proof is not None),
            tuple(name for name, proof in pending.effects if proof is None),
        ) from exc
    raise exc


# Known boundary failures. An unhandled interruption still leaves the pending
# intent in the journal and can be recovered using the original request.
EFFECT_FAILURES = (OSError, ValueError, TrackerError, JournalError)
