"""The reindex reads symbols from the files the index's one walk names (BDL-UX #376).

``beadloom-gzla``, from the review ``beadloom-pbi2`` (minor 2). ``file_index`` was filled from
``infrastructure.scan_paths.scan_code_files`` since BDL-UX #375, while the walk that fills
``code_symbols`` walked each scan path itself with the same list. The two agreed while nothing
told them apart, and a skip rule added to the one walk would have split them again. Two scan
paths that overlap are one case that told them apart already: the second walk read a file
under both twice and recorded each of its symbols twice.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.reindex import indexing, reindex
from beadloom.infrastructure.db import open_db
from beadloom.infrastructure.scan_paths import scan_code_files

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _project(root: Path, scan_paths: str) -> Path:
    _write(root, ".beadloom/config.yml", f"scan_paths:\n{scan_paths}")
    _write(root, ".beadloom/_graph/graph.yml", "nodes: []\n")
    _write(root, "src/app/core.py", "def run():\n    return 1\n")
    _write(root, "src/app/tools/build.py", "def build():\n    return 1\n")
    return root


def _symbol_rows(root: Path) -> list[tuple[str, str]]:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        rows = conn.execute(
            "SELECT file_path, symbol_name FROM code_symbols ORDER BY file_path, symbol_name"
        ).fetchall()
    finally:
        conn.close()
    return [(str(path), str(name)) for path, name in rows]


def test_the_symbols_are_read_from_the_files_the_walk_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _project(tmp_path, "- src\n")
    named = ["src/app/core.py"]
    monkeypatch.setattr(indexing, "scan_code_files", lambda _root: named, raising=False)

    reindex(root)

    assert {path for path, _name in _symbol_rows(root)} == set(named)


def test_a_file_under_two_scan_paths_is_read_once(tmp_path: Path) -> None:
    root = _project(tmp_path, "- src\n- src/app\n")

    reindex(root)

    rows = _symbol_rows(root)
    assert rows == sorted(set(rows))
    assert {path for path, _name in rows} == set(scan_code_files(root))
