"""Interrupt real writes and race two independently leased, authorised recipients."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier

import pytest
from pytest_bdd import given, scenarios, then, when
from tests.support.role_authority import Scenario
from tests.support.transfer_authority import checkpoint
from tests.support.work_protocol import cli, mcp, planning_host, role_host

from beadloom.application.work.projection import WorkingFiles, digest
from beadloom.application.work.records import check_graph
from beadloom.application.work.transfer import Transfers

scenarios("../../../application/work-flow/order_recovery.feature")


@pytest.fixture
def planning(tmp_path):
    project, host = planning_host(tmp_path)
    root = project.rig.controls.root
    view = cli(root, {"key": "ORD-17"}, host)
    command = dict(view["requests"]["create"], request_id="original")
    return project, host, command


def _snapshot(project):
    return project.tracker.read(), {
        p: p.read_bytes() for p in project.rig.controls.root.rglob("*.md")
    }


@given(
    "the tracker committed all four assignments before the first response was lost",
    target_fixture="original",
)
def _lost(planning):
    project, host, command = planning
    # Only the test can compare the first reply. The fresh client has its request alone.
    original = cli(project.rig.controls.root, command, host, write=True)
    assert len(project.tracker.read()) == 4 and (project.folder / "ACTIVE.md").is_file()
    return original, project.tracker.read()


@when("a new session repeats the same creation request for ORD-17", target_fixture="reply")
@when(
    "a different session retries with the original creation key and intent", target_fixture="reply"
)
def _recover(planning):
    project, host, command = planning
    recovered = replace(host, planner=project.rig.service())
    root = project.rig.controls.root
    state = mcp(root, {"key": "ORD-17"}, recovered)
    if state["pending_request"]:
        resumed = state["requests"]["create"]
        assert resumed == command | {"context_receipt": resumed["context_receipt"]}
        command = resumed
    reply = mcp(root, command, recovered, write=True)
    assert reply["outcome"] == "ok"
    # The creator can also recover the binding after losing its request ID.
    for client in (cli, mcp):
        current = client(root, {"key": "ORD-17"}, replace(host, planner=project.rig.service()))
        for field in ("tasks", "dependencies", "documents"):
            assert current[field] == reply[field]
    return reply


@then("it receives the four original IDs, their dependencies and the original document paths")
def _ids(planning, original, reply):
    project, _, _ = planning
    first, rows = original
    assert first == reply
    assert project.tracker.read() == rows and project.tracker.events == ["allocate"]
    keys = ["dev", "test", "review", "tech-writer"]
    ids = reply["tasks"]
    assert {row["metadata"]["beadloom_assignment"]: row["id"] for row in rows} == ids
    assert reply["dependencies"] == {
        ids[role]: [ids[keys[i - 1]]] if i else [] for i, role in enumerate(keys)
    }
    for i, role in enumerate(keys):
        row = next(row for row in rows if row["id"] == ids[role])
        assert row["dependencies"] == (
            [{"type": "blocks", "depends_on_id": ids[keys[i - 1]]}] if i else []
        )
    root = project.rig.controls.root
    assert sorted(reply["documents"]) == [
        "development/docs/features/ORD-17/ACTIVE.md",
        "development/docs/features/ORD-17/BRIEF.md",
    ]
    assert all((root / p).is_file() for p in reply["documents"])


@then(
    "a changed goal under the same creation key returns a conflict without overwriting the first"
)
def _intent(planning, reply):
    project, host, command = planning
    before = _snapshot(project)
    altered = dict(
        command, request_id="other", input=dict(command["input"], goal="Count all rows")
    )
    conflict = mcp(project.rig.controls.root, altered, host, write=True)
    assert (conflict["outcome"], conflict["reason"]) == ("conflict", "intent_mismatch")
    assert cli(project.rig.controls.root, command, host, write=True) == reply
    assert _snapshot(project) == before


@given("no assignment or document for ORD-17 exists")
def _none(planning):
    project, _, _ = planning
    assert not project.tracker.read() and not project.folder.exists()


@given("the tracker is unavailable before creation")
def _offline(planning):
    planning[0].tracker.unavailable = True


@when("an executor attempts to create ORD-17", target_fixture="refused")
def _attempt(planning):
    project, host, command = planning
    return cli(project.rig.controls.root, command, host, write=True)


@then("creation fails with the missing prerequisite and no new documents or assignments")
def _nothing(planning, refused):
    project, _, _ = planning
    assert refused["outcome"] == "unavailable" and "tracker_offline" in refused["missing"]
    assert not project.folder.exists() and not project.tracker.rows
    with project.rig.journal.locked() as tx:
        assert tx.pending("ORD-17") is None


@then("the existing architecture remains readable")
def _architecture(planning):
    assert check_graph(planning[0].rig.controls.root, ["orders"]) == {
        "status": "indexed",
        "unresolved": [],
    }


def _interrupt(monkeypatch, root, command, host):
    original = WorkingFiles.publish

    def write(self, kind, *args):
        if kind == "ACTIVE":
            raise OSError("Temporary ACTIVE write failure")
        original(self, kind, *args)

    with monkeypatch.context() as patch:
        patch.setattr(WorkingFiles, "publish", write)
        failed = cli(root, command, host, write=True)
    assert failed["outcome"] == "partial" and failed["missing"] == ["active"], failed


@given(
    "the four tracker IDs exist and the first attempt failed while linking ACTIVE",
    target_fixture="before",
)
def _partial(planning, monkeypatch):
    project, host, command = planning
    project.folder.mkdir(parents=True)
    brief = project.folder / "BRIEF.md"
    brief.write_bytes(project.rig.artifacts["brief"].documents[0][1])
    original = (brief.read_bytes(), brief.stat().st_mtime_ns)
    _interrupt(monkeypatch, project.rig.controls.root, command, host)
    assert not (project.folder / "ACTIVE.md").exists()
    assert len(project.tracker.read()) == 4
    return original, project.tracker.read()


@then("it reconnects the original IDs and repairs the missing document binding")
def _active(planning, before, reply):
    project, _, _ = planning
    assert set(reply["tasks"].values()) == {r["id"] for r in before[1]}
    text = (project.folder / "ACTIVE.md").read_text(encoding="utf-8")
    assert all(text.count(task) == 1 for task in reply["tasks"].values())


@then("it preserves the existing BRIEF and all four assignments")
def _preserved(planning, before):
    project, _, _ = planning
    path = project.folder / "BRIEF.md"
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before[0]
    assert project.tracker.read() == before[1] and project.tracker.events == ["allocate"]


@then("reopening the Dev task returns its graph refs, decision D1 and both documents")
def _documents(tmp_path, planning, reply):
    project, _, _ = planning
    case = Scenario(tmp_path, project=project, activate=False)
    case.ids = reply["tasks"]
    root = project.rig.controls.root
    view = mcp(root, {"task": case.ids["dev"]}, role_host(case, "dev"))
    assert view["refs"] == ["orders"] and view["decisions"][0]["id"] == "D1"
    assert view["documents"]["BRIEF"] == digest((project.folder / "BRIEF.md").read_bytes())
    assert view["document_paths"] == {
        "BRIEF": "development/docs/features/ORD-17/BRIEF.md",
        "ACTIVE": "development/docs/features/ORD-17/ACTIVE.md",
    }
    active = root / view["document_paths"]["ACTIVE"]
    assert active.read_text(encoding="utf-8").count(case.ids["dev"]) == 1
    assert cli(root, {"task": case.ids["dev"]}, role_host(case, "dev")) == view
    assert view["tasks"] == case.ids and view["status"] == "open"


def _eleven(tmp_path):
    case = Scenario(tmp_path)
    case.take("dev")
    worker = Transfers(case.rig.journal, case.controls("dev"), case.ports(), case.rooms)
    for n in range(2, 12):
        worker.apply(worker.inspect(), checkpoint(case.revision, previous=n - 1), f"save-{n}")
    host = role_host(case, "dev")
    view = cli(case.rig.controls.root, {"task": case.ids["dev"]}, host)
    assert view["checkpoint_number"] == 11
    req = dict(view["requests"]["checkpoint"], request_id="save-12")
    req["input"].update(
        done=["Last note"],
        decisions=["D1"],
        questions=[],
        blockers=[],
        issues=[],
        next_action="Reproduce",
        offer_to="incoming",
    )
    return case, host, req


@given(
    "the comment for checkpoint 12 was stored but the required ACTIVE update failed",
    target_fixture="attempt",
)
def _no_active(tmp_path, monkeypatch):
    case, host, req = _eleven(tmp_path)
    _interrupt(monkeypatch, case.rig.controls.root, req, host)
    assert len(case.project.tracker.comments(req["task"])) == 12
    return case, req


@when("a fresh client requests the current task", target_fixture="pending")
def _partial_task(attempt):
    case, req = attempt
    return mcp(case.rig.controls.root, {"task": req["task"]}, role_host(case, "dev"))


@then("it sees checkpoint 11 as the last complete version and 12 as partially written")
def _pending(pending):
    assert pending["checkpoint_number"] == 11 and pending["pending_request"] == "save-12"
    assert pending["missing"] == ["active"] and pending["allowed_actions"] == ["checkpoint"]


@then("it can inspect the comment but cannot accept the incomplete hand-off")
def _no_accept(attempt, pending):
    case, req = attempt
    details = pending["requests"]["checkpoint"]["input"]
    assert details["previous"] == 11 and details["done"] == ["Last note"]
    assert {"destination": "comment", "state": "verified"} in pending["effects"]
    assert {"destination": "active", "state": "pending"} in pending["effects"]
    assert details["done"][0] in case.project.tracker.comments(req["task"])[-1]
    receiver = role_host(case, "dev", principal="incoming", lease="next")
    denied = mcp(case.rig.controls.root, {"task": req["task"]}, receiver)
    assert denied["reason"] == "item_busy" and not denied["allowed_actions"]
    assert "Last note" not in str(denied)


@when("the designated writer retries the original request after the document is accessible")
def _retry(attempt, pending):
    case, req = attempt
    resumed = pending["requests"]["checkpoint"]
    assert resumed["input"] == req["input"] and resumed["request_id"] == req["request_id"]
    result = mcp(case.rig.controls.root, resumed, role_host(case, "dev"), write=True)
    assert result["checkpoint"] == 12


@then("checkpoint 12 becomes transferable with one comment, one note and one correct task row")
def _transfer(attempt):
    case, req = attempt
    task = req["task"]
    receiver = role_host(case, "dev", principal="incoming", lease="next")
    view = cli(case.rig.controls.root, {"task": task}, receiver)
    assert view["allowed_actions"] == ["accept"] and view["checkpoint_number"] == 12
    assert sum("Last note" in c for c in case.project.tracker.comments(task)) == 1
    text = (case.project.folder / "ACTIVE.md").read_text(encoding="utf-8")
    assert text.count("Last note") == 1
    assert text.count(f"| `{task}` | in progress | dev · checkpoint 12") == 1


@given("two authorised recipients read checkpoint 12 under the same claim", target_fixture="race")
def _compete(tmp_path):
    case, host, req = _eleven(tmp_path)
    root = case.rig.controls.root
    assert cli(root, req, host, write=True)["checkpoint"] == 12
    # The RFC authorises one named principal, here with two distinct grants.
    racers = []
    for i in range(2):
        recipient = role_host(case, "dev", principal="incoming", lease=f"next-{i}")
        view = mcp(root, {"task": req["task"]}, recipient)
        assert view["checkpoint_number"] == 12 and view["claim_version"] == 1
        racers.append((recipient, dict(view["requests"]["accept"], request_id=f"accept-{i}")))
    return case, racers, host, req


@when("they attempt to accept the offer concurrently", target_fixture="results")
def _simultaneous(race):
    case, racers, _, _ = race
    start = Barrier(2, timeout=10)

    def accept(pair):
        recipient, req = pair
        start.wait()
        return mcp(case.rig.controls.root, req, recipient, write=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(accept, racers))
    # A busy nonblocking lock is transient. Retry only after both calls have returned.
    assert case.project.tracker.events.count("accept") == 1
    before = _snapshot(case.project)
    for i, reply in enumerate(results):
        if reply.get("reason") == "authority_busy":
            assert reply["outcome"] == "conflict" and "owner" not in reply
            recipient, req = racers[i]
            results[i] = mcp(case.rig.controls.root, req, recipient, write=True)
    assert _snapshot(case.project) == before
    return results


@then("one acceptance succeeds and the other returns the current owner and a conflict")
def _one(race, results):
    case, _, _, _ = race
    assert sorted(r["outcome"] for r in results) == ["conflict", "ok"]
    winner = next(r for r in results if r["outcome"] == "ok")
    conflict = next(r for r in results if r["outcome"] == "conflict")
    assert conflict["reason"] in {"stale_claim", "stale_version"}
    assert (
        conflict["ownership_verified"] is True
        and conflict["owner"] == winner["owner"] == "incoming"
    )
    assert case.project.tracker.events.count("accept") == 1


@then("a later write with the old claim changes neither the task nor the documents")
def _stale(race):
    case, _, old, req = race
    before = _snapshot(case.project)
    late = cli(case.rig.controls.root, dict(req, request_id="late"), old, write=True)
    assert late["outcome"] == "conflict" and late["reason"] == "stale_claim"
    assert _snapshot(case.project) == before


@given(
    "the tracker closed Dev and lost its reply before the checkpoint deadline",
    target_fixture="closing",
)
def _lost_close(tmp_path):
    case = Scenario(tmp_path)
    case.take("dev")
    case.project.tracker.lose_after = "close"
    root = case.rig.controls.root
    host = role_host(case, "dev")
    view = cli(root, {"task": case.ids["dev"]}, host)
    command = dict(view["requests"]["finish_role"], request_id="close")
    assert cli(root, command, host, write=True)["outcome"] == "partial"
    assert case.project.tracker.events.count("close") == 1
    return case


@when("the same Dev resumes the reserved closure with fresh controls after thirty minutes")
def _resume_close(closing):
    controls = closing.rig.controls
    controls.now += 1800
    for name in ("transitions", "integration", "isolation"):
        provider = getattr(controls, name)
        sample = replace(
            provider.observation, observed_at=controls.now, expires_at=controls.now + 10
        )
        setattr(controls, name, replace(provider, observation=sample))
    host = role_host(closing, "dev")
    view = mcp(controls.root, {"task": closing.ids["dev"]}, host)
    command = view["requests"]["finish_role"]
    assert command["request_id"] == "close"
    assert mcp(controls.root, command, host, write=True)["outcome"] == "ok"


@then("Test is ready and the tracker has closed Dev only once")
def _closed_once(closing):
    assert closing.coordinator().inspect().ready == (closing.ids["test"],)
    assert closing.project.tracker.events.count("close") == 1
