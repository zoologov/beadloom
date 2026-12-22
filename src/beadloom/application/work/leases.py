"""Single-host workspace lifetime. Only the authenticated launcher owns the registry."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import secrets
from dataclasses import dataclass, field, replace
from threading import Lock
from typing import TYPE_CHECKING, TypeVar

from beadloom.application.work.protection import HostBinding, valid_binding

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


_T = TypeVar("_T")


class LeaseError(RuntimeError):
    """A grant could not be issued or safely retired."""


def _directory(path: Path) -> tuple[int, int]:
    """Record identity as well as the path. An alias or replacement is a different grant."""
    if not path.is_dir() or path.resolve(strict=True) != path:
        raise LeaseError("workspace_conflict")
    info = path.stat()
    return info.st_dev, info.st_ino


def _overlap(left: Path, right: Path) -> bool:
    return left.is_relative_to(right) or right.is_relative_to(left)


@dataclass
class _Slot:
    binding: HostBinding
    project_dir: tuple[int, int]
    work_dir: tuple[int, int]
    stop: Callable[[HostBinding], bool] | None
    effect: Lock = field(default_factory=Lock)
    fenced: bool = False
    revoking: bool = False


class LeaseRegistry:
    """One process holds this table. Restarting it cannot restore an old grant.

    authenticate() obtains the principal from the trusted transport on each use.
    An operator must fence any previous host before issuing leases on a new one.
    This table manages workspace access, independent of the durable tracker claim.
    """

    def __init__(self, *, authenticate: Callable[[], str | None]) -> None:
        self._authenticate = authenticate
        self._slots: dict[tuple[str, str, str | None], _Slot] = {}
        self._lock = Lock()

    @staticmethod
    def _key(binding: HostBinding) -> tuple[str, str, str | None]:
        return binding.project, binding.key, binding.task

    def issue(
        self, expected: HostBinding, *, stop: Callable[[HostBinding], bool] | None = None
    ) -> HostBinding:
        """Bind an operator-selected workspace. Never accept a supplied generation."""
        if self._authenticate() != expected.principal:
            raise LeaseError("unverified_identity")
        binding = replace(expected, generation=secrets.token_urlsafe(32))
        if not valid_binding(binding):
            raise LeaseError("invalid_binding")
        work = binding.workspace
        root = binding.root
        if _overlap(root, work):
            raise LeaseError("workspace_conflict")
        key = self._key(binding)
        with self._lock:
            if key in self._slots:
                raise LeaseError("already_bound")
            project_dir, work_dir = _directory(root), _directory(work)
            if project_dir == work_dir:
                raise LeaseError("workspace_conflict")
            for slot in self._slots.values():
                other = slot.binding
                if (
                    _overlap(work, other.workspace)
                    or _overlap(work, other.root)
                    or _overlap(root, other.workspace)
                    or work_dir in (slot.project_dir, slot.work_dir)
                    or project_dir == slot.work_dir
                ):
                    raise LeaseError("workspace_conflict")
            self._slots[key] = _Slot(binding, project_dir, work_dir, stop)
        return binding

    def current(self, binding: HostBinding) -> HostBinding | None:
        """A client name, a task ID and a stale copy of the grant cannot authenticate."""
        if self._authenticate() != binding.principal:
            return None
        with self._lock:
            slot = self._slots.get(self._key(binding))
            if slot is None or slot.fenced or slot.binding != binding:
                return None
            try:
                if (
                    _directory(binding.root) != slot.project_dir
                    or _directory(binding.workspace) != slot.work_dir
                ):
                    slot.fenced = True
            except (OSError, RuntimeError):
                slot.fenced = True
            return None if slot.fenced else slot.binding

    def invoke(self, binding: HostBinding, effect: Callable[[], _T]) -> _T:
        """Order a bounded launch or staging operation against retirement of this lease."""
        with self._lock:
            slot = self._slots.get(self._key(binding))
            if slot is None or slot.binding != binding:
                raise LeaseError("stale_binding")
        with slot.effect:
            if self.current(binding) != binding:
                raise LeaseError("stale_binding")
            return effect()

    def revoke(self, binding: HostBinding, retire: Callable[[HostBinding], bool]) -> None:
        """Fence first. Keep the slot occupied until the host confirms termination.

        Always stop the registered worker before the caller seals the workspace.
        Neither operation holds the global registry lock. Both are retryable.
        """
        key = self._key(binding)
        with self._lock:
            slot = self._slots.get(key)
            if slot is None or slot.binding != binding:
                raise LeaseError("stale_binding")
            if slot.revoking:
                raise LeaseError("revocation_in_progress")
            slot.fenced = True
            slot.revoking = True
        retired = False
        try:
            with slot.effect:
                stopped = slot.stop is None or slot.stop(binding) is True
                retired = stopped and retire(binding) is True
        finally:
            with self._lock:
                slot.revoking = False
                if retired:
                    del self._slots[key]
        if not retired:
            raise LeaseError("revocation_unverified")
