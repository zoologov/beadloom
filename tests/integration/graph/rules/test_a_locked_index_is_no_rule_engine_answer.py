"""A locked index is an error to the rule engine, never a suite without tests.

S4R Minor 6, the ``evgb`` follow-up (``beadloom-vc0c``). The suite rules read ``test_files``
and ``test_imports`` through two readers that answered ``None``, "an index without the test
tables, reindex", for every ``sqlite3.OperationalError``; a locked database then read as an
index that predates the suite. The lint run's own catch blamed the schema for any error,
so a lock was reported as an index to rebuild. Each now names the missing table alone as
the older index and lets every other error through as the error it is.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

import pytest

from beadloom.graph.linter import LintError, lint
from beadloom.graph.rules.suite_tables import read_test_files, read_test_imports
from beadloom.infrastructure.db import create_schema, open_db
from tests.support.locked_index import connect_without_waiting, locked_index, reader_of

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

#: Each suite-table reader, and the table it reads.
_READERS: dict[str, tuple[Callable[[sqlite3.Connection], object], str]] = {
    "read_test_files": (read_test_files, "test_files"),
    "read_test_imports": (read_test_imports, "test_imports"),
}

_RULES = """\
version: 2
rules:
  - name: no-circular-deps
    description: "No circular dependencies"
    forbid_cycles:
      edge_kind: depends_on
"""


@pytest.mark.parametrize("name", sorted(_READERS))
def test_a_locked_index_raises_from_the_suite_table_reader(tmp_path: Path, name: str) -> None:
    read, _ = _READERS[name]
    with locked_index(tmp_path / "locked.db") as db:
        reader = reader_of(db)
        try:
            with pytest.raises(sqlite3.OperationalError, match="locked"):
                read(reader)
        finally:
            reader.close()


@pytest.mark.parametrize("name", sorted(_READERS))
def test_an_index_without_the_suite_table_is_read_as_none(tmp_path: Path, name: str) -> None:
    read, table = _READERS[name]
    conn = open_db(tmp_path / "older.db")
    create_schema(conn)
    conn.execute(f"DROP TABLE {table}")  # an index built before the suite tables existed
    try:
        assert read(conn) is None
    finally:
        conn.close()


def _project(root: Path) -> Path:
    graph = root / ".beadloom" / "_graph"
    graph.mkdir(parents=True)
    (graph / "rules.yml").write_text(_RULES, encoding="utf-8")
    return root


def test_a_locked_index_is_not_reported_as_one_that_predates_the_schema(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)
    connect_without_waiting(monkeypatch)
    with (
        locked_index(project / ".beadloom" / "beadloom.db"),
        pytest.raises(LintError) as raised,
    ):
        lint(project)

    assert "locked" in str(raised.value)
    assert "predates" not in str(raised.value)


def test_an_index_without_the_tables_is_reported_as_one_to_rebuild(tmp_path: Path) -> None:
    project = _project(tmp_path)
    older = sqlite3.connect(project / ".beadloom" / "beadloom.db")
    older.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
    older.close()

    with pytest.raises(LintError, match="predates the current schema"):
        lint(project)
