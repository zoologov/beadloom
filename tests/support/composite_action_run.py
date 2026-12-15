"""Run a composite action's steps locally, the way a GitHub runner sequences them.

**One responsibility:** walk the steps of an ``action.yml`` from a named step onward, decide
each one's ``if:`` with :mod:`tests.support.github_expressions`, run its ``shell: bash``
script as the runner does (``bash --noprofile --norc -eo pipefail <file>``) and record its
outcome and outputs, so a test can state what the action does for a given exit code of the
command it wraps.

What is not run: a ``uses:`` step is recorded as having run (its condition held) and its
``env:`` evaluated, because its code is someone else's action. The steps before the named
one are not run either. The caller says whether one of them failed.

Read from GitHub's documentation (the ``shell: bash`` invocation in the workflow syntax
reference, ``steps.<id>.outcome`` and ``$GITHUB_OUTPUT``), not measured on a runner here.
"""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

import yaml

from tests.support.github_expressions import StepContexts, condition_holds, evaluate, unwrap

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

#: GitHub's own invocation for ``shell: bash`` (the workflow syntax reference).
BASH_AS_GITHUB_RUNS_IT = ("bash", "--noprofile", "--norc", "-eo", "pipefail")


@dataclass(frozen=True)
class StepRecord:
    """One step the walk reached: whether it ran, how it ended, and what it wrote."""

    index: int
    step: dict[str, Any]
    ran: bool
    outcome: str
    returncode: int | None = None
    outputs: dict[str, str] = field(default_factory=dict)
    env: dict[str, str] = field(default_factory=dict)
    stderr: str = ""


@dataclass(frozen=True)
class ActionRun:
    """Every step from the named one onward, in order."""

    records: tuple[StepRecord, ...]

    @property
    def failed(self) -> bool:
        return any(record.outcome == "failure" for record in self.records)

    def step(self, step_id: str) -> StepRecord:
        return next(r for r in self.records if r.step.get("id") == step_id)

    def uses(self, prefix: str) -> StepRecord:
        return next(r for r in self.records if str(r.step.get("uses", "")).startswith(prefix))


def load_action(path: Path) -> dict[str, Any]:
    """The parsed ``action.yml``."""
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict), path
    return loaded


def step_by_id(action: Mapping[str, Any], step_id: str) -> dict[str, Any]:
    """The step whose ``id:`` is ``step_id``."""
    steps: list[dict[str, Any]] = action["runs"]["steps"]
    return next(s for s in steps if s.get("id") == step_id)


def input_defaults(action: Mapping[str, Any]) -> dict[str, str]:
    """``inputs.<name>`` for every declared input, at its declared default."""
    declared: dict[str, dict[str, Any]] = action.get("inputs", {})
    return {f"inputs.{name}": str(spec.get("default", "")) for name, spec in declared.items()}


def _read_outputs(path: Path) -> dict[str, str]:
    outputs: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        name, sep, value = line.partition("=")
        if sep:
            outputs[name] = value
    return outputs


def _evaluated_env(step: Mapping[str, Any], contexts: StepContexts) -> dict[str, str]:
    env: dict[str, str] = {}
    for name, raw in (step.get("env") or {}).items():
        text = str(raw)
        env[name] = str(evaluate(text, contexts)) if unwrap(text) != text else text
    return env


def run_bash_step(
    step: Mapping[str, Any], work: Path, environment: Mapping[str, str], name: str
) -> tuple[int, dict[str, str], str]:
    """Run one step's ``run:`` as the runner runs ``shell: bash``: rc, outputs, stderr."""
    assert step.get("shell") == "bash", step
    script = work / f"{name}.sh"
    script.write_text(str(step["run"]), encoding="utf-8")
    outputs_file = work / f"{name}.outputs"
    outputs_file.write_text("", encoding="utf-8")
    env = {**os.environ, **environment, "GITHUB_OUTPUT": str(outputs_file)}
    done = subprocess.run(  # noqa: S603 -- a fixed argv over a script this test wrote
        [*BASH_AS_GITHUB_RUNS_IT, str(script)],
        env=env,
        cwd=work,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    return done.returncode, _read_outputs(outputs_file), done.stderr


def run_from(
    action: Mapping[str, Any],
    first_step_id: str,
    work: Path,
    environment: Mapping[str, str],
    values: Mapping[str, str],
    *,
    cancelled: bool = False,
    failed_before: bool = False,
) -> ActionRun:
    """Walk the action's steps from ``first_step_id``, as the runner would."""
    steps: list[dict[str, Any]] = action["runs"]["steps"]
    start = next(i for i, s in enumerate(steps) if s.get("id") == first_step_id)
    known = dict(values)
    records: list[StepRecord] = []
    for index in range(start, len(steps)):
        step = steps[index]
        contexts = StepContexts(values=known, cancelled=cancelled, failed_before=failed_before)
        if not condition_holds(step.get("if"), contexts):
            records.append(StepRecord(index=index, step=step, ran=False, outcome="skipped"))
            _record_step_context(known, step, "skipped", {})
            continue
        env = _evaluated_env(step, contexts)
        if "uses" in step:
            records.append(
                StepRecord(index=index, step=step, ran=True, outcome="success", env=env)
            )
            continue
        rc, outputs, stderr = run_bash_step(step, work, {**environment, **env}, f"step{index}")
        outcome = "success" if rc == 0 else "failure"
        failed_before = failed_before or rc != 0
        records.append(
            StepRecord(index, step, True, outcome, rc, outputs, env, stderr),
        )
        _record_step_context(known, step, outcome, outputs)
    return ActionRun(records=tuple(records))


def _record_step_context(
    known: dict[str, str], step: Mapping[str, Any], outcome: str, outputs: Mapping[str, str]
) -> None:
    step_id = step.get("id")
    if not step_id:
        return
    known[f"steps.{step_id}.outcome"] = outcome
    known[f"steps.{step_id}.conclusion"] = outcome
    for name, value in outputs.items():
        known[f"steps.{step_id}.outputs.{name}"] = value
