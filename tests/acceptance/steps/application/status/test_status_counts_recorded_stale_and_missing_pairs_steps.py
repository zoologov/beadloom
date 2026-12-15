"""Steps for `application/status/status_counts_recorded_stale_and_missing_pairs.feature`.

BDL-083 S4, `beadloom-r9t5` (BDL-UX #362), decision (a). The repository
`package_lacking_a_module` builds holds three stale pairs and no missing one after
`sync-check`, so the two rows read three and zero.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, scenarios, then, when

from tests.support.package_lacking_a_module import (
    build,
    run,
    run_after_sync_check,
    stale_pairs,
)

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/status/status_counts_recorded_stale_and_missing_pairs.feature")


@pytest.fixture()
def world() -> dict[str, Any]:
    return {}


@given("a git repository whose package document does not name one of its modules")
def _given_a_document_lacking_a_module(
    world: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    world["project"] = build(tmp_path, monkeypatch)


@when("beadloom status is run after sync-check")
def _when_status(world: dict[str, Any]) -> None:
    world["status"] = run_after_sync_check(world["project"], "status")
    world["status_json"] = json.loads(run(world["project"], "status", "--json").stdout)


@then("status prints recorded stale pairs and recorded missing pairs on two rows")
def _then_status_rows(world: dict[str, Any]) -> None:
    pairs = len(stale_pairs(world["project"]))
    # A row is its label, its number and a trend, which the snapshots of this run decide.
    rows = [
        " ".join(line.split())
        for line in world["status"].splitlines()
        if line.strip().startswith("Recorded")
    ]
    assert len(rows) == 2, rows
    assert rows[0].startswith(f"Recorded stale pairs {pairs}"), rows
    assert rows[1].startswith("Recorded missing pairs 0"), rows
    assert "Stale docs" not in world["status"], world["status"]


@then("status --json counts as many stale pairs as sync-check reports in JSON")
def _then_status_json(world: dict[str, Any]) -> None:
    payload = world["status_json"]
    expected = (len(stale_pairs(world["project"])), 0)
    assert (payload["stale_count"], payload["missing_count"]) == expected, payload
