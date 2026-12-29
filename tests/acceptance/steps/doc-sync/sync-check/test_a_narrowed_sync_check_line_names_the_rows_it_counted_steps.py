"""Steps for `doc-sync/sync-check/a_narrowed_sync_check_line_names_the_rows_it_counted.feature`.

BDL-083 S4, BDL-UX #412, ``beadloom-vb4b``. Every step runs ``sync-check`` through the CLI over
:mod:`tests.support.every_verdict_project`, whose eight rows hold one node per verdict. The
narrowed runs need a real git repository, because ``--staged`` asks git what a commit stages:
the project is committed with the moved node's document left out, and that document is staged.
The reach a narrowed line states is compared with the reach the whole-project run read over the
same project, so the scenario holds the words and the number.
"""

from __future__ import annotations

import json
import re
import subprocess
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
    "../../../doc-sync/sync-check/a_narrowed_sync_check_line_names_the_rows_it_counted.feature"
)

#: The clause the whole project's line states the reach under.
UNLABELLED = "; untracked check read: "

#: The clause a line that counts fewer rows than the project's states the same reach under.
LABELLED = "; untracked check read across the project: "

#: The whole-project line over the project outside git, as the tree at ``cc87fda5`` printed it
#: (measured before this bead), up to the instrument clause.
WHOLE_PROJECT_LINE = (
    "Sync check: 8 row(s): 2 ok, 1 stale, 1 missing, 1 unverified, 1 exempt, 1 incomplete, "
    "1 doc_changed; untracked check read: 6 file(s) under 7 source(s), 20 extension(s), "
    "depth unlimited"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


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


def _summary(root: Path, *args: str) -> dict[str, Any]:
    result = _cli(root, "sync-check", *args, "--json")
    assert result.exit_code in (0, 2), result.output
    summary: dict[str, Any] = json.loads(result.stdout)["summary"]
    return summary


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


def _read_the_whole_project(world: dict[str, Any]) -> None:
    root = world["root"]
    world["whole_line"] = _closing_line(_cli(root, "sync-check").output)
    world["whole_summary"] = _summary(root)


@given(
    "a project holding one node in each verdict, committed to git with the moved node's "
    "document staged"
)
def _the_staging_project(world: dict[str, Any]) -> None:
    root = project.build(world["workdir"] / "proj")
    staged = f"docs/{project.doc_path(project.STALE)}"
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n", encoding="utf-8")
    _git(root, "add", "--", ".gitignore", ".beadloom/_graph", "src", "docs", f":!{staged}")
    _git(root, "commit", "-q", "-m", "baseline")
    _git(root, "add", "--", staged)
    world["root"] = root
    _read_the_whole_project(world)


@given("a project holding one node in each verdict, outside git")
def _the_plain_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")
    _read_the_whole_project(world)


@when(parsers.parse("sync-check is run with {arguments} --json"))
def _run_json(world: dict[str, Any], arguments: str) -> None:
    world["summary"] = _summary(world["root"], *arguments.split())


@when(parsers.parse("sync-check is run with {arguments}"))
def _run(world: dict[str, Any], arguments: str) -> None:
    world["arguments"] = arguments.split()
    world["line"] = _closing_line(_cli(world["root"], "sync-check", *world["arguments"]).output)


@when("sync-check is run over the whole project")
def _run_whole(world: dict[str, Any]) -> None:
    world["arguments"] = []
    world["line"] = world["whole_line"]


def _rows_counted(line: str) -> int:
    match = re.search(r"(\d+) row\(s\): ", line)
    assert match, line
    return int(match.group(1))


@then(parsers.parse('the closing line is led by "{lead}" and counts {rows:d} row(s)'))
def _led_by(world: dict[str, Any], lead: str, rows: int) -> None:
    line = world["line"]
    assert line.startswith(f"{lead}: "), line
    assert _rows_counted(line) == rows, line


@then("it states the reach the whole-project run read as the project's")
def _labelled(world: dict[str, Any]) -> None:
    line = world["line"]
    assert UNLABELLED not in line, line
    assert _reach(line, LABELLED) == _reach(world["whole_line"], UNLABELLED), line


@then(parsers.parse("the summary's scope is {scope} and its total is {rows:d}"))
def _scoped_summary(world: dict[str, Any], scope: str, rows: int) -> None:
    summary = world["summary"]
    assert summary["scope"] == json.loads(scope), summary
    assert summary["total"] == rows, summary


@then("its untracked check and declared documents are the whole-project run's")
def _the_projects_numbers(world: dict[str, Any]) -> None:
    summary, whole = world["summary"], world["whole_summary"]
    assert summary["untracked_check"] == whole["untracked_check"], summary
    assert summary["declared_docs"] == whole["declared_docs"], summary
    assert summary["total"] < whole["total"], (summary, whole)


@then("the closing line reads the words it read before the narrowed lines were named")
def _byte_identical(world: dict[str, Any]) -> None:
    assert _without_instrument(world["line"]) == WHOLE_PROJECT_LINE, world["line"]


@then(parsers.parse("the JSON summary's scope is {scope}"))
def _json_scope(world: dict[str, Any], scope: str) -> None:
    summary = _summary(world["root"], *world["arguments"])
    assert summary["scope"] == json.loads(scope), summary
    assert summary["total"] == world["whole_summary"]["total"], summary
