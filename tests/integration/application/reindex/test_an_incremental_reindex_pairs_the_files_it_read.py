"""An incremental reindex pairs the files this run read, as a fresh index does (BDL-UX #348).

``beadloom-js85``. A node's files are read from ``file_index``, and the incremental path
rebuilt ``sync_state`` BEFORE it wrote this run's changes into ``file_index``: a file added
under a node's source got no pair, so ``sync-check`` read ``untracked_files`` on every pair of
the node, and only ``reindex --full`` (which writes ``file_index`` first) cleared it. A file
deleted kept a pair until the next run. The cases compare the pairs an incremental reindex
leaves with the pairs a fresh index of a copy of the same tree holds.
"""

from __future__ import annotations

import shutil
import sqlite3
from typing import TYPE_CHECKING

from beadloom.application.reindex import incremental_reindex, reindex
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from pathlib import Path

#: A module one directory below the node's source: only ``file_index`` makes it the node's,
#: since the coverage backstop reads from the disk only the ``*.py`` directly in the source.
DEEP = f"{project.SOURCE}sub/gamma.py"
#: Index files a copy for a fresh index leaves behind.
_INDEX_FILES = ("beadloom.db", "beadloom.db-wal", "beadloom.db-shm", "beadloom.db-journal")


def _pairs(root: Path) -> set[tuple[str, str]]:
    conn = sqlite3.connect(root / ".beadloom" / "beadloom.db")
    try:
        rows = conn.execute("SELECT doc_path, code_path FROM sync_state").fetchall()
    finally:
        conn.close()
    return {(str(doc), str(code)) for doc, code in rows}


def _fresh_pairs(root: Path, workdir: Path) -> set[tuple[str, str]]:
    """The pairs a fresh index of a copy of *root*'s tree holds."""
    copy = workdir / "fresh"
    shutil.copytree(root, copy)
    for name in _INDEX_FILES:
        (copy / ".beadloom" / name).unlink(missing_ok=True)
    reindex(copy)
    return _pairs(copy)


def _untracked(root: Path) -> list[dict[str, object]]:
    return [row for row in project.verdicts(root) if row.get("reason") == "untracked_files"]


def test_a_file_added_below_a_source_is_paired_by_an_incremental_reindex(
    tmp_path: Path,
) -> None:
    root = project.build(tmp_path / "proj")
    project.write(root, DEEP, "def gamma():\n    pass\n")

    incremental_reindex(root)

    assert (project.DOC_PATH, DEEP) in _pairs(root)
    assert _untracked(root) == []


def test_a_file_deleted_leaves_no_pair_after_an_incremental_reindex(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    (root / f"{project.SOURCE}beta.py").unlink()
    project.write(root, f"docs/{project.DOC_PATH}", project.document_naming("alpha"))

    incremental_reindex(root)

    assert {code for _doc, code in _pairs(root)} == {f"{project.SOURCE}alpha.py"}


def test_an_incremental_reindex_holds_the_pairs_a_fresh_index_holds(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.write(root, DEEP, "def gamma():\n    pass\n")
    (root / f"{project.SOURCE}beta.py").unlink()
    project.write(root, f"docs/{project.DOC_PATH}", project.document_naming("alpha"))

    incremental_reindex(root)

    assert _pairs(root) == _fresh_pairs(root, tmp_path)
