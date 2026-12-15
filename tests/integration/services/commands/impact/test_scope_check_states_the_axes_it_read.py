"""BDL-083 S4, BDL-UX #316 (``beadloom-zuby``): ``beadloom scope-check`` names the axes it read.

Through the CLI, over a work item on disk whose ``## Axes`` section reads as zero rows: every
rendering states "0 axes read" and judges no path, and the JSON carries the population of the
approval beside the population of the paths.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support.axes_subsections import axes_without_rows

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / ".claude" / "development" / "docs" / "features" / "KEY-1"
    folder.mkdir(parents=True)
    (folder / "RFC.md").write_text(axes_without_rows(), encoding="utf-8")
    return tmp_path


def _run(project: Path, *flags: str) -> tuple[int, str]:
    result = CliRunner().invoke(
        main,
        ["scope-check", "--branch", "features/KEY-1", "--project", str(project), *flags],
    )
    return result.exit_code, result.stdout


def test_the_line_states_0_axes_read_and_exits_0(project: Path) -> None:
    code, out = _run(project)
    assert code == 0
    assert out.startswith("Declared axes: NOT CHECKED — 0 axes read: ")


def test_the_porcelain_verdict_states_it_too(project: Path) -> None:
    _, out = _run(project, "--porcelain")
    assert out.splitlines() == [out.splitlines()[0]]
    assert "0 axes read" in out.splitlines()[0]


def test_the_json_carries_the_population_of_the_approval(project: Path) -> None:
    _, out = _run(project, "--json")
    payload = json.loads(out)
    assert payload["checked"] is False
    assert payload["reason"].startswith("0 axes read: ")
    assert payload["axes_read"] == {"tables": 0, "rows": 0, "approved": 0}
