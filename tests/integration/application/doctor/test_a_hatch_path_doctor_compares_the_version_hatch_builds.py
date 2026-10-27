"""Doctor compares the claim with the version hatch's default pattern reads (#500).

``beadloom-9uia``. Measured on 2026-10-27 on ``fe5868d4``'s ``src`` over a ``pyproject.toml``
declaring ``dynamic = ["version"]`` with ``[tool.hatch.version]`` ``path =
"src/app/__init__.py"``: over ``VERSION = "1.0.0"`` then ``__version__ = "9.9.9"`` a claim of
``1.0.0`` read ``Version drift: CLAUDE.md claims 1.0.0, this project declares 9.9.9`` while
hatchling 1.32.4 builds ``1.0.0``; over ``__version__ = "v1.0.0"`` it read ``Version drift:
CLAUDE.md claims 1.0.0, this project declares v1.0.0`` while hatch builds ``1.0.0``; over
``__version__: str = "1.0.0"`` it read ``Version claim matches: 1.0.0`` for a module hatch's
default pattern matches nowhere, so the build fails.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.doctor import Check, Severity, _check_agent_instructions

if TYPE_CHECKING:
    from pathlib import Path

_MODULE = "src/app/__init__.py"
_HATCH = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
)
_NOT_FOLLOWED = (
    "CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not "
    "follow ({reason}) — not verified."
)


def _row(root: Path, module: str, claim: str, pyproject: str = _HATCH) -> Check:
    for name, data in {"pyproject.toml": pyproject, _MODULE: module}.items():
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
    ("module", "claim", "severity", "description"),
    [
        pytest.param(
            'VERSION = "1.0.0"\n__version__ = "9.9.9"\n',
            "1.0.0",
            Severity.OK,
            "Version claim matches: 1.0.0",
            id="F1-claim-1.0.0",
        ),
        pytest.param(
            'VERSION = "1.0.0"\n__version__ = "9.9.9"\n',
            "9.9.9",
            Severity.WARNING,
            "Version drift: CLAUDE.md claims 9.9.9, this project declares 1.0.0",
            id="F1-claim-9.9.9",
        ),
        pytest.param(
            '__version__ = "v1.0.0"\n',
            "1.0.0",
            Severity.OK,
            "Version claim matches: 1.0.0",
            id="F2-v-prefix",
        ),
        pytest.param(
            '__version__: str = "1.0.0"\n',
            "1.0.0",
            Severity.INFO,
            _NOT_FOLLOWED.format(
                reason="no line of src/app/__init__.py matches hatch's default version pattern"
            ),
            id="F3-annotated",
        ),
        pytest.param(
            '    __version__ = "1.0.0"\n',
            "1.0.0",
            Severity.INFO,
            _NOT_FOLLOWED.format(
                reason="no line of src/app/__init__.py matches hatch's default version pattern"
            ),
            id="F3-indented",
        ),
    ],
)
def test_the_measured_modules_compare_the_version_hatch_builds(
    tmp_path: Path, module: str, claim: str, severity: Severity, description: str
) -> None:
    row = _row(tmp_path, module, claim)

    assert (row.severity, row.description) == (severity, description)


def test_a_pattern_of_its_own_is_named(tmp_path: Path) -> None:
    pyproject = _HATCH + 'pattern = \'^VER = "(?P<version>[^"]+)"\'\n'
    row = _row(tmp_path, 'VER = "1.0.0"\n__version__ = "9.9.9"\n', "1.0.0", pyproject)

    assert (row.severity, row.description) == (
        Severity.INFO,
        _NOT_FOLLOWED.format(
            reason="[tool.hatch.version] sets its own pattern, and Beadloom reads a hatch path "
            "only by hatch's default pattern"
        ),
    )


def test_a_single_unannotated_dunder_version_keeps_its_row(tmp_path: Path) -> None:
    row = _row(tmp_path, '__version__ = "1.0.0"\n', "1.0.0")

    assert (row.severity, row.description) == (Severity.OK, "Version claim matches: 1.0.0")
