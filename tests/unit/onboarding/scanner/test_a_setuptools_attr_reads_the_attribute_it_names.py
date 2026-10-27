"""A setuptools ``attr`` is read for the attribute it names, never for ``__version__`` (#497).

``beadloom-acev``. Measured on 2026-10-27 on ``75b6d3cd``'s ``src``: over a ``pyproject.toml``
declaring ``dynamic = ["version"]`` with ``[tool.setuptools.dynamic]`` ``version = { attr =
"app.VERSION" }`` and ``src/app/__init__.py`` holding ``__version__ = "9.9.9"`` and ``VERSION =
"1.0.0"``, ``detect_project_version`` returned ``9.9.9``: the module's first ``__version__``
assignment, whatever attribute the ``attr`` named. A module holding only ``__version__`` gave
its number for ``app.VERSION`` too, and a module holding only ``VERSION = "1.0.0"`` was named
``assigns no __version__``.

The attribute is the ``attr``'s last dotted component, as setuptools' ``read_attr`` splits it,
and a module that does not assign it is named for that attribute. A ``[tool.hatch.version]
path`` is read by hatch's default pattern since BDL-UX #500 (``beadloom-9uia``): the first line
assigning ``__version__`` or ``VERSION``.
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
_BOTH = '__version__ = "9.9.9"\nVERSION = "1.0.0"\n'
_BOTH_REVERSED = 'VERSION = "1.0.0"\n__version__ = "9.9.9"\n'
_HATCH = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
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


class TestTheMeasuredModule:
    def test_the_attribute_the_attr_names_is_read(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _setuptools("app.VERSION"), _MODULE: _BOTH})

        assert _reading(root) == ("1.0.0", 0, None)

    def test_the_order_of_the_two_assignments_does_not_decide(self, tmp_path: Path) -> None:
        root = _write(
            tmp_path, {"pyproject.toml": _setuptools("app.VERSION"), _MODULE: _BOTH_REVERSED}
        )

        assert _reading(root) == ("1.0.0", 0, None)

    @pytest.mark.parametrize(
        "module",
        [pytest.param(_BOTH, id="dunder-first"), pytest.param(_BOTH_REVERSED, id="VERSION-first")],
    )
    def test_an_attr_naming_dunder_version_reads_dunder_version(
        self, tmp_path: Path, module: str
    ) -> None:
        root = _write(
            tmp_path, {"pyproject.toml": _setuptools("app.__version__"), _MODULE: module}
        )

        assert _reading(root) == ("9.9.9", 0, None)


class TestTheAttributeName:
    @pytest.mark.parametrize(
        ("attr", "module"),
        [
            pytest.param("app.VERSION", 'VERSION = "1.0.0"\n', id="VERSION"),
            pytest.param("app.version", 'version = "1.0.0"\n', id="version"),
            pytest.param("app.__version__", '__version__ = "1.0.0"\n', id="dunder"),
        ],
    )
    def test_the_named_attribute_alone_is_read(
        self, tmp_path: Path, attr: str, module: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _setuptools(attr), _MODULE: module})

        assert _reading(root) == ("1.0.0", 0, None)

    def test_a_flat_layout_module_is_read_for_the_named_attribute(self, tmp_path: Path) -> None:
        root = _write(
            tmp_path, {"pyproject.toml": _setuptools("app.VERSION"), "app/__init__.py": _BOTH}
        )

        assert _reading(root) == ("1.0.0", 0, None)

    def test_a_dotted_attr_into_a_subpackage_reads_its_last_component(
        self, tmp_path: Path
    ) -> None:
        root = _write(
            tmp_path,
            {
                "pyproject.toml": _setuptools("app.about.VERSION"),
                "src/app/about/__init__.py": _BOTH,
            },
        )

        assert _reading(root) == ("1.0.0", 0, None)

    @pytest.mark.parametrize(
        "module",
        [
            pytest.param('__version__ = "9.9.9"\nVERSION: str = "1.0.0"\n', id="annotated"),
            pytest.param('VERSION: Final[str] = "1.0.0"\n', id="annotated-final"),
            pytest.param("__version__ = '9.9.9'\nVERSION = '1.0.0'  # bumped\n", id="single"),
        ],
    )
    def test_the_string_literal_shapes_of_495_are_read_under_the_name(
        self, tmp_path: Path, module: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _setuptools("app.VERSION"), _MODULE: module})

        assert _reading(root) == ("1.0.0", 0, None)


class TestANamedAttributeNotFollowed:
    @pytest.mark.parametrize(
        ("module", "reason"),
        [
            pytest.param(
                '__version__ = "9.9.9"\n',
                "src/app/__init__.py assigns no VERSION",
                id="only-dunder-version",
            ),
            pytest.param("X = 1\n", "src/app/__init__.py assigns no VERSION", id="no-line"),
            pytest.param(
                '# VERSION = "1.0.0"\n__version__ = "9.9.9"\n',
                "src/app/__init__.py assigns no VERSION",
                id="only-in-a-comment",
            ),
            pytest.param(
                'VERSION_INFO = "1.0.0"\n',
                "src/app/__init__.py assigns no VERSION",
                id="a-longer-name",
            ),
            pytest.param(
                '__version__ = "9.9.9"\nVERSION = 1\n',
                "VERSION in src/app/__init__.py is not a string literal",
                id="a-number",
            ),
            pytest.param(
                '__version__ = "9.9.9"\nVERSION = (1, 0, 0)\n',
                "VERSION in src/app/__init__.py is not a string literal",
                id="a-tuple",
            ),
            pytest.param(
                'VERSION = f"1.0.0"\n',
                "VERSION in src/app/__init__.py is not a string literal",
                id="an-f-string",
            ),
            pytest.param(
                '__version__ = "1.0.0"\nVERSION = __version__\n',
                "VERSION in src/app/__init__.py is not a string literal",
                id="an-alias",
            ),
            pytest.param(
                '__version__ = "9.9.9"\nVERSION = ""\n',
                "VERSION in src/app/__init__.py is an empty string",
                id="an-empty-string",
            ),
        ],
    )
    def test_the_module_is_named_for_the_attribute(
        self, tmp_path: Path, module: str, reason: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _setuptools("app.VERSION"), _MODULE: module})

        assert _reading(root) == _unfollowed(reason)

    def test_a_subpackage_missing_the_attribute_is_named_by_its_path(self, tmp_path: Path) -> None:
        root = _write(
            tmp_path,
            {
                "pyproject.toml": _setuptools("app.about.VERSION"),
                "src/app/about/__init__.py": '__version__ = "9.9.9"\n',
            },
        )

        assert _reading(root) == _unfollowed("src/app/about/__init__.py assigns no VERSION")


class TestAHatchPathReadsTheFirstNameInFileOrder:
    def test_a_hatch_path_reads_dunder_version_before_version(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: _BOTH})

        assert _reading(root) == ("9.9.9", 0, None)

    def test_a_hatch_path_module_holding_only_version_reads_it(self, tmp_path: Path) -> None:
        """Hatch's default pattern reads ``VERSION`` too (BDL-UX #500)."""
        root = _write(tmp_path, {"pyproject.toml": _HATCH, _MODULE: 'VERSION = "1.0.0"\n'})

        assert _reading(root) == ("1.0.0", 0, None)


class TestAChainedAssignment:
    """setuptools reads every target of an assignment (``StaticModule`` walks ``targets``)."""

    @pytest.mark.parametrize(
        ("attr", "module"),
        [
            pytest.param("app.VERSION", '__version__ = VERSION = "1.0.0"\n', id="VERSION-second"),
            pytest.param("app.VERSION", 'VERSION = __version__ = "1.0.0"\n', id="VERSION-first"),
            pytest.param(
                "app.__version__", '__version__ = VERSION = "1.0.0"\n', id="dunder-first"
            ),
        ],
    )
    def test_a_setuptools_attr_reads_a_chained_target(
        self, tmp_path: Path, attr: str, module: str
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _setuptools(attr), _MODULE: module})

        assert _reading(root) == ("1.0.0", 0, None)

    def test_a_hatch_path_does_not_read_a_chain(self, tmp_path: Path) -> None:
        """hatch's default pattern wants a quote after ``__version__ =``; a chain is not read."""
        root = _write(
            tmp_path, {"pyproject.toml": _HATCH, _MODULE: '__version__ = VERSION = "1.0.0"\n'}
        )

        assert _reading(root) == _unfollowed(
            "no line of src/app/__init__.py matches hatch's default version pattern"
        )
