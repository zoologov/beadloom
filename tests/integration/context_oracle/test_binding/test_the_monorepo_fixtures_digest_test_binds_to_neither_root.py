"""The entry's own Command on the monorepo fixture: ``reindex``, then ``ctx <node> --json`` (#339).

Bead ``beadloom-5xrz``. On the S3 version the fixture's
``backend/tests/unit/digest/test_sections.py`` was recorded as
``unit | application-digest | mirror``, ``ctx application-digest --json`` named it, and the
rebuild printed no warning, although ``backend/src/digest/sections.py`` exists beside
``backend/src/application/digest/sections.py``. Both module files exist, so the module-file
rule singles out no root: the file binds to none, and the rebuild names both.

The finding set this moves — the row's node and placement, the node's test list and the
rebuild's warnings — is asserted here through the commands, so each case was red on the S3
version by assertion.
"""

from __future__ import annotations

import json
import sqlite3
from typing import TYPE_CHECKING

from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support.monorepo_fixture import monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

TEST = "backend/tests/unit/digest/test_sections.py"
SHALLOW = "backend/src/digest/sections.py"
DEEP = "backend/src/application/digest/sections.py"


def _run(root: Path, *args: str) -> str:
    result = CliRunner().invoke(main, [*args, "--project", str(root)])
    assert result.exit_code == 0, result.output
    return result.output


def _row(root: Path) -> tuple[str | None, str]:
    with sqlite3.connect(root / ".beadloom" / "beadloom.db") as conn:
        (ref_id, placement) = conn.execute(
            "SELECT ref_id, placement FROM test_files WHERE path = ?", (TEST,)
        ).fetchone()
    return ref_id, placement


class TestTheEntrysCommand:
    def test_the_rebuild_records_the_test_bound_to_no_node(self, tmp_path: Path) -> None:
        root = monorepo_checkout(tmp_path)
        _run(root, "reindex")

        assert _row(root) == (None, "unowned")

    def test_neither_node_names_the_test(self, tmp_path: Path) -> None:
        root = monorepo_checkout(tmp_path)
        _run(root, "reindex")

        named = {
            ref_id: json.loads(_run(root, "ctx", ref_id, "--json"))["tests"]["test_files"]
            for ref_id in ("digest", "application-digest")
        }

        assert named == {"digest": [], "application-digest": []}

    def test_the_rebuild_names_both_resolutions(self, tmp_path: Path) -> None:
        root = monorepo_checkout(tmp_path)

        output = " ".join(_run(root, "reindex").split())

        assert (
            f"Test file '{TEST}' mirrors 2 code paths, one under each of 2 roots: {DEEP} and "
            f"{SHALLOW}."
        ) in output

    def test_an_incremental_rebuild_names_them_again(self, tmp_path: Path) -> None:
        root = monorepo_checkout(tmp_path)
        _run(root, "reindex")
        entries = root / "backend" / "src" / "file_history" / "entries.py"
        before = entries.read_text(encoding="utf-8")
        entries.write_text(f"{before}\n# touched\n", encoding="utf-8")

        output = " ".join(_run(root, "reindex").split())

        assert f"Test file '{TEST}' mirrors 2 code paths" in output
