"""A version read from a ``pyproject.toml`` is its PEP 440 normal form, or named (#503).

``beadloom-uhbd``. Measured on 2026-10-28 at ``e4f26e35`` with hatchling 1.32.4, setuptools
84.2.1 and poetry-core 2.5.0 running their own PEP 517 metadata hooks over the same files: under
a ``[tool.hatch.version]`` ``path`` holding ``__version__ = "1.0.0-rc1"`` hatch names its wheel
``1.0.0rc1`` and ``detect_project_version`` returned ``1.0.0-rc1``; over a triple-quoted
``__version__`` holding ``1.0.0`` hatch's default pattern reads ``"`` and the build fails with an
invalid version, and ``detect_project_version`` returned ``"``. A static ``[project] version``
and a setuptools ``attr`` were returned as written too, while setuptools and poetry-core build
the normal form and refuse a text PEP 440 does not accept.

Every version read from a ``pyproject.toml`` is now passed through ``packaging.version.Version``,
the code hatchling, setuptools and poetry-core build with, and returned in its normal form. A
text PEP 440 does not accept is not a version: a static one names ``pyproject.toml`` as not read
(:func:`unread_version_manifests`), a dynamic one names the dynamic version as not followed
(:func:`unfollowed_dynamic_version`), and neither gives a version. ``package.json`` and
``Cargo.toml`` follow no PEP 440 and are returned as written.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner.project_facts import (
    UnfollowedVersion,
    UnreadManifest,
    detect_project_version,
    unfollowed_dynamic_version,
    unread_version_manifests,
    version_normal_form,
)

if TYPE_CHECKING:
    from pathlib import Path

_MODULE = "src/app/__init__.py"
_HATCH = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
)
_ATTR = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.setuptools.dynamic]\nversion = {attr = "app.__version__"}\n'
)

#: Each spelling and the normal form hatchling 1.32.4, setuptools 84.2.1 and poetry-core 2.5.0
#: name the built distribution with, measured over a static version, a hatch ``path`` and a
#: setuptools ``attr`` alike (surrounding whitespace aside, below).
_NORMAL_FORMS = [
    pytest.param("1.0.0", "1.0.0", id="normal"),
    pytest.param("1.0.0-rc1", "1.0.0rc1", id="pre-hyphen"),
    pytest.param("1.0.0rc1", "1.0.0rc1", id="pre-normal"),
    pytest.param("1.0.0.rc1", "1.0.0rc1", id="pre-dot"),
    pytest.param("1.0rc1", "1.0rc1", id="pre-two-components"),
    pytest.param("1.0.0.post1", "1.0.0.post1", id="post"),
    pytest.param("1.0.0.dev1", "1.0.0.dev1", id="dev"),
    pytest.param("1.0.0+local", "1.0.0+local", id="local"),
    pytest.param("v1.0.0", "1.0.0", id="leading-v"),
    pytest.param("1!1.0.0", "1!1.0.0", id="epoch"),
    pytest.param("1.0.0RC1", "1.0.0rc1", id="upper-case-rc"),
]

#: Texts PEP 440 does not accept; every backend measured refuses to build them.
_NOT_VERSIONS = [
    pytest.param("1.0.0-", id="dangling-hyphen"),
    pytest.param("not-a-version", id="text"),
]


def _write(root: Path, files: dict[str, str]) -> Path:
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    return root


def _reading(
    root: Path,
) -> tuple[str | None, tuple[UnreadManifest, ...], UnfollowedVersion | None]:
    return (
        detect_project_version(root),
        unread_version_manifests(root),
        unfollowed_dynamic_version(root),
    )


def _not_followed(reason: str) -> tuple[None, tuple[UnreadManifest, ...], UnfollowedVersion]:
    return None, (), UnfollowedVersion("pyproject.toml", reason)


def _not_read(reason: str) -> tuple[None, tuple[UnreadManifest, ...], None]:
    return None, (UnreadManifest("pyproject.toml", reason),), None


class TestTheTwoMeasuredModules:
    """The modules ``beadloom-9uia`` measured as F2 and F3 under a hatch ``path``."""

    def test_a_hyphenated_pre_release_is_read_in_its_normal_form(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: '__version__ = "1.0.0-rc1"\n'})

        assert _reading(root) == ("1.0.0rc1", (), None)

    def test_a_triple_quoted_literal_hatch_reads_as_a_quote_is_named(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: '__version__ = """1.0.0"""\n'})

        assert _reading(root) == _not_followed(
            'the version `"` read from src/app/__init__.py is not a PEP 440 version'
        )


class TestAStaticProjectVersion:
    @pytest.mark.parametrize(("written", "normal"), _NORMAL_FORMS)
    def test_the_version_is_read_in_its_normal_form(
        self, tmp_path: Path, written: str, normal: str
    ) -> None:
        pyproject = f'[project]\nname = "app"\nversion = "{written}"\n'
        root = _write(tmp_path, {"pyproject.toml": pyproject})

        assert _reading(root) == (normal, (), None)

    def test_surrounding_whitespace_is_no_part_of_the_version(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": '[project]\nversion = " 1.0.0 "\n'})

        assert _reading(root) == ("1.0.0", (), None)

    @pytest.mark.parametrize("written", _NOT_VERSIONS)
    def test_a_text_pep_440_does_not_accept_names_the_manifest(
        self, tmp_path: Path, written: str
    ) -> None:
        pyproject = f'[project]\nname = "app"\nversion = "{written}"\n'
        root = _write(tmp_path, {"pyproject.toml": pyproject})

        assert _reading(root) == _not_read(
            f"the version `{written}` in [project] is not a PEP 440 version"
        )

    def test_a_poetry_version_is_read_in_its_normal_form(self, tmp_path: Path) -> None:
        pyproject = '[tool.poetry]\nname = "app"\nversion = "1.0.0-rc1"\n'
        root = _write(tmp_path, {"pyproject.toml": pyproject})

        assert _reading(root) == ("1.0.0rc1", (), None)

    def test_a_poetry_text_pep_440_does_not_accept_names_its_table(self, tmp_path: Path) -> None:
        pyproject = '[tool.poetry]\nname = "app"\nversion = "1.0.0-"\n'
        root = _write(tmp_path, {"pyproject.toml": pyproject})

        assert _reading(root) == _not_read(
            "the version `1.0.0-` in [tool.poetry] is not a PEP 440 version"
        )

    def test_a_package_json_behind_a_version_that_is_none_is_not_read_for_it(
        self, tmp_path: Path
    ) -> None:
        root = _write(
            tmp_path,
            {
                "pyproject.toml": '[project]\nversion = "1.0.0-"\n',
                "package.json": '{"version": "2.0.0"}',
            },
        )

        assert detect_project_version(root) is None


class TestAHatchPath:
    @pytest.mark.parametrize(("written", "normal"), _NORMAL_FORMS)
    def test_the_version_is_read_in_its_normal_form(
        self, tmp_path: Path, written: str, normal: str
    ) -> None:
        module = f'__version__ = "{written}"\n'
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: module})

        assert _reading(root) == (normal, (), None)

    def test_surrounding_whitespace_is_no_part_of_the_version(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: '__version__ = " 1.0.0 "\n'})

        assert _reading(root) == ("1.0.0", (), None)

    @pytest.mark.parametrize("written", _NOT_VERSIONS)
    def test_a_text_pep_440_does_not_accept_is_named(self, tmp_path: Path, written: str) -> None:
        module = f'__version__ = "{written}"\n'
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: module})

        assert _reading(root) == _not_followed(
            f"the version `{written}` read from src/app/__init__.py is not a PEP 440 version"
        )

    def test_the_text_named_is_the_one_hatch_reads_after_the_v(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: '__version__ = "v1.0.0-"\n'})

        assert _reading(root) == _not_followed(
            "the version `1.0.0-` read from src/app/__init__.py is not a PEP 440 version"
        )

    def test_a_setuptools_attr_is_not_read_in_place_of_the_hatch_version(
        self, tmp_path: Path
    ) -> None:
        pyproject = _HATCH + '\n[tool.setuptools.dynamic]\nversion = {attr = "app.VERSION"}\n'
        module = '__version__ = "1.0.0-"\nVERSION = "2.0.0"\n'
        root = _write(tmp_path, {"pyproject.toml": pyproject, _MODULE: module})

        assert _reading(root) == _not_followed(
            "the version `1.0.0-` read from src/app/__init__.py is not a PEP 440 version"
        )


class TestASetuptoolsAttr:
    @pytest.mark.parametrize(("written", "normal"), _NORMAL_FORMS)
    def test_the_version_is_read_in_its_normal_form(
        self, tmp_path: Path, written: str, normal: str
    ) -> None:
        module = f'__version__ = "{written}"\n'
        root = _write(tmp_path, {"pyproject.toml": _ATTR, _MODULE: module})

        assert _reading(root) == (normal, (), None)

    @pytest.mark.parametrize("written", _NOT_VERSIONS)
    def test_a_text_pep_440_does_not_accept_is_named(self, tmp_path: Path, written: str) -> None:
        module = f'__version__ = "{written}"\n'
        root = _write(tmp_path, {"pyproject.toml": _ATTR, _MODULE: module})

        assert _reading(root) == _not_followed(
            f"the version `{written}` read from src/app/__init__.py is not a PEP 440 version"
        )

    def test_a_triple_quoted_literal_is_the_string_it_holds(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _ATTR, _MODULE: '__version__ = """1.0.0"""\n'})

        assert _reading(root) == ("1.0.0", (), None)

    def test_the_flat_layout_module_is_not_read_in_place_of_the_src_one(
        self, tmp_path: Path
    ) -> None:
        root = _write(
            tmp_path,
            {
                "pyproject.toml": _ATTR,
                _MODULE: '__version__ = "1.0.0-"\n',
                "app/__init__.py": '__version__ = "2.0.0"\n',
            },
        )

        assert _reading(root) == _not_followed(
            "the version `1.0.0-` read from src/app/__init__.py is not a PEP 440 version"
        )


class TestTheManifestsWithNoPep440:
    """``package.json`` and ``Cargo.toml`` version by SemVer: their text is returned as written."""

    def test_a_package_json_version_is_returned_as_written(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"package.json": '{"version": "1.0.0-rc.1"}'})

        assert _reading(root) == ("1.0.0-rc.1", (), None)

    def test_a_cargo_version_is_returned_as_written(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"Cargo.toml": '[package]\nname = "app"\nversion = "1.0.0-"\n'})

        assert _reading(root) == ("1.0.0-", (), None)

    def test_a_cargo_workspace_version_is_returned_as_written(self, tmp_path: Path) -> None:
        cargo = (
            '[workspace.package]\nversion = "1.0.0-rc.1"\n\n'
            '[package]\nname = "app"\nversion.workspace = true\n'
        )
        root = _write(tmp_path, {"Cargo.toml": cargo})

        assert _reading(root) == ("1.0.0-rc.1", (), None)


class TestTheNormalForm:
    @pytest.mark.parametrize(("written", "normal"), _NORMAL_FORMS)
    def test_a_pep_440_version_gives_its_normal_form(self, written: str, normal: str) -> None:
        assert version_normal_form(written) == normal

    @pytest.mark.parametrize("written", [*_NOT_VERSIONS, pytest.param('"', id="a-quote")])
    def test_a_text_pep_440_does_not_accept_gives_none(self, written: str) -> None:
        assert version_normal_form(written) is None
