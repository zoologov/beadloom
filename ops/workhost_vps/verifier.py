"""Bind all four reviewed inputs to each evaluation on the independent verifier."""
# beadloom:component=work-flow

from __future__ import annotations

import json
import math
import re
import time
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from ops.github_app_vps import managed, merge_host, primary
from ops.github_app_vps.integration import Boundary

from beadloom.application.work.projection import digest
from beadloom.application.work.protection import SquashReader
from beadloom.application.work.tracker import TrackerError
from beadloom.application.work.verifier import GitHubVerifier
from beadloom.infrastructure.mcp_tools import MAX_WORK_FILE_BYTES
from beadloom.infrastructure.work_host.tree import _blob, current_commit

from .check import _review
from .profile import _checks

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from ops.github_app_vps.integration import MergeDecision

    from beadloom.application.work.acceptance import GateSource
    from beadloom.application.work.protection import (
        ControlChannel,
        HostBinding,
        Integration,
        Observation,
        Squash,
    )
    from beadloom.application.work.target import GitHubTarget
    from beadloom.infrastructure.work_host.journal import JournalSeal

    from .profile import _ProjectChecks


@dataclass(frozen=True)
class _Approval:
    checks: _ProjectChecks
    expires: int
    boundary: Boundary
    snapshot: str
    enrollment: str
    writer: str

    def rule(self, value: object) -> dict[str, object]:
        # Preserve the administrator's exact revision, even if a different revision
        # would satisfy Boundary.check or parse as an equivalent timestamp.
        fields = (
            *self.boundary.definition(),
            "id",
            "node_id",
            "source",
            "source_type",
            "created_at",
            "updated_at",
        )
        try:
            if isinstance(value, dict):
                record = {key: value[key] for key in fields}
                raw = primary.canonical(record)
                if digest(raw) == self.snapshot:
                    return dict(json.loads(raw))
        except (KeyError, ValueError, TypeError, RecursionError, OverflowError):
            pass
        raise TrackerError("operator_rule_changed")

    def read_enrollment(self, read: Callable[[], object]) -> object:
        try:
            value = read()
            if isinstance(value, dict):
                raw = primary.canonical(value)
                if digest(raw) == self.enrollment:
                    return json.loads(raw)
        except (OSError, ValueError, TypeError, RecursionError, OverflowError):
            pass
        raise TrackerError("operator_enrollment_changed")

    def check_writer(self, public: str) -> None:
        if isinstance(public, str) and re.fullmatch(r"[a-f0-9]{64}", public):
            key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(public))
            der = key.public_bytes(Encoding.DER, PublicFormat.SubjectPublicKeyInfo)
            if digest(der) == self.writer:
                return
        raise TrackerError("operator_writer_changed")


def _bound(
    path: Path, approved: str, binding: HostBinding, target: GitHubTarget, now: float | None = None
) -> _Approval:
    _, _, data = _review(path, approved, now)
    if data is None or (
        target.repo != primary.REPO
        or target.repository_id != primary.RID
        or target.project != binding.project
        or binding.target != "refs/heads/main"
        or binding.check != primary.CHECK
        or binding.verifier != f"github-app:{primary.APP}"
        or any(
            data["binding"][name] != getattr(binding, name)
            for name in ("project", "epoch", "writer", "policy")
        )
    ):
        raise TrackerError("operator_profile_changed")
    expires = data["binding"]["expires"]
    ruleset = data["rule"]["id"]
    if type(expires) is not int or type(ruleset) is not int:
        raise TrackerError("operator_profile_changed")
    return _Approval(
        _checks(data["definitions"]),
        expires,
        Boundary(
            primary.REPO, primary.RID, "main", ruleset, merge_host.APP, merge_host.BOT, primary.APP
        ),
        str(data["rule"]["snapshot"]),
        str(data["binding"]["enrollment"]),
        str(data["keys"]["writer"]),
    )


def _limit(proof: Observation, end: float, clock: Callable[[], float]) -> Observation:
    """Never extend an existing observation, even if UTC jumps back during the read."""
    now = clock()
    if not all(math.isfinite(t) for t in (now, proof.observed_at, proof.expires_at, end)):
        raise TrackerError("stale_protection")
    expires = min(proof.expires_at, end)
    if not proof.observed_at <= now < expires:
        raise TrackerError("stale_protection")
    return replace(proof, expires_at=expires)


@dataclass(frozen=True, kw_only=True)
class _PrimaryVerifier(GitHubVerifier):
    profile: Path
    approval: str
    read_rule: Callable[[], object]
    enrollment: Callable[[], object]

    def _current(self, now: float | None = None) -> _Approval:
        checked = _bound(self.profile, self.approval, self.binding, self.target, now)
        if self.policy != checked.checks:
            raise TrackerError("operator_profile_changed")
        return checked

    def _admin_rule(self, approved: _Approval) -> dict[str, object]:
        try:
            return approved.rule(self.read_rule())
        except (KeyError, OSError, TypeError, ValueError) as exc:
            raise TrackerError("operator_rule_changed") from exc

    def _sources(self, approved: _Approval) -> None:
        approved.read_enrollment(self.enrollment)
        self._admin_rule(approved)

    def _require_checkpoint(self, approved: _Approval) -> None:
        journal = self.journal
        if (
            not isinstance(journal, _WriterJournal)
            or journal.verifier.approval != self.approval
            or journal.verifier.number != self.number
            or journal.verifier.binding != self.binding
        ):
            raise TrackerError("operator_writer_changed")
        approved.check_writer(journal.public)

    def _deadline(self, clock: Callable[[], float]) -> float:
        # Start the monotonic interval first. Only the remaining duration crosses clocks.
        start = clock()
        wall = time.time()
        approved = self._current(wall)
        self._sources(approved)
        self._current()
        if not math.isfinite(start):
            raise TrackerError("stale_protection")
        return start + (approved.expires - wall)

    def _observe_tip(self, tip: str) -> tuple[Integration, str]:
        """Bracket both public admission and the verifier's own target observations."""
        clock = self.target.clock
        if tip == self.binding.base and self.journal is not None:
            self._require_checkpoint(self._current())
        start = self._deadline(clock)
        state, reference = super()._observe_tip(tip)
        # Admission and open-PR checks need an effective rule observation. The
        # post-squash adapter already brackets merged_evidence with Boundary.verify.
        if tip == self.binding.base:
            approved = self._current()
            admin = self._admin_rule(approved)
            try:
                active = approved.boundary.verify(
                    lambda suffix: self.target.get(f"repos/{primary.REPO}{suffix}"),
                    admin,
                    observer=True,
                )
            except (KeyError, OSError, TypeError, ValueError) as exc:
                raise TrackerError("operator_rule_changed") from exc
            approved.rule(active)
        end = min(start, self._deadline(clock))
        return replace(state, observation=_limit(state.observation, end, clock)), reference

    def _inputs(self, candidate: str) -> None:
        """The base verifier calls this twice, bracketing the protected result reads."""
        expected = self._current().checks
        # The normal verifier compares the index and local policy with the immutable
        # revision, follows local actions and checks the effective project policy.
        super()._inputs(candidate)
        root = self.binding.root
        try:
            # Only these two fixed paths may use the host's raw Git reader. They
            # never become materialisation inputs, worker paths or writable files.
            for name, pin in expected.policy_files:
                blob = _blob(root, candidate[4:], name, MAX_WORK_FILE_BYTES)
                if digest(blob.content) != pin:
                    raise TrackerError("unapproved_policy_file")
            if current_commit(root) != candidate:
                raise TrackerError("candidate_changed")
        except (OSError, ValueError) as exc:
            raise TrackerError("unverified_candidate") from exc
        self._current()


def primary_verifier(
    path: Path,
    approved: str,
    *,
    binding: HostBinding,
    target: GitHubTarget,
    gate: GateSource,
    number: int,
    read_rule: Callable[[], object],
    enrollment: Callable[[], object],
) -> GitHubVerifier:
    """Use only the independent operator's profile, trust sources and isolated clone."""
    if not callable(read_rule) or not callable(enrollment):
        raise TrackerError("operator_sources_unavailable")
    approved_profile = _bound(path, approved, binding, target)
    verifier = _PrimaryVerifier(
        profile=path,
        approval=approved,
        policy=approved_profile.checks,
        read_rule=read_rule,
        enrollment=enrollment,
        target=target,
        binding=binding,
        gate=gate,
        number=number,
    )
    verifier._sources(approved_profile)
    verifier._current()
    return verifier


@dataclass(frozen=True)
class _WriterJournal:
    verifier: _PrimaryVerifier
    public: str
    read: Callable[[], tuple[JournalSeal, int]]

    def __call__(self) -> tuple[JournalSeal, int]:
        self.verifier._current().check_writer(self.public)
        value = self.read()
        self.verifier._current()
        return value


def primary_attach(
    verifier: GitHubVerifier,
    *,
    public: str,
    generation: int,
    current: Callable[[], object],
    clock: Callable[[], float] = time.time,
) -> GitHubVerifier:
    """Verify the key before managed.attach captures it in an opaque checkpoint reader."""
    if not isinstance(verifier, _PrimaryVerifier) or verifier.journal is not None:
        raise TrackerError("operator_profile_changed")
    approved = verifier._current()
    approved.check_writer(public)
    verifier._sources(approved)
    attach: Callable[..., GitHubVerifier] = managed.attach
    checked = attach(verifier, public=public, generation=generation, current=current, clock=clock)
    if checked.journal is None:
        raise TrackerError("operator_writer_changed")
    verifier._sources(approved)
    verifier._current().check_writer(public)
    return replace(checked, journal=_WriterJournal(verifier, public, checked.journal))


def primary_readback(
    controls: ControlChannel,
    verifier: GitHubVerifier,
    boundary: Boundary,
    *,
    decision: Callable[[int], MergeDecision],
    enrollment: Callable[[], object],
    pinned: dict[str, object] | None = None,
    result: managed.ResultSource | None = None,
) -> ControlChannel:
    """Retain the managed reader's evidence checks and bind its distinct channel clock."""
    if not isinstance(verifier, _PrimaryVerifier) or any(
        getattr(controls.binding, key) != getattr(verifier.binding, key)
        for key in ("project", "key", "epoch", "writer", "policy", "base", "target")
    ):
        raise TrackerError("operator_profile_changed")
    approved = verifier._current()
    if type(boundary) is not Boundary or boundary != approved.boundary:
        raise TrackerError("operator_boundary_changed")
    if result is None:
        verifier._require_checkpoint(approved)
    else:
        if type(result) is not managed.ResultSource or verifier.journal is not None:
            raise TrackerError("operator_writer_changed")
        approved.check_writer(result.public)

    def authorized_enrollment() -> object:
        return approved.read_enrollment(enrollment)

    def check() -> None:
        if enrollment is not verifier.enrollment:
            authorized_enrollment()
        if boundary != approved.boundary:
            raise TrackerError("operator_boundary_changed")
        approved.rule(pinned)
        if result is not None:
            approved.check_writer(result.public)

    admin = approved.rule(pinned)

    def get(endpoint: str) -> Mapping[str, object]:
        # Inspect the existing rule response without a second trip to the provider.
        # Boundary.verify still receives the original answer and checks masked access.
        response = verifier.target.get(endpoint)
        if endpoint == f"repos/{primary.REPO}/rulesets/{boundary.ruleset}":
            if not isinstance(response, dict):
                raise TrackerError("operator_rule_changed")
            approved.rule({"bypass_actors": admin["bypass_actors"], **response})
        return response

    check()
    verifier._sources(approved)
    channel = managed.readback(
        controls,
        replace(verifier, target=replace(verifier.target, get=get)),
        approved.boundary,
        decision=decision,
        enrollment=authorized_enrollment,
        pinned=admin,
        result=replace(result) if result is not None else None,
    )
    verifier._current()
    reader = channel.readback
    if not isinstance(reader, SquashReader):
        raise TrackerError("readback_unavailable")
    clock = channel.clock

    def observe() -> Squash:
        start = verifier._deadline(clock)
        check()
        proof = reader.observe()
        check()
        end = min(start, verifier._deadline(clock))
        return replace(proof, observation=_limit(proof.observation, end, clock))

    def revalidate(proof: Squash) -> None:
        start = verifier._deadline(clock)
        _limit(proof.observation, start, clock)
        check()
        reader.revalidate(proof)
        check()
        _limit(proof.observation, min(start, verifier._deadline(clock)), clock)

    return replace(channel, readback=SquashReader(observe, revalidate))
