"""Steps for the scenarios of a file under a test root being a test wherever the root lies.

The feature is
`doc-sync/sync-check/a_file_under_a_test_root_is_a_test_wherever_the_root_lies.feature`.

BDL-083 S4, BDL-UX #366, ``beadloom-ba9w.30``. Every step runs the real commands through the
CLI, ``reindex`` and ``sync-check``, over a copy of the monorepo fixture taken from the
checkout the package under test ships from, changed as each Given says and committed.
"""

from __future__ import annotations

import json
import re
import sqlite3
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main
from tests.support.committed_project import git
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The spec files are TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios(
    "../../../doc-sync/sync-check/a_file_under_a_test_root_is_a_test_wherever_the_root_lies.feature"
)

DASHBOARD = "pages-dashboard"
ROOT = "frontend/src/pages/dashboard/e2e"
SPEC = f"{ROOT}/dashboard.spec.ts"
HELPER = f"{ROOT}/support/page.ts"

TESTS_ONLY = "shared-testing"
TESTS_ONLY_SOURCE = "frontend/src/shared/testing/"

FILE_HISTORY = "file-history"
PYTHON_TEST = "backend/src/file_history/test_entries.py"

_IDENTITY = ("-c", "user.name=Test", "-c", "user.email=test@example.invalid")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _write(root: Path, path: str, text: str) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def _commit_and_index(root: Path, message: str, *reindex: str) -> None:
    git(root, "add", "-A")
    git(root, *_IDENTITY, "commit", "-q", "-m", message)
    result = _cli(root, "reindex", *reindex)
    assert result.exit_code == 0, result.output


def _report(world: dict[str, Any]) -> dict[str, Any]:
    report: dict[str, Any] = json.loads(_cli(world["root"], "sync-check", "--json").stdout)
    return report


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": shipped_monorepo_checkout(tmp_path)}


@given("the monorepo fixture with a test root inside the dashboard page's source")
def _a_root_inside_a_source(world: dict[str, Any]) -> None:
    root = world["root"]
    config = root / ".beadloom" / "config.yml"
    text = config.read_text(encoding="utf-8")
    config.write_text(
        text.replace("roots: [backend/tests]", f"roots: [backend/tests, {ROOT}]"),
        encoding="utf-8",
    )
    graph = root / ".beadloom" / "_graph" / "frontend.yml"
    text = graph.read_text(encoding="utf-8")
    graph.write_text(
        text.replace(
            "    source: frontend/src/pages/dashboard/\n",
            f"    source: frontend/src/pages/dashboard/\n    tests:\n      - {SPEC}\n",
            1,
        ),
        encoding="utf-8",
    )
    _write(
        root,
        SPEC,
        "import { describe, it, expect } from 'vitest'\n"
        "import { openDashboard } from './support/page'\n"
        "describe('dashboard', () => {\n"
        "  it('opens', () => { expect(openDashboard()).toBe('dashboard') })\n"
        "})\n",
    )
    _write(root, HELPER, "export function openDashboard(): string { return 'dashboard' }\n")
    _commit_and_index(root, "a test root inside the dashboard page", "--full")


@given("the monorepo fixture with a node whose only file is a spec beside the code")
def _a_node_of_tests(world: dict[str, Any]) -> None:
    root = world["root"]
    graph = root / ".beadloom" / "_graph" / "frontend.yml"
    text = graph.read_text(encoding="utf-8")
    graph.write_text(
        text.replace(
            "edges:\n",
            f"  - ref_id: {TESTS_ONLY}\n"
            "    kind: component\n"
            '    summary: "The shared test helpers: a spec of the percentage"\n'
            f"    source: {TESTS_ONLY_SOURCE}\n"
            "    tags: [fsd-shared]\n"
            "    docs:\n"
            "      - docs/frontend/shared-testing.md\n"
            "edges:\n"
            f"  - src: {TESTS_ONLY}\n"
            "    dst: frontend\n"
            "    kind: part_of\n",
            1,
        ),
        encoding="utf-8",
    )
    _write(root, "docs/frontend/shared-testing.md", "# Shared testing\n\nA spec.\n")
    _write(
        root,
        f"{TESTS_ONLY_SOURCE}percent.spec.ts",
        "import { describe, it, expect } from 'vitest'\n"
        "describe('percent', () => { it('is whole', () => { expect(50).toBe(50) }) })\n",
    )
    _commit_and_index(root, "a node of tests only", "--full")


@given("the monorepo fixture with a Python test beside the file history's code")
def _a_python_test_beside(world: dict[str, Any]) -> None:
    root = world["root"]
    _write(
        root,
        PYTHON_TEST,
        "from file_history.entries import *  # noqa: F403\n\n\n"
        "def test_entries() -> None:\n    assert True\n",
    )
    _commit_and_index(root, "a Python test beside the code", "--full")


@given("sync-check has recorded its verdict over that tree")
def _a_first_check(world: dict[str, Any]) -> None:
    """The baseline a later edit is judged against: the verdict an adopter's Gate records."""
    _cli(world["root"], "sync-check")


@when("the spec and its helper under that root are edited and the index is rebuilt")
def _edit_under_the_root(world: dict[str, Any]) -> None:
    root = world["root"]
    for path in (SPEC, HELPER):
        with (root / path).open("a", encoding="utf-8") as handle:
            handle.write("// one more line\n")
    _commit_and_index(root, "an edit under the test root")


@then("sync-check exits 0")
def _exits_zero(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check")
    assert result.exit_code == 0, result.output


@then("no pair of the dashboard page names a file under the test root")
def _no_pair_under_the_root(world: dict[str, Any]) -> None:
    rows = [p for p in _report(world)["pairs"] if p["ref_id"] == DASHBOARD]
    assert rows
    assert not [p for p in rows if p["code_path"].startswith(f"{ROOT}/")]
    assert not [p for p in rows if ROOT in str(p.get("details", ""))]


@then("the spec under the test root is still bound to the dashboard page as its test")
def _spec_bound(world: dict[str, Any]) -> None:
    db = world["root"] / ".beadloom" / "beadloom.db"
    with sqlite3.connect(db) as conn:
        row = conn.execute("SELECT ref_id FROM test_files WHERE path = ?", (SPEC,)).fetchone()
    assert row == (DASHBOARD,)


@then("sync-check names the node unchecked because every file under it is a test")
def _unchecked_as_tests(world: dict[str, Any]) -> None:
    unchecked = {row["ref_id"]: row for row in _report(world)["unchecked"]}
    assert unchecked[TESTS_ONLY]["reason"] == "only_test_files"
    plain = _cli(world["root"], "sync-check").output
    line = next(ln for ln in plain.splitlines() if f"{TESTS_ONLY}:" in ln)
    assert re.search(r"every file under '[^']+' is a test", line), line
    assert "nested node" not in line


@then("no pair of the file history reads a missing module")
def _no_missing_module(world: dict[str, Any]) -> None:
    rows = [p for p in _report(world)["pairs"] if p["ref_id"] == FILE_HISTORY]
    assert rows
    assert not [p for p in rows if p.get("reason") == "missing_modules"], rows
