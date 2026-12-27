"""Real Beads integration. The caller never selects the production tracker."""

from __future__ import annotations

import json
import shutil
from typing import TYPE_CHECKING

import pytest

from beadloom.application.work.activation import activate
from beadloom.application.work.tracker import TrackerError, WorkflowPorts
from beadloom.services.bd_seam.work import BeadsTracker
from tests.support.bd_rig import bd_in
from tests.support.committed_project import git
from tests.support.transfer_authority import prepared

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def embedded(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    if not shutil.which("bd"):
        pytest.skip("Requires an installed local Beads tracker")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("BD_NON_INTERACTIVE", "1")
    for name in ("BEADS_DIR", "BEADS_DB", "BD_DB"):
        monkeypatch.delenv(name, raising=False)
    fixture = prepared(tmp_path)
    root = fixture.rig.controls.root
    git(root, "init", "-q")
    init = bd_in(
        root,
        "init",
        "--sandbox",
        "--skip-hooks",
        "--skip-agents",
        "--non-interactive",
        "-p",
        "shop",
    )
    assert init.returncode == 0, init.stderr
    identity = json.loads((root / ".beads/metadata.json").read_text(encoding="utf-8"))[
        "project_id"
    ]
    return fixture, identity


def test_preserves_all_four_ids_without_a_client_configuration(embedded) -> None:
    fixture, identity = embedded
    root = fixture.rig.controls.root
    tracker = BeadsTracker(root, tracker_id=identity)
    planner = fixture.rig.service()
    view = planner.inspect()
    flow = WorkflowPorts(tracker, fixture.records, lambda _: True)
    created = activate(planner, view, view.approvals[-1].digest, "first", flow)
    fresh = fixture.rig.service()
    again = activate(fresh, fresh.inspect(), created.digest, "second", flow)
    assert again == created
    rows = tracker.read()
    assert len(rows) == 4
    assert {row["id"] for row in rows} == set(created.tasks.values())
    assert tracker.ready() == {created.tasks["dev"]}
    assert not (root / ".claude").exists()
    assert all(row["metadata"]["beadloom_item"] == "ORD-17" for row in rows)
    assert sum(len(row.get("dependencies", [])) for row in rows) == 3


def test_copying_only_the_export_does_not_supply_a_live_authority(
    embedded, tmp_path: Path
) -> None:
    fixture, identity = embedded
    original = fixture.rig.controls.root
    other = tmp_path / "offline"
    other.mkdir()
    (other / ".beads").mkdir()
    shutil.copyfile(original / ".beads/metadata.json", other / ".beads/metadata.json")
    (other / ".beads/issues.jsonl").write_text("", encoding="utf-8")
    with pytest.raises(TrackerError):
        BeadsTracker(other, tracker_id=identity).read()
    assert not (other / ".beads/embeddeddolt").exists()
    with pytest.raises(TrackerError):
        BeadsTracker(original, tracker_id="other").read()


def test_real_handoff_after_lost_create_and_comment_responses(embedded) -> None:
    from dataclasses import asdict, replace

    from beadloom.application.work.inspection import Selection, inspect_work
    from beadloom.application.work.plan_model import canonical
    from beadloom.application.work.projection import digest
    from beadloom.application.work.tracker import PartialOperationError
    from beadloom.application.work.transfer_model import Accept, Take
    from tests.support.transfer_authority import Workspaces, checkpoint, executor

    fixture, identity = embedded
    root = fixture.rig.controls.root

    class Interrupted(BeadsTracker):
        def allocate(self, nodes):
            super().allocate(nodes)
            raise ConnectionError("simulated response loss")

        def comment(self, task, text):
            super().comment(task, text)
            raise ConnectionError("acknowledgement lost")

    def connect(interrupted=False):
        tracker = (Interrupted if interrupted else BeadsTracker)(root, tracker_id=identity)
        return WorkflowPorts(tracker, fixture.records, lambda _: True)

    planner = fixture.rig.service()
    view = planner.inspect()
    approved = view.approvals[-1].digest
    with pytest.raises(PartialOperationError):
        activate(planner, view, approved, "create", connect(True))
    rows = connect().tracker.read()
    assert len(rows) == 4
    recovered = fixture.rig.service()
    created = activate(recovered, recovered.inspect(), approved, "create", connect())
    assert set(created.tasks.values()) == {r["id"] for r in rows}
    task = created.tasks["dev"]
    base = fixture.rig.controls.binding.base
    rooms = Workspaces()
    sender = executor(fixture, task, workspaces=rooms, ports=connect(True))
    sender.apply(sender.inspect(), Take(base), "claim")
    # Exceed both Beads' comment capacity and Linux's per-argument limit.
    save = checkpoint(base, "dev-B")
    body = replace(save, done=(*save.done, "a" * 530_000))
    with pytest.raises(PartialOperationError):
        sender.apply(sender.inspect(), body, "save")
    assert len(connect().tracker.comments(task)) == 1
    restarted = executor(fixture, task, workspaces=rooms, ports=connect())
    restarted.apply(restarted.inspect(), body, "save")
    receiver = executor(
        fixture, task, name="dev-B", generation="new-workspace", workspaces=rooms, ports=connect()
    )
    answer = inspect_work(root, Selection(task=task), reader=receiver.reader())
    assert answer["trust"] == "confirmed_read" and answer["checkpoint"]["number"] == 1
    assert tuple(answer["checkpoint"]["done"]) == body.done
    offer = receiver.inspect()
    done = receiver.apply(offer, Accept(1, base), "accept")
    assert receiver.apply(offer, Accept(1, base), "accept") == done
    assert done.owner == "dev-B" and done.claim_version == 2
    final = connect().tracker
    with pytest.raises(TrackerError, match="oversized_comment"):
        final.comment(task, "a" * 65_536)
    (message,) = final.comments(task)
    assert message.startswith("CHECKPOINT 1 [flow:")
    assert message.endswith("] " + digest(canonical(asdict(body)).encode()))
    assert len(message.encode()) < 65_535
    assert len(final.read()) == 4
    record = next(r for r in final.read() if r["id"] == task)
    assert record["assignee"] == "dev-B" and record["metadata"]["beadloom_item"] == "ORD-17"
    assert (fixture.folder / "ACTIVE.md").read_text(encoding="utf-8").count(
        "Added failing test"
    ) == 1


def test_repaired_edges_must_be_direct_and_confirmed_in_the_bound_tracker(embedded, monkeypatch):
    from beadloom.application.work.tracker import NewTask
    from beadloom.services.bd_seam import work
    from beadloom.services.bd_seam.client import BdResult

    project, identity = embedded
    tracker = BeadsTracker(project.rig.controls.root, tracker_id=identity)
    ids = tracker.allocate(
        tuple(NewTask(key, "task", key, "", (), ()) for key in ("first", "next", "last"))
    )
    tracker.link(ids["next"], ids["first"])
    assert ids["next"] not in tracker.ready()
    original = work.run_bd

    def incomplete(args, *, cwd):
        if args[:2] == ["dep", "tree"]:
            return BdResult(
                0, json.dumps([{"parent_id": ids["next"], "id": ids["first"], "depth": 2}]), ""
            )
        return original(args, cwd=cwd)

    monkeypatch.setattr(work, "run_bd", incomplete)
    with pytest.raises(TrackerError, match="dependency_unverified"):
        tracker.link(ids["last"], ids["first"])
    assert ids["last"] not in tracker.ready()


@pytest.mark.parametrize("field", ["database_path", "path"])
def test_a_successful_where_for_a_different_store_is_refused(embedded, monkeypatch, field):
    from dataclasses import replace

    from beadloom.services.bd_seam import work

    project, identity = embedded
    original = work.run_bd

    def redirected(args, *, cwd):
        actual = original(args, cwd=cwd)
        if args[0] == "where":
            assert actual.ok
            return replace(
                actual, stdout=json.dumps(json.loads(actual.stdout) | {field: "/another"})
            )
        return actual

    monkeypatch.setattr(work, "run_bd", redirected)
    with pytest.raises(TrackerError, match="tracker_mismatch"):
        BeadsTracker(project.rig.controls.root, tracker_id=identity)


def test_replacing_only_the_native_database_revokes_the_previous_identity(embedded) -> None:
    fixture, identity = embedded
    root = fixture.rig.controls.root
    before = BeadsTracker(root, tracker_id=identity)
    db = root / ".beads/embeddeddolt/shop"
    saved = root / "saved-db"
    db.rename(saved)
    shutil.copytree(saved, db)
    with pytest.raises(TrackerError, match="tracker_replaced"):
        before.read()
    assert BeadsTracker(root, tracker_id=identity).identity != before.identity


def test_replacement_during_a_read_cannot_return_untrusted_rows(embedded, monkeypatch) -> None:
    from beadloom.services.bd_seam.client import BdResult

    fixture, identity = embedded
    root = fixture.rig.controls.root
    tracker = BeadsTracker(root, tracker_id=identity)

    def substitute(*args, **kwargs):
        db = root / ".beads/embeddeddolt/shop"
        saved = root / "swapped"
        db.rename(saved)
        shutil.copytree(saved, db)
        return BdResult(0, "[]", "")

    monkeypatch.setattr("beadloom.services.bd_seam.work.run_bd", substitute)
    with pytest.raises(TrackerError, match="tracker_replaced"):
        tracker.read()
