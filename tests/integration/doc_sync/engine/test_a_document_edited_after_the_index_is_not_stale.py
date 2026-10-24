"""A document edited after the index was built, beside code that did not move, is not stale.

BDL-UX #392, ``beadloom-597t``, the owner's rule of 2026-10-24. The pair's document hash
differs from the one the index recorded while its code is the code the baseline holds: the
document moved after the code, so the pair reads ``doc_changed``, a verdict and a reason of
its own whose details name the reindex that records the new hash, and it alone does not fail
the check. Before, every pair of such a document read ``stale (hash_changed)`` until a reindex
or a re-attestation, on the run in which its writer had just made it current.

The other three cases keep their verdicts: the code edited alone is stale, the code and the
document edited together are stale on every run, and a reindex after the document edit reads
the pair ``ok``. ``doc_changed`` is the ``ok`` a reindex would record, so a verdict a reindex
would NOT record ``ok`` — a stale reason that needs no baseline, a symbol move — still wins.

Every state is produced through the real pipeline (edit a file, reindex, ``check_sync``) over
:mod:`tests.support.stale_pair_project`; the verdicts are spelled as strings, so a run on a
version without the verdict fails by assertion rather than on an import.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from beadloom.application.reindex import incremental_reindex, reindex
from beadloom.infrastructure.db import open_db
from beadloom.infrastructure.repository import count_stale_pairs
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

ALPHA = f"{project.SOURCE}alpha.py"
BETA = f"{project.SOURCE}beta.py"
DOCUMENT = f"docs/{project.DOC_PATH}"

#: The verdict and the reason of a pair whose document changed after the index was built.
DOC_CHANGED = ("doc_changed", "doc_changed")
STALE = ("stale", "hash_changed")
OK = ("ok", "ok")


def _checked_once(tmp_path: Path) -> Path:
    """The project, indexed, committed and checked once, as the hook's run before an edit."""
    root = project.build(tmp_path / "proj")
    project.verdicts(root)
    return root


def _edit_the_document(root: Path) -> None:
    text = project.document_naming(*project.MODULES) + "\nThe widgets also count.\n"
    project.write(root, DOCUMENT, text)


def _move_the_code(root: Path) -> None:
    project.write(root, ALPHA, project.annotated_module("alpha", body="return 1"))


def _by_code(rows: list[dict[str, Any]]) -> dict[str, tuple[str, str]]:
    """Each pair's ``(status, reason)``, keyed by its code file."""
    return {str(r["code_path"]): (str(r["status"]), str(r["reason"])) for r in rows}


def _recorded_statuses(root: Path) -> set[str]:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        return {str(r[0]) for r in conn.execute("SELECT status FROM sync_state")}
    finally:
        conn.close()


def _recorded_stale(root: Path) -> int:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        return count_stale_pairs(conn).count
    finally:
        conn.close()


class TestTheDocumentEditedAlone:
    def test_every_pair_of_the_document_reads_doc_changed_on_every_run(
        self, tmp_path: Path
    ) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)

        first = _by_code(project.verdicts(root))
        second = _by_code(project.verdicts(root))

        assert first == second == {ALPHA: DOC_CHANGED, BETA: DOC_CHANGED}

    def test_the_row_names_the_reindex_that_records_the_new_hash(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)

        rows = [r for r in project.verdicts(root) if r["code_path"]]

        assert rows
        for row in rows:
            assert "beadloom reindex" in str(row.get("details", "")), row
            assert "after the index was built" in str(row.get("details", "")), row

    def test_the_index_records_the_pair_as_not_stale(self, tmp_path: Path) -> None:
        """``status`` reads the recorded verdict, and no doc_changed row is counted stale."""
        root = _checked_once(tmp_path)
        _edit_the_document(root)
        project.verdicts(root)

        assert _recorded_stale(root) == 0
        assert _recorded_statuses(root) == {"ok"}

    @pytest.mark.parametrize(
        "reindex_path", [incremental_reindex, reindex], ids=["incremental", "full"]
    )
    def test_a_reindex_records_the_document_and_the_pair_reads_ok(
        self, tmp_path: Path, reindex_path: Callable[[Path], object]
    ) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)
        project.verdicts(root)
        reindex_path(root)

        assert _by_code(project.verdicts(root)) == {ALPHA: OK, BETA: OK}


class TestTheCodeMoved:
    def test_the_code_edited_alone_reads_stale(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _move_the_code(root)

        assert _by_code(project.verdicts(root)) == {ALPHA: STALE, BETA: OK}

    def test_both_edited_read_stale_beside_doc_changed_on_every_run(self, tmp_path: Path) -> None:
        """The moved file's pair is stale; the document's other pair moved on one side only."""
        root = _checked_once(tmp_path)
        _edit_the_document(root)
        _move_the_code(root)

        first = _by_code(project.verdicts(root))
        second = _by_code(project.verdicts(root))

        assert first == second == {ALPHA: STALE, BETA: DOC_CHANGED}
        assert _recorded_stale(root) == 1

    @pytest.mark.parametrize("checked_before", [True, False], ids=["checked", "never-checked"])
    def test_both_edited_then_reindexed_read_ok(
        self, tmp_path: Path, *, checked_before: bool
    ) -> None:
        """The reindex reads the document edit beside the moved code, as it does unchecked.

        Whether a check ran before the edits, and between the edits and the reindex, does not
        decide the answer after the reindex: the reindex that reads a document edit takes the
        code beside it as the pair's baseline.
        """
        root = project.build(tmp_path / "proj")
        if checked_before:
            project.verdicts(root)
        _edit_the_document(root)
        _move_the_code(root)
        project.verdicts(root)
        incremental_reindex(root)

        assert _by_code(project.verdicts(root)) == {ALPHA: OK, BETA: OK}

    def test_a_code_edit_after_the_document_edit_was_observed_reads_stale(
        self, tmp_path: Path
    ) -> None:
        """A run that read ``doc_changed`` recorded the edit beside the code it saw."""
        root = _checked_once(tmp_path)
        _edit_the_document(root)
        project.verdicts(root)
        _move_the_code(root)

        first = _by_code(project.verdicts(root))
        second = _by_code(project.verdicts(root))

        assert first == second == {ALPHA: STALE, BETA: DOC_CHANGED}


class TestAVerdictAReindexWouldNotClearStillWins:
    def test_an_untracked_file_reads_stale_beside_a_document_edit(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        project.add_an_unannotated_module(root)
        _edit_the_document(root)

        verdicts = {(r["status"], r["reason"]) for r in project.verdicts(root) if r["code_path"]}

        assert verdicts == {("stale", "untracked_files")}

    def test_a_module_the_document_stops_naming_reads_missing_modules(
        self, tmp_path: Path
    ) -> None:
        root = _checked_once(tmp_path)
        project.write(root, DOCUMENT, project.document_naming("alpha"))

        verdicts = {(r["status"], r["reason"]) for r in project.verdicts(root) if r["code_path"]}

        assert verdicts == {("stale", "missing_modules")}

    def test_a_symbol_move_reads_as_it_does_without_the_document_edit(
        self, tmp_path: Path
    ) -> None:
        unedited = project.build(tmp_path / "unedited")
        project.verdicts(unedited)
        project.add_an_annotated_module(unedited)
        edited = project.build(tmp_path / "edited")
        project.verdicts(edited)
        project.add_an_annotated_module(edited)
        text = project.document_naming(*project.MODULES, "gamma") + "\nAnd gamma.\n"
        project.write(edited, DOCUMENT, text)

        expected = _by_code(project.verdicts(unedited))

        assert "stale" in {status for status, _ in expected.values()}
        assert _by_code(project.verdicts(edited)) == expected
