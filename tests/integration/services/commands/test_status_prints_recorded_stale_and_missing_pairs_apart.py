"""``status`` prints stale pairs and missing pairs on two rows, each marked recorded.

BDL-083 S4, ``beadloom-r9t5`` (BDL-UX #362); the owner's ruling of 2026-10-20, decision
(a). The health row ``Stale docs`` printed a count of ``status IN ('stale', 'missing')``
beside a trend arrow the health snapshot took over ``status = 'stale'`` alone: one
indicator, two populations, and the arrow could move while the number did not. The row is
now two: ``Recorded stale pairs`` with the arrow, which is the same population, and
``Recorded missing pairs``. ``status --json`` carries ``stale_count`` (stale pairs, as the
MCP ``get_status`` tool already counts them) and ``missing_count`` — a declared change of
public output in a MAJOR release.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.status import gather_status
from beadloom.services.commands.status import _render_status, _status_json

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

#: Two stale pairs and one missing pair over one document; one fresh pair elsewhere.
PAIRS = (
    ("ledger", "src/ledger/core.py", "stale"),
    ("ledger", "src/ledger/journal.py", "stale"),
    ("ledger", "src/ledger/gone.py", "missing"),
    ("billing", "src/billing/invoice.py", "ok"),
)


@pytest.fixture()
def seeded(schema_db: sqlite3.Connection) -> sqlite3.Connection:
    schema_db.executemany(
        "INSERT INTO nodes (ref_id, kind, summary) VALUES (?, 'domain', 'x')",
        [("ledger",), ("billing",)],
    )
    schema_db.executemany(
        "INSERT INTO sync_state (ref_id, doc_path, code_path, code_hash_at_sync, "
        "doc_hash_at_sync, synced_at, status) VALUES (?, ?, ?, '', '', '', ?)",
        [(ref, f"{ref}.md", code, status) for ref, code, status in PAIRS],
    )
    schema_db.commit()
    return schema_db


def test_the_json_counts_stale_and_missing_pairs_apart(
    seeded: sqlite3.Connection, tmp_path: Path
) -> None:
    payload = _status_json(gather_status(seeded, tmp_path))
    assert (payload["stale_count"], payload["missing_count"]) == (2, 1)


def test_the_health_table_prints_two_rows_each_marked_recorded(
    seeded: sqlite3.Connection, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _render_status(gather_status(seeded, tmp_path))
    out = capsys.readouterr().out
    assert "Stale docs" not in out
    # The trend column is empty with no snapshot, so a row is its label and its number.
    rows = [" ".join(line.split()) for line in out.splitlines() if "Recorded" in line]
    assert rows == ["Recorded stale pairs 2", "Recorded missing pairs 1"], rows
