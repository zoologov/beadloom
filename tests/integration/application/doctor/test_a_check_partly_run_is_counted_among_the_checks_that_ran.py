"""A check that ran in part is counted among the checks that ran and named partly run.

BDL-UX #387, ``beadloom-2hd2``; the S4R fourth run's Minor 1 (``beadloom-law7`` over 940715cc).
Since ``beadloom-zw6d`` the separator check reads every table, so one check can answer with
finding rows for the tables it read and a ``NOT_RUN`` row for a table it could not. The
closing line named such a check ``not run`` by any ``NOT_RUN`` row it held, left it out of the
count, and still counted its warnings: over two backslash paths and one unreadable table it
read ``0 check(s): 0 error(s), 2 warning(s), 0 info; 1 check(s) not run (index_separator)``,
warnings found by zero checks.

The owner's rule of 2026-10-24: a check whose rows are all ``NOT_RUN`` is not run; a check with
both kinds of row is counted among the checks that ran and named in a ``partly run`` clause,
which follows the ``not run`` clause when both appear. Both names are read by the functions
beside each other in ``application/doctor.py``, which the portal's Doctor card reads too.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from beadloom.application import doctor, gate
from beadloom.application.doctor import Check, Severity
from beadloom.infrastructure.db import open_db
from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path


def _row(name: str, severity: Severity) -> Check:
    return Check(name, severity, f"{name} {severity.value}")


#: A run with one check not run, one check partly run and one clean check.
_RUN = [
    _row("source_coverage", Severity.NOT_RUN),
    _row("index_separator", Severity.WARNING),
    _row("index_separator", Severity.NOT_RUN),
    _row("empty_summaries", Severity.OK),
]

#: The closing line of :data:`_RUN`: both clauses, ``not run`` first.
_BOTH = (
    "2 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) not run (source_coverage); "
    "1 check(s) partly run (index_separator)"
)


def test_a_check_whose_every_row_is_not_run_is_not_run_and_not_partly_run() -> None:
    rows = [_row("stale_sync", Severity.NOT_RUN), _row("stale_sync", Severity.NOT_RUN)]

    assert doctor.checks_not_run(rows) == ["stale_sync"]
    assert doctor.checks_partly_run(rows) == []
    assert doctor.doctor_summary(rows) == "0 check(s) clean; 1 check(s) not run (stale_sync)"


@pytest.mark.parametrize(
    ("finding", "expected"),
    [
        (Severity.WARNING, "1 check(s): 0 error(s), 1 warning(s), 0 info"),
        (Severity.INFO, "1 check(s): 0 error(s), 0 warning(s), 1 info"),
        (Severity.OK, "1 check(s) clean"),
        (Severity.ERROR, "1 integrity error(s) across 1 check(s)"),
    ],
)
def test_a_check_with_a_finding_and_a_row_not_run_is_counted_and_named_partly_run(
    finding: Severity, expected: str
) -> None:
    rows = [_row("index_separator", finding), _row("index_separator", Severity.NOT_RUN)]

    assert doctor.checks_not_run(rows) == []
    assert doctor.checks_partly_run(rows) == ["index_separator"]
    assert doctor.doctor_summary(rows) == f"{expected}; 1 check(s) partly run (index_separator)"


def test_both_clauses_appear_together_not_run_first() -> None:
    assert doctor.checks_not_run(_RUN) == ["source_coverage"]
    assert doctor.checks_partly_run(_RUN) == ["index_separator"]
    assert doctor.doctor_summary(_RUN) == _BOTH


def test_the_names_are_sorted_and_each_named_once() -> None:
    rows = [
        _row("symbol_drift", Severity.NOT_RUN),
        _row("stale_sync", Severity.NOT_RUN),
        _row("index_separator", Severity.NOT_RUN),
        _row("index_separator", Severity.WARNING),
        _row("index_separator", Severity.WARNING),
        _row("file_owner", Severity.NOT_RUN),
        _row("file_owner", Severity.OK),
    ]

    assert doctor.checks_not_run(rows) == ["stale_sync", "symbol_drift"]
    assert doctor.checks_partly_run(rows) == ["file_owner", "index_separator"]


def test_the_clauses_are_one_text_for_every_reader() -> None:
    assert doctor.not_run_clauses([], []) == ""
    assert doctor.not_run_clauses(["a", "b"], []) == "; 2 check(s) not run (a, b)"
    assert doctor.not_run_clauses([], ["c"]) == "; 1 check(s) partly run (c)"
    assert doctor.not_run_clauses(["a"], ["c"]) == (
        "; 1 check(s) not run (a); 1 check(s) partly run (c)"
    )


def test_the_gate_s_doctor_step_prints_both_clauses_and_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / ".beadloom").mkdir()
    open_db(tmp_path / ".beadloom" / "beadloom.db").close()
    monkeypatch.setattr(gate, "_run_doctor_checks", lambda *_a, **_k: _RUN)

    step = gate._step_doctor(tmp_path)

    assert step.summary == _BOTH
    assert step.passed  # a check partly run fails nothing; only an ERROR row does


def test_beadloom_doctor_closes_on_both_clauses_and_exits_0(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / ".beadloom").mkdir()
    open_db(tmp_path / ".beadloom" / "beadloom.db").close()
    monkeypatch.setattr(doctor, "run_checks", lambda *_a, **_k: _RUN)

    result = CliRunner().invoke(main, ["doctor", "--project", str(tmp_path)])

    assert result.exit_code == 0, result.output
    assert f"Doctor: {_BOTH}; measured by beadloom " in result.output
