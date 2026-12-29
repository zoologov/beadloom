"""Reproduce BDL-UX #555 through the public commands on an isolated project."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.onboarding.agentic_flow_setup import scaffold
from beadloom.services.cli import main
from beadloom.services.mcp_server import handle_task_init

if TYPE_CHECKING:
    from pathlib import Path

    from click.testing import Result

scenarios("../../../onboarding/config-check/malformed_flow.feature")

PRIVATE = "private-fixture-value"
FLOW = ".beadloom/flow.yml"
BROKEN = f"tools: [claude]\narchitecture: [{PRIVATE} }}\n".encode()


def _run(root: Path, *args: str) -> Result:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@given("an indexed project with private text beside a YAML syntax error")
def _broken(tmp_path: Path) -> None:
    (tmp_path / ".beadloom").mkdir()
    result = _run(tmp_path, "reindex", "--full")
    assert result.exit_code == 0, result.output
    (tmp_path / FLOW).write_bytes(BROKEN)


@given("the project has a Beadloom configuration file")
def _configured(tmp_path: Path) -> None:
    # Even an empty config makes the document readers resolve the workflow root.
    (tmp_path / ".beadloom/config.yml").write_text("{}\n", encoding="utf-8")


@when("the owner checks the configuration with and without repair", target_fixture="checks")
def _checks(tmp_path: Path) -> list[Result]:
    return [_run(tmp_path, "config-check"), _run(tmp_path, "config-check", "--fix")]


@then("both checks name the location without disclosing the line or changing the project")
def _safe_failure(tmp_path: Path, checks: list[Result]) -> None:
    for result in checks:
        assert result.exit_code == 1
        assert isinstance(result.exception, SystemExit)
        assert FLOW in result.stderr and "invalid YAML" in result.stderr
        assert "line 2, column" in result.stderr
        assert PRIVATE not in result.output
    assert (tmp_path / FLOW).read_bytes() == BROKEN
    assert not (tmp_path / ".beadloom/AGENTS.md").exists()


@then("the invalid declaration still prevents the old client writer")
def _no_old_writer(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="client_registration_retired"):
        scaffold(tmp_path, force=True)
    with pytest.raises(ValueError, match="outside_workflow"):
        handle_task_init(tmp_path, type_="task", key="ORD-17")
    assert not (tmp_path / ".claude").exists()


@when("the Gate checks the project", target_fixture="gate")
def _gate(tmp_path: Path) -> Result:
    return _run(tmp_path, "ci", "--format", "json")


@then("the Gate identifies the file and blocks without a checker crash")
def _finding(gate: Result, tmp_path: Path) -> None:
    assert gate.exit_code == 1
    assert PRIVATE not in gate.output
    report = json.loads(gate.stdout)
    assert not report["ok"] and not report["crashed"]
    steps = {step["name"]: step for step in report["steps"]}
    assert {"sync-check", "doc-spaces", "doctor"} <= steps.keys()
    config = steps["config-check"]
    assert config["status"] == "FAIL"
    (finding,) = [item for item in config["findings"] if item["severity"] == "error"]
    assert finding["rule"] == "config-drift"
    assert finding["locations"][0]["file"] == FLOW
    assert finding["locations"][0]["line"] == 2
    assert "invalid YAML" in finding["why"] and "line 2, column" in finding["why"]
    assert "beadloom config-check" in finding["remediation"]
    for fmt in ("rich", "github"):
        rendered = _run(tmp_path, "ci", "--format", fmt)
        assert rendered.exit_code == 1
        assert PRIVATE not in rendered.output
        assert finding["why"] in rendered.stdout
        assert f"{FLOW}: {FLOW}:" not in rendered.stdout
        if fmt == "github":
            assert f"::error file={FLOW},line=2::" in rendered.stdout
    assert (tmp_path / FLOW).read_bytes() == BROKEN


@then("correcting the YAML clears the configuration finding")
def _corrected(tmp_path: Path) -> None:
    (tmp_path / FLOW).write_text(
        "tools: [claude]\narchitecture: ddd\nstack: [python]\n", encoding="utf-8"
    )
    assert _run(tmp_path, "config-check").exit_code == 0
    result = _gate(tmp_path)
    assert result.exit_code == 0, result.output
    steps = {step["name"]: step for step in json.loads(result.stdout)["steps"]}
    assert steps["config-check"]["status"] == "PASS"
    assert steps["workflow"]["status"] == "SKIP"
