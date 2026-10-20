"""Steps for `application/doctor/doctor_names_its_sync_verdict_as_recorded.feature`.

BDL-083 S4, `beadloom-r9t5` (BDL-UX #362). The repository `package_lacking_a_module` builds
holds one README paired with three code files of its package, one of which the README no
longer names. The reason is `missing_modules`, which only the computation knows until
`sync-check` records it: the state in which `doctor` and `sync-check` gave opposite answers.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, scenarios, then, when

from tests.support.package_lacking_a_module import (
    build,
    plain,
    run,
    run_after_sync_check,
    stale_pairs,
)

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/doctor/doctor_names_its_sync_verdict_as_recorded.feature")

#: The sentence that names the difference between the two surfaces.
COMPUTES = "`beadloom sync-check` computes the current verdict"


@pytest.fixture()
def world() -> dict[str, Any]:
    return {}


@given("a git repository whose package document does not name one of its modules")
def _given_a_document_lacking_a_module(
    world: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    world["project"] = build(tmp_path, monkeypatch)


@when("beadloom doctor is run before sync-check")
def _when_doctor_first(world: dict[str, Any]) -> None:
    # `build` ends on a `sync-check`, which recorded the reasons. A full reindex rebuilds
    # the index with every pair as the build left it: the state a fresh checkout's index
    # is in before its first `sync-check`.
    rebuilt = run(world["project"], "reindex", "--full")
    assert rebuilt.exit_code == 0, rebuilt.output
    world["doctor"] = plain(run(world["project"], "doctor").stdout)


@when("beadloom doctor is run after sync-check")
def _when_doctor_after(world: dict[str, Any]) -> None:
    world["doctor"] = run_after_sync_check(world["project"], "doctor")


@then("doctor says no pair is recorded stale or missing in the index")
def _then_doctor_recorded_clean(world: dict[str, Any]) -> None:
    doctor = world["doctor"]
    assert "No pair is recorded stale or missing in the index" in doctor, doctor
    assert "No stale sync entries" not in doctor, doctor


@then("doctor says that beadloom sync-check computes the current verdict")
def _then_doctor_names_the_difference(world: dict[str, Any]) -> None:
    assert COMPUTES in world["doctor"], world["doctor"]


@then("sync-check reports stale pairs that doctor's verdict did not hold")
def _then_sync_check_differs(world: dict[str, Any]) -> None:
    assert "Pair recorded stale" not in world["doctor"], world["doctor"]
    assert stale_pairs(world["project"]), "sync-check computed no stale pair"


@then("doctor lists every stale pair sync-check reports as recorded stale")
def _then_doctor_lists_recorded(world: dict[str, Any]) -> None:
    pairs = stale_pairs(world["project"])
    assert pairs, pairs
    for pair in pairs:
        line = (
            f"Pair recorded stale for '{pair['ref_id']}': "
            f"doc={pair['doc_path']}, code={pair['code_path']}"
        )
        assert line in world["doctor"], (line, world["doctor"])
    assert COMPUTES in world["doctor"], world["doctor"]
