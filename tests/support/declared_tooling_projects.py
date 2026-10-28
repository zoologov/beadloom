"""Projects that declare a set of tools, for the BDL-UX #490 scenarios (``beadloom-w2dq``).

Shared by the acceptance steps of two nodes: the STACK commands are rendered by agent-prime
and the commands and roles that no longer state a tool are composed by flow-composer. Each
project is written under the caller's temporary directory and declares Claude and Cursor, so
every scenario reads both tools' copies of the composed flow.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

__all__ = [
    "BOTH_CORES",
    "PYTHON_DECLARATIONS",
    "composed_commands_and_roles",
    "javascript_project",
    "python_project",
]

#: The two files that carry the composed core of a flow declaring Claude and Cursor.
BOTH_CORES: tuple[str, ...] = (".claude/CLAUDE.md", ".cursor/rules/beadloom-flow.mdc")

_FLOW = "tools:\n- claude\n- cursor\narchitecture:\n- ddd\nstack:\n- {stack}\n"

#: Each declaration a scenario names, as the files it is written in beside the flow.
PYTHON_DECLARATIONS: dict[str, dict[str, str]] = {
    "nothing": {"pyproject.toml": '[project]\nname = "bare"\nversion = "0.0.1"\n'},
    "pytest": {
        "pyproject.toml": (
            '[project]\nname = "bare"\nversion = "0.0.1"\n\n'
            '[dependency-groups]\ndev = ["pytest"]\n'
        )
    },
    "pytest, ruff and mypy on uv, with [tool.ruff.lint] and [tool.mypy] strict = true": {
        "pyproject.toml": (
            '[project]\nname = "tooled"\nversion = "1.0.0"\n\n'
            '[dependency-groups]\ndev = ["pytest", "ruff", "mypy"]\n\n'
            '[tool.ruff.lint]\nselect = ["E"]\n\n[tool.mypy]\nstrict = true\n'
        ),
        "uv.lock": "version = 1\n",
        "src/tooled/__init__.py": "",
        "tests/__init__.py": "",
    },
}


def _write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def python_project(root: Path, declaration: str) -> Path:
    """A Python project at *root* writing the files of the named *declaration*."""
    _write(root, {".beadloom/flow.yml": _FLOW.format(stack="python")})
    _write(root, PYTHON_DECLARATIONS[declaration])
    return root


def javascript_project(root: Path, *dev_dependencies: str) -> Path:
    """A JavaScript project at *root* whose ``package.json`` declares *dev_dependencies*."""
    listed = ", ".join(f'"{name}": "*"' for name in dev_dependencies)
    manifest = f'{{"name": "app", "version": "1.0.0", "devDependencies": {{{listed}}}}}\n'
    _write(
        root,
        {".beadloom/flow.yml": _FLOW.format(stack="javascript"), "package.json": manifest},
    )
    return root


def composed_commands_and_roles(root: Path) -> list[Path]:
    """Every command and role file a flow declaring Claude and Cursor composed at *root*."""
    found = [
        *sorted((root / ".claude" / "commands").glob("*.md")),
        *sorted((root / ".claude" / "agents").glob("*.md")),
        *sorted((root / ".cursor" / "agents").glob("*.md")),
        *(
            path
            for path in sorted((root / ".cursor" / "rules").glob("*.mdc"))
            if path.name != "beadloom-flow.mdc"
        ),
    ]
    return found
