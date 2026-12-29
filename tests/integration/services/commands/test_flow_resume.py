"""Inspect a host-confirmed hand-off through public entry points, without granting a write."""

from __future__ import annotations

import json
from dataclasses import replace
from typing import TYPE_CHECKING
from unittest.mock import Mock, patch

import pytest
from click.testing import CliRunner

from beadloom.application.work.inspection import Selection, inspect_work
from beadloom.services.cli import main
from tests.support.flow_authority import order_host

if TYPE_CHECKING:
    from pathlib import Path

    from beadloom.application.work.authority import Handoff, ReadChannel


def _cli(root: Path, channel: ReadChannel, *args: str, code: int = 0) -> dict[str, object]:
    result = CliRunner().invoke(
        main, ["flow", "--project", str(root), *args, "--json"], obj={"work_reader": channel}
    )
    assert result.exit_code == code, (result.output, result.exception)
    payload: dict[str, object] = json.loads(result.stdout)
    assert payload["allowed_actions"] == []
    assert not payload["may_close"]
    assert "context_receipt" not in payload
    return payload


def test_the_recipient_recovers_the_approved_facts_from_one_id(tmp_path: Path) -> None:
    host = order_host(tmp_path)
    with patch("beadloom.services.bd_seam.work.run_bd") as untrusted:
        view = _cli(tmp_path, host.channel(), "--task", "shop-93c")
        another = _cli(tmp_path, host.channel(), "checkpoint", "--task", "shop-93c")
        by_key = _cli(tmp_path, host.channel(), "coordinator", "--key", "ORD-17")
        untrusted.assert_not_called()
    assert view["trust"] == "confirmed_read"
    assert view["version"] == 27
    assert view["claim_version"] == 4
    assert view["ownership_verified"] is True
    assert view["owner"] == "dev-A"
    assert view["scope"] == "approved"
    assert view["candidate"] == "git:" + "a" * 40
    assert view["key"] == "ORD-17"
    assert view["tasks"] == ["shop-7nl", "shop-93c", "shop-d0g", "shop-s3t"]
    assert view["missing"] == []
    assert "Imports reuse IDs." in str(view["decisions"])
    assert "Preserve the public signature." in view["constraints"]
    assert view["checkpoint"]["number"] == 12
    assert view["checkpoint"]["offered_to"] == "dev-B"
    assert view["evidence"][0]["actual"] == "3"
    assert view["evidence"][0]["expected"] == "2"
    assert view["evidence"][0]["outcome"] == "failed"
    assert view["pending"]["suite"] == "targeted check first"
    assert view["next"] == ["Accept checkpoint 12 and reproduce the failure."]
    for field in ("goal", "checkpoint", "decisions", "evidence", "pending", "next"):
        assert view[field] == another[field] == by_key[field]
    assert host.records[0]["assignee"] == "dev-A"


def test_a_review_does_not_release_the_authors_progress_or_notes(tmp_path: Path) -> None:
    host = order_host(tmp_path, review=True)
    for args in [("--task", "shop-s3t"), ("--key", "ORD-17")]:
        view = _cli(tmp_path, host.channel(), *args)
        assert view["review_round"] == 2
        assert view["checkpoint"]["number"] == 12
        assert view["candidate"] == "git:" + "b" * 40
        assert "WITHHELD" not in str(view)
        assert "D1" in str(view["decisions"])
        assert "independent" in str(view["next"]).lower()


def test_a_read_channel_is_never_selected_from_checkout_or_argv(tmp_path: Path) -> None:
    host = order_host(tmp_path)
    local = tmp_path / ".beadloom"
    (local / "work_reader.json").write_text('{"principal":"dev-B"}', encoding="utf-8")
    preview = inspect_work(tmp_path, Selection(task="shop-93c"), tracker=lambda _: host.records)
    assert preview["trust"] == "local_preview"
    assert "goal" not in preview
    assert "WITHHELD" not in str(preview)
    denied = _cli(tmp_path, host.channel(), "checkpoint", "--request", "-", code=2)
    assert denied["outcome"] == "unavailable"


@pytest.mark.parametrize(
    "selector",
    [("--task", "shop-s3t"), ("--key", "OTHER")],
)
def test_the_audience_and_binding_are_checked_before_loading_private_data(
    tmp_path: Path, selector: tuple[str, str]
) -> None:
    channel = order_host(tmp_path).channel()
    load = Mock(side_effect=AssertionError("must not load"))
    tracker = Mock(side_effect=AssertionError("must not read tracker"))
    view = _cli(tmp_path, replace(channel, load=load, tracker=tracker), *selector, code=1)
    assert view["reason"] == "binding_mismatch"
    load.assert_not_called()
    tracker.assert_not_called()


def test_a_copied_configuration_cannot_read_the_original_binding(tmp_path: Path) -> None:
    source = tmp_path / "first"
    source.mkdir()
    host = order_host(source)
    other = tmp_path / "another"
    other.mkdir()
    order_host(other)
    reader = replace(host.channel(), load=Mock(side_effect=AssertionError))
    report = _cli(other, reader, "--task", "shop-93c", code=1)
    assert report["reason"] == "binding_mismatch"


@pytest.mark.parametrize("change", ["epoch", "version", "claim", "candidate", "principal"])
def test_revocation_during_the_read_discloses_nothing(tmp_path: Path, change: str) -> None:
    host = order_host(tmp_path)
    grant = host.access
    version = grant.revision
    changes = {
        "epoch": replace(version, epoch="new"),
        "version": replace(version, version=28),
        "claim": replace(version, claim=5),
        "candidate": replace(version, candidate="git:" + "c" * 40),
        "principal": version,
    }
    newer = replace(grant, revision=changes[change])
    if change == "principal":
        newer = replace(newer, principal="another")
    channel = replace(host.channel(), current=Mock(side_effect=[grant, newer]))
    view = _cli(tmp_path, channel, "--task", "shop-93c", code=1)
    assert view["reason"] == "stale_read"
    assert "goal" not in view
    assert "dev-A" not in str(view)


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ("approval", "approval_changed"),
        ("scope", "scope_conflict"),
        ("role", "assignment_changed"),
        ("owner", "stale_claim"),
        ("target", "not_recipient"),
        ("version", "stale_read"),
        ("checkpoint", "checkpoint_changed"),
        ("evidence", "stale_evidence"),
        ("policy", "policy_changed"),
        ("omission", "incomplete_evidence"),
    ],
)
def test_conflicting_sources_cannot_publish_a_mixed_snapshot(
    tmp_path: Path, change: str, reason: str
) -> None:
    host = order_host(tmp_path)
    data = host.handoff
    if change == "approval":
        brief = tmp_path / "development/docs/features/ORD-17/BRIEF.md"
        brief.write_text(brief.read_text(encoding="utf-8") + "changed", encoding="utf-8")
    elif change == "scope":
        data = replace(data, changed_paths=("../secret",))
    elif change == "role":
        host.records[1]["metadata"]["beadloom_role"] = "dev"
    elif change == "owner":
        host.records[0]["assignee"] = "new owner"
    elif change == "target":
        host.access = replace(host.access, principal="other")
    elif change == "version":
        data = replace(data, revision=replace(data.revision, version=1))
    elif change == "checkpoint":
        data = replace(data, checkpoint=replace(data.checkpoint, number=11))
    elif change == "evidence":
        data = replace(data, evidence=(replace(data.evidence[0], candidate="git:" + "b" * 40),))
    elif change == "policy":
        (tmp_path / ".beadloom/flow.yml").write_text("stack: [python]", encoding="utf-8")
    else:
        data = replace(data, pending=())
    host.handoff = data
    report = _cli(tmp_path, host.channel(), "--task", "shop-93c", code=1)
    assert report["reason"] == reason
    assert "WITHHELD" not in str(report)
    assert "decisions" not in report


def test_a_registered_reader_cannot_fall_back_to_an_export_on_error(tmp_path: Path) -> None:
    host = order_host(tmp_path)
    reader = replace(host.channel(), tracker=lambda: None)
    view = _cli(tmp_path, reader, "--task", "shop-93c", code=2)
    assert view["reason"] == "tracker_offline"
    assert "WITHHELD" not in str(view)


def test_a_developer_cannot_receive_an_independent_review_view(tmp_path: Path) -> None:
    host = order_host(tmp_path, review=True)
    host.handoff = replace(host.handoff, implementers=("review-C",))
    report = _cli(tmp_path, host.channel(), "--task", "shop-s3t", code=1)
    assert report["reason"] == "independent_review_required"
    assert "WITHHELD" not in str(report)


@pytest.mark.parametrize(
    ("changed", "expected"),
    [
        ("tracker", "stale_claim"),
        ("policy", "policy_changed"),
        ("document", "approval_changed"),
        ("index", "graph_unavailable"),
    ],
)
def test_a_change_during_loading_is_checked_before_publication(
    tmp_path: Path, changed: str, expected: str
) -> None:
    host = order_host(tmp_path)

    def race() -> Handoff:
        if changed == "tracker":
            host.records[0]["assignee"] = "other"
        elif changed == "policy":
            (tmp_path / ".beadloom/flow.yml").write_text("language: it", encoding="utf-8")
        elif changed == "document":
            (tmp_path / "development/docs/features/ORD-17/BRIEF.md").write_text(
                "Changed after approval", encoding="utf-8"
            )
        else:
            (tmp_path / ".beadloom/beadloom.db").rename(tmp_path / "unavailable.db")
        return host.handoff

    expected_code = 2 if changed == "index" else 1
    report = _cli(
        tmp_path, replace(host.channel(), load=race), "--task", "shop-93c", code=expected_code
    )
    assert report["reason"] == expected
    assert "WITHHELD" not in str(report)
    assert "decisions" not in report


def test_an_incomplete_operation_does_not_publish_an_unconfirmed_checkpoint(
    tmp_path: Path,
) -> None:
    host = order_host(tmp_path)
    reader = replace(host.channel(), load=lambda: None)
    answer = _cli(tmp_path, reader, "--task", "shop-93c", code=2)
    assert answer["reason"] == "checkpoint_unavailable"
    assert "candidate" not in answer


def test_an_inaccessible_host_does_not_disclose_an_exception(tmp_path: Path) -> None:
    host = order_host(tmp_path)
    reader = replace(host.channel(), current=Mock(side_effect=TimeoutError("WITHHELD")))
    result = _cli(tmp_path, reader, "--task", "shop-93c", code=2)
    assert result["reason"] == "read_unavailable"
    assert "WITHHELD" not in str(result)


def test_a_human_reviewer_does_not_see_private_text(tmp_path: Path) -> None:
    host = order_host(tmp_path, review=True)
    result = CliRunner().invoke(
        main,
        ["flow", "--project", str(tmp_path), "--task", "shop-s3t"],
        obj={"work_reader": host.channel()},
    )
    assert result.exit_code == 0
    assert "WITHHELD" not in result.output
    assert "Imports reuse IDs." in result.stdout
    assert "order-count" in result.stdout
    assert "shop-s3t" in result.stdout
    assert "read-only" in result.stdout


def test_the_frozen_sender_is_not_told_to_continue_the_offer(tmp_path: Path) -> None:
    host = order_host(tmp_path)
    host.access = replace(host.access, principal="dev-A")
    result = _cli(tmp_path, host.channel(), "--task", "shop-93c")
    assert "Wait for the recipient" in result["next"][0]


def test_one_approved_assignment_cannot_disappear_from_the_live_graph(tmp_path: Path) -> None:
    host = order_host(tmp_path)
    host.records.pop()
    view = _cli(tmp_path, host.channel(), "--task", "shop-93c", code=1)
    assert view["reason"] == "assignment_changed"


def test_a_stale_authority_cannot_open_the_journal_even_for_a_known_project(
    tmp_path: Path,
) -> None:
    host = order_host(tmp_path)
    load = Mock(side_effect=AssertionError)
    channel = replace(host.channel(), current=lambda: None, load=load)
    view = _cli(tmp_path, channel, "--task", "shop-93c", code=1)
    assert view["reason"] == "stale_read"
    load.assert_not_called()


def test_a_local_active_row_with_a_different_state_blocks_the_confirmed_view(
    tmp_path: Path,
) -> None:
    host = order_host(tmp_path)
    path = tmp_path / "development/docs/features/ORD-17/ACTIVE.md"
    path.write_text(
        path.read_text(encoding="utf-8").replace("in progress", "done"), encoding="utf-8"
    )
    view = _cli(tmp_path, host.channel(), "--task", "shop-93c", code=1)
    assert view["reason"] == "checkpoint_changed"
    assert "WITHHELD" not in str(view)


@pytest.mark.parametrize("change", ["no_reason", "no_check", "two_results", "no_goal"])
def test_a_claimed_result_needs_one_complete_source(tmp_path: Path, change: str) -> None:
    host = order_host(tmp_path)
    data = host.handoff
    if change == "no_reason":
        data = replace(data, evidence=(replace(data.evidence[0], outcome="skipped"),))
    elif change == "no_check":
        data = replace(data, approval=replace(data.approval, required_checks=()))
    elif change == "two_results":
        data = replace(data, evidence=data.evidence * 2)
    else:
        data = replace(data, approval=replace(data.approval, goal=" "))
    host.handoff = data
    report = _cli(tmp_path, host.channel(), "--task", "shop-93c", code=1)
    assert report["reason"] in {"incomplete_approval", "incomplete_evidence"}
    assert "WITHHELD" not in str(report)


def test_a_revoked_channel_is_not_replaceable_by_a_file_or_export(tmp_path: Path) -> None:
    host = order_host(tmp_path)
    local = tmp_path / ".beads"
    local.mkdir()
    (local / "issues.jsonl").write_text(
        "".join(json.dumps(row) + "\n" for row in host.records), encoding="utf-8"
    )
    obj = {"work_reader": {"access": "dev-B"}}
    args = ["flow", "--project", str(tmp_path), "--task", "shop-93c", "--json"]
    result = CliRunner().invoke(main, args, obj=obj)
    assert result.exit_code == 2
    assert json.loads(result.stdout)["reason"] == "invalid_reader"
    assert "WITHHELD" not in result.output


@pytest.mark.parametrize("lost_on", [1, 2])
def test_tracker_loss_during_confirmed_read_returns_no_private_data(
    tmp_path: Path, lost_on: int
) -> None:
    from beadloom.application.work.tracker import TrackerError

    host = order_host(tmp_path)
    tracker = Mock(side_effect=[host.records] * (lost_on - 1) + [TrackerError("tracker_offline")])
    reader = replace(host.channel(), tracker=tracker)
    with patch("beadloom.services.bd_seam.work.run_bd") as untrusted:
        view = _cli(tmp_path, reader, "--task", "shop-93c", code=2)
    assert tracker.call_count == lost_on
    untrusted.assert_not_called()
    assert view["outcome"] == "unavailable" and view["reason"] == "tracker_offline"
    assert "trust" not in view and "goal" not in view and "WITHHELD" not in str(view)


def test_confirmed_read_matches_the_approved_parent_as_well_as_blockers(tmp_path: Path) -> None:
    from beadloom.application.work.transfer import Transfers
    from tests.support.role_authority import Scenario

    project = Scenario(tmp_path, "feature")
    project.take("dev")
    worker = Transfers(
        project.rig.journal, project.controls("dev"), project.ports(), project.rooms
    )
    channel = worker.reader()
    root = project.rig.controls.root
    task = project.ids["dev"]
    grant = _cli(root, channel, "--task", task)
    assert grant["trust"] == "confirmed_read"
    rows = project.project.tracker.read()
    for row in rows:
        if row["id"] == task:
            edge = next(link for link in row["dependencies"] if link["type"] == "parent-child")
            edge["depends_on_id"] = "other-parent"
    reader = replace(channel, tracker=lambda: rows)
    view = _cli(root, reader, "--task", task, code=1)
    assert view["reason"] == "assignment_changed"
    assert "trust" not in view and "goal" not in view


@pytest.mark.parametrize(
    ("source", "lost_on"), [("current", 1), ("current", 2), ("load", 1), ("tracker", 2)]
)
def test_read_channel_failure_never_falls_back_or_exposes_data(
    tmp_path: Path, source: str, lost_on: int
) -> None:
    channel = order_host(tmp_path).channel()
    provider = Mock(
        side_effect=[getattr(channel, source)()] * (lost_on - 1) + [RuntimeError("PRIVATE")]
    )
    reader = replace(channel, **{source: provider})
    with (
        patch("beadloom.services.bd_seam.work.run_bd") as local,
        patch("beadloom.application.work.inspection.read_export") as exported,
    ):
        report = _cli(tmp_path, reader, "--task", "shop-93c", code=2)
    assert provider.call_count == lost_on
    local.assert_not_called()
    exported.assert_not_called()
    assert report["outcome"] == "unavailable"
    assert report["reason"] == ("tracker_offline" if source == "tracker" else "read_unavailable")
    assert "goal" not in report and "trust" not in report and "PRIVATE" not in str(report)
