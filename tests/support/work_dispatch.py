"""Trusted fixture inputs shared by the isolated dispatch and lifecycle tests."""

from __future__ import annotations

import time
from dataclasses import replace
from typing import TYPE_CHECKING

from beadloom.application.work.launcher import HostServices
from beadloom.application.work.leases import LeaseRegistry
from beadloom.application.work.protection import Integration, Observation, Transitions
from tests.support.committed_project import commit_project
from tests.support.flow_controls import control_rig

if TYPE_CHECKING:
    from pathlib import Path

    from beadloom.application.work.protection import HostBinding


def host_services(tmp_path: Path) -> tuple[HostBinding, HostServices]:
    rig = control_rig(tmp_path)
    rig.binding.workspace.chmod(0o700)
    (rig.root / "start.txt").write_text("base", encoding="utf-8")
    (rig.root / "private.txt").write_text("hidden", encoding="utf-8")
    commit = "git:" + commit_project(rig.root)
    binding = replace(
        rig.binding, base=commit, candidate=commit, role="dev", task="shop-dev", claim=1
    )
    (rig.root / "start.txt").write_text("local edit", encoding="utf-8")
    assert rig.transitions and rig.integration
    rules, branch = rig.transitions, rig.integration

    def observed(subject: HostBinding) -> Observation:
        now = time.monotonic()
        return Observation(subject, "verified-fixture", now, now + 30)

    def transitions(subject: HostBinding) -> Transitions:
        return replace(rules, observation=observed(subject))

    def integration(subject: HostBinding) -> Integration:
        return replace(branch, head=commit, observation=observed(subject))

    return binding, HostServices(
        registry=LeaseRegistry(authenticate=lambda: binding.principal),
        transitions=transitions,
        integration=integration,
        approved=lambda grant, job: (
            grant.project == binding.project and job.inputs == ("start.txt",)
        ),
    )
