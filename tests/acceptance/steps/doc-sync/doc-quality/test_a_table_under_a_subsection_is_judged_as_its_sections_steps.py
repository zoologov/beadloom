"""Steps for `doc-sync/doc-quality/a_table_under_a_subsection_is_judged_as_its_sections.feature`.

BDL-083 S4, BDL-UX #367, ``beadloom-awx4``. Every step runs the real check over a real document
with the sections the shipped templates declare, derived from the templates a bare project
composes rather than listed here; nothing is doubled, because a scenario that passes against a
double proves the double.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.doc_shape import shipped_decision_sections
from beadloom.doc_sync.doc_quality import DECISION_REASON, check_document
from tests.support.axes_subsections import (
    RULED_OUT_LINE,
    subsection_axes,
    subsection_of_notes,
)

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/doc-quality/a_table_under_a_subsection_is_judged_as_its_sections.feature"
)


@pytest.fixture()
def world() -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {}


@given("a work item whose Axes subsection table leaves one Why cell empty")
def _unreasoned(world: dict[str, Any]) -> None:
    world["text"] = subsection_axes(unreasoned=True)


@given("a work item whose Axes tables sit under two subsections")
def _subsections(world: dict[str, Any]) -> None:
    world["text"] = subsection_axes()


@given("a work item whose Axes subsection also lists changes in a table of its own")
def _with_changes(world: dict[str, Any]) -> None:
    world["text"] = subsection_axes(changes_table=True)


@given("a work item whose reason table sits under a subsection of a Notes heading")
def _under_notes(world: dict[str, Any]) -> None:
    world["text"] = subsection_of_notes()


@when("the writing standard is checked against the declared sections")
def _check(world: dict[str, Any], tmp_path: Path) -> None:
    declared = shipped_decision_sections(tmp_path)
    assert "axes" in declared, declared
    world["report"] = check_document(world["text"], path="RFC.md", decision_sections=declared)


@then(parsers.parse('"{check}" is reported at the row with the empty Why cell'))
def _reported_at_row(world: dict[str, Any], check: str) -> None:
    assert [(f.check, f.line) for f in world["report"].findings] == [(check, RULED_OUT_LINE)]


@then("no table is reported as not classified")
def _none_unclassified(world: dict[str, Any]) -> None:
    assert world["report"].unclassified == ()


@then("the three axis rows and the one decision row are judged")
def _four_judged(world: dict[str, Any]) -> None:
    report = world["report"]
    assert report.applicable[DECISION_REASON] == 4
    assert report.findings == ()
    assert report.unclassified == ()


@then("the two change rows are judged with the three axis rows and the one decision row")
def _six_judged(world: dict[str, Any]) -> None:
    report = world["report"]
    assert report.applicable[DECISION_REASON] == 6
    assert report.unclassified == ()


@then("the table is reported as not classified under its own subsection")
def _unclassified_under_own(world: dict[str, Any]) -> None:
    report = world["report"]
    assert [(t.section, t.rows) for t in report.unclassified] == [("Deviations", 1)]
    assert report.findings == ()
    assert report.applicable[DECISION_REASON] == 0
