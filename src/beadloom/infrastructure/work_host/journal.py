"""Durable project intent and effects, separate from the rebuildable index."""
# beadloom:domain=infrastructure
# beadloom:component=work-host

from __future__ import annotations

import hashlib
import json
import os
import secrets
import sqlite3
import stat
from contextlib import closing, contextmanager
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

if os.name == "posix":
    import fcntl

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Mapping
    from pathlib import Path


class Absent(Enum):
    """Only a positive absence observation permits the writer to run."""

    VERIFIED = "absent"


ABSENT = Absent.VERIFIED


class JournalError(RuntimeError):
    """A failed precondition or unavailable authority store."""


@dataclass(frozen=True)
class Request:
    id: str
    key: str
    principal: str
    version: int
    intent: str


@dataclass(frozen=True)
class State:
    version: int
    payload: str


@dataclass(frozen=True)
class JournalSeal:
    """Commitment to a completed item, its project records and any imported epoch."""

    sequence: int
    records: int
    requests: int
    effects: int
    digest: str


@dataclass(frozen=True)
class Operation:
    request: Request
    token: str
    effects: tuple[tuple[str, str | None], ...]
    receipt: str | None


_SCHEMA = """
CREATE TABLE authority (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
    project TEXT NOT NULL, epoch TEXT NOT NULL, conversion TEXT, manifest TEXT,
    CHECK((conversion IS NULL) = (manifest IS NULL))
);
CREATE TABLE items (
    item TEXT PRIMARY KEY, version INTEGER NOT NULL CHECK(version>=0), payload TEXT NOT NULL
);
CREATE TABLE requests (
    request_id TEXT PRIMARY KEY, item TEXT NOT NULL REFERENCES items(item),
    principal TEXT NOT NULL, expected INTEGER NOT NULL, intent TEXT NOT NULL,
    token TEXT NOT NULL UNIQUE, receipt TEXT
);
CREATE UNIQUE INDEX pending_item ON requests(item) WHERE receipt IS NULL;
CREATE TABLE effects (
    request_id TEXT NOT NULL REFERENCES requests(request_id),
    position INTEGER NOT NULL, name TEXT NOT NULL, evidence TEXT,
    PRIMARY KEY(request_id,name), UNIQUE(request_id,position)
);
PRAGMA user_version=2;
"""


def _manifest(payloads: Mapping[str, str]) -> str:
    """Bind the complete ordered import before its first item can be written."""
    data = json.dumps(tuple(payloads.items()), separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def _private(path: Path, *, directory: bool = False) -> None:
    try:
        info = path.lstat()
        expected = stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode)
        if (
            not expected
            or path.resolve(strict=True) != path
            or info.st_mode & 0o077
            or not hasattr(os, "geteuid")
            or info.st_uid != os.geteuid()
            or (not directory and info.st_nlink != 1)
        ):
            raise JournalError("unsafe_store")
    except OSError as exc:
        raise JournalError("unavailable_store") from exc


@dataclass(frozen=True)
class Journal:
    directory: Path
    project: str
    epoch: str

    @classmethod
    def initialise(
        cls,
        directory: Path,
        project: str,
        epoch: str,
        *,
        conversion: tuple[str, Mapping[str, str]] | None = None,
    ) -> Journal:
        """Explicit first installation only. Never replace or repair a live store."""
        if not project.strip() or not epoch.strip() or os.name != "posix":
            raise JournalError("invalid_authority")
        instance = cls(directory, project, epoch)
        try:
            if directory.parent.resolve(strict=True) != directory.parent:
                raise JournalError("unsafe_store")
            directory.mkdir(mode=0o700)
            _private(directory, directory=True)
            database = directory / "journal.db"
            database.touch(mode=0o600, exist_ok=False)
            (directory / "writer.lock").touch(mode=0o600, exist_ok=False)
            with closing(sqlite3.connect(database)) as conn, conn:
                conn.executescript(_SCHEMA)
                approval, manifest = (
                    (conversion[0], _manifest(conversion[1])) if conversion else (None, None)
                )
                conn.execute(
                    "INSERT INTO authority VALUES (1,?,?,?,?)",
                    (project, epoch, approval, manifest),
                )
        except (OSError, sqlite3.Error) as exc:
            raise JournalError("initialisation_failed") from exc
        return instance

    @contextmanager
    def _connection(self) -> Iterator[tuple[sqlite3.Connection, str | None]]:
        """Keep the host lock across local effects, with short SQLite transactions."""
        if os.name != "posix":
            raise JournalError("unsupported_lock")
        database = self.directory / "journal.db"
        lock = self.directory / "writer.lock"
        _private(self.directory, directory=True)
        _private(lock)
        _private(database)
        with lock.open("rb") as handle:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise JournalError("authority_busy") from exc
            try:
                with closing(
                    sqlite3.connect(
                        database.as_uri() + "?mode=rw",
                        uri=True,
                        isolation_level="IMMEDIATE",
                        timeout=1,
                    )
                ) as db:
                    db.execute("PRAGMA foreign_keys=ON")
                    db.execute("PRAGMA synchronous=FULL")
                    version = db.execute("PRAGMA user_version").fetchone()
                    if version not in ((1,), (2,)):
                        raise JournalError("unsupported_store")
                    identity = db.execute(
                        "SELECT project,epoch FROM authority WHERE singleton=1"
                    ).fetchone()
                    if identity != (self.project, self.epoch):
                        raise JournalError("authority_mismatch")
                    if version == (2,):
                        conversion = db.execute(
                            "SELECT conversion FROM authority WHERE singleton=1"
                        ).fetchone()
                    else:
                        # The first format carried the digest only in the published item.
                        conversion = db.execute(
                            "SELECT payload FROM items WHERE item='@publication'"
                        ).fetchone()
                    yield db, conversion[0] if conversion else None
            except sqlite3.Error as exc:
                raise JournalError("unavailable_store") from exc

    @contextmanager
    def locked(self) -> Iterator[Operations]:
        """A staged or retired epoch must never serve ordinary requests."""
        with self._connection() as (db, conversion):
            tx = Operations(db, self)
            if conversion is not None:
                self._require_phase("active", conversion)
                if tx.read("@publication") != State(1, conversion):
                    raise JournalError("not_active")
            yield tx

    def _require_phase(self, phase: str, conversion: str) -> None:
        state_path = self.directory.parent / "state.json"
        _private(self.directory.parent, directory=True)
        _private(state_path)
        try:
            state = json.loads(state_path.read_bytes())
        except (OSError, ValueError) as exc:
            raise JournalError("not_active") from exc
        if not isinstance(state, dict) or (
            state.get("phase"),
            state.get("project"),
            state.get("epoch"),
            state.get("approved"),
            state.get("version"),
        ) != (phase, self.project, self.epoch, conversion, 1):
            raise JournalError("not_active")

    def stage_conversion(self, approved: str, payloads: Mapping[str, str]) -> None:
        """Complete only the approved import, never granting a general writer."""
        with self._connection() as (db, conversion):
            if not approved or conversion != approved or "@publication" in payloads:
                raise JournalError("conversion_mismatch")
            self._require_phase("staged", approved)
            tx = Operations(db, self)
            expected = {**payloads, "@publication": approved}
            manifest = db.execute("SELECT manifest FROM authority WHERE singleton=1").fetchone()
            existing = {key for (key,) in db.execute("SELECT item FROM items")}
            requests = db.execute("SELECT count(*) FROM requests").fetchone()
            if (
                "@project-records" not in payloads
                or manifest != (_manifest(payloads),)
                or existing != set(tuple(expected)[: len(existing)])
                or requests != (len(existing),)
                or db.execute("SELECT 1 FROM effects LIMIT 1").fetchone()
            ):
                raise JournalError("conversion_mismatch")
            for key, body in expected.items():
                prefix = "migration/" + self.epoch + "/"
                name = "publication/" + self.epoch if key == "@publication" else prefix + key
                request = Request(name, key, "migration", 0, approved)
                if key not in existing:
                    self._require_phase("staged", approved)
                    tx.publish(request, body, approved)
                prior = tx.find(request)
                if not prior or prior.receipt != approved or tx.read(key) != State(1, body):
                    raise JournalError("conversion_mismatch")


class Operations:
    """Only valid inside Journal.locked(). All returned values are detached."""

    def __init__(self, db: sqlite3.Connection, journal: Journal) -> None:
        self._db = db
        self.journal = journal

    def recorded(self, key: str, principal: str, request_id: str) -> Operation | None:
        """Find the original version and reservation for a writer-owned projection."""
        prior = self._lookup(request_id)
        if prior and (prior.request.key != key or prior.request.principal != principal):
            raise JournalError("intent_mismatch")
        return prior

    def read(self, key: str) -> State:
        row = self._db.execute("SELECT version,payload FROM items WHERE item=?", (key,)).fetchone()
        return State(*row) if row else State(0, "{}")

    def seal(self, key: str) -> JournalSeal:
        """Validate all relevant history under the existing exclusive writer lock.

        Include private request tokens in the digest, never in the exported result.
        No authorisation follows from the digest alone. The verifier must have an
        independently enrolled, current commitment from this epoch.
        """
        return self._seal(key, self.read(key))

    def verify_prefix(self, op: Operation, before: str, expected: JournalSeal) -> None:
        """Check the signed history immediately before a known pending or committed request.

        Include all other item operations and every project record. The
        caller must also verify the exact effect of this final operation.
        """
        req = op.request
        current = self.read(req.key)
        if (
            self.find(req) != op
            or current.version != req.version + int(op.receipt is not None)
            or (op.receipt is None and current.payload != before)
            or self._seal(req.key, State(req.version, before), req) != expected
        ):
            raise JournalError("journal_changed")

    def _seal(self, key: str, item_state: State, last: Request | None = None) -> JournalSeal:
        if not key or key.startswith("@"):
            raise JournalError("invalid_item")
        chain = hashlib.sha256(b"beadloom-journal-v1\0")

        def append(*values: object) -> None:
            part = json.dumps(values, separators=(",", ":"), allow_nan=False).encode()
            chain.update(len(part).to_bytes(8, "big"))
            chain.update(part)

        append(self.journal.project, self.journal.epoch, key)
        requests = effects = 0
        for item in (key, "@project-records", "@publication"):
            state = item_state if item == key else self.read(item)
            if not state.version and item != "@publication":
                raise JournalError("missing_history")
            append(item, state.version, state.payload)
            rows = self._db.execute(
                "SELECT request_id,expected,principal,intent,token,receipt FROM requests "
                "WHERE item=? ORDER BY expected",
                (item,),
            )
            sequence = 0
            for entry in rows:
                request_id, expected, principal, intent, token, receipt = entry
                if (
                    last is not None
                    and item == key
                    and expected == state.version
                    and Request(request_id, item, principal, expected, intent) == last
                ):
                    continue
                if expected != sequence or not all(
                    (request_id, principal, intent, token, receipt)
                ):
                    raise JournalError("incomplete_history")
                append("request", *entry)
                sequence += 1
                requests += 1
                steps = self._db.execute(
                    "SELECT position,name,evidence FROM effects "
                    "WHERE request_id=? ORDER BY position",
                    (request_id,),
                )
                for position, step in enumerate(steps):
                    if step[0] != position or not step[1] or not step[2]:
                        raise JournalError("incomplete_effects")
                    append("effect", *step)
                    effects += 1
            if sequence != state.version:
                raise JournalError("discontinuous_history")
        return JournalSeal(
            item_state.version,
            self.read("@project-records").version,
            requests,
            effects,
            "sha256:" + chain.hexdigest(),
        )

    def _lookup(self, request_id: str) -> Operation | None:
        row = self._db.execute(
            "SELECT item,principal,expected,intent,token,receipt FROM requests WHERE request_id=?",
            (request_id,),
        ).fetchone()
        if not row:
            return None
        steps = self._db.execute(
            "SELECT position,name,evidence FROM effects WHERE request_id=? ORDER BY position",
            (request_id,),
        )
        effects: list[tuple[str, str | None]] = []
        for position, name, evidence in steps:
            if position != len(effects):
                raise JournalError("incomplete_effects")
            effects.append((name, evidence))
        return Operation(Request(request_id, *row[:4]), row[4], tuple(effects), row[5])

    def find(self, request: Request) -> Operation | None:
        entry = self._lookup(request.id)
        if entry and entry.request != request:
            raise JournalError("intent_mismatch")
        return entry

    def pending(self, key: str) -> Operation | None:
        row = self._db.execute(
            "SELECT request_id FROM requests WHERE item=? AND receipt IS NULL", (key,)
        ).fetchone()
        return self._lookup(row[0]) if row else None

    def reserve(self, request: Request, steps: tuple[str, ...]) -> Operation:
        with self._db:
            return self._reserve(request, steps)

    def _reserve(self, request: Request, steps: tuple[str, ...]) -> Operation:
        prior = self.find(request)
        if prior:
            if tuple(name for name, _ in prior.effects) != steps:
                raise JournalError("intent_mismatch")
            return prior
        if self.pending(request.key):
            raise JournalError("item_busy")
        if self.read(request.key).version != request.version:
            raise JournalError("stale_version")
        if (
            not request.id
            or not request.key
            or not request.principal
            or len(set(steps)) != len(steps)
        ):
            raise JournalError("invalid_request")
        token = secrets.token_hex(32)
        self._db.execute(
            "INSERT OR IGNORE INTO items(item,version,payload) VALUES (?,0,'{}')",
            (request.key,),
        )
        self._db.execute(
            "INSERT INTO requests VALUES (?,?,?,?,?,?,NULL)",
            (
                request.id,
                request.key,
                request.principal,
                request.version,
                request.intent,
                token,
            ),
        )
        self._db.executemany(
            "INSERT INTO effects VALUES (?,?,?,NULL)",
            ((request.id, i, name) for i, name in enumerate(steps)),
        )
        return Operation(request, token, tuple((name, None) for name in steps), None)

    def recover(
        self,
        request: Request,
        steps: tuple[str, ...],
        *,
        authorise: Callable[[], bool],
        observe: Callable[[str, str], str | Absent | None],
        write: Callable[[str, str], None],
    ) -> Operation:
        """Reconcile one ordered outbox. Call under the exclusive host lock.

        The observer verifies the destination and operation marker independently.
        None denotes uncertainty. Only ABSENT permits a new effect. The callback
        must rule out a still-running earlier writer before returning ABSENT.
        """
        if authorise() is not True:
            raise JournalError("not_authorised")
        operation = self.reserve(request, steps)
        if operation.receipt is not None:
            return operation
        for name, prior in operation.effects:
            if authorise() is not True:
                raise JournalError("not_authorised")
            seen = observe(operation.token, name)
            if seen is ABSENT:
                if prior is not None:
                    raise JournalError("effect_conflict")
                if authorise() is not True:
                    raise JournalError("not_authorised")
                write(operation.token, name)
                seen = observe(operation.token, name)
            if not isinstance(seen, str) or not seen.strip():
                raise JournalError("outcome_unknown")
            if authorise() is not True:
                raise JournalError("not_authorised")
            self.confirm(request.id, name, seen)
        current = self.find(request)
        if current is None:
            raise JournalError("not_pending")
        return current

    def confirm(self, request_id: str, name: str, evidence: str) -> None:
        if not evidence.strip():
            raise JournalError("missing_evidence")
        entry = self._lookup(request_id)
        if entry is None or entry.receipt is not None:
            raise JournalError("not_pending")
        for step, value in entry.effects:
            if name == step:
                if value is not None and value != evidence:
                    raise JournalError("effect_conflict")
                with self._db:
                    self._db.execute(
                        "UPDATE effects SET evidence=? WHERE request_id=? AND name=?",
                        (evidence, request_id, name),
                    )
                return
            if value is None:
                raise JournalError("incomplete_effects")
        raise JournalError("unknown_effect")

    def commit(
        self, request: Request, payload: str, receipt: str, *, authorise: Callable[[], bool]
    ) -> None:
        """Obtain fresh permission after external read-back, outside the transaction."""
        if authorise() is not True:
            raise JournalError("not_authorised")
        with self._db:
            self._commit(request, payload, receipt)

    def _commit(self, request: Request, payload: str, receipt: str) -> None:
        entry = self.find(request)
        if entry is None or entry.receipt is not None or not receipt:
            raise JournalError("not_pending")
        if any(value is None for _, value in entry.effects):
            raise JournalError("incomplete_effects")
        result = self._db.execute(
            "UPDATE items SET version=version+1,payload=? WHERE item=? AND version=?",
            (payload, request.key, request.version),
        )
        if result.rowcount != 1:
            raise JournalError("stale_version")
        self._db.execute("UPDATE requests SET receipt=? WHERE request_id=?", (receipt, request.id))

    def publish(self, request: Request, payload: str, receipt: str) -> None:
        """Record a journal-only decision and its result in the same transaction."""
        with self._db:
            self._reserve(request, ())
            self._commit(request, payload, receipt)
