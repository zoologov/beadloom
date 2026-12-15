"""A version manifest Beadloom cannot read is named, never a project that declares none (#479).

``beadloom-k33s``. Measured on 2026-10-27 at ``b0236144``: ``detect_project_version`` over a
``package.json`` holding a ``//`` comment and declaring ``1.0.0`` returned ``None``, the answer
for a project that declares no version, so doctor read ``this project declares none`` over a
file that declares one. The same held for a manifest that is not UTF-8, an empty
``package.json``, a JSON top level that is no object and a ``version`` that is not a string.
A version read from a later manifest won over an earlier one that was not read: a
``pyproject.toml`` that is not UTF-8 beside a ``package.json`` declaring ``1.0.0`` gave
``1.0.0``.

A present manifest is now read, or named by :func:`unread_version_manifests` with the reason,
and the version is the first one the reading order declares only when no manifest ahead of it
went unread.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner.project_facts import (
    UnreadManifest,
    detect_project_version,
    unread_version_manifests,
)

if TYPE_CHECKING:
    from pathlib import Path

_JSONC = '{\n  // the web client\n  "name": "w",\n  "version": "1.0.0"\n}\n'
_JSONC_REASON = "not JSON: Expecting property name enclosed in double quotes at line 2, column 3"
_BYTE_ORDER_MARK = b"\xef\xbb\xbf"
#: One byte that is no UTF-8 on its own: ``é`` in Latin-1.
_LATIN_1 = "é".encode("latin-1")
_NOT_A_STRING = "version is not a string"
_NOT_UTF_8 = "not UTF-8 text"

_PROJECT = '[project]\nname = "app"\n'
_PACKAGE = '[package]\nname = "app"\n'
_HATCH = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
)
_SETUPTOOLS = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.setuptools.dynamic]\nversion = {attr = "app.__version__"}\n'
)
_VERSION_FILE = "src/app/__init__.py"


def _write(root: Path, files: dict[str, str | bytes]) -> Path:
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
    return root


def _reading(root: Path) -> tuple[str | None, tuple[UnreadManifest, ...]]:
    return detect_project_version(root), unread_version_manifests(root)


class TestAPackageJsonThatDoesNotParse:
    def test_a_comment_makes_it_unread_not_a_project_without_a_version(
        self, tmp_path: Path
    ) -> None:
        root = _write(tmp_path, {"package.json": _JSONC})

        assert _reading(root) == (None, (UnreadManifest("package.json", _JSONC_REASON),))

    @pytest.mark.parametrize(
        ("data", "reason"),
        [
            pytest.param(b"", "not JSON: Expecting value at line 1, column 1", id="empty-file"),
            pytest.param(b'["1.0.0"]\n', "not a JSON object", id="an-array"),
            pytest.param(
                b'{"name": "caf' + _LATIN_1 + b'", "version": "1.0.0"}\n',
                _NOT_UTF_8,
                id="not-utf-8",
            ),
            pytest.param(b'{"version": 1}\n', _NOT_A_STRING, id="a-number"),
            pytest.param(b'{"version": null}\n', _NOT_A_STRING, id="null"),
            pytest.param(b'{"version": ["1.0.0"]}\n', _NOT_A_STRING, id="an-array-value"),
        ],
    )
    def test_each_failure_is_named_with_its_reason(
        self, tmp_path: Path, data: bytes, reason: str
    ) -> None:
        root = _write(tmp_path, {"package.json": data})

        assert _reading(root) == (None, (UnreadManifest("package.json", reason),))

    def test_a_byte_order_mark_is_read_past(self, tmp_path: Path) -> None:
        root = _write(tmp_path, {"package.json": _BYTE_ORDER_MARK + b'{"version": "1.0.0"}\n'})

        assert _reading(root) == ("1.0.0", ())


class TestATomlManifestThatCannotBeRead:
    @pytest.mark.parametrize(
        ("name", "data", "reason"),
        [
            pytest.param(
                "pyproject.toml",
                (_PROJECT + 'version = "1.0.0"\ndescription = "caf').encode() + _LATIN_1 + b'"\n',
                _NOT_UTF_8,
                id="pyproject-not-utf-8",
            ),
            pytest.param(
                "pyproject.toml", _PROJECT + "version = 1\n", _NOT_A_STRING, id="pyproject-integer"
            ),
            pytest.param(
                "pyproject.toml", _PROJECT + "version = 1.0\n", _NOT_A_STRING, id="pyproject-float"
            ),
            pytest.param(
                "pyproject.toml",
                '[tool.poetry]\nname = "app"\nversion = 1\n',
                _NOT_A_STRING,
                id="poetry-integer",
            ),
            pytest.param(
                "Cargo.toml",
                (_PACKAGE + 'version = "1.0.0"\ndescription = "caf').encode() + _LATIN_1 + b'"\n',
                _NOT_UTF_8,
                id="cargo-not-utf-8",
            ),
            pytest.param(
                "Cargo.toml", _PACKAGE + "version = 1\n", _NOT_A_STRING, id="cargo-integer"
            ),
            # A version inherited from the workspace is no value of the wrong type: it is
            # followed, or named as an inheritance not followed (BDL-UX #496), in
            # test_a_workspace_inherited_cargo_version_is_followed.py.
            pytest.param(
                "Cargo.toml",
                _PACKAGE + 'version = { path = "x" }\n',
                _NOT_A_STRING,
                id="cargo-inline-table",
            ),
        ],
    )
    def test_each_failure_is_named_with_its_reason(
        self, tmp_path: Path, name: str, data: str | bytes, reason: str
    ) -> None:
        root = _write(tmp_path, {name: data})

        assert _reading(root) == (None, (UnreadManifest(name, reason),))

    @pytest.mark.parametrize(
        ("name", "data", "version"),
        [
            pytest.param(
                "pyproject.toml", _PROJECT + 'version = "1.0.0"\n', "1.0.0", id="pyproject"
            ),
            pytest.param("pyproject.toml", _PROJECT, None, id="pyproject-no-version"),
            pytest.param(
                "pyproject.toml", _PROJECT + 'version = ""\n', None, id="pyproject-empty-string"
            ),
            pytest.param("pyproject.toml", "", None, id="pyproject-empty-file"),
            pytest.param(
                "pyproject.toml",
                _BYTE_ORDER_MARK + (_PROJECT + 'version = "1.0.0"\n').encode(),
                "1.0.0",
                id="pyproject-byte-order-mark",
            ),
            pytest.param(
                "pyproject.toml",
                _PROJECT + 'versioned = 1\nversion = "1.0.0"\n',
                "1.0.0",
                id="pyproject-a-longer-key",
            ),
            pytest.param("Cargo.toml", _PACKAGE + 'version = "1.0.0"\n', "1.0.0", id="cargo"),
            pytest.param("Cargo.toml", _PACKAGE, None, id="cargo-no-version"),
            pytest.param("Cargo.toml", "", None, id="cargo-empty-file"),
        ],
    )
    def test_a_manifest_read_keeps_its_answer(
        self, tmp_path: Path, name: str, data: str | bytes, version: str | None
    ) -> None:
        root = _write(tmp_path, {name: data})

        assert _reading(root) == (version, ())


class TestADynamicVersionFile:
    @pytest.mark.parametrize("pyproject", [_HATCH, _SETUPTOOLS], ids=["hatch", "setuptools"])
    def test_a_version_file_that_is_not_utf_8_is_named(
        self, tmp_path: Path, pyproject: str
    ) -> None:
        version_file = b'__version__ = "1.0.0"\n# caf' + _LATIN_1 + b"\n"
        root = _write(tmp_path, {"pyproject.toml": pyproject, _VERSION_FILE: version_file})

        assert _reading(root) == (None, (UnreadManifest(_VERSION_FILE, _NOT_UTF_8),))

    @pytest.mark.parametrize(
        ("files", "version"),
        [
            pytest.param({_VERSION_FILE: '__version__ = "1.0.0"\n'}, "1.0.0", id="declared"),
            pytest.param({_VERSION_FILE: ""}, None, id="empty-file"),
            pytest.param({}, None, id="absent"),
            # Hatch keeps the mark, so its default pattern matches no line (BDL-UX #500);
            # under a setuptools attr the mark is dropped and the version read.
            pytest.param(
                {_VERSION_FILE: _BYTE_ORDER_MARK + b'__version__ = "1.0.0"\n'},
                None,
                id="byte-order-mark",
            ),
        ],
    )
    def test_a_version_file_read_keeps_its_answer(
        self, tmp_path: Path, files: dict[str, str | bytes], version: str | None
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _HATCH, **files})

        assert _reading(root) == (version, ())


class TestTheReadingOrder:
    def test_an_unread_manifest_ahead_of_a_version_leaves_the_version_unknown(
        self, tmp_path: Path
    ) -> None:
        """The unread file may declare the version that wins: no later one is substituted."""
        root = _write(
            tmp_path,
            {"package.json": _JSONC, "Cargo.toml": _PACKAGE + 'version = "2.0.0"\n'},
        )

        assert _reading(root) == (None, (UnreadManifest("package.json", _JSONC_REASON),))

    def test_a_pyproject_not_utf_8_ahead_of_a_package_json(self, tmp_path: Path) -> None:
        pyproject = b'[project]\nname = "caf' + _LATIN_1 + b'"\nversion = "2.0.0"\n'
        root = _write(
            tmp_path, {"pyproject.toml": pyproject, "package.json": '{"version": "1.0.0"}\n'}
        )

        assert _reading(root) == (None, (UnreadManifest("pyproject.toml", _NOT_UTF_8),))

    def test_every_unread_manifest_is_named_when_none_declares(self, tmp_path: Path) -> None:
        pyproject = b'[project]\nname = "caf' + _LATIN_1 + b'"\n'
        root = _write(tmp_path, {"pyproject.toml": pyproject, "package.json": _JSONC})

        assert _reading(root) == (
            None,
            (
                UnreadManifest("pyproject.toml", _NOT_UTF_8),
                UnreadManifest("package.json", _JSONC_REASON),
            ),
        )

    def test_a_version_ahead_of_an_unread_manifest_is_read(self, tmp_path: Path) -> None:
        """A manifest after the one that declares the version cannot change it."""
        root = _write(
            tmp_path,
            {"pyproject.toml": _PROJECT + 'version = "1.0.0"\n', "package.json": _JSONC},
        )

        assert _reading(root) == ("1.0.0", ())

    def test_a_read_manifest_without_a_version_ahead_of_an_unread_one(
        self, tmp_path: Path
    ) -> None:
        root = _write(tmp_path, {"pyproject.toml": _PROJECT, "package.json": _JSONC})

        assert _reading(root) == (None, (UnreadManifest("package.json", _JSONC_REASON),))

    def test_no_manifest_is_no_version_and_nothing_unread(self, tmp_path: Path) -> None:
        assert _reading(tmp_path) == (None, ())
