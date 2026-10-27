"""A version manifest doctor cannot read leaves the version claim not verified (#479).

``beadloom-k33s``. Measured on 2026-10-27 at ``b0236144``: over a ``package.json`` holding a
``//`` comment and declaring ``1.0.0``, the version row read
``CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or
Cargo.toml — not verified.`` — a sentence stating that the project declares no version, over a
file that declares one. The row now names each file not read and why, as the test framework
row of #478 does. A ``package.json`` that did not parse beside a ``Cargo.toml`` declaring
``2.0.0`` read ``Version drift: CLAUDE.md claims 1.0.0, this project declares 2.0.0`` and is
now not verified as well, since the unread file comes first in the reading order. The rows
over manifests that are read are unchanged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.doctor import Check, Severity, _check_agent_instructions

if TYPE_CHECKING:
    from pathlib import Path

_JSONC = '{\n  // the web client\n  "name": "w",\n  "version": "1.0.0"\n}\n'
_JSONC_REASON = (
    "package.json (not JSON: Expecting property name enclosed in double quotes"
    " at line 2, column 3)"
)
_DECLARES_NONE = (
    "CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, "
    "package.json or Cargo.toml — not verified."
)


def _row(root: Path, files: dict[str, str | bytes]) -> Check:
    for name, data in files.items():
        raw = data if isinstance(data, bytes) else data.encode("utf-8")
        (root / name).write_bytes(raw)
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text("- **Current version:** 1.0.0\n", encoding="utf-8")
    (row,) = [c for c in _check_agent_instructions(root) if c.name == "agent_instructions_version"]
    return row


def test_a_package_json_that_does_not_parse_is_named_not_declaring_none(tmp_path: Path) -> None:
    row = _row(tmp_path, {"package.json": _JSONC})

    assert row.severity is Severity.INFO
    assert row.description == (
        f"CLAUDE.md claims version 1.0.0; Beadloom could not read {_JSONC_REASON} — not verified."
    )


def test_every_manifest_not_read_is_named(tmp_path: Path) -> None:
    pyproject = b'[project]\nname = "caf\xe9"\n'

    row = _row(tmp_path, {"pyproject.toml": pyproject, "package.json": _JSONC})

    assert row.severity is Severity.INFO
    assert row.description == (
        "CLAUDE.md claims version 1.0.0; Beadloom could not read pyproject.toml "
        f"(not UTF-8 text); {_JSONC_REASON} — not verified."
    )


def test_an_unread_manifest_ahead_of_the_version_is_no_drift(tmp_path: Path) -> None:
    """The unread file comes first in the reading order and may declare the claimed version."""
    cargo = '[package]\nname = "app"\nversion = "2.0.0"\n'

    row = _row(tmp_path, {"package.json": _JSONC, "Cargo.toml": cargo})

    assert row.severity is Severity.INFO
    assert row.description == (
        f"CLAUDE.md claims version 1.0.0; Beadloom could not read {_JSONC_REASON} — not verified."
    )


def test_a_version_that_is_not_a_string_is_named(tmp_path: Path) -> None:
    row = _row(tmp_path, {"package.json": '{"version": 1}\n'})

    assert row.description == (
        "CLAUDE.md claims version 1.0.0; Beadloom could not read package.json "
        "(version is not a string) — not verified."
    )


@pytest.mark.parametrize(
    ("files", "severity", "description"),
    [
        pytest.param({}, Severity.INFO, _DECLARES_NONE, id="no-manifest"),
        pytest.param(
            {"package.json": '{"name": "w"}\n'}, Severity.INFO, _DECLARES_NONE, id="no-version"
        ),
        pytest.param(
            {"pyproject.toml": '[project]\nname = "app"\n'},
            Severity.INFO,
            _DECLARES_NONE,
            id="pyproject-no-version",
        ),
        pytest.param(
            {"package.json": '{"version": "1.0.0"}\n'},
            Severity.OK,
            "Version claim matches: 1.0.0",
            id="matches",
        ),
        pytest.param(
            {"package.json": '{"version": "2.0.0"}\n'},
            Severity.WARNING,
            "Version drift: CLAUDE.md claims 1.0.0, this project declares 2.0.0",
            id="drift",
        ),
        pytest.param(
            {
                "pyproject.toml": '[project]\nname = "app"\nversion = "1.0.0"\n',
                "package.json": _JSONC,
            },
            Severity.OK,
            "Version claim matches: 1.0.0",
            id="read-ahead-of-unread",
        ),
    ],
)
def test_a_manifest_read_keeps_its_row(
    tmp_path: Path, files: dict[str, str], severity: Severity, description: str
) -> None:
    row = _row(tmp_path, dict(files))

    assert (row.severity, row.description) == (severity, description)
