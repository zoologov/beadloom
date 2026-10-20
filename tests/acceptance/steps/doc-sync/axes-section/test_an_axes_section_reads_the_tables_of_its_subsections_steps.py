"""Steps for `doc-sync/axes-section/an_axes_section_reads_the_tables_of_its_subsections.feature`.

BDL-083 S4, BDL-UX #316, ``beadloom-zuby``. Every step reads a real document through the real
grammar, :func:`~beadloom.doc_sync.axes_section.read_axes_section`, and runs the real check;
nothing is doubled, because a scenario that passes against a double proves the double.
"""

from __future__ import annotations

from typing import Any

import pytest
from pytest_bdd import given, scenarios, then, when

from beadloom.doc_sync.axes_section import check_axes_section, read_axes_section
from beadloom.doc_sync.doc_shape import EMPTY_SECTION
from tests.support.axes_subsections import (
    FIRST_SEED,
    SECOND_SEED,
    axes_without_rows,
    flat_axes,
    subsection_axes,
)

scenarios(
    "../../../doc-sync/axes-section/an_axes_section_reads_the_tables_of_its_subsections.feature"
)


@pytest.fixture()
def world() -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {}


@given("a work item whose Axes tables sit under two subsections")
def _subsections(world: dict[str, Any]) -> None:
    world["text"] = subsection_axes()


@given("a work item whose Axes subsection also lists changes in a table of its own")
def _with_changes(world: dict[str, Any]) -> None:
    world["text"] = subsection_axes(changes_table=True)


@given("a work item whose Axes section is one table and no subsection")
def _flat(world: dict[str, Any]) -> None:
    world["text"] = flat_axes()


@given("a work item whose Axes section carries prose and no table")
def _no_rows(world: dict[str, Any]) -> None:
    world["text"] = axes_without_rows()


@when("the Axes section is read back")
def _read(world: dict[str, Any]) -> None:
    world["section"] = read_axes_section(world["text"])
    assert world["section"] is not None


@when("the Axes section is checked")
def _check(world: dict[str, Any]) -> None:
    world["findings"] = check_axes_section("RFC.md", world["text"])


@then("every row of both tables is read")
def _both_tables(world: dict[str, Any]) -> None:
    section = world["section"]
    assert [(axis.node, axis.in_scope) for axis in section.axes] == [
        ("sync-check", True),
        ("scanner", False),
        ("rule-engine", True),
    ]
    assert section.tables == 2


@then("each subsection keeps the seed its own block names")
def _own_seeds(world: dict[str, Any]) -> None:
    blocks = [block for block in world["section"].blocks if block.axes]
    assert [block.seed for block in blocks] == [FIRST_SEED, SECOND_SEED]
    assert [len(block.axes) for block in blocks] == [2, 1]


@then("only the rows of the axes table are read")
def _only_axes(world: dict[str, Any]) -> None:
    section = world["section"]
    assert [axis.node for axis in section.axes] == ["sync-check", "scanner", "rule-engine"]
    assert section.tables == 2


@then("every row of the table is read")
def _flat_rows(world: dict[str, Any]) -> None:
    section = world["section"]
    assert [axis.node for axis in section.axes] == ["sync-check", "scanner"]
    assert section.seed == FIRST_SEED
    assert section.tables == 1


@then("the document is reported as an empty Axes section")
def _empty(world: dict[str, Any]) -> None:
    findings = world["findings"]
    assert [(finding.check, finding.line) for finding in findings] == [(EMPTY_SECTION, 3)]
    assert "0 row(s)" in findings[0].excerpt
