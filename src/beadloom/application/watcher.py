"""File watcher: auto-reindex on file changes."""

# beadloom:domain=application

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING

from beadloom.infrastructure.doc_roots import resolve_docs_dir
from beadloom.infrastructure.scan_paths import CODE_EXTENSIONS, resolve_scan_paths

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

DEFAULT_DEBOUNCE_MS = 500

#: The graph's YAML and the documents: a change to either can move the index, beside its code.
_GRAPH_AND_DOCUMENT_EXTENSIONS = frozenset({".yml", ".yaml", ".md"})

#: The extensions a change to which starts a reindex: the index's one list of code
#: extensions (BDL-UX #376), beside the graph and the documents. A list kept here named seven
#: of the index's code extensions, so an edit to a ``.vue`` or a ``.kt`` file started none.
#: The TUI's file watcher reads it through :func:`filter_relevant`.
WATCH_EXTENSIONS = CODE_EXTENSIONS | _GRAPH_AND_DOCUMENT_EXTENSIONS


def watched_paths(project_root: Path) -> list[Path]:
    """The directories both watchers watch: the paths the index reads, those on disk.

    The graph directory, the docs directory and every scan path ``.beadloom/config.yml``
    names, in that order, each once. A path that is not a directory on disk is not watched.
    The watcher watched four fixed folders, ``docs``, ``src``, ``lib`` and ``app``, until
    BDL-UX #377, and so watched no code folder of a project whose code lives under
    ``frontend/`` and ``backend/``.
    """
    candidates = [
        project_root / ".beadloom" / "_graph",
        project_root / resolve_docs_dir(project_root),
        *(project_root / scan_path for scan_path in resolve_scan_paths(project_root)),
    ]
    paths: list[Path] = []
    for candidate in candidates:
        if candidate.is_dir() and candidate not in paths:
            paths.append(candidate)
    return paths


def _spelled(path: Path, project_root: Path) -> str:
    """*path* as the configuration spells it: project-relative, or as given when outside."""
    try:
        return path.relative_to(project_root).as_posix()
    except ValueError:
        return path.as_posix()


def watched_paths_line(project_root: Path, paths: list[Path]) -> str:
    """The watchers' first line: how many paths they watch and which, zero included."""
    names = ", ".join(_spelled(path, project_root) for path in paths)
    return f"{len(paths)} path(s) watched: {names or 'none'}"


def _is_graph_file(path_str: str, project_root: Path) -> bool:
    """Check if *path_str* is inside the ``.beadloom/_graph/`` directory."""
    graph_prefix = str(project_root / ".beadloom" / "_graph") + "/"
    return path_str.startswith(graph_prefix)


def _is_hidden(rel: Path) -> bool:
    """Whether a directory of *rel* is hidden; ``.beadloom`` is not."""
    return any(part.startswith(".") and part != ".beadloom" for part in rel.parts[:-1])


def filter_relevant(
    changes: Iterable[tuple[object, str]],
    project_root: Path,
) -> list[tuple[object, str]]:
    """The changes that start a reindex: the one filter both watchers read (BDL-UX #377).

    A change is kept when its file has a watched extension, lies under *project_root* and in
    no hidden directory but ``.beadloom``, and is not a temporary file (a name starting with
    ``~`` or ending with ``.tmp``).
    """
    result: list[tuple[object, str]] = []
    for change_type, path_str in changes:
        p = Path(path_str)
        if p.name.startswith("~") or p.name.endswith(".tmp"):
            continue
        if p.suffix not in WATCH_EXTENSIONS:
            continue
        try:
            rel = p.relative_to(project_root)
        except ValueError:
            continue
        if _is_hidden(rel):
            continue
        result.append((change_type, path_str))
    return result


def _format_time() -> str:
    """Return current time as ``HH:MM:SS`` string."""
    return datetime.now(tz=timezone.utc).strftime("%H:%M:%S")


@dataclass(frozen=True)
class WatchEvent:
    """A single watch event after filtering and debounce."""

    files_changed: int
    is_graph_change: bool
    reindex_type: str  # "full" | "incremental"


def watch(
    project_root: Path,
    debounce_ms: int = DEFAULT_DEBOUNCE_MS,
    callback: Callable[[WatchEvent], None] | None = None,
) -> None:
    """Watch project files and auto-reindex on changes.

    Monitors the graph directory, the docs directory and the scan paths
    (:func:`watched_paths`), and names them in its first line.
    Graph changes trigger full reindex; other changes trigger incremental.

    Requires ``watchfiles`` (optional dependency).
    """
    from rich.console import Console
    from watchfiles import watch as fs_watch

    console = Console()

    watch_paths = watched_paths(project_root)
    console.print(watched_paths_line(project_root, watch_paths), markup=False, soft_wrap=True)
    if not watch_paths:
        return

    console.print(f"[dim]Debounce: {debounce_ms}ms  |  Press Ctrl+C to stop[/dim]")
    console.print()

    try:
        for batch in fs_watch(
            *watch_paths,
            debounce=debounce_ms,
        ):
            relevant = filter_relevant(batch, project_root)
            if not relevant:
                continue

            graph_changed = any(_is_graph_file(path_str, project_root) for _, path_str in relevant)

            if graph_changed:
                from beadloom.application.reindex import reindex as do_reindex

                do_reindex(project_root)
                reindex_type = "full"
            else:
                from beadloom.application.reindex import incremental_reindex

                incremental_reindex(project_root)
                reindex_type = "incremental"

            timestamp = _format_time()
            console.print(
                f"[dim]{timestamp}[/dim] "
                f"[green]{reindex_type} reindex[/green] "
                f"({len(relevant)} file{'s' if len(relevant) != 1 else ''} changed)"
            )

            if callback is not None:
                event = WatchEvent(
                    files_changed=len(relevant),
                    is_graph_change=graph_changed,
                    reindex_type=reindex_type,
                )
                callback(event)

    except KeyboardInterrupt:
        console.print("\n[yellow]Watch stopped.[/yellow]")
