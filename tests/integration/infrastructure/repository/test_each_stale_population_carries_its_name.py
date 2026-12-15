"""Each population read from ``sync_state`` is printed under its own name (BDL-UX #362).

BDL-083 S4, ``beadloom-r9t5``; the owner's ruling of 2026-10-20 on the four populations
that were all called "stale docs". Rule A: four names, each produced in
``infrastructure/repository.py`` together with its number — ``N stale pair(s)``,
``N pair(s) not fresh (S stale, M missing)``, ``N node(s) with a stale pair``, and the
document count, which is reserved and printed nowhere yet. Rule B: a number read from
the index is the verdict the last ``sync-check`` recorded there, so it carries the word
``recorded``; a number ``check_sync`` has just computed does not.

The readers are asked over one seeded index: one node with two stale pairs and one
missing pair over a single document, and a second node with one fresh pair. Every
number differs from every other, so a reader that counted another population fails.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.infrastructure.repository import (
    StaleCount,
    UnfreshCount,
    count_stale_pairs,
    count_unfresh_pairs,
    stale_node_refs,
)

if TYPE_CHECKING:
    import sqlite3

#: (ref_id, doc_path, code_path, status): one node, two stale pairs and one missing
#: pair over one document; a second node whose one pair is fresh.
PAIRS = (
    ("ledger", "ledger.md", "src/ledger/core.py", "stale"),
    ("ledger", "ledger.md", "src/ledger/journal.py", "stale"),
    ("ledger", "ledger.md", "src/ledger/gone.py", "missing"),
    ("billing", "billing.md", "src/billing/invoice.py", "ok"),
)


@pytest.fixture()
def seeded(schema_db: sqlite3.Connection) -> sqlite3.Connection:
    schema_db.executemany(
        "INSERT INTO nodes (ref_id, kind, summary) VALUES (?, 'domain', '')",
        [("ledger",), ("billing",)],
    )
    schema_db.executemany(
        "INSERT INTO sync_state (ref_id, doc_path, code_path, code_hash_at_sync, "
        "doc_hash_at_sync, synced_at, status) VALUES (?, ?, ?, '', '', '', ?)",
        PAIRS,
    )
    schema_db.commit()
    return schema_db


class TestRuleAFourNames:
    def test_a_pair_count_is_named_stale_pairs(self) -> None:
        assert StaleCount.of_pairs(3, recorded=False).phrase == "3 stale pair(s)"

    def test_a_node_count_is_named_nodes_with_a_stale_pair(self) -> None:
        assert StaleCount.of_nodes(2, recorded=False).phrase == "2 node(s) with a stale pair"

    def test_pairs_not_fresh_print_their_split(self) -> None:
        tally = UnfreshCount(stale=2, missing=1, recorded=False)
        assert tally.count == 3
        assert tally.phrase == "3 pair(s) not fresh (2 stale, 1 missing)"

    def test_the_label_names_the_population_without_its_number(self) -> None:
        assert StaleCount.of_pairs(0, recorded=False).label == "stale pairs"
        assert StaleCount.of_nodes(0, recorded=False).label == "nodes with a stale pair"


class TestRuleBARecordedVerdictSaysSo:
    def test_a_recorded_pair_count_carries_the_word(self) -> None:
        assert StaleCount.of_pairs(3, recorded=True).phrase == "3 recorded stale pair(s)"
        assert StaleCount.of_pairs(3, recorded=True).label == "recorded stale pairs"

    def test_a_recorded_node_count_carries_the_word(self) -> None:
        phrase = StaleCount.of_nodes(2, recorded=True).phrase
        assert phrase == "2 node(s) with a recorded stale pair"

    def test_recorded_pairs_not_fresh_carry_the_word(self) -> None:
        tally = UnfreshCount(stale=2, missing=1, recorded=True)
        assert tally.phrase == "3 recorded pair(s) not fresh (2 stale, 1 missing)"
        assert (tally.stale_label, tally.missing_label) == (
            "recorded stale pairs",
            "recorded missing pairs",
        )

    def test_the_choice_is_made_at_the_call_site(self) -> None:
        """No default: a site building a count states whether it was recorded."""
        with pytest.raises(TypeError):
            StaleCount.of_pairs(1)  # type: ignore[call-arg]  # the missing keyword is the test


class TestTheReadersOfTheIndex:
    def test_the_pair_reader_counts_stale_rows_and_says_recorded(
        self, seeded: sqlite3.Connection
    ) -> None:
        tally = count_stale_pairs(seeded)
        assert (tally.count, tally.phrase) == (2, "2 recorded stale pair(s)")

    def test_the_not_fresh_reader_counts_stale_and_missing_apart(
        self, seeded: sqlite3.Connection
    ) -> None:
        tally = count_unfresh_pairs(seeded)
        assert (tally.stale, tally.missing, tally.recorded) == (2, 1, True)

    def test_the_node_reader_returns_the_one_node_with_a_stale_pair(
        self, seeded: sqlite3.Connection
    ) -> None:
        assert stale_node_refs(seeded) == ["ledger"]
