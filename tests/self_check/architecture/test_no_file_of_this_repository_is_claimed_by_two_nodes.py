"""``doctor`` names no file of this repository as claimed by two nodes (BDL-UX #342).

``beadloom-swov``, the S4R verdict's Minor 4 on ``beadloom-kela``. On ``60f5408d`` the row
named four docs-audit helpers in doc-sync's source (``audit_coverage.py``,
``audit_self_surface.py``, ``scanner.py``, ``version_subjects.py``) although docs-audit is
``part_of`` doc-sync: a correct layout, reported as a disagreement with no remedy. A part's
file in its container's source belongs to the part (the rule of #347), so the check is
silent about them and its ``OK`` row says how many of them it judged.
"""

from __future__ import annotations

import re
import sqlite3
from typing import TYPE_CHECKING

from beadloom.application.doctor import Severity, run_checks

if TYPE_CHECKING:
    from pathlib import Path

#: The population clause of the ``OK`` row: the claims judged, and the parts' among them.
_POPULATION = re.compile(r"an annotation claims (\d+) file\(s\), (\d+) of them for a part")


def test_no_file_of_this_repository_is_claimed_by_two_nodes(self_check_snapshot: Path) -> None:
    db_path = self_check_snapshot / ".beadloom" / "beadloom.db"
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = [c for c in run_checks(conn) if c.name == "file_owner"]
    finally:
        conn.close()

    assert [row.severity for row in rows] == [Severity.OK], [row.description for row in rows]
    (row,) = rows
    found = _POPULATION.search(row.description)
    assert found is not None, row.description
    claimed, by_parts = (int(group) for group in found.groups())
    assert claimed >= by_parts > 0, row.description
