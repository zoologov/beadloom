"""Doctor's closing line names every check that did not run, and never calls such a run clean.

S4R re-run Minor 2 (``beadloom-law7`` over 68630f88, fixed by ``beadloom-mgux``). A check that
could not read the index answers with a row of its own outcome, and the population line that
``beadloom doctor`` and the Gate's doctor step both print counts it apart from the checks that
ran: "N check(s) clean" over a run with an unread check is a verdict about rows nobody read.
The whole run is taken over a connection whose reads of ``sync_state`` meet a lock while every
other read is real, because SQLite's lock is database-wide and the earliest checks, which guard
no read, would raise first.

Three checks read ``sync_state``. Until BDL-UX #380 (``beadloom-vvxy``) the source-coverage
check answered this run with ``[ok] Source coverage check failed — skipping.`` and the line
named two checks not run; it names three.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from beadloom.application import doctor, gate
from beadloom.infrastructure.db import create_schema, open_db
from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

#: The checks that read ``sync_state``, in name order.
_UNREAD = ("source_coverage", "stale_sync", "symbol_drift")

#: The population line's clause for the three checks of ``sync_state`` that did not run.
_NOT_RUN = "3 check(s) not run (source_coverage, stale_sync, symbol_drift)"


class _SyncStateLocked:
    """A connection whose reads of ``sync_state`` meet a lock, and whose other reads are real."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def execute(self, sql: str, params: tuple[object, ...] = ()) -> sqlite3.Cursor:
        if "FROM sync_state" in sql:
            msg = "database is locked"
            raise sqlite3.OperationalError(msg)
        return self._conn.execute(sql, params)

    def __getattr__(self, name: str) -> object:
        return getattr(self._conn, name)


@pytest.fixture
def run(tmp_path: Path) -> list[doctor.Check]:
    conn = open_db(tmp_path / "index.db")
    create_schema(conn)
    conn.execute("INSERT INTO nodes (ref_id, kind, summary) VALUES ('app', 'service', 'A')")
    try:
        return doctor.run_checks(_SyncStateLocked(conn))  # type: ignore[arg-type] - a double
    finally:
        conn.close()


def test_each_unread_check_has_a_row_that_says_it_did_not_run(run: list[doctor.Check]) -> None:
    rows = {c.name: (c.severity.value, c.description) for c in run}

    assert [rows[name][0] for name in _UNREAD] == ["not_run"] * len(_UNREAD)
    assert all("database is locked" in rows[name][1] for name in _UNREAD)


def test_the_population_line_names_the_checks_that_did_not_run(run: list[doctor.Check]) -> None:
    line = doctor.doctor_summary(run)

    assert _NOT_RUN in line
    assert "clean" not in line


def test_a_run_whose_every_check_ran_names_no_check_not_run() -> None:
    ok = doctor.Check("empty_summaries", doctor.Severity.OK, "All nodes have summaries.")

    assert doctor.doctor_summary([ok]) == "1 check(s) clean"


def test_the_gate_s_doctor_step_prints_the_same_line_and_passes(
    tmp_path: Path, run: list[doctor.Check], monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / ".beadloom").mkdir()
    open_db(tmp_path / ".beadloom" / "beadloom.db").close()
    monkeypatch.setattr(gate, "_run_doctor_checks", lambda *_a, **_k: run)

    step = gate._step_doctor(tmp_path)

    assert _NOT_RUN in step.summary
    assert step.passed  # a check not run is named, not an integrity error


def test_beadloom_doctor_marks_the_row_not_run_and_exits_0(
    tmp_path: Path, run: list[doctor.Check], monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / ".beadloom").mkdir()
    open_db(tmp_path / ".beadloom" / "beadloom.db").close()
    monkeypatch.setattr(doctor, "run_checks", lambda *_a, **_k: run)

    result = CliRunner().invoke(main, ["doctor", "--project", str(tmp_path)])

    assert result.exit_code == 0, result.output
    marked = [line for line in result.output.splitlines() if line.startswith("  [not run] ")]
    assert len(marked) == len(_UNREAD)
    assert _NOT_RUN in result.output
