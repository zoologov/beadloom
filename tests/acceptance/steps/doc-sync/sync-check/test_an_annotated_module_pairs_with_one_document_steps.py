"""Steps for `doc-sync/sync-check/an_annotated_module_pairs_with_one_document.feature`.

BDL-083 S4, BDL-UX #342, ``beadloom-kela``. Every step runs the real commands through the
CLI — ``reindex --full`` and ``sync-check`` — over a copy of the monorepo fixture taken from
the checkout the package under test ships from, with ``entries.py`` annotated to ``fh-auth``.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then

from beadloom.services.cli import main
from tests.support import annotated_module_fixture as fixture

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra, and
#: the closing step reads the whole fixture's verdict.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../doc-sync/sync-check/an_annotated_module_pairs_with_one_document.feature")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _pairs(root: Path) -> list[dict[str, Any]]:
    return list(json.loads(_cli(root, "sync-check", "--json").stdout)["pairs"])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("the monorepo fixture with entries.py annotated to fh-auth, indexed")
def _the_fixture(world: dict[str, Any]) -> None:
    root = fixture.annotated_module_checkout(world["workdir"])
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@then("sync-check pairs entries.py with fh-auth's document alone")
def _one_pair(world: dict[str, Any]) -> None:
    pairs = [p for p in _pairs(world["root"]) if p["code_path"] == fixture.MODULE]
    assert [(p["ref_id"], p["doc_path"]) for p in pairs] == [
        (fixture.ANNOTATED, fixture.ANNOTATED_DOC)
    ]


@then("file-history keeps its other files")
def _directory_keeps(world: dict[str, Any]) -> None:
    pairs = [p for p in _pairs(world["root"]) if p["ref_id"] == fixture.DIRECTORY]
    assert pairs
    assert {p["status"] for p in pairs} == {"ok"}


@then("sync-check exits 0")
def _green(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check")
    assert result.exit_code == 0, result.output
