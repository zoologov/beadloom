"""Steps for `onboarding/agent-prime/only_a_require_declares_a_go_module.feature`.

BDL-083 S4, BDL-UX #484, ``beadloom-fn16``. ``reindex --full`` and ``doctor`` run through the
CLI over a copy of the monorepo fixture with a root ``go.mod`` holding a ``require`` line, an
``exclude (`` block and a ``replace (`` block, a ``flow.yml`` declaring the TypeScript stack,
and a CLAUDE.md whose project-info region holds a ``**Tests:**`` claim.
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

scenarios("../../../onboarding/agent-prime/only_a_require_declares_a_go_module.feature")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given(
    parsers.parse(
        'the monorepo fixture with the go.mod that requires "{required}", excludes '
        '"{excluded}" and replaces "{replaced}", and CLAUDE.md claiming "{tests}", indexed'
    )
)
def _go_project(
    world: dict[str, Any], required: str, excluded: str, replaced: str, tests: str
) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    (root / "go.mod").write_text(
        "module example.com/app\n\ngo 1.22\n\n"
        f"require example.com/{required} v1.0.0\n\n"
        f"exclude (\n\texample.com/{excluded} v1.0.0\n)\n\n"
        f"replace (\n\texample.com/{replaced} v1.0.0 => example.com/new v1.1.0\n)\n",
        encoding="utf-8",
    )
    (root / ".beadloom" / "flow.yml").write_text(
        "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- typescript\n", encoding="utf-8"
    )
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        "# Instructions\n\n<!-- beadloom:auto-start project-info -->\n"
        f"- **Stack:** TypeScript\n- **Tests:** {tests}\n<!-- beadloom:auto-end -->\n",
        encoding="utf-8",
    )
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@when("beadloom doctor runs over the go.mod")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@then(parsers.parse('the go.mod\'s test framework row reads "{row}"'))
def _test_framework_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "Test framework claim" in line
    ]
    assert rows == [row], world["result"].output
