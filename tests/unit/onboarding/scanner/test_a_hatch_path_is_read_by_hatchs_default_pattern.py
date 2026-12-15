"""A ``[tool.hatch.version] path`` is read as hatch's default pattern reads it (#500).

``beadloom-9uia``. Measured on 2026-10-27 on ``fe5868d4``'s ``src``: over a ``pyproject.toml``
declaring ``dynamic = ["version"]`` with ``[tool.hatch.version]`` ``path =
"src/app/__init__.py"``, ``detect_project_version`` read the module's first ``__version__``
assignment by Beadloom's own rule. Over ``VERSION = "1.0.0"`` then ``__version__ = "9.9.9"`` it
returned ``9.9.9``, over ``__version__ = "v1.0.0"`` it returned ``v1.0.0``, and over an
annotated or indented ``__version__`` it returned ``1.0.0``. Hatchling 1.32.4 builds ``1.0.0``,
``1.0.0`` and nothing: its ``DEFAULT_PATTERN``
``(?i)^(__version__|VERSION) *= *(['"])v?(?P<version>.+?)\\2``, searched with ``MULTILINE``,
takes the first line in file order assigning either name in any case, strips a ``v``, and
matches no annotation and no indentation.

The module is now read by that pattern; a module it matches nowhere is named through #495's
row, and a ``[tool.hatch.version]`` that sets its own ``pattern`` is named, not read by the
default one. A setuptools ``attr`` keeps #497's reading.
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
_NO_MATCH = "no line of src/app/__init__.py matches hatch's default version pattern"
_OWN_PATTERN = (
    "[tool.hatch.version] sets its own pattern, and Beadloom reads a hatch path only by "
    "hatch's default pattern"
)


def _setuptools(attr: str) -> str:
    return (
        '[project]\nname = "app"\ndynamic = ["version"]\n\n'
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


def _hatch(tmp_path: Path, module: str, pyproject: str = _HATCH) -> Path:
    return _write(tmp_path, {"pyproject.toml": pyproject, _MODULE: module})


class TestTheThreeMeasuredModules:
    def test_version_before_dunder_version_gives_the_first_in_file_order(
        self, tmp_path: Path
    ) -> None:
        """F1: hatch builds ``1.0.0``; Beadloom reported ``9.9.9``."""
        root = _hatch(tmp_path, 'VERSION = "1.0.0"\n__version__ = "9.9.9"\n')

        assert _reading(root) == ("1.0.0", 0, None)

    def test_a_v_prefix_is_stripped(self, tmp_path: Path) -> None:
        """F2: hatch builds ``1.0.0``; Beadloom reported ``v1.0.0``."""
        root = _hatch(tmp_path, '__version__ = "v1.0.0"\n')

        assert _reading(root) == ("1.0.0", 0, None)

    @pytest.mark.parametrize(
        "module",
        [
            pytest.param('__version__: str = "1.0.0"\n', id="annotated"),
            pytest.param('    __version__ = "1.0.0"\n', id="indented"),
        ],
    )
    def test_an_assignment_the_pattern_does_not_match_is_named(
        self, tmp_path: Path, module: str
    ) -> None:
        """F3: hatch's build fails; Beadloom reported ``1.0.0``."""
        root = _hatch(tmp_path, module)

        assert _reading(root) == _unfollowed(_NO_MATCH)


class TestEitherNameInAnyCase:
    @pytest.mark.parametrize(
        ("module", "version"),
        [
            pytest.param('__version__ = "9.9.9"\nVERSION = "1.0.0"\n', "9.9.9", id="dunder-first"),
            pytest.param('VERSION = "1.0.0"\n', "1.0.0", id="VERSION-only"),
            pytest.param('version = "1.0.0"\n', "1.0.0", id="lower-case-version"),
            pytest.param('__VERSION__ = "1.0.0"\n', "1.0.0", id="upper-case-dunder"),
            pytest.param('__version__ = "V1.0.0"\n', "1.0.0", id="upper-case-v-prefix"),
            pytest.param("__version__ = '1.0.0'\n", "1.0.0", id="single-quoted"),
            pytest.param('__version__="1.0.0"\n', "1.0.0", id="no-spaces"),
            pytest.param(
                '"""An app."""\n\n__version__ = "1.0.0"  # bumped\n', "1.0.0", id="docstring"
            ),
            pytest.param(
                '# __version__ = "9.9.9"\n__version__ = "1.0.0"\n', "1.0.0", id="comment-first"
            ),
            pytest.param(
                '__version__: str = "9.9.9"\nVERSION = "1.0.0"\n',
                "1.0.0",
                id="annotated-then-VERSION",
            ),
            pytest.param(
                '__version__ = ""\nVERSION = "1.0.0"\n', "1.0.0", id="empty-then-VERSION"
            ),
        ],
    )
    def test_the_first_matching_line_gives_the_version(
        self, tmp_path: Path, module: str, version: str
    ) -> None:
        root = _hatch(tmp_path, module)

        assert _reading(root) == (version, 0, None)


class TestAModuleThePatternMatchesNowhere:
    @pytest.mark.parametrize(
        "module",
        [
            pytest.param('__version__: Final[str] = "1.0.0"\n', id="annotated-final"),
            pytest.param('__version__\t= "1.0.0"\n', id="a-tab-before-the-equals"),
            pytest.param('__version__ = ""\n', id="an-empty-string"),
            pytest.param('__version__ = VERSION = "1.0.0"\n', id="a-chain"),
            pytest.param("__version__ = 1\n", id="a-number"),
            pytest.param(
                'from importlib.metadata import version\n__version__ = version("app")\n',
                id="a-call",
            ),
            pytest.param('__version__ = f"1.0.0"\n', id="an-f-string"),
            pytest.param('VERSION_INFO = "1.0.0"\n', id="another-name"),
            pytest.param('# __version__ = "1.0.0"\n', id="only-in-a-comment"),
            pytest.param("X = 1\n", id="no-assignment"),
            pytest.param("", id="an-empty-file"),
            pytest.param(
                "try:\n    __version__ = version('app')\n"
                "except Exception:\n    __version__ = '0.0.0'\n",
                id="an-indented-fallback",
            ),
        ],
    )
    def test_the_module_is_named(self, tmp_path: Path, module: str) -> None:
        root = _hatch(tmp_path, module)

        assert _reading(root) == _unfollowed(_NO_MATCH)

    def test_a_byte_order_mark_before_the_first_line_is_kept_as_hatch_keeps_it(
        self, tmp_path: Path
    ) -> None:
        """Hatch decodes the module as UTF-8 and keeps the mark, so line 1 does not match."""
        root = _hatch(tmp_path, '\ufeff__version__ = "1.0.0"\n')

        assert _reading(root) == _unfollowed(_NO_MATCH)

    def test_a_missing_module_keeps_its_reason(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH})

        assert _reading(root) == _unfollowed("src/app/__init__.py does not exist")


class TestTheHatchTable:
    def test_a_pattern_of_its_own_is_named_not_read_by_the_default(self, tmp_path: Path) -> None:
        """Hatch builds ``1.0.0`` from ``VER``; the default pattern would read ``9.9.9``."""
        pyproject = _HATCH + 'pattern = \'^VER = "(?P<version>[^"]+)"\'\n'
        root = _hatch(tmp_path, 'VER = "1.0.0"\n__version__ = "9.9.9"\n', pyproject)

        assert _reading(root) == _unfollowed(_OWN_PATTERN)

    def test_an_empty_pattern_is_hatchs_default(self, tmp_path: Path) -> None:
        pyproject = _HATCH + 'pattern = ""\n'
        root = _hatch(tmp_path, 'VERSION = "1.0.0"\n__version__ = "9.9.9"\n', pyproject)

        assert _reading(root) == ("1.0.0", 0, None)

    def test_the_regex_source_named_is_the_default_one(self, tmp_path: Path) -> None:
        pyproject = _HATCH.replace(
            "[tool.hatch.version]\n", '[tool.hatch.version]\nsource = "regex"\n'
        )
        root = _hatch(tmp_path, 'VERSION = "1.0.0"\n__version__ = "9.9.9"\n', pyproject)

        assert _reading(root) == ("1.0.0", 0, None)

    def test_the_code_source_is_named_not_read(self, tmp_path: Path) -> None:
        """hatch's ``code`` source executes the module; since #502 it is named, not read."""
        pyproject = _HATCH.replace(
            "[tool.hatch.version]\n", '[tool.hatch.version]\nsource = "code"\n'
        )
        root = _hatch(tmp_path, '__version__: str = "1.0.0"\n', pyproject)

        assert _reading(root) == _unfollowed(
            '[tool.hatch.version] sets source "code", which executes the module for its '
            "version, and Beadloom does not execute project code"
        )

    def test_without_a_dynamic_declaration_no_match_declares_none(self, tmp_path: Path) -> None:
        root = _hatch(
            tmp_path, '__version__: str = "1.0.0"\n', _HATCH.replace('dynamic = ["version"]\n', "")
        )

        assert _reading(root) == (None, 0, None)


class TestASetuptoolsAttrKeepsItsReading:
    @pytest.mark.parametrize(
        ("attr", "module", "reading"),
        [
            pytest.param(
                "app.__version__",
                '__version__: str = "1.0.0"\n',
                ("1.0.0", 0, None),
                id="annotated",
            ),
            pytest.param(
                "app.__version__", '    __version__ = "1.0.0"\n', ("1.0.0", 0, None), id="indented"
            ),
            pytest.param(
                "app.__version__",
                '__version__ = "v1.0.0"\n',
                ("1.0.0", 0, None),
                id="v-not-part-of-the-normal-form",
            ),
            pytest.param(
                "app.__version__",
                'VERSION = "1.0.0"\n__version__ = "9.9.9"\n',
                ("9.9.9", 0, None),
                id="the-named-attribute",
            ),
            pytest.param(
                "app.__version__",
                '__version__ = VERSION = "1.0.0"\n',
                ("1.0.0", 0, None),
                id="a-chain",
            ),
            pytest.param(
                "app.__version__",
                '__version__ = ""\n',
                _unfollowed("__version__ in src/app/__init__.py is an empty string"),
                id="an-empty-string",
            ),
            pytest.param(
                "app.VERSION",
                '__version__ = "9.9.9"\n',
                _unfollowed("src/app/__init__.py assigns no VERSION"),
                id="the-attribute-absent",
            ),
            pytest.param(
                "app.__version__",
                '\ufeff__version__ = "1.0.0"\n',
                ("1.0.0", 0, None),
                id="a-byte-order-mark",
            ),
        ],
    )
    def test_the_attr_is_read_as_before(
        self,
        tmp_path: Path,
        attr: str,
        module: str,
        reading: tuple[str | None, int, UnfollowedVersion | None],
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _setuptools(attr), _MODULE: module})

        assert _reading(root) == reading
