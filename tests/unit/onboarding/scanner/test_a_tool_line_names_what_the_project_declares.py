"""The project-info region's tool lines name what the project declares (BDL-UX #476).

``beadloom-cjwe``. The renderer wrote ``**Tests:** pytest``, the ruff line and the mypy line
when the tool's name occurred anywhere in the concatenated manifest text: in a comment, in
another package's name, in a module ``go.mod`` excludes, in a tool's configuration table.
Doctor then read the line as a claim and found nothing the project declares behind it.
Measured on 2026-10-27 at ``cb78e04f`` by ``beadloom-fn16``: over a ``go.mod`` whose only
``pytest`` is the excluded module ``example.com/pytest-shim``, the region read
``- **Stack:** TypeScript`` and ``- **Tests:** pytest`` while the declared names were
``('real',)``. A tool line is now written when the tool is one of the names
:func:`declared_dependency_names` reads, the reader doctor's test-framework sub-check uses.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner import _render_project_info_section

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

_TESTS = "- **Tests:** pytest"
_TESTS_WITH_COV = "- **Tests:** pytest + pytest-cov"
#: The linter and type-checking lines of a manifest that configures neither tool: since
#: BDL-UX #488 (``beadloom-b0jl``) a qualifier is written only when the project configures it.
_RUFF = "- **Linter/formatter:** ruff"
_MYPY = "- **Type checking:** mypy"
_LINE_OF = {"pytest": _TESTS, "ruff": _RUFF, "mypy": _MYPY}
_TOOL_PREFIXES = ("- **Tests:**", "- **Linter/formatter:**", "- **Type checking:**")

#: A name holding each tool's name inside it, as a real package of each ecosystem does.
_INSIDE = {"pytest": "pytest-shim", "ruff": "ruff-lsp", "mypy": "mypy-extensions"}


def _pyproject(names: list[str]) -> tuple[str, str]:
    listed = ", ".join(f'"{name}"' for name in names)
    return "pyproject.toml", f'[project]\nname = "app"\ndependencies = [{listed}]\n'


def _poetry(names: list[str]) -> tuple[str, str]:
    body = "".join(f'{name} = "^1"\n' for name in names)
    return "pyproject.toml", (
        f'[tool.poetry]\nname = "app"\n\n[tool.poetry.group.dev.dependencies]\n{body}'
    )


def _package_json(names: list[str]) -> tuple[str, str]:
    listed = ", ".join(f'"{name}": "1.0.0"' for name in names)
    return "package.json", f'{{"name": "app", "devDependencies": {{{listed}}}}}\n'


def _cargo(names: list[str]) -> tuple[str, str]:
    body = "".join(f'{name} = "1"\n' for name in names)
    return "Cargo.toml", f'[package]\nname = "app"\n\n[dev-dependencies]\n{body}'


def _go_mod(names: list[str]) -> tuple[str, str]:
    body = "".join(f"\texample.com/{name} v1.0.0\n" for name in names)
    return "go.mod", f"module example.com/app\n\ngo 1.22\n\nrequire (\n{body})\n"


def _gemfile(names: list[str]) -> tuple[str, str]:
    body = "".join(f'gem "{name}"\n' for name in names)
    return "Gemfile", f'source "https://rubygems.org"\n{body}'


def _gradle(names: list[str]) -> tuple[str, str]:
    body = "".join(f'    testImplementation "org.example:{name}:1.0"\n' for name in names)
    return "build.gradle", f"dependencies {{\n{body}}}\n"


def _pom(names: list[str]) -> tuple[str, str]:
    body = "".join(
        f"<dependency><groupId>org.example</groupId><artifactId>{name}</artifactId></dependency>\n"
        for name in names
    )
    return "pom.xml", f"<project>\n<dependencies>\n{body}</dependencies>\n</project>\n"


#: Each manifest format the renderer reads, as a manifest declaring the names it is given.
_FORMATS: dict[str, Callable[[list[str]], tuple[str, str]]] = {
    "pyproject": _pyproject,
    "poetry": _poetry,
    "package.json": _package_json,
    "Cargo.toml": _cargo,
    "go.mod": _go_mod,
    "Gemfile": _gemfile,
    "build.gradle": _gradle,
    "pom.xml": _pom,
}

#: Each format's comment, holding a tool's name, above a manifest declaring only ``real``.
_COMMENT = {
    "pyproject": "# run {tool} before a release\n",
    "poetry": "# run {tool} before a release\n",
    "Cargo.toml": "# run {tool} before a release\n",
    "Gemfile": "# run {tool} before a release\n",
    "go.mod": "// run {tool} before a release\n",
    "build.gradle": "// run {tool} before a release\n",
    "pom.xml": "<!-- run {tool} before a release -->\n",
}


def _write(root: Path, file: str, text: str) -> Path:
    (root / file).write_text(text, encoding="utf-8")
    return root


def _tool_lines(root: Path) -> list[str]:
    return [
        line
        for line in _render_project_info_section(root).splitlines()
        if line.startswith(_TOOL_PREFIXES)
    ]


_EVERY_FORMAT = pytest.mark.parametrize("fmt", sorted(_FORMATS))
_EVERY_TOOL = pytest.mark.parametrize("tool", sorted(_LINE_OF))


# ---------------------------------------------------------------------------
# The two measured manifests
# ---------------------------------------------------------------------------


def test_a_go_mod_excluding_pytest_shim_writes_no_tests_line(tmp_path: Path) -> None:
    """``fn16``'s measured go.mod: ``pytest`` occurs only in a module the project excludes."""
    _write(
        tmp_path,
        "go.mod",
        "module example.com/app\n\ngo 1.22\n\n"
        "require example.com/real v1.0.0\n\n"
        "exclude (\n\texample.com/pytest-shim v1.0.0\n)\n",
    )
    (tmp_path / ".beadloom").mkdir()
    _write(
        tmp_path / ".beadloom",
        "flow.yml",
        "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- typescript\n",
    )

    assert _render_project_info_section(tmp_path) == "- **Stack:** TypeScript\n"


def test_a_pytest_only_in_a_pyproject_comment_writes_no_tests_line(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "pyproject.toml",
        '[project]\nname = "metrics-desk"\nversion = "1.2.3"\n'
        "# run pytest before a release\n"
        'dependencies = ["click"]\n',
    )

    assert _render_project_info_section(tmp_path) == "- **Current version:** 1.2.3\n"


# ---------------------------------------------------------------------------
# A manifest declaring the tool writes the line it wrote before
# ---------------------------------------------------------------------------


@_EVERY_FORMAT
@_EVERY_TOOL
def test_a_declared_tool_writes_its_line(tmp_path: Path, fmt: str, tool: str) -> None:
    _write(tmp_path, *_FORMATS[fmt]([tool]))

    assert _tool_lines(tmp_path) == [_LINE_OF[tool]]


@_EVERY_FORMAT
def test_every_declared_tool_writes_its_line_in_order(tmp_path: Path, fmt: str) -> None:
    _write(tmp_path, *_FORMATS[fmt](["mypy", "ruff", "pytest", "pytest-cov"]))

    assert _tool_lines(tmp_path) == [_TESTS_WITH_COV, _RUFF, _MYPY]


def test_a_name_is_compared_as_python_compares_distribution_names(tmp_path: Path) -> None:
    """Case and ``-``/``_``/``.`` runs do not tell two distributions apart (PEP 503)."""
    _write(tmp_path, *_pyproject(["PyTest", "pytest_cov", "Ruff", "MyPy"]))

    assert _tool_lines(tmp_path) == [_TESTS_WITH_COV, _RUFF, _MYPY]


# ---------------------------------------------------------------------------
# A name the project does not declare writes no line
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("fmt", sorted(_COMMENT))
@_EVERY_TOOL
def test_a_tool_named_only_in_a_comment_writes_no_line(
    tmp_path: Path, fmt: str, tool: str
) -> None:
    file, text = _FORMATS[fmt](["real"])
    _write(tmp_path, file, _COMMENT[fmt].format(tool=tool) + text)

    assert _tool_lines(tmp_path) == []


@_EVERY_TOOL
def test_a_tool_named_only_in_npm_s_comment_key_writes_no_line(tmp_path: Path, tool: str) -> None:
    _write(
        tmp_path,
        "package.json",
        f'{{"//": "run {tool} before a release", "devDependencies": {{"real": "1.0.0"}}}}\n',
    )

    assert _tool_lines(tmp_path) == []


@_EVERY_FORMAT
@_EVERY_TOOL
def test_a_tool_s_name_inside_another_name_writes_no_line(
    tmp_path: Path, fmt: str, tool: str
) -> None:
    _write(tmp_path, *_FORMATS[fmt]([_INSIDE[tool]]))

    assert _tool_lines(tmp_path) == []


@_EVERY_FORMAT
def test_pytest_cov_alone_does_not_declare_pytest(tmp_path: Path, fmt: str) -> None:
    """A plugin is a dependency of its own; the project that declares it names no pytest."""
    _write(tmp_path, *_FORMATS[fmt](["pytest-cov"]))

    assert _tool_lines(tmp_path) == []


@pytest.mark.parametrize(
    ("tool", "table"),
    [
        ("pytest", '[tool.pytest.ini_options]\naddopts = "-q"\n'),
        ("ruff", "[tool.ruff]\nline-length = 99\n"),
        ("mypy", "[tool.mypy]\nstrict = true\n"),
    ],
)
def test_a_tool_s_configuration_table_does_not_declare_it(
    tmp_path: Path, tool: str, table: str
) -> None:
    file, text = _pyproject(["real"])
    _write(tmp_path, file, f"{text}\n{table}")

    assert _tool_lines(tmp_path) == [], tool


# ---------------------------------------------------------------------------
# A manifest Beadloom cannot read, and no manifest
# ---------------------------------------------------------------------------


def test_a_package_json_that_does_not_parse_writes_no_tool_line(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "package.json",
        "{\n  // the web client\n"
        '  "devDependencies": {"pytest": "1", "ruff": "1", "mypy": "1"}\n}\n',
    )

    assert _tool_lines(tmp_path) == []


@_EVERY_FORMAT
def test_a_manifest_that_is_not_utf8_writes_no_tool_line(tmp_path: Path, fmt: str) -> None:
    file, text = _FORMATS[fmt](["pytest", "ruff", "mypy"])
    (tmp_path / file).write_bytes(b"\xff\xfe" + text.encode())

    assert _tool_lines(tmp_path) == []


def test_a_read_manifest_writes_its_lines_beside_an_unread_one(tmp_path: Path) -> None:
    _write(tmp_path, *_pyproject(["pytest"]))
    _write(
        tmp_path, "package.json", '{\n  // the web client\n  "devDependencies": {"ruff": "1"}\n}\n'
    )

    assert _tool_lines(tmp_path) == [_TESTS]


def test_no_manifest_writes_no_tool_line(tmp_path: Path) -> None:
    rendered = _render_project_info_section(tmp_path)

    assert _tool_lines(tmp_path) == []
    assert rendered.startswith("- _No project facts read:")
