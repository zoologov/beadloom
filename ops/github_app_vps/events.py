"""Verify the exact HTTP body, then queue only a repository-bound hint."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

REPO = "zoologov/beadloom-545-lab-96003ee5"
RID = 1501004300
INSTALLATION = 194171932
APP = 6270967
WORKFLOW = 458261549
CHECK = "beadloom/workflow"
MAX = 1024 * 1024

PROFILE = os.environ.get("BEADLOOM_APP_PROFILE", "sandbox")
if PROFILE not in ("primary", "sandbox"):
    raise ValueError("unrecognised_app_profile")
PRIMARY = PROFILE == "primary"
SERVICE = "beadloom-main" if PRIMARY else "beadloom545"
if PRIMARY:
    from . import primary

    REPO, RID, INSTALLATION = primary.REPO, primary.RID, primary.INSTALLATION
    APP, WORKFLOW = primary.APP, primary.WORKFLOW


def require(condition: object, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def _db(folder: Path) -> sqlite3.Connection:
    db = sqlite3.connect(folder / "inbox.sqlite3", timeout=2)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA synchronous=FULL")
    db.execute("""CREATE TABLE IF NOT EXISTS events (
        id TEXT PRIMARY KEY, digest TEXT NOT NULL, kind TEXT NOT NULL, pr INTEGER NOT NULL,
        sha TEXT NOT NULL, received INTEGER NOT NULL DEFAULT (unixepoch()), done INTEGER
    )""")
    return db


def accept(
    folder: Path, secret: bytes, kind: str, delivery: str, signature: str, body: bytes
) -> str:
    require(secret and 0 < len(body) <= MAX, "size")
    expected = "sha256=" + hmac.digest(secret, body, "sha256").hex()
    require(signature.isascii() and hmac.compare_digest(expected, signature), "signature")
    require(re.fullmatch(r"[a-zA-Z0-9-]{1,80}", delivery), "delivery")
    try:
        raw = json.loads(body)
        if PRIMARY and kind == "ping":
            require(raw["hook"]["app_id"] == APP, "wrong_ping")
            return "ping"
        if PRIMARY:
            require(raw["installation"]["id"] == INSTALLATION, "installation")
            if kind in ("installation", "installation_repositories"):
                require(raw["installation"]["app_id"] == APP, "wrong_app")
                return "acknowledged"
        repo = raw["repository"]
        require(repo["id"] == RID and repo["full_name"] == REPO, "repository")
        # A repository webhook need not include installation. Resolve it via the App API.
        if "installation" in raw:
            require(raw["installation"]["id"] == INSTALLATION, "installation")
        if PRIMARY and kind == "workflow_run":
            run = raw["workflow_run"]
            if run["workflow_id"] != WORKFLOW or run["event"] != "pull_request":
                return "ignored"
            number, sha = 0, run["head_sha"]
        elif kind == "pull_request":
            pr = raw["pull_request"]
            number = raw["number"]
            require(
                type(number) is int and 0 < number <= 2147483647 and pr["number"] == number, "pr"
            )
            require(pr["base"]["ref"] == "main" and pr["base"]["repo"]["id"] == RID, "base")
            require(pr["head"]["repo"]["id"] == RID, "fork")
            sha = pr["head"]["sha"]
            if raw["action"] not in (
                "opened",
                "reopened",
                "synchronize",
                "edited",
                "ready_for_review",
                "converted_to_draft",
                "closed",
            ):
                return "ignored"
        elif kind == "push":
            if raw["ref"] != "refs/heads/main":
                return "ignored"
            number, sha = 0, raw["after"]
        elif kind == "ping":
            number, sha = 0, ""
        else:
            raise ValueError("event")
        require(kind == "ping" or re.fullmatch(r"[0-9a-f]{40}", sha), "head")
    except (TypeError, KeyError, AttributeError, RecursionError) as exc:
        raise ValueError("shape") from exc
    stamp = hashlib.sha256(body).hexdigest()
    with closing(_db(folder)) as db, db:
        row = db.execute(
            "INSERT INTO events(id,digest,kind,pr,sha) VALUES (?,?,?,?,?) "
            "ON CONFLICT(id) DO NOTHING",
            (delivery, stamp, kind, number, sha),
        )
        if row.rowcount:
            return "queued"
        prior = db.execute("SELECT digest,kind FROM events WHERE id=?", (delivery,)).fetchone()
        require(prior["digest"] == stamp and prior["kind"] == kind, "collision")
        return "duplicate"


def pending(folder: Path) -> list[dict]:
    with closing(_db(folder)) as db:
        return [
            dict(row)
            for row in db.execute(
                "SELECT id,kind,pr,sha,received FROM events "
                "WHERE done IS NULL ORDER BY rowid LIMIT 20"
            )
        ]


def ack(folder: Path, delivery: str) -> None:
    with closing(_db(folder)) as db, db:
        db.execute("UPDATE events SET done=unixepoch() WHERE id=? AND done IS NULL", (delivery,))
