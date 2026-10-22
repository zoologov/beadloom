"""The TUI asks for a reindex when any file the index reads changes (BDL-UX #376).

``beadloom-gzla``. The TUI's file watcher kept a list of its own, the seven code extensions the
application watcher listed, so an edit to a ``.vue``, ``.mjs``, ``.kt`` or ``.swift`` file
under a node's source posted no reindex request although the reindex reads that file. It now
reads the application watcher's set, which is the index's list beside the graph's YAML and the
documents. Since BDL-UX #377 it filters through the application watcher's ``filter_relevant``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.infrastructure.scan_paths import CODE_EXTENSIONS

if TYPE_CHECKING:
    from pathlib import Path

pytest.importorskip("textual")


@pytest.mark.parametrize("extension", sorted(CODE_EXTENSIONS))
def test_a_change_to_a_file_the_index_reads_asks_for_a_reindex(
    tmp_path: Path, extension: str
) -> None:
    from beadloom.tui.file_watcher import filter_relevant

    changed = str(tmp_path / "src" / "app" / f"module{extension}")

    assert filter_relevant({(1, changed)}, tmp_path) == [(1, changed)]


def test_a_change_to_a_file_the_index_does_not_read_does_not(tmp_path: Path) -> None:
    from beadloom.tui.file_watcher import filter_relevant

    changes: set[tuple[object, str]] = {(1, str(tmp_path / "src" / "tool.rb"))}

    assert filter_relevant(changes, tmp_path) == []
