"""Steps for `doc-sync/scope-check/a_ruled_out_finding_names_each_axis_once.feature`.

BDL-083 S4, BDL-UX #369, ``beadloom-jbbi``. Every step reads a real ``## Axes`` section through
the real grammar and runs the real comparison
(:func:`~beadloom.doc_sync.scope_check.declared_scope`,
:func:`~beadloom.doc_sync.scope_check.check_commit_scope`); nothing is doubled.
"""

from __future__ import annotations

from typing import Any

import pytest
from pytest_bdd import given, scenarios, then, when

from beadloom.doc_sync.axes_section import read_axes_section
from beadloom.doc_sync.scope_check import check_commit_scope, declared_scope
from tests.support.ruled_out_axes import (
    CONTEXT,
    RULED_OUT,
    RULED_OUT_PATH,
    ruled_out_by_one_row,
    ruled_out_by_two_tables,
)

scenarios("../../../doc-sync/scope-check/a_ruled_out_finding_names_each_axis_once.feature")

_NODE_CONTEXTS = {"sync-check": CONTEXT, RULED_OUT: CONTEXT}


@pytest.fixture()
def world() -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {}


@given("a work item whose two Axes tables each rule one node out by the same two axes")
def _two_tables(world: dict[str, Any]) -> None:
    world["text"] = ruled_out_by_two_tables()


@given("a work item whose one Axes row rules one node out")
def _one_row(world: dict[str, Any]) -> None:
    world["text"] = ruled_out_by_one_row()


@when("a commit staging a path that node owns is judged against them")
def _judge(world: dict[str, Any]) -> None:
    section = read_axes_section(world["text"])
    assert section is not None
    scope = declared_scope(section, document="RFC.md", node_contexts=_NODE_CONTEXTS)
    verdict = check_commit_scope(
        [RULED_OUT_PATH], scope, ownership={RULED_OUT_PATH: (RULED_OUT, CONTEXT)}
    )
    assert len(verdict.findings) == 1, verdict.findings
    world["finding"] = verdict.findings[0]


@then("the finding names the axes `callers`, `branches` once each, in 2 table(s)")
def _names_each_once(world: dict[str, Any]) -> None:
    assert world["finding"].excerpt == (
        f"`{RULED_OUT}`, which the axes `callers`, `branches` name in 2 table(s) "
        "and rule out of scope"
    )


@then("the remediation names the 4 rows that ruled the node out")
def _four_rows(world: dict[str, Any]) -> None:
    assert world["finding"].remediation.startswith(
        f"rule the 4 `callers`, `branches` rows for `{RULED_OUT}` into scope"
    )


@then("the finding names the axis `co-writers` in 1 table(s)")
def _names_one(world: dict[str, Any]) -> None:
    assert world["finding"].excerpt == (
        f"`{RULED_OUT}`, which the axis `co-writers` names in 1 table(s) and rules out of scope"
    )


@then("the remediation names the one row that ruled the node out")
def _one_row_remediation(world: dict[str, Any]) -> None:
    assert world["finding"].remediation.startswith(
        f"rule the `co-writers` row for `{RULED_OUT}` into scope"
    )
