"""The report's closing sentence says 'up to date' only of the rows the check judged.

BDL-083 S4, BDL-UX #450 with #440 folded in, ``beadloom-tek4``, the owner's ruling of
2026-10-25: an exempt row is a row the check did not judge, so it never earns 'up to date'; the
report names the exempt rows it did not judge, says so over exempt rows alone, and says that no
pair was read over none. One object decides the sentence, and ``sync-update`` asks the same
object whether every row of a ref reads ok. These tests hold what the scenarios do not reach:
the decision over rows that need attention, the reference rows and the unchecked nodes beside
each new form, and the object ``sync-update`` reads.
"""

from __future__ import annotations

from typing import Any

import pytest

from beadloom.application.ref_attestation import CheckPopulation
from beadloom.services.commands.docsync import ClosingSentence, _build_sync_report

#: A node of the project's that declares a document and contributes no pair.
UNCHECKED = {
    "ref_id": "lonely",
    "doc_path": "lonely.md",
    "reason": "no_indexed_code",
    "details": "src/lonely",
}


def _row(status: str = "ok", ref_id: str = "widgets") -> dict[str, Any]:
    return {
        "status": status,
        "ref_id": ref_id,
        "doc_path": f"{ref_id}.md",
        "code_path": f"src/{ref_id}/{ref_id}.py",
        "reason": "code_missing" if status == "missing" else status,
    }


def _reference(status: str) -> dict[str, Any]:
    return {
        "status": status,
        "doc_path": "docs/overview.md",
        "watches": "graph",
        "reason": status,
        "severity": "warning",
    }


@pytest.mark.parametrize(
    ("rows", "population", "sentence"),
    [
        ([_row()], CheckPopulation(), "All documentation is up to date."),
        (
            [_row(), _row("exempt", "excused")],
            CheckPopulation(),
            "All judged documentation is up to date; 1 row(s) exempt by declaration, not judged.",
        ),
        (
            [_row(), _row("exempt", "excused"), _row("exempt", "spared")],
            CheckPopulation(staged=True),
            "All judged documentation of the staged pairs is up to date; 2 row(s) exempt by "
            "declaration, not judged.",
        ),
        (
            [_row("exempt", "excused")],
            CheckPopulation(ref_id="excused"),
            "No pair judged of excused; 1 row(s) exempt by declaration, not judged.",
        ),
        (
            [_row("exempt", "excused")],
            CheckPopulation(),
            "No pair judged; 1 row(s) exempt by declaration, not judged.",
        ),
        ([], CheckPopulation(ref_id="gone"), "No pair read of gone; nothing judged."),
        ([], CheckPopulation(staged=True), "No pair read of the staged pairs; nothing judged."),
        ([], CheckPopulation(), "No pair read; nothing judged."),
    ],
)
def test_the_report_closes_with_the_sentence_its_rows_earn(
    rows: list[dict[str, Any]], population: CheckPopulation, sentence: str
) -> None:
    report = _build_sync_report(rows, population=population)

    assert report.splitlines()[-1] == sentence
    assert report.splitlines()[-2] == ""


@pytest.mark.parametrize(
    "rows",
    [
        [_row(), _row("exempt", "excused"), _row("stale", "moved")],
        [_row("exempt", "excused"), _row("missing", "gone")],
    ],
)
def test_a_row_that_needs_attention_withholds_every_closing_sentence(
    rows: list[dict[str, Any]],
) -> None:
    report = _build_sync_report(rows)

    assert "up to date" not in report
    assert "not judged." not in report


def test_the_projects_unchecked_node_withholds_the_whole_project_sentence_over_exempt_rows() -> (
    None
):
    # The whole project's sentence speaks of every node it holds, as it did before this bead.
    report = _build_sync_report([_row(), _row("exempt", "excused")], unchecked=[UNCHECKED])

    assert "up to date" not in report
    assert "not judged." not in report


def test_a_drifted_reference_row_withholds_the_judged_sentence() -> None:
    report = _build_sync_report(
        [_row(), _row("exempt", "excused")], references=[_reference("surface_drift")]
    )

    assert "up to date" not in report


def test_a_report_over_reference_rows_and_no_pair_does_not_say_nothing_was_judged() -> None:
    # A reference row is a verdict the check reached, so 'nothing judged' would be false there.
    report = _build_sync_report([], references=[_reference("ok")])

    assert "nothing judged" not in report
    assert "up to date" not in report


def test_a_zero_row_report_says_no_pair_was_read_beside_its_unchecked_node() -> None:
    report = _build_sync_report(
        [], unchecked=[UNCHECKED], population=CheckPopulation(ref_id="lonely")
    )

    assert report.splitlines()[-1] == "No pair read of lonely; nothing judged."


@pytest.mark.parametrize(
    ("statuses", "references", "every_row_ok"),
    [
        (["ok"], [], True),
        (["ok", "ok"], ["ok"], True),
        (["ok", "exempt"], [], False),
        (["exempt"], [], False),
        (["ok"], ["surface_drift"], False),
        (["ok", "stale"], [], False),
        ([], [], False),
    ],
)
def test_sync_update_reads_every_row_ok_from_the_same_object(
    statuses: list[str], references: list[str], every_row_ok: bool
) -> None:
    # The #395 rule for sync-update's 'All docs for <ref> are up to date.': every row ok, an
    # exempt row included among the rows that withhold it.
    closing = ClosingSentence.over(
        [_row(status, f"ref{i}") for i, status in enumerate(statuses)],
        references=[_reference(status) for status in references],
        population=CheckPopulation(ref_id="widgets"),
    )

    assert closing.every_row_ok is every_row_ok
