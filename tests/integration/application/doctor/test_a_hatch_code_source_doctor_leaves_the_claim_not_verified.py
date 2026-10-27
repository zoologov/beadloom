"""Doctor names a hatch version source Beadloom does not execute, never compares it (#502).

``beadloom-58j7``. Measured on 2026-10-27 on ``65c1230c``'s ``src`` over a ``pyproject.toml``
declaring ``dynamic = ["version"]`` with ``[tool.hatch.version]`` ``source = "code"`` and
``path = "src/app/__init__.py"``: over ``__version__ = "1.0.0"`` then ``__version__ = "2.0.0"``
a claim of ``1.0.0`` read ``Version claim matches: 1.0.0`` while hatchling 1.32.4 executes the
module and builds ``2.0.0``; under ``source = "vcs"`` with the same ``path`` and a module holding
``__version__ = "1.0.0"`` it read ``Version claim matches: 1.0.0`` while hatch-vcs builds the
tag's ``3.0.0``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.doctor import Check, Severity, _check_agent_instructions

if TYPE_CHECKING:
    from pathlib import Path

_MODULE = "src/app/__init__.py"
_HEAD = (
    '[build-system]\nrequires = ["hatchling"]\nbuild-backend = "hatchling.build"\n\n'
    '[project]\nname = "app"\ndynamic = ["version"]\n\n[tool.hatch.version]\n'
)
_PATH = 'path = "src/app/__init__.py"\n'
_NOT_FOLLOWED = (
    "CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not "
    "follow ({reason}) — not verified."
)
_CODE = (
    '[tool.hatch.version] sets source "code", which executes the module for its version, and '
    "Beadloom does not execute project code"
)


def _row(root: Path, table: str, module: str) -> Check:
    for name, data in {"pyproject.toml": _HEAD + table, _MODULE: module}.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text("- **Current version:** 1.0.0\n", encoding="utf-8")
    (row,) = [c for c in _check_agent_instructions(root) if c.name == "agent_instructions_version"]
    return row


@pytest.mark.parametrize(
    ("table", "module", "reason"),
    [
        pytest.param(
            'source = "code"\n' + _PATH,
            '__version__ = "1.0.0"\n__version__ = "2.0.0"\n',
            _CODE,
            id="code-two-assignments",
        ),
        pytest.param('source = "code"\n' + _PATH, '__version__ = "1.0.0"\n', _CODE, id="code-one"),
        pytest.param(
            'source = "vcs"\n' + _PATH,
            '__version__ = "1.0.0"\n',
            '[tool.hatch.version] sets source "vcs", and Beadloom follows only hatch\'s regex '
            "source",
            id="vcs-with-a-path",
        ),
        pytest.param(
            'source = ""\n' + _PATH,
            '__version__ = "1.0.0"\n',
            "[tool.hatch.version] sets an empty source, which hatch refuses",
            id="empty-source",
        ),
    ],
)
def test_a_source_beadloom_does_not_follow_leaves_the_claim_not_verified(
    tmp_path: Path, table: str, module: str, reason: str
) -> None:
    row = _row(tmp_path, table, module)

    assert (row.severity, row.description) == (
        Severity.INFO,
        _NOT_FOLLOWED.format(reason=reason),
    )


@pytest.mark.parametrize(
    "table",
    [pytest.param(_PATH, id="absent"), pytest.param('source = "regex"\n' + _PATH, id="regex")],
)
def test_hatchs_regex_source_keeps_comparing_the_version(tmp_path: Path, table: str) -> None:
    row = _row(tmp_path, table, 'VERSION = "1.0.0"\n__version__ = "9.9.9"\n')

    assert (row.severity, row.description) == (Severity.OK, "Version claim matches: 1.0.0")
