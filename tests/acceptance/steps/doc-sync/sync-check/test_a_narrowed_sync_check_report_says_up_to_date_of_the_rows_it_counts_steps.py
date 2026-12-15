"""Steps for the feature file named by the ``scenarios`` call below.

BDL-083 S4, BDL-UX #442, ``beadloom-i72n``. Every step prints ``sync-check --report`` through
the CLI. The narrowed runs over :mod:`tests.support.every_verdict_project` need a real git
repository, because ``--staged`` asks git what a commit stages: the project is committed with
the steady node's document left out, and that document is staged, so the staged pairs are one
ok pair while the project holds a missing and a stale one. The reference-bearing runs read
:mod:`tests.support.reference_document_project`, whose one pair is ok and one of whose
reference documents drifted.
"""

from __future__ import annotations

import subprocess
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
    "a_narrowed_sync_check_report_says_up_to_date_of_the_rows_it_counts.feature"
)

#: The words the report's instrument line opens with, the last line ``--report`` prints.
INSTRUMENT_LEAD = "_Doc sync report; measured by beadloom "


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given(
    "a project holding one node in each verdict, committed to git with the steady node's "
    "document staged"
)
def _the_staging_project(world: dict[str, Any]) -> None:
    root = every_verdict_project.build(world["workdir"] / "proj")
    staged = f"docs/{every_verdict_project.doc_path(every_verdict_project.OK)}"
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n", encoding="utf-8")
    _git(root, "add", "--", ".gitignore", ".beadloom/_graph", "src", "docs", f":!{staged}")
    _git(root, "commit", "-q", "-m", "baseline")
    _git(root, "add", "--", staged)
    world["root"] = root


@given(
    "a project with an ok pair, a reference document whose watched surface drifted and one "
    "whose surface did not"
)
def _the_drifted_project(world: dict[str, Any]) -> None:
    world["root"] = reference_document_project.build(world["workdir"] / "proj")


@when(parsers.parse("the sync-check report is printed with {arguments}"))
def _print_narrowed(world: dict[str, Any], arguments: str) -> None:
    world["result"] = _cli(world["root"], "sync-check", "--report", *arguments.split())


@then(parsers.parse('the report exits 0 and its last line before the instrument is "{sentence}"'))
def _closes_with(world: dict[str, Any], sentence: str) -> None:
    result = world["result"]
    assert result.exit_code == 0, result.output
    lines = [line for line in str(result.stdout).splitlines() if line]
    assert lines[-1].startswith(INSTRUMENT_LEAD), result.stdout
    assert lines[-2] == sentence, result.stdout


@then(parsers.parse('no line of the report says the bare sentence "{sentence}"'))
def _no_bare_sentence(world: dict[str, Any], sentence: str) -> None:
    assert sentence not in str(world["result"].stdout).splitlines(), world["result"].stdout


@then("the plain sync-check over the whole project still exits 2")
def _the_project_is_red(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check")
    assert result.exit_code == 2, result.output


@then("the report names the drifted reference document under surface_drift")
def _drift_named(world: dict[str, Any]) -> None:
    lines = str(world["result"].stdout).splitlines()
    heading = lines.index("### `surface_drift` rows")
    assert lines[heading + 3].startswith(
        f"  [warn] {reference_document_project.DRIFTED} (surface drift: "
    ), world["result"].stdout
