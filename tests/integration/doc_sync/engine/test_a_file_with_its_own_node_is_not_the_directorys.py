"""A file another node owns is not an untracked file of the directory's node (BDL-UX #347).

``beadloom-su66``. On the S3 version a file that is the ``source:`` of its own node,
``fh-auth``, inside the source directory of ``file-history`` made every pair of
``file-history`` stale with ``untracked_files: auth.py``, with the annotation or without it.
The coverage backstop read the ``*.py`` directly in the directory from the disk, and counted
each one for the directory's node whoever owned it. A file is now an untracked file of the
node that owns it and of no other, and the reason's details name that owner, so a wrong
attribution reads as one.

The finding set this moves — the directory's pairs and doctor's untracked row — is asserted
here through the commands, so the fixture's cases were red on the S3 version by assertion.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support import file_with_its_own_node_fixture as fixture
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra, and
#: the verdicts below are the whole fixture's.
pytest.importorskip("tree_sitter_typescript")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _pairs(root: Path) -> list[dict[str, Any]]:
    assert _cli(root, "reindex", "--full").exit_code == 0
    report = _cli(root, "sync-check", "--json")
    return list(json.loads(report.stdout)["pairs"])


@pytest.mark.parametrize("annotated", [True, False], ids=["annotated", "source-only"])
def test_the_directorys_node_reads_no_untracked_file_for_a_file_with_its_own_node(
    tmp_path: Path, annotated: bool
) -> None:
    root = fixture.file_with_its_own_node_checkout(tmp_path, annotated=annotated)

    pairs = [p for p in _pairs(root) if p["ref_id"] == fixture.DIRECTORY]

    assert pairs
    assert {(p["status"], p.get("reason")) for p in pairs} == {("ok", "ok")}
    assert _cli(root, "sync-check").exit_code == 0


@pytest.mark.parametrize("annotated", [True, False], ids=["annotated", "source-only"])
def test_the_file_pairs_with_its_owners_document_alone(tmp_path: Path, annotated: bool) -> None:
    root = fixture.file_with_its_own_node_checkout(tmp_path, annotated=annotated)

    pairs = [p for p in _pairs(root) if p["code_path"] == fixture.FILE]

    assert [(p["ref_id"], p["doc_path"], p["status"]) for p in pairs] == [
        (fixture.OWNER, fixture.OWNER_DOC, "ok")
    ]


def test_doctor_names_no_untracked_file_of_the_directorys_node(tmp_path: Path) -> None:
    root = fixture.file_with_its_own_node_checkout(tmp_path)
    assert _cli(root, "reindex", "--full").exit_code == 0

    report = _cli(root, "doctor").output

    assert f"Node '{fixture.DIRECTORY}' has untracked source files" not in report


def test_the_details_of_an_untracked_file_name_its_owner(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.add_an_unannotated_module(root)

    rows = [row for row in project.verdicts(root) if row.get("reason") == "untracked_files"]

    assert rows
    # What the check read under the source follows the files (BDL-UX #375).
    assert {row["details"].split("; read ")[0] for row in rows} == {
        f"gamma.py (owned by {project.REF_ID})"
    }
