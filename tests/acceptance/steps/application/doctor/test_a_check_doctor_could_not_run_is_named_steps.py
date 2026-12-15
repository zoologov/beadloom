"""Steps of `application/doctor/a_check_doctor_could_not_run_is_named.feature`.

BDL-083 S4, ``beadloom-mgux``. The monorepo fixture is indexed by the real ``reindex``, and then
its ``sync_state`` table is rewritten in place: once without the ``symbols_hash`` column, the
shape an index built before BEAD-08 holds, and once dropped. ``doctor`` runs through the CLI.

BDL-UX #380, ``beadloom-vvxy``: the same pair table without its ``code_path`` column, which the
source-coverage check reads, and the ``code_imports`` table without its ``file_path`` column,
which only the separator check reads.

BDL-UX #384, ``beadloom-zw6d``: one ``file_index`` path rewritten with a backslash beside that
``code_imports`` table, so the separator check meets a table it reads with a finding and a
table it cannot read in one run.

BDL-UX #393, ``beadloom-2w8u``: beside a table it cannot read, the separator check names the
tables it read clean in an ``OK`` row, so its rows say what it read.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/doctor/a_check_doctor_could_not_run_is_named.feature")

#: The pair table of an index older than the symbol surface, by its columns.
_OLDER_PAIR_TABLE = (
    "CREATE TABLE sync_state (id INTEGER PRIMARY KEY, doc_path TEXT, code_path TEXT, "
    "ref_id TEXT, code_hash_at_sync TEXT, doc_hash_at_sync TEXT, synced_at TEXT, status TEXT)"
)

#: The pair table without the code-path column the source-coverage check reads.
_PAIR_TABLE_WITHOUT_CODE_PATH = (
    "DROP TABLE sync_state",
    "CREATE TABLE sync_state (id INTEGER PRIMARY KEY, doc_path TEXT, ref_id TEXT, "
    "code_hash_at_sync TEXT, doc_hash_at_sync TEXT, synced_at TEXT, status TEXT, "
    "symbols_hash TEXT DEFAULT '')",
)

#: The code-import table without the path column the separator check reads.
_IMPORT_TABLE_WITHOUT_PATH = (
    "DROP TABLE code_imports",
    "CREATE TABLE code_imports (id INTEGER PRIMARY KEY, line_number INTEGER, "
    "import_path TEXT, resolved_ref_id TEXT, file_hash TEXT)",
)

#: One path of the file index written as an older version wrote it on Windows.
_ONE_PATH_WITH_A_BACKSLASH = (
    "UPDATE file_index SET path = replace(path, '/', '\\') "
    "WHERE path = (SELECT min(path) FROM file_index WHERE instr(path, '/') > 0)"
)

#: The words the source-coverage check's rows carry, whatever their outcome.
_COVERAGE_WORDS = ("source coverage", "source files")

#: The words the separator check's rows carry, whatever their outcome.
_SEPARATOR_WORDS = ("separator", "posix", "backslash")

#: The words the drift check's rows carry, whatever their outcome.
_DRIFT_WORDS = ("symbol drift", "symbols_hash")

#: The words the recorded-verdict check's rows carry.
_VERDICT_WORDS = ("recorded",)


@pytest.fixture
def state() -> dict[str, Any]:
    return {}


@given("the monorepo fixture indexed")
def _indexed(tmp_path: Path, state: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(tmp_path)
    result = CliRunner().invoke(main, ["reindex", "--project", str(root)])
    assert result.exit_code == 0, result.output
    state["root"] = root


@given("its pair table rewritten without the symbols_hash column, as an older version wrote it")
def _older(state: dict[str, Any]) -> None:
    _rewrite(state, ("DROP TABLE sync_state", _OLDER_PAIR_TABLE))


@given("its pair table rewritten without the code_path column")
def _without_code_path(state: dict[str, Any]) -> None:
    _rewrite(state, _PAIR_TABLE_WITHOUT_CODE_PATH)


@given("its code-import table rewritten without the file_path column")
def _without_import_path(state: dict[str, Any]) -> None:
    _rewrite(state, _IMPORT_TABLE_WITHOUT_PATH)


@given("its file index holding one path written with a backslash")
def _backslash(state: dict[str, Any]) -> None:
    _rewrite(state, (_ONE_PATH_WITH_A_BACKSLASH,))


def _rewrite(state: dict[str, Any], statements: tuple[str, ...]) -> None:
    with closing(sqlite3.connect(state["root"] / ".beadloom" / "beadloom.db")) as conn:
        for statement in statements:
            conn.execute(statement)
        conn.commit()


@given("its pair table dropped, as an index built before the table existed")
def _dropped(state: dict[str, Any]) -> None:
    _rewrite(state, ("DROP TABLE sync_state",))


@when("doctor runs")
def _doctor(state: dict[str, Any]) -> None:
    result = CliRunner().invoke(main, ["doctor", "--project", str(state["root"])])
    state["output"] = result.output
    state["exit_code"] = result.exit_code


def _rows(state: dict[str, Any], words: tuple[str, ...]) -> list[str]:
    """The check rows that carry one of *words*; the closing line is no row."""
    rows = [line.strip() for line in state["output"].splitlines() if line.startswith("  [")]
    return [row for row in rows if any(w in row.lower() for w in words)]


@then(parsers.parse('the drift row is marked not run and names "{error}"'))
def _drift_not_run(state: dict[str, Any], error: str) -> None:
    _one_row_not_run(state, _DRIFT_WORDS, error)


@then(parsers.parse('the source-coverage row is marked not run and names "{error}"'))
def _coverage_not_run(state: dict[str, Any], error: str) -> None:
    _one_row_not_run(state, _COVERAGE_WORDS, error)


def _one_row_not_run(state: dict[str, Any], words: tuple[str, ...], error: str) -> None:
    rows = _rows(state, words)

    assert len(rows) == 1, state["output"]
    assert rows[0].startswith("[not run] "), rows
    assert error in rows[0], rows


@then(
    parsers.parse(
        'the separator rows are a warning for table "{warned}", an ok row for tables "{read}" '
        'and a row not run for table "{unread}"'
    )
)
def _separator_rows(state: dict[str, Any], warned: str, read: str, unread: str) -> None:
    rows = _separator_rows_by_marker(state, ["[warn]", "[ok]", "[not run]"])

    assert f"Index table '{warned}' holds 1 path(s)" in rows[0], rows
    assert _read_clean(read) == rows[1], rows
    assert f"Index separator check of table '{unread}' not run" in rows[2], rows


@then(
    parsers.parse(
        'the separator rows are an ok row for tables "{read}" and a row not run for table '
        '"{unread}"'
    )
)
def _separator_rows_read_clean(state: dict[str, Any], read: str, unread: str) -> None:
    rows = _separator_rows_by_marker(state, ["[ok]", "[not run]"])

    assert _read_clean(read) == rows[0], rows
    assert f"Index separator check of table '{unread}' not run" in rows[1], rows


@then(parsers.parse('the not-run separator row names "{error}"'))
def _separator_not_run_names(state: dict[str, Any], error: str) -> None:
    rows = [row for row in _rows(state, _SEPARATOR_WORDS) if row.startswith("[not run] ")]

    assert len(rows) == 1, state["output"]
    assert error in rows[0], rows


def _separator_rows_by_marker(state: dict[str, Any], markers: list[str]) -> list[str]:
    """The separator check's rows, asserted to carry *markers* in that order."""
    rows = _rows(state, _SEPARATOR_WORDS)

    assert [row.split("] ", 1)[0] + "]" for row in rows] == markers, rows
    return rows


def _read_clean(tables: str) -> str:
    """The ``OK`` row naming *tables*, the check's tables read clean (``beadloom-2w8u``)."""
    return f"[ok] Index separator check read tables {tables}: every indexed path in them is POSIX."


@then(parsers.parse('the drift row reads "{row}"'))
def _drift_row(state: dict[str, Any], row: str) -> None:
    assert _rows(state, _DRIFT_WORDS) == [row], state["output"]


@then(parsers.parse('the recorded-verdict row reads "{row}"'))
def _verdict_row(state: dict[str, Any], row: str) -> None:
    rows = _rows(state, _VERDICT_WORDS)

    assert len(rows) == 1, state["output"]
    assert rows[0].startswith(row), rows


def _closing_line(state: dict[str, Any]) -> str:
    lines = [line for line in state["output"].splitlines() if line.startswith("Doctor: ")]
    assert len(lines) == 1, state["output"]
    return lines[0]


@then(parsers.parse('the closing line names "{clause}"'))
def _names(state: dict[str, Any], clause: str) -> None:
    line = _closing_line(state)

    assert clause in line, line
    assert "clean" not in line, line


@then(parsers.parse('the closing line reads "{summary}"'))
def _reads(state: dict[str, Any], summary: str) -> None:
    line = _closing_line(state)

    assert line.startswith(f"Doctor: {summary}; measured by beadloom "), line


@then("the closing line names no check not run")
def _names_none(state: dict[str, Any]) -> None:
    assert "not run" not in _closing_line(state)


@then("doctor exits 0")
def _exits_0(state: dict[str, Any]) -> None:
    assert state["exit_code"] == 0, state["output"]
