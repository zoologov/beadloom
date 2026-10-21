"""Steps for `doc-sync/sync-check/two_runs_over_one_tree_give_one_answer.feature`.

BDL-083 S4, BDL-UX #361, ``beadloom-zl7e``. Every step runs the real commands through the
CLI — ``reindex`` (incremental, as the entry's Command runs it) and ``sync-check --json`` —
over a copy of the monorepo fixture taken from the checkout the package under test ships
from. The digest is a backend node with no annotation, so its pairs' code baselines are the
hashes ``file_index`` holds, as they were where the entry was measured.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../doc-sync/sync-check/two_runs_over_one_tree_give_one_answer.feature")

DIGEST = "digest"
DOCUMENT = "docs/backend/digest.md"
MODULE = "backend/src/digest/sections.py"
#: The exit code ``sync-check`` returns when a pair reads stale.
STALE_EXIT_CODE = 2


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _run(root: Path) -> tuple[int, frozenset[tuple[str, str, str, str]]]:
    """One ``sync-check`` run: its exit code and every pair's verdict and reason."""
    result = _cli(root, "sync-check", "--json")
    pairs = json.loads(result.stdout)["pairs"]
    return result.exit_code, frozenset(
        (p["ref_id"], p["code_path"], p["status"], p["reason"]) for p in pairs
    )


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
    # The check before the edits records each pair's last document edit, as the Gate's run
    # before a push does; without it no run has an edit to observe.
    _run(root)
    world["root"] = root


def _edit_the_document(root: Path) -> None:
    _append(root, DOCUMENT, "\nThe digest also carries an extra section.\n")


def _edit_the_module(root: Path) -> None:
    _append(root, MODULE, "\n\ndef extra_section() -> str:\n    return 'extra'\n")


@when("the digest's document and its sections module are edited together")
def _edited_together(world: dict[str, Any]) -> None:
    _edit_the_document(world["root"])
    _edit_the_module(world["root"])


@when("the digest's document is edited")
def _document_edited(world: dict[str, Any]) -> None:
    _edit_the_document(world["root"])


@when("the digest's sections module is edited")
def _module_edited(world: dict[str, Any]) -> None:
    _edit_the_module(world["root"])


@when("the fixture is reindexed")
def _reindexed(world: dict[str, Any]) -> None:
    assert _cli(world["root"], "reindex").exit_code == 0


@then("two sync-check runs give one answer")
def _one_answer(world: dict[str, Any]) -> None:
    world["runs"] = (_run(world["root"]), _run(world["root"]))
    first, second = world["runs"]
    assert first == second, sorted(first[1] ^ second[1])


def _digest_verdicts(pairs: frozenset[tuple[str, str, str, str]]) -> set[tuple[str, str, str]]:
    digest = {(code, status, reason) for ref, code, status, reason in pairs if ref == DIGEST}
    assert digest
    return digest


@then("the digest's pairs read ok in both runs")
def _digest_ok(world: dict[str, Any]) -> None:
    for _exit_code, pairs in world["runs"]:
        digest = _digest_verdicts(pairs)
        assert {status for _code, status, _reason in digest} == {"ok"}, sorted(digest)


@then("the digest's sections pair reads stale (hash_changed) in both runs")
def _sections_stale(world: dict[str, Any]) -> None:
    for exit_code, pairs in world["runs"]:
        sections = {(s, r) for code, s, r in _digest_verdicts(pairs) if code == MODULE}
        assert sections == {("stale", "hash_changed")}, sorted(sections)
        assert exit_code == STALE_EXIT_CODE


@then("the digest's other pairs read ok in both runs")
def _other_digest_pairs_ok(world: dict[str, Any]) -> None:
    for _exit_code, pairs in world["runs"]:
        others = {(c, s, r) for c, s, r in _digest_verdicts(pairs) if c != MODULE}
        assert others
        assert {status for _code, status, _reason in others} == {"ok"}, sorted(others)
