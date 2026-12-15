"""The code files the index reads: every extension it reads, at any depth, under a scan path.

BDL-083 S4, BDL-UX #375, ``beadloom-m9b6``. The untracked-file check of ``sync-check`` reads
the files the index would read, so a file added since the last reindex is judged as the
reindex will judge it. Both read one walk and one list of extensions, both kept here, so the
check cannot read a set the index does not: the last test pins the two against a real
reindex rather than against a list written out a second time.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.reindex import reindex
from beadloom.application.reindex.models import _CODE_EXTENSIONS
from beadloom.infrastructure.db import open_db
from beadloom.infrastructure.scan_paths import CODE_EXTENSIONS, scan_code_files

if TYPE_CHECKING:
    from pathlib import Path


def _write(root: Path, rel: str, text: str = "x = 1\n") -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _project(root: Path) -> Path:
    _write(root, ".beadloom/config.yml", "scan_paths:\n- backend/src\n- frontend/src\n")
    _write(root, "backend/src/digest/sections.py")
    _write(root, "backend/src/digest/render/plain.py")
    _write(root, "frontend/src/entities/metric/model/format.ts", "export const a = 1;\n")
    _write(root, "frontend/src/widgets/Panel.vue", "<template><div/></template>\n")
    _write(root, "frontend/src/widgets/notes.md", "# notes\n")
    _write(root, "frontend/src/widgets/data.json", "{}\n")
    _write(root, "scripts/release.py")
    return root


def test_the_index_and_the_check_read_one_list_of_extensions() -> None:
    assert _CODE_EXTENSIONS is CODE_EXTENSIONS
    assert {".py", ".ts", ".vue", ".go", ".java"} <= CODE_EXTENSIONS


def test_every_extension_is_read_at_any_depth_under_a_scan_path(tmp_path: Path) -> None:
    root = _project(tmp_path)

    assert scan_code_files(root) == [
        "backend/src/digest/render/plain.py",
        "backend/src/digest/sections.py",
        "frontend/src/entities/metric/model/format.ts",
        "frontend/src/widgets/Panel.vue",
    ]


def test_a_scan_path_that_is_not_on_disk_reads_nothing(tmp_path: Path) -> None:
    _write(tmp_path, ".beadloom/config.yml", "scan_paths:\n- lib\n")

    assert scan_code_files(tmp_path) == []


def test_the_walk_reads_exactly_the_code_files_the_index_records(tmp_path: Path) -> None:
    root = _project(tmp_path)
    _write(root, ".beadloom/_graph/graph.yml", "nodes: []\n")

    reindex(root)

    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        recorded = {
            str(row[0]) for row in conn.execute("SELECT path FROM file_index WHERE kind = 'code'")
        }
    finally:
        conn.close()
    assert recorded - {p for p in recorded if p.startswith("__")} == set(scan_code_files(root))
