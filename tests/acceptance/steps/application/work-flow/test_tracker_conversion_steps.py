"""A tracker disposition is evidence about one row and cannot claim work."""

from __future__ import annotations

import json
from dataclasses import replace

import pytest
from migration import MigrationError
from migration.storage import fingerprint
from pytest_bdd import given, scenarios, then, when
from tests.support.work_migration import session, write

scenarios("../../../application/work-flow/tracker_conversion.feature")


@given(
    "a claimed epic, a returned task and a free queue with waiting users", target_fixture="case"
)
def _holds(tmp_path):
    from migration import Hold

    rows = [
        dict(id="shop-a", issue_type="epic", status="in_progress", assignee="owner"),
        dict(id="shop-b", issue_type="task", status="open", started_at="2026-01-02T03:04:05Z"),
        dict(
            id="shop-merge-slot",
            issue_type="task",
            status="open",
            metadata={"waiters": ["a", "b"]},
        ),
    ]
    holds = tuple(
        Hold(row["id"], fingerprint(row), kind, f"decision-{i}")
        for i, (row, kind) in enumerate(zip(rows, ("epic", "returned", "queue"), strict=True))
    )
    run = session(tmp_path)
    write(run.source, ".beads/issues.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
    return replace(run, recipe=replace(run.recipe, holds=holds)), rows


@when(
    "the operator verifies the owner's individual holds and converts the copy",
    target_fixture="result",
)
def _switch(case):
    run, _ = case
    decisions = set(run.recipe.holds)
    run = replace(run, operator=replace(run.operator, check_hold=decisions.__contains__))
    plan = run.preview()
    assert not plan.blockers and plan.report()["holds"] == 3
    return run.apply(plan.digest)


@then("every row is unchanged and no held record is assigned work")
def _preserved(case, result):
    from beadloom.infrastructure.work_host.journal import Journal

    run, rows = case
    assert (result.root / ".beads/issues.jsonl").read_bytes() == (
        run.source / ".beads/issues.jsonl"
    ).read_bytes()
    book = Journal(run.vault / "authority", "shop", result.epoch)
    with book.locked() as tx:
        for row in rows:
            assert tx.read(row["id"]).version == 0
    roadmap = (result.root / "development/ROADMAP.md").read_text(encoding="utf-8")
    assert all(r["id"] not in roadmap for r in rows)


@when("another user joins the queue after the review")
def _change(case):
    run, rows = case
    rows[-1]["metadata"]["waiters"].append("c")
    write(run.source, ".beads/issues.jsonl", "".join(json.dumps(r) + "\n" for r in rows))


@then("the stale decision prevents conversion")
def _stale(case):
    run, _ = case
    assert "invalid_hold" in {g.reason for g in run.preview().blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(run.preview().digest)
    assert not run.vault.exists()


@given(
    "an embedded database with the same export but another project UUID", target_fixture="native"
)
def _native(tmp_path):
    run = session(tmp_path)
    settings = dict(
        backend="dolt",
        dolt_mode="embedded",
        dolt_database="shop",
        project_id="247e3975-b9a2-4c4a-9bfe-616e0ad412a1",
    )
    write(run.source, ".beads/metadata.json", json.dumps(settings))
    write(run.source, ".beads/embeddeddolt/shop/.dolt/repo_state.json", "{}")
    return replace(
        run, recipe=replace(run.recipe, tracker_project_id="ae39171d-12a6-45f2-823d-bc71c18755b9")
    )


@when("the operator checks the restored project", target_fixture="result")
def _check(native):
    return native.preview()


@then("identity verification refuses the conversion")
def _identity(native, result):
    assert "tracker_identity" in {g.reason for g in result.blockers}
    assert native.active() is None
