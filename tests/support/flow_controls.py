"""Deterministic control providers for testing admission, never used by the launcher."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.application.work.policy import read_policy
from beadloom.application.work.protection import (
    ControlChannel,
    HostBinding,
    Integration,
    Isolation,
    Observation,
    Transitions,
)

if TYPE_CHECKING:
    from pathlib import Path


@dataclass
class ControlRig:
    root: Path
    binding: HostBinding
    transitions: Transitions | None
    integration: Integration | None
    isolation: Isolation | None
    live: bool = True
    now: float = 50.0

    def channel(self) -> ControlChannel:
        return ControlChannel(
            binding=self.binding,
            current=lambda: self.binding if self.live else None,
            transitions=lambda: self.transitions,
            integration=lambda: self.integration,
            isolation=lambda: self.isolation,
            clock=lambda: self.now,
        )


def control_rig(tmp_path: Path, *, issue_log: bool = False) -> ControlRig:
    root = tmp_path / "project"
    config = root / ".beadloom"
    config.mkdir(parents=True)
    text = "work: {version: 1, project_id: shop}\n"
    if issue_log:
        text += "issue_log: {path: development/Issues.md, ledger: development/Issues}\n"
    (config / "config.yml").write_text(text, encoding="utf-8")
    workspace = tmp_path / "worker"
    workspace.mkdir()
    binding = HostBinding(
        root=root.resolve(),
        project="shop",
        policy=read_policy(root).digest,
        epoch="epoch-1",
        key="ORD-17",
        principal="planner-A",
        role="explore",
        generation="lease-1",
        writer="trusted-writer",
        target="refs/heads/main",
        base="git:" + "a" * 40,
        verifier="trusted-ci",
        check="workflow",
        workspace=workspace.resolve(),
    )

    def sample(ref: str) -> Observation:
        return Observation(binding, ref, observed_at=40.0, expires_at=60.0)

    return ControlRig(
        root,
        binding,
        Transitions(
            sample("journal-1"),
            guards=frozenset({"identity", "scope", "stage", "ownership", "evidence"}),
            hooks=frozenset({"before", "after", "readback"}),
        ),
        Integration(
            sample("target-1"),
            target=binding.target,
            head=binding.base,
            required=((binding.check, binding.verifier),),
            bypass=frozenset(),
        ),
        Isolation(
            sample("workspace-1"),
            workspace=binding.workspace,
            denied=frozenset({"worker", "child", "candidate"}),
            writers=frozenset({binding.writer}),
            exposed_credentials=frozenset(),
            revocable=True,
        ),
    )
