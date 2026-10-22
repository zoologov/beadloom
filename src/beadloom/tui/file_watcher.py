# beadloom:service=tui
"""File watcher Worker for the TUI — detects source changes and posts ReindexNeeded.

Uses ``watchfiles`` (optional) to monitor the paths ``beadloom watch`` monitors: the graph
directory, the docs directory and the scan paths the index reads, chosen and filtered by the
application watcher's functions (BDL-UX #377).  Falls back gracefully when the library is not
installed.
"""

from __future__ import annotations

import importlib.util
import logging
import threading
from typing import TYPE_CHECKING

from textual.message import Message
from textual.worker import Worker, WorkerCancelled, get_current_worker

# The application watcher's paths, first line and filter, so the two watchers watch one set of
# paths and keep one set of changes (BDL-UX #377). This module kept a filter of its own and
# watched the graph's node sources, a population neither the index nor `beadloom watch` reads.
from beadloom.application.watcher import filter_relevant, watched_paths, watched_paths_line

if TYPE_CHECKING:
    from pathlib import Path

    from textual.app import App

logger = logging.getLogger(__name__)

# Default debounce window (milliseconds) — matches application watcher.
DEFAULT_DEBOUNCE_MS: int = 500


# ---------------------------------------------------------------------------
# Custom messages
# ---------------------------------------------------------------------------


class ReindexNeeded(Message):
    """Posted when source files change and reindex is recommended."""

    def __init__(self, changed_paths: list[str]) -> None:
        self.changed_paths = changed_paths
        super().__init__()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _has_watchfiles() -> bool:
    """Return True if the ``watchfiles`` package is importable."""
    return importlib.util.find_spec("watchfiles") is not None


# ---------------------------------------------------------------------------
# Worker entry-point (run in a thread via Textual Worker)
# ---------------------------------------------------------------------------


def _watch_loop(
    app: App[None],
    project_root: Path,
    watch_dirs: list[Path],
    debounce_ms: int,
    stop_event: threading.Event,
) -> None:
    """Blocking watch loop executed inside a Textual Worker thread.

    Posts :class:`ReindexNeeded` to *app* whenever relevant files change.
    Exits cleanly when *stop_event* is set or the worker is cancelled.
    """
    from watchfiles import watch

    worker = get_current_worker()

    try:
        for batch in watch(
            *watch_dirs,
            debounce=debounce_ms,
            step=100,
            stop_event=stop_event,
        ):
            if worker.is_cancelled or stop_event.is_set():
                return

            changed = [path for _change, path in filter_relevant(batch, project_root)]
            if not changed:
                continue

            logger.info(
                "File watcher detected %d change(s): %s",
                len(changed),
                ", ".join(changed[:5]),
            )
            try:
                app.post_message(ReindexNeeded(changed))
            except RuntimeError:
                logger.debug(
                    "File watcher: RuntimeError posting message (interpreter shutdown)"
                )
                return
    except WorkerCancelled:
        return


# ---------------------------------------------------------------------------
# Public API — called from BeadloomApp
# ---------------------------------------------------------------------------


def start_file_watcher(
    app: App[None],
    project_root: Path,
    *,
    debounce_ms: int = DEFAULT_DEBOUNCE_MS,
) -> Worker[None] | None:
    """Start the file-watcher Worker, or return ``None`` if watchfiles is missing.

    Parameters
    ----------
    app:
        The Textual application instance (used to post messages and run workers).
    project_root:
        Project root directory. The paths watched are the application watcher's
        :func:`~beadloom.application.watcher.watched_paths`, named in the first log line.
    debounce_ms:
        Debounce window in milliseconds.

    Returns
    -------
    The ``Worker`` instance if started, or ``None`` on graceful fallback.
    """
    if not _has_watchfiles():
        logger.warning(
            "watchfiles is not installed — file watcher disabled. "
            "Install with: pip install beadloom[tui]"
        )
        return None

    watch_dirs = watched_paths(project_root)
    line = watched_paths_line(project_root, watch_dirs)
    if not watch_dirs:
        logger.warning("%s; the file watcher is disabled", line)
        return None

    logger.info("%s", line)

    stop_event = threading.Event()

    def _run() -> None:
        _watch_loop(app, project_root, watch_dirs, debounce_ms, stop_event)

    worker: Worker[None] = app.run_worker(
        _run,
        name="file-watcher",
        exclusive=True,
        thread=True,
    )
    # Attach stop_event to worker so app can signal clean shutdown
    worker._stop_event = stop_event  # type: ignore[attr-defined]
    return worker
