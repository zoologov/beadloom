"""Doctor compares the claim with the module setuptools reads for an ``attr`` (#501).

``beadloom-ycv8``. Measured on 2026-10-28 at ``5d55efbc``: over ``attr = "VERSION"`` and a root
``__init__.py`` holding ``VERSION = "1.0.0"`` the version row read ``CLAUDE.md claims version
1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (neither
src/VERSION/__init__.py nor VERSION/__init__.py exists) — not verified.``, and over
``attr = "app.about.VERSION"`` and an existing ``app/about.py`` the reason named
``src/app/about/__init__.py`` and ``app/about/__init__.py``. Setuptools 84.2.1 reads the root
``__init__.py`` and ``app/about.py``, and builds ``1.0.0`` from each. Where ``app.py`` holds
``VERSION = "2.0.0"`` beside ``app/__init__.py`` holding ``1.0.0`` setuptools builds ``2.0.0``,
and the row read ``Version claim matches: 1.0.0``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.doctor import Check, Severity, _check_agent_instructions

if TYPE_CHECKING:
    from pathlib import Path

_NOT_FOLLOWED = (
    "CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did "
    "not follow ({reason}) — not verified."
)


def _pyproject(attr: str) -> str:
    return (
        '[project]\nname = "app"\ndynamic = ["version"]\n\n'
        f'[tool.setuptools.dynamic]\nversion = {{ attr = "{attr}" }}\n'
    )


def _row(root: Path, attr: str, files: dict[str, str]) -> Check:
    for name, data in {"pyproject.toml": _pyproject(attr), **files}.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text("- **Current version:** 1.0.0\n", encoding="utf-8")
    (row,) = [c for c in _check_agent_instructions(root) if c.name == "agent_instructions_version"]
    return row


@pytest.mark.parametrize(
    ("attr", "files"),
    [
        pytest.param("VERSION", {"__init__.py": 'VERSION = "1.0.0"\n'}, id="bare1"),
        pytest.param(
            "app.about.VERSION",
            {"app/__init__.py": "", "app/about.py": 'VERSION = "1.0.0"\n'},
            id="about1",
        ),
    ],
)
def test_the_measured_fixtures_match_the_claim(
    tmp_path: Path, attr: str, files: dict[str, str]
) -> None:
    row = _row(tmp_path, attr, files)

    assert (row.severity, row.description) == (Severity.OK, "Version claim matches: 1.0.0")


def test_the_module_file_before_the_package_is_compared(tmp_path: Path) -> None:
    files = {"app.py": 'VERSION = "2.0.0"\n', "app/__init__.py": 'VERSION = "1.0.0"\n'}

    row = _row(tmp_path, "app.VERSION", files)

    assert (row.severity, row.description) == (
        Severity.WARNING,
        "Version drift: CLAUDE.md claims 1.0.0, this project declares 2.0.0",
    )


@pytest.mark.parametrize(
    ("attr", "files", "reason"),
    [
        pytest.param(
            "VERSION", {}, "neither __init__.py nor __init__/__init__.py exists", id="bare"
        ),
        pytest.param(
            "app.about.VERSION",
            {"app/__init__.py": ""},
            "neither app/about.py nor app/about/__init__.py exists",
            id="about",
        ),
        pytest.param(
            "app.VERSION",
            {"src/other.py": "X = 1\n", "app/__init__.py": 'VERSION = "1.0.0"\n'},
            "neither src/app.py nor src/app/__init__.py exists",
            id="the-root-module-beside-a-src-directory",
        ),
    ],
)
def test_an_absent_module_is_named_by_the_files_setuptools_reads(
    tmp_path: Path, attr: str, files: dict[str, str], reason: str
) -> None:
    row = _row(tmp_path, attr, files)

    assert (row.severity, row.description) == (
        Severity.INFO,
        _NOT_FOLLOWED.format(reason=reason),
    )
