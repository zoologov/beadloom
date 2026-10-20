"""The entry's own Command on the monorepo fixture: ``reindex``, then ``sync-check`` (#342).

``beadloom-kela``. On the S3 version a module annotated to ``fh-auth`` inside the source
directory of ``file-history`` paired with both nodes' documents: ``file-history`` declares
no annotation anywhere, and a node that claims nothing by annotation kept every file its
source owns, annotated elsewhere or not. The annotation now decides the pair, so the module
pairs with ``fh-auth``'s document only, and the directory's node does not read it as an
untracked file of its own.

The finding set this moves — the pairs naming the module — is asserted here through the
commands, so the first case was red on the S3 version by assertion.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support import annotated_module_fixture as fixture

if TYPE_CHECKING:
    from pathlib import Path


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _pairs(root: Path) -> list[dict[str, Any]]:
    assert _cli(root, "reindex", "--full").exit_code == 0
    report = _cli(root, "sync-check", "--json")
    return list(json.loads(report.stdout)["pairs"])


def test_the_module_pairs_with_the_document_of_the_node_its_annotation_names(
    tmp_path: Path,
) -> None:
    root = fixture.annotated_module_checkout(tmp_path)

    pairs = [p for p in _pairs(root) if p["code_path"] == fixture.MODULE]

    assert [(p["ref_id"], p["doc_path"]) for p in pairs] == [
        (fixture.ANNOTATED, fixture.ANNOTATED_DOC)
    ]


def test_the_directorys_node_keeps_its_other_files_and_reads_no_untracked_file(
    tmp_path: Path,
) -> None:
    root = fixture.annotated_module_checkout(tmp_path)

    pairs = [p for p in _pairs(root) if p["ref_id"] == fixture.DIRECTORY]

    assert pairs
    assert fixture.MODULE not in {p["code_path"] for p in pairs}
    assert {p["status"] for p in pairs} == {"ok"}
    assert _cli(root, "sync-check").exit_code == 0
