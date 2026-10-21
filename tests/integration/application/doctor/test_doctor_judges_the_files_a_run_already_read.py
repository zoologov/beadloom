"""Doctor's source-coverage check judges the files a sync-check of the same run read.

BDL-083 S4, ``beadloom-j93v``, from the pbi2 verdict on BDL-UX #375 (Minor 3). The Gate runs
sync-check and then doctor over one index and one tree; handed the sync-check's reads, the
doctor's source-coverage check reaches the same verdict without walking the scan paths again.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.doctor import run_checks
from beadloom.doc_sync import source_reach
from beadloom.doc_sync.engine import run_sync_check
from beadloom.infrastructure.db import open_db
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_doctor_over_a_runs_reads_walks_nothing_and_names_the_same_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = project.build(tmp_path / "proj")
    project.write(root, f"{project.SOURCE}panel.ts", "export const panel = 1;\n")
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        reads = run_sync_check(conn, root).reads
        walked = run_checks(conn, project_root=root)
        walks: list[Path] = []
        walk = source_reach.scan_code_files

        def _counted(at: Path) -> list[str]:
            walks.append(at)
            return walk(at)

        monkeypatch.setattr(source_reach, "scan_code_files", _counted)
        reused = run_checks(conn, project_root=root, source_reads=reads)
    finally:
        conn.close()

    assert walks == []
    coverage = [c for c in reused if c.name == "source_coverage"]
    assert coverage == [c for c in walked if c.name == "source_coverage"]
    assert any("panel.ts" in c.description for c in coverage)
