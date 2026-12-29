"""Steps for `onboarding/agent-prime/a_comment_in_a_manifest_declares_no_dependency.feature`.

BDL-083 S4, BDL-UX #475, ``beadloom-8xcv``. ``reindex --full``, ``doctor`` and
``setup-rules --refresh`` run through the CLI over a copy of the monorepo fixture with a root
``pyproject.toml`` whose ``[project].dependencies`` array holds the comment the scenario
names, a ``flow.yml`` declaring the ``python`` stack, and a CLAUDE.md whose project-info
region holds a ``**Stack:**`` and a ``**Tests:**`` claim.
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

scenarios("../../../onboarding/agent-prime/a_comment_in_a_manifest_declares_no_dependency.feature")

_FLOW = "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- python\n"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


def _project(world: dict[str, Any], array: str, tests: str) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    (root / "pyproject.toml").write_text(
        f'[project]\nname = "metrics-desk"\nversion = "1.2.3"\ndependencies = [\n{array}]\n',
        encoding="utf-8",
    )
    (root / ".beadloom" / "flow.yml").write_text(_FLOW, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        "# Instructions\n\n<!-- beadloom:auto-start project-info -->\n"
        f"- **Stack:** Python\n- **Tests:** {tests}\n<!-- beadloom:auto-end -->\n",
        encoding="utf-8",
    )
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@given(
    parsers.parse(
        'the monorepo fixture whose dependency array reads "{name}" with the comment '
        '"{comment}", and CLAUDE.md claiming "{tests}", indexed'
    )
)
def _trailing_comment(world: dict[str, Any], name: str, comment: str, tests: str) -> None:
    _project(world, f'  "{name}",  {comment}\n', tests)


@given(
    parsers.parse(
        'the monorepo fixture whose dependency array reads "{first}" and "{second}" with the '
        'comment line "{comment}" between them, and CLAUDE.md claiming "{tests}", indexed'
    )
)
def _comment_line(
    world: dict[str, Any], first: str, second: str, comment: str, tests: str
) -> None:
    _project(world, f'  "{first}",\n  {comment}\n  "{second}",\n', tests)


@when("beadloom doctor runs over the claim")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@when("beadloom setup-rules refreshes CLAUDE.md")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the test framework row reads "{row}"'))
def _test_framework_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "Test framework claim" in line
    ]
    assert rows == [row], world["result"].output


@then(parsers.parse('the project-info stack line reads "{line}"'))
def _stack_line(world: dict[str, Any], line: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    assert [ln for ln in text.splitlines() if ln.startswith("- **Stack:**")] == [line], text
