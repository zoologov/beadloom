"""The portal's Doctor card names a check doctor did not run (BDL-UX #384).

BDL-083 S4, ``beadloom-zw6d``; the S4R third run's Minor 1 (``beadloom-law7`` over 60a1f566).
Since ``beadloom-mgux`` a check that could not read the index is a ``Severity.NOT_RUN`` row,
and ``doctor_summary`` counts it apart from the checks that ran. The dashboard is the third
reader of doctor's run, and it counted errors and warnings only: over the monorepo fixture
with a code-import table older than its path column, doctor closed on ``9 check(s) clean;
1 check(s) not run (index_separator)`` while the card read status ``ok``, value ``PASS`` and
detail ``0 errors, 0 warnings``. That is the review's shape, and it stops a full dashboard
build earlier, at lint, so these tests read doctor's figures and the card directly; the
scenario of ``the_doctor_card_names_a_check_not_run.feature`` takes the data builder end to
end over a shape lint reads.

BDL-UX #393, ``beadloom-2w8u``: over the review's shape the separator check reads three of its
four tables clean and names them in an ``OK`` row, so it is a check partly run, and the card
names it so through the same formatter, with no change of its own.

The verdict stays the Gate's: a check not run fails nothing, so the value keeps ``PASS`` and
carries ``not run`` beside it, as ``beadloom ci`` prints its doctor step.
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

#: The code-import table without the path column the separator check reads.
_IMPORT_TABLE_WITHOUT_PATH = (
    "DROP TABLE code_imports",
    "CREATE TABLE code_imports (id INTEGER PRIMARY KEY, line_number INTEGER, "
    "import_path TEXT, resolved_ref_id TEXT, file_hash TEXT)",
)


def test_the_reviews_shape_is_counted_named_and_on_the_card(tmp_path: Path) -> None:
    root = shipped_monorepo_checkout(tmp_path)
    result = CliRunner().invoke(main, ["reindex", "--project", str(root)])
    assert result.exit_code == 0, result.output
    db = root / ".beadloom" / "beadloom.db"
    with closing(sqlite3.connect(db)) as conn:
        for statement in _IMPORT_TABLE_WITHOUT_PATH:
            conn.execute(statement)
        conn.commit()

    with closing(open_db(db)) as conn:
        figures = _doctor_metrics(conn, root)
        summary = doctor_summary(run_checks(conn, project_root=root))
    card = _doctor_card(figures)

    # The separator check read three tables clean and states them in an ``OK`` row, so it ran
    # in part (BDL-UX #393, ``beadloom-2w8u``). Before it the summary read ``9 check(s) clean;
    # 1 check(s) not run (index_separator)`` and the card ``PASS, 1 not run``.
    assert summary == "10 check(s) clean; 1 check(s) partly run (index_separator)"
    assert (card["status"], card["value"], card["detail"]) == (
        "warn",
        "PASS, 1 partly run",
        "0 errors, 0 warnings; 1 check(s) partly run (index_separator)",
    )
    assert (figures.get("not_run"), figures.get("not_run_checks")) == (0, [])
    assert (figures.get("partly_run"), figures.get("partly_run_checks")) == (
        1,
        ["index_separator"],
    )
    assert figures["by_severity"] == {"not_run": 1, "ok": 10}
    assert figures["passed"] is True  # a check not run fails nothing, as in the Gate


@pytest.mark.parametrize(
    ("errors", "warnings", "not_run", "expected"),
    [
        (0, 0, 0, ("ok", "PASS", "0 errors, 0 warnings")),
        (0, 2, 0, ("warn", "PASS", "0 errors, 2 warnings")),
        (0, 0, 1, ("warn", "PASS, 1 not run", "0 errors, 0 warnings; 1 check(s) not run (a)")),
        (1, 0, 2, ("error", "FAIL, 2 not run", "1 errors, 0 warnings; 2 check(s) not run (a, b)")),
    ],
)
def test_the_card_puts_not_run_beside_the_verdict(
    errors: int, warnings: int, not_run: int, expected: tuple[str, str, str]
) -> None:
    card = _doctor_card(
        {
            "errors": errors,
            "warnings": warnings,
            "passed": errors == 0,
            "not_run": not_run,
            "not_run_checks": ["a", "b"][:not_run],
        }
    )

    assert (card["status"], card["value"], card["detail"]) == expected
