"""Steps of `a_docs_entry_outside_the_docs_directory_is_refused_by_name.feature`.

The feature file is under `tests/acceptance/application/reindex/`.

BDL-083 S4, BDL-UX #449, ``beadloom-3x0f``. ``reindex``, ``doctor`` and ``lint`` run through
the CLI over :mod:`tests.support.docs_outside_docs_dir_project`, which writes the project the
coordinator measured: a node declaring a document outside the docs directory beside one the
docs-relative contract places under it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main
from tests.support import docs_outside_docs_dir_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../application/reindex/a_docs_entry_outside_the_docs_directory_is_refused_by_name.feature"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _lines(world: dict[str, Any]) -> list[str]:
    return [line.strip() for line in world["result"].output.splitlines()]


def _names_the_refusal(line: str, entry: str) -> bool:
    return f"docs: {entry}," in line and f"'{project.NODE}'" in line and "outside docs/" in line


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "project", "entry": project.OUTSIDE}


@given("node added declaring ../NOTES.md and README.md with both files at the project root")
def _outside_and_docs_relative(world: dict[str, Any]) -> None:
    project.build(
        world["root"],
        [project.OUTSIDE, project.DOCS_RELATIVE],
        files=["NOTES.md", "README.md"],
    )


@given("node added declaring an absolute path to NOTES.md at the project root")
def _absolute(world: dict[str, Any]) -> None:
    world["entry"] = (world["root"] / "NOTES.md").as_posix()
    project.build(world["root"], [world["entry"]], files=["NOTES.md"])


@given("node added declaring ./README.md with docs/README.md on disk")
def _dot_slash(world: dict[str, Any]) -> None:
    project.build(world["root"], ["./README.md"], files=["docs/README.md"])


@given("the project is indexed")
def _indexed(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "reindex", "--full")
    assert result.exit_code == 0, result.output


@when("beadloom reindex runs")
def _reindex(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "reindex", "--full")


@when("beadloom doctor runs")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")


@when("beadloom lint --strict runs")
def _lint(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "lint", "--strict", "--format", "rich")


@then("an error line names ../NOTES.md, the node added and docs/")
@then("an error line names the absolute entry, the node added and docs/")
@then("an error row names ../NOTES.md, the node added and docs/")
def _error_line(world: dict[str, Any]) -> None:
    rows = [line for line in _lines(world) if _names_the_refusal(line, world["entry"])]
    assert len(rows) == 1, world["result"].output
    assert rows[0].startswith("[ERR]"), rows[0]


@then("the reindex exits 0 as it does for the graph's other errors")
def _reindex_exits_0(world: dict[str, Any]) -> None:
    assert world["result"].exit_code == 0, world["result"].output


@then("no row says added has no doc linked")
def _no_false_word(world: dict[str, Any]) -> None:
    assert f"Node '{project.NODE}' has no doc linked." not in world["result"].output


@then("a warning says added declares 2 docs and names docs/README.md and ../NOTES.md")
def _declares_two(world: dict[str, Any]) -> None:
    rows = [line for line in _lines(world) if f"Node '{project.NODE}' declares 2 doc(s)" in line]
    assert len(rows) == 1, world["result"].output
    assert rows[0].startswith("[warn]"), rows[0]
    assert "docs/README.md" in rows[0]
    assert project.OUTSIDE in rows[0]


@then("doctor exits 1")
@then("lint exits 1")
def _exits_1(world: dict[str, Any]) -> None:
    assert world["result"].exit_code == 1, world["result"].output


@then("no row says README.md has no ref_id")
def _linked(world: dict[str, Any]) -> None:
    assert "Doc 'README.md' has no ref_id" not in world["result"].output


@then("an error finding names ../NOTES.md, the node added and docs/")
def _lint_finding(world: dict[str, Any]) -> None:
    output = world["result"].output
    assert "[ERROR] docs-inside-docs-dir" in output, output
    assert any(_names_the_refusal(line, project.OUTSIDE) for line in _lines(world)), output
