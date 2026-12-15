"""Two sync-check runs over one tree give one answer (BDL-UX #361).

``beadloom-zl7e``. A run that sees a document edited since the last one records the edit: the
document's hash becomes the pair's last edit, and, where no reindex has recorded that document
yet, the pair's code baseline becomes the code on disk. Before, the run judged the code against
the baseline it was about to replace, so a pair whose code had moved read ``stale
(hash_changed)`` once and ``ok`` on the next run, with nothing changed between them. The Gate
runs ``sync-check`` once, so the false stale was the verdict a push met. Now the run records
the edit first and judges against what it recorded.

``beadloom-5lnh`` (S4R Major 1). A document edit a reindex has already recorded keeps the code
baseline the reindex recorded beside it, so a code edit made after that reindex reads stale on
both runs rather than ``ok`` on both.

Every state is produced through the real pipeline — edit a file, the incremental reindex that
``beadloom reindex`` runs, ``check_sync`` — over :mod:`tests.support.stale_pair_project`.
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

#: The module whose code moves. It carries no annotation, so its pair's code baseline is the
#: hash ``file_index`` holds, as it is for every module of the monorepo fixture where the
#: entry was measured; an annotated module's baseline comes from ``code_symbols`` instead.
_MOVED = f"{project.SOURCE}gamma.py"
_MODULES = (*project.MODULES, "gamma")


def _answer(root: Path) -> set[tuple[str, str, str, str]]:
    """One run's verdict on each pair, as ``(doc_path, code_path, status, reason)``."""
    return {
        (row["doc_path"], row["code_path"], row["status"], row["reason"])
        for row in project.verdicts(root)
    }


def _commit(root: Path, message: str) -> None:
    for args in (("add", "-A"), ("commit", "-q", "-m", message)):
        subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


def _checked_once(tmp_path: Path) -> Path:
    """The project, with an unannotated module, indexed, committed and checked once.

    The one check records each pair's last edit, as the Gate's run before a push does.
    """
    root = project.build(tmp_path / "proj")
    project.write(root, _MOVED, "def gamma():\n    pass\n")
    project.write(root, f"docs/{project.DOC_PATH}", project.document_naming(*_MODULES))
    _commit(root, "an unannotated module")
    reindex(root)
    project.verdicts(root)
    return root


def _edit_the_document(root: Path) -> None:
    text = project.document_naming(*_MODULES) + "\nThe widgets also count.\n"
    project.write(root, f"docs/{project.DOC_PATH}", text)


def _move_the_code(root: Path) -> None:
    project.write(root, _MOVED, "def gamma():\n    return 1\n")


def _status_of(answer: set[tuple[str, str, str, str]], code_path: str) -> str:
    (status,) = {row[2] for row in answer if row[1] == code_path}
    return status


def _verdict_of(answer: set[tuple[str, str, str, str]], code_path: str) -> tuple[str, str]:
    (verdict,) = {(row[2], row[3]) for row in answer if row[1] == code_path}
    return verdict


@pytest.mark.parametrize(
    "reindex_path", [incremental_reindex, reindex], ids=["incremental", "full"]
)
def test_code_moved_after_the_reindex_that_read_the_document_edit(
    tmp_path: Path, reindex_path: Callable[[Path], object]
) -> None:
    """A document edit the index has recorded does not excuse a later code edit.

    The reindex recorded the edited document beside the code it was observed with, so the
    code that moved after it moved against that baseline: stale on every run, the answer the
    same code edit gives without the document edit (S4R Major 1, ``beadloom-5lnh``). The
    #361 fix read it ``ok`` twice, by resetting the baseline to the moved code.
    """
    root = _checked_once(tmp_path)
    _edit_the_document(root)
    reindex_path(root)
    _move_the_code(root)

    first = _answer(root)
    second = _answer(root)

    assert first == second
    assert _verdict_of(first, _MOVED) == ("stale", "hash_changed")


def test_code_and_document_edited_together_with_one_reindex(tmp_path: Path) -> None:
    """The entry's own case, measured stale then ok on the S3 version (main at 68e8aa8d)."""
    root = _checked_once(tmp_path)
    _edit_the_document(root)
    _move_the_code(root)
    incremental_reindex(root)

    first = _answer(root)
    second = _answer(root)

    assert first == second
    assert _status_of(first, _MOVED) == "ok"


def test_a_document_edit_no_reindex_has_read_stays_stale_on_every_run(tmp_path: Path) -> None:
    """Recording the edit first does not make an unindexed document fresh.

    The document still differs from the hash the index holds for it, so every run reads the
    pair stale until a reindex reads the document: the same answer twice, and not ``ok``.
    """
    root = _checked_once(tmp_path)
    _edit_the_document(root)
    _move_the_code(root)

    first = _answer(root)
    second = _answer(root)

    assert first == second
    assert (_status_of(first, _MOVED), _status_of(second, _MOVED)) == ("stale", "stale")
