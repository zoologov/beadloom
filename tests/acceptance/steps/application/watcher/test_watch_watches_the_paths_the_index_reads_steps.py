"""Steps for `application/watcher/watch_watches_the_paths_the_index_reads.feature`.

BDL-083 S4, BDL-UX #377 (`beadloom-ywff`). The real `watch` runs over the monorepo fixture
checked out to disk, with the real reindex behind it. The one stand-in is the file-system
event source: `watchfiles.watch` is replaced by a source that reports a change only when it
lies under one of the paths it was asked to watch, which is what the real one does, so a path
the watcher does not watch produces no event here either.

The fixture is copied from the checkout the package under test ships from, as the other
monorepo scenarios copy theirs: ``tests.support.monorepo_fixture`` finds this repository's
root when it is imported, and a copied suite has none.
"""

from __future__ import annotations

import shutil
from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.watcher import WatchEvent, watch
from tests.support.package_under_test import SHIPPED_FROM

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

watchfiles = pytest.importorskip("watchfiles")

scenarios("../../../application/watcher/watch_watches_the_paths_the_index_reads.feature")

#: The change kind ``watchfiles`` reports for an edited file.
_MODIFIED = 2


@pytest.fixture
def state() -> dict[str, Any]:
    return {}


def _source_reporting(
    changed: Path | None,
) -> object:
    """An event source that reports *changed* only when it lies under a watched path."""

    def _source(*paths: Path, **_options: object) -> Iterator[set[tuple[int, str]]]:
        if changed is not None and any(changed.is_relative_to(path) for path in paths):
            yield {(_MODIFIED, str(changed))}

    return _source


def _run_watch(
    root: Path, changed: Path | None, monkeypatch: pytest.MonkeyPatch
) -> list[WatchEvent]:
    monkeypatch.setattr(watchfiles, "watch", _source_reporting(changed))
    events: list[WatchEvent] = []
    watch(root, debounce_ms=1, callback=events.append)
    return events


@given("the monorepo fixture")
def _monorepo(tmp_path: Path, state: dict[str, Any]) -> None:
    root = tmp_path / "metrics-desk"
    shutil.copytree(SHIPPED_FROM / "tests" / "fixtures" / "monorepo", root)
    state["root"] = root


@given("a project with no graph directory, no docs directory and no scan path on disk")
def _empty_project(tmp_path: Path, state: dict[str, Any]) -> None:
    root = tmp_path / "project"
    root.mkdir()
    state["root"] = root


@when("the watcher starts")
def _starts(
    state: dict[str, Any], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _run_watch(state["root"], None, monkeypatch)
    state["output"] = capsys.readouterr().out


@when(parsers.parse('"{rel}" changes while the watcher runs'))
def _changes(state: dict[str, Any], rel: str, monkeypatch: pytest.MonkeyPatch) -> None:
    root: Path = state["root"]
    state["events"] = _run_watch(root, root / rel, monkeypatch)


@then(parsers.parse('its first line reads "{line}"'))
def _first_line(state: dict[str, Any], line: str) -> None:
    assert state["output"].splitlines()[0] == line


@then(parsers.parse("the watcher runs one incremental reindex over {count:d} file"))
def _one_reindex(state: dict[str, Any], count: int) -> None:
    assert state["events"] == [
        WatchEvent(files_changed=count, is_graph_change=False, reindex_type="incremental")
    ]
