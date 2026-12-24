"""One isolated execution on the host. The only successful output is a sealed proposal."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import math
import os
import time
from dataclasses import dataclass
from threading import Lock
from typing import TYPE_CHECKING, Protocol

from beadloom.application.work.policy import read_policy
from beadloom.application.work.protection import ControlChannel, Isolation, Observation, assess
from beadloom.infrastructure.work_host.boundary import Boundary
from beadloom.infrastructure.work_host.tree import provision, seal, validate_paths

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path
    from threading import Event

    from beadloom.application.work.leases import LeaseRegistry
    from beadloom.application.work.protection import HostBinding, Integration, Transitions
    from beadloom.infrastructure.work_host.tree import Tree


class DispatchError(RuntimeError):
    """The execution has no result eligible for submission."""


class Worker(Protocol):
    """A host-owned isolation boundary. No submitted code may run in prepare()."""

    @property
    def identity(self) -> str: ...
    def prepare(self) -> None: ...
    def verify(self) -> Boundary | None: ...
    def launch(self, argv: tuple[str, ...]) -> None: ...
    def wait(self, seconds: float) -> int | None: ...
    def retire(self) -> bool: ...


class Engine(Protocol):
    """The operator supplies the backend. The executor never selects one."""

    def prepare(self, workspace: Path, *, writable: bool) -> Worker: ...


@dataclass(frozen=True)
class Job:
    argv: tuple[str, ...]
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]


@dataclass(frozen=True)
class HostServices:
    registry: LeaseRegistry
    transitions: Callable[[HostBinding], Transitions | None]
    integration: Callable[[HostBinding], Integration | None]
    approved: Callable[[HostBinding, Job], bool]


def _check_workspace(binding: HostBinding) -> tuple[int, int]:
    folder = binding.workspace
    info = folder.stat()
    if (
        not hasattr(os, "geteuid")
        or info.st_uid != os.geteuid()
        or info.st_mode & 0o077
        or any(folder.iterdir())
    ):
        raise DispatchError("private_empty_workspace_required")
    return info.st_dev, info.st_ino


def _check_job(host: HostServices, binding: HostBinding, job: Job) -> None:
    validate_paths(job.inputs)
    validate_paths(job.outputs)
    if not job.argv or any("\x00" in part for part in job.argv):
        raise DispatchError("invalid_command")
    if job.outputs and (not binding.task or binding.role not in ("dev", "test", "tech-writer")):
        raise DispatchError("read_only_role")
    policy = read_policy(binding.root)
    if policy.project != binding.project or policy.digest != binding.policy:
        raise DispatchError("policy_changed")
    if host.approved(binding, job) is not True:
        raise DispatchError("job_not_approved")


def _channel(
    host: HostServices, binding: HostBinding, worker: Worker, *, writable: bool
) -> ControlChannel:
    """Only a prepared backend that verified its own denials may supply isolation."""

    def isolation() -> Isolation | None:
        started = time.monotonic()
        measured = worker.verify()
        if (
            not isinstance(measured, Boundary)
            or measured.identity != worker.identity
            or measured.writable is not writable
        ):
            return None
        proof = Observation(binding, measured.identity, started, started + 15)
        return Isolation(
            proof,
            measured.workspace,
            measured.denied,
            frozenset({binding.writer}),
            measured.exposed_credentials,
            revocable=measured.revocable,
        )

    return ControlChannel(
        binding=binding,
        current=lambda: host.registry.current(binding),
        transitions=lambda: host.transitions(binding),
        integration=lambda: host.integration(binding),
        isolation=isolation,
        clock=time.monotonic,
    )


class IsolatedRun:
    """A single-use dispatch. The operator owns the workspace after retirement.

    The trusted supervisor invokes execute and may signal cancellation from
    another thread. Failure to retire leaves the registry fenced. Retain the
    instance for retry_retirement in that case. Recovery never publishes work.
    """

    def __init__(self, host: HostServices, engine: Engine) -> None:
        self._host = host
        self._engine = engine
        self._started = Lock()
        self._binding: HostBinding | None = None
        self._worker: Worker | None = None

    def _retire(self, _: HostBinding) -> bool:
        return self._worker is None or self._worker.retire()

    def retry_retirement(self) -> None:
        if self._binding is None:
            raise DispatchError("worker_not_started")
        self._host.registry.revoke(self._binding, lambda _: True)

    def execute(
        self,
        expected: HostBinding,
        job: Job,
        *,
        timeout: float = 300.0,
        cancel: Event | None = None,
    ) -> Tree:
        if not math.isfinite(timeout) or timeout <= 0 or not self._started.acquire(blocking=False):
            raise DispatchError("invalid_dispatch")
        deadline = time.monotonic() + timeout
        registry = self._host.registry
        binding = registry.issue(expected, stop=self._retire)
        self._binding = binding
        approved: Tree | None = None
        result: Tree | None = None

        def check_time() -> None:
            if cancel is not None and cancel.is_set():
                raise DispatchError("cancelled")
            if time.monotonic() >= deadline:
                raise DispatchError("timed_out")

        def stop_and_seal(grant: HostBinding) -> bool:
            nonlocal result
            if approved is not None:
                check_time()
                info = grant.workspace.lstat()
                if (info.st_dev, info.st_ino) != workspace_identity:
                    raise DispatchError("workspace_changed")
                result = seal(binding.workspace, approved, job.outputs)
            return True

        try:
            check_time()
            workspace_identity = _check_workspace(binding)
            _check_job(self._host, binding, job)
            worker = self._engine.prepare(binding.workspace, writable=bool(job.outputs))
            self._worker = worker
            registry.invoke(binding, worker.prepare)
            channel = _channel(self._host, binding, worker, writable=bool(job.outputs))

            def require_controls() -> None:
                check_time()
                _check_job(self._host, binding, job)
                report = assess(channel)
                if not report.eligible:
                    raise DispatchError(next(iter(report.reasons.values())))
                check_time()

            require_controls()
            original = registry.invoke(
                binding,
                lambda: provision(
                    binding.root, binding.workspace, binding.candidate or binding.base, job.inputs
                ),
            )
            require_controls()
            registry.invoke(binding, lambda: worker.launch(job.argv))
            next_probe = time.monotonic() + 1
            while True:
                check_time()
                if registry.current(binding) != binding:
                    raise DispatchError("stale_binding")
                code = worker.wait(0.1)
                if code is not None:
                    if code != 0:
                        raise DispatchError("worker_failed")
                    break
                if time.monotonic() >= next_probe:
                    require_controls()
                    next_probe = time.monotonic() + 1
            require_controls()
            approved = original
        finally:
            registry.revoke(binding, stop_and_seal)
        if result is None:
            raise DispatchError("unsealed_workspace")
        return result
