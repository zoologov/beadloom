"""The polish data over a locked index is an error, not a node without symbols or edges.

S4R Minor 6, the ``evgb`` follow-up (``beadloom-vc0c``). The doc generator reads the index for
four facts it hands an agent refreshing a document: the code symbols by file, the nodes'
``extra`` blobs, the ``depends_on`` / ``used_by`` edges and the symbol drift. Each read
degraded to "none" on any ``sqlite3.OperationalError``, so over a locked database the agent
was told a node has no symbols, no dependencies and no drift, and rewrote the document to
say so. Each read now degrades for the table an older index lacks, and for nothing else.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING, cast

import pytest

from beadloom.onboarding import doc_generator
from tests.support.locked_index import connect_without_waiting, locked_index, reader_of

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


def _symbols(root: Path) -> object:
    return doc_generator._load_symbols_by_source(root)


def _extras(root: Path) -> object:
    return doc_generator._load_extra_from_sqlite(root)


def _edges(root: Path) -> object:
    node_data: list[dict[str, object]] = [{"ref_id": "ledger"}]
    doc_generator._enrich_edges_from_sqlite(root, node_data)
    return node_data


def _drift(root: Path) -> object:
    return doc_generator._detect_symbol_changes(root, "ledger")


#: Each read that opens the index itself, and the answer an index without its table gives.
_READS: dict[str, tuple[Callable[[Path], object], object]] = {
    "symbols": (_symbols, {}),
    "extras": (_extras, {}),
    "edges": (_edges, [{"ref_id": "ledger"}]),
    "drift": (_drift, None),
}


@pytest.mark.parametrize("name", sorted(_READS))
def test_a_locked_index_raises_from_the_polish_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    read, _ = _READS[name]
    connect_without_waiting(monkeypatch)
    with (
        locked_index(tmp_path / ".beadloom" / "beadloom.db"),
        pytest.raises(sqlite3.OperationalError, match="locked"),
    ):
        read(tmp_path)


@pytest.mark.parametrize("name", sorted(_READS))
def test_an_index_without_the_tables_degrades_to_the_empty_answer(
    tmp_path: Path, name: str
) -> None:
    read, empty = _READS[name]
    db = tmp_path / ".beadloom" / "beadloom.db"
    db.parent.mkdir(parents=True)
    older = sqlite3.connect(db)
    older.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
    older.close()

    assert read(tmp_path) == empty


class _LockedOn:
    """A connection whose reads of one table meet a lock, and whose other reads are real."""

    def __init__(self, conn: sqlite3.Connection, table: str) -> None:
        self._conn = conn
        self._table = table

    def execute(self, sql: str, params: tuple[object, ...] = ()) -> sqlite3.Cursor:
        if self._table in sql:
            msg = "database is locked"
            raise sqlite3.OperationalError(msg)
        return self._conn.execute(sql, params)


def test_a_locked_sync_state_raises_from_the_drift_read(tmp_path: Path) -> None:
    with locked_index(tmp_path / "locked.db") as db:
        reader = reader_of(db)
        try:
            with pytest.raises(sqlite3.OperationalError, match="locked"):
                doc_generator._detect_symbol_changes_with_conn(reader, "ledger")
        finally:
            reader.close()


def test_a_locked_symbol_read_raises_from_the_drift_read(tmp_path: Path) -> None:
    db = tmp_path / "index.db"
    with locked_index(db):
        pass
    conn = reader_of(db)
    conn.execute(
        "INSERT INTO sync_state (doc_path, code_path, ref_id, code_hash_at_sync, "
        "doc_hash_at_sync, synced_at, symbols_hash) VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("ledger.md", "src/ledger.py", "ledger", "c", "d", "2026-10-22", "recorded"),
    )
    locked = cast("sqlite3.Connection", _LockedOn(conn, "code_symbols"))
    try:
        with pytest.raises(sqlite3.OperationalError, match="locked"):
            doc_generator._detect_symbol_changes_with_conn(locked, "ledger")
    finally:
        conn.close()
