"""Repository-scoped GitHub clients. Never pass an App key to the worker."""
# beadloom:component=work-flow

from __future__ import annotations

import http.client
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from .events import APP, CHECK, INSTALLATION, PRIMARY, REPO, RID, require
from .ledger import canonical

PREFIX = "/repos/" + REPO
READ = dict(
    administration="read", actions="read", pull_requests="read", checks="read", contents="read"
)
WRITE = dict(checks="write")
DOMAIN = b"beadloom-primary-check-v1\0" if PRIMARY else b"beadloom-ord17-check-v1\0"


class ApiError(RuntimeError):
    def __init__(self, status):
        self.status = status
        super().__init__(f"github_http_{status}")


def _connect_tls(conn: http.client.HTTPSConnection) -> None:
    conn.connect()
    sock = conn.sock
    if sock is None:
        raise AttributeError("missing_tls_socket")
    sock.settimeout(8)


class API:
    def __init__(self, token):
        self.token = token
        self.conn = http.client.HTTPSConnection("api.github.com", timeout=1.8)

    def close(self):
        self.conn.close()

    def connect(self):
        if self.conn.sock is not None:
            return
        # A partially reachable uplink must not cause a second authenticated request.
        # Only TLS handshakes run concurrently, and only after two direct timeouts.
        for _ in range(2):
            try:
                _connect_tls(self.conn)
                return
            except TimeoutError:
                self.conn.close()

        def handshake():
            # A healthy path on the trial host completes in about 0.34 s.
            # Keep the fallback window under the issuer's 25 s RPC deadline.
            conn = http.client.HTTPSConnection("api.github.com", timeout=1.0)
            try:
                _connect_tls(conn)
                return conn
            except OSError:
                conn.close()
                return None

        deadline = time.monotonic() + 10
        with ThreadPoolExecutor(max_workers=2) as pool:
            for _ in range(10):
                if time.monotonic() >= deadline:
                    break
                attempts = [pool.submit(handshake) for _ in range(2)]
                ready = [
                    channel for future in attempts if (channel := future.result()) is not None
                ]
                if ready:
                    self.conn = ready[0]
                    for other in ready[1:]:
                        other.close()
                    return
        raise TimeoutError("github_tls_unavailable")

    def __call__(self, path, method="GET", body=None):
        require(path.startswith(("/", "repos/")) and ".." not in path, "api_path")
        path = "/" + path.lstrip("/")
        require(
            path == PREFIX
            or path.startswith(PREFIX + "/")
            or path in (f"/app/installations/{INSTALLATION}/access_tokens", "/installation/token"),
            "api_scope",
        )
        headers = {
            "Authorization": "Bearer " + self.token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "Beadloom-Workflow" if PRIMARY else "Beadloom-ORD17-sandbox",
            "Content-Type": "application/json",
            "Cache-Control": "no-cache",
        }
        # A previous keep-alive socket can expire between worker ticks. Allow
        # one fresh connection for a read. Ambiguous writes need reconciliation.
        retry_read = method == "GET" and body is None and self.conn.sock is not None
        while True:
            self.connect()
            try:
                self.conn.request(
                    method, path, body=None if body is None else canonical(body), headers=headers
                )
                response = self.conn.getresponse()
                data = response.read(12 * 1024 * 1024 + 1)
                break
            except (BrokenPipeError, ConnectionResetError, http.client.IncompleteRead):
                self.conn.close()
                if not retry_read:
                    raise
                retry_read = False
        if response.status not in (200, 201, 204):
            raise ApiError(response.status)
        require(len(data) <= 12 * 1024 * 1024, "api_limit")
        return json.loads(data) if data else {}


def issue(key: bytes, permission: str, *, open_api=API) -> str:
    """Issue only one-repository, short-lived, permission-reduced installation tokens."""
    import jwt

    require(permission in ("read", "publish"), "role")
    now = int(time.time())
    token = jwt.encode(
        {"iat": now - 60, "exp": now + 360, "iss": str(APP)}, key, algorithm="RS256"
    )
    client = open_api(token)
    requested = READ if permission == "read" else WRITE
    try:
        installation = client(PREFIX + "/installation")
        require(
            installation["id"] == INSTALLATION
            and installation["app_id"] == APP
            and installation["account"]["id"] == 1625074
            and installation["repository_selection"] == "selected"
            and not installation.get("suspended_at"),
            "installation_changed",
        )
        result = client(
            f"/app/installations/{INSTALLATION}/access_tokens",
            "POST",
            {"permissions": requested, "repository_ids": [RID]},
        )
        grants = result["permissions"]
        require(
            grants == requested or grants == {**requested, "metadata": "read"}, "incorrect_grants"
        )
        if "repositories" in result:
            require([r["id"] for r in result["repositories"]] == [RID], "wrong_repository")
        return result["token"]
    finally:
        client.close()


def _grant_domain(req):
    # Legacy publishers ignore extra fields. Use a distinct signature domain.
    if PRIMARY and req["body"]["conclusion"] == "success":
        if "confirm_run" in req:
            return b"beadloom-primary-confirm-only-v2\0"
        return b"beadloom-primary-pinned-check-v4\0"
    return DOMAIN


def grant(state, body, secret, *, now):
    req = {
        "repository": RID,
        "app": APP,
        "installation": INSTALLATION,
        "number": state["number"],
        "version": state["version"],
        "base": state["base"],
        "head": state["head"],
        "issued": now,
        "expires": min(now + 30, state["expires"])
        if body["conclusion"] == "success"
        else now + 30,
        "body": dict(body),
    }
    if PRIMARY and body["conclusion"] == "success":
        req["approval"] = state["approval"]
        req["approval_generation"] = state["approval_generation"]
        req["jobs"] = state["jobs"]
        req["policy"] = state["policy"]
        req["observed_run"] = state["observed_run"]
        if "confirm_run" in state:
            req["confirm_run"] = state["confirm_run"]
        if "config_sha256" in state:
            req["config_sha256"] = state["config_sha256"]
    signature = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(secret)).sign(
        _grant_domain(req) + canonical(req)
    )
    return {"request": req, "signature": signature.hex()}


def validate_grant(packet, public, *, now):
    req = packet["request"]
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public)).verify(
            bytes.fromhex(packet["signature"]), _grant_domain(req) + canonical(req)
        )
    except InvalidSignature as exc:
        raise ValueError("invalid_grant") from exc
    require(
        (req["repository"], req["installation"], req["app"]) == (RID, INSTALLATION, APP)
        and req["issued"] <= now < req["expires"] <= req["issued"] + 30,
        "expired_or_wrong_scope",
    )
    body = req["body"]
    if PRIMARY and body["conclusion"] == "success":
        require(
            type(req["approval_generation"]) is int and 0 < req["approval_generation"] < 2**63,
            "invalid_owner_generation",
        )
        incoming = req["observed_run"]
        require(
            incoming is None or (type(incoming) is int and incoming > 0), "invalid_observed_run"
        )
    if "confirm_run" in req:
        require(
            PRIMARY
            and body["conclusion"] == "success"
            and type(req["confirm_run"]) is int
            and req["confirm_run"] > 0
            and req["confirm_run"] == req["observed_run"],
            "invalid_confirmation",
        )
    require(
        set(body) == {"name", "head_sha", "status", "conclusion", "external_id"}
        and body["name"] == CHECK
        and body["status"] == "completed"
        and body["conclusion"] in ("success", "failure")
        and body["head_sha"] == req["head"]
        and re.fullmatch(r"[a-f0-9]{40}", req["head"])
        and re.fullmatch(r"sha256:[a-f0-9]{64}", body["external_id"]),
        "invalid_check",
    )
    return body


def unique_run(rows):
    mine = [c for c in rows if c["name"].casefold() == CHECK.casefold()]
    if not mine:
        return None
    require(
        len(mine) == 1 and mine[0]["name"] == CHECK and mine[0]["app"]["id"] == APP,
        "ambiguous_check",
    )
    return mine[0]


def confirmed(row, body):
    return bool(
        row
        and row.get("app", {}).get("id") == APP
        and all(row.get(k) == v for k, v in body.items())
    )


def recover_creation(api, original):
    """The POST outcome is unknown. Only this authenticated observation can resolve it."""
    head = original["head_sha"]
    response = api(PREFIX + "/commits/" + head + "/check-runs?filter=latest&per_page=100")
    require(
        type(response["total_count"]) is int
        and response["total_count"] == len(response["check_runs"]) <= 100,
        "truncated_checks",
    )
    row = unique_run(response["check_runs"])
    require(
        confirmed(row, original) and type(row["id"]) is int and row["id"] > 0,
        "publication_pending",
    )
    return row["id"]


def publish(
    api,
    body,
    *,
    before_write=None,
    known_id=None,
    jobs=None,
    confirm_run=None,
    observed_run=None,
    reserve=None,
    created=None,
    observe=None,
):
    """Read back after a write even when the response was lost. Never retry a POST here."""

    def latest():
        if known_id is not None and body["conclusion"] == "failure":
            require(type(known_id) is int and known_id > 0, "invalid_run_id")
            row = api(PREFIX + "/check-runs/" + str(known_id))
            require(
                row["app"]["id"] == APP
                and row["name"] == CHECK
                and type(row["id"]) is int
                and row["id"] == known_id
                and row["head_sha"] == body["head_sha"],
                "wrong_prior_run",
            )
            if observe is not None:
                observe([row])
            return row
        response = api(
            PREFIX + "/commits/" + body["head_sha"] + "/check-runs?filter=latest&per_page=100"
        )
        require(response["total_count"] == len(response["check_runs"]), "truncated_checks")
        if PRIMARY:
            from . import primary

            if observe is not None:
                observe(primary.page(response, "check_runs"))
            if body["conclusion"] == "success":
                primary.latest(body["head_sha"], response, jobs)
        return unique_run(response["check_runs"])

    previous = latest()
    if confirm_run is not None:
        require(
            confirmed(previous, body) and previous["id"] == confirm_run, "confirmation_changed"
        )
        return previous
    pin = PRIMARY and body["conclusion"] == "success"
    if pin:
        require(
            (previous["id"] if previous is not None else None) == observed_run
            and (known_id is None or known_id == observed_run),
            "workflow_run_changed",
        )
    if confirmed(previous, body):
        return previous
    ok = body["conclusion"] == "success"
    output = {
        "title": "Protected candidate verified" if ok else "Approval unavailable",
        "summary": "Sandbox only. Verified pinned CI and ORD-17 evidence for this revision."
        if ok
        else "Sandbox only. No current verified evidence authorises this revision.",
    }
    if PRIMARY:
        output = {
            "title": "Workflow verified" if ok else "Workflow approval required",
            "summary": (
                "Independent review, owner signature and eight pinned Actions jobs "
                "verified for this exact revision. Recheck approval before merging."
                if ok
                else "This revision needs a current signed decision, independent review "
                "and eight verified CI results. Ask the maintainer to reconcile the evidence."
            ),
        }
    if previous is None:
        path, method = PREFIX + "/check-runs", "POST"
        payload = {**body, "output": output}
    else:
        path, method = PREFIX + "/check-runs/" + str(previous["id"]), "PATCH"
        payload = {**body, "output": output}
        payload.pop("head_sha")
    expected_id = previous["id"] if previous is not None else None
    if reserve is not None:
        reserve(expected_id, before_write)
    elif before_write is not None:
        before_write()
    try:
        response = api(path, method, payload)
    except (OSError, http.client.HTTPException):
        # The durable POST intent survives an unavailable read-back.
        pass
    else:
        if pin or created is not None:
            require(
                confirmed(response, body)
                and type(response["id"]) is int
                and response["id"] > 0
                and (expected_id is None or response["id"] == expected_id),
                "publication_identity_changed",
            )
            expected_id = response["id"]
            if method == "POST" and created is not None:
                created(expected_id)
    for wait in (0, 1, 2, 4):
        if wait:
            time.sleep(wait)
        row = latest()
        if confirmed(row, body):
            # With a lost POST reply only a unique authenticated read-back can
            # establish the ID. A PATCH always has a previously pinned target.
            if pin or created is not None:
                require(
                    type(row["id"]) is int
                    and row["id"] > 0
                    and (expected_id is None or row["id"] == expected_id),
                    "publication_identity_changed",
                )
                if expected_id is None and created is not None:
                    created(row["id"])
            return row
    raise ValueError("unconfirmed_publication")
