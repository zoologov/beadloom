"""Steps for `application/debt-report/the_debt_report_counts_recorded_stale_pairs.feature`.

BDL-083 S4, `beadloom-r9t5` (BDL-UX #362), decision (b). The repository
`package_lacking_a_module` builds holds three stale pairs over one node after
`sync-check`, so a count of pairs and a count of nodes differ.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, scenarios, then, when

from tests.support.package_lacking_a_module import build, run_after_sync_check, stale_pairs

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/debt-report/the_debt_report_counts_recorded_stale_pairs.feature")


@pytest.fixture()
def world() -> dict[str, Any]:
    return {}


@given("a git repository whose package document does not name one of its modules")
def _given_a_document_lacking_a_module(
    world: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    world["project"] = build(tmp_path, monkeypatch)


@when("the debt report is run after sync-check")
def _when_debt_report(world: dict[str, Any]) -> None:
    world["debt"] = run_after_sync_check(world["project"], "status", "--debt-report")


@then("the debt report counts as many recorded stale pairs as sync-check reports in JSON")
def _then_debt_counts_pairs(world: dict[str, Any]) -> None:
    pairs = stale_pairs(world["project"])
    # Pairs and nodes differ on this tree, so a count of either cannot pass for the other.
    assert len(pairs) > len({pair["ref_id"] for pair in pairs}), pairs
    assert f"recorded stale pairs: {len(pairs)}" in world["debt"], world["debt"]
