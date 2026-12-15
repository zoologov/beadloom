"""The debt report counts stale PAIRS, as its SPEC weights them, and says recorded.

BDL-083 S4, ``beadloom-r9t5`` (BDL-UX #362); the owner's ruling of 2026-10-20, decision
(b). ``_count_stale`` was ``SELECT DISTINCT ref_id`` — one entry per NODE — under a
docstring that said ``sync_state entries`` and a SPEC that weights ``stale_doc`` "per
stale doc-code pair". Pairs win, by the SPEC: the count is ``count_stale_pairs``, the
nodes the report names among its top offenders stay ``stale_node_refs``, and the line
reads ``recorded stale pairs`` because the number is the one the index holds. A declared
change of public output: a node with several stale pairs now weighs one point per pair.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from beadloom.application.debt_report import (
    DebtData,
    _count_stale,
    compute_debt_score,
    format_debt_report,
)

if TYPE_CHECKING:
    import sqlite3

#: The colour codes the Rich report carries; the words are asserted without them.
_ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _seed(conn: sqlite3.Connection) -> None:
    conn.execute("INSERT INTO nodes (ref_id, kind, summary) VALUES ('ledger', 'domain', 'x')")
    conn.executemany(
        "INSERT INTO sync_state (ref_id, doc_path, code_path, code_hash_at_sync, "
        "doc_hash_at_sync, synced_at, status) VALUES ('ledger', 'ledger.md', ?, '', '', '', ?)",
        [
            ("src/ledger/core.py", "stale"),
            ("src/ledger/journal.py", "stale"),
            ("src/ledger/gone.py", "missing"),
        ],
    )
    conn.commit()


def test_the_count_is_of_pairs_and_the_offender_list_of_nodes(
    schema_db: sqlite3.Connection,
) -> None:
    _seed(schema_db)
    assert _count_stale(schema_db) == (2, ["ledger"])


def test_the_report_line_names_recorded_stale_pairs() -> None:
    data = DebtData(
        error_count=0,
        warning_count=0,
        undocumented_count=0,
        stale_count=2,
        untracked_count=0,
        oversized_count=0,
        high_fan_out_count=0,
        dormant_count=0,
        untested_count=0,
        node_issues={"ledger": ["stale_doc"]},
    )
    text = _ANSI.sub("", format_debt_report(compute_debt_score(data)))
    assert "recorded stale pairs: 2" in text, text
    assert "stale: 2" not in text.replace("recorded stale pairs: 2", ""), text
