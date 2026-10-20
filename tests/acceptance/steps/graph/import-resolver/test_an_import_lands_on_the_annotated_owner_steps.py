"""Steps for `graph/import-resolver/an_import_lands_on_the_annotated_owner.feature`.

BDL-083 S4, BDL-UX #342, ``beadloom-kela``. The reindex runs through the CLI over a copy of
the monorepo fixture with ``entries.py`` annotated to ``fh-auth``; the edges are read from
the index it writes.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main
from tests.support import annotated_module_fixture as fixture

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../graph/import-resolver/an_import_lands_on_the_annotated_owner.feature")


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("the monorepo fixture with entries.py annotated to fh-auth")
def _the_fixture(world: dict[str, Any]) -> None:
    world["root"] = fixture.annotated_module_checkout(world["workdir"])


@when("the project is reindexed")
def _reindex(world: dict[str, Any]) -> None:
    root = world["root"]
    result = CliRunner().invoke(main, ["reindex", "--full", "--project", str(root)])
    assert result.exit_code == 0, result.output
    with sqlite3.connect(root / ".beadloom" / "beadloom.db") as conn:
        rows = conn.execute(
            "SELECT src_ref_id, dst_ref_id FROM edges WHERE kind = 'depends_on'"
        ).fetchall()
    world["edges"] = {(str(src), str(dst)) for src, dst in rows}


@then("the digest use case depends on fh-auth")
def _to_the_annotated(world: dict[str, Any]) -> None:
    assert (fixture.IMPORTER, fixture.ANNOTATED) in world["edges"]


@then("the digest use case does not depend on file-history")
def _not_to_the_directory(world: dict[str, Any]) -> None:
    assert (fixture.IMPORTER, fixture.DIRECTORY) not in world["edges"]
