"""The Gate's sync-check step counts a document changed after the index, and passes on it.

BDL-UX #392, ``beadloom-597t``. The step reads the engine's rows; a ``doc_changed`` row is
neither fresh nor stale, so the step's line names it in a clause of its own with the reindex
that records it, and the step passes. The Gate reindexes before it checks, so the row is
reached with ``--no-reindex``, the form a caller uses to judge the index as it stands. Before,
the step failed with the document's pairs counted stale.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.gate import run_ci_gate
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from pathlib import Path

    from beadloom.application.gate import GateStep


def _sync_step(root: Path) -> GateStep:
    result = run_ci_gate(root, fail_on=None, hub_exports=[], no_reindex=True)
    (step,) = [step for step in result.steps if step.name == "sync-check"]
    return step


def test_the_step_passes_and_its_line_names_the_reindex(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.verdicts(root)
    text = project.document_naming(*project.MODULES) + "\nThe widgets also count.\n"
    project.write(root, f"docs/{project.DOC_PATH}", text)

    step = _sync_step(root)

    assert step.passed, step.summary
    assert "2 pair(s) whose document changed after the index" in step.summary, step.summary
    assert "`beadloom reindex`" in step.summary


def test_the_code_edited_alone_fails_the_step(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.verdicts(root)
    project.write(
        root, f"{project.SOURCE}alpha.py", project.annotated_module("alpha", body="return 1")
    )

    step = _sync_step(root)

    assert not step.passed
    assert "document changed after the index" not in step.summary
