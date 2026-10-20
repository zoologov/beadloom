"""Steps for `application/reindex/an_incremental_reindex_pairs_the_files_it_read.feature`.

BDL-083 S4, BDL-UX #348, ``beadloom-js85``. Every step runs the real commands through the
CLI — ``reindex`` and ``sync-check`` — over a copy of the monorepo fixture taken from the
checkout the package under test ships from. The metric entity is the node the entry was
measured on.
"""

from __future__ import annotations

import json
import sqlite3
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The metric entity's code is TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../application/reindex/an_incremental_reindex_pairs_the_files_it_read.feature")

METRIC = "entities-metric"
METRIC_DOC = "docs/frontend/entities-metric.md"
MODULE = "frontend/src/entities/metric/model/format.ts"
SPEC = "frontend/src/entities/metric/model/metric.spec.ts"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _commit(root: Path, message: str) -> None:
    for args in (("add", "-A"), ("commit", "-q", "-m", message)):
        subprocess.run(  # noqa: S603
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],  # noqa: S607
            cwd=root,
            check=True,
            capture_output=True,
        )


def _append(root: Path, rel: str, text: str) -> None:
    with (root / rel).open("a", encoding="utf-8") as handle:
        handle.write(text)


def _pairs(root: Path, ref_id: str) -> list[dict[str, Any]]:
    report = json.loads(_cli(root, "sync-check", "--json").stdout)
    return [pair for pair in report["pairs"] if pair["ref_id"] == ref_id]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("the monorepo fixture indexed and committed")
def _the_fixture(world: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@when("a module is added to the metric entity, its document names it, and the index is rebuilt")
def _a_module(world: dict[str, Any]) -> None:
    root = world["root"]
    (root / MODULE).write_text(
        "import type { Metric } from './metric'\n\n"
        "export function formatMetric(metric: Metric): string {\n"
        "  return `${metric.name} ${metric.value}/${metric.target}`\n}\n",
        encoding="utf-8",
    )
    _append(root, METRIC_DOC, "- `formatMetric`: the metric as one line of text.\n")
    _commit(root, "a module of the metric entity")
    assert _cli(root, "reindex").exit_code == 0


@when("a spec file is added beside the metric entity's model and the index is rebuilt")
def _a_spec(world: dict[str, Any]) -> None:
    root = world["root"]
    (root / SPEC).write_text(
        "import { expect, it } from 'vitest'\n\nimport { onTarget } from './metric'\n\n"
        "it('holds a metric at its target as on target', () => {\n"
        "  expect(onTarget({ name: 'uploads', value: 10, target: 10 })).toBe(true)\n})\n",
        encoding="utf-8",
    )
    _append(root, METRIC_DOC, "\nThe metric's spec file sits beside its model.\n")
    _commit(root, "a spec file of the metric entity")
    assert _cli(root, "reindex").exit_code == 0


@then("sync-check exits 0")
def _exits_zero(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check")
    assert result.exit_code == 0, result.output


@then("a pair of the metric entity's document holds the new module")
def _module_paired(world: dict[str, Any]) -> None:
    assert MODULE in {pair["code_path"] for pair in _pairs(world["root"], METRIC)}


@then("no pair and no untracked file of the metric entity names the spec file")
def _spec_unpaired(world: dict[str, Any]) -> None:
    rows = _pairs(world["root"], METRIC)
    assert rows
    assert not [pair for pair in rows if pair["code_path"] == SPEC]
    assert not [pair for pair in rows if "metric.spec.ts" in str(pair.get("details", ""))]


@then("the spec file is bound to the metric entity as its test")
def _spec_bound(world: dict[str, Any]) -> None:
    db = world["root"] / ".beadloom" / "beadloom.db"
    with sqlite3.connect(db) as conn:
        row = conn.execute("SELECT ref_id FROM test_files WHERE path = ?", (SPEC,)).fetchone()
    assert row == (METRIC,)
