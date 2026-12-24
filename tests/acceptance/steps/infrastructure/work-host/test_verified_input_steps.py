"""Cross the real Git tree boundary without installing any client or starting Docker."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest
from pytest_bdd import given, scenarios, then, when
from tests.support.committed_project import commit_project

from beadloom.infrastructure.work_host.tree import TreeError, provision, seal

if TYPE_CHECKING:
    from pathlib import Path

    from beadloom.infrastructure.work_host.tree import Tree

scenarios("../../../infrastructure/work-host/verified_input.feature")


@dataclass(frozen=True)
class Project:
    root: Path
    scratch: Path
    revision: str


@given(
    "the authorised source has a committed version and a different local edit",
    target_fixture="project",
)
def _project(tmp_path: Path) -> Project:
    root = tmp_path.resolve() / "project"
    scratch = tmp_path.resolve() / "work"
    root.mkdir()
    scratch.mkdir()
    (root / "approved").write_bytes(b"published")
    (root / "private").write_bytes(b"hidden")
    sha = commit_project(root)
    (root / "approved").write_bytes(b"unfinished")
    return Project(root, scratch, "git:" + sha)


@when("the host stages only the approved Git object", target_fixture="original")
def _stage(project: Project) -> Tree:
    return provision(project.root, project.scratch, project.revision, ("approved",))


@then("the worker sees the committed bytes without other files or Git metadata")
def _visible(project: Project) -> None:
    assert list(project.scratch.iterdir()) == [project.scratch / "approved"]
    assert (project.scratch / "approved").read_bytes() == b"published"


@when("the stopped worker's proposed change is sealed", target_fixture="proposal")
def _seal(project: Project, original: Tree) -> Tree:
    (project.scratch / "approved").write_bytes(b"proposed")
    return seal(project.scratch, original, ("approved",))


@then("the proposal binds the exact path and revision and the local edit survives")
def _intact(project: Project, original: Tree, proposal: Tree) -> None:
    assert proposal.changes == ("approved",)
    assert proposal.digest != original.digest
    assert proposal.revision == project.revision
    assert (project.root / "approved").read_bytes() == b"unfinished"


@when("an unexpected file appears beside it")
def _extra(project: Project) -> None:
    (project.scratch / "other").write_bytes(b"unexpected")


@then("the host refuses the entire proposal and preserves the local edit")
def _rejected(project: Project, original: Tree) -> None:
    with pytest.raises(TreeError, match="unexpected_output"):
        seal(project.scratch, original, ("approved",))
    assert (project.root / "approved").read_bytes() == b"unfinished"
