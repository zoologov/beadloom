"""An installed command on PATH can no longer trigger client registration."""

from __future__ import annotations

import stat
from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path


def _path_with_beadloom(tmp_path: Path) -> Path:
    bin_dir = tmp_path / "somebody" / "bin"
    bin_dir.mkdir(parents=True)
    binary = bin_dir / "beadloom"
    binary.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    binary.chmod(binary.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return bin_dir


def _path_without_beadloom(tmp_path: Path) -> Path:
    bin_dir = tmp_path / "empty-bin"
    bin_dir.mkdir()
    return bin_dir


@pytest.mark.parametrize("tool", ["claude-code", "cursor"])
@pytest.mark.parametrize("installed", [True, False])
def test_registration_cannot_write_host_specific_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, tool: str, installed: bool
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    folder = _path_with_beadloom(tmp_path) if installed else _path_without_beadloom(tmp_path)
    monkeypatch.setenv("PATH", str(folder))
    result = CliRunner().invoke(main, ["setup-mcp", "--tool", tool, "--project", str(project)])
    assert result.exit_code == 2
    assert "No such command" in result.output
    assert not list(project.iterdir())
