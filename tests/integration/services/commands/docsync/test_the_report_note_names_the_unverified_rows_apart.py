"""The report's note counts the rows the check read and names the unverified ones apart.

BDL-083 S4, BDL-UX #465 with #461's variant B, ``beadloom-x1dl``. The note said
``the other verdicts count the 1 row(s) the check judged`` over one row the table prints as
``[not verified] … (not checked: no baseline …)``, and ``7 judged`` over a population holding
that row among its eight. The owner's ruling of 2026-10-26: 'judged' covers every row the check
reached a verdict on — ``ok``, ``stale``, ``missing``, ``incomplete``, ``doc_changed`` — and an
``unverified`` and an ``exempt`` row are named apart, never counted as judged. The owner's ruling
of 2026-10-27 (question 6): the note says ``the N row(s) the check read`` over every population.
These tests hold the object's count over every mix of the three kinds of row, the words the note
shares with the row line, and the narrowing the scenarios reach through the CLI.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner

from beadloom.application.ref_attestation import CheckPopulation
from beadloom.services.cli import main
from beadloom.services.commands.docsync import ClosingSentence, _build_sync_report
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

#: The words the note opens with, before the rows it counts.
NOTE_LEAD = "`unchecked` counts the nodes that declare a document and contribute no pair; "

#: The words the note names an unverified row with: the row line's own marker.
UNVERIFIED_WORDS = "not verified"


def _row(status: str = "ok", ref_id: str = "widgets") -> dict[str, Any]:
    return {
        "status": status,
        "ref_id": ref_id,
        "doc_path": f"{ref_id}.md",
        "code_path": f"src/{ref_id}/{ref_id}.py",
        "reason": "no_baseline" if status == "unverified" else status,
    }


def _rows(statuses: tuple[str, ...]) -> list[dict[str, Any]]:
    return [_row(status, f"node{i}") for i, status in enumerate(statuses)]


def _note(report: str) -> str:
    notes = [line for line in report.splitlines() if line.startswith(NOTE_LEAD)]
    assert len(notes) == 1, report
    return notes[0].removeprefix(NOTE_LEAD)


@pytest.mark.parametrize(
    ("statuses", "counted"),
    [
        ((), "the 0 row(s) the check read"),
        (("ok",), "the 1 row(s) the check read"),
        (("ok", "stale", "missing", "incomplete", "doc_changed"), "the 5 row(s) the check read"),
        (("unverified",), "the 1 row(s) the check read: 0 judged, 1 not verified"),
        (("ok", "unverified"), "the 2 row(s) the check read: 1 judged, 1 not verified"),
        (
            ("unverified", "exempt"),
            "the 2 row(s) the check read: 0 judged, 1 not verified, 1 exempt by declaration",
        ),
        (
            ("ok", "stale", "unverified", "unverified", "exempt"),
            "the 5 row(s) the check read: 2 judged, 2 not verified, 1 exempt by declaration",
        ),
        (("ok", "exempt"), "the 2 row(s) the check read: 1 judged, 1 exempt by declaration"),
    ],
)
def test_the_object_counts_the_rows_read_and_names_the_unverified_and_exempt_ones_apart(
    statuses: tuple[str, ...], counted: str
) -> None:
    assert ClosingSentence.over(_rows(statuses)).counted == counted


def test_judged_counts_every_row_with_a_verdict_and_no_unverified_or_exempt_row() -> None:
    closing = ClosingSentence.over(
        _rows(("ok", "stale", "missing", "incomplete", "doc_changed", "unverified", "exempt"))
    )

    assert (closing.read, closing.judged, closing.unverified, closing.exempt) == (7, 5, 1, 1)


@pytest.mark.parametrize(
    "statuses", [("unverified",), ("ok", "unverified"), ("ok", "unverified", "exempt")]
)
def test_no_sentence_closes_a_report_over_an_unverified_row(statuses: tuple[str, ...]) -> None:
    closing = ClosingSentence.over(_rows(statuses))

    assert closing.text is None
    assert not closing.every_row_ok


@pytest.mark.parametrize(
    ("statuses", "population"),
    [
        (("unverified",), CheckPopulation(ref_id="unsure")),
        (("ok", "unverified", "exempt"), CheckPopulation()),
        (("stale", "unverified"), CheckPopulation(staged=True)),
        (("ok",), CheckPopulation()),
        ((), CheckPopulation(ref_id="NOPE")),
    ],
)
def test_the_note_counts_what_the_object_counts_and_never_says_judged_of_the_whole(
    statuses: tuple[str, ...], population: CheckPopulation
) -> None:
    rows = _rows(statuses)

    report = _build_sync_report(rows, population=population)

    assert _note(report) == f"the other verdicts count {ClosingSentence.over(rows).counted}."
    assert "the check judged" not in report


def test_the_note_names_an_unverified_row_in_the_row_lines_words() -> None:
    report = _build_sync_report([_row(), _row("unverified", "unsure")])

    assert f"[{UNVERIFIED_WORDS}] unsure:" in report
    assert f"1 {UNVERIFIED_WORDS}" in _note(report)


def test_a_report_narrowed_to_an_unverified_ref_counts_no_judged_row(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")

    result = CliRunner().invoke(
        main, ["sync-check", "--report", "--ref", project.UNVERIFIED, "--project", str(root)]
    )

    assert result.exit_code == 0, result.output
    assert _note(str(result.stdout)) == (
        "the other verdicts count the 1 row(s) the check read: 0 judged, 1 not verified."
    )
    assert "up to date" not in str(result.stdout)
