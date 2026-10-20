"""``doctor`` says its sync verdict is the one the index holds (BDL-UX #362).

BDL-083 S4, ``beadloom-r9t5``. On one state of the monorepo fixture ``doctor`` printed
``[ok] No stale sync entries.`` while ``sync-check`` reported two stale pairs: ``doctor``
reads the status stored in ``sync_state``, which the last ``sync-check`` wrote and a full
reindex resets, and ``sync-check`` computes the reasons now. The owner's ruling of
2026-10-20 (Rule B): ``doctor`` does not run the computation; it names the difference. Each
line says ``recorded``, and the check ends with the sentence that the index holds the
verdict and ``beadloom sync-check`` computes the current one.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.doctor import Severity, _check_stale_sync
from beadloom.infrastructure.db import create_schema, open_db

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

#: The sentence that names the difference between the two surfaces.
COMPUTES = "`beadloom sync-check` computes the current verdict"


@pytest.fixture()
def conn(tmp_path: Path) -> sqlite3.Connection:
    c = open_db(tmp_path / "test.db")
    create_schema(c)
    c.execute("INSERT INTO nodes (ref_id, kind, summary) VALUES ('ledger', 'domain', '')")
    c.commit()
    return c


def _pair(conn: sqlite3.Connection, code_path: str, status: str) -> None:
    conn.execute(
        "INSERT INTO sync_state (ref_id, doc_path, code_path, code_hash_at_sync, "
        "doc_hash_at_sync, synced_at, status) VALUES ('ledger', 'ledger.md', ?, '', '', '', ?)",
        (code_path, status),
    )
    conn.commit()


def test_the_clean_line_says_recorded_and_names_the_command_that_computes(
    conn: sqlite3.Connection,
) -> None:
    _pair(conn, "src/ledger/core.py", "ok")
    [check] = _check_stale_sync(conn)
    assert check.severity is Severity.OK
    assert check.description == (f"No pair is recorded stale or missing in the index; {COMPUTES}.")


def test_each_pair_line_says_recorded_with_its_status(conn: sqlite3.Connection) -> None:
    _pair(conn, "src/ledger/core.py", "stale")
    _pair(conn, "src/ledger/gone.py", "missing")
    warnings = [c for c in _check_stale_sync(conn) if c.severity is Severity.WARNING]
    assert sorted(c.description for c in warnings) == [
        "Pair recorded missing for 'ledger': doc=ledger.md, code=src/ledger/gone.py",
        "Pair recorded stale for 'ledger': doc=ledger.md, code=src/ledger/core.py",
    ]


def test_the_pair_lines_end_with_the_sentence_that_names_the_difference(
    conn: sqlite3.Connection,
) -> None:
    _pair(conn, "src/ledger/core.py", "stale")
    checks = _check_stale_sync(conn)
    assert checks[-1].severity is Severity.INFO
    assert checks[-1].description == (f"These are the verdicts the index holds; {COMPUTES}.")
    assert "No stale sync entries" not in " ".join(c.description for c in checks)
