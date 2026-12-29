"""Exercise the readers used by config-check and the Gate on temporary projects."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from beadloom.application.work.policy import InvalidPolicyError, read_policy
from beadloom.infrastructure.mcp_tools import declared_work
from beadloom.onboarding.doc_templates import DEFAULT_DOC_CONFIG
from beadloom.onboarding.flow_config import (
    FlowReadError,
    load_flow_config_or_default,
    read_flow_yaml,
)
from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path


_WORK = "work: {version: 1, project_id: shop}\n"
_LEGACY = "tools: [claude]\narchitecture: ddd\nstack: python\n"


def test_only_absence_selects_the_document_defaults(tmp_path: Path) -> None:
    flow = tmp_path / ".beadloom/flow.yml"
    flow.parent.mkdir()
    assert load_flow_config_or_default(tmp_path, default=DEFAULT_DOC_CONFIG) is DEFAULT_DOC_CONFIG
    flow.symlink_to(tmp_path / "PRIVATE")
    with pytest.raises(FlowReadError, match="symbolic links"):
        load_flow_config_or_default(tmp_path, default=DEFAULT_DOC_CONFIG)


def test_unsearchable_link_target_does_not_crash_sync_or_gate(tmp_path: Path) -> None:
    root = tmp_path / "project"
    folder = root / ".beadloom"
    folder.mkdir(parents=True)
    (folder / "config.yml").write_text("{}\n", encoding="utf-8")
    (root / "docs").mkdir()
    (root / "docs/watch.md").write_text(
        "# Watch\n<!-- beadloom:watches=flow.yml -->\n", encoding="utf-8"
    )
    runner = CliRunner()
    project = ["--project", str(root)]
    indexed = runner.invoke(main, ["reindex", "--full", *project])
    assert indexed.exit_code == 0, indexed.output

    locked = tmp_path / "PRIVATE"
    locked.mkdir()
    target = locked / "settings"
    target.write_text("PRIVATE: [", encoding="utf-8")
    (folder / "flow.yml").symlink_to(target)
    locked.chmod(0o600)
    try:
        sync = runner.invoke(main, ["sync-check", "--json", *project])
        gate = runner.invoke(main, ["ci", "--format", "json", *project])
        assert sync.exit_code == 0, sync.exception
        assert gate.exit_code == 1 and isinstance(gate.exception, SystemExit)
        assert "PRIVATE" not in sync.output and "PRIVATE" not in gate.output
        report = json.loads(gate.stdout)
        assert not report["ok"] and not report["crashed"]
        steps = {step["name"]: step for step in report["steps"]}
        assert steps["sync-check"]["status"] == "PASS"
        assert steps["config-check"]["status"] == "FAIL"
        assert "symbolic links" in steps["config-check"]["findings"][0]["why"]
        with pytest.raises(FlowReadError, match="symbolic links"):
            load_flow_config_or_default(root, default=DEFAULT_DOC_CONFIG)
    finally:
        locked.chmod(0o700)


@pytest.mark.parametrize(
    ("config", "flow", "reason"),
    [
        ("{}", "tools: !!bool private-fixture", "invalid YAML"),
        ("{}", "tools: !!timestamp private-fixture", "invalid YAML"),
        ("{}", "tools: !!int ''", "invalid YAML"),
        ("{}", "tools: !!float ''", "invalid YAML"),
        ("{}", "tools: !!timestamp {=: PRIVATE}", "invalid YAML"),
        pytest.param("{}", "tools: " + "1:" * 175 + "1.0", "invalid YAML", id="overflow"),
        pytest.param(
            "{}",
            "tools: [unknown]\narchitecture: ddd\nstack: python\n#" + "a" * 1_048_576,
            "1 MiB",
            id="oversized",
        ),
        ("{}", "- " + _WORK, "top-level"),
        ("{}", "1: true", "top-level"),
        ("{}", _WORK + _LEGACY, "tools"),
        (_WORK, _LEGACY, "tools"),
    ],
)
def test_invalid_flow_blocks_the_gate(
    tmp_path: Path, config: str, flow: str, reason: str
) -> None:
    runner = CliRunner()
    project = ["--project", str(tmp_path)]
    (tmp_path / ".beadloom").mkdir()
    indexed = runner.invoke(main, ["reindex", "--full", *project])
    assert indexed.exit_code == 0, indexed.output
    (tmp_path / ".beadloom/config.yml").write_text(config, encoding="utf-8")
    (tmp_path / ".beadloom/flow.yml").write_text(flow, encoding="utf-8")

    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    for options in ([], ["--fix"]):
        check = runner.invoke(main, ["config-check", *options, *project])
        assert check.exit_code == 1 and isinstance(check.exception, SystemExit)
        assert ".beadloom/flow.yml" in check.stderr and reason in check.stderr
        assert "private-fixture" not in check.output and "PRIVATE" not in check.output
        assert before == {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}

    assert declared_work(tmp_path)
    with pytest.raises(InvalidPolicyError) as policy_error:
        read_policy(tmp_path)
    assert "private" not in str(policy_error.value).lower()
    with pytest.raises(FlowReadError, match=reason):
        read_flow_yaml(tmp_path)

    gate = runner.invoke(main, ["ci", "--format", "json", *project])
    assert gate.exit_code == 1 and isinstance(gate.exception, SystemExit)
    assert "private-fixture" not in gate.output and "PRIVATE" not in gate.output
    report = json.loads(gate.stdout)
    assert not report["ok"]
    # A declared binding still requires a provider even with an invalid flow.
    assert report["crashed"] == (["workflow"] if reason == "tools" else [])
    step = next(step for step in report["steps"] if step["name"] == "config-check")
    assert step["status"] == "FAIL"
    (finding,) = step["findings"]
    assert finding["rule"] == "config-drift" and finding["severity"] == "error"
    assert finding["locations"][0]["file"] == ".beadloom/flow.yml"
    assert reason in finding["why"]


@pytest.mark.parametrize(
    ("config", "flow"),
    [
        ("{}", "work: []\n"),
        (_WORK, _WORK),
        ("work: {version: 1, project_id: shop, root: ../outside}\n", ""),
        ("- " + _WORK, ""),
    ],
)
def test_protected_state_does_not_authorise_repair(
    tmp_path: Path, config: str, flow: str
) -> None:
    folder = tmp_path / ".beadloom"
    folder.mkdir()
    (folder / "config.yml").write_text(config, encoding="utf-8")
    if flow:
        (folder / "flow.yml").write_text(flow, encoding="utf-8")
    assert declared_work(tmp_path)
    for options in ([], ["--fix"]):
        result = CliRunner().invoke(main, ["config-check", *options, "--project", str(tmp_path)])
        assert result.exit_code == 1 and isinstance(result.exception, SystemExit)
        assert "workflow" in result.stderr.lower()
        assert "outside" not in result.output
        assert not (folder / "AGENTS.md").exists()
        assert not (folder / "beadloom.db").exists()


@pytest.mark.parametrize(
    ("config", "flow"),
    [
        ("", ""),
        ("", "work: {version: 1, project_id: shop}\n"),
        ("", _WORK + "mutation: {targets: []}\nguards: {}\n"),
        (_WORK, ""),
        ("work: {version: 1, project_id: shop}\n", "mutation: {targets: []}\n"),
        ("", "architecture: ddd\nstack: python\nmutation: {targets: []}\n"),
        ("", "tools: [claude]\narchitecture: ddd\nstack: python\nguards: {}\n"),
        pytest.param("", (_LEGACY + "#").ljust(1_048_576, "a"), id="size-limit"),
    ],
)
def test_repair_creates_guidance(tmp_path: Path, config: str, flow: str) -> None:
    folder = tmp_path / ".beadloom"
    folder.mkdir()
    if config:
        (folder / "config.yml").write_text(config, encoding="utf-8")
    if flow:
        (folder / "flow.yml").write_text(flow, encoding="utf-8")

    repaired = CliRunner().invoke(main, ["config-check", "--fix", "--project", str(tmp_path)])
    assert repaired.exit_code == 0, repaired.output
    assert (folder / "AGENTS.md").is_file()
    assert not (tmp_path / ".claude").exists()


@pytest.mark.parametrize("binding", ["config", "flow"])
def test_bound_document_defaults_keep_both_section_checks(tmp_path: Path, binding: str) -> None:
    from beadloom.application.doc_shape import document_section_requirements, section_requirements
    from beadloom.onboarding.doc_generator import generate_skeletons

    folder = tmp_path / ".beadloom"
    folder.mkdir()
    expected = (section_requirements(tmp_path), document_section_requirements(tmp_path))
    assert all(expected)
    (folder / "flow.yml").write_text("mutation: {targets: []}\n", encoding="utf-8")
    (folder / f"{binding}.yml").write_text(_WORK, encoding="utf-8")
    result = CliRunner().invoke(main, ["config-check", "--fix", "--project", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert generate_skeletons(tmp_path)["files_created"]
    assert (section_requirements(tmp_path), document_section_requirements(tmp_path)) == expected


@pytest.mark.parametrize("bad", ["architecture: []", "stack: null", "stack: unknown"])
def test_bound_document_invalid_settings_block_before_repair(tmp_path: Path, bad: str) -> None:
    folder = tmp_path / ".beadloom"
    folder.mkdir()
    (folder / "flow.yml").write_text(_WORK + bad, encoding="utf-8")
    for args in (["--fix"], []):
        result = CliRunner().invoke(main, ["config-check", *args, "--project", str(tmp_path)])
        assert result.exit_code == 1 and bad.partition(":")[0] in result.output
        assert not (folder / "AGENTS.md").exists()
        assert not (folder / "beadloom.db").exists()
