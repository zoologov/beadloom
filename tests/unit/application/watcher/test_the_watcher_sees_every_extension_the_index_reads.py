"""``beadloom watch`` reacts to a change in any file the index reads (BDL-UX #376).

``beadloom-gzla``. The watcher kept a list of its own with seven of the index's twenty code
extensions, so an edit to a ``.vue``, ``.mjs``, ``.kt`` or ``.swift`` file under a watched
folder started no reindex although the reindex reads that file. The watcher now watches the
index's list beside the graph's YAML and the documents.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.watcher import _filter_relevant
from beadloom.infrastructure.scan_paths import CODE_EXTENSIONS

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize("extension", sorted(CODE_EXTENSIONS))
def test_a_change_to_a_file_the_index_reads_is_relevant(tmp_path: Path, extension: str) -> None:
    changed = str(tmp_path / "src" / "app" / f"module{extension}")

    assert _filter_relevant([(1, changed)], tmp_path) == [(1, changed)]


def test_a_change_to_a_file_the_index_does_not_read_is_not(tmp_path: Path) -> None:
    changes = [(1, str(tmp_path / "src" / "tool.rb")), (1, str(tmp_path / "src" / "a.json"))]

    assert _filter_relevant(changes, tmp_path) == []
