"""Steps for the feature file named by the ``scenarios`` call below.

BDL-083 S4, BDL-UX #425, ``beadloom-rrx9``. Every step prints ``sync-check --report`` through
the CLI over :mod:`tests.support.reference_document_project`: one ok pair and reference
documents, one of whose watched surface drifted. A reference row the report names is compared
with the line the plain ``sync-check`` prints for it over the same project, so the scenario
holds the words and not only the count.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import reference_document_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/sync-check/the_sync_check_report_carries_the_reference_documents.feature"
)

#: The sentence the whole-project report closes with when it finds nothing to attend to.
UP_TO_DATE = "All documentation is up to date."

#: Any up-to-date sentence the report can close with: the whole project's, or a narrowed
#: report's, which names its rows (BDL-UX #442), so a 'does not say' rules out both.
ANY_UP_TO_DATE = re.compile(
    r"^All (judged )?documentation( of .+)? is up to date"
    r"(\.|; \d+ row\(s\) exempt by declaration, not judged\.)$",
    re.M,
)

#: The line that names the reference rows' population, above their table.
REFERENCE_LEAD = (
    "The project's {count} reference document(s), each compared with the surface it watches:"
)

#: The header of the reference rows' table.
REFERENCE_HEADER = "| Reference status | Count |"

_TABLE_ROW = re.compile(r"^\| (?P<verdict>[^|]+?) \| (?P<count>\d+) \|$")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _reference_table(report: str, count: int) -> list[tuple[str, int]]:
    """The reference table's rows, below the line naming *count* of the project's documents."""
    lines = report.splitlines()
    lead = REFERENCE_LEAD.format(count=count)
    assert lead in lines, report
    header_at = lines.index(lead) + 2
    assert lines[header_at] == REFERENCE_HEADER, report
    rows: list[tuple[str, int]] = []
    for line in lines[header_at + 2 :]:
        match = _TABLE_ROW.match(line)
        if match is None:
            break
        rows.append((match.group("verdict"), int(match.group("count"))))
    return rows


def _section_rows(report: str, verdict: str) -> list[str]:
    """The lines inside the fenced block under the section of *verdict*."""
    lines = report.splitlines()
    heading = f"### `{verdict}` rows"
    assert heading in lines, report
    after = lines[lines.index(heading) + 1 :]
    fence_at = next(i for i, line in enumerate(after) if line.startswith("```"))
    fence = after[fence_at].removesuffix("text")
    body = after[fence_at + 1 :]
    return body[: body.index(fence)]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given(
    "a project with an ok pair, a reference document whose watched surface drifted and one "
    "whose surface did not"
)
def _the_drifted_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@given("a project with an ok pair and a reference document whose watched surface did not drift")
def _the_clean_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj", drifted=False)


@when("the sync-check report is printed over that project")
def _print_whole(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check", "--report")
    assert result.exit_code == 0, result.output
    world["report"] = str(result.stdout)


@when(parsers.parse("the sync-check report is printed with {arguments}"))
def _print_narrowed(world: dict[str, Any], arguments: str) -> None:
    result = _cli(world["root"], "sync-check", "--report", *arguments.split())
    assert result.exit_code == 0, result.output
    world["report"] = str(result.stdout)


@then(
    parsers.parse(
        "the report counts {count:d} of the project's reference documents, in this order:"
    )
)
def _counts_in_order(world: dict[str, Any], count: int, datatable: list[list[str]]) -> None:
    expected = [(verdict, int(n)) for verdict, n in datatable[1:]]
    assert _reference_table(world["report"], count) == expected, world["report"]


@then(
    "the report names the drifted reference document under surface_drift, as the plain "
    "sync-check prints its row"
)
def _named_in_sync_checks_words(world: dict[str, Any]) -> None:
    printed = _cli(world["root"], "sync-check").output.splitlines()
    expected = [line for line in printed if line.startswith(f"  [warn] {project.DRIFTED} (")]
    assert len(expected) == 1, printed
    assert _section_rows(world["report"], "surface_drift") == expected, world["report"]


@then("the report names no reference document whose surface did not drift")
def _clean_is_counted_only(world: dict[str, Any]) -> None:
    assert project.CLEAN not in world["report"], world["report"]


@then(parsers.parse("the report {says} that all documentation is up to date"))
def _up_to_date(world: dict[str, Any], says: str) -> None:
    report = world["report"]
    if says == "says":
        assert UP_TO_DATE in report.splitlines(), report
    else:
        assert says == "does not say", says
        assert ANY_UP_TO_DATE.search(report) is None, report


@then(parsers.parse('the report says "{sentence}"'))
def _says_sentence(world: dict[str, Any], sentence: str) -> None:
    said = [match.group(0) for match in ANY_UP_TO_DATE.finditer(world["report"])]
    assert said == [sentence], world["report"]
