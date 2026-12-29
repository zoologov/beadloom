"""Host-side read contract. These types are never deserialised from a client request."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from pathlib import Path


@dataclass(frozen=True, kw_only=True)
class Revision:
    """The authority changes this stamp when any bound fact changes."""

    project: str
    key: str
    operation: str
    epoch: str
    task: str
    role: str
    policy: str
    version: int
    claim: int
    checkpoint: int
    base: str
    candidate: str
    review_round: int = 0


@dataclass(frozen=True)
class Access:
    """Authenticated audience for one task at one version, scoped to one root."""

    root: Path
    principal: str
    revision: Revision


@dataclass(frozen=True)
class AssignmentSpec:
    task: str
    logical_id: str
    role: str
    refs: tuple[str, ...]
    dependencies: tuple[str, ...]


@dataclass(frozen=True)
class Decision:
    id: str
    rule: str
    reason: str
    approved_by: str
    source: str


@dataclass(frozen=True, kw_only=True)
class Approval:
    """The approved plan. Its document digests cover the complete specifications."""

    reference: str
    work_type: str
    goal: str
    acceptance: tuple[str, ...]
    decisions: tuple[Decision, ...]
    documents: tuple[tuple[str, str], ...]
    assignments: tuple[AssignmentSpec, ...]
    allowed_paths: tuple[str, ...]
    constraints: tuple[str, ...]
    required_checks: tuple[str, ...]
    outcome: str
    issues: tuple[int, ...] = ()


@dataclass(frozen=True, kw_only=True)
class Checkpoint:
    """Last acknowledged checkpoint. A pending operation cannot populate this record."""

    number: int
    owner: str
    offered_to: str | None
    done: tuple[str, ...]
    questions: tuple[str, ...]
    blockers: tuple[str, ...]
    next_action: str
    author: str | None = None


@dataclass(frozen=True, kw_only=True)
class Evidence:
    """Measured fields from a trusted runner. Exclude transcripts and assessment text."""

    reference: str
    check: str
    candidate: str
    policy: str
    environment: str
    command: str
    scope: str
    outcome: str
    expected: str | None = None
    actual: str | None = None
    omission_reason: str | None = None


@dataclass(frozen=True, kw_only=True)
class Handoff:
    """The authority resolves these facts for a specific authenticated read."""

    revision: Revision
    approval: Approval
    checkpoint: Checkpoint
    changed_paths: tuple[str, ...]
    evidence: tuple[Evidence, ...]
    pending: tuple[tuple[str, str], ...]
    implementers: tuple[str, ...]
    uncommitted_paths: tuple[str, ...] = ()
    unrelated_paths: tuple[str, ...] = ()
    record_digest: str = ""
    unresolved_issues: tuple[int, ...] = ()
    rework_findings: tuple[str, ...] = ()


@dataclass(frozen=True, kw_only=True)
class ReadChannel:
    """Injected by the trusted host, never selected by a flag or repository setting.

    The host binds the root, policy, authenticated principal and role. It owns
    the tracker connection and the journal. Its current() operation must read
    the live grant, including revocation, and return None for a retired grant.
    It must fence any change to the item until a new revision is visible.
    A successful read is not a credential for a later mutation.
    """

    access: Access
    current: Callable[[], Access | None]
    tracker: Callable[[], Sequence[Mapping[str, object]] | None]
    load: Callable[[], Handoff | None]
