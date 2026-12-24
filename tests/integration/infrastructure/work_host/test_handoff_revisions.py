"""The receiver proves the whole immutable diff, including added and deleted paths."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from tests.support.committed_project import commit_project, git

from beadloom.infrastructure.work_host.tree import TreeError, verified_diff

if TYPE_CHECKING:
    from pathlib import Path


def _change(root: Path) -> tuple[str, str]:
    (root / "gone").write_text("delete", encoding="utf-8")
    (root / "edit").write_text("before", encoding="utf-8")
    base = "git:" + commit_project(root)
    (root / "gone").unlink()
    (root / "edit").write_text("after", encoding="utf-8")
    (root / "new").write_text("add", encoding="utf-8")
    git(root, "add", "--", "edit", "gone", "new")
    git(
        root,
        "-c",
        "user.name=Test",
        "-c",
        "user.email=fixture@example.invalid",
        "commit",
        "-qm",
        "candidate",
    )
    return base, "git:" + git(root, "rev-parse", "HEAD")


def test_manifest_covers_new_changed_and_deleted_paths(tmp_path: Path) -> None:
    root = tmp_path.resolve()
    base, candidate = _change(root)
    (root / "other").write_bytes(b"unrelated edit")
    assert verified_diff(root, base, base, candidate, ("gone", "edit", "new")) == (
        "edit",
        "gone",
        "new",
    )
    assert (root / "other").read_bytes() == b"unrelated edit"
    with pytest.raises(TreeError):
        verified_diff(root, base, base, candidate, ("gone", "edit"))


@pytest.mark.parametrize(
    "case", ["reverse", "unknown", "alias", "worktree", "staged", "symlink", "untracked"]
)
def test_unrelated_history_or_overlapping_edits_block_the_transfer(
    tmp_path: Path, case: str
) -> None:
    root = tmp_path.resolve()
    base, candidate = _change(root)
    if case == "reverse":
        candidate, base = base, candidate
    elif case == "unknown":
        candidate = "git:" + "0" * 40
    elif case == "alias":
        candidate = "HEAD"
    elif case == "worktree":
        (root / "edit").write_text("local", encoding="utf-8")
    elif case == "staged":
        (root / "edit").write_text("staged", encoding="utf-8")
        git(root, "add", "--", "edit")
        (root / "edit").write_text("after", encoding="utf-8")
    elif case == "symlink":
        (root / "edit").unlink()
        (root / "edit").symlink_to(root / "new")
    elif case == "untracked":
        (root / "gone").write_bytes(b"new local data")
    with pytest.raises(TreeError):
        verified_diff(root, base, base, candidate, ("edit", "gone", "new"))
