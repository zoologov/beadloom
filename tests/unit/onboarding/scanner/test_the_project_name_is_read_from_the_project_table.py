"""The project's name is read from the manifest's project table only (BDL-UX #482).

``beadloom-v3os``. Measured on 2026-10-27 by ``beadloom-jdin`` at ``1dbb6666`` and again on
2026-10-28 at ``36b07a02``: ``manifest_project_name`` returned the first ``name =`` line of any
table. A ``pyproject.toml`` with ``[tool.custom]`` / ``name = "not-the-project"`` before
``[project]`` / ``name = "real"`` returned ``('not-the-project', 'pyproject.toml')``, and a
``Cargo.toml`` with ``[[bin]]`` / ``name = "tool"`` before ``[package]`` returned
``('tool', 'Cargo.toml')``. The name is the heading of a first composition of ``CLAUDE.md``,
the root service ``init`` writes and the ``# Project:`` line of ``prime``.

The name is now read from the project table only, through the table reader BDL-UX #480 made:
``[project]``, then ``[tool.poetry]`` where ``[project]`` declares none, ``[package]`` in
``Cargo.toml``. ``go.mod``'s ``module`` line and ``package.json``'s top-level key were read
that way already, and tests here hold them to it. A manifest whose project table declares no
name names nothing, so the next manifest is read, as it was when no ``name =`` line existed.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner import _detect_project_name, manifest_project_name

if TYPE_CHECKING:
    from pathlib import Path

#: The measured pyproject of #482: a tool table's ``name`` before the project table's.
_PYPROJECT_TOOL_BEFORE_PROJECT = (
    '[tool.custom]\nname = "not-the-project"\n\n[project]\nname = "real"\n'
)

#: The measured Cargo manifest of #482: a ``[[bin]]`` target's ``name`` before ``[package]``.
_CARGO_BIN_BEFORE_PACKAGE = (
    '[[bin]]\nname = "tool"\npath = "src/main.rs"\n\n[package]\nname = "real"\nversion = "0.1.0"\n'
)


def _write(root: Path, files: dict[str, bytes]) -> Path:
    for name, content in files.items():
        (root / name).write_bytes(content)
    return root


def _toml(name: str, text: str) -> dict[str, bytes]:
    return {name: text.encode("utf-8")}


class TestTheMeasuredManifests:
    def test_a_tool_table_before_project_does_not_name_the_project(self, tmp_path: Path) -> None:
        root = _write(tmp_path, _toml("pyproject.toml", _PYPROJECT_TOOL_BEFORE_PROJECT))

        assert manifest_project_name(root) == ("real", "pyproject.toml")

    def test_a_bin_target_before_package_does_not_name_the_project(self, tmp_path: Path) -> None:
        root = _write(tmp_path, _toml("Cargo.toml", _CARGO_BIN_BEFORE_PACKAGE))

        assert manifest_project_name(root) == ("real", "Cargo.toml")


#: Every ``pyproject.toml`` shape of the population, and the name its project table declares.
_PYPROJECT_CASES = {
    "project-then-tool-table": (
        '[project]\nname = "real"\n\n[tool.custom]\nname = "not-the-project"\n',
        "real",
    ),
    "poetry-only": ('[tool.poetry]\nname = "poetry-real"\nversion = "1.0.0"\n', "poetry-real"),
    "project-declares-no-name-poetry-does": (
        '[project]\nversion = "1.0.0"\n\n[tool.poetry]\nname = "poetry-real"\n',
        "poetry-real",
    ),
    "poetry-before-project": (
        '[tool.poetry]\nname = "poetry-name"\n\n[project]\nname = "real"\n',
        "real",
    ),
    "poetry-sub-table-before-poetry": (
        '[tool.poetry.group.dev.dependencies]\nname = "x"\n\n'
        '[tool.poetry]\nname = "poetry-real"\n',
        "poetry-real",
    ),
    "array-of-tables-before-project": (
        '[[tool.mypy.overrides]]\nname = "not-the-project"\n\n[project]\nname = "real"\n',
        "real",
    ),
    "indented-project-header": (
        '[tool.custom]\nname = "not-the-project"\n\n  [project]\n  name = "real"\n',
        "real",
    ),
    "comments-after-header-and-name": (
        '[tool.custom]\nname = "not-the-project"\n\n'
        '[project]  # the project\nname = "real"  # it\n',
        "real",
    ),
    "header-shaped-name-in-a-string-before-project": (
        '[tool.x]\ndesc = """\nname = "fake"\n"""\n\n[project]\nname = "real"\n',
        "real",
    ),
    "single-quoted": (
        "[tool.custom]\nname = 'not-the-project'\n\n[project]\nname = 'real'\n",
        "real",
    ),
}


@pytest.mark.parametrize(
    ("text", "expected"),
    list(_PYPROJECT_CASES.values()),
    ids=list(_PYPROJECT_CASES),
)
def test_a_pyproject_is_named_by_its_project_table(
    tmp_path: Path, text: str, expected: str
) -> None:
    root = _write(tmp_path, _toml("pyproject.toml", text))

    assert manifest_project_name(root) == (expected, "pyproject.toml")


def test_crlf_line_endings_keep_the_project_table(tmp_path: Path) -> None:
    text = b'[tool.custom]\r\nname = "not-the-project"\r\n\r\n[project]\r\nname = "real"\r\n'

    assert manifest_project_name(_write(tmp_path, {"pyproject.toml": text})) == (
        "real",
        "pyproject.toml",
    )


def test_a_byte_order_mark_does_not_hide_the_project_table(tmp_path: Path) -> None:
    text = b'\xef\xbb\xbf[project]\nname = "real"\n'

    assert manifest_project_name(_write(tmp_path, {"pyproject.toml": text})) == (
        "real",
        "pyproject.toml",
    )


#: Every ``Cargo.toml`` shape of the population, and the name ``[package]`` declares.
_CARGO_CASES = {
    "package-only": ('[package]\nname = "real"\nversion = "0.1.0"\n', "real"),
    "dependency-sub-tables-around-package": (
        '[dependencies.serde]\nversion = "1"\n\n[package]\nname = "real"\n\n'
        '[dependencies.tokio]\nversion = "1"\n',
        "real",
    ),
    "metadata-sub-table-before-package": (
        '[package.metadata.docs]\nname = "meta"\n\n[package]\nname = "real"\n',
        "real",
    ),
    "metadata-sub-table-after-package": (
        '[package]\nname = "real"\n\n[package.metadata.docs]\nname = "meta"\n',
        "real",
    ),
    "bin-target-after-package": ('[package]\nname = "real"\n\n[[bin]]\nname = "tool"\n', "real"),
}


@pytest.mark.parametrize(
    ("text", "expected"),
    list(_CARGO_CASES.values()),
    ids=list(_CARGO_CASES),
)
def test_a_cargo_manifest_is_named_by_its_package_table(
    tmp_path: Path, text: str, expected: str
) -> None:
    root = _write(tmp_path, _toml("Cargo.toml", text))

    assert manifest_project_name(root) == (expected, "Cargo.toml")


class TestAManifestWhoseProjectTableDeclaresNoName:
    """The fallback: no name from this manifest, so the next one is read, then the folder."""

    @pytest.mark.parametrize(
        "text",
        [
            '[project]\nversion = "1.0.0"\n\n[tool.other]\nname = "not-the-project"\n',
            '[tool.custom]\nname = "not-the-project"\n',
            "[tool.black]\nline-length = 99\n",
        ],
        ids=["project-without-a-name", "no-project-table", "no-name-anywhere"],
    )
    def test_a_pyproject_names_nothing(self, tmp_path: Path, text: str) -> None:
        root = _write(tmp_path, _toml("pyproject.toml", text))

        assert manifest_project_name(root) is None
        assert _detect_project_name(root) == tmp_path.name

    @pytest.mark.parametrize(
        "text",
        [
            '[workspace]\nmembers = ["a"]\n\n[workspace.metadata.x]\nname = "not-the-project"\n',
            '[workspace]\nmembers = ["a"]\n',
        ],
        ids=["virtual-workspace-with-a-named-table", "virtual-workspace"],
    )
    def test_a_cargo_manifest_names_nothing(self, tmp_path: Path, text: str) -> None:
        root = _write(tmp_path, _toml("Cargo.toml", text))

        assert manifest_project_name(root) is None
        assert _detect_project_name(root) == tmp_path.name

    def test_the_next_manifest_names_the_project(self, tmp_path: Path) -> None:
        root = _write(
            tmp_path,
            {
                "pyproject.toml": (
                    b'[project]\nversion = "1.0.0"\n\n[tool.other]\nname = "not-the-project"\n'
                ),
                "package.json": b'{"name": "js-real"}\n',
            },
        )

        assert manifest_project_name(root) == ("js-real", "package.json")


class TestTheManifestsReadByTheirOwnStructure:
    """``go.mod`` and ``package.json`` were read from their project's own key already."""

    def test_go_mod_is_named_by_its_module_line(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"go.mod": b"module github.com/org/real\n\ngo 1.22\n"})

        assert manifest_project_name(root) == ("real", "go.mod")

    @pytest.mark.parametrize(
        "text",
        [
            b'{"author": {"name": "Alice"}, "name": "real"}\n',
            b'{"repository": {"name": "repo"}, "name": "@org/real"}\n',
        ],
        ids=["author-first", "repository-first-scoped"],
    )
    def test_package_json_is_named_by_its_top_level_key(self, tmp_path: Path, text: bytes) -> None:
        root = _write(tmp_path, {"package.json": text})

        assert manifest_project_name(root) == ("real", "package.json")

    def test_a_nested_name_alone_names_nothing(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"package.json": b'{"author": {"name": "Alice"}}\n'})

        assert manifest_project_name(root) is None
