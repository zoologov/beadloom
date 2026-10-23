"""Doctor's two sync-state checks read a locked index as a check not run, never as OK.

S4R re-run Minor 2 (``beadloom-law7`` over 68630f88, fixed by ``beadloom-mgux``). The symbol
drift check and the recorded-verdict check caught ``except Exception`` around their read of
``sync_state``. Over a locked index they answered ``[ok] symbols_hash column not present —
skipping drift check.`` and ``[ok] sync_state not available — skipping.``: two clean rows
about rows they never read. By the rule ruled with ``evgb`` and ``vc0c``, only a table an
older index does not hold is the empty index (``infrastructure.db.is_missing_table_error``);
every other ``sqlite3.OperationalError`` is a check that did not run, and the row and the
population line both say so.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application import doctor
from beadloom.infrastructure.db import create_schema, open_db
from tests.support.locked_index import locked_index, reader_of

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Callable
    from pathlib import Path

#: The two checks that read ``sync_state``, by the name their rows carry.
_CHECKS: dict[str, Callable[[sqlite3.Connection], list[doctor.Check]]] = {
    "symbol_drift": doctor._check_symbol_drift,
    "stale_sync": doctor._check_stale_sync,
}


@pytest.mark.parametrize("name", sorted(_CHECKS))
def test_a_locked_index_is_a_check_not_run(tmp_path: Path, name: str) -> None:
    with locked_index(tmp_path / "locked.db") as db:
        reader = reader_of(db)
        try:
            checks = _CHECKS[name](reader)
        finally:
            reader.close()

    assert [(c.name, c.severity.value) for c in checks] == [(name, "not_run")]
    assert "not run" in checks[0].description
    assert "database is locked" in checks[0].description


@pytest.mark.parametrize("name", sorted(_CHECKS))
def test_an_index_without_the_sync_table_reads_as_the_empty_index(
    tmp_path: Path, name: str
) -> None:
    conn = open_db(tmp_path / "older.db")
    create_schema(conn)
    conn.execute("DROP TABLE sync_state")  # an index built before the table existed
    try:
        checks = _CHECKS[name](conn)
        empty = _CHECKS[name](_an_empty_index(tmp_path / "empty.db"))
    finally:
        conn.close()

    assert [(c.name, c.severity.value, c.description) for c in checks] == [
        (c.name, c.severity.value, c.description) for c in empty
    ]
    assert [c.severity.value for c in checks] == ["ok"]


def test_an_index_without_the_symbol_surface_column_is_a_drift_check_not_run(
    tmp_path: Path,
) -> None:
    conn = open_db(tmp_path / "older.db")
    create_schema(conn)
    conn.execute("DROP TABLE sync_state")
    conn.execute(  # the shape of a pair table older than the symbol surface (BEAD-08)
        "CREATE TABLE sync_state (doc_path TEXT, code_path TEXT, ref_id TEXT, status TEXT)"
    )
    try:
        checks = doctor._check_symbol_drift(conn)
    finally:
        conn.close()

    assert [(c.name, c.severity.value) for c in checks] == [("symbol_drift", "not_run")]
    assert "no such column: symbols_hash" in checks[0].description


def _an_empty_index(db_path: Path) -> sqlite3.Connection:
    conn = open_db(db_path)
    create_schema(conn)
    return conn
