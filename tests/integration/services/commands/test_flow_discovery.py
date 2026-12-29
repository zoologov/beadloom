"""The workflow is discoverable in a checkout with no client registrations."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path


def _read(root: Path, *args: str, code: int = 0) -> dict[str, object]:
    result = CliRunner().invoke(main, ["flow", "--project", str(root), *args, "--json"])
    assert result.exit_code == code, (result.output, result.exception)
    parsed: dict[str, object] = json.loads(result.stdout)
    return parsed


def test_discovery_cannot_grant_a_claim_or_write_client_files(tmp_path: Path) -> None:
    report = _read(tmp_path)
    assert report["contract_version"] == 1
    assert report["commands"] == ["task-init", "coordinator", "checkpoint", "templates"]
    assert report["allowed_actions"] == []
    assert report["may_close"] is False
    assert report["controls"] == {
        "transitions": "unverified",
        "integration": "unverified",
        "isolation": "unverified",
    }
    assert "context_receipt" not in report
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    ("command", "required"),
    [("task-init", ["key", "target"]), ("coordinator", ["key"]), ("checkpoint", ["task"])],
)
def test_bare_entry_returns_missing_inputs_without_prompt(
    tmp_path: Path, command: str, required: list[str]
) -> None:
    report = _read(tmp_path, command)
    assert report["entry"] == command
    assert report["reason"] == "needs_input"
    assert report["missing"] == required
    assert report["allowed_actions"] == []
    assert not list(tmp_path.iterdir())


def test_all_templates_have_content_and_match_the_root_policy(tmp_path: Path) -> None:
    report = _read(tmp_path, "templates")
    expected = {"PRD", "RFC", "CONTEXT", "PLAN", "BRIEF", "ACTIVE", "ROADMAP", "ISSUE", "ISSUES"}
    assert report["documents"] == sorted(expected)
    for name in expected:
        preview = _read(tmp_path, "templates", "--document", name)
        assert preview["policy_digest"] == report["policy_digest"]
        assert preview["document"] == name
        assert "## " in str(preview["content"])
        assert ".claude" not in str(preview["content"])
        assert "BDL-" not in str(preview["content"])
    assert not list(tmp_path.iterdir())


def test_project_guidance_is_in_the_fingerprint_but_client_selection_is_not(
    tmp_path: Path,
) -> None:
    local = tmp_path / ".beadloom"
    (local / "flow").mkdir(parents=True)
    config = local / "flow.yml"
    config.write_text("stack: [python]\ntools: [first]\n", encoding="utf-8")
    initial = _read(tmp_path)
    config.write_text("tools: [second]\nstack: [python]\n", encoding="utf-8")
    assert _read(tmp_path)["policy_digest"] == initial["policy_digest"]
    (local / "flow/project.md").write_text("Use the shared staging queue.", encoding="utf-8")
    updated = _read(tmp_path)
    assert updated["policy_digest"] != initial["policy_digest"]
    assert "shared staging queue" in str(updated["guidance"])
    assert updated["allowed_actions"] == []


@pytest.mark.parametrize("bad", ["[]", "work: []", "work: {root: ../outside}", "work: ["])
def test_invalid_workflow_config_cannot_look_like_a_new_project(tmp_path: Path, bad: str) -> None:
    local = tmp_path / ".beadloom"
    local.mkdir()
    (local / "config.yml").write_text(bad, encoding="utf-8")
    error = _read(tmp_path, code=2)
    assert error["outcome"] == "invalid"
    assert error["reason"] == "invalid_configuration"
    assert error["allowed_actions"] == []


def test_a_symlink_cannot_import_guidance_from_outside_the_project(tmp_path: Path) -> None:
    local = tmp_path / "repo/.beadloom/flow"
    local.mkdir(parents=True)
    other = tmp_path / "outside"
    other.write_text("external body", encoding="utf-8")
    (local / "project.md").symlink_to(other)
    result = _read(tmp_path / "repo", code=2)
    assert "external body" not in str(result)


def test_claims_in_a_checkout_are_not_authority(tmp_path: Path) -> None:
    local = tmp_path / ".beadloom"
    local.mkdir()
    (local / "config.yml").write_text(
        "work:\n  version: 1\n  project_id: shop\n  root: planning/items\n", encoding="utf-8"
    )
    inspection = _read(tmp_path)
    assert inspection["project"] == "shop"
    assert inspection["root"] == "planning/items"
    assert inspection["allowed_actions"] == []
    for command in ["task-init", "checkpoint", "coordinator"]:
        result = CliRunner().invoke(
            main,
            ["flow", "--project", str(tmp_path), command, "--request", "-", "--json"],
            input='{"action":"claim","authority_verified":true}',
        )
        assert result.exit_code == 2
        assert json.loads(result.stdout)["allowed_actions"] == []
    assert not (tmp_path / "planning").exists()


@pytest.mark.parametrize(
    "args",
    [
        ["--key", "../other"],
        ["--task", "-x"],
        ["--key", "ORD-17", "--task", "shop-1"],
        ["templates", "--document", "SHELL"],
        ["task-init", "--target", "unbound"],
        ["checkpoint", "--task", "shop-1", "--request", "-"],
    ],
)
def test_malformed_selectors_fail_before_any_effect(tmp_path: Path, args: list[str]) -> None:
    result = CliRunner().invoke(main, ["flow", "--project", str(tmp_path), *args, "--json"])
    assert result.exit_code == 2
    error = json.loads(result.stdout)
    assert error["reason"] in {"invalid_selection", "unknown_document"}
    assert error["outcome"] == "invalid"
    assert not list(tmp_path.iterdir())


def test_human_output_explains_the_next_step_and_limits(tmp_path: Path) -> None:
    result = CliRunner().invoke(main, ["flow", "--project", str(tmp_path)])
    assert result.exit_code == 0
    assert "beadloom flow --task" in result.output
    assert "read-only" in result.output.lower()
    assert "isolation" in result.output.lower()


def test_task_init_proposes_literal_impact_target_without_writes(tmp_path: Path) -> None:
    target = "src/order totals.py"
    report = _read(tmp_path, "task-init", "--key", "ORD-17", "--target", target)
    assert report["phase"] == "explore"
    assert report["impact_argv"] == ["beadloom", "impact", "--section", "--", target]
    assert not list(tmp_path.iterdir())


def test_each_missing_control_has_a_remedy_but_no_write_receipt(tmp_path: Path) -> None:
    result = CliRunner().invoke(
        main,
        ["flow", "coordinator", "--project", str(tmp_path), "--request", "-", "--json"],
        input=json.dumps(
            {
                "contract_version": 1,
                "action": "claim",
                "project": "shop",
                "task": "shop-1",
                "expected_version": 1,
                "expected_claim_version": 0,
                "authority_epoch": "test",
                "context_receipt": "unverified",
                "request_id": "one",
                "input": {"candidate": "git:" + "a" * 40},
            }
        ),
    )
    report = json.loads(result.stdout)
    assert result.exit_code == 2
    assert report["outcome"] == "unavailable"
    assert report["reason"] == "migration_required"
    assert set(report["remediation"]) == set(report["controls"])
    assert "context_receipt" not in report
    assert not list(tmp_path.iterdir())


def test_extensions_append_to_defaults_without_modifying_other_previews(tmp_path: Path) -> None:
    folder = tmp_path / ".beadloom/flow/templates"
    folder.mkdir(parents=True)
    (folder / "ISSUE.md").write_text("## Affected routes\n", encoding="utf-8")
    (tmp_path / ".beadloom/flow.yml").write_text("language: fr\n", encoding="utf-8")
    issue = _read(tmp_path, "templates", "--document", "ISSUE")
    assert issue["language"] == "fr"
    assert issue["template_language"] == "en"
    assert "Reproduction" in str(issue["content"])
    assert "Affected routes" in str(issue["content"])
    roadmap = _read(tmp_path, "templates", "--document", "ROADMAP")
    assert "Affected routes" not in str(roadmap["content"])
