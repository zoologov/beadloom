"""Steps for `application/doctor/a_project_claim_is_matched_by_the_name_it_declares.feature`.

BDL-083 S4, BDL-UX #473, ``beadloom-geso``. ``reindex --full`` and ``doctor`` run through the
CLI over a copy of the monorepo fixture with a root ``pyproject.toml`` that declares one
dependency, ``pytest``, a ``flow.yml`` declaring the ``python`` stack, and a CLAUDE.md whose
``**Stack:**`` and ``**Tests:**`` claims the scenario names.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios("../../../application/doctor/a_project_claim_is_matched_by_the_name_it_declares.feature")

#: The project declares one dependency; the word `project` occurs in its `[project]` table.
_PYPROJECT = '[project]\nname = "metrics-desk"\nversion = "1.2.3"\ndependencies = ["pytest>=8"]\n'
_FLOW = "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- python\n"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _row(world: dict[str, Any], prefix: str) -> str:
    """The one row of the run whose text, after its severity tag, starts with *prefix*."""
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if line.strip().partition("] ")[2].startswith(prefix)
    ]
    assert len(rows) == 1, world["result"].output
    return rows[0]


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given(
    parsers.parse(
        "the monorepo fixture declaring pytest and the python stack, with CLAUDE.md claiming "
        '"{stack}" and "{tests}", indexed'
    )
)
def _the_fixture(world: dict[str, Any], stack: str, tests: str) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    (root / "pyproject.toml").write_text(_PYPROJECT, encoding="utf-8")
    (root / ".beadloom" / "flow.yml").write_text(_FLOW, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        f"# Instructions\n\n- **Stack:** {stack}\n- **Tests:** {tests}\n", encoding="utf-8"
    )
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@when("beadloom doctor runs over the claims")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@then(parsers.parse('the test framework row is a warning naming "{claim}" and {declared}'))
def _test_framework_warning(world: dict[str, Any], claim: str, declared: str) -> None:
    row = _row(world, "Test framework claim")
    assert row.startswith("[warn] "), row
    assert claim in row
    assert declared in row.replace(claim, "")


@then(parsers.parse('the stack row is a warning naming {declared} and "{claim}"'))
def _stack_warning(world: dict[str, Any], declared: str, claim: str) -> None:
    row = _row(world, "Stack claim")
    assert row.startswith("[warn] "), row
    assert claim in row
    assert declared in row.replace(claim, "")


@then(parsers.parse('the stack row reads "{row}"'))
def _stack_row(world: dict[str, Any], row: str) -> None:
    assert _row(world, "Stack claim") == row


@then(parsers.parse('the test framework row reads "{row}"'))
def _test_framework_row(world: dict[str, Any], row: str) -> None:
    assert _row(world, "Test framework claim") == row


@then("the closing line counts 1 warning")
def _one_warning(world: dict[str, Any]) -> None:
    assert ": 0 error(s), 1 warning(s), 0 info;" in world["result"].output


@then("the closing line counts no warning")
def _no_warning(world: dict[str, Any]) -> None:
    assert " check(s) clean; measured by " in world["result"].output
