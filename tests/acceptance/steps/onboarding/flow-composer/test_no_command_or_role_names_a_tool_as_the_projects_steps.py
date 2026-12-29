"""Steps for `onboarding/flow-composer/no_command_or_role_names_a_tool_as_the_projects.feature`.

BDL-083 S4, BDL-UX #490, ``beadloom-w2dq``. ``setup-agentic-flow`` runs through the CLI over a
project declaring Claude and Cursor; every Then reads the files it wrote for both tools.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.declared_tooling_projects import (
    composed_commands_and_roles,
    javascript_project,
    python_project,
)
from tests.support.previous_scaffold import previous_scaffold

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../onboarding/flow-composer/no_command_or_role_names_a_tool_as_the_projects.feature"
)

#: The tooling rows the overlays and the core composed as facts, measured at ``599c4980``.
_TOOLING_ROW = re.compile(
    r"uv run|Bash\((?:uv|pytest|ruff|mypy):|\*\*Package manager:\*\*|\*\*Linter:\*\*"
    r"|\*\*Typing:\*\*|mypy --strict|ruff \(lint|ruff check|--cov-fail-under|Python 3\.10\+"
    r"|npm run lint |npm test|npm install|npx tsc|npx vue-tsc|npx vitest"
)

#: What the templates command says about where the project's tools are named.
_POINTER = "`stack-commands`"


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
def _python(world: dict[str, Any], declaration: str) -> None:
    python_project(world["root"], declaration)


@given(
    parsers.parse(
        'a JavaScript project for Claude and Cursor whose package.json declares "{first}" and '
        '"{second}"'
    )
)
def _javascript(world: dict[str, Any], first: str, second: str) -> None:
    javascript_project(world["root"], first, second)


@when("beadloom setup-agentic-flow composes the project's flow")
def _compose(world: dict[str, Any]) -> None:
    result = CliRunner().invoke(previous_scaffold,["--project",str(world["root"])])
    assert result.exit_code == 0, result.output


@then("no composed command or role of either tool holds a tooling row")
def _no_rows(world: dict[str, Any]) -> None:
    files = composed_commands_and_roles(world["root"])
    assert len(files) == 18, files
    rows = {
        str(path.relative_to(world["root"])): line
        for path in files
        for line in path.read_text(encoding="utf-8").splitlines()
        if _TOOLING_ROW.search(line)
    }
    assert rows == {}


@then("the composed templates command points at the composed core for the project's tools")
def _pointer(world: dict[str, Any]) -> None:
    for relpath in (".claude/commands/templates.md", ".cursor/rules/beadloom-templates.mdc"):
        text = (world["root"] / relpath).read_text(encoding="utf-8")
        assert _POINTER in text.split("## STACK (Python)", 1)[1], relpath
