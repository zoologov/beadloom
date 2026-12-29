"""Service-owned Unix sockets. Only POST /github is forwarded from a TLS reverse proxy."""
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import hmac
import http.client
import json
import logging
import os
import socket
import socketserver
import sqlite3
import stat
import struct
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .events import MAX, PRIMARY, SERVICE, accept, ack, pending, require
from .github import API, ApiError, confirmed, issue, publish, recover_creation, validate_grant
from .ledger import canonical


def call(role, endpoint, credential, data=None, timeout=12):
    require(role in ("issuer", "publisher", "receiver"), "service")
    directory = Path("/run") / (SERVICE + "-" + role)
    address = directory / "api.sock"
    owner = directory.lstat()
    target = address.lstat()
    require(
        stat.S_ISDIR(owner.st_mode)
        and not owner.st_mode & 0o022
        and stat.S_ISSOCK(target.st_mode)
        and owner.st_uid == target.st_uid,
        "unsafe_socket",
    )
    client = http.client.HTTPConnection("localhost", timeout=timeout)
    try:
        client.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.sock.settimeout(timeout)
        client.sock.connect(str(address))
        option = getattr(socket, "SO_PEERCRED", None)
        if not isinstance(option, int):
            raise AttributeError("SO_PEERCRED")
        peer = client.sock.getsockopt(socket.SOL_SOCKET, option, 12)
        require(struct.unpack("3i", peer)[1] == owner.st_uid, "wrong_peer")
        client.request(
            "POST",
            endpoint,
            canonical(data or {}),
            {"Authorization": "Bearer " + credential, "Content-Type": "application/json"},
        )
        response = client.getresponse()
        result = json.loads(response.read(MAX))
        if response.status != 200:
            raise OSError("service_unavailable")
        return result
    finally:
        client.close()


def access(headers, secret):
    if not secret or not hmac.compare_digest(headers.get("Authorization", ""), "Bearer " + secret):
        raise PermissionError


def receive(home, cfg, path, headers, body):
    if path == "/github":
        signature = headers.get("X-Hub-Signature-256", "")
        if not signature:
            raise PermissionError
        value = accept(
            home,
            cfg["webhook"].encode(),
            headers.get("X-GitHub-Event", ""),
            headers.get("X-GitHub-Delivery", ""),
            signature,
            body,
        )
        return 202, {"state": value}
    access(headers, cfg["queue"])
    if path == "/pending":
        return 200, pending(home)
    if path == "/ack":
        ack(home, json.loads(body)["id"])
        return 200, {"done": True}
    raise PermissionError


class Standby:
    """Keep at most one unauthenticated TLS socket in a serial Unix server."""

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.client = None
        self.until = 0

    def prepare(self, headers, secret):
        access(headers, secret)
        if self.client is not None:
            self.client.close()
            self.client = None
        client = API("")
        try:
            client.connect()
        except OSError:
            client.close()
            raise
        self.client = client
        self.until = self.clock() + 20

    def take(self, token):
        client, self.client = self.client, None
        if client is None:
            return API(token)
        if self.clock() >= self.until:
            client.close()
            return API(token)
        client.token = token
        return client


class _PublicationWitness:
    """Compare GitHub with verified results, never with a newly requested serial."""

    def __init__(self, db, req):
        self.db = db
        self.pr = req["number"]
        self.head = req["head"]
        self.body = req["body"]
        self.generation = req.get("approval_generation")
        db.execute(
            "CREATE TABLE IF NOT EXISTS verified_publications (head TEXT PRIMARY KEY, "
            "pr INTEGER NOT NULL, generation INTEGER NOT NULL, run INTEGER NOT NULL, "
            "body BLOB NOT NULL)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS pending_patches (head TEXT PRIMARY KEY, "
            "pr INTEGER NOT NULL, generation INTEGER, run INTEGER NOT NULL, body BLOB NOT NULL)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS publication_conflicts (pr INTEGER, generation INTEGER, "
            "run INTEGER, expected BLOB, observed BLOB, PRIMARY KEY(pr,generation))"
        )

    def _last(self):
        return self.db.execute(
            "SELECT generation,run,body FROM verified_publications WHERE head=? AND pr=?",
            (self.head, self.pr),
        ).fetchone()

    def _generation(self):
        current = self._last()
        return (
            self.generation
            if self.body["conclusion"] == "success"
            else (current[0] if current else None)
        )

    def record(self, run, generation, body):
        # The caller holds the transaction. An attempt is not evidence until authenticated GET.
        if generation is not None:
            self.db.execute(
                "INSERT OR REPLACE INTO verified_publications VALUES(?,?,?,?,?)",
                (self.head, self.pr, generation, run, body),
            )
        self.db.execute(
            "DELETE FROM pending_patches WHERE head=? AND pr=? AND run=? AND body=?",
            (self.head, self.pr, run, body),
        )

    def observe(self, rows):
        from . import primary

        pending = self.db.execute(
            "SELECT generation,run,body FROM pending_patches WHERE head=? AND pr=?",
            (self.head, self.pr),
        ).fetchone()
        if pending:
            generation, run, body = pending
            matches = [row for row in rows if row["name"].casefold() == primary.CHECK.casefold()]
            if (
                len(matches) == 1
                and type(matches[0]["id"]) is int
                and matches[0]["id"] == run
                and confirmed(matches[0], json.loads(body))
            ):
                with self.db:
                    self.record(run, generation, body)
                return
        previous = self._last()
        if previous is None:
            return
        generation, run, body = previous
        expected = json.loads(body)
        if not primary.contradicts(
            rows, self.head, run, expected["external_id"], expected["conclusion"]
        ):
            return
        observed = next(row for row in rows if row["name"] == primary.CHECK)
        # Preserve evidence before withdrawal can overwrite the conflicting public row.
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO publication_conflicts VALUES(?,?,?,?,?)",
                (self.pr, generation, run, body, canonical({k: observed[k] for k in expected})),
            )
            self.db.execute(
                "INSERT OR IGNORE INTO disputed_approvals VALUES(?,?,?,?)",
                (self.pr, generation, run, expected["external_id"]),
            )
        require(
            self.body["conclusion"] == "failure" or self.generation > generation,
            "owner_approval_disputed",
        )

    def reserve(self, run, verify):
        encoded = canonical(self.body)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if run is None:
                require(
                    self._last() is None
                    and not self.db.execute(
                        "SELECT 1 FROM known_runs WHERE head=?", (self.head,)
                    ).fetchone(),
                    "workflow_run_changed",
                )
                self.db.execute(
                    "INSERT INTO post_intents VALUES(?,?,?)", (self.head, self.pr, encoded)
                )
            else:
                require(
                    not self.db.execute(
                        "SELECT 1 FROM pending_patches WHERE head=?", (self.head,)
                    ).fetchone(),
                    "patch_pending",
                )
                self.db.execute(
                    "INSERT INTO pending_patches VALUES(?,?,?,?,?)",
                    (self.head, self.pr, self._generation(), run, encoded),
                )
            verify()
        # COMMIT may itself span a deadline. Transport cannot have started here.
        try:
            verify()
        except Exception as exc:
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                self.db.execute(
                    "CREATE TABLE IF NOT EXISTS unsent_posts "
                    "(head TEXT, pr INTEGER, run INTEGER, body BLOB, reason TEXT, at INTEGER)"
                )
                if run is None:
                    deleted = self.db.execute(
                        "DELETE FROM post_intents WHERE head=? AND pr=? AND body=?",
                        (self.head, self.pr, encoded),
                    )
                else:
                    deleted = self.db.execute(
                        "DELETE FROM pending_patches WHERE head=? AND pr=? AND body=? AND run=?",
                        (self.head, self.pr, encoded, run),
                    )
                require(deleted.rowcount == 1, "reservation_changed")
                self.db.execute(
                    "INSERT INTO unsent_posts VALUES(?,?,?,?,?,unixepoch())",
                    (self.head, self.pr, run, encoded, type(exc).__name__),
                )
            raise


def release(home, cfg, packet, *, open_api=API):
    # Bind each version to one decision. Replays below the watermark cannot overwrite a refusal.
    now = int(time.time())
    body = validate_grant(packet, cfg["public"], now=now)
    req = packet["request"]
    pr, version = req["number"], req["version"]
    confirm_run = req.get("confirm_run")
    head = body["head_sha"]
    replay_pending = False
    require(
        type(pr) is int and pr > 0 and type(version) is int and version > 0, "invalid_generation"
    )
    db = sqlite3.connect(home / "publications.sqlite3")
    try:
        with db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS publications (pr INTEGER PRIMARY KEY, "
                "version INTEGER, body BLOB, run INTEGER)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS known_runs (head TEXT PRIMARY KEY, run INTEGER)"
            )
            if PRIMARY:
                db.execute(
                    "CREATE TABLE IF NOT EXISTS post_intents (head TEXT PRIMARY KEY, "
                    "pr INTEGER NOT NULL, body BLOB NOT NULL)"
                )
                db.execute(
                    "CREATE TABLE IF NOT EXISTS write_grants (pr INTEGER PRIMARY KEY, "
                    "version INTEGER NOT NULL, fingerprint TEXT NOT NULL)"
                )
                db.execute(
                    "CREATE TABLE IF NOT EXISTS disputed_approvals (pr INTEGER, "
                    "generation INTEGER, run INTEGER, receipt TEXT, PRIMARY KEY(pr,generation))"
                )
            witness = _PublicationWitness(db, req) if PRIMARY else None
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute(
                "SELECT version,body,run FROM publications WHERE pr=?", (pr,)
            ).fetchone()
            encoded = canonical(body)
            if prior:
                require(
                    prior[0] < version
                    or (
                        prior[0] == version
                        and (
                            prior[1] == encoded
                            or (
                                json.loads(prior[1])["conclusion"] == "success"
                                and body["conclusion"] == "failure"
                                and json.loads(prior[1])["head_sha"] == body["head_sha"]
                            )
                        )
                    ),
                    "stale_grant",
                )
            if PRIMARY and body["conclusion"] == "success":
                require(
                    not db.execute(
                        "SELECT 1 FROM disputed_approvals WHERE pr=? AND generation=?",
                        (pr, req["approval_generation"]),
                    ).fetchone(),
                    "owner_approval_disputed",
                )
            if PRIMARY and body["conclusion"] == "success" and confirm_run is None:
                fingerprint = hashlib.sha256(canonical(packet)).hexdigest()
                if prior and prior[:2] == (version, encoded):
                    # An original write replay can only read the ID of this exact grant.
                    saved = db.execute(
                        "SELECT version,fingerprint FROM write_grants WHERE pr=?", (pr,)
                    ).fetchone()
                    require(saved == (version, fingerprint), "different_write_grant")
                    confirm_run = prior[2]
                    replay_pending = confirm_run is None
                else:
                    db.execute(
                        "INSERT OR REPLACE INTO write_grants VALUES(?,?,?)",
                        (pr, version, fingerprint),
                    )
            if (
                confirm_run is None
                and not replay_pending
                and not (prior and prior[:2] == (version, encoded))
            ):
                db.execute(
                    "INSERT OR REPLACE INTO publications VALUES (?,?,?,NULL)",
                    (pr, version, encoded),
                )
            known = db.execute("SELECT run FROM known_runs WHERE head=?", (head,)).fetchone()
            if witness is not None:
                last = witness._last()
                require(last is None or known == (last[1],), "unconfirmed_generation")
            pending = (
                db.execute("SELECT pr,body FROM post_intents WHERE head=?", (head,)).fetchone()
                if PRIMARY
                else None
            )

        def verify_write():
            validate_grant(packet, cfg["public"], now=int(time.time()))
            if PRIMARY:
                recorded = db.execute(
                    "SELECT version,body,run FROM publications WHERE pr=?", (pr,)
                ).fetchone()
                require(recorded and recorded[:2] == (version, encoded), "unconfirmed_generation")
                if confirm_run is not None:
                    current = db.execute(
                        "SELECT run FROM known_runs WHERE head=?", (head,)
                    ).fetchone()
                    require(
                        recorded[2] == confirm_run and current == (confirm_run,),
                        "unconfirmed_generation",
                    )
            if PRIMARY and body["conclusion"] == "success":
                from .config_transition import live

                path = Path(cfg["inbox"]) / f"{pr}.sealed"
                require(
                    path.is_file()
                    and not path.is_symlink()
                    and hashlib.sha256(path.read_bytes()).hexdigest() == req["approval"],
                    "approval_changed",
                )
                require(req.get("config_sha256") == cfg.get("config_sha256"), "wrong_config")
                deadline = live(
                    cfg, req["policy"], req, now=int(time.time()), evidence=req["approval"]
                )
                require(deadline is None or req["expires"] <= deadline, "config_expiry")
            require(req["issued"] <= int(time.time()) < req["expires"], "grant_expired")

        def bind_creation(run):
            # Persist the authenticated response ID before the first read-back.
            with db:
                db.execute("BEGIN IMMEDIATE")
                removed = db.execute("DELETE FROM post_intents WHERE head=? AND pr=?", (head, pr))
                require(removed.rowcount == 1, "publication_pending")
                db.execute("INSERT INTO known_runs VALUES(?,?)", (head, run))

        verify_write()
        token = call("issuer", "/publish", cfg["lease"], timeout=25)["token"]
        client = open_api(token)
        try:
            verify_write()
            if pending:
                require(pending[0] == pr and known is None, "publication_pending")
                original = json.loads(pending[1])
                require(original["head_sha"] == head, "publication_pending")
                run = recover_creation(client, original)
                bind_creation(run)
                known = (run,)
                verify_write()
            if replay_pending:
                require(known is not None, "publication_pending")
            row = publish(
                client,
                body,
                before_write=verify_write,
                known_id=known[0] if known else None,
                jobs=req.get("jobs"),
                confirm_run=known[0] if replay_pending else confirm_run,
                observed_run=req.get("observed_run"),
                reserve=witness.reserve if witness else None,
                created=bind_creation if PRIMARY else None,
                observe=witness.observe if witness else None,
            )
            if PRIMARY:
                # Seeing an older result cannot settle an ambiguous update.
                require(
                    not db.execute(
                        "SELECT 1 FROM pending_patches WHERE head=?", (head,)
                    ).fetchone(),
                    "patch_pending",
                )
            if PRIMARY and body["conclusion"] == "success":
                verify_write()
            if confirm_run is None:
                with db:
                    db.execute("BEGIN IMMEDIATE")
                    if witness is not None:
                        witness.record(row["id"], witness._generation(), encoded)
                        db.execute(
                            "INSERT OR IGNORE INTO known_runs VALUES (?,?)", (head, row["id"])
                        )
                        actual = db.execute(
                            "SELECT run FROM known_runs WHERE head=?", (head,)
                        ).fetchone()
                        require(actual == (row["id"],), "workflow_run_changed")
                    else:
                        db.execute(
                            "INSERT OR REPLACE INTO known_runs VALUES (?,?)", (head, row["id"])
                        )
                    updated = db.execute(
                        "UPDATE publications SET run=? WHERE pr=? AND version=? AND body=?",
                        (row["id"], pr, version, encoded),
                    )
                    require(updated.rowcount == 1, "unconfirmed_generation")
        finally:
            try:
                client("/installation/token", "DELETE")
            finally:
                client.close()
        if PRIMARY and body["conclusion"] == "success":
            verify_write()
        return {
            "run": row["id"],
            "external_id": row["external_id"],
            "conclusion": row["conclusion"],
        }
    finally:
        db.close()


_Service = tuple[str, Path, dict[str, str]]


if hasattr(socketserver, "UnixStreamServer"):

    class _LocalUnix(socketserver.UnixStreamServer):
        service: _Service
        standby: Standby


class LocalHTTP(HTTPServer):
    service: _Service

    def handle_error(self, request, client_address):
        # Tracebacks and inbound values must not enter the system journal.
        return


class Handler(BaseHTTPRequestHandler):
    server: _LocalUnix | LocalHTTP

    def log_message(self, *args):
        return

    def send(self, status, data):
        output = canonical(data)
        self.send_response(status)
        self.send_header("Content-Length", str(len(output)))
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(output)

    def do_GET(self):
        self.send(200, {"ready": True}) if self.path == "/healthz" else self.send(404, {})

    def do_POST(self):
        role, home, cfg = self.server.service
        try:
            self.connection.settimeout(4)
            count = int(self.headers.get("Content-Length", "-1"))
            require(0 < count <= MAX and not self.headers.get("Transfer-Encoding"), "invalid_size")
            body = self.rfile.read(count)
            require(len(body) == count, "incomplete")
            if role == "receiver":
                status, result = receive(home, cfg, self.path, self.headers, body)
            elif isinstance(self.server, LocalHTTP):
                raise PermissionError
            elif role in ("issuer", "publisher") and self.path == "/prepare":
                secret = cfg["read" if role == "issuer" else "inbound"]
                self.server.standby.prepare(self.headers, secret)
                status, result = 200, {"ready": True}
            elif role == "issuer" and self.path in ("/read", "/publish"):
                name = self.path[1:]
                access(self.headers, cfg[name])
                location = Path(os.environ["CREDENTIALS_DIRECTORY"]) / "app.pem"
                token = issue(location.read_bytes(), name, open_api=self.server.standby.take)
                status, result = 200, {"token": token}
            elif role == "publisher" and self.path == "/check":
                access(self.headers, cfg["inbound"])
                result = release(home, cfg, json.loads(body), open_api=self.server.standby.take)
                status = 200
            else:
                raise PermissionError
        except PermissionError:
            status, result = 403, {"error": "forbidden"}
        except (ValueError, TypeError, KeyError, AttributeError, RecursionError):
            status, result = 400, {"error": "invalid"}
        except (OSError, sqlite3.Error, ApiError, http.client.HTTPException) as exc:
            # Restrict diagnostics to local role and exception class.
            logging.warning("%s dependency unavailable (%s)", role, type(exc).__name__)
            status, result = 503, {"error": "unavailable"}
        self.send(status, result)


def build_server(role, home, cfg, port):
    require(role == "receiver" and port == 0, "test_only")
    server = LocalHTTP(("127.0.0.1", port), Handler)
    server.service = (role, home, cfg)
    return server


def main():
    os.umask(0o077)
    home = Path(os.environ["STATE_DIRECTORY"])
    cfg = json.loads((Path(os.environ["CREDENTIALS_DIRECTORY"]) / "config.json").read_bytes())
    role = cfg["role"]
    if role == "worker":
        if PRIMARY:
            from .production import run
        else:
            from .worker import run

        run(home, cfg)
    else:
        if not hasattr(socketserver, "UnixStreamServer"):
            raise AttributeError("UnixStreamServer")
        address = Path(os.environ["RUNTIME_DIRECTORY"]) / "api.sock"
        if address.is_socket():
            address.unlink()
        server = _LocalUnix(str(address), Handler)
        server.service = role, home, cfg
        server.standby = Standby()
        address.chmod(0o660)
        server.serve_forever()


if __name__ == "__main__":
    main()
