"""Steps for the feature a narrowed sync-check that matched no pair names the rows it counted.

BDL-083 S4, BDL-UX #420, ``beadloom-tnyn``. Every step runs ``sync-check`` or ``sync-update``
through the CLI. The narrowed runs go over :mod:`tests.support.committed_check_project`: the
every-verdict project, which declares no reference document, and the reference-document
project, which declares two, both committed to git so ``--staged`` has an answer. The reach a
narrowed line states is compared with the reach the whole-project run read over the same
project, so the scenario holds the words and the number.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.instrument import MEASURED_BY
from beadloom.services.cli import main
from tests.support import committed_check_project, every_verdict_project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/sync-check/a_narrowed_sync_check_that_matched_no_pair_names_its_rows.feature"
)

#: The sentence the whole-project run over a project with no pair prints, before its instrument.
NO_PAIRS = "No sync pairs found"

#: The clause the whole project's line states the reach under.
UNLABELLED = "; untracked check read: "

#: The clause a line that counts fewer rows than the project's states the same reach under.
LABELLED = "; untracked check read across the project: "

#: The line a ``--staged`` run git cannot answer leads with.
GIT_SILENT = "Scoped to the commit: git could not say what this commit stages"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _closing_line(output: str) -> str:
    lines = [line for line in output.splitlines() if line.startswith("Sync check")]
    assert len(lines) == 1, output
    return lines[0]


def _without_instrument(line: str) -> str:
    return line.split(f"; {MEASURED_BY}", 1)[0]


def _reach(line: str, clause: str) -> str:
    """The reach sentence *line* states under *clause*, up to the instrument clause."""
    assert clause in line, line
    return _without_instrument(line.split(clause, 1)[1])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given(parsers.parse("a project with {references}, committed to git with {staging}"))
def _the_committed_project(world: dict[str, Any], references: str, staging: str) -> None:
    root = world["workdir"] / "proj"
    if references == "reference documents":
        assert staging == "nothing staged", staging
        committed_check_project.with_reference_documents(root)
    else:
        assert references == "no reference document", references
        assert staging in ("nothing staged", "the stale node's document staged"), staging
        committed_check_project.every_verdict(root, staged=staging != "nothing staged")
    world["root"] = root
    world["whole_line"] = _closing_line(_cli(root, "sync-check").output)


@given("a project with no node, outside git")
def _the_empty_project(world: dict[str, Any]) -> None:
    world["root"] = every_verdict_project.build(world["workdir"] / "proj", [])


@when(parsers.parse("sync-check is run with {arguments}"))
def _run(world: dict[str, Any], arguments: str) -> None:
    result = _cli(world["root"], "sync-check", *arguments.split())
    assert result.exit_code == 0, result.output
    world["output"] = result.output


@when("sync-update NOPE is run with --check")
def _run_check(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-update", "NOPE", "--check")
    assert result.exit_code == 0, result.output
    world["output"] = result.output


@when("the sync-check report is printed with --ref NOPE")
def _run_report(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check", "--ref", "NOPE", "--report")
    assert result.exit_code == 0, result.output
    world["output"] = result.output


@when("sync-check is run over that project")
def _run_whole(world: dict[str, Any]) -> None:
    _run(world, "")


@when("sync-check is run over that project with --staged")
def _run_staged_outside_git(world: dict[str, Any]) -> None:
    _run(world, "--staged")


@then(parsers.parse('no line says "{sentence}"'))
def _no_sentence(world: dict[str, Any], sentence: str) -> None:
    assert sentence not in world["output"], world["output"]


@then(parsers.parse('the closing line is led by "{lead}" and counts {rows:d} row(s)'))
def _led_by(world: dict[str, Any], lead: str, rows: int) -> None:
    line = _closing_line(world["output"])
    assert line.startswith(f"{lead}: {rows} row(s): "), line


@then("it states the reach the whole-project run read as the project's")
def _labelled(world: dict[str, Any]) -> None:
    line = _closing_line(world["output"])
    assert UNLABELLED not in line, line
    assert _reach(line, LABELLED) == _reach(world["whole_line"], UNLABELLED), line


@then("its one line is the closing line sync-check --ref NOPE prints over the project")
def _the_same_line(world: dict[str, Any]) -> None:
    expected = _closing_line(_cli(world["root"], "sync-check", "--ref", "NOPE").output)
    assert world["output"].splitlines() == [expected], world["output"]


@then(parsers.parse('the report is headed "{heading}"'))
def _headed(world: dict[str, Any], heading: str) -> None:
    assert world["output"].splitlines()[0] == heading, world["output"]


@then("it counts 0 row(s) the check judged and does not say the documentation is up to date")
def _zero_rows(world: dict[str, Any]) -> None:
    output = world["output"]
    counts = re.findall(r"^\| [a-z_]+ \| (\d+) \|$", output.split("Reference status")[0], re.M)
    assert counts, output
    assert set(counts) == {"0"}, output
    assert "the 0 row(s) the check judged" in output, output
    assert "up to date" not in output, output


def _the_sentence(line: str) -> None:
    assert _without_instrument(line) == NO_PAIRS, line
    assert f"{NO_PAIRS}; {MEASURED_BY}beadloom " in line, line


@then(
    parsers.parse('its one line is the sentence "{sentence}" and the instrument that measured it')
)
def _only_the_sentence(world: dict[str, Any], sentence: str) -> None:
    assert sentence == NO_PAIRS
    lines = world["output"].splitlines()
    assert len(lines) == 1, world["output"]
    _the_sentence(lines[0])


@then("its first line says git could not say what the commit stages")
def _git_silent(world: dict[str, Any]) -> None:
    assert world["output"].splitlines()[0].startswith(GIT_SILENT), world["output"]


@then(
    parsers.parse('its last line is the sentence "{sentence}" and the instrument that measured it')
)
def _last_the_sentence(world: dict[str, Any], sentence: str) -> None:
    assert sentence == NO_PAIRS
    lines = world["output"].splitlines()
    assert len(lines) == 2, world["output"]
    _the_sentence(lines[-1])
