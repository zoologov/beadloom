"""The ``stack-commands`` auto-region: the commands of the Python STACK section, per project.

The Python stack overlay of the composed core lists the commands its completion checklist
refers to. Until BDL-UX #490 (``beadloom-w2dq``) they were fixed text — ``uv run pytest``,
``uv run ruff check src/ tests/`` and ``uv run mypy src/`` — written for every Python project
outside every auto-region, so no project was read for them and no later edit of its manifest
reached them. They are now this region, rendered from
:func:`~beadloom.onboarding.scanner.declared_tooling.read_declared_tooling`, the reading the
``project-info`` tool lines take, and re-rendered by ``beadloom setup-rules --refresh`` with
the other regions.

One command is written per tool the project declares, with what its configuration says:

* ``pytest`` for a declared pytest;
* ``ruff check`` when ruff's lint mode is read, ``ruff format --check`` when its format mode
  is, and neither when ruff is declared with no mode read;
* ``mypy src/`` for a declared mypy when the project has a ``src/`` directory, the comment
  saying ``(strict)`` only when mypy's configuration does, followed by the loop that runs it
  once per Python room the project declares;
* ``uv run`` before each of them only when the project runs its tools through uv.

A tool that gets no command is named in a comment saying why, so a region holding no command
reads as what was looked for rather than as a project that needs none. The Gate's command,
``beadloom ci``, is Beadloom's own and is written for every project.
"""

# beadloom:domain=onboarding
# beadloom:feature=agent-prime

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.onboarding.scanner.declared_tooling import DeclaredTooling, read_declared_tooling
from beadloom.onboarding.scanner.tool_configuration import FORMAT, LINT

if TYPE_CHECKING:
    from pathlib import Path

__all__ = ["STACK_COMMANDS_REGION", "render_stack_commands_section"]

#: The name of the auto-region the Python STACK overlay of the composed core carries.
STACK_COMMANDS_REGION = "stack-commands"

#: The column the shipped overlay wrote each command's comment in, kept so this repository's
#: commands read as they did before they were rendered.
_COMMENT_COLUMN = 34

#: The two directories a lint and type-check command names, when the project has them.
_SOURCE_DIR = "src"
_TESTS_DIR = "tests"

_GATE = ("beadloom ci", "the full pre-push Gate (rc 0 required)")
_NOT_READ = "is not among the names Beadloom read from the project's manifests"


def _line(command: str, comment: str) -> str:
    return f"{command:<{_COMMENT_COLUMN}} # {comment}"


def _test_lines(tooling: DeclaredTooling, run: str) -> list[str]:
    if not tooling.declares("pytest"):
        return [f"# no test command: pytest {_NOT_READ}"]
    return [_line(f"{run}pytest", "1. tests pass")]


def _lint_lines(tooling: DeclaredTooling, run: str, project_root: Path) -> list[str]:
    if not tooling.declares("ruff"):
        return [f"# no lint command: ruff {_NOT_READ}"]
    if not tooling.ruff_modes:
        return [
            "# no ruff command: ruff is declared and Beadloom read no lint or format "
            "configuration of it"
        ]
    targets = ""
    if (project_root / _SOURCE_DIR).is_dir():
        present = [d for d in (_SOURCE_DIR, _TESTS_DIR) if (project_root / d).is_dir()]
        targets = "".join(f" {d}/" for d in present)
    lines: list[str] = []
    if LINT in tooling.ruff_modes:
        lines.append(_line(f"{run}ruff check{targets}", "2. lint"))
    if FORMAT in tooling.ruff_modes:
        lines.append(_line(f"{run}ruff format --check{targets}", "2. format"))
    return lines


def _type_lines(tooling: DeclaredTooling, run: str, project_root: Path) -> list[str]:
    if not tooling.declares("mypy"):
        return [f"# no type-check command: mypy {_NOT_READ}"]
    if not (project_root / _SOURCE_DIR).is_dir():
        return [
            "# no mypy command: mypy is declared and the project has no src/ directory to name"
        ]
    strict = " (strict)" if tooling.mypy_strict else ""
    return [
        _line(f"{run}mypy {_SOURCE_DIR}/", f"2. types{strict}"),
        f"for v in $(beadloom rooms --dimension python); do {run}mypy --python-version "
        f'"$v" {_SOURCE_DIR}/; done',
    ]


def render_stack_commands_section(project_root: Path) -> str:
    """The body of the ``stack-commands`` region for *project_root*: one fenced shell block.

    The returned string does not include the marker comments.
    """
    tooling = read_declared_tooling(project_root)
    run = "uv run " if tooling.uv else ""
    lines = [
        "```bash",
        *_test_lines(tooling, run),
        *_lint_lines(tooling, run, project_root),
        *_type_lines(tooling, run, project_root),
        _line(*_GATE),
        "```",
    ]
    return "\n".join(lines) + "\n"
