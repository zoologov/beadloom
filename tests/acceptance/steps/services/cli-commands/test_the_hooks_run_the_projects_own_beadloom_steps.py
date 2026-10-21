"""Step implementations for the hooks running the project's own beadloom.

BDL-083 S4 (``beadloom-ub74``, BDL-UX #374). The two beadlooms are shell stand-ins that
log every call to one file and answer the hook in the shapes it reads: a landing verdict
led by ``Landing lock:``, and a Gate verdict written to the ``--tee`` copy. Which one ran
is read from the log, never from what the hook says about it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, scenarios, then, when

from tests.support.committed_project import commit_project
from tests.support.hook_runner import install_hooks, run_hook, tools

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../services/cli-commands/the_hooks_run_the_projects_own_beadloom.feature")

_ZERO = "0" * 40


def _stand_in(log: Path, name: str) -> str:
    """The body of a beadloom stand-in that logs as *name* and answers the hooks."""
    return (
        f'echo "{name} $*" >> "{log}"\n'
        'case "$1" in\n'
        '  landing-check) echo "Landing lock: clean -- the stand-in"; exit 0 ;;\n'
        "  ci)\n"
        '    copy=""\n'
        '    while [ $# -gt 0 ]; do [ "$1" = "--tee" ] && copy="$2"; shift; done\n'
        '    echo "PASS — gate clean" > "$copy"; cat "$copy"; exit 0 ;;\n'
        "  *) exit 0 ;;\n"
        "esac"
    )


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path, "root": None, "run": None, "shims": {}, "own": None}


@given("a repository with the composed hooks installed")
def _a_repository(world: dict[str, Any]) -> None:
    root = world["workdir"] / "repo"
    (root / ".beadloom").mkdir(parents=True)
    (root / "README.md").write_text("a repository\n", encoding="utf-8")
    (root / ".gitignore").write_text(".venv/\n", encoding="utf-8")
    commit_project(root)
    install_hooks(root)
    world["root"] = root
    world["log"] = world["workdir"] / "calls.log"
    world["shims"] = {}


@given("the project's own environment holds a beadloom")
def _own(world: dict[str, Any]) -> None:
    own = world["root"] / ".venv" / "bin" / "beadloom"
    own.parent.mkdir(parents=True)
    own.write_text(f"#!/bin/sh\n{_stand_in(world['log'], 'own')}\n", encoding="utf-8")
    own.chmod(0o755)
    world["own"] = own


@given("another beadloom is first on the PATH")
def _on_path(world: dict[str, Any]) -> None:
    world["shims"]["beadloom"] = _stand_in(world["log"], "path")
    world["on_path"] = world["workdir"] / "tools" / "beadloom"


@when("the pre-push hook runs")
def _push(world: dict[str, Any]) -> None:
    pushed = f"refs/heads/f {'1' * 40} refs/heads/f {_ZERO}\n"
    path = tools(world["workdir"], shims=world["shims"])
    world["run"] = run_hook(world["root"], "pre-push", path, stdin=pushed)


@when("the pre-commit hook runs")
def _commit(world: dict[str, Any]) -> None:
    path = tools(world["workdir"], shims=world["shims"])
    world["run"] = run_hook(world["root"], "pre-commit", path)


def _calls(world: dict[str, Any]) -> list[str]:
    log = world["log"]
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _said(world: dict[str, Any]) -> str:
    run = world["run"]
    return f"{run.stdout}{run.stderr}"


@then("the project's own beadloom ran and the one on the PATH did not")
def _own_ran(world: dict[str, Any]) -> None:
    calls = _calls(world)
    assert calls, _said(world)
    assert all(call.startswith("own ") for call in calls), (calls, _said(world))


@then("the beadloom on the PATH ran")
def _path_ran(world: dict[str, Any]) -> None:
    calls = _calls(world)
    assert calls, _said(world)
    assert all(call.startswith("path ") for call in calls), (calls, _said(world))


def _verdict_line(world: dict[str, Any]) -> str:
    lines = [line for line in _said(world).splitlines() if line.startswith("Beadloom Gate")]
    assert lines, _said(world)
    return lines[-1]


@then("the hook's verdict line names the project's own beadloom")
def _names_own(world: dict[str, Any]) -> None:
    assert str(world["own"]) in _verdict_line(world), _said(world)


@then("the hook's verdict line names the beadloom on the PATH")
def _names_path(world: dict[str, Any]) -> None:
    assert str(world["on_path"]) in _verdict_line(world), _said(world)


@then("the hook names the project's own beadloom")
def _commit_names_own(world: dict[str, Any]) -> None:
    assert str(world["own"]) in _said(world), _said(world)
