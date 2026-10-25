"""Steps for the feature file named by the ``scenarios`` call below.

BDL-083 S4, BDL-UX #447, ``beadloom-m0eg``. Every step runs ``sync-update`` over the ok node
through the CLI, with an empty standard input, over the project
:mod:`tests.support.reference_document_project` builds. Built with its declared reference
document, the ok node's own document watches the graph and the graph moved after it was
baselined; built without it, only ``DRIFTED``, a document no node declares, watches the graph.
Either way ``DRIFTED`` has drifted.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import every_verdict_project, reference_document_project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/sync-check/"
    "sync_update_over_a_ref_prints_and_judges_the_reference_documents_of_its_own_rows.feature"
)

#: The ref whose pair reads ok, and the head of the row ``sync-check`` prints for that pair.
REF = every_verdict_project.OK
PAIR_ROW_HEAD = f"[ok] {REF}: "

#: The arguments each mode adds after the ref: none for the interactive run.
MODE_ARGUMENTS = {"interactively": (), "with --check": ("--check",)}

#: The interactive sentence over any ref.
ANY_UP_TO_DATE = re.compile(r"^All docs for .+ are up to date\.$")


def _lines(world: dict[str, Any]) -> list[str]:
    return [line.strip() for line in str(world["result"].stdout).splitlines()]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a project whose ok node's own document watches the graph, after the graph moved")
def _declared(world: dict[str, Any]) -> None:
    world["root"] = reference_document_project.build(
        world["workdir"] / "proj", declared_reference=True
    )


@given("a project whose reference document no node declares drifted from the graph")
def _undeclared(world: dict[str, Any]) -> None:
    world["root"] = reference_document_project.build(world["workdir"] / "proj")


@given("the ok node's own document is baselined against the surface it watches")
def _baselined(world: dict[str, Any]) -> None:
    result = CliRunner().invoke(
        main,
        [
            "sync-update",
            reference_document_project.DECLARED,
            "--yes",
            "--project",
            str(world["root"]),
        ],
    )
    assert result.exit_code == 0, result.output


@when(parsers.parse("sync-update is run over the ok node {mode} with its standard input closed"))
def _sync_update(world: dict[str, Any], mode: str) -> None:
    arguments = ["sync-update", REF, *MODE_ARGUMENTS[mode], "--project", str(world["root"])]
    world["result"] = CliRunner().invoke(main, arguments, input="")


@then(parsers.parse('the run exits 0 and the line after the ok node\'s pair row is "{row}"'))
def _row_after_the_pair(world: dict[str, Any], row: str) -> None:
    result = world["result"]
    assert result.exit_code == 0, result.output
    lines = _lines(world)
    pair = [i for i, line in enumerate(lines) if line.startswith(PAIR_ROW_HEAD)]
    assert len(pair) == 1, result.stdout
    assert lines[pair[0] + 1] == row, result.stdout


@then("no line of it says that the ok node's docs are up to date")
def _no_sentence(world: dict[str, Any]) -> None:
    said = [line for line in _lines(world) if ANY_UP_TO_DATE.match(line)]
    assert said == [], world["result"].stdout


@then(parsers.parse('the run exits 0 and its line before the closing line is "{sentence}"'))
def _before_the_closing_line(world: dict[str, Any], sentence: str) -> None:
    result = world["result"]
    assert result.exit_code == 0, result.output
    lines = [line for line in _lines(world) if line]
    assert lines[-1].startswith(f"Sync update of {REF}: "), result.stdout
    assert lines[-2] == sentence, result.stdout


@then(parsers.parse("it prints no row for {doc_path}"))
def _no_row_for(world: dict[str, Any], doc_path: str) -> None:
    named = [line for line in _lines(world) if doc_path in line]
    assert named == [], world["result"].stdout
