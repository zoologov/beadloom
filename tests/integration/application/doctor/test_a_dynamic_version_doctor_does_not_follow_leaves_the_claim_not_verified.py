"""A dynamic version doctor does not follow leaves the version claim not verified (#495).

``beadloom-eeje``. Measured on 2026-10-27 at ``38d1abcf`` (its ``src`` identical to
``177ef466``): over a ``pyproject.toml`` declaring ``dynamic = ["version"]`` with a
``[tool.hatch.version] path`` naming a file that does not exist, and over the same with the
module holding ``__version__ = 1``, the version row read ``CLAUDE.md claims version 1.0.0; this
project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`` — a
sentence stating that the project declares no version, over a manifest that declares one
dynamically. Beside a ``package.json`` declaring ``2.0.0`` the row read ``Version drift: CLAUDE.md
claims 1.0.0, this project declares 2.0.0``. The row now names the declaration and why it was not
followed; the two rows of #479 are unchanged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.doctor import Check, Severity, _check_agent_instructions

if TYPE_CHECKING:
    from pathlib import Path

_HATCH = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
)
_DECLARES_NONE = (
    "CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, "
    "package.json or Cargo.toml — not verified."
)
_NOT_FOLLOWED = (
    "CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not "
    "follow ({reason}) — not verified."
)


def _row(root: Path, files: dict[str, str | bytes]) -> Check:
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text("- **Current version:** 1.0.0\n", encoding="utf-8")
    (row,) = [c for c in _check_agent_instructions(root) if c.name == "agent_instructions_version"]
    return row


@pytest.mark.parametrize(
    ("files", "reason"),
    [
        pytest.param({}, "src/app/__init__.py does not exist", id="hatch-file-absent"),
        pytest.param(
            {"src/app/__init__.py": "__version__ = 1\n"},
            "__version__ in src/app/__init__.py is not a string literal",
            id="hatch-version-1",
        ),
        pytest.param(
            {"src/app/__init__.py": "X = 1\n"},
            "src/app/__init__.py assigns no __version__",
            id="hatch-no-dunder-line",
        ),
    ],
)
def test_the_measured_hatch_fixtures_name_the_declaration(
    tmp_path: Path, files: dict[str, str], reason: str
) -> None:
    row = _row(tmp_path, {"pyproject.toml": _HATCH, **files})

    assert (row.severity, row.description) == (
        Severity.INFO,
        _NOT_FOLLOWED.format(reason=reason),
    )


def test_a_backend_with_no_table_beadloom_follows_is_named(tmp_path: Path) -> None:
    pyproject = (
        '[build-system]\nbuild-backend = "flit_core.buildapi"\n\n'
        '[project]\nname = "app"\ndynamic = ["version"]\n'
    )

    row = _row(tmp_path, {"pyproject.toml": pyproject})

    assert row.description == _NOT_FOLLOWED.format(
        reason="build backend flit_core.buildapi, and Beadloom follows only a "
        "[tool.hatch.version] path or a [tool.setuptools.dynamic] attr"
    )


def test_a_dynamic_version_not_followed_ahead_of_package_json_is_no_drift(
    tmp_path: Path,
) -> None:
    """pyproject.toml comes first in the reading order and declares the version."""
    row = _row(tmp_path, {"pyproject.toml": _HATCH, "package.json": '{"version": "2.0.0"}\n'})

    assert (row.severity, row.description) == (
        Severity.INFO,
        _NOT_FOLLOWED.format(reason="src/app/__init__.py does not exist"),
    )


def test_a_computed_dunder_version_is_no_drift(tmp_path: Path) -> None:
    """Before, ``version("app")`` read as the version ``app`` and the row was a drift."""
    module = 'from importlib.metadata import version\n__version__ = version("app")\n'

    row = _row(tmp_path, {"pyproject.toml": _HATCH, "src/app/__init__.py": module})

    assert (row.severity, row.description) == (
        Severity.INFO,
        _NOT_FOLLOWED.format(reason="__version__ in src/app/__init__.py is not a string literal"),
    )


@pytest.mark.parametrize(
    ("files", "severity", "description"),
    [
        pytest.param(
            {"src/app/__init__.py": '__version__ = "1.0.0"\n'},
            Severity.OK,
            "Version claim matches: 1.0.0",
            id="hatch-matches",
        ),
        pytest.param(
            {"src/app/__init__.py": '__version__: str = "1.0.0"\n'},
            Severity.OK,
            "Version claim matches: 1.0.0",
            id="hatch-annotated-matches",
        ),
        pytest.param(
            {"src/app/__init__.py": '__version__ = "2.0.0"\n'},
            Severity.WARNING,
            "Version drift: CLAUDE.md claims 1.0.0, this project declares 2.0.0",
            id="hatch-drift",
        ),
        pytest.param(
            {"src/app/__init__.py": b'__version__ = "1.0.0"\n# caf\xe9\n'},
            Severity.INFO,
            "CLAUDE.md claims version 1.0.0; Beadloom could not read src/app/__init__.py "
            "(not UTF-8 text) — not verified.",
            id="hatch-module-not-utf-8",
        ),
    ],
)
def test_a_followed_or_unread_module_keeps_its_row(
    tmp_path: Path, files: dict[str, str | bytes], severity: Severity, description: str
) -> None:
    row = _row(tmp_path, {"pyproject.toml": _HATCH, **files})

    assert (row.severity, row.description) == (severity, description)


@pytest.mark.parametrize(
    "pyproject",
    [
        pytest.param('[project]\nname = "app"\n', id="no-version"),
        pytest.param(_HATCH.replace('dynamic = ["version"]\n', ""), id="hatch-without-dynamic"),
    ],
)
def test_a_manifest_declaring_no_version_keeps_the_declares_none_row(
    tmp_path: Path, pyproject: str
) -> None:
    row = _row(tmp_path, {"pyproject.toml": pyproject})

    assert (row.severity, row.description) == (Severity.INFO, _DECLARES_NONE)
