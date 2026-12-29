"""Restart and contention properties of a private authority journal."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING

import pytest

from beadloom.infrastructure.work_host.journal import Journal, JournalError, Request

if TYPE_CHECKING:
    from pathlib import Path


def _request() -> Request:
    return Request("request-01", "ORD-17", "owner", 0, '{"action":"test"}')


def test_inspection_is_not_a_reservation_and_open_never_recreates_a_missing_store(
    tmp_path: Path,
) -> None:
    path = tmp_path.resolve() / "private"
    with pytest.raises(JournalError), Journal(path, "shop", "one").locked():
        pytest.fail("missing store was accepted")
    assert not path.exists()
    ledger = Journal.initialise(path, "shop", "one")
    with ledger.locked() as tx:
        assert tx.read("ORD-17").version == 0
        assert tx.pending("ORD-17") is None
    with closing(sqlite3.connect(path / "journal.db")) as db:
        assert db.execute("SELECT count(*) FROM items").fetchone() == (0,)
    with pytest.raises(JournalError):
        Journal.initialise(path, "shop", "one")
    assert (path / "journal.db").stat().st_mode & 0o077 == 0


@pytest.mark.parametrize(("project", "epoch"), [("other", "one"), ("shop", "retired")])
def test_identity_is_verified_before_journal_reads(
    tmp_path: Path, project: str, epoch: str
) -> None:
    path = tmp_path.resolve() / "private"
    Journal.initialise(path, "shop", "one")
    with (
        pytest.raises(JournalError, match="authority_mismatch"),
        Journal(path, project, epoch).locked(),
    ):
        pytest.fail("wrong authority")


def test_pending_intent_survives_restart_but_no_version_is_published_early(tmp_path: Path) -> None:
    path = tmp_path.resolve() / "private"
    ledger = Journal.initialise(path, "shop", "one")
    request = _request()
    with ledger.locked() as tx:
        operation = tx.reserve(request, ("graph", "active"))
        tx.confirm(request.id, "graph", "graph-1")
        with pytest.raises(JournalError, match="incomplete_effects"):
            tx.commit(request, '{"done":true}', "receipt", authorise=lambda: True)
    reopened = Journal(path, "shop", "one")
    with reopened.locked() as tx:
        assert tx.read(request.key).version == 0
        pending = tx.pending(request.key)
        assert pending is not None and pending.request == request
        assert pending.token == operation.token
        assert pending.effects == (("graph", "graph-1"), ("active", None))
        with pytest.raises(JournalError, match="effect_conflict"):
            tx.confirm(request.id, "graph", "different")
        with pytest.raises(JournalError, match="item_busy"):
            tx.reserve(Request("new", request.key, "owner", 0, "{}"), ())
        tx.confirm(request.id, "active", "row-1")
        tx.commit(request, '{"done":true}', "receipt", authorise=lambda: True)
    with reopened.locked() as tx:
        assert tx.pending(request.key) is None
        assert tx.read(request.key).version == 1
        assert tx.read(request.key).payload == '{"done":true}'
        assert tx.find(request).receipt == "receipt"
        with pytest.raises(JournalError, match="stale_version"):
            tx.reserve(Request("next", request.key, "owner", 0, "{}"), ())


def test_a_request_id_is_bound_to_actor_and_exact_intent(tmp_path: Path) -> None:
    ledger = Journal.initialise(tmp_path.resolve() / "private", "shop", "one")
    req = _request()
    with ledger.locked() as tx:
        tx.reserve(req, ())
        tx.commit(req, "{}", "result", authorise=lambda: True)
        for other in [
            Request(req.id, req.key, "other", 0, req.intent),
            Request(req.id, req.key, req.principal, 0, "{}"),
            Request(req.id, "OTHER", req.principal, 0, req.intent),
            Request(req.id, req.key, req.principal, 2, req.intent),
        ]:
            with pytest.raises(JournalError, match="intent_mismatch"):
                tx.find(other)


def test_second_coordinator_cannot_open_the_same_project_during_an_effect(tmp_path: Path) -> None:
    root = tmp_path.resolve() / "private"
    first = Journal.initialise(root, "shop", "one")
    other = Journal(root, "shop", "one")
    with first.locked() as tx:
        tx.reserve(_request(), ("one",))
        with pytest.raises(JournalError, match="authority_busy"), other.locked():
            pytest.fail("second coordinator was admitted")
        with closing(sqlite3.connect(root / "journal.db", timeout=0)) as db:
            db.execute("BEGIN IMMEDIATE")
            db.rollback()
    with other.locked() as tx:
        assert tx.pending("ORD-17").request == _request()


def test_unknown_destination_never_replays_a_write(tmp_path: Path) -> None:
    ledger = Journal.initialise(tmp_path.resolve() / "private", "shop", "one")
    with ledger.locked() as tx:
        with pytest.raises(JournalError, match="outcome_unknown"):
            tx.recover(
                _request(),
                ("graph",),
                authorise=lambda: True,
                observe=lambda *_: None,
                write=lambda *_: pytest.fail("ambiguous replay"),
            )
        assert tx.pending("ORD-17") is not None
        assert tx.read("ORD-17").version == 0


def test_a_confirmed_effect_is_not_repeated_when_its_acknowledgement_was_lost(
    tmp_path: Path,
) -> None:
    store = tmp_path.resolve() / "private"
    ledger = Journal.initialise(store, "shop", "one")
    writes = []

    def perform(token, name):
        writes.append((token, name))
        if name == "graph":
            raise ConnectionError("response lost")

    def observe(token, name):
        from beadloom.infrastructure.work_host.journal import ABSENT

        return "checked-" + name if (token, name) in writes else ABSENT

    with ledger.locked() as tx, pytest.raises(ConnectionError):
        tx.recover(
            _request(), ("graph", "row"), authorise=lambda: True, observe=observe, write=perform
        )
    with Journal(store, "shop", "one").locked() as tx:
        op = tx.recover(
            _request(), ("graph", "row"), authorise=lambda: True, observe=observe, write=perform
        )
        assert op.effects == (("graph", "checked-graph"), ("row", "checked-row"))
        tx.commit(_request(), "{}", "done", authorise=lambda: True)
    assert writes == [(op.token, "graph"), (op.token, "row")]


def test_revoked_permission_after_readback_prevents_publication(tmp_path: Path) -> None:
    ledger = Journal.initialise(tmp_path.resolve() / "private", "shop", "one")
    with ledger.locked() as tx:
        with pytest.raises(JournalError, match="not_authorised"):
            tx.recover(
                _request(),
                ("graph",),
                authorise=lambda: False,
                observe=lambda *_: "ok",
                write=lambda *_: pytest.fail("must refuse before reservation"),
            )
        assert tx.pending("ORD-17") is None
        assert tx.read("ORD-17").version == 0


def test_a_failed_decision_transaction_has_neither_reservation_nor_receipt(tmp_path: Path) -> None:
    ledger = Journal.initialise(tmp_path.resolve() / "private", "shop", "one")
    with ledger.locked() as tx:
        with pytest.raises(JournalError, match="not_pending"):
            tx.publish(_request(), "{}", "")
        assert tx.find(_request()) is None
        assert tx.read("ORD-17").version == 0


def test_an_effect_observed_before_revocation_cannot_commit_afterwards(tmp_path: Path) -> None:
    ledger = Journal.initialise(tmp_path.resolve() / "authority", "shop", "one")
    with ledger.locked() as tx:
        req = _request()
        tx.reserve(req, ("row",))
        tx.confirm(req.id, "row", "verified")
        with pytest.raises(JournalError, match="not_authorised"):
            tx.commit(req, "{}", "receipt", authorise=lambda: False)
        assert tx.read(req.key).version == 0
        assert tx.pending(req.key) is not None


def test_real_process_exit_after_effect_recovers_only_the_missing_destination(
    tmp_path: Path,
) -> None:
    import subprocess
    import sys

    from beadloom.infrastructure.work_host.journal import ABSENT

    root = tmp_path.resolve()
    directory = root / "private"
    ledger = Journal.initialise(directory, "shop", "one")
    child = """
import os,sys
from pathlib import Path
from beadloom.infrastructure.work_host.journal import Journal, Request, ABSENT
base = Path(sys.argv[1])
def write(token,name):
    with (base / name).open('x',encoding='utf-8') as stream:
        stream.write(token)
        stream.flush()
        os.fsync(stream.fileno())
    os._exit(37)
with Journal(base/'private','shop','one').locked() as tx:
    tx.recover(Request('crash','ORD-17','owner',0,'{}'),('graph','active'),
               authorise=lambda:True,observe=lambda *_:ABSENT,write=write)
"""
    proc = subprocess.run(  # noqa: S603 - self-contained fixture with an isolated store
        [sys.executable, "-c", child, str(root)],
        cwd=root,
        timeout=15,
        capture_output=True,
        check=False,
    )
    assert proc.returncode == 37, proc.stderr

    def observe(token, name):
        path = root / name
        if not path.exists():
            return ABSENT
        return "ack-" + name if path.read_text(encoding="utf-8") == token else None

    writes = []

    def write(token, name):
        writes.append(name)
        with (root / name).open("x", encoding="utf-8") as stream:
            stream.write(token)

    with ledger.locked() as tx:
        in_flight = tx.pending("ORD-17")
        assert in_flight is not None and in_flight.effects == (("graph", None), ("active", None))
        assert tx.read("ORD-17").version == 0
        tx.recover(
            in_flight.request,
            ("graph", "active"),
            authorise=lambda: True,
            observe=observe,
            write=write,
        )
        assert writes == ["active"]
        tx.commit(in_flight.request, "{}", "recovered", authorise=lambda: True)
        assert tx.read("ORD-17").version == 1


def test_previously_confirmed_external_bytes_cannot_disappear(tmp_path: Path) -> None:
    from beadloom.infrastructure.work_host.journal import ABSENT

    ledger = Journal.initialise(tmp_path.resolve() / "authority", "shop", "one")
    with ledger.locked() as tx:
        req = _request()
        tx.reserve(req, ("row",))
        tx.confirm(req.id, "row", "verified")
        with pytest.raises(JournalError, match="effect_conflict"):
            tx.recover(
                req,
                ("row",),
                authorise=lambda: True,
                observe=lambda *_: ABSENT,
                write=lambda *_: pytest.fail("the row was deleted"),
            )
        assert tx.read(req.key).version == 0


def test_a_journal_with_relaxed_permissions_refuses_access(tmp_path: Path) -> None:
    store = Journal.initialise(tmp_path.resolve() / "authority", "shop", "one")
    (store.directory / "journal.db").chmod(0o640)
    with pytest.raises(JournalError, match="unsafe_store"), store.locked():
        pytest.fail("the group can read private material")


def test_a_database_missing_from_an_existing_store_is_not_recreated(tmp_path: Path) -> None:
    store = Journal.initialise(tmp_path.resolve() / "authority", "shop", "one")
    database = store.directory / "journal.db"
    database.rename(store.directory / "previous")
    with pytest.raises(JournalError), store.locked():
        pytest.fail("the old state is unavailable")
    assert not database.exists()
