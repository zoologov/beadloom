"""``sync-check --since`` names a narrowed population in its lead, and keeps its JSON shape.

BDL-083 S4, BDL-UX #412, ``beadloom-vb4b``. ``--since`` runs no untracked-file check, so its
closing line states no reach; its lead still says when ``--ref`` narrowed the rows it counts.
Its ``--json`` shape is a fixed contract (``tests/test_sync_since.py``), so the ``scope`` key the
stored-baseline mode gained is not added to it.
"""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING, Any

from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


def _committed(tmp_path: Path) -> Path:
    root = project.build(tmp_path / "proj")
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n", encoding="utf-8")
    _git(root, "add", "--", ".gitignore", ".beadloom/_graph", "src", "docs")
    _git(root, "commit", "-q", "-m", "baseline")
    return root


def _closing_line(output: str) -> str:
    (line,) = [line for line in output.splitlines() if line.startswith("Sync check")]
    return line


def test_a_since_run_narrowed_by_ref_names_the_ref_in_its_lead(tmp_path: Path) -> None:
    root = _committed(tmp_path)

    line = _closing_line(_cli(root, "sync-check", "--since", "HEAD", "--ref", "steady").output)

    assert line.startswith("Sync check of steady: "), line
    assert "untracked check read" not in line, line


def test_a_since_run_over_the_project_keeps_the_whole_project_lead(tmp_path: Path) -> None:
    root = _committed(tmp_path)

    line = _closing_line(_cli(root, "sync-check", "--since", "HEAD").output)

    assert line.startswith("Sync check: "), line


def test_a_since_run_keeps_its_json_shape(tmp_path: Path) -> None:
    root = _committed(tmp_path)

    result = _cli(root, "sync-check", "--since", "HEAD", "--ref", "steady", "--json")

    assert set(json.loads(result.stdout)["summary"]) == {"total", "ok", "stale"}
