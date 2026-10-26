"""A TOML table header written after indentation is read, as TOML reads it (BDL-UX #480).

``beadloom-jdin``. Measured on 2026-10-26 by ``beadloom-atvb`` and again on 2026-10-27 at
``9823dd97``: ``declared_dependency_names`` over a ``Cargo.toml`` whose table header is written
``  [dev-dependencies]`` and over a ``pyproject.toml`` whose group header is written
``  [project.optional-dependencies]`` read no name from the indented table. TOML ignores the
whitespace before a header and before a key (TOML 1.0, "Table" and "Keys"), so both manifests
are valid and declare the names; the header was looked for at the start of its line only.

A header is now found after spaces and tabs, and only where TOML finds one: outside a string
and outside an array, so a line of a multi-line array or string that looks like a header is
none. An array-of-tables header (``[[bin]]``) ends the table before it, as it did for the
version reader. ``go.mod``'s ``module`` line, the other line-anchored reader that did not
allow the indentation its format allows, is read after indentation too.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner.project_facts import (
    declared_dependency_names,
    detect_declared_dependencies,
    detect_project_version,
)
from beadloom.onboarding.scanner.project_scan import manifest_project_name

if TYPE_CHECKING:
    from pathlib import Path

#: The measured Cargo manifest of #480: the dev-dependencies header after two spaces.
_CARGO_INDENTED_DEV = (
    '[package]\nname = "metrics-desk"\nversion = "0.4.0"\n\n'
    '  [dev-dependencies]\n  proptest = "1"\n'
)

#: The measured pyproject of #480: the optional group header after two spaces.
_PYPROJECT_INDENTED_OPTIONAL = (
    '[project]\nname = "metrics-desk"\nversion = "1.2.3"\n\n'
    '  [project.optional-dependencies]\n  test = ["pytest", "pytest-cov"]\n'
)


def _write(root: Path, name: str, text: str) -> Path:
    (root / name).write_bytes(text.encode("utf-8"))
    return root


class TestTheMeasuredManifests:
    def test_an_indented_cargo_dev_dependencies_header_declares_its_names(
        self, tmp_path: Path
    ) -> None:
        root = _write(tmp_path, "Cargo.toml", _CARGO_INDENTED_DEV)

        assert declared_dependency_names(root) == ("proptest",)

    def test_an_indented_optional_dependencies_header_declares_its_names(
        self, tmp_path: Path
    ) -> None:
        root = _write(tmp_path, "pyproject.toml", _PYPROJECT_INDENTED_OPTIONAL)

        assert declared_dependency_names(root) == ("pytest", "pytest-cov")


class TestEveryIndentedHeader:
    @pytest.mark.parametrize(
        ("name", "text", "names"),
        [
            pytest.param(
                "Cargo.toml",
                '[package]\nname = "x"\n\t[dependencies]\n\tserde = "1"\n',
                ("serde",),
                id="cargo-tab",
            ),
            pytest.param(
                "Cargo.toml",
                '[package]\nname = "x"\n \t [build-dependencies]\n cc = "1"\n',
                ("cc",),
                id="cargo-spaces-and-a-tab",
            ),
            pytest.param(
                "Cargo.toml",
                '[package]\nname = "x"\n  [dependencies.serde]\n  version = "1"\n',
                ("serde",),
                id="cargo-one-dependency-table",
            ),
            pytest.param(
                "pyproject.toml",
                '[project]\nname = "x"\n  [dependency-groups]\n  dev = ["ruff"]\n',
                ("ruff",),
                id="pep-735-groups",
            ),
            pytest.param(
                "pyproject.toml",
                '[tool.poetry]\nname = "x"\n  [tool.poetry.group.test.dependencies]\n'
                '  pytest = "^8"\n',
                ("pytest",),
                id="poetry-group",
            ),
            pytest.param(
                "pyproject.toml",
                '  [project]\n  name = "x"\n  dependencies = ["click", "rich"]\n',
                ("click", "rich"),
                id="project-table",
            ),
        ],
    )
    def test_the_indented_table_declares_its_names(
        self, tmp_path: Path, name: str, text: str, names: tuple[str, ...]
    ) -> None:
        root = _write(tmp_path, name, text)

        assert declared_dependency_names(root) == names

    def test_an_indented_project_table_reaches_the_project_info_line(self, tmp_path: Path) -> None:
        root = _write(
            tmp_path,
            "pyproject.toml",
            '  [project]\n  name = "x"\n  version = "1.2.3"\n  dependencies = ["click", "rich"]\n',
        )

        assert detect_declared_dependencies(root) == ("click", "rich")


class TestAnIndentedKeyUnderAColumnOneHeader:
    """The key readers allowed the indentation before this bead; these cases hold that."""

    @pytest.mark.parametrize(
        ("text", "names"),
        [
            pytest.param(
                '[dependencies]\n    serde = "1"\n\ttokio = "1"\n', ("serde", "tokio"), id="cargo"
            ),
        ],
    )
    def test_cargo_keys(self, tmp_path: Path, text: str, names: tuple[str, ...]) -> None:
        assert declared_dependency_names(_write(tmp_path, "Cargo.toml", text)) == names

    @pytest.mark.parametrize(
        ("text", "names"),
        [
            pytest.param(
                '[tool.poetry.dependencies]\n  python = "^3.10"\n  requests = "^2"\n',
                ("requests",),
                id="poetry-keys",
            ),
            pytest.param(
                '[project]\nname = "x"\n\tdependencies = ["click"]\n', ("click",), id="array-key"
            ),
        ],
    )
    def test_pyproject_keys(self, tmp_path: Path, text: str, names: tuple[str, ...]) -> None:
        assert declared_dependency_names(_write(tmp_path, "pyproject.toml", text)) == names


class TestALineThatOnlyLooksLikeAHeader:
    def test_a_nested_array_line_at_column_one_is_no_header(self, tmp_path: Path) -> None:
        text = '[project]\nname = "x"\nclassifiers = [\n["a"]\n]\ndependencies = ["click"]\n'

        root = _write(tmp_path, "pyproject.toml", text)

        assert declared_dependency_names(root) == ("click",)
        assert detect_declared_dependencies(root) == ("click",)

    def test_an_indented_nested_array_line_is_no_header(self, tmp_path: Path) -> None:
        text = '[project]\nname = "x"\nclassifiers = [\n  ["a"]\n]\ndependencies = ["click"]\n'

        root = _write(tmp_path, "pyproject.toml", text)

        assert declared_dependency_names(root) == ("click",)
        assert detect_declared_dependencies(root) == ("click",)

    @pytest.mark.parametrize(
        "indent", [pytest.param("", id="column-one"), pytest.param("  ", id="indented")]
    )
    def test_a_header_inside_a_multi_line_string_is_no_header(
        self, tmp_path: Path, indent: str
    ) -> None:
        text = (
            f'[project]\nname = "x"\ndescription = """\n{indent}[tool.poetry.dependencies]\n'
            '"""\ndependencies = ["click"]\n'
        )

        root = _write(tmp_path, "pyproject.toml", text)

        assert declared_dependency_names(root) == ("click",)


class TestAnArrayOfTablesEndsTheTableBeforeIt:
    def test_a_mypy_override_is_no_optional_group(self, tmp_path: Path) -> None:
        text = (
            '[project]\nname = "x"\n[project.optional-dependencies]\ntest = ["pytest"]\n\n'
            '  [[tool.mypy.overrides]]\n  module = ["yaml", "toml"]\n'
        )

        assert declared_dependency_names(_write(tmp_path, "pyproject.toml", text)) == ("pytest",)

    def test_a_cargo_bin_is_no_dev_dependency(self, tmp_path: Path) -> None:
        text = (
            '[package]\nname = "x"\n[dev-dependencies]\nproptest = "1"\n'
            '[[bin]]\nname = "tool"\npath = "src/tool.rs"\n'
        )

        assert declared_dependency_names(_write(tmp_path, "Cargo.toml", text)) == ("proptest",)


class TestTheVersionReader:
    @pytest.mark.parametrize(
        ("name", "text", "version"),
        [
            pytest.param(
                "pyproject.toml",
                '  [project]\n  name = "x"\n  version = "1.2.3"\n',
                "1.2.3",
                id="indented-project",
            ),
            pytest.param(
                "Cargo.toml",
                '  [package]\n  name = "x"\n  version = "0.4.0"\n',
                "0.4.0",
                id="indented-package",
            ),
            pytest.param(
                "pyproject.toml",
                '[project]\nname = "x"\n    version = "1.2.3"\n',
                "1.2.3",
                id="indented-key",
            ),
            pytest.param(
                "pyproject.toml",
                '[project]\r\nname = "x"\r\nversion = "1.2.3"\r\n',
                "1.2.3",
                id="crlf",
            ),
        ],
    )
    def test_the_version_is_read(self, tmp_path: Path, name: str, text: str, version: str) -> None:
        assert detect_project_version(_write(tmp_path, name, text)) == version

    @pytest.mark.parametrize(
        "following",
        [
            pytest.param('  [tool.other]\n  version = "9.9.9"\n', id="an-indented-table"),
            pytest.param('[[tool.other]]\nversion = "9.9.9"\n', id="an-array-of-tables"),
        ],
    )
    def test_a_later_table_s_version_is_not_the_project_s(
        self, tmp_path: Path, following: str
    ) -> None:
        text = f'[project]\nname = "x"\ndynamic = ["version"]\n{following}'

        assert detect_project_version(_write(tmp_path, "pyproject.toml", text)) is None


class TestTheGoModuleLine:
    def test_an_indented_module_line_names_the_project(self, tmp_path: Path) -> None:
        root = _write(tmp_path, "go.mod", "  module example.com/indented\n\ngo 1.22\n")

        assert manifest_project_name(root) == ("indented", "go.mod")

    def test_a_column_one_module_line_still_names_it(self, tmp_path: Path) -> None:
        root = _write(tmp_path, "go.mod", "module example.com/plain\n\ngo 1.22\n")

        assert manifest_project_name(root) == ("plain", "go.mod")


def test_crlf_line_endings_keep_every_table(tmp_path: Path) -> None:
    text = (
        '[project]\r\nname = "x"\r\ndependencies = ["click"]\r\n'
        '  [project.optional-dependencies]\r\n  test = ["pytest"]\r\n'
    )

    assert declared_dependency_names(_write(tmp_path, "pyproject.toml", text)) == (
        "click",
        "pytest",
    )


def test_an_array_that_never_closes_runs_to_the_end_of_the_file(tmp_path: Path) -> None:
    """A malformed manifest: TOML refuses it, and its lexer reads the array to the end.

    Measured on 2026-10-27 at ``9823dd97``: the header after the unclosed array was read, and
    ``pytest`` was declared. The header is now inside the array, as an unclosed Gradle ``/*``
    is to be read to the end of the file (BDL-UX #481); naming such a TOML manifest unread is
    the owner's question, not this reader's.
    """
    text = (
        '[project]\nname = "x"\ndependencies = ["click"\n'
        '[project.optional-dependencies]\ntest = ["pytest"]\n'
    )

    assert declared_dependency_names(_write(tmp_path, "pyproject.toml", text)) == ("click",)
