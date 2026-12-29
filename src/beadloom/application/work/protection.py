"""Evaluate a host's three controls without authorising any business transition."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import math
import re
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, TypeVar

from beadloom.application.work.catalog import DUTIES

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from beadloom.application.work.acceptance import Certificate, ProtectedHead
    from beadloom.application.work.authority import Access
    from beadloom.infrastructure.work_host.journal import JournalSeal


@dataclass(frozen=True, kw_only=True)
class HostBinding:
    """The operator's expected scope. The host rotates generation on any new lease."""

    root: Path
    project: str
    policy: str
    epoch: str
    key: str
    principal: str
    role: str
    generation: str
    writer: str
    target: str
    base: str
    verifier: str
    check: str
    workspace: Path
    task: str | None = None
    claim: int | None = None
    candidate: str | None = None

    def covers(self, access: Access) -> bool:
        """A control assessment for a different recipient must never accompany a read."""
        stamp = access.revision
        return (
            self.root == access.root
            and self.principal == access.principal
            and self.role == stamp.role
            and self.project == stamp.project
            and self.key == stamp.key
            and self.epoch == stamp.epoch
            and self.task == stamp.task
            and self.claim == stamp.claim
            and self.policy == stamp.policy
            and self.base == stamp.base
            and self.candidate == stamp.candidate
        )


@dataclass(frozen=True)
class Observation:
    """Private evidence reference and validity interval in the host's clock domain."""

    subject: HostBinding
    reference: str
    observed_at: float
    expires_at: float


@dataclass(frozen=True)
class Transitions:
    observation: Observation
    guards: frozenset[str]
    hooks: frozenset[str]


@dataclass(frozen=True)
class Integration:
    observation: Observation
    target: str
    head: str
    required: tuple[tuple[str, str], ...]
    bypass: frozenset[str]
    requires_merge: bool = False


@dataclass(frozen=True, kw_only=True)
class Squash(Integration):
    """Current independent read-back of a durable managed merge decision."""

    certificate: Certificate
    seal: JournalSeal
    verified: ProtectedHead
    decision: str

    def matches(self, other: Squash | None) -> bool:
        """Only the timing of an otherwise identical fresh observation may differ."""
        return (
            other is not None
            and other.observation.subject == self.observation.subject
            and other.observation.reference == self.observation.reference
            and replace(other, observation=self.observation) == self
        )


@dataclass(frozen=True)
class Isolation:
    observation: Observation
    workspace: Path
    denied: frozenset[str]
    writers: frozenset[str]
    exposed_credentials: frozenset[str]
    revocable: bool


@dataclass(frozen=True, kw_only=True)
class ControlChannel:
    """Host-only probes. Each one resolves live observations outside the checkout.

    Providers must verify the source of their evidence, report unavailable as
    None and treat termination of a worker as permanent revocation of its lease.
    Never populate this channel from workflow arguments or a PR artifact.
    """

    binding: HostBinding
    current: Callable[[], HostBinding | None]
    transitions: Callable[[], Transitions | None]
    integration: Callable[[], Integration | None]
    isolation: Callable[[], Isolation | None]
    clock: Callable[[], float]
    # Only the trusted supervisor can fence a worker and attest its replacement.
    # The replacement must cover this binding, the retired lease and pending request.
    retire: Callable[[HostBinding], None] | None = None
    replaces: Callable[[HostBinding, str, str], bool] | None = None
    # Only for a coordinator recovering or completing the enrolled item.
    # A missing read must never fall back to the open-PR path.
    readback: Callable[[], Squash] | None = None


@dataclass(frozen=True)
class SquashReader:
    """A trusted reader which can revalidate local evidence between two forge reads."""

    observe: Callable[[], Squash]
    revalidate: Callable[[Squash], None]

    def __call__(self) -> Squash:
        return self.observe()


def read_phase(channel: ControlChannel, first: Squash | None = None) -> ControlChannel:
    """Share one forge observation among nested reads of this channel only.

    The caller must finish with an independent live probe on the original channel.
    Never store the returned channel or use it for an effect. All other controls,
    grant checks and the original observation deadline are still checked by assess.
    """
    reader = channel.readback
    if not isinstance(reader, SquashReader):
        return channel

    def read() -> Squash:
        nonlocal first
        if first is None:
            first = reader()
        else:
            reader.revalidate(first)
        return first

    return replace(channel, readback=read)


CONTROLS = ("transitions", "integration", "isolation")
REQUIRED_GUARDS = frozenset({"identity", "scope", "stage", "ownership", "evidence"})
REQUIRED_HOOKS = frozenset({"before", "after", "readback"})
REQUIRED_DENIALS = frozenset({"worker", "child", "candidate"})


@dataclass(frozen=True)
class Assessment:
    """Only a point-in-time prerequisite. Never reuse across effects."""

    controls: dict[str, str]
    reasons: dict[str, str]
    squash: Squash | None = None

    @property
    def eligible(self) -> bool:
        return not self.reasons and all(self.controls.get(k) == "pass" for k in CONTROLS)


def _unbound() -> Assessment:
    return Assessment(
        dict.fromkeys(CONTROLS, "unverified"), dict.fromkeys(CONTROLS, "stale_binding")
    )


def valid_binding(binding: HostBinding) -> bool:
    """Check host binding structure. Authenticity must come from the trusted channel."""
    if not all(
        s.strip()
        for s in (
            binding.project,
            binding.policy,
            binding.epoch,
            binding.key,
            binding.principal,
            binding.generation,
            binding.writer,
            binding.verifier,
            binding.check,
        )
    ):
        return False
    if binding.role not in (*DUTIES, "coordinator"):
        return False
    if len({binding.principal, binding.writer, binding.verifier}) != 3:
        return False
    if not re.fullmatch(r"git:(?:[0-9a-f]{40}|[0-9a-f]{64})", binding.base):
        return False
    if not binding.target.startswith("refs/heads/") or not binding.target.removeprefix(
        "refs/heads/"
    ):
        return False
    if binding.task is None:
        return binding.claim is None and binding.candidate is None
    return (
        bool(binding.task.strip())
        and type(binding.claim) is int
        and binding.claim > 0
        and binding.candidate is not None
        and re.fullmatch(
            r"git:(?:[0-9a-f]{40}|[0-9a-f]{64})|patch:sha256:[0-9a-f]{64}", binding.candidate
        )
        is not None
    )


def _protected_target(state: Integration, channel: ControlChannel) -> bool:
    """Check configured enforcement. A successful job on a candidate is a later obligation."""
    expected = channel.binding
    issuers = [issuer for name, issuer in state.required if name == expected.check]
    if (
        state.target != expected.target
        or issuers != [expected.verifier]
        or state.bypass != frozenset()
    ):
        return False
    if channel.readback is None:
        return not isinstance(state, Squash) and state.head == expected.base
    if not isinstance(state, Squash) or expected.role != "coordinator" or expected.task:
        return False
    cert = state.certificate
    return (
        state.requires_merge
        and state.head != expected.base
        and re.fullmatch(r"git:[0-9a-f]{40}", state.head) is not None
        and (cert.project, cert.key, cert.epoch, cert.policy, cert.issuer, cert.base)
        == (
            expected.project,
            expected.key,
            expected.epoch,
            expected.policy,
            expected.writer,
            expected.base,
        )
        and cert.sequence == state.seal.sequence
        and (state.verified.base, state.verified.candidate) == (expected.base, cert.candidate)
        and bool(state.decision)
    )


def _isolated(state: Isolation, expected: HostBinding) -> bool:
    root, work = expected.root, expected.workspace
    return (
        state.workspace == work
        and root.is_dir()
        and work.is_dir()
        and root.resolve(strict=True) == root
        and work.resolve(strict=True) == work
        and not root.is_relative_to(work)
        and not work.is_relative_to(root)
        and state.denied >= REQUIRED_DENIALS
        and state.writers == frozenset({expected.writer})
        and state.exposed_credentials == frozenset()
        and state.revocable is True
    )


_State = TypeVar("_State", Transitions, Integration, Isolation)


def _probe(fetch: Callable[[], _State | None]) -> _State | None:
    try:
        return fetch()
    except (OSError, ValueError, RuntimeError):
        return None


def assess(channel: ControlChannel) -> Assessment:
    """Check the grant twice and evaluate fresh, bound evidence at the end of the read."""
    return _assess(channel, lambda: channel.current() == channel.binding)


def assess_writer(channel: ControlChannel, sealed: Callable[[], bool]) -> Assessment:
    """Check only the isolated writer's right to finish an already sealed operation.

    The private seal binds one reserved operation and replaces the outgoing
    worker's lease check. The same three live host probes must still establish
    policy enforcement, target protection and exclusive access by the writer.
    """
    return _assess(channel, sealed)


def _assess(channel: ControlChannel, current: Callable[[], bool]) -> Assessment:
    binding = channel.binding
    try:
        if not valid_binding(binding) or not current():
            return _unbound()
        transitions = _probe(channel.transitions)
        integration = _probe(channel.readback or channel.integration)
        isolation = _probe(channel.isolation)
        if not current():
            return _unbound()
        now = channel.clock()
    except (ValueError, OSError, RuntimeError):
        return _unbound()

    controls: dict[str, str] = {}
    reasons: dict[str, str] = {}
    for name, proof in zip(CONTROLS, (transitions, integration, isolation), strict=True):
        state = "unverified"
        if isinstance(proof, (Transitions, Integration, Isolation)) and isinstance(
            proof.observation, Observation
        ):
            sample = proof.observation
            times = (now, sample.observed_at, sample.expires_at)
            if (
                sample.subject == binding
                and sample.reference.strip()
                and all(type(t) in (int, float) and math.isfinite(t) for t in times)
                and sample.observed_at <= now < sample.expires_at
            ):
                try:
                    if isinstance(proof, Transitions):
                        valid = (
                            name == "transitions"
                            and proof.guards >= REQUIRED_GUARDS
                            and proof.hooks >= REQUIRED_HOOKS
                        )
                    elif isinstance(proof, Integration):
                        valid = name == "integration" and _protected_target(proof, channel)
                    else:
                        valid = name == "isolation" and _isolated(proof, binding)
                    state = "pass" if valid else "fail"
                except (OSError, ValueError, RuntimeError):
                    state = "unverified"
        controls[name] = state
        if state != "pass":
            reasons[name] = f"{name}_{'unverified' if state == 'unverified' else 'failed'}"
    return Assessment(controls, reasons, integration if isinstance(integration, Squash) else None)
