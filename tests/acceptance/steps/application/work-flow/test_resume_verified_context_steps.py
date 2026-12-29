"""Exercise the same read contract without session history or a client adapter."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from pytest_bdd import given, scenarios, then, when
from tests.support.flow_authority import order_host

from beadloom.application.work.inspection import Selection, inspect_work

if TYPE_CHECKING:
    from pathlib import Path

    from tests.support.flow_authority import Host

scenarios("../../../application/work-flow/resume_verified_context.feature")


@given(
    "the authority confirms a pending offer of ORD-17 to the second developer",
    target_fixture="host",
)
def _offer(tmp_path: Path) -> Host:
    return order_host(tmp_path)


@given(
    "the authority confirms a review of ORD-17 for an independent reviewer",
    target_fixture="host",
)
def _review(tmp_path: Path) -> Host:
    return order_host(tmp_path, review=True)


@given("the authority epoch changes before the answer is delivered")
def _retire(host: Host) -> None:
    host.access = replace(host.access, revision=replace(host.access.revision, epoch="restored"))


@when("the recipient opens the assignment with its ID alone", target_fixture="view")
def _read(host: Host) -> dict[str, object]:
    return inspect_work(
        host.access.root,
        Selection(task=host.access.revision.task),
        reader=host.channel(),
    )


@then("the view includes the reason for D1 and the measured 3 instead of 2")
def _observed(view: dict[str, object]) -> None:
    assert view["trust"] == "confirmed_read"
    assert view["key"] == "ORD-17"
    assert len(view["tasks"]) == 4
    assert view["decisions"][0]["id"] == "D1"
    assert view["decisions"][0]["reason"] == "Imports reuse IDs."
    assert view["evidence"][0]["expected"] == "2"
    assert view["evidence"][0]["actual"] == "3"
    assert view["checkpoint"]["number"] == 12


@then("the outstanding checks are visible without transferring ownership")
def _ownership(host: Host, view: dict[str, object]) -> None:
    assert set(view["pending"]) == {"suite", "review", "docs", "ci"}
    assert view["owner"] == host.records[0]["assignee"] == "dev-A"
    assert view["checkpoint"]["offered_to"] == "dev-B"
    assert "Accept checkpoint 12" in str(view["next"])
    assert view["allowed_actions"] == []
    assert not view["may_close"]


@then("the reviewer receives the approved scope and evidence without the author's progress")
def _withholding(view: dict[str, object]) -> None:
    assert view["scope"] == "approved"
    assert view["role"] == "review"
    assert view["review_round"] == 2
    assert view["candidate"] == "git:" + "b" * 40
    assert view["evidence"][0]["outcome"] == "passed"
    assert "WITHHELD" not in str(view)


@then("the reader receives a conflict without a decision, checkpoint or action")
def _refused(view: dict[str, object]) -> None:
    assert view["outcome"] == "conflict"
    assert view["reason"] == "stale_read"
    assert "decisions" not in view
    assert "checkpoint" not in view
    assert view["allowed_actions"] == []
