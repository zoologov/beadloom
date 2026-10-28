"""This repository's composed set names the tools its project-info region reads (BDL-UX #490).

``beadloom-w2dq``. Measured on 2026-10-28 at ``599c4980``: ``.claude/CLAUDE.md`` section 0.1
read ``- **Linter/formatter:** ruff (lint)`` (since ``4ddb5944``), while
``.claude/commands/templates.md`` read ``- **Linter:** ruff (lint + format)`` and
``- **Package manager:** uv``, the review role ``mypy --strict`` clean, the test role
``--cov-fail-under=80`` and the coordinator ``Bash(uv:*)`` — one composed set naming a read
fact and a fixed one for the same tool, where ``uv run ruff format --check src/ tests/`` would
reformat 540 files. A command and a role now state no tool, and the composed core states one
only inside a region rendered from this project.
"""

from __future__ import annotations

import re

import pytest

from beadloom.onboarding.agentic_flow_setup import AGENT_FILES, COMMAND_FILES
from beadloom.onboarding.scanner import blank_auto_regions, render_auto_regions
from tests.support.repository_root import REPO_ROOT

#: The tooling rows the composed set stated as facts, measured at ``599c4980``.
_TOOLING_ROW = re.compile(
    r"uv run|Bash\((?:uv|pytest|ruff|mypy):|\*\*Package manager:\*\*|\*\*Linter:\*\*"
    r"|\*\*Typing:\*\*|mypy --strict|ruff \(lint|ruff check|--cov-fail-under|Python 3\.10\+"
)

#: The one core sentence that names a tool command, to say it is not every project's.
_NOT_EVERY_PROJECTS = "`uv run pytest` is not every project's suite"

_CLAUDE_MD = REPO_ROOT / ".claude" / "CLAUDE.md"


def _rows(text: str) -> list[str]:
    return [
        line
        for line in text.splitlines()
        if _TOOLING_ROW.search(line) and _NOT_EVERY_PROJECTS not in line
    ]


@pytest.mark.parametrize(
    "relpath",
    [
        *(f".claude/commands/{name}.md" for name in COMMAND_FILES),
        *(f".claude/agents/{name}.md" for name in AGENT_FILES),
    ],
)
def test_no_composed_command_or_role_of_this_repository_states_a_tool(relpath: str) -> None:
    assert _rows((REPO_ROOT / relpath).read_text(encoding="utf-8")) == []


def test_this_repositorys_core_states_a_tool_only_inside_its_regions() -> None:
    """The project layer is this repository's own text and is read by no reader; skip it."""
    text = _CLAUDE_MD.read_text(encoding="utf-8")
    composed = text.split("\n## Project layer", 1)[0]
    assert _rows(blank_auto_regions(composed)) == []


def test_this_repositorys_stack_commands_are_the_ones_its_project_info_reads() -> None:
    text = _CLAUDE_MD.read_text(encoding="utf-8")
    assert "<!-- beadloom:auto-start stack-commands -->" in text
    assert render_auto_regions(text, REPO_ROOT)[1] == []
    assert "- **Linter/formatter:** ruff (lint)\n" in text
    assert "uv run ruff check src/ tests/      # 2. lint\n" in text
    assert "ruff format --check" not in text
