"""The rows a ``sync-check`` line counts are named in its lead and in its ``--json`` scope.

BDL-083 S4, BDL-UX #412, ``beadloom-vb4b``, the standing wording rule (#181, #187) as #410
applied it: a line states the population it ran over. ``sync-check --ref`` and ``--staged``
narrow the rows the closing line counts and not the reach the untracked check read, so a
narrowed line names its rows in its lead and the reach as the project's. One object answers both
the lead and the JSON fields (BDL-UX #439).
"""

from __future__ import annotations

import pytest

from beadloom.application.ref_attestation import CheckPopulation

#: Every population a run can count, with its lead and JSON scope.
POPULATIONS = [
    (CheckPopulation(), "Sync check", {"ref": None, "staged": False}, False),
    (CheckPopulation(ref_id="gone"), "Sync check of gone", {"ref": "gone", "staged": False}, True),
    (
        CheckPopulation(staged=True),
        "Sync check of the staged pairs",
        {"ref": None, "staged": True},
        True,
    ),
    (
        CheckPopulation(ref_id="moved", staged=True),
        "Sync check of the staged pairs of moved",
        {"ref": "moved", "staged": True},
        True,
    ),
]


@pytest.mark.parametrize(("population", "lead", "scope", "narrowed"), POPULATIONS)
def test_a_population_names_its_rows_by_one_lead_and_one_scope(
    population: CheckPopulation, lead: str, scope: dict[str, object], narrowed: bool
) -> None:
    assert population.lead == lead
    assert population.scope == scope
    assert population.scope["staged"] is population.staged
    assert population.narrowed is narrowed


def test_the_lead_of_one_ref_is_the_lead_sync_update_check_prints() -> None:
    # `sync-update <ref> --check` led its line `Sync check of <ref>` before this bead (#394); the
    # two commands share the words because they share the object.
    assert CheckPopulation(ref_id="steady").lead == "Sync check of steady"


#: The clause each population adds after the words it is led by (BDL-UX #419): the
#: ``sync-check --report`` heading carries it after the report's title.
OF_CLAUSES = [
    (CheckPopulation(), ""),
    (CheckPopulation(ref_id="gone"), " of gone"),
    (CheckPopulation(staged=True), " of the staged pairs"),
    (CheckPopulation(ref_id="moved", staged=True), " of the staged pairs of moved"),
]


@pytest.mark.parametrize(("population", "of_clause"), OF_CLAUSES)
def test_the_lead_is_the_check_lead_followed_by_the_populations_of_clause(
    population: CheckPopulation, of_clause: str
) -> None:
    assert population.of_clause == of_clause
    assert population.lead == f"Sync check{of_clause}"
