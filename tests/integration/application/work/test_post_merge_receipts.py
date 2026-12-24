"""A completed squash must still agree with its one live tracker effect."""
# beadloom:component=work-flow

from __future__ import annotations

import sqlite3
from contextlib import closing

import pytest
from tests.support.managed_integration import ChangingTarget

from beadloom.application.work.role_model import Complete
from beadloom.application.work.tracker import TrackerError


@pytest.fixture(scope="module")
def completed(tmp_path_factory):
    case = ChangingTarget(tmp_path_factory.mktemp("receipts"))
    case.land()
    before = (case.ready.rig.journal.directory / "journal.db").read_bytes()
    result = case.apply()
    assert result["outcome"] == "ok" and result["version"] == 19
    assert case.journal_state() == (19, False, 1)
    case.pre_completion_db = before
    yield case
    assert case.apply() == result
    assert case.fresh_read()["item_status"] == "completed"
    assert case.journal_state() == (19, False, 1)
    assert case.forge.calls == 1


def _refused(case, *, fresh=False):
    tracker = case.ready.project.tracker
    journal = case.ready.rig.journal.directory / "journal.db"
    original = (tracker.read(), tracker.events.copy(), journal.read_bytes())
    selection = {"task": case.request["task"]}
    view = case.fresh_read() if fresh else case._call(case.controls, selection)
    replay = case.apply()
    assert (tracker.read(), tracker.events, journal.read_bytes()) == original
    assert case.forge.calls == 1
    assert view["outcome"] in {"refused", "conflict"}
    assert replay["outcome"] in {"refused", "conflict"}
    assert not view["allowed_actions"] and not replay["allowed_actions"]


@pytest.mark.parametrize("damage", ["missing", "duplicate", "changed", "different-token"])
def test_read_and_replay_require_one_exact_live_marker(completed, monkeypatch, damage):
    row = completed.ready.project.tracker._task(completed.request["task"])
    *other, marker = row["messages"]
    assert marker.startswith("WORK COMPLETE ")
    replacements = {
        "missing": [],
        "duplicate": [marker, marker],
        "changed": [marker + "-wrong-head"],
        "different-token": [marker, marker.replace("[flow:", "[flow:other-")],
    }
    monkeypatch.setitem(row, "messages", other + replacements[damage])
    _refused(completed, fresh=True)


@pytest.mark.parametrize(
    "statement",
    [
        "lost-operation",
        "UPDATE requests SET receipt='{}' WHERE request_id=?",
        "UPDATE requests SET receipt=json_set(receipt, '$.version',18) WHERE request_id=?",
        "UPDATE requests SET receipt=json_set(receipt, '$.request','other') WHERE request_id=?",
        "UPDATE requests SET receipt=json_set(receipt, '$.round',json('true')) WHERE request_id=?",
        "UPDATE requests SET intent=json_set(intent,'$.generation','other') WHERE request_id=?",
        "UPDATE requests SET intent=json_set(intent,'$.records','other') WHERE request_id=?",
        "UPDATE requests SET intent=json_set(intent,'$.input.candidate','x') WHERE request_id=?",
        "UPDATE requests SET intent=json_set(intent,'$.wire','{}') WHERE request_id=?",
        pytest.param(
            "UPDATE requests SET intent=json_remove(intent,'$.wire') WHERE request_id=?",
            id="deleted-wire",
        ),
        "UPDATE effects SET position=3 WHERE request_id=?",
        "INSERT INTO effects VALUES (?,1,'extra','unexpected')",
        "UPDATE items SET payload=json_set(payload,'$.work.history[#-1].subject.role','dev') "
        "WHERE item=(SELECT item FROM requests WHERE request_id=?)",
    ],
)
def test_final_operation_outside_the_pre_merge_seal_is_still_checked(completed, statement):
    path = completed.ready.rig.journal.directory / "journal.db"
    original = path.read_bytes()
    try:
        if statement == "lost-operation":
            path.write_bytes(completed.pre_completion_db)
        else:
            with closing(sqlite3.connect(path)) as db, db:
                assert db.execute(statement, (completed.request["request_id"],)).rowcount == 1
        assert path.read_bytes() != original
        _refused(completed, fresh="receipt='{}'" in statement or "json_remove" in statement)
    finally:
        path.write_bytes(original)


def test_direct_coordinator_records_the_same_managed_request(tmp_path):
    case = ChangingTarget(tmp_path)
    case.land()
    owner = case.ready.coordinator()
    owner.controls = case._host(case.controls).controls
    view = owner.inspect()
    command = Complete(case.cert.candidate)
    request_id = case.request["request_id"]
    with pytest.raises(TrackerError, match="intent_mismatch"):
        owner.apply(view, command, request_id, wire="{}")
    assert case.journal_state() == (18, False, 0)
    result = owner.apply(view, command, request_id)
    assert result == owner.apply(view, command, request_id)
    assert case.apply()["version"] == result.version == 19
    assert case.fresh_read()["item_status"] == "completed"
    assert case.journal_state() == (19, False, 1)
    assert case.forge.calls == 1
