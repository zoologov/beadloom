"""The tools a project declares and how it runs them: one reading, shared by two renderers.

Two auto-regions of the composed core name the project's tools. The ``project-info`` region
writes a line per declared tool (``**Tests:**``, ``**Linter/formatter:**``,
``**Type checking:**``), and the ``stack-commands`` region of the Python STACK section writes
the command that runs each one. Until BDL-UX #490 (``beadloom-w2dq``) the commands were fixed
text in the stack overlay — ``uv run pytest``, ``uv run ruff check src/ tests/`` and
``uv run mypy src/`` for every Python project — so one composed file could name ``ruff (lint)``
in its section 0.1 and run ``ruff`` for a project that never declared it in its STACK section.
Both regions now read :func:`read_declared_tooling`, so they name the same tools with the
same qualifiers, and a tool it does not find is named by neither.

What is read, each from the project and never assumed:

* **the names the project declares** — :func:`declared_dependency_names`, compared as Python's
  packaging compares distribution names (:func:`comparable_name`);
* **how it configures ruff and mypy** —
  :mod:`~beadloom.onboarding.scanner.tool_configuration`, asked only about a declared tool;
* **whether it runs its tools through uv** — :func:`declares_uv`.
"""

# beadloom:domain=onboarding
# beadloom:feature=agent-prime

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.onboarding.scanner.known_test_tools import comparable_name
from beadloom.onboarding.scanner.manifest_comments import toml_without_comments
from beadloom.onboarding.scanner.project_facts import (
    _read,
    _toml_headers,
    declared_dependency_names,
)
from beadloom.onboarding.scanner.tool_configuration import (
    configured_ruff_modes,
    configures_mypy_strict,
)

if TYPE_CHECKING:
    from pathlib import Path

__all__ = ["DeclaredTooling", "declares_uv", "read_declared_tooling"]

#: The lockfile uv writes, and the ``pyproject.toml`` table uv reads its settings from.
_UV_LOCK = "uv.lock"
_UV_TABLE = "tool.uv"


@dataclass(frozen=True)
class DeclaredTooling:
    """What the project declares about the tools the composed core names.

    ``names`` are the declared names in their comparable form. ``ruff_modes`` and
    ``mypy_strict`` are read only for a declared tool, so an undeclared ruff has no modes and
    an undeclared mypy is not strict, whatever their configuration says.
    """

    names: frozenset[str]
    ruff_modes: tuple[str, ...]
    mypy_strict: bool
    uv: bool

    def declares(self, tool: str) -> bool:
        """Whether *tool* is one of the names the project declares."""
        return comparable_name(tool) in self.names


def declares_uv(project_root: Path) -> bool:
    """Whether the project runs its tools through uv: a ``uv.lock``, or a ``[tool.uv]`` table.

    Both are files uv itself writes or reads. ``uv`` named as a dependency is not read as
    either: a project can install uv without running its commands through it. The table is
    found as TOML finds it, so a commented header names nothing and ``[tool.uvicorn]`` is
    another table.
    """
    if (project_root / _UV_LOCK).is_file():
        return True
    text = _read(project_root / "pyproject.toml")
    if text is None:
        return False
    for header in _toml_headers(toml_without_comments(text)):
        name = (header.group("name") or header.group("array") or "").strip()
        if name == _UV_TABLE or name.startswith(f"{_UV_TABLE}."):
            return True
    return False


def read_declared_tooling(project_root: Path) -> DeclaredTooling:
    """The one reading both tool-naming regions are rendered from."""
    names = frozenset(
        comparable_name(name) for name in declared_dependency_names(project_root) or ()
    )
    return DeclaredTooling(
        names=names,
        ruff_modes=configured_ruff_modes(project_root) if "ruff" in names else (),
        mypy_strict="mypy" in names and configures_mypy_strict(project_root),
        uv=declares_uv(project_root),
    )
