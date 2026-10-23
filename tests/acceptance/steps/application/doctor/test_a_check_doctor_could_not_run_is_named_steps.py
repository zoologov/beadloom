"""Steps of `application/doctor/a_check_doctor_could_not_run_is_named.feature`.

BDL-083 S4, ``beadloom-mgux``. The monorepo fixture is indexed by the real ``reindex``, and then
its ``sync_state`` table is rewritten in place: once without the ``symbols_hash`` column, the
shape an index built before BEAD-08 holds, and once dropped. ``doctor`` runs through the CLI.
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
    with closing(sqlite3.connect(state["root"] / ".beadloom" / "beadloom.db")) as conn:
        conn.execute("DROP TABLE sync_state")
        conn.execute(_OLDER_PAIR_TABLE)
        conn.commit()


@given("its pair table dropped, as an index built before the table existed")
def _dropped(state: dict[str, Any]) -> None:
    with closing(sqlite3.connect(state["root"] / ".beadloom" / "beadloom.db")) as conn:
        conn.execute("DROP TABLE sync_state")
        conn.commit()


@when("doctor runs")
def _doctor(state: dict[str, Any]) -> None:
    result = CliRunner().invoke(main, ["doctor", "--project", str(state["root"])])
    state["output"] = result.output
    state["exit_code"] = result.exit_code


def _rows(state: dict[str, Any], words: tuple[str, ...]) -> list[str]:
    lines = state["output"].splitlines()
    return [line.strip() for line in lines if any(w in line.lower() for w in words)]


@then(parsers.parse('the drift row is marked not run and names "{error}"'))
def _drift_not_run(state: dict[str, Any], error: str) -> None:
    rows = _rows(state, _DRIFT_WORDS)

    assert len(rows) == 1, state["output"]
    assert rows[0].startswith("[not run] "), rows
    assert error in rows[0], rows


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


@then("the closing line names no check not run")
def _names_none(state: dict[str, Any]) -> None:
    assert "not run" not in _closing_line(state)


@then("doctor exits 0")
def _exits_0(state: dict[str, Any]) -> None:
    assert state["exit_code"] == 0, state["output"]
