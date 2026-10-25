"""A narrowed ``sync-check --report`` says up to date of its own rows, in their own words.

BDL-083 S4, BDL-UX #442, ``beadloom-i72n``. The narrowed report closed with the whole
project's ``All documentation is up to date.`` over one ref's rows, and withheld it over the
project's reference rows. These tests hold what the scenarios do not reach: the project's
unchecked node and drifted reference document beside a narrowed population, the
whole-project sentence over the same rows, the report's blank lines (the review's Nitpick 4),
and a guard on the whole-project report over the reference-bearing project, byte for byte.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner

from beadloom.application.ref_attestation import CheckPopulation
from beadloom.services.cli import main
from beadloom.services.commands.docsync import _build_sync_report
from tests.support import every_verdict_project, reference_document_project

if TYPE_CHECKING:
    from pathlib import Path

#: The sentence the whole-project report closes with when it finds nothing to attend to.
UP_TO_DATE = "All documentation is up to date."

#: A node of the project's that declares a document and contributes no pair.
UNCHECKED = {
    "ref_id": "lonely",
    "doc_path": "lonely.md",
    "reason": "no_indexed_code",
    "details": "src/lonely",
}

#: The project's reference document whose watched surface moved.
DRIFTED = {
    "status": "surface_drift",
    "doc_path": "docs/overview.md",
    "watches": "graph",
    "reason": "surface_drift",
    "severity": "warning",
}

#: The whole-project report over the reference-bearing project, as the tree at ``cd214c6d``
#: printed it (measured before this bead), up to the instrument line.
REFERENCE_PROJECT_REPORT = (
    "## Beadloom Doc Sync Report\n"
    "\n"
    "| Status | Count |\n"
    "|--------|-------|\n"
    "| missing | 0 |\n"
    "| stale | 0 |\n"
    "| incomplete | 0 |\n"
    "| unchecked | 0 |\n"
    "| unverified | 0 |\n"
    "| doc_changed | 0 |\n"
    "| exempt | 0 |\n"
    "| ok | 1 |\n"
    "\n"
    "`unchecked` counts the nodes that declare a document and contribute no pair; "
    "the other verdicts count the 1 row(s) the check judged.\n"
    "\n"
    "The project's 2 reference document(s), each compared with the surface it watches:\n"
    "\n"
    "| Reference status | Count |\n"
    "|------------------|-------|\n"
    "| surface_drift | 1 |\n"
    "| ok | 1 |\n"
    "\n"
    "### `surface_drift` rows\n"
    "\n"
    "```text\n"
    "  [warn] docs/overview.md (surface drift: watches=graph; run "
    "`beadloom sync-update docs/overview.md`)\n"
    "```\n"
    "\n"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _row(status: str = "ok", ref_id: str = "widgets") -> dict[str, Any]:
    return {
        "status": status,
        "ref_id": ref_id,
        "doc_path": f"{ref_id}.md",
        "code_path": f"src/{ref_id}/{ref_id}.py",
        "reason": "ok" if status == "ok" else "hash_changed",
        "details": "",
    }


@pytest.mark.parametrize(
    ("population", "sentence"),
    [
        (CheckPopulation(ref_id="widgets"), "All documentation of widgets is up to date."),
        (CheckPopulation(staged=True), "All documentation of the staged pairs is up to date."),
        (
            CheckPopulation(ref_id="widgets", staged=True),
            "All documentation of the staged pairs of widgets is up to date.",
        ),
    ],
)
def test_a_narrowed_sentence_is_judged_over_its_pairs_beside_the_projects_other_rows(
    population: CheckPopulation, sentence: str
) -> None:
    # The project's unchecked node and drifted reference document are not the narrowed rows,
    # so they do not decide a sentence about those rows.
    report = _build_sync_report(
        [_row()], unchecked=[UNCHECKED], references=[DRIFTED], population=population
    )

    assert report.splitlines()[-1] == sentence
    assert UP_TO_DATE not in report.splitlines()


@pytest.mark.parametrize("withheld_by", ["unchecked", "references"])
def test_the_whole_project_sentence_is_still_withheld_by_the_projects_other_rows(
    withheld_by: str,
) -> None:
    # A guard, green before this bead: the whole project's rows include its unchecked node and
    # its reference documents, and either keeps 'up to date' from being said.
    others: dict[str, Any] = {"unchecked": [UNCHECKED], "references": [DRIFTED]}

    report = _build_sync_report([_row()], **{withheld_by: others[withheld_by]})

    assert "is up to date." not in report


def test_a_narrowed_sentence_is_withheld_over_a_row_that_needs_attention() -> None:
    report = _build_sync_report(
        [_row(), _row("stale", ref_id="moved")], population=CheckPopulation(ref_id="widgets")
    )

    assert "is up to date." not in report


@pytest.mark.parametrize("arguments", [(), ("--ref", every_verdict_project.STALE)])
def test_no_two_blank_lines_stand_together_in_the_report(
    tmp_path: Path, arguments: tuple[str, ...]
) -> None:
    # The review's Nitpick 4: the re-attest remedy was followed by an empty line and the next
    # section's own, so two blank lines stood between it and the next heading or the end.
    root = every_verdict_project.build(tmp_path / "proj")

    result = _cli(root, "sync-check", "--report", *arguments)

    assert result.exit_code == 2, result.output
    report = result.stdout.rsplit("_Doc sync report", 1)[0]
    assert "\n\n\n" not in report, report


def test_the_whole_project_report_over_reference_documents_is_unchanged(tmp_path: Path) -> None:
    # A guard, green before this bead: the bead moves the narrowed sentence and nothing in the
    # whole-project report over a project whose reference document drifted.
    root = reference_document_project.build(tmp_path / "proj")

    result = _cli(root, "sync-check", "--report")

    assert result.exit_code == 0, result.output
    report, instrument = result.stdout.rsplit("_Doc sync report", 1)
    assert report == REFERENCE_PROJECT_REPORT
    assert instrument.startswith("; measured by beadloom "), instrument
