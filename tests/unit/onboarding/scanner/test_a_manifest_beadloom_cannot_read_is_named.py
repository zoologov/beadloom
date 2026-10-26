"""A dependency manifest Beadloom cannot read is named, never an empty declaration (#478).

``beadloom-atvb``. Measured on 2026-10-26 at ``83790382``: ``declared_dependency_names`` over a
``package.json`` holding a ``//`` comment returned ``()``, the answer for a project whose
manifests declare nothing, so doctor read ``(declared: no dependency)`` over a file that
declares ``jest``. JSON has no comments, so the file does not parse; a trailing comma, an
empty file, a top level that is no object and a UTF-8 byte-order mark failed the same way. A
manifest that was not UTF-8 was skipped as if it were absent, and a byte-order mark hid the
first table of a TOML manifest.

A present manifest is now read, or named by :func:`unread_manifests` with the reason; the
names come only from the manifests read, and ``None`` means none was.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner.project_facts import (
    UnreadManifest,
    declared_dependency_names,
    detect_declared_dependencies,
    unread_manifests,
)

if TYPE_CHECKING:
    from pathlib import Path

#: #475's population case: the comment is the first line inside the object.
_JSONC = '{\n  // the web client\n  "name": "w",\n  "devDependencies": {"jest": "^29"}\n}\n'

_BYTE_ORDER_MARK = b"\xef\xbb\xbf"

#: One byte that is no UTF-8 on its own: ``é`` in Latin-1.
_LATIN_1 = "é".encode("latin-1")


def _write(root: Path, name: str, data: str | bytes) -> Path:
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    (root / name).write_bytes(raw)
    return root


class TestAPackageJsonThatDoesNotParse:
    def test_a_comment_makes_it_unread_not_an_empty_declaration(self, tmp_path: Path) -> None:
        root = _write(tmp_path, "package.json", _JSONC)

        assert declared_dependency_names(root) is None
        assert unread_manifests(root) == (
            UnreadManifest(
                "package.json",
                "not JSON: Expecting property name enclosed in double quotes at line 2, column 3",
            ),
        )

    @pytest.mark.parametrize(
        ("text", "reason"),
        [
            pytest.param("", "not JSON: Expecting value at line 1, column 1", id="empty-file"),
            pytest.param(
                '[{"devDependencies": {"jest": "^29"}}]\n', "not a JSON object", id="an-array"
            ),
        ],
    )
    def test_each_failure_is_named_with_its_reason(
        self, tmp_path: Path, text: str, reason: str
    ) -> None:
        root = _write(tmp_path, "package.json", text)

        assert declared_dependency_names(root) is None
        assert unread_manifests(root) == (UnreadManifest("package.json", reason),)

    def test_a_trailing_comma_is_named_in_the_interpreter_s_words(self, tmp_path: Path) -> None:
        """The reason quotes :mod:`json`, whose words for this case are the interpreter's.

        Measured on 2026-10-26: 3.10 to 3.12 say ``Expecting property name enclosed in double
        quotes`` at column 37, 3.13 and 3.14 ``Illegal trailing comma before end of object``
        at column 36. A comment and an empty file read the same on all five.
        """
        root = _write(tmp_path, "package.json", '{"devDependencies": {"jest": "^29"},}\n')

        assert declared_dependency_names(root) is None
        (unread,) = unread_manifests(root)
        assert unread.file == "package.json"
        assert unread.reason.startswith("not JSON: ")
        assert unread.reason.rpartition(" at ")[2] in {"line 1, column 36", "line 1, column 37"}

    def test_a_manifest_read_beside_it_still_declares_its_names(self, tmp_path: Path) -> None:
        """The names come from the manifests read; the one not read is named apart."""
        _write(tmp_path, "pyproject.toml", '[project]\nname = "x"\ndependencies = ["pytest"]\n')
        root = _write(tmp_path, "package.json", _JSONC)

        assert declared_dependency_names(root) == ("pytest",)
        assert [u.file for u in unread_manifests(root)] == ["package.json"]

    def test_the_runtime_dependencies_stay_empty_and_are_not_rendered(
        self, tmp_path: Path
    ) -> None:
        """The CLAUDE.md stack line omits what it cannot read: unchanged by #478."""
        root = _write(tmp_path, "package.json", _JSONC)

        assert detect_declared_dependencies(root) == ()


@pytest.mark.parametrize(
    ("manifest", "data"),
    [
        pytest.param(
            "pyproject.toml",
            b'[project]\nname = "caf' + _LATIN_1 + b'"\ndependencies = ["pytest"]\n',
            id="pyproject",
        ),
        pytest.param(
            "package.json",
            b'{"name": "caf' + _LATIN_1 + b'", "devDependencies": {"jest": "^29"}}',
            id="package-json",
        ),
        pytest.param(
            "Cargo.toml",
            b'[package]\nname = "caf' + _LATIN_1 + b'"\n[dev-dependencies]\nproptest = "1"\n',
            id="cargo",
        ),
        pytest.param(
            "go.mod",
            b"module example.com/caf" + _LATIN_1 + b"\nrequire github.com/x/testify v1.9.0\n",
            id="go-mod",
        ),
        pytest.param("Gemfile", b"# caf" + _LATIN_1 + b'\ngem "rspec"\n', id="gemfile"),
        pytest.param(
            "build.gradle",
            b"// caf" + _LATIN_1 + b'\ndependencies { implementation "g:guava:1" }\n',
            id="gradle",
        ),
        pytest.param(
            "pom.xml",
            b"<project><!-- caf" + _LATIN_1 + b" --></project>\n",
            id="pom",
        ),
    ],
)
def test_a_manifest_that_is_not_utf_8_is_named_not_absent(
    tmp_path: Path, manifest: str, data: bytes
) -> None:
    root = _write(tmp_path, manifest, data)

    assert declared_dependency_names(root) is None
    assert unread_manifests(root) == (UnreadManifest(manifest, "not UTF-8 text"),)


@pytest.mark.parametrize(
    ("manifest", "text", "names"),
    [
        pytest.param(
            "pyproject.toml",
            '[project]\nname = "x"\ndependencies = ["pytest"]\n',
            ("pytest",),
            id="pyproject",
        ),
        pytest.param(
            "Cargo.toml", '[dev-dependencies]\nproptest = "1"\n', ("proptest",), id="cargo"
        ),
        pytest.param(
            "package.json", '{"devDependencies": {"jest": "^29"}}', ("jest",), id="package-json"
        ),
    ],
)
def test_a_byte_order_mark_hides_no_declaration(
    tmp_path: Path, manifest: str, text: str, names: tuple[str, ...]
) -> None:
    root = _write(tmp_path, manifest, _BYTE_ORDER_MARK + text.encode("utf-8"))

    assert declared_dependency_names(root) == names
    assert unread_manifests(root) == ()


def test_a_byte_order_mark_hides_no_runtime_dependency(tmp_path: Path) -> None:
    root = _write(
        tmp_path,
        "pyproject.toml",
        _BYTE_ORDER_MARK + b'[project]\nname = "x"\ndependencies = ["click"]\n',
    )

    assert detect_declared_dependencies(root) == ("click",)


@pytest.mark.parametrize(
    ("manifest", "text"),
    [
        pytest.param("pyproject.toml", "", id="pyproject-empty"),
        pytest.param("pyproject.toml", "[tool.ruff]\nline-length = 99\n", id="pyproject-no-table"),
        pytest.param("package.json", "{}", id="package-json-empty-object"),
        pytest.param("Cargo.toml", '[package]\nname = "c"\n', id="cargo-no-table"),
        pytest.param("go.mod", "module example.com/x\n\ngo 1.22\n", id="go-mod-module-only"),
        pytest.param("Gemfile", "source 'https://rubygems.org'\n", id="gemfile-source-only"),
        pytest.param("build.gradle", "", id="gradle-empty"),
        pytest.param("pom.xml", "<project/>\n", id="pom-no-dependency"),
    ],
)
def test_a_manifest_that_is_read_and_declares_nothing_is_still_empty(
    tmp_path: Path, manifest: str, text: str
) -> None:
    root = _write(tmp_path, manifest, text)

    assert declared_dependency_names(root) == ()
    assert unread_manifests(root) == ()


def test_no_manifest_is_neither_read_nor_unread(tmp_path: Path) -> None:
    assert declared_dependency_names(tmp_path) is None
    assert unread_manifests(tmp_path) == ()
