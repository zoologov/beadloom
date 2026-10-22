"""The TUI's sync panel shows a database error it could not read past, not zero stale pairs.

BDL-083 S4, ``beadloom-8rc9`` (the ``vc0c`` follow-up, S4R Minor 6). ``SyncDataProvider``
caught ``(OSError, ValueError, sqlite3.OperationalError)`` and set its results to ``[]``, so
over a locked index the status bar read ``0 stale pair(s)``, the ``s`` key's notification
``Sync: 0 stale pair(s)`` and the doc-status header ``0 node(s) with a stale pair`` — a green
count over pairs nobody read. The rule ruled with ``evgb`` and ``vc0c``: only the missing table
is the empty index it is (``infrastructure.db.is_missing_table_error``); every other error is
shown in its own words where the count would have been.

The lock is the shape of ``tests/support/locked_index.py``: a rollback journal held by an
exclusive transaction, read by a connection that does not wait.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING
from unittest.mock import patch

import pytest

from beadloom.infrastructure.db import create_schema
from tests.support.locked_index import locked_index, reader_of

# The widgets import textual, the `tui` extra; a job that does not sync it skips this module.
textual = pytest.importorskip("textual")

from beadloom.tui.data_providers import SyncDataProvider  # noqa: E402 - after the guard
from beadloom.tui.widgets.doc_health import coverage_header  # noqa: E402
from beadloom.tui.widgets.status_bar import StatusBarWidget  # noqa: E402

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

#: What SQLite says when another connection holds the index.
_LOCKED = "database is locked"


def _db_path(root: Path) -> Path:
    return root / ".beadloom" / "beadloom.db"


@pytest.fixture()
def locked_provider(tmp_path: Path) -> Iterator[SyncDataProvider]:
    """A sync provider whose connection meets an index another connection holds locked."""
    with locked_index(_db_path(tmp_path)) as db_path:
        conn = reader_of(db_path)
        try:
            yield SyncDataProvider(conn=conn, project_root=tmp_path)
        finally:
            conn.close()


def _index(root: Path, *, without: str | None = None) -> sqlite3.Connection:
    """A readable index with the current schema, *without* one table when it names one."""
    db_path = _db_path(root)
    db_path.parent.mkdir(parents=True)
    writer = sqlite3.connect(db_path)
    create_schema(writer)
    if without is not None:
        writer.execute(f"DROP TABLE {without}")  # a test-owned table name, never input
    writer.commit()
    writer.close()
    return reader_of(db_path)


class TestTheProviderSaysWhatItCouldNotRead:
    def test_a_locked_index_is_not_read(self, locked_provider: SyncDataProvider) -> None:
        locked_provider.refresh()

        assert locked_provider.get_not_read() == _LOCKED
        assert locked_provider.get_sync_results() == []

    def test_an_index_older_than_the_sync_table_is_the_empty_index_it_is(
        self, tmp_path: Path
    ) -> None:
        conn = _index(tmp_path, without="sync_state")
        provider = SyncDataProvider(conn=conn, project_root=tmp_path)
        provider.refresh()

        assert provider.get_not_read() is None
        assert provider.get_sync_results() == []
        assert provider.get_stale_count() == 0
        conn.close()

    def test_a_readable_index_is_read(self, tmp_path: Path) -> None:
        conn = _index(tmp_path)
        provider = SyncDataProvider(conn=conn, project_root=tmp_path)
        provider.refresh()

        assert provider.get_not_read() is None
        conn.close()

    def test_the_lock_released_the_next_refresh_reads(self, tmp_path: Path) -> None:
        with locked_index(_db_path(tmp_path)) as db_path:
            conn = reader_of(db_path)
            provider = SyncDataProvider(conn=conn, project_root=tmp_path)
            provider.refresh()
            assert provider.get_not_read() == _LOCKED

        provider.refresh()

        assert provider.get_not_read() is None
        conn.close()

    @pytest.mark.parametrize(
        "error", [OSError("disk error"), ValueError("bad data")], ids=["OSError", "ValueError"]
    )
    def test_any_other_error_the_check_raises_is_not_read_either(
        self, tmp_path: Path, error: Exception
    ) -> None:
        conn = _index(tmp_path)
        provider = SyncDataProvider(conn=conn, project_root=tmp_path)

        with patch("beadloom.doc_sync.engine.check_sync", side_effect=error):
            provider.refresh()

        assert provider.get_not_read() == str(error)
        conn.close()


class TestTheStatusBarShowsTheErrorWhereTheCountWas:
    def test_a_locked_index_reads_not_read_rather_than_zero_stale(
        self, locked_provider: SyncDataProvider
    ) -> None:
        bar = StatusBarWidget()
        bar.refresh_data(
            stale_count=locked_provider.get_stale_count(),
            stale_not_read=locked_provider.get_not_read(),
        )
        plain = bar.render().plain

        assert f"  stale pairs not read: {_LOCKED}  |" in plain, plain
        assert "0 stale pair(s)" not in plain, plain

    def test_a_read_index_still_counts(self) -> None:
        bar = StatusBarWidget()
        bar.refresh_data(stale_count=0)

        assert "  0 stale pair(s)  |" in bar.render().plain


class TestTheDocStatusHeaderShowsTheErrorWhereTheCountWas:
    def test_a_locked_index_reads_not_read_rather_than_zero_nodes(self) -> None:
        header = coverage_header([], not_read=_LOCKED)

        assert header == (
            "Documentation Health — 0% covered, "
            f"nodes with a stale pair not read: {_LOCKED}, 0 total"
        )

    def test_a_read_index_still_counts(self) -> None:
        assert coverage_header([]) == (
            "Documentation Health — 0% covered, 0 node(s) with a stale pair, 0 total"
        )
