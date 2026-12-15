"""A locked index is an error, and only an index without the table is an empty answer.

S4R Minor 6, the ``evgb`` follow-up (``beadloom-vc0c``). Four reads of the test index caught
every ``sqlite3.OperationalError`` and answered with an empty population: no recorded layout,
no test file by placement, no unbound test file, no ``other_kind`` file. A locked database
read that way says "this project has no tests" and nothing on the screen says why, the false
green of the #374 family. Each read now tolerates the one error an older index raises, the
missing table, and re-raises every other.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

import pytest

from beadloom.infrastructure.db import create_schema, open_db
from beadloom.infrastructure.repository import (
    count_other_kind_test_files,
    count_test_files_by_placement,
    read_test_layout,
    read_unbound_test_files,
)
from tests.support.locked_index import locked_index, reader_of

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

#: Each read of the test index, by the name a failure reports it under.
_READS: dict[str, Callable[[sqlite3.Connection], object]] = {
    "read_test_layout": read_test_layout,
    "count_test_files_by_placement": count_test_files_by_placement,
    "read_unbound_test_files": read_unbound_test_files,
    "count_other_kind_test_files": count_other_kind_test_files,
}

#: The table each read asks, and the empty answer an index without it gives.
_TABLE_AND_EMPTY: dict[str, tuple[str, object]] = {
    "read_test_layout": ("meta", None),
    "count_test_files_by_placement": ("test_files", {}),
    "read_unbound_test_files": ("test_files", []),
    "count_other_kind_test_files": ("test_files", {}),
}


@pytest.mark.parametrize("name", sorted(_READS))
def test_a_locked_index_raises_and_is_not_read_as_an_empty_answer(
    tmp_path: Path, name: str
) -> None:
    with locked_index(tmp_path / "locked.db") as db:
        reader = reader_of(db)
        try:
            with pytest.raises(sqlite3.OperationalError, match="locked"):
                _READS[name](reader)
        finally:
            reader.close()


@pytest.mark.parametrize("name", sorted(_READS))
def test_an_index_without_the_table_is_the_one_error_read_as_empty(
    tmp_path: Path, name: str
) -> None:
    conn = open_db(tmp_path / "older.db")
    create_schema(conn)
    table, empty = _TABLE_AND_EMPTY[name]
    conn.execute(f"DROP TABLE {table}")  # an index built before the table existed
    try:
        assert _READS[name](conn) == empty
    finally:
        conn.close()
