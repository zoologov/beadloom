"""A setuptools ``attr`` module is looked for where setuptools looks for it (#501).

``beadloom-ycv8``. Measured on 2026-10-28 at ``5d55efbc``: over a ``pyproject.toml`` declaring
``dynamic = ["version"]`` with ``[tool.setuptools.dynamic]`` ``version = { attr = "VERSION" }``
and a root ``__init__.py`` holding ``VERSION = "1.0.0"``, the reader looked for
``src/VERSION/__init__.py`` and ``VERSION/__init__.py`` and named the version
``neither src/VERSION/__init__.py nor VERSION/__init__.py exists``. Setuptools 84.2.1 reads the
root ``__init__.py`` for that ``attr`` and builds ``1.0.0``: its ``read_attr`` splits the
``attr`` into a module and an attribute, takes the module ``__init__`` when the ``attr`` names
no module, and finds the module through ``package_dir``. Over ``attr = "app.about.VERSION"``
and an existing ``app/about.py`` the reason named ``app/about/__init__.py`` twice and never
the file setuptools reads.

The module is now found as setuptools' ``_find_module`` finds it: ``<path>.py`` before
``<path>/__init__.py``, only the first that exists read, under the directory ``package-dir``,
a ``packages.find`` ``where`` or setuptools' own discovery gives it. Every expectation below is
what setuptools 84.2.1's ``read_attr`` returned or raised over the same files on 2026-10-28.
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

_V1 = 'VERSION = "1.0.0"\n'
_V2 = 'VERSION = "2.0.0"\n'
_V9 = 'VERSION = "9.9.9"\n'
_NO_VERSION = "X = 1\n"
_A_SRC_DIRECTORY = {"src/other.py": _NO_VERSION}


def _pyproject(attr: str, setuptools_tables: str = "") -> str:
    return (
        '[project]\nname = "app"\ndynamic = ["version"]\n\n'
        f"{setuptools_tables}"
        f'[tool.setuptools.dynamic]\nversion = {{ attr = "{attr}" }}\n'
    )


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


class TestTheMeasuredFixtures:
    def test_a_bare_attr_reads_the_root_init_module(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _pyproject("VERSION"), "__init__.py": _V1})

        assert _reading(root) == ("1.0.0", 0, None)

    def test_a_dotted_attr_reads_a_module_file(self, tmp_path: Path) -> None:
        root = _write(
            tmp_path,
            {
                "pyproject.toml": _pyproject("app.about.VERSION"),
                "app/__init__.py": "",
                "app/about.py": _V1,
            },
        )

        assert _reading(root) == ("1.0.0", 0, None)


class TestABareAttr:
    """``attr = "VERSION"`` names the attribute of the module ``__init__``."""

    @pytest.mark.parametrize(
        ("tables", "files"),
        [
            pytest.param(
                '[tool.setuptools]\npackage-dir = {"" = "src"}\n\n',
                {"src/__init__.py": _V1},
                id="src-by-package-dir",
            ),
            pytest.param("", {"src/__init__.py": _V1}, id="src-by-discovery"),
            pytest.param("", {"__init__/__init__.py": _V1}, id="a-package-named-init"),
        ],
    )
    def test_the_init_module_under_the_package_directory_is_read(
        self, tmp_path: Path, tables: str, files: dict[str, str]
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _pyproject("VERSION", tables), **files})

        assert _reading(root) == ("1.0.0", 0, None)

    @pytest.mark.parametrize(
        ("files", "reason"),
        [
            pytest.param({}, "neither __init__.py nor __init__/__init__.py exists", id="neither"),
            pytest.param(
                dict(_A_SRC_DIRECTORY),
                "neither src/__init__.py nor src/__init__/__init__.py exists",
                id="neither-under-src",
            ),
            pytest.param(
                {"__init__.py": _NO_VERSION},
                "__init__.py assigns no VERSION",
                id="no-attribute",
            ),
        ],
    )
    def test_the_files_setuptools_reads_are_named(
        self, tmp_path: Path, files: dict[str, str], reason: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _pyproject("VERSION"), **files})

        assert _reading(root) == _unfollowed(reason)


class TestTheModuleFile:
    """``<path>.py`` is tried before ``<path>/__init__.py``, and only the first present is read."""

    @pytest.mark.parametrize(
        ("attr", "files", "version"),
        [
            pytest.param("app.VERSION", {"app.py": _V1}, "1.0.0", id="app.py"),
            pytest.param("app.VERSION", {"src/app.py": _V1}, "1.0.0", id="src-app.py"),
            pytest.param(
                "app.VERSION",
                {"app.py": _V2, "app/__init__.py": _V1},
                "2.0.0",
                id="app.py-before-the-package",
            ),
            pytest.param(
                "app.about.VERSION",
                {"app/__init__.py": "", "app/about/__init__.py": _V1},
                "1.0.0",
                id="a-subpackage",
            ),
            pytest.param(
                "app.about.VERSION",
                {"app/__init__.py": "", "app/about.py": _V2, "app/about/__init__.py": _V1},
                "2.0.0",
                id="about.py-before-the-subpackage",
            ),
            pytest.param(
                "app.about.VERSION",
                {"src/app/__init__.py": "", "src/app/about.py": _V1},
                "1.0.0",
                id="src-about.py",
            ),
        ],
    )
    def test_the_first_module_setuptools_finds_is_read(
        self, tmp_path: Path, attr: str, files: dict[str, str], version: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _pyproject(attr), **files})

        assert _reading(root) == (version, 0, None)

    @pytest.mark.parametrize(
        ("attr", "files", "reason"),
        [
            pytest.param(
                "app.VERSION", {}, "neither app.py nor app/__init__.py exists", id="neither"
            ),
            pytest.param(
                "app.about.VERSION",
                {"app/__init__.py": ""},
                "neither app/about.py nor app/about/__init__.py exists",
                id="about-neither",
            ),
            pytest.param(
                "app.VERSION",
                {"app.py": _NO_VERSION, "app/__init__.py": _V1},
                "app.py assigns no VERSION",
                id="app.py-without-the-attribute",
            ),
        ],
    )
    def test_the_files_setuptools_reads_are_named(
        self, tmp_path: Path, attr: str, files: dict[str, str], reason: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _pyproject(attr), **files})

        assert _reading(root) == _unfollowed(reason)


class TestTheSrcDirectory:
    """Setuptools' discovery takes ``src/`` as the package directory whenever it is one."""

    def test_src_is_read_before_the_root(self, tmp_path: Path) -> None:
        root = _write(
            tmp_path,
            {
                "pyproject.toml": _pyproject("app.VERSION"),
                "src/app/__init__.py": _V1,
                "app/__init__.py": _V9,
            },
        )

        assert _reading(root) == ("1.0.0", 0, None)

    @pytest.mark.parametrize(
        ("files", "reason"),
        [
            pytest.param(
                dict(_A_SRC_DIRECTORY),
                "neither src/app.py nor src/app/__init__.py exists",
                id="neither",
            ),
            pytest.param(
                {**_A_SRC_DIRECTORY, "app/__init__.py": _V1},
                "neither src/app.py nor src/app/__init__.py exists",
                id="the-module-only-in-the-root",
            ),
            pytest.param(
                {"src/app/__init__.py": _NO_VERSION, "app/__init__.py": _V1},
                "src/app/__init__.py assigns no VERSION",
                id="src-without-the-attribute",
            ),
        ],
    )
    def test_the_root_does_not_stand_in_for_src(
        self, tmp_path: Path, files: dict[str, str], reason: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _pyproject("app.VERSION"), **files})

        assert _reading(root) == _unfollowed(reason)


class TestThePackageDirectory:
    """``package-dir``, ``packages`` and ``py-modules`` decide where the module is looked for."""

    @pytest.mark.parametrize(
        ("attr", "tables", "files"),
        [
            pytest.param(
                "app.VERSION",
                '[tool.setuptools]\npackage-dir = {"" = "lib"}\n\n',
                {"lib/app/__init__.py": _V1},
                id="root-mapping",
            ),
            pytest.param(
                "app.VERSION",
                '[tool.setuptools.package-dir]\n"" = "lib"\n\n',
                {"lib/app/__init__.py": _V1},
                id="package-dir-table",
            ),
            pytest.param(
                "app.VERSION",
                '[tool.setuptools]\npackage-dir = {"app" = "lib/app"}\n\n',
                {"lib/app/__init__.py": _V1, "src/app/__init__.py": _V9},
                id="named-mapping",
            ),
            pytest.param(
                "app.VERSION",
                "[tool.setuptools]\npackage-dir = { app = 'lib/app' }  # the layout\n\n",
                {"lib/app/__init__.py": _V1},
                id="bare-key-single-quotes-comment",
            ),
            pytest.param(
                "app.about.VERSION",
                '[tool.setuptools]\npackage-dir = {"app" = "lib/app"}\n\n',
                {"lib/app/__init__.py": "", "lib/app/about.py": _V1},
                id="named-mapping-submodule",
            ),
            pytest.param(
                "app.about.VERSION",
                '[tool.setuptools]\npackage-dir = {"app" = "lib/app", "app.about" = "other/about"}'
                "\n\n",
                {"lib/app/__init__.py": "", "lib/app/about.py": _V9, "other/about.py": _V1},
                id="the-most-specific-mapping",
            ),
            pytest.param(
                "app.VERSION",
                '[tool.setuptools]\npackages = ["app"]\n\n',
                {**_A_SRC_DIRECTORY, "app/__init__.py": _V1},
                id="packages-listed-no-discovery",
            ),
            pytest.param(
                "app.VERSION",
                '[tool.setuptools]\npy-modules = ["app"]\n\n',
                {**_A_SRC_DIRECTORY, "app.py": _V1},
                id="py-modules-listed-no-discovery",
            ),
            pytest.param(
                "app.VERSION",
                '[tool.setuptools]\npackages = { find = { where = ["lib"] } }\n\n',
                {"lib/app/__init__.py": _V1},
                id="find-where",
            ),
            pytest.param(
                "app.VERSION",
                '[tool.setuptools.packages.find]\nwhere = ["lib"]\n\n',
                {"lib/app/__init__.py": _V1},
                id="find-table-where",
            ),
        ],
    )
    def test_the_module_under_the_declared_directory_is_read(
        self, tmp_path: Path, attr: str, tables: str, files: dict[str, str]
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _pyproject(attr, tables), **files})

        assert _reading(root) == ("1.0.0", 0, None)

    @pytest.mark.parametrize(
        ("tables", "files", "reason"),
        [
            pytest.param(
                '[tool.setuptools]\npackage-dir = {"app" = "lib/app"}\n\n',
                {},
                "neither lib/app.py nor lib/app/__init__.py exists",
                id="named-mapping-neither",
            ),
            pytest.param(
                "[tool.setuptools]\npackages = { find = {} }\n\n",
                {"src/app/__init__.py": _V1},
                "neither app.py nor app/__init__.py exists",
                id="find-without-where-no-discovery",
            ),
        ],
    )
    def test_the_files_setuptools_reads_are_named(
        self, tmp_path: Path, tables: str, files: dict[str, str], reason: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _pyproject("app.VERSION", tables), **files})

        assert _reading(root) == _unfollowed(reason)

    def test_a_package_directory_outside_the_project_is_named_never_read(
        self, tmp_path: Path
    ) -> None:
        tables = '[tool.setuptools]\npackage-dir = {"" = "../outside"}\n\n'
        root = _write(tmp_path / "project", {"pyproject.toml": _pyproject("app.VERSION", tables)})
        _write(tmp_path, {"outside/app/__init__.py": _V1})

        assert _reading(root) == _unfollowed("../outside/app.py is outside the project")


class TestTheShapesThatDoNotMove:
    """#497 and #500 pinned these; they read as they did."""

    @pytest.mark.parametrize(
        "path",
        [
            pytest.param("app/__init__.py", id="flat"),
            pytest.param("src/app/__init__.py", id="src"),
        ],
    )
    def test_a_package_init_module_is_read(self, tmp_path: Path, path: str) -> None:
        root = _write(tmp_path, {"pyproject.toml": _pyproject("app.VERSION"), path: _V1})

        assert _reading(root) == ("1.0.0", 0, None)

    def test_a_hatch_path_is_one_file(self, tmp_path: Path) -> None:
        pyproject = (
            '[project]\nname = "app"\ndynamic = ["version"]\n\n'
            '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
        )
        root = _write(tmp_path, {"pyproject.toml": pyproject})

        assert _reading(root) == _unfollowed("src/app/__init__.py does not exist")
