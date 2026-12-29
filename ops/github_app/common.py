"""Shared, bounded HTTP and transaction primitives for the isolated lab."""

from __future__ import annotations

import json
import os
import time
from contextlib import contextmanager
from http.client import HTTPConnection
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from .protocol import encode

PRIVATE = Path("/run/private")
LIMIT = 2 * 1024 * 1024


def settings():
    return json.loads((PRIVATE / "config.json").read_bytes())


def demand(condition, reason):
    if not condition:
        raise ValueError(reason)


def write_once(path, data):
    """Make a content-addressed file durable before committing its pointer."""
    if path.exists():
        demand(path.read_bytes() == data, "object_conflict")
        return
    temp = path.with_suffix(".pending")
    with temp.open("wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    Path(temp).replace(path)
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


@contextmanager
def transaction(cfg, *, lock=True):
    with psycopg.connect(
        host="db",
        dbname="lab",
        user=cfg["role"],
        password=cfg["db"],
        row_factory=dict_row,
        connect_timeout=3,
        options="-c statement_timeout=6000 -c idle_in_transaction_session_timeout=45000",
    ) as db:
        if lock:
            # One protected PR. Promotion, revocation, publication and integration serialise.
            db.execute("SELECT pg_advisory_xact_lock(54517)")
        yield db


def audit(db, event, generation):
    db.execute("INSERT INTO audit(event,generation) VALUES (%s,%s)", (event, generation))


def active(db):
    return db.execute("SELECT generation, active FROM registry WHERE id=1").fetchone()


def request(service, path, *, data=None, headers=None, token=None, timeout=5):
    conn = HTTPConnection(service, 8080, timeout=timeout)
    body = data if data is None or isinstance(data, bytes) else encode(data)
    fields = dict(headers or {})
    if token:
        fields["Authorization"] = "Bearer " + token
    try:
        conn.request("GET" if body is None else "POST", path, body, fields)
        response = conn.getresponse()
        raw = response.read(LIMIT + 1)
        demand(len(raw) <= LIMIT, "response_size")
        return response.status, json.loads(raw)
    finally:
        conn.close()


def forge(cfg, path, body=None):
    status, result = request("forge", path, data=body, token=cfg["forge"])
    demand(status == 200, "forge_refused")
    return result


def timestamp():
    return int(time.time())
