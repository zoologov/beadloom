"""Run one least-privilege process on the offline network."""

from __future__ import annotations

import hmac
import json
import logging
import os
import subprocess
import sys
import threading
import time
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import psycopg
from cryptography.fernet import Fernet, InvalidToken

from beadloom.application.work.tracker import TrackerError

from . import checks, forge
from .common import LIMIT, active, audit, demand, settings, transaction, write_once
from .protocol import delivery, digest, encode

FAILURES = (
    OSError,
    ValueError,
    TypeError,
    KeyError,
    psycopg.Error,
    HTTPException,
    TrackerError,
    subprocess.SubprocessError,
    InvalidToken,
)


def ingest(cfg, raw, headers):
    key = delivery(cfg["hook"], cfg["scope"]["head"], raw, headers)
    stamp = digest(raw)
    with transaction(cfg, lock=False) as db:
        inserted = db.execute(
            "INSERT INTO deliveries(id,digest) VALUES (%s,%s) ON CONFLICT DO NOTHING", (key, stamp)
        ).rowcount
        if not inserted:
            row = db.execute("SELECT digest FROM deliveries WHERE id=%s", (key,)).fetchone()
            demand(row["digest"] == stamp, "delivery_conflict")
        else:
            audit(db, "received", 0)
        return {"queued": bool(inserted)}


def evidence(cfg, path, body):
    gen = body["generation"]
    demand(type(gen) is int and str(gen) in cfg["approved"], "unknown_generation")
    with transaction(cfg) as db:
        state = active(db)
        if path == "/revoke":
            demand(gen == state["generation"], "wrong_generation")
            if state["active"]:
                db.execute("UPDATE registry SET active=false WHERE id=1")
                audit(db, "revoked", gen)
            return {"revoked": gen}
        kind = path[1:]
        demand(kind in ("certificate", "current"), "unknown_document")
        data = encode(body["data"])
        stamp = digest(data)
        if kind == "current":
            demand(hmac.compare_digest(cfg["approved"][str(gen)], stamp), "unexpected_approval")
        else:
            demand(stamp == cfg["certificates"][str(gen)], "unexpected_certificate")
        demand(
            gen >= state["generation"] and (gen != state["generation"] or state["active"]),
            "stale_generation",
        )
        pointer = Path("/objects") / stamp
        box = Fernet(cfg["encryption"].encode())
        if pointer.exists():
            demand(box.decrypt(pointer.read_bytes()) == data, "bad_object")
        else:
            write_once(pointer, box.encrypt(data))
        db.execute(
            "INSERT INTO objects VALUES (%s,%s,%s) ON CONFLICT DO NOTHING", (gen, kind, stamp)
        )
        rows = db.execute("SELECT kind,digest FROM objects WHERE generation=%s", (gen,)).fetchall()
        found = {r["kind"]: r["digest"] for r in rows}
        demand(found[kind] == stamp, "generation_conflict")
        if len(found) == 2 and gen > state["generation"]:
            demand(state["active"] is False, "revoke_first")
            db.execute("UPDATE registry SET generation=%s,active=true WHERE id=1", (gen,))
            audit(db, "promoted", gen)
        return {"generation": gen, "promoted": len(found) == 2}


def handle(cfg, path, raw, headers):
    role = cfg["role"]
    if path == "/health" and raw is None:
        return {"up": True}
    if role == "receiver" and path == "/hook" and raw:
        return ingest(cfg, raw, headers)
    token = headers.get("Authorization", "").removeprefix("Bearer ")
    if role == "forge":
        return forge.dispatch(cfg, path, json.loads(raw) if raw else None, token)
    if role == "evidence" and raw:
        secret = cfg["writer" if path == "/certificate" else "review"]
        if hmac.compare_digest(token, secret):
            return evidence(cfg, path, json.loads(raw))
    if (
        role in ("gate", "integration")
        and raw
        and path == "/decide"
        and hmac.compare_digest(token, cfg["request"])
    ):
        return checks.decide(cfg, json.loads(raw).get("ticket"))
    raise PermissionError


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def serve(self):
        try:
            self.connection.settimeout(4)
            count = int(self.headers.get("Content-Length", "0"))
            demand(0 <= count <= LIMIT, "invalid_length")
            raw = self.rfile.read(count) if self.command == "POST" else None
            result = handle(self.server.cfg, self.path, raw, self.headers)
            status = 200
        except ConnectionAbortedError:
            self.close_connection = True
            return
        except PermissionError:
            status, result = 403, {"error": "forbidden"}
        except (psycopg.Error, OSError, HTTPException):
            status, result = 503, {"error": "unavailable"}
        except FAILURES:
            status, result = 409, {"error": "refused"}
        payload = encode(result)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    do_GET = serve  # noqa: N815 - BaseHTTPRequestHandler protocol
    do_POST = serve  # noqa: N815 - BaseHTTPRequestHandler protocol


def worker(cfg, step):
    failed = False
    while True:
        try:
            step(cfg)
            if failed:
                logging.info("service recovered")
            failed = False
        except FAILURES as exc:
            if not failed:
                logging.warning("work blocked %s", type(exc).__name__)
            failed = True
        time.sleep(0.35 if not failed else 1)


def main():
    os.umask(0o077)
    cfg = settings()
    role = cfg["role"]
    demand(role == sys.argv[1], "role_mismatch")
    if role == "forge":
        forge.initialise(cfg)
    service = HTTPServer(("0.0.0.0", 8080), Handler)  # noqa: S104 - internal network, no published ports
    service.cfg = cfg
    if role in ("verifier", "publisher"):
        threading.Thread(target=service.serve_forever, daemon=True).start()
        worker(cfg, checks.issue if role == "verifier" else checks.publish)
    else:
        service.serve_forever()


if __name__ == "__main__":
    main()
