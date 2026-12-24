"""Check all three controls on the host side. No proof comes from a client argument."""

from __future__ import annotations

import json
from dataclasses import replace
from itertools import product
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from beadloom.application.work.leases import LeaseError, LeaseRegistry
from beadloom.application.work.protection import assess
from beadloom.services.cli import main
from tests.support.flow_controls import control_rig

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("transitions", "integration", "isolation"), list(product([False, True], repeat=3))
)
def test_all_controls_are_required_even_for_a_first_draft(
    tmp_path: Path, transitions: bool, integration: bool, isolation: bool
) -> None:
    rig = control_rig(tmp_path)
    if not transitions:
        rig.transitions = None
    if not integration:
        rig.integration = None
    if not isolation:
        rig.isolation = None
    decision = assess(rig.channel())
    assert decision.eligible is (transitions and integration and isolation)
    assert decision.controls == {
        "transitions": "pass" if transitions else "unverified",
        "integration": "pass" if integration else "unverified",
        "isolation": "pass" if isolation else "unverified",
    }


@pytest.mark.parametrize(
    "changed",
    [
        "guard",
        "hook",
        "target",
        "head",
        "issuer",
        "absent_check",
        "bypass",
        "workspace",
        "no_child",
        "credential",
        "writer",
        "no_revocation",
        "clock",
        "stale",
        "generation",
        "project",
        "principal",
        "role",
        "policy",
        "epoch",
        "work_key",
        "missing_reference",
    ],
)
def test_a_valid_observation_for_some_other_action_cannot_be_reused(
    tmp_path: Path, changed: str
) -> None:
    rig = control_rig(tmp_path)
    a, b, c = rig.transitions, rig.integration, rig.isolation
    assert a and b and c
    if changed == "guard":
        rig.transitions = replace(a, guards=a.guards - {"identity"})
    elif changed == "hook":
        rig.transitions = replace(a, hooks=a.hooks - {"readback"})
    elif changed == "target":
        rig.integration = replace(b, target="refs/heads/other")
    elif changed == "head":
        rig.integration = replace(b, head="git:" + "b" * 40)
    elif changed == "issuer":
        rig.integration = replace(b, required=(("workflow", "unknown"),))
    elif changed == "absent_check":
        rig.integration = replace(b, required=())
    elif changed == "bypass":
        rig.integration = replace(b, bypass=frozenset({"worker"}))
    elif changed == "workspace":
        rig.isolation = replace(c, workspace=rig.root)
    elif changed == "no_child":
        rig.isolation = replace(c, denied=c.denied - {"child"})
    elif changed == "credential":
        rig.isolation = replace(c, exposed_credentials=frozenset({"publish"}))
    elif changed == "writer":
        rig.isolation = replace(c, writers=frozenset({rig.binding.writer, "agent"}))
    elif changed == "no_revocation":
        rig.isolation = replace(c, revocable=False)
    elif changed == "clock":
        rig.now = 20
    elif changed == "stale":
        rig.now = 60
    elif changed == "missing_reference":
        rig.isolation = replace(c, observation=replace(c.observation, reference=""))
    else:
        field = "key" if changed == "work_key" else changed
        stale = replace(rig.binding, **{field: "other"})
        rig.isolation = replace(c, observation=replace(c.observation, subject=stale))
    decision = assess(rig.channel())
    assert not decision.eligible
    assert decision.reasons


def test_revocation_invalidates_all_subsequent_decisions(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    channel = rig.channel()
    assert assess(channel).eligible
    rig.live = False
    assert not assess(channel).eligible
    rig.live = True
    rig.binding = replace(rig.binding, generation="lease-2")
    assert not assess(channel).eligible
    assert not assess(rig.channel()).eligible


def test_revocation_during_probes_cannot_produce_a_passing_admission(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    channel = replace(rig.channel(), current=Mock(side_effect=[rig.binding, None]))
    assert not assess(channel).eligible


def test_timeout_reports_a_gap_without_leaking_provider_text(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    channel = replace(rig.channel(), integration=Mock(side_effect=TimeoutError("sensitive")))
    result = assess(channel)
    assert not result.eligible
    assert result.reasons["integration"] == "integration_unverified"
    assert "sensitive" not in str(result)


def test_a_positive_assessment_never_approves_a_plan(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    result = CliRunner().invoke(
        main,
        ["flow", "--project", str(rig.root), "task-init", "--request", "-", "--json"],
        input='{"action":"create","approved":true}',
        obj={"work_controls": rig.channel()},
    )
    report = json.loads(result.stdout)
    assert result.exit_code == 2
    assert report["controls"] == dict.fromkeys(["transitions", "integration", "isolation"], "pass")
    assert report["reason"] == "transition_unavailable"
    assert "context_receipt" not in report
    assert report["allowed_actions"] == []
    assert not (rig.root / "development").exists()


def test_a_missing_control_is_named_without_running_a_transition(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    rig.isolation = None
    result = CliRunner().invoke(
        main,
        ["flow", "--project", str(rig.root), "coordinator", "--request", "-", "--json"],
        input='{"isolation":"pass"}',
        obj={"work_controls": rig.channel()},
    )
    report = json.loads(result.stdout)
    assert result.exit_code == 2
    assert report["reason"] == "isolation_unverified"
    assert report["allowed_actions"] == []
    assert not report["may_close"]


def test_control_channel_cannot_be_rebound_by_selecting_a_different_project(
    tmp_path: Path,
) -> None:
    rig = control_rig(tmp_path)
    other = control_rig(tmp_path / "other")
    probe = Mock(side_effect=AssertionError)
    result = CliRunner().invoke(
        main,
        ["flow", "--project", str(other.root), "--json"],
        obj={"work_controls": replace(rig.channel(), isolation=probe)},
    )
    assert result.exit_code == 1
    assert json.loads(result.stdout)["reason"] == "binding_mismatch"
    probe.assert_not_called()


def test_the_host_verifies_identity_before_issuing_and_on_each_use(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    actors = ["other"]
    registry = LeaseRegistry(authenticate=lambda: actors[0])
    with pytest.raises(LeaseError, match="identity"):
        registry.issue(rig.binding)
    actors[0] = rig.binding.principal
    lease = registry.issue(rig.binding)
    assert lease.generation != rig.binding.generation
    assert registry.current(lease) == lease
    actors[0] = "other"
    assert registry.current(lease) is None


def test_a_stale_lease_cannot_revoke_a_successor(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    registry = LeaseRegistry(authenticate=lambda: rig.binding.principal)
    lease = registry.issue(rig.binding)
    with pytest.raises(LeaseError, match="already_bound"):
        registry.issue(rig.binding)
    seen = []

    def retire(current):
        seen.append(registry.current(current))
        return True

    registry.revoke(lease, retire)
    assert seen == [None]
    next_lease = registry.issue(rig.binding)
    assert next_lease.generation != lease.generation
    assert registry.current(lease) is None
    with pytest.raises(LeaseError, match="stale"):
        registry.revoke(lease, retire)
    assert registry.current(next_lease) == next_lease
    assert seen == [None]


def test_revoke_failure_keeps_the_workspace_fenced_until_verified(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    registry = LeaseRegistry(authenticate=lambda: rig.binding.principal)
    lease = registry.issue(rig.binding)
    with pytest.raises(LeaseError, match="revocation_unverified"):
        registry.revoke(lease, lambda _: False)
    assert registry.current(lease) is None
    with pytest.raises(LeaseError, match="already_bound"):
        registry.issue(rig.binding)
    registry.revoke(lease, lambda _: True)
    assert registry.issue(rig.binding) != lease


def test_two_assignments_cannot_share_nested_writable_workspaces(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    registry = LeaseRegistry(authenticate=lambda: rig.binding.principal)
    registry.issue(rig.binding)
    subdir = rig.binding.workspace / "other"
    subdir.mkdir()
    with pytest.raises(LeaseError, match="workspace_conflict"):
        registry.issue(replace(rig.binding, key="ORD-18", workspace=subdir))


def test_verifier_identity_must_be_separate_from_the_submitter(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    rig.binding = replace(rig.binding, verifier=rig.binding.principal)
    result = assess(rig.channel())
    assert not result.eligible
    assert result.reasons["integration"] == "stale_binding"


def test_badly_formed_control_data_does_not_escape_as_an_exception(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    channel = replace(rig.channel(), isolation=Mock(return_value={"pass": True}))
    result = assess(channel)
    assert not result.eligible
    assert result.reasons["isolation"] == "isolation_unverified"


def test_a_retired_workspace_cannot_be_used_to_read_another_checkpoint(tmp_path: Path) -> None:
    from tests.support.flow_authority import order_host

    host = order_host(tmp_path)
    controls = control_rig(tmp_path / "provider")
    stamp = host.access.revision
    controls.binding = replace(
        controls.binding,
        root=host.access.root,
        principal=host.access.principal,
        policy=stamp.policy,
        epoch=stamp.epoch,
        role=stamp.role,
        task=stamp.task,
        claim=stamp.claim,
        base=stamp.base,
        candidate=stamp.candidate,
    )
    controls.live = False
    load = Mock(return_value=host.handoff)
    result = CliRunner().invoke(
        main,
        ["flow", "--project", str(tmp_path), "--task", stamp.task, "--json"],
        obj={
            "work_reader": replace(host.channel(), load=load),
            "work_controls": controls.channel(),
        },
    )
    assert result.exit_code == 1
    assert json.loads(result.stdout)["reason"] == "stale_binding"
    load.assert_not_called()
    assert "WITHHELD" not in result.stdout


def test_an_unexpected_provider_failure_cannot_print_private_data(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    channel = replace(rig.channel(), transitions=Mock(side_effect=RuntimeError("private detail")))
    answer = assess(channel)
    assert not answer.eligible
    assert answer.reasons["transitions"] == "transitions_unverified"
    assert "private detail" not in str(answer)


def test_a_provider_cannot_replace_the_host_clock_with_a_boolean(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    assert rig.transitions
    rig.transitions = replace(
        rig.transitions, observation=replace(rig.transitions.observation, observed_at=False)
    )
    assert not assess(rig.channel()).eligible


def test_replacing_a_directory_does_not_reactivate_a_workspace(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    registry = LeaseRegistry(authenticate=lambda: rig.binding.principal)
    lease = registry.issue(rig.binding)
    lease.workspace.rename(tmp_path / "retired")
    lease.workspace.mkdir()
    assert registry.current(lease) is None


def test_an_existing_checkout_cannot_become_a_second_workers_scratch(tmp_path: Path) -> None:
    rig = control_rig(tmp_path)
    registry = LeaseRegistry(authenticate=lambda: rig.binding.principal)
    registry.issue(rig.binding)
    other = control_rig(tmp_path / "elsewhere")
    with pytest.raises(LeaseError, match="workspace_conflict"):
        registry.issue(replace(other.binding, key="ORD-18", workspace=rig.root))


def test_retirement_and_access_are_serialised_without_holding_the_backend_lock(
    tmp_path: Path,
) -> None:
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    rig = control_rig(tmp_path)
    registry = LeaseRegistry(authenticate=lambda: rig.binding.principal)
    lease = registry.issue(rig.binding)
    entered = Event()
    done = Event()

    def backend(_):
        entered.set()
        return done.wait(5)

    with ThreadPoolExecutor(max_workers=2) as pool:
        future = pool.submit(registry.revoke, lease, backend)
        try:
            assert entered.wait(5)
            assert registry.current(lease) is None
            with pytest.raises(LeaseError, match="revocation_in_progress"):
                registry.revoke(lease, lambda _: True)
        finally:
            done.set()
        future.result(timeout=5)
    assert registry.current(lease) is None


def test_confirmed_context_is_withheld_when_a_lease_ends_during_the_read(tmp_path: Path) -> None:
    from tests.support.flow_authority import order_host

    project = tmp_path / "checkout"
    project.mkdir()
    host = order_host(project)
    rig = control_rig(tmp_path / "provider")
    stamp = host.access.revision
    registry = LeaseRegistry(authenticate=lambda: host.access.principal)
    lease = registry.issue(
        replace(
            rig.binding,
            root=project.resolve(),
            principal=host.access.principal,
            workspace=rig.binding.workspace,
            role=stamp.role,
            task=stamp.task,
            claim=stamp.claim,
            policy=stamp.policy,
            epoch=stamp.epoch,
            candidate=stamp.candidate,
            base=stamp.base,
        )
    )
    assert rig.transitions and rig.integration and rig.isolation
    rig.binding = lease
    rig.transitions = replace(
        rig.transitions, observation=replace(rig.transitions.observation, subject=lease)
    )
    rig.integration = replace(
        rig.integration,
        head=lease.base,
        observation=replace(rig.integration.observation, subject=lease),
    )
    rig.isolation = replace(
        rig.isolation, observation=replace(rig.isolation.observation, subject=lease)
    )
    bound = replace(rig.channel(), current=lambda: registry.current(lease))
    args = ["flow", "--project", str(host.access.root), "--task", stamp.task, "--json"]
    obj = {"work_reader": host.channel(), "work_controls": bound}
    success = CliRunner().invoke(main, args, obj=obj)
    assert success.exit_code == 0, success.output
    public = json.loads(success.stdout)
    assert public["trust"] == "confirmed_read"
    assert public["preflight"] == "eligible"
    assert not public["allowed_actions"]
    assert lease.generation not in success.stdout

    def withdraw():
        registry.revoke(lease, lambda _: True)
        return host.handoff

    obj["work_reader"] = replace(host.channel(), load=withdraw)
    aborted = CliRunner().invoke(main, args, obj=obj)
    assert aborted.exit_code == 1
    assert json.loads(aborted.stdout)["reason"] == "stale_binding"
    assert "WITHHELD" not in aborted.stdout
    assert "D1" not in aborted.stdout
