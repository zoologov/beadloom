"""Steps for the feature file named by the ``scenarios`` call below.

BDL-083 S4, BDL-UX #465 with #461's variant B, ``beadloom-x1dl``. Every step runs the command
through the CLI over :mod:`tests.support.every_verdict_project`: the whole fixture, whose
``unsure`` node holds the one row with no baseline, or the fixture built with a subset of its
nodes. The project is outside git, so the unverified row stays unverified.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/sync-check/"
    "the_sync_check_report_note_names_the_unverified_rows_apart.feature"
)

#: The words the note under the status table opens with, before the rows it counts.
NOTE_LEAD = "`unchecked` counts the nodes that declare a document and contribute no pair; "

#: The words the report's instrument line opens with, the last line ``--report`` prints.
INSTRUMENT_LEAD = "_Doc sync report; measured by beadloom "

#: A count of rows the note calls judged, in the words #442 wrote before the rulings.
JUDGED_COUNT = re.compile(r"the \d+ row\(s\) the check judged")

#: The closing line of the fence the report names the unverified row in.
FENCE = "```"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _lines(world: dict[str, Any]) -> list[str]:
    return [line for line in str(world["result"].stdout).splitlines() if line]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a project of one node in each verdict, outside git, for the not-verified note")
def _the_every_verdict_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@given(parsers.parse("a project of the nodes {verdicts}, outside git, for the not-verified note"))
def _the_project_of(world: dict[str, Any], verdicts: str) -> None:
    chosen = [verdict.strip() for verdict in verdicts.split(",")]
    world["root"] = project.build(world["workdir"] / "proj", chosen)


@when("the not-verified report is printed over the whole project")
def _print_whole(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "sync-check", "--report")


@when(parsers.parse("the not-verified report is printed with {arguments}"))
def _print_narrowed(world: dict[str, Any], arguments: str) -> None:
    world["result"] = _cli(world["root"], "sync-check", "--report", *arguments.split())


@then(parsers.parse('the report exits {code:d} with the read-rows note "{note}"'))
def _exits_with_note(world: dict[str, Any], code: int, note: str) -> None:
    result = world["result"]
    assert result.exit_code == code, result.output
    notes = [line for line in _lines(world) if line.startswith(NOTE_LEAD)]
    assert notes == [NOTE_LEAD + note], result.stdout


@then("no line of the report counts the unverified row as judged")
def _unverified_not_judged(world: dict[str, Any]) -> None:
    output = str(world["result"].stdout)
    assert JUDGED_COUNT.search(output) is None, output
    note = next(line for line in _lines(world) if line.startswith(NOTE_LEAD))
    assert "1 not verified" in note, output
    assert "[not verified] unsure:" in output, output


@then("no sentence closes the report over its unverified row")
def _no_closing_sentence(world: dict[str, Any]) -> None:
    lines = _lines(world)
    assert lines[-1].startswith(INSTRUMENT_LEAD), world["result"].stdout
    assert lines[-2] == FENCE, world["result"].stdout
    assert not any("up to date" in line for line in lines), world["result"].stdout


@then("no line of the report says the check judged a count of rows")
def _no_judged_count(world: dict[str, Any]) -> None:
    output = str(world["result"].stdout)
    assert JUDGED_COUNT.search(output) is None, output
