"""The report's note under its status table counts the rows the check read.

BDL-083 S4, BDL-UX #461, ``beadloom-b4ql``, by the owner's ruling of 2026-10-25 that 'judged' is
said of the ok rows only: the note said ``the other verdicts count the N row(s) the check
judged`` over a population whose exempt rows the closing sentence two lines below names as not
judged. The note reads its count from :class:`ClosingSentence`, the object the sentence is decided
by, so the two say one thing in one vocabulary. Where no row is exempt the note said its #442
words until the owner's ruling of 2026-10-27 (question 6, landed by ``beadloom-x1dl``): the
note counts the rows the check read over every population. What 'judged' covers was ruled on
2026-10-26 (BDL-UX #465): every row the check reached a verdict on, so an unverified row is
named apart as well.
These tests hold what the scenarios do not reach: the rows that need attention beside exempt
ones, the shape of the object's count, and the words the note and the sentence share.
"""

from __future__ import annotations

from typing import Any

import pytest

from beadloom.application.ref_attestation import CheckPopulation
from beadloom.services.commands.docsync import ClosingSentence, _build_sync_report

#: The words the note opens with, before the rows it counts.
NOTE_LEAD = "`unchecked` counts the nodes that declare a document and contribute no pair; "

#: The words the note and the closing sentences name an exempt row with.
EXEMPT_WORDS = "exempt by declaration"


def _row(status: str = "ok", ref_id: str = "widgets") -> dict[str, Any]:
    return {
        "status": status,
        "ref_id": ref_id,
        "doc_path": f"{ref_id}.md",
        "code_path": f"src/{ref_id}/{ref_id}.py",
        "reason": "code_missing" if status == "missing" else status,
    }


def _note(report: str) -> str:
    notes = [line for line in report.splitlines() if line.startswith(NOTE_LEAD)]
    assert len(notes) == 1, report
    return notes[0].removeprefix(NOTE_LEAD)


@pytest.mark.parametrize(
    ("statuses", "counted"),
    [
        ((), "the 0 row(s) the check read"),
        (("ok",), "the 1 row(s) the check read"),
        (("ok", "stale", "missing"), "the 3 row(s) the check read"),
        (("ok", "exempt"), "the 2 row(s) the check read: 1 judged, 1 exempt by declaration"),
        (("exempt",), "the 1 row(s) the check read: 0 judged, 1 exempt by declaration"),
        (
            ("stale", "exempt", "exempt", "ok"),
            "the 4 row(s) the check read: 2 judged, 2 exempt by declaration",
        ),
    ],
)
def test_the_object_counts_the_rows_read_and_names_the_exempt_ones_apart(
    statuses: tuple[str, ...], counted: str
) -> None:
    rows = [_row(status, f"node{i}") for i, status in enumerate(statuses)]

    assert ClosingSentence.over(rows).counted == counted


@pytest.mark.parametrize(
    ("statuses", "population", "note"),
    [
        (
            ("ok", "exempt"),
            CheckPopulation(),
            "the other verdicts count the 2 row(s) the check read: 1 judged, 1 exempt by "
            "declaration.",
        ),
        (
            ("exempt",),
            CheckPopulation(ref_id="excused"),
            "the other verdicts count the 1 row(s) the check read: 0 judged, 1 exempt by "
            "declaration.",
        ),
        (
            ("stale", "exempt"),
            CheckPopulation(staged=True),
            "the other verdicts count the 2 row(s) the check read: 1 judged, 1 exempt by "
            "declaration.",
        ),
        (
            ("ok", "ok"),
            CheckPopulation(),
            "the other verdicts count the 2 row(s) the check read.",
        ),
        (
            (),
            CheckPopulation(ref_id="NOPE"),
            "the other verdicts count the 0 row(s) the check read.",
        ),
    ],
)
def test_the_note_counts_what_the_object_counts(
    statuses: tuple[str, ...], population: CheckPopulation, note: str
) -> None:
    rows = [_row(status, f"node{i}") for i, status in enumerate(statuses)]

    report = _build_sync_report(rows, population=population)

    assert _note(report) == note
    assert _note(report) == f"the other verdicts count {ClosingSentence.over(rows).counted}."


def test_the_note_and_the_sentence_name_the_exempt_rows_in_one_vocabulary() -> None:
    report = _build_sync_report([_row(), _row("exempt", "excused")])
    closing = [line for line in report.splitlines() if line][-1]

    assert EXEMPT_WORDS in _note(report)
    assert f"1 row(s) {EXEMPT_WORDS}, not judged." in closing
    assert "1 judged" in _note(report)


def test_the_note_calls_no_exempt_row_judged_where_rows_need_attention() -> None:
    report = _build_sync_report([_row("missing", "gone"), _row("exempt", "excused")])

    assert _note(report) == (
        "the other verdicts count the 2 row(s) the check read: 1 judged, 1 exempt by declaration."
    )
    assert "the check judged" not in report
