"""Steps for the feature file named by the ``scenarios`` call below.

BDL-083 S4, BDL-UX #445, ``beadloom-f4ij``. Every step prints ``sync-check --report`` through
the CLI over :mod:`tests.support.reference_document_project` built with its declared reference
document: the ok node's own document watches the graph, and the graph moved after it was
baselined. ``--staged`` asks git what a commit stages, so the project is committed with that
document left out and the document is then staged: the staged pairs are the ok node's one pair.
"""

from __future__ import annotations

import re
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import reference_document_project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/sync-check/"
    "a_narrowed_sync_check_report_counts_the_reference_documents_of_its_own_rows.feature"
)

#: The words the report's instrument line opens with, the last line ``--report`` prints.
INSTRUMENT_LEAD = "_Doc sync report; measured by beadloom "

#: Every form of the up-to-date sentence: the project's and each narrowed population's.
ANY_UP_TO_DATE = re.compile(
    r"^All (judged )?documentation( of .+)? is up to date"
    r"(\.|; \d+ row\(s\) exempt by declaration, not judged\.)$",
)

#: The header of the project's reference table.
REFERENCE_TABLE_HEADER = "| Reference status | Count |"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given(
    "a project whose ok node's own document watches the graph, committed to git with that "
    "document staged, after the graph moved"
)
def _the_project(world: dict[str, Any]) -> None:
    root = reference_document_project.build(world["workdir"] / "proj", declared_reference=True)
    staged = reference_document_project.DECLARED
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n", encoding="utf-8")
    _git(root, "add", "--", ".gitignore", ".beadloom/_graph", "src", "docs", f":!{staged}")
    _git(root, "commit", "-q", "-m", "baseline")
    _git(root, "add", "--", staged)
    world["root"] = root


@given("the ok node's own document is baselined against the surface it watches")
def _baselined(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-update", reference_document_project.DECLARED, "--yes")
    assert result.exit_code == 0, result.output


@when(parsers.parse("the narrowed sync-check report is printed with {arguments}"))
def _print_narrowed(world: dict[str, Any], arguments: str) -> None:
    world["result"] = _cli(world["root"], "sync-check", "--report", *arguments.split())


@then("the report exits 0 and no line of it says that any documentation is up to date")
def _no_sentence(world: dict[str, Any]) -> None:
    result = world["result"]
    assert result.exit_code == 0, result.output
    said = [line for line in str(result.stdout).splitlines() if ANY_UP_TO_DATE.match(line)]
    assert said == [], result.stdout


@then(parsers.parse('the report exits 0 and its last line before the instrument is "{sentence}"'))
def _closes_with(world: dict[str, Any], sentence: str) -> None:
    result = world["result"]
    assert result.exit_code == 0, result.output
    lines = [line for line in str(result.stdout).splitlines() if line]
    assert lines[-1].startswith(INSTRUMENT_LEAD), result.stdout
    assert lines[-2] == sentence, result.stdout


@then(parsers.parse('the line after the project\'s reference table is "{line}"'))
def _line_after_the_table(world: dict[str, Any], line: str) -> None:
    lines = str(world["result"].stdout).splitlines()
    header = lines.index(REFERENCE_TABLE_HEADER)
    end = lines.index("", header)
    assert lines[header - 2].startswith("The project's "), world["result"].stdout
    assert lines[end : end + 2] == ["", line], world["result"].stdout


@then(parsers.parse("the report names {doc_path} under surface_drift"))
def _drift_named(world: dict[str, Any], doc_path: str) -> None:
    lines = str(world["result"].stdout).splitlines()
    heading = lines.index("### `surface_drift` rows")
    fence = lines.index("```", heading + 3)
    named = [
        text for text in lines[heading + 3 : fence] if text.startswith(f"  [warn] {doc_path} ")
    ]
    assert len(named) == 1, world["result"].stdout
