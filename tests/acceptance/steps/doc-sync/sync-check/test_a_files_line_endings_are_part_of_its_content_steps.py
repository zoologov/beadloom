"""Steps for `doc-sync/sync-check/a_files_line_endings_are_part_of_its_content.feature`.

BDL-083 S4, BDL-UX #370, ``beadloom-tvap``. Every step runs the real commands through the
CLI -- ``reindex --full``, ``reindex`` (incremental) and ``sync-check --json`` -- over a copy
of the monorepo fixture taken from the checkout the package under test ships from. The digest
is a backend node with no annotation, so its pairs' code baselines are the hashes
``file_index`` holds, as they were where the entry was observed. The copy is committed with
``core.autocrlf`` off, so git stores the CRLF bytes as they are written.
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

scenarios("../../../doc-sync/sync-check/a_files_line_endings_are_part_of_its_content.feature")

MODULE = "backend/src/digest/sections.py"
DOCUMENT = "docs/backend/digest.md"

#: The fixture file each scenario writes with CRLF line endings, by the words it names it in.
_FILES = {
    "the digest's sections module": MODULE,
    "the digest's document": DOCUMENT,
}

#: A committer identity for the conversion's commit, as ``commit_project`` gives the first one.
_IDENTITY = ("-c", "user.name=Test Committer", "-c", "user.email=committer@example.invalid")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _to_lf(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def _to_crlf(data: bytes) -> bytes:
    return _to_lf(data).replace(b"\n", b"\r\n")


def _digest_pairs(root: Path) -> tuple[int, list[tuple[str, str, str]]]:
    """One ``sync-check`` run: its exit code and the digest node's pairs."""
    result = _cli(root, "sync-check", "--json")
    pairs = json.loads(result.stdout)["pairs"]
    return result.exit_code, sorted(
        (p["code_path"], p["status"], p["reason"]) for p in pairs if p["ref_id"] == "digest"
    )


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


_CRLF = (
    r"the monorepo fixture with (?P<file>the digest's sections module|the digest's document)"
    r" written with CRLF line endings and committed"
)


@given(parsers.re(_CRLF))
def _crlf_fixture(world: dict[str, Any], file: str) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    git(root, "config", "core.autocrlf", "false")
    path = root / _FILES[file]
    crlf = _to_crlf(path.read_bytes())
    assert crlf != path.read_bytes(), "the file held no line to convert"
    path.write_bytes(crlf)
    git(root, *_IDENTITY, "commit", "-q", "-am", "the file is written with CRLF")
    world["root"] = root


@given("the fixture is indexed in full")
@when("the fixture is indexed in full")
def _indexed_in_full(world: dict[str, Any]) -> None:
    assert _cli(world["root"], "reindex", "--full").exit_code == 0


_CHANGE = (
    r"(?P<change>the digest's sections module is edited"
    r"|the digest's sections module is converted to LF line endings)"
    r" and the fixture is (?P<reindexed>not reindexed|reindexed)"
)


@when(parsers.re(_CHANGE))
def _changed(world: dict[str, Any], change: str, reindexed: str) -> None:
    root = world["root"]
    path = root / MODULE
    before = path.read_bytes()
    if change.endswith("edited"):
        after = before.replace(b"(self.title,", b"(self.title.upper(),")
    else:
        after = _to_lf(before)
        assert after.replace(b"\n", b"\r\n") == before, "not a line-ending conversion only"
    assert after != before, "the change changed nothing"
    path.write_bytes(after)
    if reindexed == "reindexed":
        assert _cli(root, "reindex").exit_code == 0


@then("every pair of the digest reads ok in two runs, and each run exits 0")
def _ok_twice(world: dict[str, Any]) -> None:
    runs = (_digest_pairs(world["root"]), _digest_pairs(world["root"]))
    for exit_code, pairs in runs:
        assert MODULE in {code_path for code_path, _status, _reason in pairs}, pairs
        assert {(status, reason) for _path, status, reason in pairs} == {("ok", "ok")}, pairs
        assert exit_code == 0, pairs


@then("the digest's sections pair reads stale (hash_changed) in two runs")
def _stale_twice(world: dict[str, Any]) -> None:
    runs = [
        [
            (status, reason)
            for path, status, reason in _digest_pairs(world["root"])[1]
            if path == MODULE
        ]
        for _run in range(2)
    ]
    assert runs == [[("stale", "hash_changed")], [("stale", "hash_changed")]]
