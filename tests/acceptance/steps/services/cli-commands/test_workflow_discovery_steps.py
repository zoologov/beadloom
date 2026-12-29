"""Acceptance test for the public entry points from a clean directory."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../services/cli-commands/workflow_discovery.feature")


@given("a project with no editor or tracker configuration", target_fixture="project_root")
def _project(tmp_path: Path) -> Path:
    return tmp_path


@when(
    "I inspect the workflow and its four entries without selecting a task",
    target_fixture="reports",
)
def _inspect(project_root: Path) -> dict[str, dict[str, object]]:
    reports = {}
    for entry in ("", "task-init", "coordinator", "checkpoint", "templates"):
        args = ["flow", "--project", str(project_root), "--json"]
        if entry:
            args.append(entry)
        result = CliRunner().invoke(main, args)
        assert result.exit_code == 0, result.output
        reports[entry] = json.loads(result.stdout)
    return reports


@then("each entry reports the same project policy and grants no write permission")
def _policy(reports: dict[str, dict[str, object]]) -> None:
    for report in reports.values():
        assert report["policy_digest"] == reports[""]["policy_digest"]
        assert report["allowed_actions"] == []
        assert not report["may_close"]


@then("the CLI names missing inputs and offers the project record templates")
def _results(reports: dict[str, dict[str, object]]) -> None:
    for entry in ("task-init", "coordinator", "checkpoint"):
        assert reports[entry]["reason"] == "needs_input"
        assert reports[entry]["missing"]
    documents = reports["templates"]["documents"]
    assert isinstance(documents, list)
    assert {"ROADMAP", "ISSUE", "ISSUES"} <= set(documents)


@then("the project directory remains empty")
def _unchanged(project_root: Path) -> None:
    assert not list(project_root.iterdir())
