"""A hatch version source Beadloom does not follow is named, never read as a literal (#502).

``beadloom-58j7``. Measured on 2026-10-27 on ``65c1230c``'s ``src`` over a ``pyproject.toml``
declaring ``dynamic = ["version"]`` with ``[tool.hatch.version]`` ``source = "code"`` and
``path = "src/app/__init__.py"``: over a module holding ``__version__ = "1.0.0"`` then
``__version__ = "2.0.0"``, ``detect_project_version`` returned ``1.0.0`` while hatchling
1.32.4's ``CodeSource`` executes the module and builds ``2.0.0``. Over ``__version__ =
".".join(["1", "0", str(1 + 1)])`` it returned ``.`` where hatch builds ``1.0.2``, and under
``source = "env"``, ``"vcs"`` or a plugin name with a ``path`` it returned the module's
``1.0.0`` where hatch builds the variable's or the tag's ``3.0.0``, or fails on an unknown
source. Under ``source = ""`` it returned ``9.9.9`` where hatch refuses the table.

Beadloom does not execute project code, so a ``source`` other than hatch's ``regex`` is named
through #495's row, with or without a ``path``. Hatch's ``regex`` source, named or absent, a
table that sets its own ``pattern`` and a setuptools ``attr`` keep their readings.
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
_HEAD = (
    '[build-system]\nrequires = ["hatchling"]\nbuild-backend = "hatchling.build"\n\n'
    '[project]\nname = "app"\ndynamic = ["version"]\n\n[tool.hatch.version]\n'
)
_PATH = 'path = "src/app/__init__.py"\n'
_CODE = (
    '[tool.hatch.version] sets source "code", which executes the module for its version, and '
    "Beadloom does not execute project code"
)
_EMPTY = "[tool.hatch.version] sets an empty source, which hatch refuses"
_FOLLOWS_ONLY = (
    "Beadloom follows only a [tool.hatch.version] path or a [tool.setuptools.dynamic] attr"
)
_OWN_PATTERN = (
    "[tool.hatch.version] sets its own pattern, and Beadloom reads a hatch path only by "
    "hatch's default pattern"
)
_ONE = '__version__ = "1.0.0"\n'
_BOTH_NAMES = 'VERSION = "1.0.0"\n__version__ = "9.9.9"\n'


def _other(source: str) -> str:
    return (
        f'[tool.hatch.version] sets source "{source}", and Beadloom follows only hatch\'s '
        "regex source"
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


def _project(tmp_path: Path, table: str, module: str | None = _ONE) -> Path:
    files = {"pyproject.toml": _HEAD + table}
    if module is not None:
        files[_MODULE] = module
    return _write(tmp_path, files)


class TestTheMeasuredModule:
    def test_two_assignments_under_the_code_source_are_not_read(self, tmp_path: Path) -> None:
        """Hatch executes the module and builds ``2.0.0``; the first literal is ``1.0.0``."""
        root = _project(
            tmp_path,
            'source = "code"\n' + _PATH,
            '__version__ = "1.0.0"\n__version__ = "2.0.0"\n',
        )

        assert _reading(root) == _unfollowed(_CODE)


class TestTheCodeSource:
    @pytest.mark.parametrize(
        ("table", "module"),
        [
            pytest.param('source = "code"\n' + _PATH, _ONE, id="one-literal"),
            pytest.param(
                'source = "code"\n' + _PATH,
                '__version__ = ".".join(["1", "0", str(1 + 1)])\n',
                id="computed",
            ),
            pytest.param(
                'source = "code"\nexpression = "get_version()"\n' + _PATH,
                '__version__ = "1.0.0"\n\n\ndef get_version():\n    return "3.0.0"\n',
                id="expression",
            ),
            pytest.param('source = "code"\n', _ONE, id="no-path"),
            pytest.param(_PATH + "source = 'code'\n", _ONE, id="single-quotes-after-path"),
        ],
    )
    def test_the_code_source_is_named(self, tmp_path: Path, table: str, module: str) -> None:
        root = _project(tmp_path, table, module)

        assert _reading(root) == _unfollowed(_CODE)

    def test_a_missing_module_is_named_first(self, tmp_path: Path) -> None:
        """Hatch's ``CodeSource`` checks the file before it executes it."""
        root = _project(tmp_path, 'source = "code"\n' + _PATH, None)

        assert _reading(root) == _unfollowed("src/app/__init__.py does not exist")

    def test_a_path_outside_the_project_is_named(self, tmp_path: Path) -> None:
        root = _project(tmp_path / "app", 'source = "code"\npath = "../outside.py"\n')
        _write(tmp_path, {"outside.py": _ONE})

        assert _reading(root) == _unfollowed("../outside.py is outside the project")

    def test_without_a_dynamic_declaration_it_declares_none(self, tmp_path: Path) -> None:
        pyproject = (_HEAD + 'source = "code"\n' + _PATH).replace('dynamic = ["version"]\n', "")
        root = _write(tmp_path, {"pyproject.toml": pyproject, _MODULE: _ONE})

        assert _reading(root) == (None, 0, None)


class TestTheOtherSources:
    @pytest.mark.parametrize(
        "path", [pytest.param(_PATH, id="path"), pytest.param("", id="no-path")]
    )
    @pytest.mark.parametrize(
        ("table", "source"),
        [
            pytest.param('source = "env"\nvariable = "APP_VERSION"\n', "env", id="env"),
            pytest.param('source = "vcs"\n', "vcs", id="vcs"),
            pytest.param('source = "custom-plugin"\n', "custom-plugin", id="plugin"),
            pytest.param('source = "Regex"\n', "Regex", id="regex-in-another-case"),
        ],
    )
    def test_a_source_beadloom_does_not_follow_is_named(
        self, tmp_path: Path, table: str, source: str, path: str
    ) -> None:
        root = _project(tmp_path, table + path)

        assert _reading(root) == _unfollowed(_other(source))

    @pytest.mark.parametrize(
        "path", [pytest.param(_PATH, id="path"), pytest.param("", id="no-path")]
    )
    def test_an_empty_source_is_named_as_hatch_refuses_it(self, tmp_path: Path, path: str) -> None:
        """Hatch raises ``The source option ... must not be empty if defined``."""
        root = _project(tmp_path, 'source = ""\n' + path, _BOTH_NAMES)

        assert _reading(root) == _unfollowed(_EMPTY)

    def test_a_setuptools_attr_beside_an_unfollowed_source_is_still_read(
        self, tmp_path: Path
    ) -> None:
        pyproject = (
            _HEAD
            + 'source = "vcs"\n\n'
            + '[tool.setuptools.dynamic]\nversion = { attr = "app.__version__" }\n'
        )
        root = _write(tmp_path, {"pyproject.toml": pyproject, _MODULE: _ONE})

        assert _reading(root) == ("1.0.0", 0, None)


class TestTheRegexSourceKeepsItsReading:
    @pytest.mark.parametrize(
        "table",
        [
            pytest.param(_PATH, id="absent"),
            pytest.param('source = "regex"\n' + _PATH, id="regex"),
            pytest.param(_PATH + 'pattern = ""\n', id="empty-pattern"),
        ],
    )
    def test_hatchs_default_pattern_reads_the_module(self, tmp_path: Path, table: str) -> None:
        root = _project(tmp_path, table, _BOTH_NAMES)

        assert _reading(root) == ("1.0.0", 0, None)

    def test_a_pattern_of_its_own_keeps_its_reason(self, tmp_path: Path) -> None:
        table = 'source = "regex"\n' + _PATH + 'pattern = \'^VER = "(?P<version>[^"]+)"\'\n'
        root = _project(tmp_path, table, 'VER = "1.0.0"\n__version__ = "9.9.9"\n')

        assert _reading(root) == _unfollowed(_OWN_PATTERN)

    @pytest.mark.parametrize(
        "table", [pytest.param("", id="absent"), pytest.param('source = "regex"\n', id="regex")]
    )
    def test_no_path_keeps_the_no_pointer_reason(self, tmp_path: Path, table: str) -> None:
        root = _project(tmp_path, table)

        assert _reading(root) == _unfollowed(f"build backend hatchling.build, and {_FOLLOWS_ONLY}")


class TestASetuptoolsAttrKeepsItsReading:
    @pytest.mark.parametrize(
        ("attr", "module", "reading"),
        [
            pytest.param("app.__version__", _ONE, ("1.0.0", 0, None), id="dunder"),
            pytest.param("app.VERSION", _BOTH_NAMES, ("1.0.0", 0, None), id="named-attribute"),
            pytest.param(
                "app.__version__",
                '__version__ = VERSION = "1.0.0"\n',
                ("1.0.0", 0, None),
                id="chain",
            ),
            pytest.param(
                "app.__version__",
                '__version__: str = "1.0.0"\n',
                ("1.0.0", 0, None),
                id="annotated",
            ),
            pytest.param(
                "app.__version__",
                '__version__ = ""\n',
                (
                    None,
                    0,
                    UnfollowedVersion(
                        "pyproject.toml", "__version__ in src/app/__init__.py is an empty string"
                    ),
                ),
                id="empty-string",
            ),
        ],
    )
    def test_the_attribute_is_read(
        self,
        tmp_path: Path,
        attr: str,
        module: str,
        reading: tuple[str | None, int, UnfollowedVersion | None],
    ) -> None:
        pyproject = (
            '[project]\nname = "app"\ndynamic = ["version"]\n\n'
            f'[tool.setuptools.dynamic]\nversion = {{ attr = "{attr}" }}\n'
        )
        root = _write(tmp_path, {"pyproject.toml": pyproject, _MODULE: module})

        assert _reading(root) == reading
