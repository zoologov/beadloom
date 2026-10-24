"""Steps for `doc-sync/sync-check/a_per_ref_closing_line_names_the_reach_as_the_projects.feature`.

BDL-083 S4, BDL-UX #410, ``beadloom-3z7d``. Every step runs the real commands through the CLI
— ``sync-check``, ``sync-update <ref> --check``, ``sync-update <ref> --yes`` and
``sync-update --all --yes`` — over :mod:`tests.support.every_verdict_project`, whose eight rows
hold one node per verdict. The reach a closing line states is compared with the reach
``sync-check`` read over the same project, so the scenario holds the words and the number.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.instrument import MEASURED_BY
from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/sync-check/a_per_ref_closing_line_names_the_reach_as_the_projects.feature"
)

#: The clause the whole project's line states the reach under.
UNLABELLED = "; untracked check read: "

#: The clause a line that counts one ref's rows states the same reach under.
LABELLED = "; untracked check read across the project: "

#: The leads of the closing lines these steps read.
LEADS = ("Sync check: ", "Sync check of ", "Sync update of ")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _closing_line(output: str) -> str:
    lines = [line for line in output.splitlines() if line.startswith(LEADS)]
    assert len(lines) == 1, output
    return lines[0]


def _reach(line: str, clause: str) -> str:
    """The reach sentence *line* states under *clause*, up to the instrument clause."""
    assert clause in line, line
    return line.split(clause, 1)[1].split(f"; {MEASURED_BY}", 1)[0]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a project holding one node in each verdict, its reach read by sync-check")
def _the_project(world: dict[str, Any]) -> None:
    root = project.build(world["workdir"] / "proj")
    world["root"] = root
    world["reach"] = _reach(_closing_line(_cli(root, "sync-check").output), UNLABELLED)


@when(parsers.parse("sync-update is run over the node whose code file is gone with {arguments}"))
def _update_the_gone_node(world: dict[str, Any], arguments: str) -> None:
    result = _cli(world["root"], "sync-update", project.MISSING, *arguments.split())
    assert result.exit_code == 0, result.output
    world["line"] = _closing_line(result.output)


@when(parsers.parse("{command} is run over the whole project"))
def _run_over_the_project(world: dict[str, Any], command: str) -> None:
    result = _cli(world["root"], *command.split())
    world["line"] = _closing_line(result.output)


def _rows_counted(line: str) -> int:
    match = re.search(r"(\d+) row\(s\): ", line)
    assert match, line
    return int(match.group(1))


@then("the closing line counts the 1 row of that node")
def _one_row(world: dict[str, Any]) -> None:
    line = world["line"]
    assert line.startswith((f"Sync check of {project.MISSING}: ", "Sync update of ")), line
    assert _rows_counted(line) == 1, line


@then("the closing line counts the project's 8 rows")
def _the_projects_rows(world: dict[str, Any]) -> None:
    assert _rows_counted(world["line"]) == len(project.REFS) + 1, world["line"]


@then("it states the reach sync-check read as the project's")
def _labelled(world: dict[str, Any]) -> None:
    line = world["line"]
    assert UNLABELLED not in line, line
    assert _reach(line, LABELLED) == world["reach"], line


@then("it states the reach sync-check read with no label")
def _unlabelled(world: dict[str, Any]) -> None:
    line = world["line"]
    assert LABELLED not in line, line
    assert _reach(line, UNLABELLED) == world["reach"], line
