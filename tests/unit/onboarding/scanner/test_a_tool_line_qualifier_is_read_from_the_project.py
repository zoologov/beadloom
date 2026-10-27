"""A tool line's qualifier is one the project's configuration of the tool says (BDL-UX #488).

``beadloom-b0jl``. The project-info region wrote ``- **Linter/formatter:** ruff (lint + format)``
for every project declaring ``ruff`` and ``- **Type checking:** mypy --strict`` for every project
declaring ``mypy``: the two qualifiers were Beadloom's own toolchain, constants of the renderer.
Measured on 2026-10-27 at ``227eab43`` by ``beadloom-cjwe`` over a ``pyproject.toml`` declaring
both with ``[tool.mypy] strict = false``. Each qualifier word is now read from the configuration
the tool itself reads, or from a ``.pre-commit-config.yaml`` hook, and dropped when neither
says it.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner import _render_project_info_section

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

_RUFF_PREFIX = "- **Linter/formatter:**"
_MYPY_PREFIX = "- **Type checking:**"

_RUFF = "- **Linter/formatter:** ruff"
_RUFF_LINT = "- **Linter/formatter:** ruff (lint)"
_RUFF_FORMAT = "- **Linter/formatter:** ruff (format)"
_RUFF_BOTH = "- **Linter/formatter:** ruff (lint + format)"
_MYPY = "- **Type checking:** mypy"
_MYPY_STRICT = "- **Type checking:** mypy --strict"

_MYPY_HOOK = "repos:\n- repo: https://github.com/pre-commit/mirrors-mypy\n  rev: v1.11.0\n"


def _ruff_hooks(*ids: str) -> str:
    listed = "".join(f"  - id: {hook}\n" for hook in ids)
    return (
        "repos:\n- repo: https://github.com/astral-sh/ruff-pre-commit\n  rev: v0.6.0\n"
        f"  hooks:\n{listed}"
    )


def _project(names: list[str]) -> str:
    listed = ", ".join(f'"{name}"' for name in names)
    return f'[project]\nname = "app"\ndependencies = [{listed}]\n'


def _dependency_group(names: list[str]) -> str:
    listed = ", ".join(f'"{name}"' for name in names)
    return f'[project]\nname = "app"\n\n[dependency-groups]\ndev = [{listed}]\n'


def _poetry(names: list[str]) -> str:
    body = "".join(f'{name} = "*"\n' for name in names)
    return f'[tool.poetry]\nname = "app"\n\n[tool.poetry.group.dev.dependencies]\n{body}'


#: Each ``pyproject.toml`` shape a Python tool is declared in, as the manifest's text.
_DECLARED_IN: dict[str, Callable[[list[str]], str]] = {
    "[project]": _project,
    "[dependency-groups]": _dependency_group,
    "poetry": _poetry,
}


def _write(root: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        (root / name).write_text(text, encoding="utf-8")
    return root


def _line(root: Path, prefix: str) -> str | None:
    lines = _render_project_info_section(root).splitlines()
    return next((line for line in lines if line.startswith(prefix)), None)


# ---------------------------------------------------------------------------
# The measured manifest
# ---------------------------------------------------------------------------


def test_the_measured_pyproject_writes_neither_qualifier(tmp_path: Path) -> None:
    """``cjwe``'s F2: ruff and mypy declared, ``[tool.mypy] strict = false``, no ruff table."""
    _write(
        tmp_path,
        {"pyproject.toml": _project(["ruff", "mypy"]) + "\n[tool.mypy]\nstrict = false\n"},
    )

    assert _render_project_info_section(tmp_path) == f"{_RUFF}\n{_MYPY}\n"


# ---------------------------------------------------------------------------
# The type-checking line: the configuration mypy reads, in mypy's order, and the hook
# ---------------------------------------------------------------------------

#: ``(tables appended to the manifest, other files, the type-checking line)``.
_MYPY_CASES: dict[str, tuple[str, dict[str, str], str]] = {
    "no configuration": ("", {}, _MYPY),
    "[tool.mypy] strict = true": ("\n[tool.mypy]\nstrict = true\n", {}, _MYPY_STRICT),
    "[tool.mypy] strict = false": ("\n[tool.mypy]\nstrict = false\n", {}, _MYPY),
    "[tool.mypy] without strict": ('\n[tool.mypy]\npython_version = "3.12"\n', {}, _MYPY),
    "[tool.mypy] strict as a string": ('\n[tool.mypy]\nstrict = "True"\n', {}, _MYPY_STRICT),
    "[tool.mypy] strict only in a comment": ("\n[tool.mypy]\n# strict = true\n", {}, _MYPY),
    "an indented [tool.mypy]": ("\n  [tool.mypy]\n  strict = true\n", {}, _MYPY_STRICT),
    "strict in an overrides array of tables": (
        '\n[tool.mypy]\nwarn_unused_configs = true\n\n[[tool.mypy.overrides]]\nmodule = "a"\n'
        "strict = true\n",
        {},
        _MYPY,
    ),
    "mypy.ini strict = True": ("", {"mypy.ini": "[mypy]\nstrict = True\n"}, _MYPY_STRICT),
    ".mypy.ini strict = yes": ("", {".mypy.ini": "[mypy]\nstrict = yes\n"}, _MYPY_STRICT),
    "setup.cfg strict = 1": (
        "",
        {"setup.cfg": "[metadata]\nname = app\n\n[mypy]\nstrict = 1\n"},
        _MYPY_STRICT,
    ),
    "setup.cfg strict = off": ("", {"setup.cfg": "[mypy]\nstrict = off\n"}, _MYPY),
    "mypy.ini read before [tool.mypy]": (
        "\n[tool.mypy]\nstrict = true\n",
        {"mypy.ini": "[mypy]\nwarn_unused_configs = True\n"},
        _MYPY,
    ),
    "mypy.ini without a [mypy] section still read before [tool.mypy]": (
        "\n[tool.mypy]\nstrict = true\n",
        {"mypy.ini": "[mypy-app.*]\nignore_errors = True\n"},
        _MYPY,
    ),
    "a mypy.ini that does not parse is passed over": (
        "\n[tool.mypy]\nstrict = true\n",
        {"mypy.ini": "strict = True\n"},
        _MYPY_STRICT,
    ),
    "[tool.mypy] read before setup.cfg": (
        "\n[tool.mypy]\nstrict = false\n",
        {"setup.cfg": "[mypy]\nstrict = true\n"},
        _MYPY,
    ),
    "an overrides array alone is mypy's table, read before setup.cfg": (
        '\n[[tool.mypy.overrides]]\nmodule = "a"\nignore_errors = true\n',
        {"setup.cfg": "[mypy]\nstrict = true\n"},
        _MYPY,
    ),
    "setup.cfg without [mypy] is passed over": (
        "",
        {"setup.cfg": "[metadata]\nname = app\n", ".mypy.ini": "[mypy]\nstrict = on\n"},
        _MYPY_STRICT,
    ),
    "a mypy hook with --strict": (
        "",
        {".pre-commit-config.yaml": f"{_MYPY_HOOK}  hooks:\n  - id: mypy\n    args: [--strict]\n"},
        _MYPY_STRICT,
    ),
    "a mypy hook without --strict": (
        "",
        {".pre-commit-config.yaml": f"{_MYPY_HOOK}  hooks:\n  - id: mypy\n"},
        _MYPY,
    ),
    "--strict on another hook": (
        "",
        {
            ".pre-commit-config.yaml": (
                f"{_MYPY_HOOK}  hooks:\n  - id: pyright\n    args: [--strict]\n"
            )
        },
        _MYPY,
    ),
    "a Makefile running mypy --strict": (
        "",
        {"Makefile": "check:\n\tmypy --strict src/\n"},
        _MYPY,
    ),
    "a tox.ini running mypy --strict": (
        "",
        {"tox.ini": "[testenv:types]\ncommands = mypy --strict src\n"},
        _MYPY,
    ),
}


@pytest.mark.parametrize("declared_in", sorted(_DECLARED_IN))
@pytest.mark.parametrize("case", sorted(_MYPY_CASES))
def test_the_type_checking_line_says_strict_only_when_the_project_does(
    tmp_path: Path, case: str, declared_in: str
) -> None:
    tables, files, line = _MYPY_CASES[case]
    _write(tmp_path, {"pyproject.toml": _DECLARED_IN[declared_in](["mypy"]) + tables, **files})

    assert _line(tmp_path, _MYPY_PREFIX) == line


# ---------------------------------------------------------------------------
# The linter line: the configuration ruff reads, in ruff's order, and the pre-commit hooks
# ---------------------------------------------------------------------------

_FORMAT_TABLE = '\n[tool.ruff.format]\nquote-style = "single"\n'
_LINT_TABLE = '\n[tool.ruff.lint]\nselect = ["E", "F"]\n'

#: ``(tables appended to the manifest, other files, the linter line)``.
_RUFF_CASES: dict[str, tuple[str, dict[str, str], str]] = {
    "no configuration": ("", {}, _RUFF),
    "[tool.ruff] line-length only": ("\n[tool.ruff]\nline-length = 100\n", {}, _RUFF),
    "[tool.ruff.lint]": (_LINT_TABLE, {}, _RUFF_LINT),
    "[tool.ruff.lint.isort] alone": (
        '\n[tool.ruff.lint.isort]\nknown-first-party = ["app"]\n',
        {},
        _RUFF_LINT,
    ),
    "[tool.ruff.format]": (_FORMAT_TABLE, {}, _RUFF_FORMAT),
    "[tool.ruff.format] before [tool.ruff.lint]": (_FORMAT_TABLE + _LINT_TABLE, {}, _RUFF_BOTH),
    "a legacy top-level select": ('\n[tool.ruff]\nselect = ["E"]\n', {}, _RUFF_LINT),
    "a legacy [tool.ruff.per-file-ignores] table": (
        '\n[tool.ruff.per-file-ignores]\n"tests/*" = ["S101"]\n',
        {},
        _RUFF_LINT,
    ),
    "a dotted format key": ('\n[tool.ruff]\nformat.quote-style = "single"\n', {}, _RUFF_FORMAT),
    "an inline lint table": ('\n[tool.ruff]\nlint = { select = ["E"] }\n', {}, _RUFF_LINT),
    "a format table only in a comment": ("\n[tool.ruff]\n# [tool.ruff.format]\n", {}, _RUFF),
    "ruff.toml [lint] and [format]": (
        "",
        {"ruff.toml": '[lint]\nselect = ["E"]\n\n[format]\nquote-style = "single"\n'},
        _RUFF_BOTH,
    ),
    "ruff.toml top-level select": ("", {"ruff.toml": 'select = ["E"]\n'}, _RUFF_LINT),
    ".ruff.toml [format]": (
        "",
        {".ruff.toml": '[format]\nquote-style = "single"\n'},
        _RUFF_FORMAT,
    ),
    ".ruff.toml read before ruff.toml": (
        "",
        {".ruff.toml": "line-length = 100\n", "ruff.toml": '[format]\nquote-style = "single"\n'},
        _RUFF,
    ),
    "ruff.toml read before [tool.ruff.format]": (
        _FORMAT_TABLE,
        {"ruff.toml": "line-length = 100\n"},
        _RUFF,
    ),
    "the ruff and ruff-format hooks": (
        "",
        {".pre-commit-config.yaml": _ruff_hooks("ruff", "ruff-format")},
        _RUFF_BOTH,
    ),
    "the ruff-check hook": (
        "",
        {".pre-commit-config.yaml": _ruff_hooks("ruff-check")},
        _RUFF_LINT,
    ),
    "the ruff-format hook": (
        "",
        {".pre-commit-config.yaml": _ruff_hooks("ruff-format")},
        _RUFF_FORMAT,
    ),
    "[tool.ruff.lint] and the ruff-format hook": (
        _LINT_TABLE,
        {".pre-commit-config.yaml": _ruff_hooks("ruff-format")},
        _RUFF_BOTH,
    ),
    "a pre-commit file that is not YAML": ("", {".pre-commit-config.yaml": "repos: [\n"}, _RUFF),
    "a pre-commit file that is no mapping": (
        "",
        {".pre-commit-config.yaml": "- ruff-format\n"},
        _RUFF,
    ),
    "a pre-commit file with malformed repos": (
        "",
        {
            ".pre-commit-config.yaml": (
                "repos:\n- ruff-format\n- hooks: ruff\n- hooks: [7, {id: 3}]\n"
            )
        },
        _RUFF,
    ),
    "a Makefile running ruff format": ("", {"Makefile": "fmt:\n\truff format .\n"}, _RUFF),
}


@pytest.mark.parametrize("declared_in", sorted(_DECLARED_IN))
@pytest.mark.parametrize("case", sorted(_RUFF_CASES))
def test_the_linter_line_names_only_the_modes_the_project_configures(
    tmp_path: Path, case: str, declared_in: str
) -> None:
    tables, files, line = _RUFF_CASES[case]
    _write(tmp_path, {"pyproject.toml": _DECLARED_IN[declared_in](["ruff"]) + tables, **files})

    assert _line(tmp_path, _RUFF_PREFIX) == line


# ---------------------------------------------------------------------------
# The qualifier follows the configuration, wherever the tool is declared
# ---------------------------------------------------------------------------


def test_a_tool_declared_in_package_json_reads_its_configuration_from_pyproject(
    tmp_path: Path,
) -> None:
    _write(
        tmp_path,
        {
            "package.json": json.dumps({"devDependencies": {"ruff": "1", "mypy": "1"}}),
            "pyproject.toml": _LINT_TABLE.lstrip()
            + _FORMAT_TABLE
            + "\n[tool.mypy]\nstrict = true\n",
        },
    )

    assert _render_project_info_section(tmp_path) == f"{_RUFF_BOTH}\n{_MYPY_STRICT}\n"


def test_a_configuration_writes_no_line_for_a_tool_the_project_does_not_declare(
    tmp_path: Path,
) -> None:
    _write(
        tmp_path,
        {
            "pyproject.toml": _project(["click"])
            + _LINT_TABLE
            + _FORMAT_TABLE
            + "\n[tool.mypy]\nstrict = true\n",
            ".pre-commit-config.yaml": _ruff_hooks("ruff", "ruff-format"),
        },
    )

    assert _line(tmp_path, _RUFF_PREFIX) is None
    assert _line(tmp_path, _MYPY_PREFIX) is None


def test_a_configuration_file_that_is_not_utf8_says_nothing(tmp_path: Path) -> None:
    _write(tmp_path, {"pyproject.toml": _project(["ruff", "mypy"])})
    (tmp_path / "ruff.toml").write_bytes(b"\xff\xfe[format]\n")
    (tmp_path / "mypy.ini").write_bytes(b"\xff\xfe[mypy]\nstrict = True\n")

    assert _render_project_info_section(tmp_path) == f"{_RUFF}\n{_MYPY}\n"
