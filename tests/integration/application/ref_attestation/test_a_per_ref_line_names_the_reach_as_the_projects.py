"""A closing line that counts one ref's rows says the untracked check's reach is the project's.

BDL-083 S4, BDL-UX #410, ``beadloom-3z7d``, the standing wording rule (#181, #187): a line
states the population it ran over. The untracked-file check reads every source of the project
in one run, whichever ref the line counts. Measured by the ``d5i5`` review on 71f2c0a7 over
:mod:`tests.support.every_verdict_project`: ``Sync check of gone: 1 row(s): ...; untracked
check read: 6 file(s) under 7 source(s), ...`` — one ref's row and the project's reach in one
sentence, the second unlabelled.

These tests hold the words of the two shared functions, :func:`population_line` and
:func:`closing_line`, which ``sync-update`` and the MCP ``mark_synced`` tool both call: a line
of one ref labels the reach, a line of the project's rows keeps the words it had.
"""

from __future__ import annotations

from typing import Any

import pytest

from beadloom.application.ref_attestation import closing_line, population_line
from beadloom.doc_sync.source_reach import UntrackedReach

#: The reach the every-verdict project's check reads.
REACH = UntrackedReach(files=6, sources=7, extensions=20)

#: Its sentence, as the closing line states it.
SENTENCE = "6 file(s) under 7 source(s), 20 extension(s), depth unlimited"

#: One ref's one missing row.
ROWS: list[dict[str, Any]] = [{"status": "missing", "ref_id": "gone"}]

#: The count of :data:`ROWS` by verdict, zero included.
COUNTS = "0 ok, 0 stale, 1 missing, 0 unverified, 0 exempt, 0 incomplete, 0 doc_changed"


def test_the_whole_projects_line_keeps_its_words() -> None:
    assert population_line(ROWS, REACH) == (
        f"Sync check: 1 row(s): {COUNTS}; untracked check read: {SENTENCE}"
    )


def test_a_line_of_one_ref_names_the_reach_as_the_projects() -> None:
    line = population_line(ROWS, REACH, lead="Sync check of gone", of_one_ref=True)

    assert line == (
        f"Sync check of gone: 1 row(s): {COUNTS}; "
        f"untracked check read across the project: {SENTENCE}"
    )


@pytest.mark.parametrize("of_one_ref", [True, False])
def test_a_line_with_no_reach_states_no_reach_clause(of_one_ref: bool) -> None:
    line = population_line(ROWS, None, lead="Sync check of gone", of_one_ref=of_one_ref)

    assert line == f"Sync check of gone: 1 row(s): {COUNTS}"


def test_the_closing_line_of_one_ref_names_the_reach_as_the_projects() -> None:
    line = closing_line(
        "gone", attested=0, named=1, unclaimed=0, rows=ROWS, reach=REACH, of_one_ref=True
    )

    assert line == (
        "Sync update of gone: 0 pair(s) attested, 1 row(s) named and left, 0 attestable "
        f"pair(s) left unclaimed; after the run: 1 row(s): {COUNTS}; "
        f"untracked check read across the project: {SENTENCE}"
    )


def test_the_closing_line_of_the_projects_rows_keeps_its_words() -> None:
    line = closing_line(
        "6 ref(s)", attested=0, named=1, unclaimed=0, rows=ROWS, reach=REACH, of_one_ref=False
    )

    assert line.endswith(f"; after the run: 1 row(s): {COUNTS}; untracked check read: {SENTENCE}")
