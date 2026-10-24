"""The portal's Doctor card names a check doctor ran in part (BDL-UX #387).

BDL-083 S4, ``beadloom-2hd2``; the S4R fourth run's Minor 1 (``beadloom-law7`` over 940715cc).
The card reads doctor's run through the functions ``doctor_summary`` reads it by, so it said
what the closing line said: over the monorepo fixture with one backslash path in the file index
and a code-import table without its path column, the card read ``PASS, 1 not run`` and
``0 errors, 1 warnings; 1 check(s) not run (index_separator)``, a warning found by a check it
called not run. The owner's rule of 2026-10-24: such a check ran in part, and the card names
it ``partly run`` beside the checks not run, in the same shape.

That index stops a full dashboard build at lint, as ``test_the_doctor_card_names_a_check_not_run``
records, so these tests read doctor's figures and the card directly.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from beadloom.application.doctor import doctor_summary, run_checks
from beadloom.application.site.dashboard import _doctor_card, _doctor_metrics
from beadloom.infrastructure.db import open_db
from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: One file-index path with a backslash, and a code-import table without its path column.
_SEPARATOR_READ_IN_PART = (
    "UPDATE file_index SET path = replace(path, '/', '\\') "
    "WHERE path = (SELECT min(path) FROM file_index WHERE instr(path, '/') > 0)",
    "DROP TABLE code_imports",
    "CREATE TABLE code_imports (id INTEGER PRIMARY KEY, line_number INTEGER, "
    "import_path TEXT, resolved_ref_id TEXT, file_hash TEXT)",
)


def test_a_check_partly_run_is_counted_named_and_on_the_card(tmp_path: Path) -> None:
    root = shipped_monorepo_checkout(tmp_path)
    result = CliRunner().invoke(main, ["reindex", "--project", str(root)])
    assert result.exit_code == 0, result.output
    db = root / ".beadloom" / "beadloom.db"
    with closing(sqlite3.connect(db)) as conn:
        for statement in _SEPARATOR_READ_IN_PART:
            conn.execute(statement)
        conn.commit()

    with closing(open_db(db)) as conn:
        figures = _doctor_metrics(conn, root)
        summary = doctor_summary(run_checks(conn, project_root=root))
    card = _doctor_card(figures)

    assert summary == (
        "10 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) partly run (index_separator)"
    )
    assert (card["status"], card["value"], card["detail"]) == (
        "warn",
        "PASS, 1 partly run",
        "0 errors, 1 warnings; 1 check(s) partly run (index_separator)",
    )
    assert (figures.get("not_run"), figures.get("not_run_checks")) == (0, [])
    assert (figures.get("partly_run"), figures.get("partly_run_checks")) == (
        1,
        ["index_separator"],
    )
    # The tables read clean are an ``OK`` row of the separator check (``beadloom-2w8u``).
    assert figures["by_severity"] == {"not_run": 1, "ok": 10, "warning": 1}
    assert figures["passed"] is True  # a check partly run fails nothing, as in the Gate


@pytest.mark.parametrize(
    ("errors", "warnings", "not_run", "partly_run", "expected"),
    [
        (
            0,
            0,
            0,
            1,
            ("warn", "PASS, 1 partly run", "0 errors, 0 warnings; 1 check(s) partly run (p)"),
        ),
        (
            0,
            1,
            1,
            1,
            (
                "warn",
                "PASS, 1 not run, 1 partly run",
                "0 errors, 1 warnings; 1 check(s) not run (a); 1 check(s) partly run (p)",
            ),
        ),
        (
            1,
            0,
            2,
            2,
            (
                "error",
                "FAIL, 2 not run, 2 partly run",
                "1 errors, 0 warnings; 2 check(s) not run (a, b); 2 check(s) partly run (p, q)",
            ),
        ),
    ],
)
def test_the_card_puts_partly_run_beside_not_run(
    errors: int, warnings: int, not_run: int, partly_run: int, expected: tuple[str, str, str]
) -> None:
    card = _doctor_card(
        {
            "errors": errors,
            "warnings": warnings,
            "passed": errors == 0,
            "not_run": not_run,
            "not_run_checks": ["a", "b"][:not_run],
            "partly_run": partly_run,
            "partly_run_checks": ["p", "q"][:partly_run],
        }
    )

    assert (card["status"], card["value"], card["detail"]) == expected
