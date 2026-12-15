"""Steps for `doc-sync/sync-check/every_file_the_index_reads_is_read_before_a_reindex.feature`.

BDL-083 S4, BDL-UX #375, ``beadloom-m9b6``. Every step runs the real commands through the
CLI — ``reindex --full`` and ``sync-check`` — over a copy of the monorepo fixture taken from
the checkout the package under test ships from. Each new file is committed, so a pair a
reindex opens for it is compared with HEAD and reads fresh: the only thing that can make a
row stale before the reindex is the untracked-file check.
"""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios(
    "../../../doc-sync/sync-check/every_file_the_index_reads_is_read_before_a_reindex.feature"
)

METRIC = "entities-metric"
METRIC_SOURCE = "frontend/src/entities/metric/"
TS_FILE = "frontend/src/entities/metric/model/format.ts"
SPEC_FILE = "frontend/src/entities/metric/model/metric.spec.ts"
DIGEST = "digest"
PY_FILE = "backend/src/digest/render/plain.py"
#: How many extensions the index reads, which is the number the check states it read in.
_EXTENSIONS = "20 extension(s)"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _commit(root: Path, path: str, text: str) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    for args in (("add", "--", path), ("commit", "-q", "-m", f"add {path}")):
        subprocess.run(  # noqa: S603
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],  # noqa: S607
            cwd=root,
            check=True,
            capture_output=True,
        )


def _stale_rows(root: Path, ref_id: str) -> list[dict[str, Any]]:
    report = json.loads(_cli(root, "sync-check", "--json").stdout)
    return [p for p in report["pairs"] if p["ref_id"] == ref_id and p["status"] == "stale"]


def _population_line(root: Path) -> str:
    output = _cli(root, "sync-check").output
    return next(line for line in output.splitlines() if line.startswith("Sync check: "))


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("the monorepo fixture indexed and committed")
def _the_fixture(world: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    assert _cli(root, "reindex", "--full").exit_code == 0
    assert _cli(root, "sync-check").exit_code == 0
    world["root"] = root


@when("a TypeScript file is committed under the metric entity's model folder with no reindex")
def _a_typescript_file(world: dict[str, Any]) -> None:
    _commit(
        world["root"],
        TS_FILE,
        "export function formatMetric(value: number): string {\n  return value.toFixed(1);\n}\n",
    )


@when("a Python module is committed in a subdirectory of the digest with no reindex")
def _a_nested_module(world: dict[str, Any]) -> None:
    _commit(
        world["root"],
        PY_FILE,
        '"""A digest rendered as plain text."""\n\n\n'
        "def render_plain(titles: list[str]) -> str:\n"
        '    return "\\n".join(titles)\n',
    )


@when("a test is committed beside the metric entity's model with no reindex")
def _a_test_beside_the_code(world: dict[str, Any]) -> None:
    _commit(
        world["root"],
        SPEC_FILE,
        "import { describe, it } from 'vitest';\n\n"
        "describe('metric', () => { it('holds', () => {}); });\n",
    )


@then("sync-check exits 2 with the metric entity's pairs untracked for format.ts")
def _typescript_untracked(world: dict[str, Any]) -> None:
    root = world["root"]
    assert _cli(root, "sync-check").exit_code == 2
    rows = _stale_rows(root, METRIC)
    assert rows
    assert {row["reason"] for row in rows} == {"untracked_files"}
    assert all(row["details"].startswith(f"format.ts (owned by {METRIC})") for row in rows)


@then("the untracked details state the 3 file(s) read under the metric entity's source")
def _details_state_what_was_read(world: dict[str, Any]) -> None:
    rows = _stale_rows(world["root"], METRIC)
    expected = f"read 3 file(s) under {METRIC_SOURCE}, {_EXTENSIONS}, depth unlimited"
    assert all(expected in row["details"] for row in rows), rows


@then("sync-check exits 2 with the digest's pairs untracked for plain.py")
def _nested_module_untracked(world: dict[str, Any]) -> None:
    root = world["root"]
    assert _cli(root, "sync-check").exit_code == 2
    rows = _stale_rows(root, DIGEST)
    assert rows
    assert {row["reason"] for row in rows} == {"untracked_files"}
    assert all(row["details"].startswith(f"plain.py (owned by {DIGEST})") for row in rows)


@then("sync-check exits 0")
def _clean(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check")
    assert result.exit_code == 0, result.output


@then(parsers.parse("the population line states the {count:d} file(s) the untracked check read"))
def _population_states_the_files(world: dict[str, Any], count: int) -> None:
    line = _population_line(world["root"])
    expected = f"untracked check read: {count} file(s) under 11 source(s), {_EXTENSIONS}"
    assert f"{expected}, depth unlimited" in line, line


@then("after beadloom reindex --full both files are paired and sync-check exits 0")
def _paired_after_reindex(world: dict[str, Any]) -> None:
    root = world["root"]
    assert _cli(root, "reindex", "--full").exit_code == 0
    result = _cli(root, "sync-check")
    assert result.exit_code == 0, result.output
    report = json.loads(_cli(root, "sync-check", "--json").stdout)
    paired = {p["code_path"] for p in report["pairs"] if p["status"] == "ok"}
    assert {TS_FILE, PY_FILE} <= paired
