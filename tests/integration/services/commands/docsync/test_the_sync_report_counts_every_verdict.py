"""The ``sync-check --report`` Markdown counts every verdict and says 'up to date' only when true.

BDL-083 S4, BDL-UX #419, ``beadloom-qi3l``, the #395 ruling applied to the report. The report's
status table counted ``ok``, ``stale`` and ``doc_changed`` and closed 'All documentation is up to
date.' whenever no row was stale, so a missing pair read as a green report. These tests hold the
cases the every-verdict scenarios do not reach: a report over no row, a node that contributes no
pair, a row whose words hold a code fence, the ``--since`` mode, and the one order the report and
the portal's badge share.
"""

from __future__ import annotations

from typing import Any

from beadloom.application.ref_attestation import CheckPopulation
from beadloom.services.commands.docsync import _build_sync_report

#: The sentence the report closes with when it finds nothing to attend to.
UP_TO_DATE = "All documentation is up to date."


def _row(status: str, ref_id: str = "widgets", **extra: str) -> dict[str, Any]:
    return {
        "status": status,
        "ref_id": ref_id,
        "doc_path": f"{ref_id}.md",
        "code_path": f"src/{ref_id}/{ref_id}.py",
        "reason": extra.pop("reason", status),
        **extra,
    }


def _table(report: str) -> list[str]:
    lines = report.splitlines()
    start = lines.index("| Status | Count |") + 2
    rows: list[str] = []
    for line in lines[start:]:
        if not line.startswith("| "):
            break
        rows.append(line)
    return rows


def test_a_report_over_no_row_counts_every_verdict_at_zero_and_does_not_say_up_to_date() -> None:
    # Zero rows judged is nothing measured: 'up to date' over it is a green verdict over nothing.
    report = _build_sync_report([])

    assert _table(report) == [
        "| missing | 0 |",
        "| stale | 0 |",
        "| incomplete | 0 |",
        "| unchecked | 0 |",
        "| unverified | 0 |",
        "| doc_changed | 0 |",
        "| exempt | 0 |",
        "| ok | 0 |",
    ]
    assert UP_TO_DATE not in report


def test_ok_and_exempt_rows_alone_are_up_to_date_of_the_judged_row_and_name_the_exempt_one() -> (
    None
):
    # BDL-UX #450, the owner's ruling of 2026-10-25: an exempt row is one the check did not
    # judge, so 'up to date' is said of the ok row and the exempt row is counted as not judged.
    report = _build_sync_report([_row("ok"), _row("exempt", ref_id="excused")])

    assert report.splitlines()[-1] == (
        "All judged documentation is up to date; 1 row(s) exempt by declaration, not judged."
    )


def test_a_node_that_contributes_no_pair_is_counted_named_and_withholds_up_to_date() -> None:
    unchecked = [
        {
            "ref_id": "lonely",
            "doc_path": "lonely.md",
            "reason": "no_indexed_code",
            "details": "src/lonely",
        }
    ]

    report = _build_sync_report([_row("ok")], unchecked=unchecked)

    assert "| unchecked | 1 |" in _table(report)
    lines = report.splitlines()
    heading = lines.index("### `unchecked` rows")
    block = lines[heading + 2 : heading + 5]
    assert block == [
        "```text",
        "  [warn] lonely: lonely.md (not checked: no indexed code under 'src/lonely')",
        "```",
    ]
    # The table counts two populations, and says which is which.
    assert (
        "`unchecked` counts the nodes that declare a document and contribute no pair; the "
        "other verdicts count the 1 row(s) the check judged."
    ) in lines
    assert UP_TO_DATE not in report


def test_a_row_whose_words_hold_a_code_fence_is_fenced_by_a_longer_one() -> None:
    details = "the document changed; see ```the fence``` inside it"

    report = _build_sync_report([_row("doc_changed", details=details)])

    lines = report.splitlines()
    opened = lines.index("### `doc_changed` rows") + 2
    assert lines[opened] == "````text"
    assert details in lines[opened + 1]
    assert lines[opened + 2] == "````"


def test_a_report_against_a_git_ref_counts_the_two_verdicts_that_mode_gives() -> None:
    report = _build_sync_report([_row("ok")], since_ref="HEAD")

    assert _table(report) == ["| stale | 0 |", "| ok | 1 |"]
    assert report.splitlines()[-1] == UP_TO_DATE


def test_the_heading_names_a_narrowed_population_after_the_reports_title() -> None:
    report = _build_sync_report([_row("ok")], population=CheckPopulation(ref_id="widgets"))

    assert report.splitlines()[0] == "## Beadloom Doc Sync Report of widgets"


def test_the_report_and_the_badge_read_one_order_of_the_verdicts() -> None:
    from beadloom.application.site import published_docs
    from beadloom.doc_sync import engine

    assert published_docs.VERDICTS_WORST_FIRST is engine.VERDICTS_WORST_FIRST
