"""The shipped GitHub action records sync-check's exit code and does what its inputs say.

BDL-UX #426 (``beadloom-7sdl``): the action's ``sync-check`` step ran
``beadloom sync-check --porcelain`` and then ``echo "exit_code=$?"`` under ``shell: bash``,
which GitHub runs as ``bash --noprofile --norc -eo pipefail``. At exit 2 the ``-e`` ended the
step before the echo, so the step failed whatever ``fail-on-stale`` said, the report comment
was skipped and the ``fail-on-stale`` step never ran.

These tests run the step's own ``run:`` text, parsed from ``ci-templates/action.yml``, with a
fake ``beadloom`` on PATH, and walk the steps after it with their ``if:`` expressions
evaluated, so the text is never copied here. ``ci-templates/`` is this repository's file and
no graph node owns it, which is why the check is a self-check.

What these tests cannot see: GitHub itself. The invocation, the implicit ``success()`` and
``steps.<id>.outcome`` are read from GitHub's documentation. The live run is the pull
request's to measure.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from tests.support.composite_action_run import (
    ActionRun,
    input_defaults,
    load_action,
    run_bash_step,
    run_from,
    step_by_id,
)
from tests.support.repository_root import REPO_ROOT

ACTION = REPO_ROOT / "ci-templates" / "action.yml"
STEP_ID = "sync-check"
COMMENT_ACTION = "actions/github-script@"

#: sync-check's exit codes (#424's measured words): 0 no counted row stale or missing,
#: 1 the run could not judge, 2 at least one stale or missing pair. 127 is a shell's
#: "command not found", a code sync-check never chooses and the action must not pass.
JUDGED_CLEAN = 0
COULD_NOT_JUDGE = 1
STALE_OR_MISSING = 2
COMMAND_NOT_FOUND = 127

REPORT_TEXT = "fake report for"
ERROR_TEXT = "fake error text"


def _fake_beadloom(directory: Path, code: int) -> Path:
    """A ``beadloom`` that prints a report line and an error line, then exits ``code``."""
    bin_dir = directory / f"bin-{code}"
    bin_dir.mkdir()
    fake = bin_dir / "beadloom"
    fake.write_text(
        f"#!/bin/sh\necho \"{REPORT_TEXT} $*\"\necho '{ERROR_TEXT}' >&2\nexit {code}\n",
        encoding="utf-8",
    )
    fake.chmod(0o755)
    return bin_dir


def _environment(tmp_path: Path, code: int) -> dict[str, str]:
    runner_temp = tmp_path / "runner-temp"
    runner_temp.mkdir()
    bin_dir = _fake_beadloom(tmp_path, code)
    return {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "RUNNER_TEMP": str(runner_temp)}


def _walk(
    tmp_path: Path,
    code: int,
    *,
    comment: str = "true",
    fail_on_stale: str = "false",
    event: str = "pull_request",
    cancelled: bool = False,
    failed_before: bool = False,
) -> ActionRun:
    action = load_action(ACTION)
    values = {
        **input_defaults(action),
        "inputs.comment": comment,
        "inputs.fail-on-stale": fail_on_stale,
        "github.event_name": event,
    }
    return run_from(
        action,
        STEP_ID,
        tmp_path,
        _environment(tmp_path, code),
        values,
        cancelled=cancelled,
        failed_before=failed_before,
    )


@pytest.mark.parametrize(
    "code", [JUDGED_CLEAN, COULD_NOT_JUDGE, STALE_OR_MISSING, COMMAND_NOT_FOUND]
)
def test_the_step_records_the_exit_code_on_every_exit(tmp_path: Path, code: int) -> None:
    """The step ends 0 under ``-eo pipefail`` and writes ``exit_code=<n>`` whatever n is."""
    step = step_by_id(load_action(ACTION), STEP_ID)

    rc, outputs, stderr = run_bash_step(step, tmp_path, _environment(tmp_path, code), "step")

    assert rc == 0, f"the step ended {rc} before recording exit {code}: {stderr}"
    assert outputs.get("exit_code") == str(code), outputs


@pytest.mark.parametrize("code", [JUDGED_CLEAN, COULD_NOT_JUDGE, STALE_OR_MISSING])
def test_the_report_holds_the_run_output_on_every_exit(tmp_path: Path, code: int) -> None:
    """The report the comment posts exists on every path and holds the run's own output."""
    step = step_by_id(load_action(ACTION), STEP_ID)

    rc, outputs, _ = run_bash_step(step, tmp_path, _environment(tmp_path, code), "step")

    assert rc == 0
    report = outputs.get("report", "")
    assert report.startswith(str(tmp_path / "runner-temp")), outputs
    text = Path(report).read_text(encoding="utf-8")
    assert REPORT_TEXT in text
    assert ERROR_TEXT in text


@pytest.mark.parametrize("code", [JUDGED_CLEAN, COULD_NOT_JUDGE, STALE_OR_MISSING])
@pytest.mark.parametrize("fail_on_stale", ["true", "false"])
def test_the_comment_is_posted_whatever_the_run_found(
    tmp_path: Path, code: int, fail_on_stale: str
) -> None:
    """On a pull request with ``comment: true`` the report is posted for every exit code."""
    run = _walk(tmp_path, code, fail_on_stale=fail_on_stale)

    comment = run.uses(COMMENT_ACTION)
    assert comment.ran, f"the comment step was skipped at exit {code}"
    assert comment.env.get("REPORT") == run.step(STEP_ID).outputs["report"]
    assert "process.env.REPORT" in str(comment.step["with"]["script"])


@pytest.mark.parametrize(("comment", "event"), [("false", "pull_request"), ("true", "push")])
def test_the_comment_is_not_posted_where_the_inputs_say_not_to(
    tmp_path: Path, comment: str, event: str
) -> None:
    """``comment: false``, or an event that is not a pull request, posts nothing."""
    run = _walk(tmp_path, STALE_OR_MISSING, comment=comment, event=event)

    assert not run.uses(COMMENT_ACTION).ran


@pytest.mark.parametrize(
    ("code", "fail_on_stale", "fails"),
    [
        (JUDGED_CLEAN, "false", False),
        (JUDGED_CLEAN, "true", False),
        (STALE_OR_MISSING, "false", False),
        (STALE_OR_MISSING, "true", True),
        (COULD_NOT_JUDGE, "false", True),
        (COULD_NOT_JUDGE, "true", True),
        (COMMAND_NOT_FOUND, "false", True),
    ],
)
def test_the_action_fails_where_its_inputs_say_and_where_the_run_could_not_judge(
    tmp_path: Path, code: int, fail_on_stale: str, fails: bool
) -> None:
    """Exit 2 fails only under ``fail-on-stale: true``, and a run that could not judge always."""
    run = _walk(tmp_path, code, fail_on_stale=fail_on_stale)

    assert run.step(STEP_ID).outcome == "success"
    assert run.failed is fails, [(r.index, r.outcome, r.stderr) for r in run.records]


def test_a_cancelled_run_posts_nothing_and_judges_nothing(tmp_path: Path) -> None:
    """Cancellation skips the comment and the verdict steps, as it skips the check."""
    run = _walk(tmp_path, STALE_OR_MISSING, fail_on_stale="true", cancelled=True)

    assert not any(record.ran for record in run.records)


def test_an_earlier_failed_step_posts_no_report_and_states_no_verdict(tmp_path: Path) -> None:
    """If the install or the reindex failed, no report exists and no verdict step runs."""
    run = _walk(tmp_path, STALE_OR_MISSING, fail_on_stale="true", failed_before=True)

    assert not any(record.ran for record in run.records)


def test_the_fail_on_stale_description_names_a_missing_pair_and_a_run_that_could_not_judge() -> (
    None
):
    """The input is named for the stale case, and its description says what else it covers."""
    description = str(load_action(ACTION)["inputs"]["fail-on-stale"]["description"])

    assert "missing" in description
    assert "could not judge" in description
