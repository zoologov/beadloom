"""Verify that an invalid flow stops repair before any writes."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.onboarding.agentic_flow_setup import scaffold
from beadloom.services.cli import main
from beadloom.services.mcp_server import handle_task_init

if TYPE_CHECKING:
    from pathlib import Path

    from click.testing import Result

scenarios("../../../onboarding/config-check/flow_repair.feature")


@given(parsers.parse('a flow with the tools setting "{tools}"'), target_fixture="original")
def _flow(tmp_path: Path, tools: str) -> bytes:
    body = f"tools: {tools}\narchitecture: ddd\nstack: python\n".encode()
    (tmp_path / ".beadloom").mkdir()
    (tmp_path / ".beadloom/flow.yml").write_bytes(body)
    return body


@given(parsers.parse("the workflow file contains {defect}"), target_fixture="original")
def _broken_binding(tmp_path: Path, defect: str) -> bytes:
    body = {
        "a mapping tagged as a timestamp": b"tools: !!timestamp {=: PRIVATE}",
        "an overflowing number": b"tools: " + b"1:" * 175 + b"1.0",
        "more than one MiB": b"tools: [unknown]\narchitecture: ddd\nstack: python\n#"
        + b"a" * 1_048_576,
        "a sequence at the root": b"- work: {version: 1, project_id: shop}",
        "work and legacy tools together": b"work: {version: 1, project_id: shop}\ntools: [claude]",
    }[defect]
    (tmp_path / ".beadloom").mkdir()
    (tmp_path / ".beadloom/flow.yml").write_bytes(body)
    return body


@when("the owner requests configuration repair", target_fixture="repair")
def _repair(tmp_path: Path) -> Result:
    return CliRunner().invoke(main, ["config-check", "--fix", "--project", str(tmp_path)])


@then(parsers.parse('the error names "{error}" in the flow'))
def _error(repair: Result, error: str) -> None:
    assert repair.exit_code == 1
    assert isinstance(repair.exception, SystemExit)
    assert ".beadloom/flow.yml" in repair.stderr and error in repair.stderr
    assert "private" not in repair.output.lower()


@then("the project still contains only its original flow file")
def _unchanged(tmp_path: Path, original: bytes) -> None:
    assert {p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*")} == {
        ".beadloom",
        ".beadloom/flow.yml",
    }
    assert (tmp_path / ".beadloom/flow.yml").read_bytes() == original


@then("the old client writer remains blocked")
def _refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="client_registration_retired"):
        scaffold(tmp_path, force=True)
    with pytest.raises(ValueError, match="outside_workflow"):
        handle_task_init(tmp_path, type_="task", key="ORD-17")
    assert not (tmp_path / ".claude").exists()
