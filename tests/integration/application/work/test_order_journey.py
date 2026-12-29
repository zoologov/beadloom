"""Acceptance checks that cross the boundary between the live host and the Git verifier."""

from __future__ import annotations

from dataclasses import replace

from tests.support.committed_project import git
from tests.support.role_authority import Scenario
from tests.support.transfer_authority import prepared

from beadloom.application.work.git_handoff import GitWorkspaces, Measurements
from beadloom.application.work.item import Item
from beadloom.application.work.protection import valid_binding


def test_the_maintainer_can_verify_a_real_head_without_impersonating_an_assignment(tmp_path):
    project = prepared(tmp_path, issues=(), versioned=True)
    s = Scenario(tmp_path, project=project)
    authority = s.coordinator()
    control = authority.controls.binding
    assert valid_binding(control) and control.task is None and control.candidate is None
    rooms = GitWorkspaces(s.rig.journal, lambda *_: Measurements((), (), ()), lambda *_: None)
    with s.rig.journal.locked() as tx:
        item = Item.unpack(tx.read("ORD-17").payload)
    current = rooms.verify(control, s.revision, item.approval)
    assert current is not None and current.revision == s.revision
    assert rooms.verify(replace(control, role="dev"), s.revision, item.approval) is None

    def changed(*args):
        git(
            control.root,
            "-c",
            "user.name=Tester",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "next",
            "--allow-empty",
        )
        return Measurements((), (), ())

    assert replace(rooms, measure=changed).verify(control, s.revision, item.approval) is None
    assert rooms.verify(control, s.revision, item.approval) is None
