"""The untracked-file check reads every file the index would read (BDL-UX #375).

``beadloom-m9b6``, the owner's ruling of 2026-10-21. The check listed the ``*.py`` directly in
a node's source directory, so a file of another language, or one a folder deeper, was in no
row until a reindex read it. It now reads every extension the index reads at any depth under
the source; whose file it is follows #347 and tests stay out by #349 and #366. Each row's
details and the run's reach state what was read, so a reader can see the population.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from click.testing import CliRunner

from beadloom.application.reindex import reindex
from beadloom.doc_sync.engine import content_remedy, run_sync_check
from beadloom.infrastructure.db import open_db
from beadloom.infrastructure.scan_paths import CODE_EXTENSIONS
from beadloom.services.cli import main
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from pathlib import Path

#: How the details and the reach name the extensions and the depth.
_READ_IN = f"{len(CODE_EXTENSIONS)} extension(s), depth unlimited"


def _untracked(root: Path) -> list[dict[str, Any]]:
    return [row for row in project.verdicts(root) if row.get("reason") == "untracked_files"]


def _reach(root: Path) -> Any:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        return run_sync_check(conn, root).reach
    finally:
        conn.close()


def test_a_file_of_another_language_is_untracked_before_a_reindex(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.write(root, f"{project.SOURCE}panel.ts", "export const panel = 1;\n")

    rows = _untracked(root)

    assert len(rows) == len(project.MODULES)
    for row in rows:
        assert row["details"] == (
            f"panel.ts (owned by {project.REF_ID}); "
            f"read 3 file(s) under {project.SOURCE}, {_READ_IN}"
        )


def test_a_module_a_folder_deeper_is_untracked_before_a_reindex(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.write(root, f"{project.SOURCE}render/plain.py", "def plain():\n    pass\n")

    rows = _untracked(root)

    assert rows
    assert {row["details"].split(";")[0] for row in rows} == {
        f"plain.py (owned by {project.REF_ID})"
    }


def test_a_file_the_index_does_not_read_is_no_untracked_file(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.write(root, f"{project.SOURCE}notes.md", "# notes\n")
    project.write(root, f"{project.SOURCE}fixtures/data.json", "{}\n")

    assert _untracked(root) == []


def test_the_remedy_names_the_files_and_not_the_population(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.write(root, f"{project.SOURCE}panel.ts", "export const panel = 1;\n")

    for row in _untracked(root):
        assert content_remedy(row).startswith(
            f"pair panel.ts (owned by {project.REF_ID}) with {project.DOC_PATH}: "
            "run `beadloom reindex --full` first"
        )


def test_the_reach_counts_the_files_read_under_every_source(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.write(root, f"{project.SOURCE}render/plain.py", "def plain():\n    pass\n")

    reach = _reach(root)

    assert (reach.files, reach.sources, reach.extensions) == (3, 1, len(CODE_EXTENSIONS))
    assert reach.sentence() == f"3 file(s) under 1 source(s), {_READ_IN}"


def test_the_reach_is_the_same_before_and_after_a_reindex(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.write(root, f"{project.SOURCE}render/plain.py", "def plain():\n    pass\n")
    before = _reach(root)

    reindex(root)

    assert _reach(root) == before


def test_the_json_summary_states_what_the_check_read(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")

    result = CliRunner().invoke(main, ["sync-check", "--json", "--project", str(root)])

    assert json.loads(result.stdout)["summary"]["untracked_check"] == {
        "files": 2,
        "sources": 1,
        "extensions": len(CODE_EXTENSIONS),
        "depth": "unlimited",
    }
