"""Steps for `doc-sync/sync-check/a_document_edited_after_the_index_is_not_stale.feature`.

BDL-083 S4, BDL-UX #392, ``beadloom-597t``. Every step runs the real commands through the
CLI — ``reindex`` and ``sync-check`` in its human and ``--json`` forms — over a copy of the
monorepo fixture taken from the checkout the package under test ships from, where
``beadloom-n2io`` observed the entry.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../doc-sync/sync-check/a_document_edited_after_the_index_is_not_stale.feature")

DIGEST = "digest"
DOCUMENT = "docs/backend/digest.md"
MODULE = "backend/src/digest/sections.py"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _digest_pairs(root: Path) -> dict[str, dict[str, str]]:
    """The digest's pairs from one ``sync-check --json`` run, keyed by code file."""
    pairs = json.loads(_cli(root, "sync-check", "--json").stdout)["pairs"]
    digest = {p["code_path"]: p for p in pairs if p["ref_id"] == DIGEST and p["code_path"]}
    assert digest
    return digest


def _append(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("the monorepo fixture indexed, committed and checked once")
def _the_fixture(world: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    assert _cli(root, "reindex").exit_code == 0
    # The check before the edit records each pair's last document edit, as the pre-commit
    # hook's run does.
    assert _cli(root, "sync-check").exit_code == 0
    world["root"] = root


def _edit_the_document(root: Path) -> None:
    _append(root, DOCUMENT, "\nThe digest also carries an extra section.\n")


def _edit_the_module(root: Path) -> None:
    _append(root, MODULE, "\n\ndef extra_section() -> str:\n    return 'extra'\n")


@when("the digest's document is edited")
def _document_edited(world: dict[str, Any]) -> None:
    _edit_the_document(world["root"])


@when("the digest's sections module is edited")
def _module_edited(world: dict[str, Any]) -> None:
    _edit_the_module(world["root"])


@when("the digest's document and its sections module are edited together")
def _edited_together(world: dict[str, Any]) -> None:
    _edit_the_document(world["root"])
    _edit_the_module(world["root"])


@when("the fixture is reindexed")
def _reindexed(world: dict[str, Any]) -> None:
    assert _cli(world["root"], "reindex").exit_code == 0


@then("every pair of the digest's document reads doc_changed and names the reindex")
def _all_doc_changed(world: dict[str, Any]) -> None:
    for pair in _digest_pairs(world["root"]).values():
        assert (pair["status"], pair["reason"]) == ("doc_changed", "doc_changed"), pair
        assert "`beadloom reindex`" in pair.get("details", ""), pair


@then("the closing line counts the digest's pairs as doc_changed")
def _closing_line(world: dict[str, Any]) -> None:
    root = world["root"]
    expected = len(_digest_pairs(root))
    output = _cli(root, "sync-check").output
    (line,) = [line for line in output.splitlines() if line.startswith("Sync check: ")]
    assert f", {expected} doc_changed" in line, line
    assert ", 0 stale, " in line, line


@then(parsers.parse("sync-check exits {code:d}"))
def _exits(world: dict[str, Any], code: int) -> None:
    assert _cli(world["root"], "sync-check").exit_code == code


@then("the digest's sections pair reads stale (hash_changed)")
def _sections_stale(world: dict[str, Any]) -> None:
    pair = _digest_pairs(world["root"])[MODULE]
    assert (pair["status"], pair["reason"]) == ("stale", "hash_changed"), pair


@then("the digest's other pairs read doc_changed")
def _others_doc_changed(world: dict[str, Any]) -> None:
    others = {c: p for c, p in _digest_pairs(world["root"]).items() if c != MODULE}
    assert others
    assert {(p["status"], p["reason"]) for p in others.values()} == {
        ("doc_changed", "doc_changed")
    }, others


@then("the digest's pairs read ok")
def _digest_ok(world: dict[str, Any]) -> None:
    pairs = _digest_pairs(world["root"])
    assert {(p["status"], p["reason"]) for p in pairs.values()} == {("ok", "ok")}, pairs
