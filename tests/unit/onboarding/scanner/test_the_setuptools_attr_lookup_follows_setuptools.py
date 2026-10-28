"""The files setuptools reads for an ``attr``, computed as setuptools 84.2.1 computes them (#501).

``beadloom-ycv8``. ``setuptools.config.expand.read_attr`` splits the ``attr`` at its last dot
into a module and an attribute, takes the module ``__init__`` when nothing is left of it, and
``_find_module`` looks for ``<path>.py`` and then ``<path>/__init__.py``, where ``<path>`` is
``find_package_path``'s answer over the ``package_dir`` the configuration hands it: the
``package-dir`` table, a ``packages.find`` ``where`` of one directory, and the ``src`` directory
setuptools' discovery takes when no package, module or named mapping is declared. Each case
below is what ``_find_module`` and the discovery returned over the same layout on 2026-10-28;
a ``where`` written as a string rather than an array is refused by setuptools' schema, so it is
no case here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner.setuptools_attr import (
    SetuptoolsAttrLookup,
    setuptools_attr_lookup,
)

if TYPE_CHECKING:
    from pathlib import Path


def _lookup(
    attr: str, root: Path, setuptools: str = "", tables: dict[str, str] | None = None
) -> SetuptoolsAttrLookup:
    """The lookup over ``[tool.setuptools]`` and the tables below it, named by their suffix."""
    pairs = [("tool.setuptools", setuptools)] if setuptools else []
    pairs += [(f"tool.setuptools.{suffix}", body) for suffix, body in (tables or {}).items()]
    return setuptools_attr_lookup(attr, pairs, root)


class TestTheSplit:
    @pytest.mark.parametrize(
        ("attr", "paths", "attribute"),
        [
            pytest.param("VERSION", ("__init__.py", "__init__/__init__.py"), "VERSION", id="bare"),
            pytest.param("app.VERSION", ("app.py", "app/__init__.py"), "VERSION", id="one-dot"),
            pytest.param(
                "app.about.__version__",
                ("app/about.py", "app/about/__init__.py"),
                "__version__",
                id="two-dots",
            ),
        ],
    )
    def test_the_attr_is_split_at_its_last_dot(
        self, tmp_path: Path, attr: str, paths: tuple[str, str], attribute: str
    ) -> None:
        assert _lookup(attr, tmp_path) == SetuptoolsAttrLookup(paths, attribute)


class TestTheDiscoveredSrcDirectory:
    def test_a_src_directory_is_the_package_directory(self, tmp_path: Path) -> None:
        (tmp_path / "src").mkdir()

        assert _lookup("app.VERSION", tmp_path).paths == ("src/app.py", "src/app/__init__.py")

    def test_a_src_file_is_no_package_directory(self, tmp_path: Path) -> None:
        (tmp_path / "src").write_text("", encoding="utf-8")

        assert _lookup("app.VERSION", tmp_path).paths == ("app.py", "app/__init__.py")

    @pytest.mark.parametrize(
        "setuptools",
        [
            pytest.param('packages = ["app"]\n', id="packages"),
            pytest.param("packages = [\n  'app',\n]\n", id="packages-over-lines"),
            pytest.param('py-modules = ["app"]\n', id="py-modules"),
            pytest.param('package-dir = {"app" = "app"}\n', id="a-named-mapping"),
            pytest.param("packages = { find = {} }\n", id="find-without-where"),
        ],
    )
    def test_a_declared_layout_turns_the_discovery_off(
        self, tmp_path: Path, setuptools: str
    ) -> None:
        (tmp_path / "src").mkdir()

        assert _lookup("app.VERSION", tmp_path, setuptools).paths == (
            "app.py",
            "app/__init__.py",
        )


class TestThePackageDir:
    @pytest.mark.parametrize(
        ("setuptools", "tables", "paths"),
        [
            pytest.param(
                'package-dir = {"" = "lib"}\n',
                {},
                ("lib/app.py", "lib/app/__init__.py"),
                id="root",
            ),
            pytest.param(
                "package-dir = {'' = 'lib/'}\n",
                {},
                ("lib/app.py", "lib/app/__init__.py"),
                id="single-quotes-trailing-slash",
            ),
            pytest.param(
                'package-dir = {"" = "."}\n',
                {},
                ("app.py", "app/__init__.py"),
                id="the-root-itself",
            ),
            pytest.param(
                "",
                {"package-dir": '"" = "lib"\n'},
                ("lib/app.py", "lib/app/__init__.py"),
                id="table",
            ),
            pytest.param(
                'package-dir = { app = "lib/app" }\n',
                {},
                ("lib/app.py", "lib/app/__init__.py"),
                id="bare-key",
            ),
            pytest.param(
                'package-dir = {"" = "src", "app" = "lib/app"}\n',
                {},
                ("lib/app.py", "lib/app/__init__.py"),
                id="the-named-mapping-before-the-root",
            ),
            pytest.param(
                'package-dir = {"" = "../outside"}\n',
                {},
                ("../outside/app.py", "../outside/app/__init__.py"),
                id="outside",
            ),
        ],
    )
    def test_the_package_dir_gives_the_path(
        self, tmp_path: Path, setuptools: str, tables: dict[str, str], paths: tuple[str, str]
    ) -> None:
        assert _lookup("app.VERSION", tmp_path, setuptools, tables).paths == paths

    def test_the_most_specific_mapping_decides(self, tmp_path: Path) -> None:
        setuptools = 'package-dir = {"app" = "lib/app", "app.about" = "other/about"}\n'

        assert _lookup("app.about.VERSION", tmp_path, setuptools).paths == (
            "other/about.py",
            "other/about/__init__.py",
        )

    def test_a_mapping_of_another_package_does_not_apply(self, tmp_path: Path) -> None:
        setuptools = 'package-dir = {"other" = "lib/other"}\n'

        assert _lookup("app.VERSION", tmp_path, setuptools).paths == ("app.py", "app/__init__.py")


class TestPackagesFind:
    @pytest.mark.parametrize(
        ("setuptools", "tables"),
        [
            pytest.param('packages = { find = { where = ["lib"] } }\n', {}, id="inline"),
            pytest.param("", {"packages.find": 'where = ["lib"]\n'}, id="table"),
        ],
    )
    def test_one_where_is_the_package_directory(
        self, tmp_path: Path, setuptools: str, tables: dict[str, str]
    ) -> None:
        (tmp_path / "src").mkdir()

        assert _lookup("app.VERSION", tmp_path, setuptools, tables).paths == (
            "lib/app.py",
            "lib/app/__init__.py",
        )

    @pytest.mark.parametrize(
        "where",
        [
            pytest.param('["src", "lib"]', id="two-directories"),
            pytest.param('["."]', id="the-root"),
        ],
    )
    def test_any_other_where_leaves_the_root(self, tmp_path: Path, where: str) -> None:
        setuptools = f"packages = {{ find = {{ where = {where} }} }}\n"

        assert _lookup("app.VERSION", tmp_path, setuptools).paths == ("app.py", "app/__init__.py")

    def test_a_declared_root_mapping_is_kept(self, tmp_path: Path) -> None:
        setuptools = 'package-dir = {"" = "src"}\npackages = { find = { where = ["lib"] } }\n'

        assert _lookup("app.VERSION", tmp_path, setuptools).paths == (
            "src/app.py",
            "src/app/__init__.py",
        )
