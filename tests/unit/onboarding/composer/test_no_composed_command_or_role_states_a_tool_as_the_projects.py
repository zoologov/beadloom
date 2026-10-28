"""No composed command or role states a tool as the project's; the core states read ones (#490).

``beadloom-w2dq``. The stack overlays composed fixed tooling text into the slash commands and
the role files of every project of a stack: ``Package manager: uv``, ``Linter: ruff (lint +
format)`` and ``Typing: mypy --strict`` into ``templates.md``, ``uv run pytest`` into the dev and
test roles, ``mypy --strict`` clean into the review role, ``--cov-fail-under=80`` into the test
role, and ``npm run lint # eslint`` or ``npx tsc --noEmit # type-check (strict)`` into the
JavaScript, TypeScript and Vue roles. The stack-neutral core composed ``Bash(uv:*)``,
``Bash(pytest:*)``, ``Bash(ruff:*)``, ``Bash(mypy:*)`` and ``uv run pytest — all pass`` into the
coordinator command of every stack. Measured on 2026-10-28 at ``599c4980`` over a project
declaring nothing but its ``[project]`` table.

A command and a role carry no auto-region, so a fact rendered into them at composition time
would freeze there until the next ``setup-agentic-flow`` (the Explore role's E3). They now state
no tool at all and point at the composed core, whose ``stack-commands`` region is rendered from
the project and refreshed by ``setup-rules --refresh``. The core carries no tool row outside
its regions.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.composer import ARTIFACT_KINDS, COMMAND_NAMES, compose
from beadloom.onboarding.flow_config import SUPPORTED_STACKS, FlowConfig
from beadloom.onboarding.role_composer import ROLE_NAMES
from beadloom.onboarding.scanner import blank_auto_regions

if TYPE_CHECKING:
    from pathlib import Path

#: The tooling rows the overlays and the core stated as facts, measured at ``599c4980``.
_TOOLING_ROW = re.compile(
    r"uv run|Bash\((?:uv|pytest|ruff|mypy):|\*\*Package manager:\*\*|\*\*Virtual environment:"
    r"|\*\*Linter:\*\*|\*\*Typing:\*\*|\*\*Framework:\*\* pytest|mypy --strict|ruff \(lint"
    r"|ruff check|--cov-fail-under|Python 3\.10\+|npm run lint |npm test|npm install"
    r"|npx tsc|npx vue-tsc|npx vitest"
)

#: The one core sentence that names a tool command, to say it is not every project's.
_NOT_EVERY_PROJECTS = "`uv run pytest` is not every project's suite"

_STACK_SETS: tuple[tuple[str, ...], ...] = (
    *((stack,) for stack in SUPPORTED_STACKS),
    ("fastapi", "python"),
    ("typescript", "vuejs"),
)

_REGION = "<!-- beadloom:auto-start stack-commands -->"


def _config(stack: tuple[str, ...], architecture: str = "ddd") -> FlowConfig:
    return FlowConfig(tools=("claude", "cursor"), architecture=architecture, stack=stack)


def _rows(text: str) -> list[str]:
    return [
        line
        for line in text.splitlines()
        if _TOOLING_ROW.search(line) and _NOT_EVERY_PROJECTS not in line
    ]


def _declaring_nothing(root: Path) -> Path:
    (root / "pyproject.toml").write_text('[project]\nname = "bare"\n', encoding="utf-8")
    return root


@pytest.mark.parametrize("stack", _STACK_SETS, ids="+".join)
@pytest.mark.parametrize("architecture", ["ddd", "fsd"])
@pytest.mark.parametrize("name", COMMAND_NAMES)
def test_no_command_states_a_tool(stack: tuple[str, ...], architecture: str, name: str) -> None:
    text = compose("commands", name, config=_config(stack, architecture)).text
    assert _rows(text) == []


@pytest.mark.parametrize("stack", _STACK_SETS, ids="+".join)
@pytest.mark.parametrize("architecture", ["ddd", "fsd"])
@pytest.mark.parametrize("role", ROLE_NAMES)
def test_no_role_states_a_tool(stack: tuple[str, ...], architecture: str, role: str) -> None:
    text = compose("roles", role, config=_config(stack, architecture)).text
    assert _rows(text) == []


@pytest.mark.parametrize("stack", _STACK_SETS, ids="+".join)
@pytest.mark.parametrize("kind", ["claude", "cursor"])
def test_the_core_states_a_tool_only_inside_a_region_rendered_for_the_project(
    stack: tuple[str, ...], kind: str
) -> None:
    text = compose(kind, "CLAUDE", config=_config(stack)).text
    assert _rows(blank_auto_regions(text)) == []


@pytest.mark.parametrize("kind", ["claude", "cursor"])
def test_the_python_core_carries_the_stack_commands_region(kind: str) -> None:
    text = compose(kind, "CLAUDE", config=_config(("python",))).text
    assert text.count(_REGION) == 1


@pytest.mark.parametrize("stack", [s for s in _STACK_SETS if "python" not in s], ids="+".join)
def test_a_core_with_no_python_overlay_carries_no_stack_commands_region(
    stack: tuple[str, ...],
) -> None:
    assert _REGION not in compose("claude", "CLAUDE", config=_config(stack)).text


def test_a_composition_that_read_no_project_holds_no_command_in_the_region() -> None:
    """E2: the shipped-only composition says the region is not yet rendered, and names no tool."""
    text = compose("claude", "CLAUDE", config=_config(("python",))).text
    start = text.index(_REGION) + len(_REGION)
    body = text[start : text.index("<!-- beadloom:auto-end -->", start)]
    assert body.strip() == (
        "_Generated from THIS project on the next `beadloom setup-agentic-flow` or "
        "`config-check --fix`._"
    )


@pytest.mark.parametrize("kind", [k for k in ARTIFACT_KINDS if k in {"commands", "roles"}])
def test_a_project_declaring_nothing_composes_the_same_commands_and_roles_as_no_project(
    tmp_path: Path, kind: str
) -> None:
    """A command or role holds no fact, so the project it is composed for cannot change it."""
    root = _declaring_nothing(tmp_path)
    names = COMMAND_NAMES if kind == "commands" else ROLE_NAMES
    config = _config(("python",))
    for name in names:
        with_root = compose(kind, name, config=config, project_root=root).text
        assert with_root == compose(kind, name, config=config).text, name
