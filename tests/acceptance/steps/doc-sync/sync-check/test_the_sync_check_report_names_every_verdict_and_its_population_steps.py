"""Steps for the feature file named by the ``scenarios`` call below.

BDL-083 S4, BDL-UX #419, ``beadloom-qi3l``. Every step prints ``sync-check --report`` through
the CLI over :mod:`tests.support.every_verdict_project`, whose eight rows hold one node per
verdict. The narrowed runs need a real git repository, because ``--staged`` asks git what a
commit stages: the project is committed with the moved node's document left out, and that
document is staged. A row the report names is compared with the line ``sync-check`` prints for
it over the same project, so the scenario holds the words and not only the count.
"""

from __future__ import annotations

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
    "the_sync_check_report_names_every_verdict_and_its_population.feature"
)

#: Any up-to-date sentence the report can close with, whichever population it names: the
#: whole project's ``All documentation is up to date.``, or a narrowed report's, which names its
#: rows (BDL-UX #442), and either said of the judged rows beside the exempt rows the report
#: counts and did not judge (BDL-UX #450). The bare sentence alone no longer stands for every
#: form a 'does not say' must rule out.
ANY_UP_TO_DATE = re.compile(
    r"^All (judged )?documentation( of .+)? is up to date"
    r"(\.|; \d+ row\(s\) exempt by declaration, not judged\.)$",
    re.M,
)

#: Any sentence the report can close with: an up-to-date one, or one over rows it did not judge
#: — exempt rows alone, or no pair row at all (BDL-UX #450, #440).
ANY_CLOSING = re.compile(
    rf"{ANY_UP_TO_DATE.pattern}|^No pair (judged|read)( of .+)?; .*(not judged|nothing judged)\.$",
    re.M,
)

#: The heading of the whole-project report, as the tree at ``fd8a9b0b`` printed it (measured
#: before this bead).
WHOLE_PROJECT_HEADING = "## Beadloom Doc Sync Report"

#: The whole-project report's stale-pair section over this project, as the tree at
#: ``fd8a9b0b`` printed it (measured before this bead), from its heading to its remedy.
STALE_SECTION = (
    "### Stale Pairs\n"
    "\n"
    "| Node | Doc | Changed Code |\n"
    "|------|-----|-------------|\n"
    "| moved | `moved.md` | `src/moved/moved.py` |\n"
    "\n"
    "> Run `beadloom sync-update <ref_id>` to review and re-attest a pair stale on "
    "hash_changed, hash_changed_since_head, symbols_changed"
)

#: The marker ``sync-check`` opens each verdict's row with, for the verdicts the report names
#: under a section of their own (the row of the incomplete node is its ``[warn]`` row).
MARKERS = {
    "missing": "[missing]",
    "incomplete": "[warn]",
    "unverified": "[not verified]",
    "doc_changed": "[doc changed]",
}

_TABLE_ROW = re.compile(r"^\| (?P<verdict>[^|]+?) \| (?P<count>\d+) \|$")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


def _report(root: Path, *args: str) -> str:
    result = _cli(root, "sync-check", "--report", *args)
    assert result.exit_code in (0, 2), result.output
    return str(result.stdout)


def _status_table(report: str) -> list[tuple[str, int]]:
    """The status table's rows, in the order printed, below its header and separator."""
    lines = report.splitlines()
    start = lines.index("| Status | Count |") + 2
    rows: list[tuple[str, int]] = []
    for line in lines[start:]:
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


@given("a project holding one node in each verdict, kept outside git")
def _the_plain_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@when("the sync-check report is printed over the whole project")
def _print_whole(world: dict[str, Any]) -> None:
    world["report"] = _report(world["root"])


@when(parsers.parse("the sync-check report is printed with {arguments}"))
def _print_narrowed(world: dict[str, Any], arguments: str) -> None:
    world["report"] = _report(world["root"], *arguments.split())


@then("its status table counts, in this order:")
def _counts_in_order(world: dict[str, Any], datatable: list[list[str]]) -> None:
    expected = [(verdict, int(count)) for verdict, count in datatable[1:]]
    assert _status_table(world["report"]) == expected, world["report"]


@then("it does not say that all documentation is up to date")
def _not_up_to_date(world: dict[str, Any]) -> None:
    assert ANY_UP_TO_DATE.search(world["report"]) is None, world["report"]


@then(parsers.parse("its closing sentence is {sentence}"))
def _the_sentence(world: dict[str, Any], sentence: str) -> None:
    said = [match.group(0) for match in ANY_CLOSING.finditer(world["report"])]
    expected = [] if sentence == "none" else [sentence.strip('"')]
    assert said == expected, world["report"]


@then(
    "the report names each missing, incomplete, unverified and doc_changed row under its "
    "verdict, as sync-check prints the row"
)
def _named_in_sync_checks_words(world: dict[str, Any]) -> None:
    printed = _cli(world["root"], "sync-check").output.splitlines()
    for verdict, marker in MARKERS.items():
        ref_id = project.REFS[verdict]
        expected = [line for line in printed if line.startswith(f"  {marker} {ref_id}: ")]
        assert len(expected) == 1, (verdict, printed)
        assert _section_rows(world["report"], verdict) == expected, world["report"]


@then("the report names no ok or exempt row outside its status table")
def _ok_and_exempt_are_counted_only(world: dict[str, Any]) -> None:
    report = world["report"]
    for verdict in ("ok", "exempt"):
        assert f"### `{verdict}` rows" not in report, report
    assert "[ok]" not in report, report
    assert "[exempt]" not in report, report


@then("the report opens with the heading it opened with before the verdicts were counted")
def _whole_heading(world: dict[str, Any]) -> None:
    assert world["report"].splitlines()[0] == WHOLE_PROJECT_HEADING, world["report"]


@then("its stale-pair section reads as it read before the verdicts were counted")
def _stale_section_kept(world: dict[str, Any]) -> None:
    assert STALE_SECTION in world["report"], world["report"]


@then(parsers.parse('the report opens with the heading "{heading}"'))
def _narrowed_heading(world: dict[str, Any], heading: str) -> None:
    assert world["report"].splitlines()[0] == heading, world["report"]


@then(parsers.parse("its status table counts {count:d} {verdict} row(s) and no other row"))
def _one_verdict(world: dict[str, Any], count: int, verdict: str) -> None:
    table = _status_table(world["report"])
    assert dict(table)[verdict] == count, world["report"]
    assert all(n == 0 for v, n in table if v != verdict), world["report"]


@then("its status table counts the verdicts stale and ok and no other")
def _since_verdicts(world: dict[str, Any]) -> None:
    assert [verdict for verdict, _ in _status_table(world["report"])] == ["stale", "ok"], world[
        "report"
    ]
