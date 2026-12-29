"""Immutable Git candidate checks and private evidence of confirmed writer retirement."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING

from beadloom.application.work.plan_model import canonical
from beadloom.application.work.tracker import TrackerError
from beadloom.application.work.transfer_model import Candidate
from beadloom.infrastructure.atomic_io import write_text_atomic
from beadloom.infrastructure.work_host.journal import ABSENT
from beadloom.infrastructure.work_host.tree import TreeError, current_commit, verified_diff

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from beadloom.application.work.authority import Approval, Evidence
    from beadloom.application.work.protection import HostBinding
    from beadloom.application.work.transfer_model import Freeze
    from beadloom.infrastructure.work_host.journal import Absent, Journal


@dataclass(frozen=True)
class Measurements:
    evidence: tuple[Evidence, ...]
    pending: tuple[tuple[str, str], ...]
    implementers: tuple[str, ...]


@dataclass(frozen=True)
class GitWorkspaces:
    """A host verifies measurements independently and must retire the exact lease.

    The retirement adapter must be idempotent by token. It returns a stable
    proof reference only after revocation and sealing have been confirmed.
    Calls run under the exclusive project lock, outside the mutable checkout.
    """

    journal: Journal
    measure: Callable[[HostBinding, str, tuple[str, ...]], Measurements | None]
    retire: Callable[[str, Freeze], str | None]

    def verify(self, binding: HostBinding, candidate: str, approval: Approval) -> Candidate | None:
        if self.journal.project != binding.project or self.journal.epoch != binding.epoch:
            return None
        # The coordinator has a project grant and no task-scoped revision.
        # It may corroborate only the actual head descending from the approved base.
        coordinator = binding.role == "coordinator" and binding.task is None
        previous = binding.base if coordinator else binding.candidate
        if not previous or (coordinator and binding.candidate is not None):
            return None
        try:
            if coordinator and current_commit(binding.root) != candidate:
                return None
            paths = verified_diff(
                binding.root, binding.base, previous, candidate, approval.allowed_paths
            )
            checked = self.measure(binding, candidate, paths)
            if coordinator and current_commit(binding.root) != candidate:
                return None
        except TreeError as exc:
            if str(exc) == "overlapping_local_edits":
                raise TrackerError("candidate_unavailable:overlapping_local_edits") from exc
            return None
        except (OSError, UnicodeError):
            return None
        if not checked:
            return None
        return Candidate(candidate, paths, checked.evidence, checked.pending, checked.implementers)

    def _target(self, token: str, seal: Freeze) -> tuple[Path, str]:
        if not re.fullmatch(r"[a-f0-9]{64}", token):
            raise TrackerError("invalid_marker")
        directory = self.journal.directory
        info = directory.stat()
        if (
            directory.resolve(strict=True) != directory
            or info.st_mode & 0o077
            or not hasattr(os, "geteuid")
            or info.st_uid != os.geteuid()
        ):
            raise TrackerError("untrusted_seal_store")
        payload = canonical((self.journal.project, self.journal.epoch, token, asdict(seal)))
        return directory / f"sealed-{token}.json", hashlib.sha256(payload.encode()).hexdigest()

    def observe(self, token: str, seal: Freeze) -> str | Absent | None:
        path, binding = self._target(token, seal)
        if path.is_symlink():
            return None
        if not path.exists():
            return ABSENT
        if not path.is_file() or path.stat().st_nlink != 1:
            return None
        raw = path.read_bytes()
        data = json.loads(raw)
        if not isinstance(data, dict) or data.get("binding") != binding or not data.get("proof"):
            return None
        return hashlib.sha256(raw).hexdigest()

    def freeze(self, token: str, seal: Freeze) -> None:
        if self.observe(token, seal) is not ABSENT:
            raise TrackerError("seal_conflict")
        proof = self.retire(token, seal)
        if not isinstance(proof, str) or not proof.strip():
            raise TrackerError("revocation_unverified")
        path, binding = self._target(token, seal)
        write_text_atomic(path, canonical({"binding": binding, "proof": proof}))
