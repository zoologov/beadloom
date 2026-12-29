"""No payload can start or yield a proposal without the host's current decision."""

from __future__ import annotations

from dataclasses import dataclass, replace
from threading import Event
from typing import TYPE_CHECKING

import pytest
from tests.support.work_dispatch import host_services

from beadloom.application.work.launcher import DispatchError, IsolatedRun, Job
from beadloom.application.work.leases import LeaseError
from beadloom.infrastructure.work_host.boundary import Boundary
from beadloom.infrastructure.work_host.tree import TreeError

if TYPE_CHECKING:
    from pathlib import Path


@dataclass
class Executor:
    path: Path
    retired: bool = False
    launched: bool = False
    writable: bool = False
    can_retire: bool = True
    healthy: bool = True
    silent: bool = False
    exit_code: int | None = 0
    identity: str = "fixture"

    def prepare(self) -> None:
        assert not list(self.path.iterdir())

    def verify(self) -> Boundary | None:
        if not self.healthy:
            raise RuntimeError("unverified")
        if self.silent:
            return None
        return Boundary(
            self.identity,
            self.path,
            self.writable,
            frozenset({"worker", "child", "candidate"}),
            frozenset(),
            True,
        )

    def launch(self, argv: tuple[str, ...]) -> None:
        assert argv == ("execute",)
        assert (self.path / "start.txt").read_text(encoding="utf-8") == "base"
        assert not (self.path / "private.txt").exists()
        self.launched = True
        if self.writable:
            (self.path / "result").write_bytes(b"result")

    def wait(self, seconds: float) -> int | None:
        return self.exit_code

    def retire(self) -> bool:
        self.retired = self.can_retire
        return self.retired


class Engine:
    def __init__(self, executor: Executor) -> None:
        self.executor = executor

    def prepare(self, workspace: Path, *, writable: bool) -> Executor:
        assert workspace == self.executor.path
        self.executor.writable = writable
        return self.executor


_JOB = Job(("execute",), ("start.txt",), ("result",))


def test_the_writer_seals_a_successful_change_without_applying_it(tmp_path: Path) -> None:
    binding, host = host_services(tmp_path)
    executor = Executor(binding.workspace)
    run = IsolatedRun(host, Engine(executor))
    result = run.execute(binding, _JOB)
    assert executor.retired and result.changes == ("result",)
    assert result.revision == binding.candidate
    assert not (binding.root / "result").exists()
    assert (binding.root / "start.txt").read_text(encoding="utf-8") == "local edit"
    with pytest.raises(DispatchError):
        run.execute(binding, _JOB)


@pytest.mark.parametrize(
    "failure", ["denied", "unprotected", "workspace", "policy", "identity", "cancelled"]
)
def test_a_failed_control_stops_dispatch_before_user_code(tmp_path: Path, failure: str) -> None:
    binding, host = host_services(tmp_path)
    executor = Executor(binding.workspace)
    cancel = Event()
    if failure == "denied":
        host = replace(host, approved=lambda *_: False)
    elif failure == "unprotected":
        host = replace(host, integration=lambda _: None)
    elif failure == "workspace":
        executor.healthy = False
    elif failure == "policy":
        binding = replace(binding, policy="changed")
    elif failure == "identity":
        binding = replace(binding, principal="other")
    elif failure == "cancelled":
        cancel.set()
    with pytest.raises((DispatchError, LeaseError)):
        IsolatedRun(host, Engine(executor)).execute(binding, _JOB, cancel=cancel)
    assert not executor.launched
    assert not list(binding.workspace.iterdir())


def test_the_target_is_rechecked_before_a_proposal_can_leave_the_host(tmp_path: Path) -> None:
    binding, host = host_services(tmp_path)
    executor = Executor(binding.workspace)
    provider = host.integration
    host = replace(host, integration=lambda b: None if executor.launched else provider(b))
    with pytest.raises(DispatchError, match="integration_unverified"):
        IsolatedRun(host, Engine(executor)).execute(binding, _JOB)
    assert executor.launched and executor.retired


def test_an_unconfirmed_retirement_keeps_the_slot_until_host_recovery(tmp_path: Path) -> None:
    binding, host = host_services(tmp_path)
    executor = Executor(binding.workspace, can_retire=False)
    run = IsolatedRun(host, Engine(executor))
    with pytest.raises(LeaseError, match="revocation_unverified"):
        run.execute(binding, _JOB)
    with pytest.raises(LeaseError, match="already_bound"):
        host.registry.issue(binding)
    executor.can_retire = True
    run.retry_retirement()
    assert executor.retired


def test_supplied_outputs_do_not_grant_a_reviewer_write_access(tmp_path: Path) -> None:
    binding, host = host_services(tmp_path)
    executor = Executor(binding.workspace)
    with pytest.raises(DispatchError, match="read_only"):
        IsolatedRun(host, Engine(executor)).execute(replace(binding, role="review"), _JOB)
    assert not executor.launched


def test_a_worker_cannot_publish_a_file_it_was_not_allowed_to_change(tmp_path: Path) -> None:
    binding, host = host_services(tmp_path)
    executor = Executor(binding.workspace)
    with pytest.raises(TreeError):
        IsolatedRun(host, Engine(executor)).execute(binding, replace(_JOB, outputs=("start.txt",)))
    assert executor.retired


def test_a_nonzero_worker_exit_prevents_a_successful_seal(tmp_path: Path) -> None:
    binding, host = host_services(tmp_path)
    executor = Executor(binding.workspace, exit_code=42)
    with pytest.raises(DispatchError, match="worker_failed"):
        IsolatedRun(host, Engine(executor)).execute(binding, _JOB)
    assert executor.retired


def test_an_engine_returning_no_evidence_cannot_open_a_workspace(tmp_path: Path) -> None:
    binding, host = host_services(tmp_path)
    executor = Executor(binding.workspace, silent=True)
    with pytest.raises(DispatchError, match="isolation_unverified"):
        IsolatedRun(host, Engine(executor)).execute(binding, _JOB)
    assert not executor.launched and executor.retired


def test_illegal_output_path_is_refused_before_the_invocation(tmp_path: Path) -> None:
    binding, host = host_services(tmp_path)
    executor = Executor(binding.workspace)
    with pytest.raises(TreeError):
        IsolatedRun(host, Engine(executor)).execute(binding, replace(_JOB, outputs=("../other",)))
    assert not executor.launched


def test_a_swapped_workspace_during_retirement_cannot_produce_a_result(tmp_path: Path) -> None:
    binding, host = host_services(tmp_path)

    class Replacing(Executor):
        def retire(self) -> bool:
            self.path.rename(tmp_path / "replaced")
            self.path.mkdir()
            (self.path / "start.txt").write_bytes(b"base")
            (self.path / "result").write_bytes(b"from another directory")
            return super().retire()

    executor = Replacing(binding.workspace)
    with pytest.raises(DispatchError, match="workspace_changed"):
        IsolatedRun(host, Engine(executor)).execute(binding, _JOB)


def test_no_launch_after_the_lease_is_revoked_during_authorisation(tmp_path: Path) -> None:
    binding, host = host_services(tmp_path)
    checks = []

    def approve(subject, job):
        checks.append(job)
        if len(checks) == 3:
            host.registry.revoke(subject, lambda _: True)
        return True

    executor = Executor(binding.workspace)
    with pytest.raises((DispatchError, LeaseError)):
        IsolatedRun(replace(host, approved=approve), Engine(executor)).execute(binding, _JOB)
    assert not executor.launched and executor.retired
