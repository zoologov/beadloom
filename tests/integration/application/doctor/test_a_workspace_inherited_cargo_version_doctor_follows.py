"""Doctor follows a Cargo version inherited from the workspace, and names one it did not (#496).

``beadloom-ihbb``. Measured on 2026-10-28 at ``195706d6``: over a ``Cargo.toml`` whose
``[package]`` declares ``version.workspace = true`` and whose ``[workspace.package]`` declares
``1.0.0``, with ``**Current version:** 1.0.0`` in CLAUDE.md, the version row read
``CLAUDE.md claims version 1.0.0; Beadloom could not read Cargo.toml (version is not a string)
— not verified.`` -- a file Beadloom had read, whose version it had not followed. The same row
stood over the inheritance with no workspace table, and the CLAUDE.md renderer wrote no
version line over either. Both consumers read the same answer of the version reader, so the
row and the line are asserted together here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.doctor import Check, Severity, _check_agent_instructions
from beadloom.onboarding.scanner.claude_md import render_auto_regions

if TYPE_CHECKING:
    from pathlib import Path

_PACKAGE = '[package]\nname = "app"\nversion.workspace = true\n'
_WORKSPACE = '[workspace]\nmembers = ["."]\n\n[workspace.package]\n'
_CLAIM = "CLAUDE.md claims version 1.0.0; "
_INHERITS = "Cargo.toml inherits its version from the workspace, "
_REGION = (
    "<!-- beadloom:auto-start project-info -->\n"
    "- **Current version:** 1.0.0\n"
    "<!-- beadloom:auto-end -->\n"
)


def _write(root: Path, files: dict[str, str]) -> None:
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")


def _row(root: Path) -> Check:
    (root / ".claude").mkdir(exist_ok=True)
    (root / ".claude" / "CLAUDE.md").write_text("- **Current version:** 1.0.0\n", encoding="utf-8")
    (row,) = [c for c in _check_agent_instructions(root) if c.name == "agent_instructions_version"]
    return row


def _version_lines(root: Path) -> list[str]:
    text, _changed = render_auto_regions(_REGION, root)
    return [line for line in text.splitlines() if "Current version" in line]


@pytest.mark.parametrize(
    ("workspace_version", "severity", "description", "line"),
    [
        pytest.param(
            '"1.0.0"',
            Severity.OK,
            "Version claim matches: 1.0.0",
            "- **Current version:** 1.0.0",
            id="matches",
        ),
        pytest.param(
            '"2.0.0"',
            Severity.WARNING,
            "Version drift: CLAUDE.md claims 1.0.0, this project declares 2.0.0",
            "- **Current version:** 2.0.0",
            id="drift",
        ),
    ],
)
def test_the_workspace_version_in_the_same_file_is_compared(
    tmp_path: Path, workspace_version: str, severity: Severity, description: str, line: str
) -> None:
    _write(tmp_path, {"Cargo.toml": f"{_WORKSPACE}version = {workspace_version}\n\n{_PACKAGE}"})

    row = _row(tmp_path)

    assert (row.severity, row.description) == (severity, description)
    assert _version_lines(tmp_path) == [line]


@pytest.mark.parametrize(
    ("files", "project", "clause"),
    [
        pytest.param(
            {"Cargo.toml": _PACKAGE},
            ".",
            "which Beadloom did not find (no [workspace.package] table in Cargo.toml, "
            "and Beadloom reads no Cargo.toml above the project root)",
            id="absent",
        ),
        pytest.param(
            {
                "Cargo.toml": '[workspace]\nmembers = ["app"]\n\n'
                '[workspace.package]\nversion = "1.0.0"\n',
                "app/Cargo.toml": _PACKAGE,
            },
            "app",
            "which Beadloom did not find (no [workspace.package] table in Cargo.toml, "
            "and Beadloom reads no Cargo.toml above the project root)",
            id="above-the-project-root",
        ),
        pytest.param(
            {"Cargo.toml": f'{_WORKSPACE}edition = "2021"\n\n{_PACKAGE}'},
            ".",
            "whose [workspace.package] table in Cargo.toml declares no version",
            id="no-version",
        ),
        pytest.param(
            {"Cargo.toml": f"{_WORKSPACE}version = 1\n\n{_PACKAGE}"},
            ".",
            "whose [workspace.package] version in Cargo.toml is not a string",
            id="not-a-string",
        ),
    ],
)
def test_an_inheritance_not_followed_is_named_not_a_file_not_read(
    tmp_path: Path, files: dict[str, str], project: str, clause: str
) -> None:
    _write(tmp_path, files)
    root = tmp_path / project

    row = _row(root)

    assert row.severity is Severity.INFO
    assert row.description == f"{_CLAIM}{_INHERITS}{clause} — not verified."
    assert _version_lines(root) == []


def test_a_file_not_read_ahead_is_the_one_the_row_names(tmp_path: Path) -> None:
    """The unread file may declare the version that wins, so the row names it first."""
    _write(tmp_path, {"package.json": '{"version": 1}\n', "Cargo.toml": _PACKAGE})

    row = _row(tmp_path)

    assert row.description == (
        f"{_CLAIM}Beadloom could not read package.json (version is not a string) — not verified."
    )


def test_a_package_version_that_is_a_number_keeps_its_row(tmp_path: Path) -> None:
    _write(tmp_path, {"Cargo.toml": f'{_WORKSPACE}version = "1.0.0"\n\n[package]\nversion = 1\n'})

    row = _row(tmp_path)

    assert row.description == (
        f"{_CLAIM}Beadloom could not read Cargo.toml (version is not a string) — not verified."
    )
    assert _version_lines(tmp_path) == []
