"""Steps for `doc-sync/scope-check/the_verdict_states_the_axes_it_read.feature`.

BDL-083 S4, BDL-UX #316, ``beadloom-zuby``. The first scenario runs the real comparison
(:func:`~beadloom.doc_sync.scope_check.declared_scope`,
:func:`~beadloom.doc_sync.scope_check.check_commit_scope`) over a section read by the real
grammar; the second runs the real :func:`~beadloom.application.declared_scope.scope_check` over
a work item on disk, which reads the section before it asks for an index.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, scenarios, then, when

from beadloom.application.declared_scope import scope_check
from beadloom.doc_sync.axes_section import read_axes_section
from beadloom.doc_sync.scope_check import check_commit_scope, declared_scope
from tests.support.axes_subsections import axes_without_rows, subsection_axes

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../doc-sync/scope-check/the_verdict_states_the_axes_it_read.feature")

_NODE_CONTEXTS = {"sync-check": "doc-sync", "scanner": "doc-sync", "rule-engine": "graph"}


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path}


@given("a work item whose Axes tables sit under two subsections")
def _subsections(world: dict[str, Any]) -> None:
    world["text"] = subsection_axes()


@given("a work item whose Axes section carries prose and no table")
def _no_rows(world: dict[str, Any]) -> None:
    world["text"] = axes_without_rows()


@when("a commit staging a path a subsection keeps is judged")
def _judge(world: dict[str, Any]) -> None:
    section = read_axes_section(world["text"])
    assert section is not None
    scope = declared_scope(section, document="RFC.md", node_contexts=_NODE_CONTEXTS)
    verdict = check_commit_scope(
        ["src/pkg/three.py"], scope, ownership={"src/pkg/three.py": ("rule-engine", "graph")}
    )
    world["findings"] = verdict.findings
    world["line"] = verdict.describe()


@when("the branch's commit scope is checked")
def _check_branch(world: dict[str, Any]) -> None:
    root: Path = world["root"]
    folder = root / ".claude" / "development" / "docs" / "features" / "KEY-1"
    folder.mkdir(parents=True)
    (folder / "RFC.md").write_text(world["text"], encoding="utf-8")
    run = scope_check(root, branch="features/KEY-1")
    world["findings"] = run.verdict.findings
    world["line"] = run.describe()


@then("no path is reported outside the declared axes")
def _none_outside(world: dict[str, Any]) -> None:
    assert world["findings"] == ()


@then("the verdict states 2 table(s), 3 row(s) and 2 approved node(s)")
def _population(world: dict[str, Any]) -> None:
    assert "axes read: 2 table(s), 3 row(s), 2 approved node(s)" in world["line"]


@then("the verdict states that 0 axes were read")
def _zero(world: dict[str, Any]) -> None:
    line = world["line"]
    assert "0 axes read" in line
    assert "0 table(s), 0 row(s), 0 approved node(s)" in line
