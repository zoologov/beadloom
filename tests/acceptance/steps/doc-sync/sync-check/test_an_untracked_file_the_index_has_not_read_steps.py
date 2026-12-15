"""Steps for `doc-sync/sync-check/an_untracked_file_the_index_has_not_read.feature`.

BDL-083 S4, BDL-UX #348, ``beadloom-js85``. Every step runs the real commands through the
CLI — ``reindex --full`` and ``sync-check`` — over a copy of the monorepo fixture taken from
the checkout the package under test ships from. The digest is a backend node, whose ``*.py``
directly in its source the coverage backstop reads from the disk before any reindex has
read them.
"""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra, and
#: the closing step reads the whole fixture's verdict.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../doc-sync/sync-check/an_untracked_file_the_index_has_not_read.feature")

DIGEST = "digest"
MODULE = "backend/src/digest/render.py"
REINDEX_FIRST = "run `beadloom reindex --full` first"
#: The details of the module's untracked_files rows: its name and its owner (BDL-UX #347).
DETAILS = f"render.py (owned by {DIGEST})"
#: The words every untracked_files remedy opens with, for this module.
_REMEDY_OPENS = f"pair {DETAILS} with"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("the monorepo fixture indexed and committed")
def _the_fixture(world: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@when("a module is added to the digest with no reindex")
def _an_unread_module(world: dict[str, Any]) -> None:
    root = world["root"]
    (root / MODULE).write_text(
        '"""A digest rendered as plain text."""\n\n\n'
        "def render_all(titles: list[str]) -> str:\n"
        '    return "\\n".join(titles)\n',
        encoding="utf-8",
    )
    # Committed, so the pair a reindex opens is compared with HEAD and reads fresh. The
    # document already names `render`, the module's stem, so it needs no edit.
    for args in (("add", "-A"), ("commit", "-q", "-m", "a module of the digest")):
        subprocess.run(  # noqa: S603
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],  # noqa: S607
            cwd=root,
            check=True,
            capture_output=True,
        )


@then("sync-check exits 2 over the digest's pairs for untracked_files")
def _untracked(world: dict[str, Any]) -> None:
    root = world["root"]
    assert _cli(root, "sync-check").exit_code == 2
    report = json.loads(_cli(root, "sync-check", "--json").stdout)
    rows = [p for p in report["pairs"] if p["ref_id"] == DIGEST and p["status"] == "stale"]
    assert rows
    # The details go on to state what the check read under the source (BDL-UX #375).
    assert {(row["reason"], row["details"].split("; read ")[0]) for row in rows} == {
        ("untracked_files", DETAILS)
    }


@then("the report tells the reader to run beadloom reindex --full before anything else")
def _reindex_first(world: dict[str, Any]) -> None:
    report = _cli(world["root"], "sync-check", "--report").output
    remedies = [
        line.split(_REMEDY_OPENS, 1)[1] for line in report.splitlines() if _REMEDY_OPENS in line
    ]
    assert remedies, report
    for remedy in remedies:
        assert REINDEX_FIRST in remedy
        assert remedy.index(REINDEX_FIRST) < remedy.index("annotate each file")


@then("after beadloom reindex --full sync-check exits 0")
def _cleared(world: dict[str, Any]) -> None:
    root = world["root"]
    assert _cli(root, "reindex", "--full").exit_code == 0
    result = _cli(root, "sync-check")
    assert result.exit_code == 0, result.output
