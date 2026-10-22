"""Steps for `services/tui/the_sync_panel_shows_a_locked_index_as_not_read.feature`.

BDL-083 S4, ``beadloom-8rc9``. The terminal dashboard runs under Textual's pilot over a
project of one node. The dashboard opens its own connection in WAL mode, and in WAL mode an
exclusive writer does not block a reader, so the lock cannot be taken on the file the app
opened. The locked scenario therefore hands the app's sync provider a connection to a second
index held the way ``tests/support/locked_index.py`` holds one — a rollback journal under an
exclusive transaction, read by a connection that does not wait — and leaves everything else
the app's own. What each step reads is the text the widgets render, as the operator sees it.
"""

from __future__ import annotations

import asyncio
import contextlib
import re
import sqlite3
from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.infrastructure.db import create_schema
from tests.support.locked_index import locked_index, reader_of

#: The dashboard is the `tui` extra; a job that does not sync it skips this module.
pytest.importorskip("textual")

from textual.widgets import Label

from beadloom.tui.app import BeadloomApp
from beadloom.tui.widgets.status_bar import StatusBarWidget

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../services/tui/the_sync_panel_shows_a_locked_index_as_not_read.feature")

#: A count of stale things, as every surface printed one over the lock.
_A_STALE_COUNT = re.compile(r"\d+ (stale pair|node\(s\) with a stale pair)")

#: The terminal size the dashboard is run in; wide enough that no label is cut.
_SIZE = (200, 60)


def _project(root: Path, *, without: str | None = None) -> Path:
    """A project of one node with an index, *without* one table when it names one."""
    db_path = root / ".beadloom" / "beadloom.db"
    db_path.parent.mkdir(parents=True)
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        create_schema(conn)
        conn.execute("INSERT INTO nodes (ref_id, kind, summary) VALUES ('app', 'service', 'A')")
        if without is not None:
            conn.execute(f"DROP TABLE {without}")  # a step-owned table name, never input
        conn.commit()
    return root


async def _sync_check(root: Path, sync_conn: sqlite3.Connection | None) -> dict[str, str]:
    """Press `s` on the dashboard over *root*; return the notification, bar and header."""
    app = BeadloomApp(root / ".beadloom" / "beadloom.db", root, no_watch=True)
    seen: dict[str, str] = {}
    async with app.run_test(size=_SIZE) as pilot:
        await pilot.pause()
        if sync_conn is not None:
            assert app.sync_provider is not None
            app.sync_provider.conn = sync_conn
        await pilot.press("s")
        await pilot.pause()
        seen["notification"] = app.screen.query_one(StatusBarWidget).last_action
        app.screen.refresh_all_widgets()  # type: ignore[attr-defined] - the dashboard's own
        await pilot.pause()
        seen["status"] = app.screen.query_one(StatusBarWidget).render().plain
        await pilot.press("3")
        await pilot.pause()
        seen["header"] = str(app.screen.query_one("#doc-status-header", Label).render())
        await pilot.press("q")
    return seen


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"tmp": tmp_path}


@given("a project whose index the dashboard's sync check finds held locked by another connection")
def _locked(world: dict[str, Any]) -> None:
    world["root"] = _project(world["tmp"] / "project")
    world["locked"] = world["tmp"] / "locked" / "beadloom.db"


@given("a project whose index holds no sync table")
def _no_sync_table(world: dict[str, Any]) -> None:
    world["root"] = _project(world["tmp"] / "project", without="sync_state")


@when("sync-check is run from the terminal dashboard and its screens are read")
def _run(world: dict[str, Any]) -> None:
    locked = world.get("locked")
    if locked is None:
        world["seen"] = asyncio.run(_sync_check(world["root"], None))
        return
    with locked_index(locked) as db_path, contextlib.closing(reader_of(db_path)) as conn:
        world["seen"] = asyncio.run(_sync_check(world["root"], conn))


@then(parsers.parse('the notification reads "{message}"'))
def _notification(world: dict[str, Any], message: str) -> None:
    assert world["seen"]["notification"] == message, world["seen"]


@then(parsers.parse('the status bar reads "{phrase}"'))
def _status_bar(world: dict[str, Any], phrase: str) -> None:
    assert f"  {phrase}  |" in world["seen"]["status"], world["seen"]["status"]


@then(parsers.parse('the doc-status header reads "{phrase}"'))
def _header(world: dict[str, Any], phrase: str) -> None:
    assert f", {phrase}, " in world["seen"]["header"], world["seen"]["header"]


@then("no surface reads a stale count")
def _no_count(world: dict[str, Any]) -> None:
    counts = {name: text for name, text in world["seen"].items() if _A_STALE_COUNT.search(text)}
    assert counts == {}, counts
