"""``edges.from_tests``: the edge attribute that says only tests import through it (#338).

BDL-083 S4, ``beadloom-rq15``, the owner's ruling of 2026-10-21: the attribute is a column of
the edges table, not a key inside ``extra``. A fresh index carries it, an index written
before it gains it at ``0`` (from code) on the next migration, and a reader that runs over
an index nobody has migrated yet reads every edge as from code instead of failing.
"""

from __future__ import annotations

import sqlite3

from beadloom.infrastructure.db import (
    create_schema,
    ensure_schema_migrations,
    from_tests_column,
)

#: The edges table as an index written by 9.0.0 holds it, before the column existed.
_EDGES_BEFORE = (
    "CREATE TABLE edges ("
    "  src_ref_id TEXT NOT NULL,"
    "  dst_ref_id TEXT NOT NULL,"
    "  kind TEXT NOT NULL,"
    "  extra TEXT DEFAULT '{}',"
    "  lifecycle TEXT NOT NULL DEFAULT 'active'"
    "    CHECK(lifecycle IN ('active','planned','deprecated','dead','external')),"
    "  contract_key TEXT NOT NULL DEFAULT '',"
    "  PRIMARY KEY (src_ref_id, dst_ref_id, kind, contract_key))"
)


def _columns(conn: sqlite3.Connection) -> dict[str, tuple[str, str | None]]:
    return {
        str(row[1]): (str(row[2]), None if row[4] is None else str(row[4]))
        for row in conn.execute("PRAGMA table_info(edges)")
    }


def test_a_fresh_index_records_from_tests_as_an_integer_defaulting_to_code() -> None:
    conn = sqlite3.connect(":memory:")
    create_schema(conn)
    assert _columns(conn)["from_tests"] == ("INTEGER", "0")


def test_an_index_written_before_the_column_gains_it_with_every_edge_from_code() -> None:
    conn = sqlite3.connect(":memory:")
    conn.execute(_EDGES_BEFORE)
    conn.execute("INSERT INTO edges (src_ref_id, dst_ref_id, kind) VALUES ('a', 'b', 'uses')")
    ensure_schema_migrations(conn)
    ensure_schema_migrations(conn)
    assert "from_tests" in _columns(conn)
    assert conn.execute("SELECT src_ref_id, from_tests FROM edges").fetchall() == [("a", 0)]


def test_the_column_reads_as_the_column_where_the_index_has_it() -> None:
    conn = sqlite3.connect(":memory:")
    create_schema(conn)
    assert from_tests_column(conn) == "from_tests"
    assert from_tests_column(conn, table_alias="e") == "e.from_tests"


def test_an_unmigrated_index_reads_every_edge_as_from_code() -> None:
    conn = sqlite3.connect(":memory:")
    conn.execute(_EDGES_BEFORE)
    conn.execute("INSERT INTO edges (src_ref_id, dst_ref_id, kind) VALUES ('a', 'b', 'uses')")
    expression = from_tests_column(conn, table_alias="e")
    assert expression == "0"
    row = conn.execute(f"SELECT {expression} FROM edges e").fetchone()  # noqa: S608
    assert row == (0,)
