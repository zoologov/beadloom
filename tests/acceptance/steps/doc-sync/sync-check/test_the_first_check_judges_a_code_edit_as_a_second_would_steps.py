"""Steps for `doc-sync/sync-check/the_first_check_judges_a_code_edit_as_a_second_would.feature`.

BDL-083 S4, BDL-UX #373, ``beadloom-gri6``. Every step runs the real commands through the
CLI — ``reindex --full``, ``reindex`` (incremental, as the entry's Command runs it) and
``sync-check --json`` — over a copy of the monorepo fixture taken from the checkout the
package under test ships from. The digest is a backend node with no annotation, so its pairs'
code baselines are the hashes ``file_index`` holds, as they were where the entry was observed.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.committed_project import git
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/sync-check/the_first_check_judges_a_code_edit_as_a_second_would.feature"
)

MODULE = "backend/src/digest/sections.py"

#: A committer identity for the edit's commit, as ``commit_project`` gives the first one.
_IDENTITY = ("-c", "user.name=Test Committer", "-c", "user.email=committer@example.invalid")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _verdict_of_the_module(root: Path) -> tuple[str, str]:
    """One ``sync-check`` run's verdict on the digest document's pair with the module."""
    result = _cli(root, "sync-check", "--json")
    pairs = json.loads(result.stdout)["pairs"]
    (pair,) = [p for p in pairs if p["ref_id"] == "digest" and p["code_path"] == MODULE]
    return pair["status"], pair["reason"]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("the monorepo fixture indexed in full and committed")
def _the_fixture(world: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@given(parsers.re(r"(?P<history>no check run|one check run) since the build"))
def _the_history(world: dict[str, Any], history: str) -> None:
    if history == "one check run":
        _verdict_of_the_module(world["root"])


_EDITED = r"the digest's sections module is edited and (?P<kept>committed|left uncommitted)"


@when(parsers.re(_EDITED))
def _edited(world: dict[str, Any], kept: str) -> None:
    root = world["root"]
    path = root / MODULE
    path.write_text(
        path.read_text(encoding="utf-8").replace("(self.title,", "(self.title.upper(),"),
        encoding="utf-8",
    )
    if kept == "committed":
        git(root, *_IDENTITY, "commit", "-q", "-am", "the sections render their title upper")


@when("the fixture is reindexed")
def _reindexed(world: dict[str, Any]) -> None:
    assert _cli(world["root"], "reindex").exit_code == 0


@then("the digest's sections pair reads stale (hash_changed) in two runs")
def _stale_twice(world: dict[str, Any]) -> None:
    runs = (_verdict_of_the_module(world["root"]), _verdict_of_the_module(world["root"]))
    assert runs == (("stale", "hash_changed"), ("stale", "hash_changed"))
