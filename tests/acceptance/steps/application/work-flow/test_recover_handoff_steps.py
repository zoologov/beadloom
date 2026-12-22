"""These steps supply separate host sessions and use a real private journal."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from pytest_bdd import given, scenarios, then, when
from tests.support.transfer_authority import Workspaces, checkpoint, executor, prepared

from beadloom.application.work.activation import resume_activation
from beadloom.application.work.tracker import PartialOperationError, TrackerError
from beadloom.application.work.transfer_model import Accept, Take

if TYPE_CHECKING:
    from pathlib import Path

    from tests.support.transfer_authority import Fixture

    from beadloom.application.work.item import Creation
    from beadloom.application.work.transfer import Transfers

scenarios("../../../application/work-flow/recover_handoff.feature")


@given("approved order work without any tracker assignments", target_fixture="project")
def _project(tmp_path: Path) -> Fixture:
    return prepared(tmp_path)


@when("the tracker stores the graph but loses its creation reply", target_fixture="first_id")
def _lose_creation(project: Fixture) -> str:
    project.tracker.lose_after = "allocate"
    with pytest.raises(PartialOperationError):
        project.activate()
    return str(project.tracker.rows[0]["id"])


@when("a fresh session recovers the activation by one allocated ID", target_fixture="created")
def _recover(project: Fixture, first_id: str) -> Creation:
    return resume_activation(project.rig.service(), first_id, project.ports())


@then("the original four tasks and three dependencies exist exactly once")
def _graph(project: Fixture, created: Creation) -> None:
    assert project.tracker.events == ["allocate"]
    assert len(project.tracker.rows) == len(created.tasks) == 4
    assert sum(len(r["dependencies"]) for r in project.tracker.rows) == 3


@then("the working document has one row for every actual ID")
def _rows(project: Fixture, created: Creation) -> None:
    active = (project.folder / "ACTIVE.md").read_text(encoding="utf-8")
    for task in created.tasks.values():
        assert active.count(task) == 1


@given("a developer owns the activated order task", target_fixture="sender")
def _claim(project: Fixture) -> Transfers:
    task = project.activate().tasks["dev"]
    owner = executor(project, task)
    owner.apply(owner.inspect(), Take(project.rig.controls.binding.base), "claim")
    return owner


@when("the tracker stores a comment and the checkpoint acknowledgement is lost")
def _interrupt(project: Fixture, sender: Transfers) -> None:
    project.tracker.lose_after = "comment"
    with pytest.raises(PartialOperationError):
        sender.apply(
            sender.inspect(), checkpoint(project.rig.controls.binding.base, "dev-B"), "save"
        )


@then("the previous checkpoint remains current and transfer is blocked")
def _partial(project: Fixture, sender: Transfers) -> None:
    view = sender.inspect()
    assert view.checkpoint == 0 and view.pending == "save"
    assert "accept" not in view.actions
    with pytest.raises(TrackerError):
        executor(project, sender.task, name="dev-B", generation="new-lease").inspect()


@when("a new session recovers the pending request from the journal", target_fixture="recipient")
def _retry(project: Fixture, sender: Transfers) -> Transfers:
    rooms = Workspaces()
    executor(project, sender.task, workspaces=rooms).retry_pending()
    return executor(project, sender.task, name="dev-B", generation="new-lease", workspaces=rooms)


@when("the intended recipient accepts the transfer twice with the same request ID")
def _accept(recipient: Transfers) -> None:
    view = recipient.inspect()
    cmd = Accept(view.checkpoint, view.candidate)
    outcome = recipient.apply(view, cmd, "accept")
    assert recipient.apply(view, cmd, "accept") == outcome
    assert outcome.owner == "dev-B" and outcome.claim_version == 2


@then("the tracker has one checkpoint comment and one reassignment")
def _once(project: Fixture, sender: Transfers) -> None:
    assert len(project.tracker.comments(sender.task)) == 1
    assert project.tracker.events.count("accept") == 1


@then("the former developer cannot write under the old claim")
def _stale(sender: Transfers) -> None:
    with pytest.raises(TrackerError):
        sender.inspect()
