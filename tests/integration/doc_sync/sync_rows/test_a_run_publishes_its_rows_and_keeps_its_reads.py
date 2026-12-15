"""A sync-check run publishes its rows in one key selection and keeps what it read.

BDL-083 S4, ``beadloom-j93v``, from the pbi2 verdict on BDL-UX #375. ``public_row`` is the
selection ``sync-check --json`` and the MCP ``sync_check`` tool share, so the engine's
internal ``untracked`` and ``unread`` keys reach neither. ``SyncRun.reads`` is what the
untracked-file check read, which the population and a second reader of the same run judge
instead of walking the scan paths again.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from beadloom.doc_sync import source_reach
from beadloom.doc_sync.engine import check_source_coverage, run_sync_check
from beadloom.doc_sync.sync_rows import public_row
from beadloom.infrastructure.db import open_db
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from sqlite3 import Connection

#: An engine row of an untracked file the index has not read, with both internal keys.
_ENGINE_ROW: dict[str, Any] = {
    "doc_path": "widgets.md",
    "code_path": "src/widgets/alpha.py",
    "ref_id": "widgets",
    "status": "stale",
    "reason": "untracked_files",
    "baseline": "index",
    "details": "panel.ts (owned by widgets); read 3 file(s) under src/widgets/",
    "untracked": "panel.ts (owned by widgets)",
    "unread": "panel.ts",
}


def test_a_published_row_carries_the_documented_keys_in_order() -> None:
    assert list(public_row(_ENGINE_ROW)) == [
        "status",
        "ref_id",
        "doc_path",
        "code_path",
        "reason",
        "baseline",
        "details",
    ]


def test_the_since_mode_publishes_no_baseline() -> None:
    assert "baseline" not in public_row(_ENGINE_ROW, with_baseline=False)


def test_a_row_without_details_or_reason_reads_the_defaults() -> None:
    row = {"doc_path": "a.md", "code_path": "a.py", "ref_id": "a", "status": "ok"}

    assert public_row(row) == {
        "status": "ok",
        "ref_id": "a",
        "doc_path": "a.md",
        "code_path": "a.py",
        "reason": "ok",
        "baseline": "index",
    }


@pytest.fixture()
def untracked(tmp_path: Path) -> Iterator[tuple[Path, Connection]]:
    """The two-pair node with an unindexed TypeScript file, and its index open."""
    root = project.build(tmp_path / "proj")
    project.write(root, f"{project.SOURCE}panel.ts", "export const panel = 1;\n")
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        yield root, conn
    finally:
        conn.close()


def _count_walks(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    walks: list[Path] = []
    walk = source_reach.scan_code_files

    def _counted(root: Path) -> list[str]:
        walks.append(root)
        return walk(root)

    monkeypatch.setattr(source_reach, "scan_code_files", _counted)
    return walks


def test_a_run_keeps_the_reads_its_verdict_was_taken_from(
    untracked: tuple[Path, Connection], monkeypatch: pytest.MonkeyPatch
) -> None:
    root, conn = untracked
    walks = _count_walks(monkeypatch)

    run = run_sync_check(conn, root)

    assert len(walks) == 1
    assert [read.ref_id for read in run.reads] == [project.REF_ID]
    assert run.read_of(project.REF_ID) == run.reads[0]
    assert run.read_of("nobody") is None
    assert (run.reach.files, run.reach.sources) == (3, 1)


def test_coverage_over_a_runs_reads_walks_nothing_and_finds_the_same_gaps(
    untracked: tuple[Path, Connection], monkeypatch: pytest.MonkeyPatch
) -> None:
    root, conn = untracked
    reads = run_sync_check(conn, root).reads
    walks = _count_walks(monkeypatch)

    reused = check_source_coverage(conn, root, reads=reads)

    assert walks == []
    assert reused == check_source_coverage(conn, root)
    assert reused[0]["untracked_files"] == [f"{project.SOURCE}panel.ts"]
