"""The STACK section's commands name the tools the project declares (BDL-UX #490).

``beadloom-w2dq``. The Python stack overlay of CLAUDE.md wrote ``uv run pytest``,
``uv run ruff check src/ tests/`` and ``uv run mypy src/`` for every Python project, as fixed
text. Measured on 2026-10-28 at ``599c4980``: a project whose ``pyproject.toml`` declares
nothing but its ``[project]`` table got all three, while its project-info region read
``- **Stack:** Python`` alone. The commands are now the ``stack-commands`` auto-region,
rendered from the reading the project-info region's tool lines take, so the two sections of
one file name the same tools with the same qualifiers, and a tool the project does not
declare is named by neither.
"""

from __future__ import annotations

import itertools
from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner import _render_project_info_section, render_auto_regions

if TYPE_CHECKING:
    from pathlib import Path


def _line(command: str, comment: str) -> str:
    """One command of the region, its comment in the column the shipped overlay used."""
    return f"{command:<34} # {comment}"


_START = "<!-- beadloom:auto-start stack-commands -->\n"
_END = "<!-- beadloom:auto-end -->"
_CARRIER = f"## STACK\n\n{_START}placeholder\n{_END}\n"

_FENCE_OPEN = "```bash"
_FENCE_CLOSE = "```"
_GATE = _line("beadloom ci", "the full pre-push Gate (rc 0 required)")
_NO_TESTS = (
    "# no test command: pytest is not among the names Beadloom read from the project's manifests"
)
_NO_LINT = (
    "# no lint command: ruff is not among the names Beadloom read from the project's manifests"
)
_NO_TYPES = (
    "# no type-check command: mypy is not among the names Beadloom read from the project's "
    "manifests"
)
_RUFF_UNCONFIGURED = (
    "# no ruff command: ruff is declared and Beadloom read no lint or format configuration of it"
)
_MYPY_WITHOUT_SRC = (
    "# no mypy command: mypy is declared and the project has no src/ directory to name"
)
_LOOP = (
    'for v in $(beadloom rooms --dimension python); do uv run mypy --python-version "$v" src/; '
    "done"
)


def _write(root: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def _pyproject(dev: list[str], tables: str = "") -> str:
    listed = ", ".join(f'"{name}"' for name in dev)
    return (
        '[project]\nname = "app"\nversion = "1.0.0"\n\n'
        f"[dependency-groups]\ndev = [{listed}]\n{tables}"
    )


def _region(root: Path) -> list[str]:
    """The lines the ``stack-commands`` region holds after it is rendered for *root*."""
    text, _changed = render_auto_regions(_CARRIER, root)
    start = text.index(_START) + len(_START)
    return text[start : text.index(_END, start)].splitlines()


def _commands(root: Path) -> list[str]:
    """The region's lines inside its fence."""
    lines = _region(root)
    assert lines[0] == _FENCE_OPEN, lines
    assert lines[-1] == _FENCE_CLOSE, lines
    return lines[1:-1]


# ---------------------------------------------------------------------------
# A project declaring nothing is given no tool command, and is told why.
# ---------------------------------------------------------------------------


def test_a_project_declaring_nothing_but_its_project_table_is_given_no_tool_command(
    tmp_path: Path,
) -> None:
    _write(tmp_path, {"pyproject.toml": '[project]\nname = "bare"\nversion = "0.0.1"\n'})
    assert _commands(tmp_path) == [_NO_TESTS, _NO_LINT, _NO_TYPES, _GATE]


def test_a_project_with_no_manifest_is_given_no_tool_command(tmp_path: Path) -> None:
    assert _commands(tmp_path) == [_NO_TESTS, _NO_LINT, _NO_TYPES, _GATE]


def test_the_region_is_rendered_and_reported_changed(tmp_path: Path) -> None:
    _text, changed = render_auto_regions(_CARRIER, tmp_path)
    assert changed == ["stack-commands"]


# ---------------------------------------------------------------------------
# The test command.
# ---------------------------------------------------------------------------


def test_a_declared_pytest_is_given_its_command(tmp_path: Path) -> None:
    _write(tmp_path, {"pyproject.toml": _pyproject(["pytest"])})
    assert _commands(tmp_path)[0] == _line("pytest", "1. tests pass")


def test_pytest_cov_alone_declares_no_pytest_and_is_given_no_test_command(
    tmp_path: Path,
) -> None:
    _write(tmp_path, {"pyproject.toml": _pyproject(["pytest-cov"])})
    assert _commands(tmp_path)[0] == _NO_TESTS


def test_a_ruff_or_mypy_table_alone_declares_neither(tmp_path: Path) -> None:
    tables = '\n[tool.ruff.lint]\nselect = ["E"]\n\n[tool.mypy]\nstrict = true\n'
    _write(tmp_path, {"pyproject.toml": _pyproject([], tables), "src/app/__init__.py": ""})
    assert _commands(tmp_path) == [_NO_TESTS, _NO_LINT, _NO_TYPES, _GATE]


# ---------------------------------------------------------------------------
# The runner, uv: read from a uv.lock or a [tool.uv] table, never assumed.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("files", "prefix"),
    [
        ({"uv.lock": "version = 1\n"}, "uv run "),
        ({"pyproject.toml": _pyproject(["pytest"], "\n[tool.uv]\npackage = true\n")}, "uv run "),
        (
            {
                "pyproject.toml": _pyproject(
                    ["pytest"], "\n[tool.uv.sources]\napp = { workspace = true }\n"
                )
            },
            "uv run ",
        ),
        ({"poetry.lock": "# poetry\n"}, ""),
        ({"pyproject.toml": _pyproject(["pytest"], "\n# [tool.uv]\n")}, ""),
        ({"pyproject.toml": _pyproject(["pytest"], "\n[tool.uvicorn]\nport = 1\n")}, ""),
        ({"pyproject.toml": _pyproject(["pytest", "uv"])}, ""),
    ],
    ids=[
        "uv-lock",
        "tool-uv-table",
        "tool-uv-sub-table",
        "poetry-lock",
        "commented-tool-uv",
        "another-table-starting-with-uv",
        "uv-as-a-dependency-name",
    ],
)
def test_uv_prefixes_the_commands_only_where_the_project_runs_through_it(
    tmp_path: Path, files: dict[str, str], prefix: str
) -> None:
    _write(tmp_path, {"pyproject.toml": _pyproject(["pytest"]), **files})
    assert _commands(tmp_path)[0] == _line(f"{prefix}pytest", "1. tests pass")


# ---------------------------------------------------------------------------
# The linter, ruff: one command per mode the project configures.
# ---------------------------------------------------------------------------

_RUFF_LINT = '\n[tool.ruff.lint]\nselect = ["E"]\n'
_RUFF_FORMAT = '\n[tool.ruff.format]\nquote-style = "single"\n'


@pytest.mark.parametrize(
    ("tables", "expected"),
    [
        ("", [_RUFF_UNCONFIGURED]),
        ("\n[tool.ruff]\nline-length = 99\n", [_RUFF_UNCONFIGURED]),
        (_RUFF_LINT, [_line("ruff check src/ tests/", "2. lint")]),
        (_RUFF_FORMAT, [_line("ruff format --check src/ tests/", "2. format")]),
        (
            _RUFF_LINT + _RUFF_FORMAT,
            [
                _line("ruff check src/ tests/", "2. lint"),
                _line("ruff format --check src/ tests/", "2. format"),
            ],
        ),
    ],
    ids=["no-configuration", "settings-only", "lint", "format", "lint-and-format"],
)
def test_ruff_is_given_a_command_for_each_mode_it_is_configured_for(
    tmp_path: Path, tables: str, expected: list[str]
) -> None:
    _write(
        tmp_path,
        {
            "pyproject.toml": _pyproject(["ruff"], tables),
            "src/app/__init__.py": "",
            "tests/__init__.py": "",
        },
    )
    assert _commands(tmp_path) == [_NO_TESTS, *expected, _NO_TYPES, _GATE]


def test_a_ruff_format_hook_is_read_as_the_format_mode(tmp_path: Path) -> None:
    hooks = (
        "repos:\n- repo: https://github.com/astral-sh/ruff-pre-commit\n  rev: v0.6.0\n"
        "  hooks:\n  - id: ruff-format\n"
    )
    _write(
        tmp_path,
        {
            "pyproject.toml": _pyproject(["ruff"]),
            ".pre-commit-config.yaml": hooks,
            "src/app/__init__.py": "",
        },
    )
    assert _commands(tmp_path)[1] == _line("ruff format --check src/", "2. format")


@pytest.mark.parametrize(
    ("directories", "target"),
    [
        (["src/app/__init__.py", "tests/__init__.py"], " src/ tests/"),
        (["src/app/__init__.py"], " src/"),
        (["tests/__init__.py"], ""),
        ([], ""),
    ],
    ids=["src-and-tests", "src-only", "tests-only", "neither"],
)
def test_the_lint_command_names_the_directories_the_project_has(
    tmp_path: Path, directories: list[str], target: str
) -> None:
    _write(
        tmp_path,
        {"pyproject.toml": _pyproject(["ruff"], _RUFF_LINT), **dict.fromkeys(directories, "")},
    )
    assert _commands(tmp_path)[1] == _line(f"ruff check{target}", "2. lint")


# ---------------------------------------------------------------------------
# The type checker, mypy: its command, its strict mode, and the loop over the rooms.
# ---------------------------------------------------------------------------


def test_a_strict_mypy_is_given_its_command_and_the_loop_over_the_rooms(tmp_path: Path) -> None:
    _write(
        tmp_path,
        {
            "pyproject.toml": _pyproject(["mypy"], "\n[tool.mypy]\nstrict = true\n"),
            "uv.lock": "version = 1\n",
            "src/app/__init__.py": "",
        },
    )
    assert _commands(tmp_path)[2:4] == [
        _line("uv run mypy src/", "2. types (strict)"),
        _LOOP,
    ]


def test_a_mypy_that_is_not_strict_is_not_called_strict(tmp_path: Path) -> None:
    _write(
        tmp_path,
        {
            "pyproject.toml": _pyproject(["mypy"], "\n[tool.mypy]\nstrict = false\n"),
            "src/app/__init__.py": "",
        },
    )
    assert _commands(tmp_path)[2:4] == [
        _line("mypy src/", "2. types"),
        'for v in $(beadloom rooms --dimension python); do mypy --python-version "$v" src/; done',
    ]


def test_a_mypy_with_no_src_directory_is_given_no_command(tmp_path: Path) -> None:
    _write(tmp_path, {"pyproject.toml": _pyproject(["mypy"])})
    assert _commands(tmp_path) == [_NO_TESTS, _NO_LINT, _MYPY_WITHOUT_SRC, _GATE]


# ---------------------------------------------------------------------------
# This repository's toolchain, as a fixture: the commands it composed before, less one claim.
# ---------------------------------------------------------------------------


def test_a_project_declaring_this_repositorys_toolchain_gets_its_commands(
    tmp_path: Path,
) -> None:
    tables = _RUFF_LINT + "\n[tool.mypy]\nstrict = true\n"
    _write(
        tmp_path,
        {
            "pyproject.toml": _pyproject(["pytest", "pytest-cov", "ruff", "mypy"], tables),
            "uv.lock": "version = 1\n",
            "src/app/__init__.py": "",
            "tests/__init__.py": "",
        },
    )
    assert _region(tmp_path) == [
        _FENCE_OPEN,
        "uv run pytest                      # 1. tests pass",
        "uv run ruff check src/ tests/      # 2. lint",
        "uv run mypy src/                   # 2. types (strict)",
        _LOOP,
        _GATE,
        _FENCE_CLOSE,
    ]


# ---------------------------------------------------------------------------
# One reading: the region and the project-info lines name the same tools, the same way.
# ---------------------------------------------------------------------------

_DEPENDENCY_SETS = [[], ["pytest"], ["ruff"], ["mypy"], ["pytest", "ruff", "mypy"]]
_CONFIGURATIONS = {
    "none": "",
    "lint": _RUFF_LINT,
    "format": _RUFF_FORMAT,
    "lint-format-strict": _RUFF_LINT + _RUFF_FORMAT + "\n[tool.mypy]\nstrict = true\n",
    "not-strict": "\n[tool.mypy]\nstrict = false\n",
}


@pytest.mark.parametrize(
    ("dependencies", "configuration"),
    list(itertools.product(_DEPENDENCY_SETS, _CONFIGURATIONS)),
)
def test_the_region_and_the_project_info_lines_read_one_answer(
    tmp_path: Path, dependencies: list[str], configuration: str
) -> None:
    _write(
        tmp_path,
        {
            "pyproject.toml": _pyproject(dependencies, _CONFIGURATIONS[configuration]),
            "src/app/__init__.py": "",
            "tests/__init__.py": "",
        },
    )
    info = _render_project_info_section(tmp_path)
    commands = "\n".join(_commands(tmp_path))
    assert ("- **Tests:** pytest" in info) == ("pytest  " in commands)
    assert ("- **Linter/formatter:** ruff" in info) == ("no lint command" not in commands)
    assert ("(lint" in info) == ("ruff check" in commands)
    assert ("format)" in info) == ("ruff format --check" in commands)
    assert ("- **Type checking:** mypy" in info) == ("mypy src/" in commands)
    assert ("mypy --strict" in info) == ("(strict)" in commands)
