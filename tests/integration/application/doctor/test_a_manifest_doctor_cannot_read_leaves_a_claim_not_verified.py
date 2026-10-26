"""A manifest doctor cannot read leaves the test framework claim not verified (#478).

``beadloom-atvb``. Measured on 2026-10-26 at ``83790382``: over a ``package.json`` holding a
``//`` comment, which JSON does not allow, the test framework row read
``Test framework claim names nothing this project declares: jest (declared: no dependency)``
— a warning stating that the project declares nothing, over a file that declares ``jest``.
The row is now ``INFO`` and names the file and why it was not read, unless a manifest that
was read declares a name the claim holds. The rows over manifests that are read are
unchanged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.doctor import Check, Severity, _check_test_framework_claim

if TYPE_CHECKING:
    from pathlib import Path

_JSONC = '{\n  // the web client\n  "name": "w",\n  "devDependencies": {"jest": "^29"}\n}\n'
_JSONC_REASON = (
    "package.json (not JSON: Expecting property name enclosed in double quotes"
    " at line 2, column 3)"
)
_PYPROJECT = '[project]\nname = "x"\ndependencies = ["pytest"]\n'


def _row(root: Path, claim: str) -> Check:
    (row,) = _check_test_framework_claim(f"- **Tests:** {claim}\n", root)
    return row


def test_a_package_json_that_does_not_parse_is_named_not_empty(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(_JSONC, encoding="utf-8")

    row = _row(tmp_path, "jest")

    assert row.severity is Severity.INFO
    assert row.description == (
        f"Test framework claim 'jest'; Beadloom could not read {_JSONC_REASON} — not verified."
    )


def test_a_claim_a_manifest_read_declares_is_still_ok(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(_PYPROJECT, encoding="utf-8")
    (tmp_path / "package.json").write_text(_JSONC, encoding="utf-8")

    row = _row(tmp_path, "pytest")

    assert row.severity is Severity.OK
    assert row.description == "Test framework claim is declared by this project: pytest"


def test_a_claim_no_manifest_read_declares_is_not_verified(tmp_path: Path) -> None:
    """The unread file may declare it: no warning names what the project declares."""
    (tmp_path / "pyproject.toml").write_text(_PYPROJECT, encoding="utf-8")
    (tmp_path / "package.json").write_text(_JSONC, encoding="utf-8")

    row = _row(tmp_path, "jest")

    assert row.severity is Severity.INFO
    assert row.description == (
        f"Test framework claim 'jest'; Beadloom could not read {_JSONC_REASON} — not verified."
    )


def test_every_manifest_not_read_is_named(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_bytes(b'[project]\nname = "caf\xe9"\n')
    (tmp_path / "package.json").write_text(_JSONC, encoding="utf-8")

    row = _row(tmp_path, "jest")

    assert row.description == (
        "Test framework claim 'jest'; Beadloom could not read pyproject.toml (not UTF-8 text); "
        f"{_JSONC_REASON} — not verified."
    )


def test_no_manifest_keeps_its_row(tmp_path: Path) -> None:
    row = _row(tmp_path, "pytest")

    assert row.severity is Severity.INFO
    assert row.description == (
        "Test framework claim 'pytest'; this project has no dependency manifest Beadloom can "
        "read — not verified."
    )


def test_a_manifest_read_that_declares_nothing_keeps_its_warning(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text('{"name": "w"}', encoding="utf-8")

    row = _row(tmp_path, "jest")

    assert row.severity is Severity.WARNING
    assert row.description == (
        "Test framework claim names nothing this project declares: jest (declared: no dependency)"
    )
