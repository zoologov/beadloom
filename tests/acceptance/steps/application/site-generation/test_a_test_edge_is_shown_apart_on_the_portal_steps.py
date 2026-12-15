"""Steps for `application/site-generation/a_test_edge_is_shown_apart_on_the_portal.feature`.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``. The portal is generated
through the CLI, ``beadloom docs site``, over a copy of the monorepo fixture whose one test
edge is ``app-styles -> entities-metric`` (only ``base.spec.ts`` imports the metric entity).
The data file is what the viewer reads; a node page is the generated node document.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then

from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The spec files and their code are TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../application/site-generation/a_test_edge_is_shown_apart_on_the_portal.feature")

#: The site's published copy of the architecture view, under the site root.
_VIEW_DATA = "public/architecture.data.json"


def _cli(root: Path, *args: str) -> str:
    result: Any = CliRunner().invoke(main, [*args, "--project", str(root)])
    assert result.exit_code == 0, result.output
    return str(result.stdout)


def _section(page: str, heading: str) -> list[str]:
    """The lines under the ``##`` *heading* up to the next ``##`` heading."""
    lines = page.splitlines()
    if heading not in lines:
        return []
    section: list[str] = []
    for line in lines[lines.index(heading) + 1 :]:
        if line.startswith("## "):
            break
        section.append(line)
    return section


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"tmp": tmp_path, "site": tmp_path / "site"}


@given("the monorepo fixture indexed in full")
def _the_fixture(world: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(world["tmp"])
    _cli(root, "reindex", "--full")
    world["root"] = root


@given("its portal generated")
def _portal(world: dict[str, Any]) -> None:
    _cli(world["root"], "docs", "site", "--out", str(world["site"]))
    data = json.loads((world["site"] / _VIEW_DATA).read_text(encoding="utf-8"))
    world["edges"] = {
        (str(e["src"]), str(e["dst"])): e for e in data["edges"] if e["kind"] == "depends_on"
    }


def _page(world: dict[str, Any], ref_id: str) -> str:
    [page] = sorted(world["site"].glob(f"*/{ref_id}.md"))
    return page.read_text(encoding="utf-8")


@then(parsers.parse("the data file's edge from {src} to {dst} carries from_tests true"))
def _marked(world: dict[str, Any], src: str, dst: str) -> None:
    assert world["edges"][(src, dst)].get("from_tests") is True


@then(parsers.parse("the data file's edge from {src} to {dst} carries no from_tests"))
def _unmarked(world: dict[str, Any], src: str, dst: str) -> None:
    assert "from_tests" not in world["edges"][(src, dst)]


@then(parsers.parse('the page of {ref_id} lists {other} under "{heading}"'))
def _listed(world: dict[str, Any], ref_id: str, other: str, heading: str) -> None:
    section = _section(_page(world, ref_id), heading)
    assert any(f"[{other}]" in line for line in section), section


@then(parsers.parse('the page of {ref_id} does not list {other} under "{heading}"'))
def _not_listed(world: dict[str, Any], ref_id: str, other: str, heading: str) -> None:
    section = _section(_page(world, ref_id), heading)
    assert section, f"no {heading!r} section"
    assert not any(f"[{other}]" in line for line in section), section
