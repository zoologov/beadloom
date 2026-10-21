"""Steps for `graph/import-resolver/a_helper_under_a_test_root_makes_a_test_edge.feature`.

BDL-083 S4R, BDL-UX #338 and #366, ``beadloom-evgb``. Every step runs the real commands
through the CLI, ``reindex``, ``sync-check`` and ``lint --strict``, over a copy of the
monorepo fixture taken from the checkout the package under test ships from, changed as each
step says and committed. The fixture's ``backend-layers`` rule is the first rule whose last
lines read :data:`_LAYER_RULE_END`, so the key inserted there belongs to that rule.
"""

from __future__ import annotations

import json
import sqlite3
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.committed_project import git
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The population a layer rule states counts the frontend's edges, which are TypeScript and
#: read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../graph/import-resolver/a_helper_under_a_test_root_makes_a_test_edge.feature")

FILE_HISTORY = "file-history"
ROOT = "backend/src/file_history/checks"
HELPER = f"{ROOT}/support.py"
TEST = f"{ROOT}/test_make.py"
RULES = ".beadloom/_graph/rules.yml"
_LAYER_RULE_END = "    allow_skip: true\n    edge_kind: depends_on\n"
_IDENTITY = ("-c", "user.name=Test", "-c", "user.email=test@example.invalid")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _write(root: Path, path: str, text: str) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def _commit(root: Path, message: str) -> None:
    git(root, "add", "-A")
    git(root, *_IDENTITY, "commit", "-q", "-m", message)


def _reindex(root: Path, *flags: str) -> None:
    result = _cli(root, "reindex", *flags)
    assert result.exit_code == 0, result.output


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": shipped_monorepo_checkout(tmp_path)}


@given("the monorepo fixture with a test root inside the file history's source")
def _a_root_inside_a_source(world: dict[str, Any]) -> None:
    config = world["root"] / ".beadloom" / "config.yml"
    text = config.read_text(encoding="utf-8")
    assert "roots: [backend/tests]" in text
    config.write_text(
        text.replace("roots: [backend/tests]", f"roots: [backend/tests, {ROOT}]"),
        encoding="utf-8",
    )
    _commit(world["root"], "a test root inside the file history")


@given("a helper under that root imports the digest and a test under it imports the helper")
@when("a helper under that root imports the digest and a test under it imports the helper")
def _a_helper_and_its_test(world: dict[str, Any]) -> None:
    root = world["root"]
    _write(
        root,
        HELPER,
        "from digest.sections import Section\n\n\n"
        "def a_section() -> Section:\n    return Section('Checks', ())\n",
    )
    _write(
        root,
        TEST,
        "from file_history.checks.support import a_section\n\n\n"
        "def test_a_section_is_titled() -> None:\n    assert a_section().title == 'Checks'\n",
    )
    _commit(root, "a helper and its test under the root")


@given("backend-layers declares test_edges exclude")
def _exclude(world: dict[str, Any]) -> None:
    rules = world["root"] / RULES
    text = rules.read_text(encoding="utf-8")
    head, sep, tail = text.partition("  - name: backend-layers\n")
    assert sep, "the fixture declares no backend-layers rule"
    assert _LAYER_RULE_END in tail, "backend-layers no longer ends as the steps expect"
    tail = tail.replace(_LAYER_RULE_END, f"{_LAYER_RULE_END}    test_edges: exclude\n", 1)
    rules.write_text(head + sep + tail, encoding="utf-8")
    _commit(world["root"], "backend-layers excludes test edges")


@given("the index is rebuilt in full")
@when("the index is rebuilt in full")
def _full(world: dict[str, Any]) -> None:
    _reindex(world["root"], "--full")


@when("the index is updated")
def _incremental(world: dict[str, Any]) -> None:
    _reindex(world["root"])


@when("the project is linted")
def _lint(world: dict[str, Any]) -> None:
    world["lint"] = _cli(world["root"], "lint", "--strict", "--format", "json")


@then("no pair of the file history names a file under the test root")
def _no_pair_under_the_root(world: dict[str, Any]) -> None:
    report = json.loads(_cli(world["root"], "sync-check", "--json").stdout)
    rows = [p for p in report["pairs"] if p["ref_id"] == FILE_HISTORY]
    assert rows
    assert not [p for p in rows if p["code_path"].startswith(f"{ROOT}/")], rows


@then(parsers.parse("the edge from {src} to {dst} is recorded as from tests"))
def _from_tests(world: dict[str, Any], src: str, dst: str) -> None:
    with sqlite3.connect(world["root"] / ".beadloom" / "beadloom.db") as conn:
        row = conn.execute(
            "SELECT from_tests FROM edges WHERE src_ref_id = ? AND dst_ref_id = ? "
            "AND kind = 'depends_on'",
            (src, dst),
        ).fetchone()
    assert row == (1,), f"{src} -> {dst}: {row}"


@then("lint exits 0")
def _exits_zero(world: dict[str, Any]) -> None:
    result = world["lint"]
    assert result.exit_code == 0, result.output


@then(parsers.parse("lint exits 1 with backend-layers finding against {src} to {dst}"))
def _finding(world: dict[str, Any], src: str, dst: str) -> None:
    result = world["lint"]
    assert result.exit_code == 1, result.output
    violations = json.loads(result.stdout)["violations"]
    found = [
        v
        for v in violations
        if v["rule_name"] == "backend-layers" and (v["from_ref_id"], v["to_ref_id"]) == (src, dst)
    ]
    assert found, violations


@then(
    parsers.parse(
        "{rule} judged {evaluated:d} of {total:d} live depends_on edges, "
        "{from_tests:d} from tests only, {excluded:d} excluded"
    )
)
def _judged(
    world: dict[str, Any], rule: str, evaluated: int, total: int, from_tests: int, excluded: int
) -> None:
    summary = json.loads(world["lint"].stdout)["summary"]
    found = [p for p in summary["layer_populations"] if p["rule"] == rule]
    assert len(found) == 1, summary["layer_populations"]
    population = found[0]
    assert (
        population["evaluated"],
        population["total"],
        population["from_tests"],
        population["excluded_tests"],
    ) == (evaluated, total, from_tests, excluded)
    plain = _cli(world["root"], "lint", "--strict", "--format", "rich").output
    assert (
        f"{rule} judged {evaluated} of {total} live depends_on edge(s), "
        f"{from_tests} from tests only, {excluded} test edge(s) excluded"
    ) in plain, plain
