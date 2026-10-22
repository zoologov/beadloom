"""One filter and one list of watched paths serve both watchers (BDL-UX #377).

BDL-083 S4, ``beadloom-ywff``. ``beadloom watch`` and the TUI's file watcher kept two copies of
one filter, ``application/watcher._filter_relevant`` and ``tui/file_watcher._filter_paths``,
and two ways of choosing what to watch: four fixed folders in one, the graph's node sources in
the other, and the scan paths the index reads in neither. The first test reads the source tree
and fails while more than one function filters a change by the watched extensions; the others
pin the TUI to the application's functions by identity.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

import beadloom

_SOURCE = Path(beadloom.__file__).parent


def _names_the_watched_extensions(function: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    return any(
        (isinstance(node, ast.Name) and node.id.endswith("WATCH_EXTENSIONS"))
        or (isinstance(node, ast.Attribute) and node.attr.endswith("WATCH_EXTENSIONS"))
        for node in ast.walk(function)
    )


def _filters(path: Path) -> list[str]:
    """Each function in *path* that reads the watched extensions: a filter of changes."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [
        f"{path.relative_to(_SOURCE).as_posix()}:{node.name}"
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and _names_the_watched_extensions(node)
    ]


def test_one_function_filters_a_change_by_the_watched_extensions() -> None:
    filters = [found for path in sorted(_SOURCE.rglob("*.py")) for found in _filters(path)]

    assert filters == ["application/watcher.py:filter_relevant"]


def test_the_tui_filters_through_the_application_filter() -> None:
    pytest.importorskip("textual")
    from beadloom.application import watcher
    from beadloom.tui import file_watcher

    assert getattr(file_watcher, "filter_relevant", None) is getattr(
        watcher, "filter_relevant", object()
    )
    assert not hasattr(file_watcher, "_filter_paths")


def test_the_tui_watches_the_application_paths() -> None:
    pytest.importorskip("textual")
    from beadloom.application import watcher
    from beadloom.tui import file_watcher

    assert getattr(file_watcher, "watched_paths", None) is getattr(
        watcher, "watched_paths", object()
    )
    assert not hasattr(file_watcher, "_collect_watch_dirs")
