"""An index another connection holds locked: the one database error every reader must meet.

S4R Minor 6 (``beadloom-evgb``, ``beadloom-vc0c``). A reader of a table an older index does not
hold may answer with an empty population; a locked database is not such an index, and read
as one it turns into "no tests", "no layout", "no edges" and says nothing. The lock is taken
the way ``evgb``'s tests take it: a rollback journal, so an exclusive transaction blocks every
reader, and a reader that does not wait, so the error arrives at once rather than after the
five-second default.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import TYPE_CHECKING

from beadloom.infrastructure.db import create_schema

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

    import pytest


@contextmanager
def locked_index(db_path: Path) -> Iterator[Path]:
    """An index with the current schema at *db_path*, held exclusively until the block ends."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    writer = sqlite3.connect(db_path, isolation_level=None)  # a rollback journal, so a lock blocks
    create_schema(writer)
    writer.execute("BEGIN EXCLUSIVE")
    try:
        yield db_path
    finally:
        writer.execute("ROLLBACK")
        writer.close()


def reader_of(db_path: Path) -> sqlite3.Connection:
    """A connection to *db_path* that meets a lock at once instead of waiting for it."""
    conn = sqlite3.connect(db_path, timeout=0)
    conn.row_factory = sqlite3.Row
    return conn


def connect_without_waiting(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every ``sqlite3.connect`` meet a lock at once, for a reader that opens its own."""
    real: Callable[..., sqlite3.Connection] = sqlite3.connect

    def connect(*args: object, **kwargs: object) -> sqlite3.Connection:
        kwargs["timeout"] = 0
        return real(*args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", connect)
