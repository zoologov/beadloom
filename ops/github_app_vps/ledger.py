"""Encrypted, append-only evidence generations and crash-recoverable worker state."""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import time
from contextlib import closing
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from .events import APP, INSTALLATION, PRIMARY, RID, require

DOMAIN = b"beadloom-owner-evidence-v1\0" if PRIMARY else b"beadloom-ord17-evidence-v1\0"


def canonical(data: object) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def keys() -> tuple[str, str, str]:
    key = Ed25519PrivateKey.generate()
    return (
        Fernet.generate_key().decode(),
        key.private_bytes_raw().hex(),
        key.public_key().public_bytes_raw().hex(),
    )


def seal(data: dict, key: str, signing: str) -> dict[str, str]:
    body = Fernet(key.encode()).encrypt(canonical(data))
    private = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(signing))
    return {"blob": body.decode(), "sig": private.sign(DOMAIN + body).hex()}


def _scope(data: dict) -> None:
    if PRIMARY:
        from .primary import scope

        scope(data)
        return
    require(
        (data["repository"], data["installation"], data["app"]) == (RID, INSTALLATION, APP),
        "target",
    )
    require(type(data["number"]) is int and data["number"] > 0, "pr")
    require(type(data["version"]) is int and 0 < data["version"] < 2**63, "version")
    require(type(data["active"]) is bool and type(data["expires"]) is int, "lifetime")
    target = data["current"]["target"]
    for field in ("project", "key", "epoch", "policy"):
        require(target[field] == data["binding"][field], "binding")
    for field, ref in (("base", "base"), ("head", "candidate")):
        require(
            re.fullmatch(r"[a-f0-9]{40}", data[field]) and target[ref] == "git:" + data[field],
            "revision",
        )


class Ledger:
    def __init__(self, home: Path, key: str, public: str):
        self.home = home
        self.box = Fernet(key.encode())
        self.public = Ed25519PublicKey.from_public_bytes(bytes.fromhex(public))
        with closing(self.connect()) as db, db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS evidence(
                pr INTEGER NOT NULL, version INTEGER NOT NULL, fingerprint TEXT NOT NULL,
                envelope BLOB NOT NULL, created INTEGER NOT NULL,
                PRIMARY KEY(pr,version)
            );
            CREATE TABLE IF NOT EXISTS watches(
                pr INTEGER PRIMARY KEY, due INTEGER NOT NULL, last_state TEXT,
                attempts INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS audit(
                id INTEGER PRIMARY KEY AUTOINCREMENT, pr INTEGER NOT NULL, at INTEGER NOT NULL,
                event TEXT NOT NULL, details TEXT NOT NULL
            );
            """)

    def connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.home / "registry.sqlite3", timeout=3)
        db.execute("PRAGMA synchronous=FULL")
        db.row_factory = sqlite3.Row
        return db

    def _open(self, envelope: dict) -> dict:
        try:
            require(set(envelope) == {"blob", "sig"}, "shape")
            body = envelope["blob"].encode("ascii")
            require(len(body) <= 4 * 1024 * 1024, "oversize")
            self.public.verify(bytes.fromhex(envelope["sig"]), DOMAIN + body)
            data = json.loads(self.box.decrypt(body))
            _scope(data)
            return data
        except (
            KeyError,
            AttributeError,
            TypeError,
            InvalidToken,
            InvalidSignature,
            RecursionError,
        ) as exc:
            raise ValueError("invalid_evidence") from exc

    def accept(self, envelope: dict, *, now: int, expected_number=None) -> bool:
        data = self._open(envelope)
        number, version = data["number"], data["version"]
        require(expected_number is None or expected_number == number, "wrong_pr_file")
        require(not data["active"] or now < data["expires"], "expired")
        stamp = hashlib.sha256(canonical(data)).hexdigest()
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            last = db.execute(
                "SELECT version,fingerprint FROM evidence WHERE pr=? "
                "ORDER BY version DESC LIMIT 1",
                (number,),
            ).fetchone()
            if last:
                require(version >= last["version"], "rollback")
                if version == last["version"]:
                    require(stamp == last["fingerprint"], "conflict")
                    return False
            db.execute(
                "INSERT INTO evidence VALUES (?,?,?,?,?)",
                (number, version, stamp, canonical(envelope), now),
            )
            db.execute("UPDATE watches SET due=0 WHERE pr=?", (number,))
            db.execute(
                "INSERT INTO audit(pr,at,event,details) VALUES (?,?,?,?)",
                (number, now, "promoted" if data["active"] else "revoked", str(version)),
            )
            return True

    def latest(self, number: int) -> dict | None:
        with closing(self.connect()) as db:
            row = db.execute(
                "SELECT * FROM evidence WHERE pr=? ORDER BY version DESC LIMIT 1", (number,)
            ).fetchone()
        if not row:
            return None
        value = self._open(json.loads(row["envelope"]))
        require(
            value["number"] == number
            and value["version"] == row["version"]
            and hashlib.sha256(canonical(value)).hexdigest() == row["fingerprint"],
            "corrupt",
        )
        return value

    def current(self, number: int, *, now: int) -> dict | None:
        value = self.latest(number)
        return value if value and now < value["expires"] else None

    def log(self, number: int, event: str, details: str = "") -> None:
        with closing(self.connect()) as db, db:
            db.execute(
                "INSERT INTO audit(pr,at,event,details) VALUES (?,unixepoch(),?,?)",
                (number, event, details),
            )

    def schedule(self, number: int) -> None:
        with closing(self.connect()) as db, db:
            if number:
                db.execute(
                    "INSERT INTO watches(pr,due) VALUES (?,0) ON CONFLICT(pr) DO UPDATE SET due=0",
                    (number,),
                )
            else:
                # Global deliveries invalidate active decisions, not every historical PR.
                # A targeted event or periodic discovery still wakes a reopened PR.
                db.execute("UPDATE watches SET due=0 WHERE last_state IS NOT 'closed'")

    def next_pr(self) -> int | None:
        with closing(self.connect()) as db:
            row = db.execute(
                "SELECT pr FROM watches WHERE due<=unixepoch() ORDER BY due,pr LIMIT 1"
            ).fetchone()
        return row["pr"] if row else None

    def reschedule(self, number: int, state: str, delay: int) -> None:
        with closing(self.connect()) as db, db:
            db.execute(
                "UPDATE watches SET last_state=?,attempts=attempts+1,due=? WHERE pr=?",
                (state, int(time.time()) + delay, number),
            )
