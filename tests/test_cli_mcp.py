"""Tests for `beadloom mcp-serve` and `beadloom setup-mcp` CLI commands."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path


class TestSetupMcpCommand:
    @pytest.mark.parametrize("options",[[],["--remove"],["--tool","cursor"],["--tool","windsurf"]])
    def test_old_configuration_invocations_are_inert(self,tmp_path:Path,options:list[str])->None:
        config=tmp_path/".mcp.json"
        config.write_bytes(b'{"mcpServers":{"owner":{}}}')
        output=CliRunner().invoke(main,["setup-mcp",*options,"--project",str(tmp_path)])
        assert output.exit_code==2
        assert config.read_bytes()==b'{"mcpServers":{"owner":{}}}'
        assert list(tmp_path.iterdir())==[config]


class TestMcpServeCommand:
    def test_workflow_discovery_needs_no_graph_database(self,tmp_path:Path)->None:
        from tests.support.work_protocol import catalog
        assert "work_inspect" in {t.name for t in catalog(tmp_path)}
        assert not list(tmp_path.iterdir())

    def test_mcp_serve_command_exists(self) -> None:
        """mcp-serve should be a registered command."""
        runner = CliRunner()
        result = runner.invoke(main, ["mcp-serve", "--help"])
        assert result.exit_code == 0
        assert "MCP" in result.output or "mcp" in result.output.lower()
