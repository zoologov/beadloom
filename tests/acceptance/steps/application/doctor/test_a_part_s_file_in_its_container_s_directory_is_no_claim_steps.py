"""Steps for `application/doctor/a_part_s_file_in_its_container_s_directory_is_no_claim.feature`.

BDL-083 S4R, BDL-UX #342, ``beadloom-swov``. ``reindex --full`` and ``doctor`` run through
the CLI over a copy of the monorepo fixture with ``entries.py`` annotated to ``fh-auth``,
declared a part of ``file-history`` (the directory's node) or of ``backend`` (a sibling).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import annotated_module_fixture as fixture

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../application/doctor/a_part_s_file_in_its_container_s_directory_is_no_claim.feature")

#: The words of the row doctor prints for a file two nodes claim.
_TWO_NODES = "is claimed by two nodes"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _rows(world: dict[str, Any], needle: str) -> list[str]:
    return [line.strip() for line in world["result"].output.splitlines() if needle in line]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given(
    parsers.parse(
        "the monorepo fixture with entries.py annotated to fh-auth, a part of {container}, "
        "indexed"
    )
)
def _the_fixture(world: dict[str, Any], container: str) -> None:
    root = fixture.annotated_module_checkout(world["workdir"], part_of=container)
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@when("beadloom doctor runs")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")


@then("it exits 0")
def _exits_0(world: dict[str, Any]) -> None:
    assert world["result"].exit_code == 0, world["result"].output


@then("no row says entries.py is claimed by two nodes")
def _no_claim_row(world: dict[str, Any]) -> None:
    assert not [row for row in _rows(world, fixture.MODULE) if _TWO_NODES in row], world[
        "result"
    ].output


@then(
    "the file-owner row says an annotation claims 1 file, for a part of the node whose "
    "source holds it"
)
def _the_population(world: dict[str, Any]) -> None:
    (row,) = _rows(world, "No file is claimed by two nodes")
    assert "an annotation claims 1 file(s)" in row, row
    assert "1 of them for a part of the node whose source holds it" in row, row


@then(
    "the warning about entries.py says to declare fh-auth part_of file-history or to remove "
    "the annotation"
)
def _the_remedy(world: dict[str, Any]) -> None:
    (row,) = _rows(world, fixture.MODULE)
    assert row.startswith("[warn]"), row
    assert f"declare '{fixture.ANNOTATED}' part_of '{fixture.DIRECTORY}'" in row, row
    assert "remove the annotation" in row, row
