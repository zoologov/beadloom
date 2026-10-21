"""A code edit reads stale after a reindex whether or not a check ran before it (BDL-UX #373).

``beadloom-gri6``. The rebuild of ``sync_state`` kept a pair's code baseline across a reindex
only when the pair carried a last document edit, and only a ``sync-check`` run writes that
field. On a tree indexed and never checked, the rebuild therefore took the edited code as the
pair's new baseline, and the first check judged the edit against itself: ``ok`` for a
committed edit, ``hash_changed_since_head`` (the git leg, not the baseline) for an uncommitted
one. With one check between the build and the edit, the same sequence read
``stale (hash_changed)``. Now the rebuild reads the document hash the pair last recorded, its
last edit or else the one the index was built with, so both histories give one answer.

Every state is produced through the real pipeline — edit, commit or not, the full or the
incremental reindex, ``check_sync`` — over :mod:`tests.support.stale_pair_project`.
"""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

import pytest

from beadloom.application.reindex import incremental_reindex, reindex
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

#: The module whose code moves, unannotated as every module of the monorepo fixture where the
#: entry was observed, so its baseline is the hash ``file_index`` holds.
_MOVED = f"{project.SOURCE}gamma.py"
_MODULES = (*project.MODULES, "gamma")

_REINDEXES: dict[str, Callable[[Path], object]] = {
    "incremental": incremental_reindex,
    "full": reindex,
}


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


def _indexed(tmp_path: Path, *, checked: bool) -> Path:
    """The project with an unannotated module, committed and indexed; checked once or never."""
    root = project.build(tmp_path / "proj")
    project.write(root, _MOVED, "def gamma():\n    pass\n")
    project.write(root, f"docs/{project.DOC_PATH}", project.document_naming(*_MODULES))
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "an unannotated module")
    reindex(root)
    if checked:
        project.verdicts(root)
    return root


def _verdict_of_the_moved_pair(root: Path) -> tuple[str, str]:
    (row,) = [row for row in project.verdicts(root) if row["code_path"] == _MOVED]
    return row["status"], row["reason"]


@pytest.mark.parametrize("reindex_path", sorted(_REINDEXES))
@pytest.mark.parametrize("committed", [True, False], ids=["committed", "uncommitted"])
@pytest.mark.parametrize("checked", [False, True], ids=["never_checked", "checked_once"])
def test_a_code_edit_since_the_build_reads_stale_on_the_first_check(
    tmp_path: Path, *, checked: bool, committed: bool, reindex_path: str
) -> None:
    root = _indexed(tmp_path, checked=checked)
    project.write(root, _MOVED, "def gamma():\n    return 1\n")
    if committed:
        _git(root, "commit", "-q", "-am", "the code moves")
    _REINDEXES[reindex_path](root)

    first = _verdict_of_the_moved_pair(root)
    second = _verdict_of_the_moved_pair(root)

    assert (first, second) == (("stale", "hash_changed"), ("stale", "hash_changed"))


@pytest.mark.parametrize("checked", [False, True], ids=["never_checked", "checked_once"])
def test_a_document_edited_with_its_code_still_attests_the_code(
    tmp_path: Path, *, checked: bool
) -> None:
    """The guard the other way: a reindex that reads a document edit takes the code with it.

    The rule keeps the code baseline only where the document has not moved since it was
    recorded; a document edited beside the code is the description of that code, as it was
    before this bead with and without a check.
    """
    root = _indexed(tmp_path, checked=checked)
    project.write(root, _MOVED, "def gamma():\n    return 1\n")
    text = project.document_naming(*_MODULES) + "\nGamma now returns one.\n"
    project.write(root, f"docs/{project.DOC_PATH}", text)
    _git(root, "commit", "-q", "-am", "the code and its document move together")
    incremental_reindex(root)

    assert _verdict_of_the_moved_pair(root) == ("ok", "ok")
    assert _verdict_of_the_moved_pair(root) == ("ok", "ok")
