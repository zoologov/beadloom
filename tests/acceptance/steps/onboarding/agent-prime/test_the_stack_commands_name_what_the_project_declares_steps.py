"""Steps for `onboarding/agent-prime/the_stack_commands_name_what_the_project_declares.feature`.

BDL-083 S4, BDL-UX #490, ``beadloom-w2dq``. ``setup-agentic-flow``, ``config-check`` and
``setup-rules --refresh`` run through the CLI over a project declaring Claude and Cursor, and
every Then reads the ``stack-commands`` region of both files that carry the composed core.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.declared_tooling_projects import (
    BOTH_CORES,
    PYTHON_DECLARATIONS,
    python_project,
)
from tests.support.previous_scaffold import previous_scaffold

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../onboarding/agent-prime/the_stack_commands_name_what_the_project_declares.feature"
)

_REGION_START = "<!-- beadloom:auto-start stack-commands -->\n"
_REGION_END = "<!-- beadloom:auto-end -->"

#: How a step quotes the lines of a region on one line.
_LINE_SEPARATOR = " / "


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "project"}


@given(
    parsers.parse(
        'a Python project for Claude and Cursor whose pyproject.toml declares "{declaration}"'
    )
)
def _project(world: dict[str, Any], declaration: str) -> None:
    python_project(world["root"], declaration)


@given("beadloom setup-agentic-flow has composed the project's flow")
@when("beadloom setup-agentic-flow composes the project's flow")
def _compose(world: dict[str, Any]) -> None:
    result = CliRunner().invoke(previous_scaffold,["--project",str(world["root"])])
    assert result.exit_code == 0, result.output


@when(parsers.parse('the project\'s pyproject.toml comes to declare "{declaration}"'))
def _declare(world: dict[str, Any], declaration: str) -> None:
    for name, text in PYTHON_DECLARATIONS[declaration].items():
        (world["root"] / name).write_text(text, encoding="utf-8")


@when("beadloom setup-rules refreshes the project")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the stack commands of both composed cores read "{lines}"'))
def _stack_commands(world: dict[str, Any], lines: str) -> None:
    expected = ["```bash", *lines.split(_LINE_SEPARATOR), "```"]
    for relpath in BOTH_CORES:
        text = (world["root"] / relpath).read_text(encoding="utf-8")
        start = text.index(_REGION_START) + len(_REGION_START)
        assert text[start : text.index(_REGION_END, start)].splitlines() == expected, relpath


@then("beadloom config-check finds the project's agent config in sync")
def _in_sync(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "config-check")
    assert result.exit_code == 0, result.output
    assert "Agent-config in sync" in result.output, result.output


@then(parsers.parse('beadloom config-check exits 1 naming "{reason}" in both composed cores'))
def _stale(world: dict[str, Any], reason: str) -> None:
    result = _cli(world["root"], "config-check")
    assert result.exit_code == 1, result.output
    for relpath in BOTH_CORES:
        assert f"{relpath}: {reason}" in result.output, result.output
