"""The separator check states the tables it read beside the tables it could not read.

BDL-UX #393, ``beadloom-2w8u``; the ``beadloom-2hd2`` hand-back's finding 1. The owner's rule of
#387 classifies a check by its rows: every row ``NOT_RUN`` is a check not run, a ``NOT_RUN`` row
beside any other row is a check partly run. The separator check left no row for a table it read
clean, so over an index with three tables read clean and a code-import table older than its path
column it answered with the one ``NOT_RUN`` row, and the closing line called a check that read
three quarters of the index ``not run``: ``1 check(s) not run (index_separator)``.

The rule derived from #387: a check that read something states what it read. Beside a table it
could not read, the separator check names the tables it read clean in an ``OK`` row, so the row
set carries the fact and ``checks_partly_run`` names the check. A check that read no table
answers with ``NOT_RUN`` rows only and stays not run; a table an older index does not hold was
not read, so the ``OK`` row does not name it. With every table read the rows are unchanged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application import doctor
from beadloom.application.doctor import Severity
from beadloom.infrastructure.db import create_schema, open_db

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

#: Each index table the separator check reads, rewritten without the path column it reads.
_WITHOUT_PATH = {
    "file_index": "CREATE TABLE file_index (hash TEXT, kind TEXT, indexed_at TEXT)",
    "code_symbols": "CREATE TABLE code_symbols (id INTEGER PRIMARY KEY, symbol_name TEXT)",
    "code_imports": "CREATE TABLE code_imports (id INTEGER PRIMARY KEY, import_path TEXT)",
    "docs": "CREATE TABLE docs (id INTEGER PRIMARY KEY, kind TEXT, hash TEXT)",
}


def _index(
    db_path: Path, *, unreadable: tuple[str, ...], absent: tuple[str, ...] = ()
) -> sqlite3.Connection:
    """An index whose *unreadable* tables lack their path column and whose *absent* are gone."""
    conn = open_db(db_path)
    create_schema(conn)
    for table in (*unreadable, *absent):
        conn.execute(f"DROP TABLE {table}")
    for table in unreadable:
        conn.execute(_WITHOUT_PATH[table])
    return conn


def _rows(
    db_path: Path, *, unreadable: tuple[str, ...], absent: tuple[str, ...] = ()
) -> list[doctor.Check]:
    conn = _index(db_path, unreadable=unreadable, absent=absent)
    try:
        return doctor._check_index_separator(conn)
    finally:
        conn.close()


def test_the_tables_read_clean_are_named_in_an_ok_row(tmp_path: Path) -> None:
    checks = _rows(tmp_path / "older.db", unreadable=("code_imports",))

    assert [(c.name, c.severity, c.description) for c in checks] == [
        (
            "index_separator",
            Severity.OK,
            "Index separator check read tables 'file_index', 'code_symbols', 'docs': every "
            "indexed path in them is POSIX.",
        ),
        (
            "index_separator",
            Severity.NOT_RUN,
            "Index separator check of table 'code_imports' not run: the index could not be "
            "read (no such column: file_path).",
        ),
    ]


def test_a_check_that_read_three_tables_is_partly_run(tmp_path: Path) -> None:
    checks = _rows(tmp_path / "older.db", unreadable=("code_imports",))

    assert doctor.checks_not_run(checks) == []
    assert doctor.checks_partly_run(checks) == ["index_separator"]
    assert doctor.doctor_summary(checks) == (
        "1 check(s) clean; 1 check(s) partly run (index_separator)"
    )


def test_one_table_read_is_named_alone(tmp_path: Path) -> None:
    checks = _rows(
        tmp_path / "older.db", unreadable=("file_index", "code_symbols", "code_imports")
    )

    assert (checks[0].severity, checks[0].description) == (
        Severity.OK,
        "Index separator check read table 'docs': every indexed path in it is POSIX.",
    )
    assert doctor.checks_partly_run(checks) == ["index_separator"]


def test_a_table_the_index_does_not_hold_is_not_named_as_read(tmp_path: Path) -> None:
    checks = _rows(tmp_path / "older.db", unreadable=("code_imports",), absent=("code_symbols",))

    assert (checks[0].severity, checks[0].description) == (
        Severity.OK,
        "Index separator check read tables 'file_index', 'docs': every indexed path in them "
        "is POSIX.",
    )


def test_a_check_that_read_no_table_stays_not_run(tmp_path: Path) -> None:
    checks = _rows(
        tmp_path / "older.db",
        unreadable=("file_index", "code_symbols", "docs"),
        absent=("code_imports",),
    )

    assert [(c.severity, c.description) for c in checks] == [
        (
            Severity.NOT_RUN,
            "Index separator check of tables 'file_index', 'docs' not run: the index could "
            "not be read (no such column: path).",
        ),
        (
            Severity.NOT_RUN,
            "Index separator check of table 'code_symbols' not run: the index could not be "
            "read (no such column: file_path).",
        ),
    ]
    assert doctor.checks_not_run(checks) == ["index_separator"]
    assert doctor.checks_partly_run(checks) == []


def test_every_table_read_clean_keeps_its_one_row(tmp_path: Path) -> None:
    checks = _rows(tmp_path / "current.db", unreadable=())

    assert [(c.severity, c.description) for c in checks] == [
        (Severity.OK, "Every indexed path is POSIX.")
    ]
