"""Exercise the configuration findings from the actual CLI on a disposable project."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/ci-gate/configuration_remediation.feature")


def _gate(root: Path, expected: int) -> dict[str, Any]:
    result = CliRunner().invoke(main, ["ci", "--project", str(root), "--format", "json"])
    assert result.exit_code == expected, result.output
    report = json.loads(result.stdout)
    return {step["name"]: step for step in report["steps"]}


@given("a legacy flow file with no architecture")
def _legacy(tmp_path: Path) -> None:
    config = tmp_path / ".beadloom"
    config.mkdir()
    (config / "flow.yml").write_text("tools: [claude]\n", encoding="utf-8")


@given("a declared workflow with a remaining client manifest")
def _interrupted(tmp_path: Path) -> None:
    config = tmp_path / ".beadloom"
    config.mkdir()
    (config / "config.yml").write_text("work: {version: 1, project_id: shop}\n", encoding="utf-8")
    (config / "flow-manifest.json").write_bytes(b"{}\n")


@when("the Gate reports the configuration error", target_fixture="finding")
def _blocked(tmp_path: Path) -> dict[str, Any]:
    step = _gate(tmp_path, 1)["config-check"]
    assert step["status"] == "FAIL"
    (error,) = [item for item in step["findings"] if item["severity"] == "error"]
    assert error["rule"] == "config-drift"
    assert "setup-rules" not in error["remediation"]
    assert "--fix" not in error["remediation"]
    return error


@then("the finding calls for a manual correction and a read-only recheck")
def _manual(tmp_path: Path, finding: dict[str, Any]) -> None:
    assert finding["locations"] == [{"file": ".beadloom/flow.yml"}]
    assert "architecture" in finding["why"]
    assert "manually" in finding["remediation"]
    assert "beadloom config-check" in finding["remediation"]
    for fmt in ("rich", "github"):
        result = CliRunner().invoke(main, ["ci", "--project", str(tmp_path), "--format", fmt])
        assert result.exit_code == 1, result.output
        assert finding["remediation"] in result.stdout
        assert "setup-rules" not in result.stdout
    assert (tmp_path / ".beadloom/flow.yml").read_bytes() == b"tools: [claude]\n"


@then("supplying the project's architecture clears the error without accepting the workflow")
def _corrected(tmp_path: Path) -> None:
    flow = tmp_path / ".beadloom/flow.yml"
    flow.write_text("tools: [claude]\narchitecture: ddd\nstack: [python]\n", encoding="utf-8")
    check = CliRunner().invoke(main, ["config-check", "--project", str(tmp_path)])
    assert check.exit_code == 0, check.output
    steps = _gate(tmp_path, 0)
    assert steps["config-check"]["status"] == "PASS"
    assert steps["workflow"]["status"] == "SKIP"
    assert "migration_required" in steps["workflow"]["summary"]


@then("the finding directs the operator to recover the conversion and preserves the manifest")
def _recover(tmp_path: Path, finding: dict[str, Any]) -> None:
    assert finding["locations"] == [{"file": ".beadloom/flow-manifest.json"}]
    assert "operator" in finding["remediation"]
    assert "conversion" in finding["remediation"]
    assert (tmp_path / ".beadloom/flow-manifest.json").read_bytes() == b"{}\n"
