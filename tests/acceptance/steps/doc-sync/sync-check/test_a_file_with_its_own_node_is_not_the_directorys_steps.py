"""Steps for `doc-sync/sync-check/a_file_with_its_own_node_is_not_the_directorys.feature`.

BDL-083 S4, BDL-UX #347, ``beadloom-su66``. The first scenario runs the real commands through
the CLI — ``reindex --full`` and ``sync-check`` — over a copy of the monorepo fixture taken
from the checkout the package under test ships from, with ``auth.py`` the source of
``fh-auth`` inside ``file-history``'s directory. The second builds a one-node project whose
module is annotated to no node of the graph, so no pair holds it.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then

from beadloom.services.cli import main
from tests.support import file_with_its_own_node_fixture as fixture
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra, and
#: the closing step reads the whole fixture's verdict.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../doc-sync/sync-check/a_file_with_its_own_node_is_not_the_directorys.feature")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _pairs(root: Path) -> list[dict[str, Any]]:
    return list(json.loads(_cli(root, "sync-check", "--json").stdout)["pairs"])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("the monorepo fixture with auth.py the source of fh-auth inside file-history, indexed")
def _the_fixture(world: dict[str, Any]) -> None:
    root = fixture.file_with_its_own_node_checkout(world["workdir"])
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@then("every pair of file-history is ok")
def _directory_ok(world: dict[str, Any]) -> None:
    pairs = [p for p in _pairs(world["root"]) if p["ref_id"] == fixture.DIRECTORY]
    assert pairs
    assert {(p["status"], p.get("reason")) for p in pairs} == {("ok", "ok")}


@then("sync-check pairs auth.py with fh-auth's document alone")
def _one_pair(world: dict[str, Any]) -> None:
    pairs = [p for p in _pairs(world["root"]) if p["code_path"] == fixture.FILE]
    assert [(p["ref_id"], p["doc_path"]) for p in pairs] == [(fixture.OWNER, fixture.OWNER_DOC)]


@then("sync-check exits 0")
def _green(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check")
    assert result.exit_code == 0, result.output


@given("a node whose source holds a module no pair holds, indexed")
def _an_untracked_module(world: dict[str, Any]) -> None:
    root = project.build(world["workdir"] / "proj")
    project.add_an_unannotated_module(root)
    world["root"] = root


@then("the module's untracked_files details name the node as its owner")
def _details_name_the_owner(world: dict[str, Any]) -> None:
    rows = [p for p in _pairs(world["root"]) if p.get("reason") == "untracked_files"]
    assert rows
    # What the check read under the source follows the files (BDL-UX #375).
    assert {p["details"].split("; read ")[0] for p in rows} == {
        f"gamma.py (owned by {project.REF_ID})"
    }
