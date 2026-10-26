"""Steps for the feature file named by the ``scenarios`` call below.

BDL-083 S4, BDL-UX #461, ``beadloom-b4ql``. Every step runs the command through the CLI over
:mod:`tests.support.every_verdict_project`: the whole fixture, whose ``excused`` node holds the
one exempt row, or the fixture built with a subset of its nodes. The staged run needs a real git
repository, because ``--staged`` asks git what a commit stages.
"""

from __future__ import annotations

import json
import re
import subprocess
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
    "the_sync_check_report_note_counts_the_rows_the_check_read.feature"
)

#: The words the note under the status table opens with, before the rows it counts.
NOTE_LEAD = "`unchecked` counts the nodes that declare a document and contribute no pair; "

#: The words the report's instrument line opens with, the last line ``--report`` prints.
INSTRUMENT_LEAD = "_Doc sync report; measured by beadloom "

#: The note's count when it calls every row it counts judged, exempt rows included.
JUDGED_COUNT = re.compile(r"the \d+ row\(s\) the check judged")

_OK_AND_EXEMPT = ("ok", "exempt")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a project of one node in each verdict, outside git, for the read-rows note")
def _the_every_verdict_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@given("a project of one ok node and one exempt node, outside git, for the read-rows note")
def _the_ok_and_exempt_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj", _OK_AND_EXEMPT)


@given("a project of one ok node alone, outside git, for the read-rows note")
def _the_ok_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj", ("ok",))


@given(
    "a project of one ok node and one exempt node, committed with both documents staged, for "
    "the read-rows note"
)
def _the_staged_project(world: dict[str, Any]) -> None:
    root = project.build(world["workdir"] / "proj", _OK_AND_EXEMPT)
    staged = [f"docs/{project.doc_path(ref_id)}" for ref_id in (project.OK, project.EXEMPT)]
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n", encoding="utf-8")
    excluded = [f":!{path}" for path in staged]
    _git(root, "add", "--", ".gitignore", ".beadloom/_graph", "src", "docs", *excluded)
    _git(root, "commit", "-q", "-m", "baseline")
    _git(root, "add", "--", *staged)
    world["root"] = root


@when("the read-rows report is printed over the whole project")
def _print_whole(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "sync-check", "--report")


@when(parsers.parse("the read-rows report is printed with {arguments}"))
def _print_narrowed(world: dict[str, Any], arguments: str) -> None:
    world["result"] = _cli(world["root"], "sync-check", "--report", *arguments.split())


@when("the plain, porcelain and JSON sync-check are run over that project")
def _every_other_form(world: dict[str, Any]) -> None:
    world["results"] = [
        _cli(world["root"], "sync-check", *flags) for flags in ((), ("--porcelain",), ("--json",))
    ]


@then(parsers.parse('the report exits {code:d} with the note "{note}"'))
def _exits_with_note(world: dict[str, Any], code: int, note: str) -> None:
    result = world["result"]
    assert result.exit_code == code, result.output
    lines = str(result.stdout).splitlines()
    notes = [line for line in lines if line.startswith(NOTE_LEAD)]
    assert notes == [NOTE_LEAD + note], result.stdout


@then(parsers.parse('it closes with "{sentence}"'))
def _closes_with(world: dict[str, Any], sentence: str) -> None:
    result = world["result"]
    lines = [line for line in str(result.stdout).splitlines() if line]
    assert lines[-1].startswith(INSTRUMENT_LEAD), result.stdout
    assert lines[-2] == sentence, result.stdout


@then("no line of the report says that an exempt row was judged")
def _no_exempt_row_judged(world: dict[str, Any]) -> None:
    assert JUDGED_COUNT.search(str(world["result"].stdout)) is None, world["result"].stdout


@then("each exits 0 and no line of any carries the report's note under its status table")
def _no_note(world: dict[str, Any]) -> None:
    for result in world["results"]:
        assert result.exit_code == 0, result.output
        output = str(result.stdout)
        assert NOTE_LEAD.strip() not in output, output
        assert "the check read" not in output, output
    json.loads(world["results"][-1].stdout)
