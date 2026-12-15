"""Doctor's separator check keeps what it read when a later table cannot be read (BDL-UX #384).

BDL-083 S4, ``beadloom-zw6d``; the S4R third run's separator nitpick (``beadloom-law7`` over
60a1f566). Since ``beadloom-vvxy`` an index table the check cannot read is a check not run.
The check returned that one row at the first such table, so the backslash findings it had
already gathered for the tables before it were dropped, and the tables after it were never
read: over an index whose ``file_index`` holds a backslash path and whose ``code_imports`` is
older than its path column, ``doctor`` named the check not run and said nothing of the
backslash it had counted.

The check now reads every table. A backslash finding stays a ``WARNING`` row of its table, and
each table it could not read is named in a ``NOT_RUN`` row, one row per database error, so a
locked index still answers with one row (``test_a_locked_index_is_no_posix_index.py``).

BDL-UX #387, ``beadloom-2hd2``: such a check has rows of both kinds, so it ran in part. The
closing line counts it among the checks that ran and names it ``partly run``; until then it
named it ``not run`` and still counted its warnings, so they belonged to zero checks.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application import doctor
from beadloom.application.doctor import Severity
from beadloom.infrastructure.db import create_schema, open_db

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

#: The code-import table of an index older than its path column.
_IMPORT_TABLE_WITHOUT_PATH = (
    "CREATE TABLE code_imports (id INTEGER PRIMARY KEY, line_number INTEGER, "
    "import_path TEXT, resolved_ref_id TEXT, file_hash TEXT)"
)


def _index_with_backslashes_and_an_older_import_table(db_path: Path) -> sqlite3.Connection:
    """``file_index`` and ``docs`` each hold one backslash path; ``code_imports`` has no path."""
    conn = open_db(db_path)
    create_schema(conn)
    conn.execute(
        "INSERT INTO file_index (path, hash, kind, indexed_at) VALUES (?, 'h', 'code', 'now')",
        ("src\\app.py",),
    )
    conn.execute("INSERT INTO docs (path, kind, hash) VALUES (?, 'other', 'h')", ("docs\\app.md",))
    conn.execute("DROP TABLE code_imports")
    conn.execute(_IMPORT_TABLE_WITHOUT_PATH)
    return conn


def test_the_findings_of_the_tables_read_stay_beside_the_table_not_read(tmp_path: Path) -> None:
    conn = _index_with_backslashes_and_an_older_import_table(tmp_path / "older.db")
    try:
        checks = doctor._check_index_separator(conn)
    finally:
        conn.close()

    assert [(c.name, c.severity, c.description) for c in checks] == [
        (
            "index_separator",
            Severity.WARNING,
            "Index table 'file_index' holds 1 path(s) written with a backslash, which no "
            "source: matches — rebuild it with `beadloom reindex --full`.",
        ),
        (
            "index_separator",
            Severity.WARNING,
            "Index table 'docs' holds 1 path(s) written with a backslash, which no "
            "source: matches — rebuild it with `beadloom reindex --full`.",
        ),
        (
            # The table read clean, named beside the table not read (``beadloom-2w8u``).
            "index_separator",
            Severity.OK,
            "Index separator check read table 'code_symbols': every indexed path in it is POSIX.",
        ),
        (
            "index_separator",
            Severity.NOT_RUN,
            "Index separator check of table 'code_imports' not run: the index could not be "
            "read (no such column: file_path).",
        ),
    ]


def test_the_closing_line_counts_the_check_that_ran_in_part(tmp_path: Path) -> None:
    conn = _index_with_backslashes_and_an_older_import_table(tmp_path / "older.db")
    try:
        checks = doctor._check_index_separator(conn)
    finally:
        conn.close()

    assert doctor.doctor_summary(checks) == (
        "1 check(s): 0 error(s), 2 warning(s), 0 info; 1 check(s) partly run (index_separator)"
    )
