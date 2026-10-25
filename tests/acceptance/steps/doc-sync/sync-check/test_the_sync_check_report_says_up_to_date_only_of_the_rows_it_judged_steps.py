"""Steps for the feature file named by the ``scenarios`` call below.

BDL-083 S4, BDL-UX #450 with #440 folded in, ``beadloom-tek4``. Every step runs the command
through the CLI over :mod:`tests.support.every_verdict_project`: the whole fixture, whose
``excused`` node holds the one exempt row, or the fixture built with an ok node and an exempt
node alone. The staged runs need a real git repository, because ``--staged`` asks git what a
commit stages. The zero-row ``--ref gone`` is read after a reindex, which retires the pair of a
code file the tree no longer holds, so the node declares a document and contributes no pair.
"""

from __future__ import annotations

import json
import re
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.reindex import reindex
from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/sync-check/"
    "the_sync_check_report_says_up_to_date_only_of_the_rows_it_judged.feature"
)

#: The words the report's instrument line opens with, the last line ``--report`` prints.
INSTRUMENT_LEAD = "_Doc sync report; measured by beadloom "

#: Any form of the report's up-to-date sentence: every row judged and ok, or the judged rows
#: ok beside the exempt rows the report counts and did not judge.
ANY_UP_TO_DATE = re.compile(r"^All (judged )?documentation( of .+)? is up to date[.;]", re.M)

#: Any form of the report's closing sentence over rows it did not judge.
ANY_NOT_JUDGED = re.compile(r"^No pair (judged|read)\b.*(not judged|nothing judged)\.$", re.M)

#: The sentence ``sync-update <ref>`` prints when every row of the ref reads ok.
ANY_DOCS_UP_TO_DATE = re.compile(r"^All docs for .+ are up to date\.$", re.M)

_OK_AND_EXEMPT = ("ok", "exempt")


def _cli(root: Path, *args: str, stdin: str | None = None) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)], input=stdin)


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


def _commit(root: Path, *left_out: str) -> None:
    """Commit the project to a fresh repository, leaving *left_out* out of the commit."""
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n", encoding="utf-8")
    excluded = [f":!{path}" for path in left_out]
    _git(root, "add", "--", ".gitignore", ".beadloom/_graph", "src", "docs", *excluded)
    _git(root, "commit", "-q", "-m", "baseline")


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a project holding one node in each verdict, kept outside git for the judged-rows rule")
def _the_every_verdict_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@given("a project holding one node in each verdict, reindexed after the gone node's code went")
def _the_reindexed_project(world: dict[str, Any]) -> None:
    root = project.build(world["workdir"] / "proj")
    reindex(root)
    world["root"] = root


@given("a project holding one ok node and one exempt node, kept outside git")
def _the_ok_and_exempt_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj", _OK_AND_EXEMPT)


@given(
    "a project holding one ok node and one exempt node, committed to git with both documents "
    "staged"
)
def _the_staged_project(world: dict[str, Any]) -> None:
    root = project.build(world["workdir"] / "proj", _OK_AND_EXEMPT)
    staged = [f"docs/{project.doc_path(ref_id)}" for ref_id in (project.OK, project.EXEMPT)]
    _commit(root, *staged)
    _git(root, "add", "--", *staged)
    world["root"] = root


@given("a project holding one ok node and one exempt node, committed to git with nothing staged")
def _the_unstaged_project(world: dict[str, Any]) -> None:
    root = project.build(world["workdir"] / "proj", _OK_AND_EXEMPT)
    _commit(root)
    world["root"] = root


@when("the judged-rows report is printed over the whole project")
def _print_whole(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "sync-check", "--report")


@when(parsers.parse("the judged-rows report is printed with {arguments}"))
def _print_narrowed(world: dict[str, Any], arguments: str) -> None:
    world["result"] = _cli(world["root"], "sync-check", "--report", *arguments.split())


@when("sync-update is run over excused with no answer to give")
def _sync_update(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "sync-update", project.EXEMPT, stdin="")


@when(parsers.parse("the plain, porcelain and JSON sync-check are run with {arguments}"))
def _every_other_form(world: dict[str, Any], arguments: str) -> None:
    world["results"] = [
        _cli(world["root"], "sync-check", *flags, *arguments.split())
        for flags in ((), ("--porcelain",), ("--json",))
    ]


@then(parsers.parse('the report exits 0 and closes with "{sentence}"'))
def _closes_with(world: dict[str, Any], sentence: str) -> None:
    result = world["result"]
    assert result.exit_code == 0, result.output
    lines = [line for line in str(result.stdout).splitlines() if line]
    assert lines[-1].startswith(INSTRUMENT_LEAD), result.stdout
    assert lines[-2] == sentence, result.stdout


@then("no line of the report says that documentation is up to date")
def _not_up_to_date(world: dict[str, Any]) -> None:
    assert ANY_UP_TO_DATE.search(str(world["result"].stdout)) is None, world["result"].stdout


@then("it names the excused row as exempt by declaration")
def _named_exempt(world: dict[str, Any]) -> None:
    result = world["result"]
    assert result.exit_code == 0, result.output
    lines = str(result.stdout).splitlines()
    assert any(
        line.startswith(f"  {project.EXEMPT}: ") and "exempt from freshness by declaration" in line
        for line in lines
    ), result.stdout


@then("no line it prints says that the docs of excused are up to date")
def _docs_not_up_to_date(world: dict[str, Any]) -> None:
    assert ANY_DOCS_UP_TO_DATE.search(str(world["result"].stdout)) is None, world["result"].stdout


@then(
    "each exits 0 and no line of any says that documentation is up to date or that a pair was "
    "not judged or not read"
)
def _no_closing_sentence(world: dict[str, Any]) -> None:
    for result in world["results"]:
        assert result.exit_code == 0, result.output
        output = str(result.stdout)
        assert ANY_UP_TO_DATE.search(output) is None, output
        assert ANY_NOT_JUDGED.search(output) is None, output
    json.loads(world["results"][-1].stdout)
