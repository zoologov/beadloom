"""A test file added beside the code is the node's test after an incremental reindex too.

``beadloom-js85`` (BDL-UX #348), over the rule ``beadloom-fvi6`` set for #349: a test the
test index records beside the code pairs with no document. ``build_sync_state`` learns
which files those are from ``test_files``, so the incremental path has to rebuild the test
index before it rebuilds ``sync_state``, as the full path does. Once it writes this run's
files into ``file_index`` first (#348), a new test beside the code would otherwise reach
the pairing as code and make the node's document answer for it.

Measured on the monorepo fixture, whose ``tests.beside_code: true`` the adopter declared,
with a Python test so the case runs where no TypeScript grammar is installed.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

from beadloom.application.reindex import incremental_reindex, reindex
from beadloom.doc_sync.engine import check_sync
from beadloom.infrastructure.db import open_db
from tests.support.monorepo_fixture import monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

REF = "file-history"
BESIDE = "backend/src/file_history/test_entries.py"
_TEST = (
    "from file_history.entries import Entry\n\n\n"
    "def test_an_entry_holds_its_rows() -> None:\n"
    "    assert Entry(name='a.csv', rows=3).rows == 3\n"
)


def _index(root: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(root / ".beadloom" / "beadloom.db")
    conn.row_factory = sqlite3.Row
    return conn


def test_a_test_added_beside_the_code_pairs_with_no_document(tmp_path: Path) -> None:
    root = monorepo_checkout(tmp_path)
    reindex(root)
    (root / BESIDE).write_text(_TEST, encoding="utf-8")

    incremental_reindex(root)

    conn = _index(root)
    try:
        paired = {row["code_path"] for row in conn.execute("SELECT code_path FROM sync_state")}
        bound = conn.execute("SELECT ref_id FROM test_files WHERE path = ?", (BESIDE,)).fetchone()
    finally:
        conn.close()
    assert BESIDE not in paired
    assert bound is not None
    assert bound["ref_id"] == REF


def test_the_test_is_no_untracked_file_of_the_node(tmp_path: Path) -> None:
    root = monorepo_checkout(tmp_path)
    reindex(root)
    (root / BESIDE).write_text(_TEST, encoding="utf-8")

    incremental_reindex(root)

    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        untracked = [
            row for row in check_sync(conn, root) if row.get("reason") == "untracked_files"
        ]
    finally:
        conn.close()
    assert untracked == []
