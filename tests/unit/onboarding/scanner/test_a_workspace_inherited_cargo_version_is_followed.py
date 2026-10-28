"""A Cargo version inherited from the workspace is read there, or named as not followed (#496).

``beadloom-ihbb``. Measured on 2026-10-28 at ``195706d6``: over a ``Cargo.toml`` whose
``[package]`` declares ``version.workspace = true`` or ``version = { workspace = true }``,
``detect_project_version`` returned ``None`` and :func:`unread_version_manifests` named the file
``UnreadManifest("Cargo.toml", "version is not a string")`` -- whether or not the same file held
the ``[workspace.package]`` table Cargo reads the version from. Doctor therefore said Beadloom
``could not read Cargo.toml`` over a file it had read, and CLAUDE.md got no version line.

The inheritance is now followed to ``[workspace.package].version`` of the same file. The
package Beadloom reads is the project root's own ``Cargo.toml``, so every directory above it is
above the project root, which bounds the search: no ``Cargo.toml`` above it is read. When the
table is not found, declares no version or declares one that is not a string, the inheritance is
named by :func:`unfollowed_workspace_version` and no file is named unread. A ``[package]``
version that is a number or a table other than the workspace one keeps the reason
``version is not a string``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner.project_facts import (
    InheritedVersion,
    UnreadManifest,
    detect_project_version,
    unfollowed_workspace_version,
    unread_version_manifests,
)

if TYPE_CHECKING:
    from pathlib import Path

_PACKAGE = '[package]\nname = "app"\n'
_DOTTED = _PACKAGE + "version.workspace = true\n"
_INLINE = _PACKAGE + "version = { workspace = true }\n"
_WORKSPACE = '[workspace]\nmembers = ["."]\n\n[workspace.package]\n'
_VIRTUAL = '[workspace]\nmembers = ["app"]\n\n[workspace.package]\nversion = "1.0.0"\n'

_NOT_FOUND = (
    "which Beadloom did not find (no [workspace.package] table in Cargo.toml, "
    "and Beadloom reads no Cargo.toml above the project root)"
)
_NO_VERSION = "whose [workspace.package] table in Cargo.toml declares no version"
_NOT_A_STRING = "whose [workspace.package] version in Cargo.toml is not a string"


def _write(root: Path, files: dict[str, str]) -> Path:
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    return root


def _reading(
    root: Path,
) -> tuple[str | None, tuple[UnreadManifest, ...], InheritedVersion | None]:
    return (
        detect_project_version(root),
        unread_version_manifests(root),
        unfollowed_workspace_version(root),
    )


def _inherited(reason: str) -> tuple[None, tuple[UnreadManifest, ...], InheritedVersion]:
    return None, (), InheritedVersion("Cargo.toml", reason)


class TestTheWorkspaceTableInTheSameFile:
    @pytest.mark.parametrize("package", [_DOTTED, _INLINE], ids=["dotted-key", "inline-table"])
    def test_the_version_is_read_from_the_workspace_package_table(
        self, tmp_path: Path, package: str
    ) -> None:
        root = _write(tmp_path, {"Cargo.toml": _WORKSPACE + 'version = "1.0.0"\n\n' + package})

        assert _reading(root) == ("1.0.0", (), None)

    def test_the_workspace_table_after_the_package_is_read(self, tmp_path: Path) -> None:
        cargo = _INLINE + "\n" + _WORKSPACE + 'version = "2.0.0"\n'

        assert _reading(_write(tmp_path, {"Cargo.toml": cargo})) == ("2.0.0", (), None)

    def test_a_comment_after_the_inheritance_still_inherits(self, tmp_path: Path) -> None:
        cargo = _WORKSPACE + 'version = "1.0.0"\n\n' + _PACKAGE
        cargo += "version.workspace = true  # one version for every crate\n"

        assert _reading(_write(tmp_path, {"Cargo.toml": cargo})) == ("1.0.0", (), None)

    def test_spaces_inside_the_inline_table_still_inherit(self, tmp_path: Path) -> None:
        cargo = _WORKSPACE + 'version = "1.0.0"\n\n' + _PACKAGE + "version={workspace=true}\n"

        assert _reading(_write(tmp_path, {"Cargo.toml": cargo})) == ("1.0.0", (), None)


class TestAWorkspaceTableNotFollowed:
    @pytest.mark.parametrize("package", [_DOTTED, _INLINE], ids=["dotted-key", "inline-table"])
    def test_an_absent_table_is_named_as_the_inheritance_not_found(
        self, tmp_path: Path, package: str
    ) -> None:
        root = _write(tmp_path, {"Cargo.toml": package})

        assert _reading(root) == _inherited(_NOT_FOUND)

    def test_a_workspace_table_without_a_package_table_is_not_found(self, tmp_path: Path) -> None:
        cargo = '[workspace]\nmembers = ["."]\n\n' + _DOTTED

        assert _reading(_write(tmp_path, {"Cargo.toml": cargo})) == _inherited(_NOT_FOUND)

    @pytest.mark.parametrize(
        "body",
        ['edition = "2021"\n', 'version = ""\n', ""],
        ids=["no-version-key", "empty-string", "empty-table"],
    )
    def test_a_table_declaring_no_version_is_named(self, tmp_path: Path, body: str) -> None:
        cargo = _WORKSPACE + body + "\n" + _DOTTED

        assert _reading(_write(tmp_path, {"Cargo.toml": cargo})) == _inherited(_NO_VERSION)

    @pytest.mark.parametrize(
        "value",
        ["1", "1.0", "{ a = 1 }", "true"],
        ids=["integer", "float", "inline-table", "boolean"],
    )
    def test_a_workspace_version_that_is_not_a_string_is_named(
        self, tmp_path: Path, value: str
    ) -> None:
        cargo = _WORKSPACE + f"version = {value}\n\n" + _DOTTED

        assert _reading(_write(tmp_path, {"Cargo.toml": cargo})) == _inherited(_NOT_A_STRING)


class TestTheProjectRootBoundsTheSearch:
    def test_a_workspace_root_above_the_project_root_is_not_read(self, tmp_path: Path) -> None:
        """The package's directory is the project root, and nothing above it is read."""
        _write(tmp_path, {"Cargo.toml": _VIRTUAL, "app/Cargo.toml": _INLINE})

        assert _reading(tmp_path / "app") == _inherited(_NOT_FOUND)

    def test_a_virtual_workspace_at_the_project_root_declares_no_package_version(
        self, tmp_path: Path
    ) -> None:
        """No member is read, so no inheritance is met: the old answer, unchanged."""
        root = _write(tmp_path, {"Cargo.toml": _VIRTUAL, "app/Cargo.toml": _INLINE})

        assert _reading(root) == (None, (), None)


class TestAPackageVersionThatDoesNotInherit:
    @pytest.mark.parametrize(
        "line",
        [
            "version = 1",
            "version = 1.0",
            'version = { path = "x" }',
            "version.workspace = false",
            "version = { workspace = false }",
        ],
        ids=["integer", "float", "other-inline-table", "dotted-false", "inline-false"],
    )
    def test_keeps_the_reason_version_is_not_a_string(self, tmp_path: Path, line: str) -> None:
        cargo = _WORKSPACE + 'version = "1.0.0"\n\n' + _PACKAGE + line + "\n"

        assert _reading(_write(tmp_path, {"Cargo.toml": cargo})) == (
            None,
            (UnreadManifest("Cargo.toml", "version is not a string"),),
            None,
        )

    def test_a_string_version_is_read_over_the_workspace_one(self, tmp_path: Path) -> None:
        cargo = _WORKSPACE + 'version = "2.0.0"\n\n' + _PACKAGE + 'version = "1.0.0"\n'

        assert _reading(_write(tmp_path, {"Cargo.toml": cargo})) == ("1.0.0", (), None)


class TestTheReadingOrder:
    def test_a_pyproject_version_ahead_of_an_unfollowed_inheritance_wins(
        self, tmp_path: Path
    ) -> None:
        root = _write(
            tmp_path,
            {
                "pyproject.toml": '[project]\nname = "app"\nversion = "1.0.0"\n',
                "Cargo.toml": _DOTTED,
            },
        )

        assert _reading(root) == ("1.0.0", (), None)

    def test_a_package_json_without_a_version_reaches_the_inherited_one(
        self, tmp_path: Path
    ) -> None:
        cargo = _WORKSPACE + 'version = "1.0.0"\n\n' + _DOTTED
        root = _write(tmp_path, {"package.json": '{"name": "web"}\n', "Cargo.toml": cargo})

        assert _reading(root) == ("1.0.0", (), None)

    def test_an_unread_manifest_ahead_is_named_beside_the_inheritance(
        self, tmp_path: Path
    ) -> None:
        root = _write(tmp_path, {"package.json": '{"version": 1}\n', "Cargo.toml": _DOTTED})

        assert _reading(root) == (
            None,
            (UnreadManifest("package.json", "version is not a string"),),
            InheritedVersion("Cargo.toml", _NOT_FOUND),
        )

    def test_an_unread_manifest_ahead_keeps_the_version_unknown(self, tmp_path: Path) -> None:
        cargo = _WORKSPACE + 'version = "1.0.0"\n\n' + _DOTTED
        root = _write(tmp_path, {"package.json": '{"version": 1}\n', "Cargo.toml": cargo})

        assert _reading(root) == (
            None,
            (UnreadManifest("package.json", "version is not a string"),),
            None,
        )
