"""Steps for `application/doctor/a_file_two_nodes_claim_is_named.feature`.

BDL-083 S4, BDL-UX #342, ``beadloom-kela``. ``reindex --full`` and ``doctor`` run through
the CLI over a copy of the monorepo fixture with ``entries.py`` annotated to ``fh-auth``.
"""

from __future__ import annotations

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

scenarios("../../../application/doctor/a_file_two_nodes_claim_is_named.feature")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("the monorepo fixture with entries.py annotated to fh-auth, indexed")
def _the_fixture(world: dict[str, Any]) -> None:
    root = fixture.annotated_module_checkout(world["workdir"])
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@when("beadloom doctor runs")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")


@then("it exits 0")
def _exits_0(world: dict[str, Any]) -> None:
    assert world["result"].exit_code == 0, world["result"].output


@then("a warning names entries.py, fh-auth and file-history, and says fh-auth owns it")
def _the_row(world: dict[str, Any]) -> None:
    rows = [line for line in world["result"].output.splitlines() if fixture.MODULE in line]
    assert len(rows) == 1, world["result"].output
    (row,) = rows
    assert row.strip().startswith("[warn]")
    assert f"'{fixture.ANNOTATED}'" in row
    assert f"'{fixture.DIRECTORY}'" in row
    assert row.endswith(f"'{fixture.ANNOTATED}' owns it.")
