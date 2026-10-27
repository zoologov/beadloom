"""Doctor compares the claim with the attribute a setuptools ``attr`` names (#497).

``beadloom-acev``. Measured on 2026-10-27 on ``75b6d3cd``'s ``src``: over a ``pyproject.toml``
declaring ``dynamic = ["version"]`` with ``[tool.setuptools.dynamic]`` ``version = { attr =
"app.VERSION" }`` and ``src/app/__init__.py`` holding ``__version__ = "9.9.9"`` and ``VERSION =
"1.0.0"``, a claim of ``1.0.0`` read ``Version drift: CLAUDE.md claims 1.0.0, this project
declares 9.9.9`` and a claim of ``9.9.9`` read ``Version claim matches: 9.9.9`` — both against a
number the manifest never declared. The row now compares the claim with ``VERSION``, and a
module that does not assign it is named through #495's row.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.doctor import Check, Severity, _check_agent_instructions

if TYPE_CHECKING:
    from pathlib import Path

_MODULE = "src/app/__init__.py"
_BOTH = '__version__ = "9.9.9"\nVERSION = "1.0.0"\n'
_SETUPTOOLS = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.setuptools.dynamic]\nversion = { attr = "app.VERSION" }\n'
)
_HATCH = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
)


def _row(root: Path, files: dict[str, str], claim: str) -> Check:
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        f"- **Current version:** {claim}\n", encoding="utf-8"
    )
    (row,) = [c for c in _check_agent_instructions(root) if c.name == "agent_instructions_version"]
    return row


@pytest.mark.parametrize(
    ("claim", "expected"),
    [
        pytest.param("1.0.0", (Severity.OK, "Version claim matches: 1.0.0"), id="claim-1.0.0"),
        pytest.param(
            "9.9.9",
            (
                Severity.WARNING,
                "Version drift: CLAUDE.md claims 9.9.9, this project declares 1.0.0",
            ),
            id="claim-9.9.9",
        ),
    ],
)
def test_the_measured_module_is_compared_with_the_named_attribute(
    tmp_path: Path, claim: str, expected: tuple[Severity, str]
) -> None:
    row = _row(tmp_path, {"pyproject.toml": _SETUPTOOLS, _MODULE: _BOTH}, claim)

    assert (row.severity, row.description) == expected


def test_a_module_that_does_not_assign_the_named_attribute_is_named(tmp_path: Path) -> None:
    row = _row(
        tmp_path, {"pyproject.toml": _SETUPTOOLS, _MODULE: '__version__ = "9.9.9"\n'}, "1.0.0"
    )

    assert (row.severity, row.description) == (
        Severity.INFO,
        "CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did "
        "not follow (src/app/__init__.py assigns no VERSION) — not verified.",
    )


def test_a_hatch_path_compares_the_first_name_in_file_order(tmp_path: Path) -> None:
    """``__version__`` comes first in the module; hatch's default pattern reads it (#500)."""
    row = _row(tmp_path, {"pyproject.toml": _HATCH, _MODULE: _BOTH}, "9.9.9")

    assert (row.severity, row.description) == (Severity.OK, "Version claim matches: 9.9.9")
