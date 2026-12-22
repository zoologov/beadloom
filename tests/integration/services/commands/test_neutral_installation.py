"""The runtime exposes one workflow inventory, without the offline kit."""

from __future__ import annotations

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support.work_protocol import catalog, mcp


@pytest.mark.parametrize("command", ["setup-mcp", "setup-rules", "setup-agentic-flow"])
def test_client_registration_is_not_a_command(tmp_path, command):
    assert command not in main.commands
    result = CliRunner().invoke(main, [command, "--project", str(tmp_path)])
    assert result.exit_code == 2
    assert not list(tmp_path.iterdir())


def test_fresh_setup_is_neutral_even_if_an_editor_directory_exists(tmp_path):
    (tmp_path / ".cursor").mkdir()
    (tmp_path / "app.py").write_text("def hello(): return 1\n", encoding="utf-8")
    result = CliRunner().invoke(main, ["init", "--bootstrap", "--yes", "--project", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert not (tmp_path / ".mcp.json").exists()
    assert not (tmp_path / ".claude").exists()
    assert not list((tmp_path / ".cursor").iterdir())
    assert not (tmp_path / ".cursorrules").exists()
    assert "work_inspect" in (tmp_path / ".beadloom/AGENTS.md").read_text(encoding="utf-8")


def test_unconverted_project_cannot_reach_the_old_process(tmp_path):
    names = {t.name for t in catalog(tmp_path)}
    assert {"work_apply", "work_inspect", "get_context"} <= names
    assert names.isdisjoint({"checkpoint", "task_init", "bead_context", "complete_bead"})
    assert (
        mcp(tmp_path, {"key": "ABC-1", "type": "task"}, name="task_init")["outcome"] == "refused"
    )
    assert not list(tmp_path.iterdir())


def test_config_repair_and_active_sync_cannot_restore_writer_paths(tmp_path):
    from beadloom.onboarding.config_sync import apply_config_fixes, refresh_agentic_flow_files

    folder = tmp_path / ".beadloom"
    folder.mkdir()
    (folder / "config.yml").write_text("work: {version: 1, project_id: shop}\n", encoding="utf-8")
    (folder / "flow.yml").write_text("architecture: [ddd]\nstack: [python]\n", encoding="utf-8")
    (tmp_path / ".cursor").mkdir()
    manual = tmp_path / ".cursor/notes"
    manual.write_text("owner", encoding="utf-8")
    apply_config_fixes(tmp_path)
    assert not refresh_agentic_flow_files(tmp_path)
    assert manual.read_text(encoding="utf-8") == "owner"
    assert not (tmp_path / ".claude").exists()
    assert not (tmp_path / ".cursorrules").exists()
    assert set((tmp_path / ".cursor").iterdir()) == {manual}
    result = CliRunner().invoke(main, ["active-sync", "--stage", "--project", str(tmp_path)])
    assert result.exit_code != 0 and "workflow" in result.output.lower()


def test_previous_python_helpers_cannot_reinstall_a_client_after_conversion(tmp_path):
    from migration.storage import tree

    from beadloom.onboarding.agentic_flow_setup import scaffold
    from beadloom.onboarding.composed_core import refresh_core_regions
    from beadloom.onboarding.flow_config import FlowConfig
    from beadloom.onboarding.guard_hooks import scaffold_guard_hooks
    from beadloom.onboarding.role_adapters import generate_adapters
    from beadloom.onboarding.scanner import setup_mcp_auto, setup_rules_auto
    from beadloom.services.mcp_server import handle_task_init

    (tmp_path / ".beadloom").mkdir()
    (tmp_path / ".beadloom/config.yml").write_text(
        "work: {version: 1, project_id: shop}\n", encoding="utf-8"
    )
    (tmp_path / ".cursor").mkdir()
    before = tree(tmp_path.resolve())
    assert setup_mcp_auto(tmp_path) is None
    assert not setup_rules_auto(tmp_path) and not refresh_core_regions(tmp_path)
    assert scaffold_guard_hooks(tmp_path, guard_names=("working-branch",)).script is None
    with pytest.raises(ValueError):
        scaffold(tmp_path, force=True)
    with pytest.raises(ValueError):
        generate_adapters(FlowConfig(("claude",), "ddd", ("python",)), tmp_path)
    with pytest.raises(ValueError):
        handle_task_init(tmp_path, type_="feature", key="ORD-17")
    assert tree(tmp_path.resolve()) == before


def test_force_bootstrap_cannot_reset_an_existing_binding(tmp_path):
    from migration.storage import tree

    (tmp_path / ".beadloom").mkdir()
    (tmp_path / ".beadloom/config.yml").write_text(
        "work: {version: 1, project_id: shop}\n", encoding="utf-8"
    )
    (tmp_path / "app.py").write_text("x=1", encoding="utf-8")
    before = tree(tmp_path.resolve())
    result = CliRunner().invoke(
        main, ["init", "--bootstrap", "--yes", "--force", "--project", str(tmp_path)]
    )
    assert result.exit_code != 0 and "workflow" in result.output.lower()
    assert tree(tmp_path.resolve()) == before


def test_a_generated_heading_is_not_proof_of_ownership(tmp_path):
    from beadloom.onboarding.config_sync import apply_config_fixes
    from beadloom.onboarding.scanner.agents_md import generate_agents_md

    (tmp_path / ".beadloom").mkdir()
    (tmp_path / ".beadloom/config.yml").write_text(
        "work: {version: 1, project_id: shop}\n", encoding="utf-8"
    )
    guide = generate_agents_md(tmp_path)
    altered = guide.read_bytes() + b"\nUnclassified human decision.\n"
    guide.write_bytes(altered)
    result = apply_config_fixes(tmp_path)
    assert guide.read_bytes() == altered
    assert ".beadloom/AGENTS.md" in {entry.file for entry in result.declined}


def test_active_sync_help_only_offers_read_only_checks():
    result = CliRunner().invoke(main, ["active-sync", "--help"])
    assert result.exit_code == 0
    assert "--check" in result.output and "required" in result.output.lower()
    assert "--stage" not in result.output and "--no-export" not in result.output
