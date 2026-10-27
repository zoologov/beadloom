"""A dynamic version Beadloom does not follow is named, never a project that declares none (#495).

``beadloom-eeje``. Measured on 2026-10-27 at ``38d1abcf`` (its ``src`` identical to
``177ef466``): over a ``pyproject.toml`` declaring ``dynamic = ["version"]`` with a
``[tool.hatch.version] path`` naming a file that does not exist, or a module holding
``__version__ = 1``, ``detect_project_version`` returned ``None`` and
``unread_version_manifests`` returned ``()``, the answer for a project that declares no version.
The same held for a backend with no table Beadloom follows (setuptools-scm, flit, pdm). An
annotated ``__version__: str = "1.0.0"`` read as no version, and ``__version__ =
version("app")`` read as the version ``app``.

The declaration is now named by :func:`unfollowed_dynamic_version` with the reason, and it
stops the reading order: ``pyproject.toml`` declares the version, so no later manifest's
version stands for it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner.project_facts import (
    UnfollowedVersion,
    detect_project_version,
    unfollowed_dynamic_version,
    unread_version_manifests,
)

if TYPE_CHECKING:
    from pathlib import Path

_MODULE = "src/app/__init__.py"
_HATCH = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
)
_SETUPTOOLS = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.setuptools.dynamic]\nversion = {attr = "app.__version__"}\n'
)
_FOLLOWS_ONLY = (
    "Beadloom follows only a [tool.hatch.version] path or a [tool.setuptools.dynamic] attr"
)
_PACKAGE_JSON = '{\n  "name": "w",\n  "version": "2.0.0"\n}\n'


def _write(root: Path, files: dict[str, str]) -> Path:
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    return root


def _reading(root: Path) -> tuple[str | None, int, UnfollowedVersion | None]:
    return (
        detect_project_version(root),
        len(unread_version_manifests(root)),
        unfollowed_dynamic_version(root),
    )


def _unfollowed(reason: str) -> tuple[None, int, UnfollowedVersion]:
    return None, 0, UnfollowedVersion("pyproject.toml", reason)


class TestTheMeasuredHatchFixtures:
    def test_a_hatch_path_naming_a_missing_file_is_named(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH})

        assert _reading(root) == _unfollowed("src/app/__init__.py does not exist")

    def test_a_dunder_version_that_is_a_number_is_named(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: "__version__ = 1\n"})

        assert _reading(root) == _unfollowed(
            "__version__ in src/app/__init__.py is not a string literal"
        )


class TestTheModuleAHatchPathNames:
    @pytest.mark.parametrize(
        ("module", "reason"),
        [
            pytest.param(
                'from importlib.metadata import version\n__version__ = version("app")\n',
                "__version__ in src/app/__init__.py is not a string literal",
                id="a-call-is-no-version-app",
            ),
            pytest.param(
                '__version__ = f"1.0.0"\n',
                "__version__ in src/app/__init__.py is not a string literal",
                id="an-f-string",
            ),
            pytest.param(
                '__version__ = ""\n',
                "__version__ in src/app/__init__.py is an empty string",
                id="an-empty-string",
            ),
            pytest.param(
                "X = 1\n", "src/app/__init__.py assigns no __version__", id="no-dunder-line"
            ),
            pytest.param("", "src/app/__init__.py assigns no __version__", id="empty-file"),
            pytest.param(
                'VERSION = "1.0.0"\n',
                "src/app/__init__.py assigns no __version__",
                id="only-a-VERSION-line",
            ),
            pytest.param(
                '# __version__ = "1.0.0"\n',
                "src/app/__init__.py assigns no __version__",
                id="only-in-a-comment",
            ),
        ],
    )
    def test_a_module_holding_no_string_version_is_named(
        self, tmp_path: Path, module: str, reason: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: module})

        assert _reading(root) == _unfollowed(reason)

    @pytest.mark.parametrize(
        "module",
        [
            pytest.param('__version__ = "1.0.0"\n', id="double-quoted"),
            pytest.param("__version__ = '1.0.0'\n", id="single-quoted"),
            pytest.param('__version__: str = "1.0.0"\n', id="annotated"),
            pytest.param('__version__: Final[str] = "1.0.0"\n', id="annotated-final"),
            pytest.param(
                '"""An app."""\n\n__version__ = "1.0.0"  # bumped\n', id="after-a-docstring"
            ),
            pytest.param('    __version__ = "1.0.0"\n', id="indented"),
        ],
    )
    def test_a_string_literal_is_read(self, tmp_path: Path, module: str) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: module})

        assert _reading(root) == ("1.0.0", 0, None)

    def test_the_first_dunder_assignment_decides(self, tmp_path: Path) -> None:
        """A fallback literal after a computed version is not the version the module declares."""
        module = (
            "try:\n    __version__ = version('app')\n"
            "except Exception:\n    __version__ = '0.0.0'\n"
        )
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: module})

        assert _reading(root) == _unfollowed(
            "__version__ in src/app/__init__.py is not a string literal"
        )

    def test_a_path_outside_the_project_is_named(self, tmp_path: Path) -> None:
        pyproject = _HATCH.replace("src/app/__init__.py", "../outside.py")
        root = _write(tmp_path / "project", {"pyproject.toml": pyproject})
        _write(tmp_path, {"outside.py": '__version__ = "1.0.0"\n'})

        assert _reading(root) == _unfollowed("../outside.py is outside the project")


class TestTheModuleASetuptoolsAttrNames:
    @pytest.mark.parametrize(
        "path",
        [pytest.param(_MODULE, id="src-layout"), pytest.param("app/__init__.py", id="flat")],
    )
    def test_a_string_literal_is_read(self, tmp_path: Path, path: str) -> None:
        root = _write(tmp_path, {"pyproject.toml": _SETUPTOOLS, path: '__version__ = "1.0.0"\n'})

        assert _reading(root) == ("1.0.0", 0, None)

    @pytest.mark.parametrize(
        ("files", "reason"),
        [
            pytest.param(
                {}, "neither src/app/__init__.py nor app/__init__.py exists", id="absent"
            ),
            pytest.param(
                {"app.py": '__version__ = "1.0.0"\n'},
                "neither src/app/__init__.py nor app/__init__.py exists",
                id="a-single-module-file",
            ),
            pytest.param(
                {_MODULE: "__version__ = 1\n"},
                "__version__ in src/app/__init__.py is not a string literal",
                id="a-number",
            ),
            pytest.param(
                {_MODULE: "X = 1\n"},
                "src/app/__init__.py assigns no __version__",
                id="no-dunder-line",
            ),
        ],
    )
    def test_a_module_not_followed_is_named(
        self, tmp_path: Path, files: dict[str, str], reason: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _SETUPTOOLS, **files})

        assert _reading(root) == _unfollowed(reason)


class TestABackendBeadloomDoesNotFollow:
    @pytest.mark.parametrize(
        ("pyproject", "reason"),
        [
            pytest.param(
                '[build-system]\nrequires = ["setuptools>=64", "setuptools-scm>=8"]\n'
                'build-backend = "setuptools.build_meta"\n\n'
                '[project]\nname = "app"\ndynamic = ["version"]\n\n[tool.setuptools_scm]\n',
                f"build backend setuptools.build_meta, and {_FOLLOWS_ONLY}",
                id="setuptools-scm",
            ),
            pytest.param(
                '[build-system]\nrequires = ["flit_core >=3.2,<4"]\n'
                'build-backend = "flit_core.buildapi"\n\n'
                '[project]\nname = "app"\ndynamic = ["version", "description"]\n',
                f"build backend flit_core.buildapi, and {_FOLLOWS_ONLY}",
                id="flit",
            ),
            pytest.param(
                '[build-system]\nrequires = ["pdm-backend"]\nbuild-backend = "pdm.backend"\n\n'
                '[project]\nname = "app"\ndynamic = ["version"]\n\n'
                '[tool.pdm.version]\nsource = "scm"\n',
                f"build backend pdm.backend, and {_FOLLOWS_ONLY}",
                id="pdm",
            ),
            pytest.param(
                '[build-system]\nrequires = ["hatchling", "hatch-vcs"]\n'
                'build-backend = "hatchling.build"\n\n'
                '[project]\nname = "app"\ndynamic = ["version"]\n\n'
                '[tool.hatch.version]\nsource = "vcs"\n',
                f"build backend hatchling.build, and {_FOLLOWS_ONLY}",
                id="hatch-vcs",
            ),
            pytest.param(
                '[project]\nname = "app"\ndynamic = ["version"]\n\n'
                '[tool.setuptools.dynamic]\nversion = {file = "VERSION"}\n',
                f"no build backend named, and {_FOLLOWS_ONLY}",
                id="setuptools-file",
            ),
            pytest.param(
                '[project]\nname = "app"\ndynamic = ["version"]\n',
                f"no build backend named, and {_FOLLOWS_ONLY}",
                id="no-table",
            ),
        ],
    )
    def test_the_backend_is_named(self, tmp_path: Path, pyproject: str, reason: str) -> None:
        root = _write(tmp_path, {"pyproject.toml": pyproject, "VERSION": "1.0.0\n"})

        assert _reading(root) == _unfollowed(reason)

    def test_a_dynamic_array_over_several_lines_is_read(self, tmp_path: Path) -> None:
        pyproject = _HATCH.replace(
            'dynamic = ["version"]', 'dynamic = [\n  "readme",\n  "version",\n]'
        )
        root = _write(tmp_path, {"pyproject.toml": pyproject})

        assert _reading(root) == _unfollowed("src/app/__init__.py does not exist")


class TestNoDynamicVersionDeclared:
    @pytest.mark.parametrize(
        "pyproject",
        [
            pytest.param(_HATCH.replace('dynamic = ["version"]\n', ""), id="no-dynamic-key"),
            pytest.param(_HATCH.replace('"version"', '"readme"'), id="another-field-dynamic"),
            pytest.param(
                _HATCH.replace('dynamic = ["version"]', '# dynamic = ["version"]'),
                id="only-in-a-comment",
            ),
            pytest.param(
                '[project]\nname = "app"\n\n[tool.other]\ndynamic = ["version"]\n',
                id="another-table",
            ),
            pytest.param('[project]\nname = "app"\n', id="no-version-at-all"),
        ],
    )
    def test_the_project_still_declares_none(self, tmp_path: Path, pyproject: str) -> None:
        root = _write(tmp_path, {"pyproject.toml": pyproject})

        assert _reading(root) == (None, 0, None)

    def test_a_static_version_beside_a_dynamic_declaration_is_read(self, tmp_path: Path) -> None:
        pyproject = _HATCH.replace(
            'dynamic = ["version"]', 'version = "1.0.0"\ndynamic = ["version"]'
        )
        root = _write(tmp_path, {"pyproject.toml": pyproject})

        assert _reading(root) == ("1.0.0", 0, None)

    def test_no_manifest_follows_nothing(self, tmp_path: Path) -> None:
        assert _reading(tmp_path) == (None, 0, None)


class TestTheReadingOrder:
    def test_a_dynamic_version_not_followed_stops_the_walk(self, tmp_path: Path) -> None:
        """pyproject.toml declares the version, so package.json's version does not stand for it."""
        root = _write(tmp_path, {"pyproject.toml": _HATCH, "package.json": _PACKAGE_JSON})

        assert _reading(root) == _unfollowed("src/app/__init__.py does not exist")

    def test_no_dynamic_declaration_leaves_the_walk_to_package_json(self, tmp_path: Path) -> None:
        pyproject = _HATCH.replace('dynamic = ["version"]\n', "")
        root = _write(tmp_path, {"pyproject.toml": pyproject, "package.json": _PACKAGE_JSON})

        assert _reading(root) == ("2.0.0", 0, None)
