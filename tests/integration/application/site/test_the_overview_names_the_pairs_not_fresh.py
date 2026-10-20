"""The site's overview prints its not-fresh count under its name (BDL-UX #362).

BDL-083 S4, ``beadloom-r9t5``; the owner's ruling of 2026-10-20, decision (d). The health
line printed ``— coverage 50%, 3 stale`` over ``status IN ('stale', 'missing')``: a
number with no noun, and ``stale`` for a count that held a missing pair. The population is
kept, because a missing pair is not fresh, and it is printed under name 2 of Rule A with
its split, marked ``recorded`` because the number is the one the index holds.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.site.generate import _render_index
from beadloom.infrastructure.repository import get_all_nodes

if TYPE_CHECKING:
    import sqlite3


def test_the_health_line_names_recorded_pairs_not_fresh_with_the_split(
    schema_db: sqlite3.Connection,
) -> None:
    schema_db.execute("INSERT INTO nodes (ref_id, kind, summary) VALUES ('ledger', 'domain', 'x')")
    schema_db.executemany(
        "INSERT INTO sync_state (ref_id, doc_path, code_path, code_hash_at_sync, "
        "doc_hash_at_sync, synced_at, status) VALUES ('ledger', 'ledger.md', ?, '', '', '', ?)",
        [
            ("src/ledger/core.py", "stale"),
            ("src/ledger/journal.py", "stale"),
            ("src/ledger/gone.py", "missing"),
            ("src/ledger/__init__.py", "ok"),
        ],
    )
    schema_db.commit()
    page = _render_index(schema_db, get_all_nodes(schema_db))
    [health] = [line for line in page.splitlines() if "coverage" in line]
    assert health.endswith(", 3 recorded pair(s) not fresh (2 stale, 1 missing)"), health
