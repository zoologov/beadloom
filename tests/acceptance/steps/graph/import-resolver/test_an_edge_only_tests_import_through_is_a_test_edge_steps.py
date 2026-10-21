"""Steps for `graph/import-resolver/an_edge_only_tests_import_through_is_a_test_edge.feature`.

BDL-083 S4, BDL-UX #338, ``beadloom-rq15``. Every step runs the real commands through the
CLI — ``reindex``, ``export``, ``ctx``, ``why`` and ``graph`` — over a copy of the monorepo
fixture taken from the checkout the package under test ships from. The fixture declares
``tests.beside_code: true``; ``frontend/src/app/styles/base.spec.ts`` is the only file that
imports the metric entity from the app styles' node.
"""

from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.package_under_test import SHIPPED_FROM

if TYPE_CHECKING:
    from pathlib import Path

#: The spec files and their code are TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../graph/import-resolver/an_edge_only_tests_import_through_is_a_test_edge.feature")

#: The suffix a fixture file named like one of this repository's tests is stored under.
_STORED_SUFFIX = ".fixture"
STYLES_CODE = "frontend/src/app/styles/base.ts"
NEW_SPEC = "frontend/src/widgets/kpi-panel/ui/KpiColour.spec.ts"


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _commit(root: Path, message: str) -> None:
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", message)


def _copy_fixture(root: Path) -> None:
    shutil.copytree(SHIPPED_FROM / "tests" / "fixtures" / "monorepo", root)
    for stored in sorted(root.rglob(f"*{_STORED_SUFFIX}")):
        stored.rename(stored.with_name(stored.name.removesuffix(_STORED_SUFFIX)))


def _test_edges(root: Path) -> set[tuple[str, str]]:
    """The ``(src, dst)`` of every edge the index records as from tests."""
    with sqlite3.connect(root / ".beadloom" / "beadloom.db") as conn:
        rows = conn.execute("SELECT src_ref_id, dst_ref_id FROM edges WHERE from_tests = 1")
        return {(str(src), str(dst)) for src, dst in rows}


def _edge_from_tests(root: Path, src: str, dst: str) -> int:
    with sqlite3.connect(root / ".beadloom" / "beadloom.db") as conn:
        row = conn.execute(
            "SELECT from_tests FROM edges WHERE src_ref_id = ? AND dst_ref_id = ? "
            "AND kind = 'depends_on'",
            (src, dst),
        ).fetchone()
    assert row is not None, f"no depends_on edge {src} -> {dst}"
    return int(row[0])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "project", "tmp": tmp_path}


@given("the monorepo fixture indexed and committed")
def _the_fixture(world: dict[str, Any]) -> None:
    root = world["root"]
    _copy_fixture(root)
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    _commit(root, "the fixture")
    result = _cli(root, "reindex", "--full")
    assert result.exit_code == 0, result.output


@when("the app styles' code imports the metric entity too and the index is updated")
def _code_imports_too(world: dict[str, Any]) -> None:
    root = world["root"]
    code = root / STYLES_CODE
    code.write_text(
        "import { onTarget } from '@/entities/metric'\n\n"
        + code.read_text(encoding="utf-8")
        + "\nexport const onTargetOf = onTarget\n",
        encoding="utf-8",
    )
    _commit(root, "the styles read the metric")
    result = _cli(root, "reindex")
    assert result.exit_code == 0, result.output


@when("a new spec file beside the KPI panel imports the app styles and the index is updated")
def _new_spec(world: dict[str, Any]) -> None:
    root = world["root"]
    (root / NEW_SPEC).write_text(
        "import { expect, it } from 'vitest'\n\n"
        "import { metricColour } from '@/app/styles'\n\n"
        "it('draws a met metric in the ok colour', () => {\n"
        "  expect(metricColour(true)).toBe('var(--ok)')\n"
        "})\n",
        encoding="utf-8",
    )
    _commit(root, "a spec of the panel's colour")
    result = _cli(root, "reindex")
    assert result.exit_code == 0, result.output


@then(parsers.parse("the edge from {src} to {dst} is recorded as from tests"))
def _from_tests(world: dict[str, Any], src: str, dst: str) -> None:
    assert _edge_from_tests(world["root"], src, dst) == 1


@then(parsers.parse("the edge from {src} to {dst} is recorded as from code"))
def _from_code(world: dict[str, Any], src: str, dst: str) -> None:
    assert _edge_from_tests(world["root"], src, dst) == 0


@then("a full reindex of the same tree records the same edges from tests")
def _full_agrees(world: dict[str, Any]) -> None:
    root = world["root"]
    incremental = _test_edges(root)
    fresh = world["tmp"] / "fresh"
    shutil.copytree(root, fresh, ignore=shutil.ignore_patterns("beadloom.db*"))
    result = _cli(fresh, "reindex", "--full")
    assert result.exit_code == 0, result.output
    assert _test_edges(fresh) == incremental
    assert ("widgets-kpi-panel", "app-styles") in incremental


def _export_edge(world: dict[str, Any], src: str, dst: str) -> dict[str, Any]:
    result = _cli(world["root"], "export")
    assert result.exit_code == 0, result.output
    edges = json.loads(result.stdout)["edges"]
    found = [e for e in edges if (e["src"], e["dst"], e["kind"]) == (src, dst, "depends_on")]
    assert len(found) == 1, found
    return dict(found[0])


@then(parsers.parse("the export's edge from {src} to {dst} carries from_tests true"))
def _export_marked(world: dict[str, Any], src: str, dst: str) -> None:
    assert _export_edge(world, src, dst).get("from_tests") is True


@then(parsers.parse("the export's edge from {src} to {dst} carries no from_tests"))
def _export_unmarked(world: dict[str, Any], src: str, dst: str) -> None:
    assert "from_tests" not in _export_edge(world, src, dst)


@then("ctx, why and graph each mark the edge from app-styles to entities-metric as from tests")
def _readers_mark(world: dict[str, Any]) -> None:
    root = world["root"]
    wanted = ("app-styles", "entities-metric", "depends_on")

    ctx = json.loads(_cli(root, "ctx", "app-styles", "--json").stdout)
    ctx_edges = [e for e in ctx["graph"]["edges"] if (e["src"], e["dst"], e["kind"]) == wanted]
    assert [e.get("from_tests") for e in ctx_edges] == [True]

    graph = json.loads(_cli(root, "graph", "--json").stdout)
    graph_edges = [e for e in graph["edges"] if (e["src"], e["dst"], e["kind"]) == wanted]
    assert [e.get("from_tests") for e in graph_edges] == [True]

    why = json.loads(_cli(root, "why", "app-styles", "--json").stdout)
    upstream = [n for n in why["upstream"] if n["ref_id"] == "entities-metric"]
    assert [n.get("edge_from_tests") for n in upstream] == [True]
    panel = json.loads(_cli(root, "why", "widgets-kpi-panel", "--json").stdout)
    assert all("edge_from_tests" not in n for n in panel["upstream"])
