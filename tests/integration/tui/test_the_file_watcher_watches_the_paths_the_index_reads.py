"""The TUI's file watcher watches the paths the index reads and names them (BDL-UX #377).

``beadloom-ywff``. The TUI watched the source directories of the graph's nodes, a population
of its own beside the four fixed folders ``beadloom watch`` watched, and neither was the scan
paths the index reads. It now watches the application watcher's paths, and its first log line
says how many and which, as ``beadloom watch``'s first line does.
"""

from __future__ import annotations

import logging
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any
from unittest.mock import patch

import pytest

from tests.support.monorepo_fixture import monorepo_checkout

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

pytest.importorskip("textual")
pytest.importorskip("watchfiles")


class _App:
    """The one call ``start_file_watcher`` makes on the app: run the loop as a worker."""

    def run_worker(self, run: Callable[[], None], **_options: Any) -> SimpleNamespace:
        run()
        return SimpleNamespace()


def _start(root: Path) -> list[Path]:
    from beadloom.tui import file_watcher

    watched: list[Path] = []

    def _loop(_app: object, _root: Path, dirs: list[Path], *_rest: object) -> None:
        watched.extend(dirs)

    with patch.object(file_watcher, "_watch_loop", _loop):
        file_watcher.start_file_watcher(_App(), root)  # type: ignore[arg-type]  # a stand-in app
    return watched


def test_on_the_monorepo_the_tui_watches_the_two_projects_scan_paths(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    root = monorepo_checkout(tmp_path)

    with caplog.at_level(logging.INFO, logger="beadloom.tui.file_watcher"):
        watched = _start(root)

    assert [path.relative_to(root).as_posix() for path in watched] == [
        ".beadloom/_graph",
        "docs",
        "backend/src",
        "frontend/src",
    ]
    assert caplog.messages[0] == (
        "4 path(s) watched: .beadloom/_graph, docs, backend/src, frontend/src"
    )


def test_a_project_with_nothing_to_watch_says_so(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    from beadloom.tui import file_watcher

    with caplog.at_level(logging.INFO, logger="beadloom.tui.file_watcher"):
        worker = file_watcher.start_file_watcher(_App(), tmp_path)  # type: ignore[arg-type]

    assert worker is None
    assert caplog.messages[0] == "0 path(s) watched: none; the file watcher is disabled"
