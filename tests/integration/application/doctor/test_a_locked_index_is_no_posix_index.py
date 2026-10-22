"""Doctor's separator check skips a table an older index lacks, and never a locked one.

S4R Minor 6, the ``evgb`` follow-up (``beadloom-vc0c``). The check that names an index written
with backslashes (BDL-UX #353) skipped a table on any ``sqlite3.OperationalError``. Over a
locked database it skipped all four and reported "Every indexed path is POSIX.", a verdict
about paths it never read. The skip now holds for the missing table alone.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

import pytest

from beadloom.application import doctor
from beadloom.application.doctor import Severity
from beadloom.infrastructure.db import create_schema, open_db
from tests.support.locked_index import locked_index, reader_of

if TYPE_CHECKING:
    from pathlib import Path


def test_a_locked_index_raises_instead_of_reading_as_posix(tmp_path: Path) -> None:
    with locked_index(tmp_path / "locked.db") as db:
        reader = reader_of(db)
        try:
            with pytest.raises(sqlite3.OperationalError, match="locked"):
                doctor._check_index_separator(reader)
        finally:
            reader.close()


def test_a_table_an_older_index_lacks_is_skipped(tmp_path: Path) -> None:
    conn = open_db(tmp_path / "older.db")
    create_schema(conn)
    conn.execute("DROP TABLE code_imports")  # an index built before the table existed
    try:
        checks = doctor._check_index_separator(conn)
    finally:
        conn.close()

    assert [(c.name, c.severity) for c in checks] == [("index_separator", Severity.OK)]
