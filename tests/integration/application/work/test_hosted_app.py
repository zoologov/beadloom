"""Durable and scoped event processing on the sandbox target."""
# beadloom:component=work-flow

from __future__ import annotations

import hmac
import json

import pytest


@pytest.mark.parametrize(
    "change", ["signature", "body", "installation", "repo", "head", "id", "base", "collision"]
)
def test_invalid_deliveries_never_schedule_work(tmp_path, change):
    from ops.github_app_vps.events import REPO, RID, accept, pending

    data = {
        "repository": {"id": RID, "full_name": REPO},
        "number": 2,
        "action": "synchronize",
        "pull_request": {
            "number": 2,
            "head": {"sha": "a" * 40, "repo": {"id": RID}},
            "base": {"ref": "main", "repo": {"id": RID}},
        },
    }
    if change == "installation":
        data["installation"] = {"id": 1}
    if change == "repo":
        data["pull_request"]["head"]["repo"]["id"] = 1
    if change == "head":
        data["pull_request"]["head"]["sha"] = "main"
    if change == "base":
        data["pull_request"]["base"]["ref"] = "other"
    raw = json.dumps(data).encode()
    secret = b"fixture"
    signature = "sha256=" + hmac.digest(secret, raw, "sha256").hex()
    if change == "collision":
        assert accept(tmp_path, secret, "pull_request", "event", signature, raw) == "queued"
        raw += b" "
        signature = "sha256=" + hmac.digest(secret, raw, "sha256").hex()
    if change == "signature":
        signature = "invalid"
    if change == "body":
        raw += b" "
    with pytest.raises(ValueError):
        accept(
            tmp_path,
            secret,
            "pull_request",
            "../bad" if change == "id" else "event",
            signature,
            raw,
        )
    assert len(pending(tmp_path)) == int(change == "collision")


def test_recovery_keeps_deliveries_until_acknowledged(tmp_path):
    from ops.github_app_vps.events import REPO, RID, accept, ack, pending

    body = json.dumps(
        {
            "repository": {"id": RID, "full_name": REPO},
            "action": "opened",
            "number": 3,
            "pull_request": {
                "number": 3,
                "base": {"repo": {"id": RID}, "ref": "main"},
                "head": {"repo": {"id": RID}, "sha": "b" * 40},
            },
        }
    ).encode()
    signature = "sha256=" + hmac.digest(b"fixture", body, "sha256").hex()
    accept(tmp_path, b"fixture", "pull_request", "event", signature, body)
    first = pending(tmp_path)
    assert first == pending(tmp_path)
    ack(tmp_path, "event")
    assert pending(tmp_path) == []
    assert accept(tmp_path, b"fixture", "pull_request", "event", signature, body) == "duplicate"
    assert pending(tmp_path) == []


def _generation():
    from ops.github_app_vps.events import APP, INSTALLATION, RID

    return dict(
        repository=RID,
        app=APP,
        installation=INSTALLATION,
        number=2,
        base="a" * 40,
        head="b" * 40,
        version=1,
        active=True,
        expires=200,
        binding={"project": "shop", "key": "ORD-17", "epoch": "e1", "policy": "v"},
        current={
            "target": {
                "project": "shop",
                "key": "ORD-17",
                "epoch": "e1",
                "policy": "v",
                "candidate": "git:" + "b" * 40,
                "base": "git:" + "a" * 40,
            }
        },
        certificate={"value": "fixture-cleartext"},
    )


@pytest.mark.parametrize(
    "problem",
    ["signature", "ciphertext", "reused", "rollback", "wrong_head", "expiry", "repository"],
)
def test_private_evidence_is_sealed_monotonic_and_scoped(tmp_path, problem):
    from ops.github_app_vps.ledger import Ledger, keys, seal

    key, signing, public = keys()
    ledger = Ledger(tmp_path, key, public)
    payload = _generation()
    first = seal(payload, key, signing)
    assert ledger.accept(first, now=100)
    assert not ledger.accept(first, now=101)
    assert ledger.current(2, now=102)["certificate"] == payload["certificate"]
    assert all(
        b"fixture-cleartext" not in p.read_bytes() for p in tmp_path.glob("*") if p.is_file()
    )
    changed = dict(payload, version=2)
    if problem == "rollback":
        ledger.accept(seal(changed, key, signing), now=103)
        changed = payload
    elif problem == "reused":
        changed.update(version=1, active=False)
    elif problem == "wrong_head":
        changed["head"] = "e" * 40
    elif problem == "expiry":
        changed["expires"] = 102
    elif problem == "repository":
        changed["repository"] = 1
    proposal = seal(changed, key, signing)
    if problem == "signature":
        proposal["sig"] = "00" * 64
    elif problem == "ciphertext":
        proposal["blob"] = first["blob"]
    with pytest.raises(ValueError):
        ledger.accept(proposal, now=104)


def test_revoke_cannot_be_undone_by_restarting_or_replaying(tmp_path):
    from ops.github_app_vps.ledger import Ledger, keys, seal

    key, signing, public = keys()
    ledger = Ledger(tmp_path, key, public)
    first = seal(_generation(), key, signing)
    ledger.accept(first, now=100)
    ledger.accept(seal(dict(_generation(), version=2, active=False), key, signing), now=101)
    again = Ledger(tmp_path, key, public)
    assert not again.current(2, now=110)["active"]
    with pytest.raises(ValueError):
        again.accept(first, now=120)
    assert again.current(2, now=201) is None


def test_ninth_result_must_use_the_expected_app_head_and_receipt():
    from ops.github_app_vps.events import APP, CHECK
    from ops.github_app_vps.github import confirmed, unique_run

    target = {
        "name": CHECK,
        "head_sha": "a" * 40,
        "external_id": "approved",
        "status": "completed",
        "conclusion": "success",
    }
    actual = {**target, "app": {"id": APP}, "id": 73}
    assert confirmed(actual, target)
    for k, v in (
        ("app", {"id": 15368}),
        ("head_sha", "b" * 40),
        ("external_id", "old"),
        ("conclusion", "skipped"),
        ("status", "queued"),
    ):
        assert not confirmed(dict(actual, **{k: v}), target)
    assert unique_run([actual]) == actual
    assert unique_run([]) is None
    with pytest.raises(ValueError):
        unique_run([actual, dict(actual, id=74)])
    with pytest.raises(ValueError):
        unique_run([dict(actual, app={"id": 15368})])


def test_lost_reply_is_reconciled_without_a_second_post():
    from ops.github_app_vps.events import APP, CHECK
    from ops.github_app_vps.github import publish

    body = {
        "name": CHECK,
        "head_sha": "a" * 40,
        "status": "completed",
        "conclusion": "success",
        "external_id": "verified",
    }
    calls = []
    rows = []

    def api(path, method="GET", body=None):
        calls.append(method)
        if method == "POST":
            rows.append({**body, "app": {"id": APP}, "id": 77})
            raise OSError("ambiguous response")
        return {"check_runs": rows, "total_count": len(rows)}

    assert publish(api, body)["id"] == 77
    assert publish(api, body)["id"] == 77
    assert calls.count("POST") == 1
    assert publish(api, body)["conclusion"] == "success"


def test_reject_stale_or_altered_publisher_requests():
    from ops.github_app_vps.events import CHECK
    from ops.github_app_vps.github import grant, validate_grant
    from ops.github_app_vps.ledger import keys

    _, secret, public = keys()
    state = _generation()
    body = {
        "name": CHECK,
        "head_sha": state["head"],
        "external_id": "sha256:" + "a" * 64,
        "status": "completed",
        "conclusion": "success",
    }
    approval = grant(state, body, secret, now=100)
    assert validate_grant(approval, public, now=105) == body
    for now in (99, 135):
        with pytest.raises(ValueError):
            validate_grant(approval, public, now=now)
    approval["request"]["body"]["head_sha"] = "a" * 40
    with pytest.raises(ValueError):
        validate_grant(approval, public, now=105)


def test_receiver_acknowledges_after_storage_and_rejects_queue_access(tmp_path):
    import threading
    from http.client import HTTPConnection

    from ops.github_app_vps.events import REPO, RID
    from ops.github_app_vps.server import build_server

    http = build_server("receiver", tmp_path, {"webhook": "sample", "queue": "private-test"}, 0)
    thread = threading.Thread(target=http.serve_forever, daemon=True)
    thread.start()

    def send(path, body, headers):
        conn = HTTPConnection(*http.server_address, timeout=2)
        try:
            conn.request("POST", path, body, headers)
            result = conn.getresponse()
            return result.status, json.loads(result.read())
        finally:
            conn.close()

    try:
        body = json.dumps({"repository": {"id": RID, "full_name": REPO}}).encode()
        headers = {"X-GitHub-Delivery": "abc", "X-GitHub-Event": "ping"}
        assert send("/github", body, headers)[0] == 403
        headers["X-Hub-Signature-256"] = "sha256=" + hmac.digest(b"sample", body, "sha256").hex()
        assert send("/github", body, headers) == (202, {"state": "queued"})
        assert send("/github", body, headers) == (202, {"state": "duplicate"})
        assert send("/pending", b"{}", {})[0] == 403
        auth = {"Authorization": "Bearer private-test"}
        code, data = send("/pending", b"{}", auth)
        assert code == 200 and data[0]["id"] == "abc"
        assert send("/ack", b'{"id":"abc"}', auth)[0] == 200
        assert send("/pending", b"{}", auth) == (200, [])
    finally:
        http.shutdown()
        thread.join()
        http.server_close()


def test_publication_is_separate_from_final_acceptance(tmp_path):
    from contextlib import contextmanager
    from types import SimpleNamespace

    from ops.github_app_vps.events import APP, CHECK
    from ops.github_app_vps.ledger import Ledger, keys, seal
    from ops.github_app_vps.worker import ACTIONS, evaluate

    from beadloom.application.work.acceptance import Check

    key, signing, public = keys()
    ledger = Ledger(tmp_path, key, public)
    state = _generation()
    ledger.accept(seal(state, key, signing), now=100)
    calls = []

    class Sandbox:
        def __init__(self):
            self.checks = []

        def pr(self, n):
            return {
                "number": n,
                "state": "open",
                "head": {"sha": state["head"]},
                "base": {"sha": state["base"]},
            }

        def check_runs(self, head):
            return self.checks

        def put(self, grant):
            calls.append("publish")
            self.checks = [dict(grant["request"]["body"], id=3, app={"id": APP})]
            return {"run": 3}

        def verify(self):
            calls.append("verify")
            return dict(
                name=CHECK,
                head_sha=state["head"],
                status="completed",
                conclusion="success",
                external_id="sha256:" + "a" * 64,
            )

        def complete(self, run_id):
            calls.append("final")
            return SimpleNamespace(
                checks=[Check(name, "issuer", "head", "success") for name in (*ACTIONS, CHECK)]
            )

        def run_id(self, number, sha):
            return 15

    sandbox = Sandbox()

    @contextmanager
    def load(_):
        yield sandbox

    assert evaluate(ledger, 2, sandbox, load, signing, lambda: 101) == "published"
    assert calls == ["verify", "publish"]
    assert evaluate(ledger, 2, sandbox, load, signing, lambda: 102) == "waiting"
    sandbox.checks.extend(dict(name=n, status="completed", conclusion="success") for n in ACTIONS)
    assert evaluate(ledger, 2, sandbox, load, signing, lambda: 102) == "accepted"
    assert calls == ["verify", "publish", "verify", "verify", "final"]
    ledger.accept(seal(dict(state, version=2, active=False), key, signing), now=103)
    assert evaluate(ledger, 2, sandbox, load, signing, lambda: 104) == "refused"
    assert sandbox.checks[0]["conclusion"] == "failure" and calls[-1] == "publish"
    assert evaluate(ledger, 2, sandbox, load, signing, lambda: 105) == "refused"
    assert calls.count("publish") == 2


def test_deployment_credentials_do_not_cross_the_service_boundaries(tmp_path):
    from ops.github_app_vps.package import provision

    provision(tmp_path / "private")
    roles = {p.stem: json.loads(p.read_bytes()) for p in (tmp_path / "private").glob("*.json")}
    assert set(roles) == {"issuer", "receiver", "worker", "publisher", "operator"}
    issuer = roles["issuer"]
    assert (
        issuer["read"]
        == roles["worker"]["lease"]
        != roles["publisher"]["lease"]
        == issuer["publish"]
    )
    assert roles["receiver"]["queue"] == roles["worker"]["queue"]
    assert roles["worker"]["publish"] == roles["publisher"]["inbound"]
    assert "signing" not in roles["publisher"]
    assert "authority_secret" in roles["operator"]
    assert all("authority_secret" not in cfg for name, cfg in roles.items() if name != "operator")
    assert all("webhook" not in cfg for name, cfg in roles.items() if name != "receiver")
    assert all(not (p.stat().st_mode & 0o077) for p in (tmp_path / "private").glob("*.json"))
    with pytest.raises(FileExistsError):
        provision(tmp_path / "private")


def test_expired_evidence_fails_closed_even_after_an_outage(tmp_path):
    from ops.github_app_vps.events import APP, CHECK
    from ops.github_app_vps.github import validate_grant
    from ops.github_app_vps.ledger import Ledger, keys, seal
    from ops.github_app_vps.worker import evaluate

    key, signing, public = keys()
    state = _generation()
    ledger = Ledger(tmp_path, key, public)
    ledger.accept(seal(state, key, signing), now=100)

    class Sandbox:
        def pr(self, n):
            return {
                "number": n,
                "state": "open",
                "head": {"sha": state["head"]},
                "base": {"sha": state["base"]},
            }

        def check_runs(self, head):
            return [
                {
                    "name": CHECK,
                    "app": {"id": APP},
                    "id": 4,
                    "head_sha": head,
                    "conclusion": "success",
                }
            ]

        def put(self, packet):
            self.sent = validate_grant(packet, public, now=230)
            return {"run": 4}

    sandbox = Sandbox()
    assert evaluate(ledger, 2, sandbox, None, signing, lambda: 230) == "refused"
    assert sandbox.sent["conclusion"] == "failure" and sandbox.sent["head_sha"] == state["head"]


def test_slow_github_read_can_expire_grant_before_post():
    from ops.github_app_vps.events import CHECK
    from ops.github_app_vps.github import publish

    def read_only(endpoint):
        return {"check_runs": [], "total_count": 0}

    def expired():
        raise ValueError("elapsed")

    with pytest.raises(ValueError, match="elapsed"):
        publish(
            read_only,
            {"name": CHECK, "head_sha": "b" * 40, "conclusion": "success"},
            before_write=expired,
        )


@pytest.mark.parametrize("peer", ["missing", "foreign", "owner"])
def test_service_authentication_requires_the_socket_owner(monkeypatch, peer):
    import stat
    import struct
    from types import SimpleNamespace
    from unittest.mock import Mock

    from ops.github_app_vps import server

    directory = SimpleNamespace(st_mode=stat.S_IFDIR | 0o700, st_uid=17)
    target = SimpleNamespace(st_mode=stat.S_IFSOCK, st_uid=17)
    monkeypatch.setattr(
        server.Path, "lstat", lambda path: target if path.name == "api.sock" else directory
    )
    channel, client = Mock(), Mock()
    sockets = SimpleNamespace(
        AF_UNIX=1, SOCK_STREAM=1, SOL_SOCKET=1, socket=Mock(return_value=channel)
    )
    if peer != "missing":
        sockets.SO_PEERCRED = 42
        channel.getsockopt.return_value = struct.pack("3i", 1, 17 if peer == "owner" else 18, 17)
    monkeypatch.setattr(server, "socket", sockets)
    monkeypatch.setattr(server.http.client, "HTTPConnection", Mock(return_value=client))
    if peer == "owner":
        client.getresponse.return_value.status = 200
        client.getresponse.return_value.read.return_value = b"{}"
        assert server.call("issuer", "/read", "fixture") == {}
        client.request.assert_called_once()
    else:
        error = AttributeError if peer == "missing" else ValueError
        with pytest.raises(error, match="SO_PEERCRED" if peer == "missing" else "wrong_peer"):
            server.call("issuer", "/read", "fixture")
        client.request.assert_not_called()
    if peer != "missing":
        channel.getsockopt.assert_called_once_with(sockets.SOL_SOCKET, sockets.SO_PEERCRED, 12)
    client.close.assert_called_once()


@pytest.mark.parametrize("fallback", [False, True])
def test_missing_tls_socket_prevents_authenticated_requests(monkeypatch, fallback):
    from unittest.mock import Mock

    from ops.github_app_vps.github import API, PREFIX

    connections = [Mock(sock=None) for _ in range(3)]
    if fallback:
        connections[0].connect.side_effect = TimeoutError
    monkeypatch.setattr("http.client.HTTPSConnection", Mock(side_effect=connections))
    with pytest.raises(AttributeError, match="missing_tls_socket"):
        API("fixture")(PREFIX + "/check-runs", "POST", {})
    for connection in connections:
        connection.request.assert_not_called()


def test_connect_retries_only_before_first_request(monkeypatch):
    from ops.github_app_vps.github import API, PREFIX

    calls = []

    class Mock:
        sock = None

        def __init__(self, *args, **kwargs):
            pass

        def connect(self):
            calls.append("connect")
            if len(calls) < 3:
                raise TimeoutError
            self.sock = self

        def settimeout(self, t):
            assert t == 8

        def close(self):
            pass

        def request(self, *args, **kwargs):
            calls.append("request")
            raise TimeoutError

    monkeypatch.setattr("http.client.HTTPSConnection", Mock)
    with pytest.raises(TimeoutError):
        API("fake")(PREFIX + "/check-runs", "POST", {})
    assert calls == ["connect"] * 4 + ["request"]


def test_private_git_input_is_pinned_before_use(tmp_path):
    from ops.github_app_vps.worker import bundle_source

    state = _generation()
    file = tmp_path / (state["head"] + ".bundle")
    file.write_bytes(b"fixture")
    import hashlib

    state["bundle_sha256"] = hashlib.sha256(file.read_bytes()).hexdigest()
    assert bundle_source(tmp_path, state) == file
    file.write_bytes(b"changed")
    with pytest.raises(ValueError):
        bundle_source(tmp_path, state)


def test_transport_does_not_discard_a_valid_lease_on_transient_tls_failure(monkeypatch):
    from types import SimpleNamespace

    from ops.github_app_vps import worker

    calls = []
    now = 100.5
    monkeypatch.setattr(worker, "time", SimpleNamespace(monotonic=lambda: now))

    def lease(*args, **kwargs):
        calls.append("lease")
        return {"token": "fake"}

    class Read:
        def __init__(self, token):
            self.token = token

        def __call__(self, endpoint):
            if calls.count("get") == 0:
                calls.append("get")
                raise TimeoutError
            return {"id": 1}

        def close(self):
            pass

    monkeypatch.setattr(worker, "call", lease)
    monkeypatch.setattr(worker, "API", Read)
    reader = worker.Sandbox({"lease": "test"})
    with pytest.raises(TimeoutError):
        reader.get("endpoint")
    now = 2500.25
    assert reader.get("endpoint") == {"id": 1}
    assert calls.count("lease") == 1
    now = 2500.5
    assert reader.get("endpoint") == {"id": 1}
    assert calls.count("lease") == 2


def test_receiver_outage_does_not_suspend_a_pending_revocation(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from ops.github_app_vps import worker
    from ops.github_app_vps.ledger import Ledger, keys, seal

    k, sig, pub = keys()
    ledger = Ledger(tmp_path, k, pub)
    ledger.schedule(2)
    (tmp_path / "2.sealed").write_text(json.dumps(seal(dict(_generation(), active=False), k, sig)))

    def interrupted(*args):
        raise ConnectionRefusedError

    monkeypatch.setattr(worker, "call", interrupted)
    called = []

    def evaluate(*args):
        assert ledger.latest(2)["active"] is False
        called.append(args[1])
        return "refused"

    monkeypatch.setattr(worker, "evaluate", evaluate)
    worker.tick(
        ledger, {"inbox": tmp_path, "queue": "q", "signing": sig}, SimpleNamespace(load=None)
    )
    assert called == [2]


def test_retry_cannot_sleep_through_expiry(tmp_path, monkeypatch):
    from contextlib import closing
    from types import SimpleNamespace

    from ops.github_app_vps import worker
    from ops.github_app_vps.ledger import Ledger, keys, seal

    k, sig, pub = keys()
    ledger = Ledger(tmp_path, k, pub)
    ledger.schedule(2)
    ledger.accept(seal(_generation(), k, sig), now=100)
    monkeypatch.setattr(worker, "call", lambda *a: [])
    monkeypatch.setattr(worker, "evaluate", lambda *a: "accepted")
    monkeypatch.setattr(worker.time, "time", lambda: 194)
    worker.tick(
        ledger, {"inbox": tmp_path, "queue": "q", "signing": sig}, SimpleNamespace(load=None)
    )
    with closing(ledger.connect()) as db:
        assert db.execute("SELECT due FROM watches").fetchone()["due"] == 200


def test_slow_tls_establishes_only_one_authenticated_request(monkeypatch):
    from ops.github_app_vps.github import API, PREFIX

    attempts = []
    requests = []

    class Client:
        sock = None

        def __init__(self, *args, **kwargs):
            pass

        def connect(self):
            attempts.append(1)
            if len(attempts) < 6:
                raise TimeoutError
            self.sock = self

        def settimeout(self, t):
            pass

        def close(self):
            pass

        def request(self, *args, **kwargs):
            requests.append(args[:2])
            raise TimeoutError

    monkeypatch.setattr("http.client.HTTPSConnection", Client)
    with pytest.raises(TimeoutError):
        API("fake")(PREFIX + "/check-runs", "POST", {})
    assert requests == [("POST", PREFIX + "/check-runs")]


@pytest.mark.parametrize("method", ["GET", "POST", "PATCH", "DELETE"])
def test_stale_keepalive_reconnects_only_for_reads(monkeypatch, method):
    import http.client

    from ops.github_app_vps.github import API, PREFIX

    calls = []

    class Client:
        status = 200

        def __init__(self, *args, **kwargs):
            self.sock = self

        def connect(self):
            self.sock = self

        def settimeout(self, t):
            pass

        def close(self):
            self.sock = None

        def request(self, method, *args, **kwargs):
            calls.append(method)

        def getresponse(self):
            if len(calls) == 1:
                raise http.client.RemoteDisconnected()
            return self

        def read(self, size):
            return b'{"ok":true}'

    monkeypatch.setattr("http.client.HTTPSConnection", Client)
    api = API("fake")
    if method == "GET":
        assert api(PREFIX, method) == {"ok": True}
        assert calls == ["GET", "GET"]
    else:
        with pytest.raises(http.client.RemoteDisconnected):
            api(PREFIX, method)
        assert calls == [method]


def test_fallback_handshakes_fit_a_fixed_retry_budget(monkeypatch):
    from ops.github_app_vps.github import API

    timeouts = []

    class Client:
        sock = None

        def __init__(self, host, timeout):
            assert host == "api.github.com"
            self.timeout = timeout

        def connect(self):
            timeouts.append(self.timeout)
            raise TimeoutError

        def close(self):
            pass

    monkeypatch.setattr("http.client.HTTPSConnection", Client)
    with pytest.raises(TimeoutError, match="github_tls_unavailable"):
        API("fake").connect()
    assert timeouts[:2] == [1.8, 1.8]
    assert 12 < len(timeouts) <= 22
    assert sum(timeouts[:2]) + sum(timeouts[2::2]) <= 13.6


def test_standby_only_opens_tls_and_never_reuses_credentials(monkeypatch):
    from ops.github_app_vps import server

    events = []

    class Client:
        def __init__(self, token):
            self.token = token

        def connect(self):
            events.append(("connect", self.token))

        def close(self):
            events.append(("close", self.token))

    monkeypatch.setattr(server, "API", Client)
    now = [100]
    standby = server.Standby(lambda: now[0])
    with pytest.raises(PermissionError):
        standby.prepare({}, "secret")
    assert not events
    headers = {"Authorization": "Bearer secret"}
    standby.prepare(headers, "secret")
    assert events == [("connect", "")]
    first = standby.take("one")
    second = standby.take("two")
    assert first is not second and (first.token, second.token) == ("one", "two")
    standby.prepare(headers, "secret")
    now[0] += 60
    third = standby.take("three")
    assert third is not first and third is not second
    assert events[-1] == ("close", "")


def test_parallel_tls_preparation_can_fail_without_publishing(monkeypatch):
    from threading import Barrier

    from ops.github_app_vps import worker

    started = Barrier(3, timeout=3)
    requests = []

    def prepare(role, endpoint, credential, **kwargs):
        requests.append((role, endpoint, credential))
        started.wait()
        raise TimeoutError

    monkeypatch.setattr(worker, "call", prepare)
    remote = worker.Sandbox({"lease": "read", "publish": "inbound"})
    with remote.prepare():
        started.wait()
    assert sorted(requests) == [
        ("issuer", "/prepare", "read"),
        ("publisher", "/prepare", "inbound"),
    ]
