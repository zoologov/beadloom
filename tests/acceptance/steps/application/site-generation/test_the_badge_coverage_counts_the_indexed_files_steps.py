"""Steps for the feature whose badge coverage figure counts the files the index holds.

The feature file is
`application/site-generation/the_badge_coverage_counts_the_indexed_files.feature`.

BDL-083 S4, BDL-UX #413, ``beadloom-ect0``. Every step runs the real commands through the CLI —
``reindex`` and ``docs site`` — over :mod:`tests.support.every_verdict_project`, and the figure
is read from the page the portal publishes and held against the files the index holds.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../application/site-generation/the_badge_coverage_counts_the_indexed_files.feature"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a project holding one node in each verdict sync-check prints")
def _the_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@given("a node whose code is Vue and TypeScript a folder below its source documents a page")
def _a_non_python_node(world: dict[str, Any]) -> None:
    world["non_python"] = project.add_non_python_node(world["root"])


@given("the project is reindexed, as the missing pair's remedy says")
def _reindexed(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "reindex")
    assert result.exit_code == 0, result.output


@when("the project's portal is generated")
def _generate(world: dict[str, Any]) -> None:
    site: Path = world["workdir"] / "site"
    result = _cli(world["root"], "docs", "site", "--out", str(site))
    assert result.exit_code == 0, result.output
    world["site"] = site


def _badge(world: dict[str, Any], ref_id: str) -> str:
    """The badge on the published copy of *ref_id*'s document."""
    text = (world["site"] / "docs" / project.doc_path(ref_id)).read_text(encoding="utf-8")
    start, end = "<!-- beadloom:badge-start -->", "<!-- beadloom:badge-end -->"
    assert start in text, text
    return text.split(start, 1)[1].split(end, 1)[0]


def _indexed_under(root: Path, source: str) -> list[str]:
    """The code files the index holds under *source*."""
    conn = sqlite3.connect(root / ".beadloom" / "beadloom.db")
    try:
        rows = conn.execute(
            "SELECT path FROM file_index WHERE kind = 'code' AND path LIKE ? ORDER BY path",
            (f"{source}%",),
        ).fetchall()
    finally:
        conn.close()
    return [str(row[0]) for row in rows]


@then(
    parsers.parse(
        "the non-Python node's badge counts the {count:d} files the index holds under its source"
    )
)
def _the_non_python_badge(world: dict[str, Any], count: int) -> None:
    ref_id: str = world["non_python"]
    indexed = _indexed_under(world["root"], f"src/{ref_id}/")
    assert indexed == sorted(project.NON_PYTHON_FILES), indexed
    assert len(indexed) == count
    badge = _badge(world, ref_id)
    expected = f"coverage 100% — {count} of {count} indexed files documented (`{ref_id}`)"
    assert expected in badge, badge


@then(parsers.parse('the badge of the node in ok reads "{phrase}"'))
def _the_ok_badge(world: dict[str, Any], phrase: str) -> None:
    ref_id = project.REFS["ok"]
    badge = _badge(world, ref_id)
    assert f"{phrase} (`{ref_id}`)" in badge, badge
