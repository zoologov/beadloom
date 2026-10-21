"""Step implementations for every verdict naming the beadloom that produced it.

BDL-083 S4 (``beadloom-ub74``, BDL-UX #374). Thin: a project of one node is indexed, the
Gate runs through the CLI in process, and the project's own environment is faked by an
interpreter that reports another import path (``tests.support.project_environment``).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

import beadloom
from beadloom.services.cli import main
from beadloom.services.commands.hook_templates import GATE_VERDICT_PATTERN
from tests.support.committed_project import commit_project
from tests.support.project_environment import fake_project_environment

scenarios("../../../application/ci-gate/every_verdict_names_its_instrument.feature")

_RUNNING_PATH = Path(beadloom.__file__).resolve().parent
_RUNNING = f"beadloom {beadloom.__version__} from {_RUNNING_PATH}"


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path, "root": None, "rich": None, "json": None, "other": None}


def _gate(root: Path, fmt: str) -> Any:
    return CliRunner().invoke(main, ["ci", "--format", fmt, "--project", str(root)])


@given("a project with an index")
def _a_project(world: dict[str, Any]) -> None:
    root = world["workdir"] / "proj"
    (root / ".beadloom" / "_graph").mkdir(parents=True)
    (root / ".beadloom" / "_graph" / "domains.yml").write_text(
        "nodes:\n  - ref_id: billing\n    kind: domain\n    summary: Billing\n"
        "    source: src/billing/\n",
        encoding="utf-8",
    )
    (root / "src" / "billing").mkdir(parents=True)
    (root / "src" / "billing" / "core.py").write_text("def charge() -> int:\n    return 1\n")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n.venv/\n", encoding="utf-8")
    commit_project(root)
    assert CliRunner().invoke(main, ["reindex", "--project", str(root)]).exit_code == 0
    world["root"] = root
    world["baseline_rc"] = _gate(root, "rich").exit_code


@given("the project's own environment holds a beadloom that imports another copy")
def _another_copy(world: dict[str, Any]) -> None:
    other = world["workdir"] / "released" / "beadloom"
    world["executable"] = fake_project_environment(world["root"], imports_from=other)
    world["other"] = other.resolve()


@when("the Gate runs")
def _the_gate_runs(world: dict[str, Any]) -> None:
    world["rich"] = _gate(world["root"], "rich")
    world["json"] = _gate(world["root"], "json")


@then("the Gate's verdict line names the running beadloom's version and import path")
def _verdict_names_it(world: dict[str, Any]) -> None:
    out = world["rich"].stdout
    verdict = [line for line in out.splitlines() if re.search(GATE_VERDICT_PATTERN, line)]
    assert len(verdict) == 1, out
    assert f"measured by {_RUNNING}" in verdict[0]


@then("the Gate's JSON carries the same instrument")
def _json_carries_it(world: dict[str, Any]) -> None:
    instrument = json.loads(world["json"].stdout)["instrument"]
    assert instrument["version"] == beadloom.__version__
    assert instrument["path"] == str(_RUNNING_PATH)


@then("one line before the verdict names the project's own beadloom and what it imports")
def _mismatch_named(world: dict[str, Any]) -> None:
    run = world["rich"]
    lines = run.output.splitlines()
    named = [i for i, line in enumerate(lines) if str(world["executable"]) in line]
    verdict = [i for i, line in enumerate(lines) if re.search(GATE_VERDICT_PATTERN, line)]
    assert len(named) == 1, run.output
    assert named[0] < verdict[0], run.output
    assert str(world["other"]) in lines[named[0]]
    assert _RUNNING in lines[named[0]]
    mismatch = json.loads(world["json"].stdout)["instrument"]["mismatch"]
    assert mismatch["path"] == str(world["other"])


@then("the Gate's exit code is the one it has without that environment")
def _exit_code_holds(world: dict[str, Any]) -> None:
    assert world["rich"].exit_code == world["baseline_rc"]
