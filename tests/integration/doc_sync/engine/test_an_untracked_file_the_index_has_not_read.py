"""An untracked file the index has not read is told to reindex first (BDL-UX #348).

``beadloom-js85``. The coverage backstop reads the ``*.py`` directly in a node's source from
the disk, so a module added since the last reindex reads ``untracked_files`` on every pair of
the node. Before, the remedy named an annotation or a track marker and nothing else, and the
adopter wrote neither: a reindex was all the file needed. Where the index has not read an
untracked file, the remedy now names ``beadloom reindex --full`` as its first outcome; a file
the index has read and still no pair holds keeps the remedy it had, since a reindex would
not move it.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from click.testing import CliRunner

from beadloom.application.reindex import reindex
from beadloom.doc_sync.engine import content_remedy
from beadloom.services.cli import main
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from pathlib import Path

REINDEX_FIRST = "run `beadloom reindex --full` first"
#: The keys a ``sync-check --json`` pair carries; the unread names stay off the JSON shape.
_JSON_PAIR_KEYS = {"status", "ref_id", "doc_path", "code_path", "reason", "baseline", "details"}


def _untracked(root: Path) -> list[dict[str, Any]]:
    return [row for row in project.verdicts(root) if row.get("reason") == "untracked_files"]


def _add_an_unread_module(root: Path) -> None:
    """A module directly in the source, written after the last reindex."""
    project.write(root, f"{project.SOURCE}gamma.py", "def gamma():\n    pass\n")


def test_the_remedy_names_a_reindex_first_for_a_file_the_index_has_not_read(
    tmp_path: Path,
) -> None:
    root = project.build(tmp_path / "proj")
    _add_an_unread_module(root)

    rows = _untracked(root)

    assert rows
    for row in rows:
        remedy = content_remedy(row)
        # The details name the file's owner since BDL-UX #347 (``beadloom-su66``).
        assert remedy.startswith(
            f"pair gamma.py (owned by {project.REF_ID}) with {project.DOC_PATH}: {REINDEX_FIRST}"
        )
        assert "the index has not read gamma.py" in remedy
        assert remedy.index(REINDEX_FIRST) < remedy.index("annotate each file")


def test_the_reindex_it_names_clears_the_reason(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    _add_an_unread_module(root)
    project.write(
        root, f"docs/{project.DOC_PATH}", project.document_naming(*project.MODULES, "gamma")
    )

    reindex(root)

    assert _untracked(root) == []


def test_a_file_the_index_has_read_keeps_the_remedy_it_had(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    project.add_an_unannotated_module(root)

    rows = _untracked(root)

    assert rows
    for row in rows:
        assert "reindex" not in content_remedy(row)


def test_the_json_pairs_keep_their_shape(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    _add_an_unread_module(root)

    result = CliRunner().invoke(main, ["sync-check", "--json", "--project", str(root)])

    pairs = json.loads(result.stdout)["pairs"]
    assert any(pair["reason"] == "untracked_files" for pair in pairs)
    assert all(set(pair) <= _JSON_PAIR_KEYS for pair in pairs)
