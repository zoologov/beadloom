"""Steps for the feature file named by the ``scenarios`` call below.

BDL-083 S4, BDL-UX #455, ``beadloom-gy2n``. Every step runs the command through the CLI over
:mod:`tests.support.docs_outside_docs_dir_project`, the project #449 measured: a judged node,
``steady``, and ``added``, whose ``docs:`` entries each scenario names. As the coordinator's two
projects were, it is committed to git and ``steady``'s document carries the sections a domain
document is held to, so ``steady``'s row reads ``ok`` and the rows are the ones measured. The
identity is read from the ``--json`` output alone: the documents the pair and unchecked rows
show, docs-relative, plus the entries ``declared_without_row`` names, against
``summary.declared_docs``.
"""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import docs_outside_docs_dir_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/sync-check/sync_check_names_every_declared_document_no_row_shows.feature"
)

#: The closing line's lead and the words that follow its row count.
CLOSING_LEAD = "Sync check: "

#: The heading of the report's section that names the entries.
REPORT_HEADING = "### Declared documents no row shows"

#: The report's closing sentence when it calls the documentation current.
UP_TO_DATE = "is up to date"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


#: ``steady``'s document with the sections a domain document is held to, as measured.
STEADY_DOC = (
    "# steady\n\nThe steady node, naming `steady.py`.\n\n## Source\n\n`src/steady/steady.py`\n\n"
    "## Dependencies\n\nNone.\n\n## Features\n\n- `steady.py`\n"
)


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


def _indexed(root: Path) -> None:
    """Commit the project as the coordinator's was, then index it."""
    (root / "docs" / f"{project.STEADY}.md").write_text(STEADY_DOC, encoding="utf-8")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n", encoding="utf-8")
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    _git(root, "add", "--", ".")
    _git(root, "commit", "-q", "-m", "baseline")
    result = _cli(root, "reindex", "--full")
    assert result.exit_code == 0, result.output


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "project"}


@given(
    "node added declaring ../NOTES.md and README.md with both files at the project root, indexed"
)
def _refused(world: dict[str, Any]) -> None:
    project.build(
        world["root"], [project.OUTSIDE, project.DOCS_RELATIVE], files=["NOTES.md", "README.md"]
    )
    _indexed(world["root"])


@given("node added declaring x.txt with docs/x.txt on disk, indexed")
def _not_a_document(world: dict[str, Any]) -> None:
    project.build(world["root"], ["x.txt"], files=["docs/x.txt"])
    _indexed(world["root"])


@given("node added declaring README.md with docs/README.md on disk, indexed")
def _every_document_rowed(world: dict[str, Any]) -> None:
    project.build(world["root"], [project.DOCS_RELATIVE], files=["docs/README.md"])
    _indexed(world["root"])


@when("the plain sync-check runs over the declared-entry project")
def _plain(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "sync-check")


@when("the JSON sync-check runs over the declared-entry project")
def _json(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "sync-check", "--json")
    world["data"] = json.loads(world["result"].stdout)


@when("the sync-check report runs over the declared-entry project")
def _report(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "sync-check", "--report")


@then(parsers.parse('a line reads "{line}"'))
def _a_line_reads(world: dict[str, Any], line: str) -> None:
    lines = str(world["result"].stdout).splitlines()
    assert lines.count(line) == 1, world["result"].stdout


@then(parsers.parse("the closing line counts {rows:d} row(s)"))
def _closing_counts(world: dict[str, Any], rows: int) -> None:
    closing = [
        ln for ln in str(world["result"].stdout).splitlines() if ln.startswith(CLOSING_LEAD)
    ]
    assert len(closing) == 1, world["result"].stdout
    assert closing[0].startswith(f"{CLOSING_LEAD}{rows} row(s): "), closing[0]


@then(parsers.parse("the declared-entry sync-check exits {code:d}"))
def _exits(world: dict[str, Any], code: int) -> None:
    assert world["result"].exit_code == code, world["result"].output


@then(parsers.parse("the summary reads declared_docs {declared:d} and refused_docs {refused:d}"))
def _summary(world: dict[str, Any], declared: int, refused: int) -> None:
    summary = world["data"]["summary"]
    assert (summary["declared_docs"], summary["refused_docs"]) == (declared, refused), summary


@then(parsers.parse('declared_without_row names {entry} of added with the reason "{why}"'))
def _named(world: dict[str, Any], entry: str, why: str) -> None:
    named = world["data"]["declared_without_row"]
    assert [(n["ref_id"], n["entry"], n["why"]) for n in named] == [(project.NODE, entry, why)]


@then("declared_without_row is empty")
def _none_named(world: dict[str, Any]) -> None:
    assert world["data"]["declared_without_row"] == [], world["data"]


@then("declared_docs is the documents the rows show plus the entries named")
def _identity(world: dict[str, Any]) -> None:
    data = world["data"]
    shown = {str(p["doc_path"]).removeprefix("docs/") for p in data["pairs"] if p["doc_path"]} | {
        str(u["doc_path"]) for u in data["unchecked"]
    }
    named = data["declared_without_row"]
    assert data["summary"]["declared_docs"] == len(shown) + len(named), (shown, named)


@then(parsers.parse('the report\'s section "{heading}" holds "{line}"'))
def _report_section(world: dict[str, Any], heading: str, line: str) -> None:
    lines = str(world["result"].stdout).splitlines()
    assert f"### {heading}" == REPORT_HEADING
    start = lines.index(REPORT_HEADING)
    fence = start + 2
    assert lines[fence].startswith("```"), lines[start:]
    end = lines.index(lines[fence].removesuffix("text"), fence + 1)
    assert [ln.strip() for ln in lines[fence + 1 : end]] == [line], lines[start:end]


@then("the report says no documentation is up to date")
def _not_up_to_date(world: dict[str, Any]) -> None:
    assert UP_TO_DATE not in str(world["result"].stdout), world["result"].stdout
