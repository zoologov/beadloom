"""Steps for `application/watcher/an_edit_to_any_file_the_index_reads_starts_a_reindex.feature`.

BDL-083 S4, BDL-UX #376 (`beadloom-gzla`). The real `watch` runs over a project written to
disk, with the real reindex behind it. The one stand-in is the file-system event source:
`watchfiles.watch` is replaced by one batch holding the edit the scenario names, which is the
input the watcher reads and the one thing a test cannot produce on time without a sleep.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.watcher import WatchEvent, watch

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

watchfiles = pytest.importorskip("watchfiles")

scenarios(
    "../../../application/watcher/an_edit_to_any_file_the_index_reads_starts_a_reindex.feature"
)

#: The change kind ``watchfiles`` reports for an edited file.
_MODIFIED = 2


@pytest.fixture
def state() -> dict[str, Any]:
    return {}


@given(parsers.parse('a project whose source folder holds "{rel}"'))
def _project(tmp_path: Path, state: dict[str, Any], rel: str) -> None:
    root = tmp_path / "project"
    graph = root / ".beadloom" / "_graph"
    graph.mkdir(parents=True)
    (graph / "graph.yml").write_text("nodes: []\n", encoding="utf-8")
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x\n", encoding="utf-8")
    state["root"] = root


@when(parsers.parse('the watcher sees "{rel}" change'))
def _sees(state: dict[str, Any], rel: str, monkeypatch: pytest.MonkeyPatch) -> None:
    root: Path = state["root"]
    batch = {(_MODIFIED, str(root / rel))}

    def _one_batch(*_paths: object, **_options: object) -> Iterator[set[tuple[int, str]]]:
        yield batch

    monkeypatch.setattr(watchfiles, "watch", _one_batch)
    events: list[WatchEvent] = []
    watch(root, debounce_ms=1, callback=events.append)
    state["events"] = events


@then(parsers.parse("the watcher runs one incremental reindex over {count:d} file"))
def _one_reindex(state: dict[str, Any], count: int) -> None:
    assert state["events"] == [
        WatchEvent(files_changed=count, is_graph_change=False, reindex_type="incremental")
    ]


@then("the watcher runs no reindex")
def _no_reindex(state: dict[str, Any]) -> None:
    assert state["events"] == []
