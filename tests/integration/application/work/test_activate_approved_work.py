"""Activation starts with terminal approval and ends with one verified graph."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest
from tests.support.transfer_authority import prepared

from beadloom.application.work.activation import activate
from beadloom.application.work.plan_model import PlanningError
from beadloom.application.work.tracker import PartialOperationError, TrackerError

if TYPE_CHECKING:
    from pathlib import Path


def test_repeated_creation_across_sessions_returns_the_same_graph(tmp_path: Path) -> None:
    fixture = prepared(tmp_path)
    result = fixture.activate()
    assert len(result.tasks) == 4 and result.version == 5
    assert fixture.activate() == result
    assert fixture.activate("different-id") == result
    assert fixture.tracker.events == ["allocate"]
    assert len(fixture.tracker.rows) == 4
    assert len(fixture.records.confirmed) == 1
    active = (fixture.folder / "ACTIVE.md").read_text(encoding="utf-8")
    for task in result.tasks.values():
        assert active.count(task) == 1
    assert (fixture.folder / "BRIEF.md").read_bytes() == fixture.rig.artifacts["brief"].documents[
        0
    ][1]
    assert "create" not in fixture.rig.service().inspect().actions


@pytest.mark.parametrize("kind", ["epic", "feature"])
def test_full_route_has_one_parent_and_every_approved_document(tmp_path: Path, kind: str) -> None:
    fixture = prepared(tmp_path, kind)
    fixture.tracker.lose_after = "allocate"
    with pytest.raises(PartialOperationError):
        fixture.activate()
    assert len(fixture.tracker.rows) == 1
    result = fixture.activate()
    assert result.version == 9 and len(result.tasks) == 5
    parent = result.tasks["parent"]
    assert fixture.tracker.rows[0]["issue_type"] == kind
    for child in fixture.tracker.rows[1:]:
        assert {"type": "parent-child", "depends_on_id": parent} in child["dependencies"]
    assert {p.name for p in fixture.folder.iterdir()} == {
        "PRD.md",
        "RFC.md",
        "PLAN.md",
        "CONTEXT.md",
        "ACTIVE.md",
    }


def test_an_unavailable_tracker_does_not_allocate_or_touch_project_documents(
    tmp_path: Path,
) -> None:
    fixture = prepared(tmp_path)
    fixture.tracker.unavailable = True
    with pytest.raises(TrackerError, match="tracker_offline"):
        fixture.activate()
    with fixture.rig.journal.locked() as tx:
        assert tx.pending("ORD-17") is None
    assert not fixture.folder.exists()


def test_a_lost_graph_response_is_recovered_by_operation_marker(tmp_path: Path) -> None:
    fixture = prepared(tmp_path)
    fixture.tracker.lose_after = "allocate"
    with pytest.raises(PartialOperationError) as pending:
        fixture.activate()
    assert pending.value.request_id == "create-1"
    ids = {r["id"] for r in fixture.tracker.rows}
    assert len(ids) == 4
    assert fixture.rig.service().inspect().pending_request == "create-1"
    assert set(fixture.activate().tasks.values()) == ids
    assert fixture.tracker.events == ["allocate"]


def test_repair_never_replays_nodes_and_only_links_missing_dependencies(tmp_path: Path) -> None:
    fixture = prepared(tmp_path)
    fixture.tracker.partial = True
    with pytest.raises(PartialOperationError):
        fixture.activate()
    first = fixture.tracker.rows[0]["id"]
    fixture.settled = False
    with pytest.raises(PartialOperationError):
        fixture.activate()
    assert len(fixture.tracker.rows) == 1
    fixture.settled = True
    result = fixture.activate()
    assert result.tasks["dev"] == first
    assert len(fixture.tracker.rows) == 4
    assert sum(len(row["dependencies"]) for row in fixture.tracker.rows) == 3
    assert fixture.tracker.events.count("link") == 1


def test_a_human_spec_survives_an_interrupted_activation(tmp_path: Path) -> None:
    fixture = prepared(tmp_path)
    fixture.folder.mkdir(parents=True)
    brief = fixture.folder / "BRIEF.md"
    original = fixture.rig.artifacts["brief"].documents[0][1]
    brief.write_bytes(original)
    fixture.records.fail = True
    with pytest.raises(PartialOperationError):
        fixture.activate()
    assert brief.read_bytes() == original
    fixture.records.fail = False
    fixture.activate()
    assert brief.read_bytes() == original
    assert len(fixture.tracker.rows) == 4


def test_a_foreign_edit_blocks_activation_before_any_tracker_effect(tmp_path: Path) -> None:
    fixture = prepared(tmp_path)
    fixture.folder.mkdir(parents=True)
    brief = fixture.folder / "BRIEF.md"
    brief.write_bytes(b"newer local draft")
    with pytest.raises(TrackerError, match="document_conflict"):
        fixture.activate()
    assert fixture.tracker.rows == []
    assert brief.read_bytes() == b"newer local draft"


def test_changed_goal_is_a_conflict_even_with_a_new_request_id(tmp_path: Path) -> None:
    fixture = prepared(tmp_path)
    result = fixture.activate()
    service = fixture.rig.service()
    with pytest.raises(TrackerError, match="intent_mismatch"):
        activate(service, service.inspect(), "sha256:" + "b" * 64, "other", fixture.ports())
    assert fixture.activate() == result


def test_an_invalidated_approval_cannot_write_to_the_tracker(tmp_path: Path) -> None:
    fixture = prepared(tmp_path)
    planner = fixture.rig.service()
    view = planner.inspect()
    old = fixture.rig.artifacts["brief"]
    fixture.rig.artifacts["brief"] = replace(old, delivery=replace(old.delivery, goal="different"))
    with pytest.raises(PlanningError):
        activate(planner, view, view.approvals[-1].digest, "create", fixture.ports())
    assert fixture.tracker.rows == []


def test_changing_the_decision_reference_in_a_view_cannot_forge_approval(tmp_path: Path) -> None:
    fixture = prepared(tmp_path)
    planner = fixture.rig.service()
    view = planner.inspect()
    terminal = view.approvals[-1]
    forged = replace(
        view, approvals=(*view.approvals[:-1], replace(terminal, decision_id="invented"))
    )
    with pytest.raises(PlanningError):
        activate(planner, forged, terminal.digest, "forged", fixture.ports())
    assert fixture.tracker.rows == []


def test_malformed_project_references_cannot_become_tracker_metadata(tmp_path: Path) -> None:
    fixture = prepared(tmp_path)
    old = fixture.rig.artifacts["brief"]
    fixture.rig.artifacts["brief"] = replace(old, refs=("orders\nrole: test",))
    planner = fixture.rig.service()
    view = planner.inspect()
    assert view.next_stage != "create"
    with pytest.raises(PlanningError):
        activate(planner, view, "sha256:" + "a" * 64, "changed", fixture.ports())
    assert not fixture.tracker.rows


def test_a_task_can_locate_the_failed_activation_without_the_original_request(
    tmp_path: Path,
) -> None:
    from beadloom.application.work.activation import resume_activation

    fixture = prepared(tmp_path)
    fixture.tracker.lose_after = "allocate"
    with pytest.raises(PartialOperationError):
        fixture.activate()
    task = fixture.tracker.rows[0]["id"]
    result = resume_activation(fixture.rig.service(), task, fixture.ports())
    assert task in result.tasks.values() and result.key == "ORD-17"
    assert len(fixture.tracker.rows) == 4


def test_replacing_the_active_document_with_a_link_never_writes_through_it(tmp_path: Path) -> None:
    fixture = prepared(tmp_path)
    fixture.folder.mkdir(parents=True)
    other = tmp_path / "other"
    other.write_text("authored", encoding="utf-8")
    (fixture.folder / "ACTIVE.md").symlink_to(other)
    with pytest.raises(ValueError):
        fixture.activate()
    assert not fixture.tracker.rows and other.read_bytes() == b"authored"


def test_specification_limit_counts_source_bytes_and_allows_exactly_eight_mib(tmp_path: Path):
    from tests.support.transfer_authority import executor

    project = prepared(tmp_path, kind="feature", approve=False)
    rig = project.rig
    planner = rig.service()
    for stage in ("scope", "prd", "rfc"):
        planner.apply(rig.draft(planner, stage, "submit-" + stage))
        planner.apply(rig.approve(planner, stage, "approve-" + stage))

    plan = rig.artifacts["context_plan"]
    context, (_, template) = plan.documents
    prefix = template.ljust(len(template) + len(template) % 2, b" ")
    body = prefix + "Я".encode() * ((8_388_608 - len(prefix)) // 2)
    assert len(body) == 8_388_608
    rig.artifacts["context_plan"] = replace(plan, documents=(context, ("PLAN", body + b"!")))
    with pytest.raises(PlanningError, match="oversized_document"):
        planner.digest("context_plan")
    rig.artifacts["context_plan"] = replace(plan, documents=(context, ("PLAN", body)))
    planner.apply(rig.draft(planner, "context_plan", "submit-plan"))
    planner.apply(rig.approve(planner, "context_plan", "approve-plan"))
    graph = project.activate()
    assert executor(project, graph.tasks["dev"]).inspect().actions == ("claim",)


def test_revocation_during_activation_wait_cannot_publish_the_next_file(tmp_path):
    fixture = prepared(tmp_path)
    planner = fixture.rig.service()
    view = planner.inspect()
    revoked = False

    def settled(_):
        nonlocal revoked
        if fixture.tracker.rows:
            revoked = True
            brief = fixture.rig.artifacts["brief"]
            fixture.rig.artifacts["brief"] = replace(brief, outcome="revoked")
        return True

    ports = replace(fixture.ports(), settled=settled)
    with pytest.raises((PlanningError, TrackerError)):
        activate(planner, view, view.approvals[-1].digest, "create", ports)
    assert revoked
    assert not (fixture.folder / "BRIEF.md").exists()


def test_revocation_during_final_tracker_read_prevents_active(tmp_path, monkeypatch):
    fixture = prepared(tmp_path)
    planner = fixture.rig.service()
    view = planner.inspect()
    waiting = False
    read = fixture.tracker.read

    def settled(_):
        nonlocal waiting
        waiting = bool(fixture.records.confirmed)
        return True

    def late_read():
        rows = read()
        if waiting:
            brief = fixture.rig.artifacts["brief"]
            fixture.rig.artifacts["brief"] = replace(brief, outcome="revoked")
        return rows

    monkeypatch.setattr(fixture.tracker, "read", late_read)
    ports = replace(fixture.ports(), settled=settled)
    with pytest.raises((PlanningError, TrackerError)):
        activate(planner, view, view.approvals[-1].digest, "create", ports)
    assert waiting and fixture.records.confirmed
    assert not (fixture.folder / "ACTIVE.md").exists()
