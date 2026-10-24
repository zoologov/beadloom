"""Steps of `application/site-generation/the_doctor_card_names_a_check_not_run.feature`.

BDL-083 S4, ``beadloom-zw6d`` (BDL-UX #384). The monorepo fixture is indexed by the real
``reindex``, its ``sync_state`` table is rewritten without the ``code_path`` column the
source-coverage check reads (a shape ``beadloom-vvxy``'s scenarios use), and the dashboard data
is built by the real ``build_dashboard_data`` over that index. Doctor's own closing line is taken
from ``doctor_summary`` over a run of the same checks, so the card is held against the sentence
``beadloom doctor`` and the Gate print. Nothing is mocked.

BDL-UX #387, ``beadloom-2hd2``: one ``file_index`` path rewritten with a backslash beside a
``code_imports`` table without its ``file_path`` column, so the separator check runs in part.
That index stops ``build_dashboard_data`` at lint, so those scenarios take doctor's figures and
the card from the data builder's own ``_doctor_metrics`` and ``_doctor_card`` over the index.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.doctor import doctor_summary, run_checks
from beadloom.application.site.dashboard import (
    _doctor_card,
    _doctor_metrics,
    build_dashboard_data,
)
from beadloom.infrastructure.db import open_db
from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/site-generation/the_doctor_card_names_a_check_not_run.feature")

#: The pair table without the code-path column the source-coverage check reads.
_PAIR_TABLE_WITHOUT_CODE_PATH = (
    "DROP TABLE sync_state",
    "CREATE TABLE sync_state (id INTEGER PRIMARY KEY, doc_path TEXT, ref_id TEXT, "
    "code_hash_at_sync TEXT, doc_hash_at_sync TEXT, synced_at TEXT, status TEXT, "
    "symbols_hash TEXT DEFAULT '')",
)


#: The code-import table without the path column the separator check reads.
_IMPORT_TABLE_WITHOUT_PATH = (
    "DROP TABLE code_imports",
    "CREATE TABLE code_imports (id INTEGER PRIMARY KEY, line_number INTEGER, "
    "import_path TEXT, resolved_ref_id TEXT, file_hash TEXT)",
)

#: One path of the file index written as an older version wrote it on Windows.
_ONE_PATH_WITH_A_BACKSLASH = (
    "UPDATE file_index SET path = replace(path, '/', '\\') "
    "WHERE path = (SELECT min(path) FROM file_index WHERE instr(path, '/') > 0)",
)


@pytest.fixture
def state() -> dict[str, Any]:
    return {}


@given("the monorepo fixture indexed")
def _indexed(tmp_path: Path, state: dict[str, Any]) -> None:
    root = shipped_monorepo_checkout(tmp_path)
    result = CliRunner().invoke(main, ["reindex", "--project", str(root)])
    assert result.exit_code == 0, result.output
    state["root"] = root


@given("its pair table rewritten without the code_path column")
def _without_code_path(state: dict[str, Any]) -> None:
    _rewrite(state, _PAIR_TABLE_WITHOUT_CODE_PATH)


@given("its code-import table rewritten without the file_path column")
def _without_import_path(state: dict[str, Any]) -> None:
    _rewrite(state, _IMPORT_TABLE_WITHOUT_PATH)


@given("its file index holding one path written with a backslash")
def _backslash(state: dict[str, Any]) -> None:
    _rewrite(state, _ONE_PATH_WITH_A_BACKSLASH)


def _rewrite(state: dict[str, Any], statements: tuple[str, ...]) -> None:
    with closing(sqlite3.connect(state["root"] / ".beadloom" / "beadloom.db")) as conn:
        for statement in statements:
            conn.execute(statement)
        conn.commit()


@when("the dashboard data is built from the index")
def _built(state: dict[str, Any]) -> None:
    root: Path = state["root"]
    with closing(open_db(root / ".beadloom" / "beadloom.db")) as conn:
        state["data"] = build_dashboard_data(conn, project_root=root)
        state["summary"] = doctor_summary(run_checks(conn, project_root=root))


@when("doctor's figures and the Doctor card are built from the index")
def _figures_and_card(state: dict[str, Any]) -> None:
    root: Path = state["root"]
    with closing(open_db(root / ".beadloom" / "beadloom.db")) as conn:
        figures = _doctor_metrics(conn, root)
        state["summary"] = doctor_summary(run_checks(conn, project_root=root))
    state["data"] = {"doctor": figures, "status_cards": [_doctor_card(figures)]}


def _doctor(state: dict[str, Any]) -> dict[str, Any]:
    section: dict[str, Any] = state["data"]["doctor"]
    return section


def _card(state: dict[str, Any]) -> dict[str, Any]:
    cards = [c for c in state["data"]["status_cards"] if c["group"] == "doctor"]
    assert len(cards) == 1, state["data"]["status_cards"]
    card: dict[str, Any] = cards[0]
    return card


@then(parsers.parse('the doctor section counts {count:d} checks not run, named "{names}"'))
def _counts(state: dict[str, Any], count: int, names: str) -> None:
    assert _doctor(state).get("not_run") == count, _doctor(state)
    assert _doctor(state).get("not_run_checks") == names.split(", "), _doctor(state)


@then("the doctor section counts no check not run")
def _counts_none(state: dict[str, Any]) -> None:
    assert _doctor(state).get("not_run") == 0, _doctor(state)
    assert _doctor(state).get("not_run_checks") == [], _doctor(state)


@then(parsers.parse('the doctor section counts {count:d} checks partly run, named "{names}"'))
def _counts_partly(state: dict[str, Any], count: int, names: str) -> None:
    assert _doctor(state).get("partly_run") == count, _doctor(state)
    assert _doctor(state).get("partly_run_checks") == names.split(", "), _doctor(state)


@then("the doctor section counts no check partly run")
def _counts_none_partly(state: dict[str, Any]) -> None:
    assert _doctor(state).get("partly_run") == 0, _doctor(state)
    assert _doctor(state).get("partly_run_checks") == [], _doctor(state)


@then(parsers.parse("the doctor section counts {count:d} rows not run by severity"))
def _by_severity(state: dict[str, Any], count: int) -> None:
    assert _doctor(state)["by_severity"].get("not_run") == count, _doctor(state)


@then(parsers.parse('the Doctor card reads status "{status}" and value "{value}"'))
def _card_reads(state: dict[str, Any], status: str, value: str) -> None:
    card = _card(state)

    assert (card["status"], card["value"]) == (status, value), card


@then(parsers.parse('the Doctor card\'s detail reads "{detail}"'))
def _card_detail(state: dict[str, Any], detail: str) -> None:
    assert _card(state)["detail"] == detail, _card(state)


@then(parsers.parse('doctor\'s own closing line over the same index names "{clause}"'))
def _closing_line(state: dict[str, Any], clause: str) -> None:
    assert clause in state["summary"], state["summary"]
