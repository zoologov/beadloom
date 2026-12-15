"""Steps for ``the_mark_synced_tool_attests_only_what_an_attestation_brings_current.feature``.

BDL-083 S4, BDL-UX #403, ``beadloom-9xb1``. Every step calls the real ``mark_synced`` tool
through the server's dispatcher, and the real ``sync-check`` and ``sync-update`` through the
CLI, over :mod:`tests.support.every_verdict_project`, where each verdict is produced the way an
adopter produces it. The dispatcher is called below the transport, whose auto-reindex would
record the doc_changed edit before the tool reads it.
"""

from __future__ import annotations

import json
import sqlite3
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.instrument import MEASURED_BY
from beadloom.infrastructure.db import open_db
from beadloom.services.cli import main
from beadloom.services.mcp_server import _dispatch_tool
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../services/mcp-server/"
    "the_mark_synced_tool_attests_only_what_an_attestation_brings_current.feature"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _verdicts_of(root: Path, ref_id: str) -> list[str]:
    """The status of every row ``sync-check --json`` publishes for *ref_id*."""
    data = json.loads(_cli(root, "sync-check", "--json").stdout)
    return [str(pair["status"]) for pair in data["pairs"] if pair["ref_id"] == ref_id]


def _sync_state(root: Path, ref_id: str) -> list[tuple[Any, ...]]:
    conn = sqlite3.connect(root / ".beadloom" / "beadloom.db")
    try:
        return conn.execute(
            "SELECT doc_path, code_path, code_hash_at_sync, doc_hash_at_sync, synced_at, "
            "baseline_source FROM sync_state WHERE ref_id = ? ORDER BY doc_path, code_path",
            (ref_id,),
        ).fetchall()
    finally:
        conn.close()


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a project holding one node in each verdict sync-check prints")
def _the_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@when(parsers.parse("the mark_synced tool is called for the node in {verdict}"))
def _call_the_tool(world: dict[str, Any], verdict: str) -> None:
    root = world["root"]
    ref_id = project.REFS[verdict]
    world["ref_id"] = ref_id
    world["verdicts_before"] = _verdicts_of(root, ref_id)
    world["sync_state_before"] = _sync_state(root, ref_id)
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        world["result"] = _dispatch_tool(
            conn, "mark_synced", {"ref_id": ref_id}, project_root=root
        )
    finally:
        conn.close()


@then("the tool names the pair as attested")
def _the_pair_is_attested(world: dict[str, Any]) -> None:
    ref_id = world["ref_id"]
    pair = {"doc_path": project.doc_path(ref_id), "code_path": project.code_path(ref_id)}
    assert world["result"]["attested"] == [pair], world["result"]


@then("sync-check reads every row of that node ok")
def _every_row_ok(world: dict[str, Any]) -> None:
    assert _verdicts_of(world["root"], world["ref_id"]) == ["ok"]


@then("the tool attests no pair")
def _attests_nothing(world: dict[str, Any]) -> None:
    assert world["result"]["attested"] == [], world["result"]
    assert world["result"]["pairs_synced"] == 0, world["result"]


@then(parsers.parse("the tool names the row with {remedy}"))
def _names_the_row(world: dict[str, Any], remedy: str) -> None:
    named = world["result"]["named"]
    assert [row["ref_id"] for row in named] == [world["ref_id"]], named
    assert remedy in named[0]["remedy"], named


@then("the tool names no row")
def _names_nothing(world: dict[str, Any]) -> None:
    assert world["result"]["named"] == [], world["result"]


@then("no sync_state row of that node was written")
def _nothing_written(world: dict[str, Any]) -> None:
    assert _sync_state(world["root"], world["ref_id"]) == world["sync_state_before"]


@then(parsers.parse("sync-check still reads the node {verdict}"))
def _still_reads(world: dict[str, Any], verdict: str) -> None:
    after = _verdicts_of(world["root"], world["ref_id"])
    assert after == world["verdicts_before"], after
    assert verdict in after, after


@then("the tool's summary is the closing line sync-update --yes prints for that node")
def _the_closing_line(world: dict[str, Any]) -> None:
    twin = project.build(world["workdir"] / "twin")
    output = _cli(twin, "sync-update", world["ref_id"], "--yes").output
    lines = [line for line in output.splitlines() if line.startswith("Sync update of ")]
    assert len(lines) == 1, output
    assert lines[0].split(f"; {MEASURED_BY}", 1)[0] == world["result"]["summary"], output


@then("the tool's counts are the node's rows after the call, by verdict")
def _the_counts(world: dict[str, Any]) -> None:
    after = _verdicts_of(world["root"], world["ref_id"])
    counts = world["result"]["counts"]
    assert sum(counts.values()) == len(after), counts
    assert {status: counts[status] for status in after} == {
        status: after.count(status) for status in after
    }, counts
