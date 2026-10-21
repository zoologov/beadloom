"""Steps for `doc-sync/sync-check/a_narrowed_attestation_attests_only_the_pair_it_names.feature`.

BDL-083 S4, BDL-UX #372, ``beadloom-e8ds``. The real commands through the CLI — ``reindex``,
``sync-update --pair --code`` and ``sync-check`` — over a copy of the monorepo fixture taken
from the checkout the package under test ships from, with the digest's two modules annotated
to it, both renaming a symbol and the document edited since the baseline.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main
from tests.support import two_stale_symbol_pairs_fixture as fixture

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra, and
#: the closing step reads the whole fixture's verdict.
pytest.importorskip("tree_sitter_typescript")

scenarios(
    "../../../doc-sync/sync-check/a_narrowed_attestation_attests_only_the_pair_it_names.feature"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _verdict(root: Path, code_path: str) -> tuple[str, str]:
    pairs = json.loads(_cli(root, "sync-check", "--json").stdout)["pairs"]
    (row,) = [p for p in pairs if p["doc_path"] == fixture.DOC and p["code_path"] == code_path]
    return row["status"], row["reason"]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("the monorepo fixture with both pairs of the digest document stale by symbols")
def _the_fixture(world: dict[str, Any]) -> None:
    root = fixture.two_stale_symbol_pairs_checkout(world["workdir"])
    assert _verdict(root, fixture.READ) == ("stale", "symbols_changed")
    assert _verdict(root, fixture.UNREAD) == ("stale", "symbols_changed")
    world["root"] = root


@when("the pair of the digest document with sections.py is attested by --pair and --code")
def _attest(world: dict[str, Any]) -> None:
    result = _cli(
        world["root"],
        "sync-update",
        fixture.REF,
        "--yes",
        "--pair",
        fixture.DOC,
        "--code",
        fixture.READ,
    )
    assert result.exit_code == 0, result.output
    world["output"] = result.output


@then("the pair with sections.py is ok")
def _read_ok(world: dict[str, Any]) -> None:
    assert _verdict(world["root"], fixture.READ) == ("ok", "ok")


@then("the pair with __init__.py is still stale with symbols_changed")
def _unread_stale(world: dict[str, Any]) -> None:
    assert _verdict(world["root"], fixture.UNREAD) == ("stale", "symbols_changed")


@then("sync-check exits 2")
def _red(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check")
    assert result.exit_code == 2, result.output


@then("the output says 1 of the document's 2 pairs was attested and 1 left as they were")
def _population(world: dict[str, Any]) -> None:
    lines = world["output"].splitlines()
    assert f"  {fixture.DOC}: 1 of its 2 pair(s) attested, 1 left as they were" in lines
