"""Isolated GitHub installation transport. No publisher, shell or user token."""
# beadloom:component=work-flow

from __future__ import annotations

import http.client
import json
import os
import stat
import tempfile
import time
from contextlib import ExitStack, contextmanager
from pathlib import Path

from . import primary as p
from .integration import Boundary, Merger, WorkflowDisputeError, _revision, consent

APP = 6275306
INSTALLATION = 194275884
BOT = 370497827
PREFIX = "/repos/" + p.REPO
READ = {
    "actions": "read",
    "checks": "read",
    "administration": "read",
    "contents": "read",
    "pull_requests": "read",
}
WRITE = {"contents": "write"}


class Client:
    """Two scoped tokens. The only repository mutation is one expected-head squash."""

    def __init__(self):
        self.connection = http.client.HTTPSConnection("api.github.com", timeout=8)

    def _request(self, token, method, path, data=None):
        headers = {
            "User-Agent": "Beadloom-Merge",
            "Authorization": "Bearer " + token,
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "Cache-Control": "no-cache",
        }
        self.connection.request(method, path, None if data is None else p.canonical(data), headers)
        reply = self.connection.getresponse()
        raw = reply.read(12 * 1024 * 1024 + 1)
        p.require(len(raw) <= 12 * 1024 * 1024, "oversized_response")
        if reply.status not in (200, 201, 204):
            raise RuntimeError(f"github_http_{reply.status}")
        return json.loads(raw) if raw else {}

    @contextmanager
    def lease(self, permissions):
        import jwt

        p.require(permissions in (READ, WRITE), "invalid_grants")
        now = int(time.time())
        key = Path(os.environ["CREDENTIALS_DIRECTORY"]) / "merge.pem"
        signed = jwt.encode(
            dict(iat=now - 60, exp=now + 120, iss=str(APP)), key.read_bytes(), algorithm="RS256"
        )
        info = self._request(signed, "GET", PREFIX + "/installation")
        p.require(
            info["id"] == INSTALLATION
            and info["app_id"] == APP
            and info["account"]["id"] == p.OWNER
            and not info.get("suspended_at")
            and info["repository_selection"] == "selected"
            and info["permissions"] == {**READ, **WRITE, "metadata": "read"},
            "unexpected_installation",
        )
        result = self._request(
            signed,
            "POST",
            f"/app/installations/{INSTALLATION}/access_tokens",
            {"permissions": permissions, "repository_ids": [p.RID]},
        )
        token = result["token"]
        try:
            p.require(
                result["permissions"] in (permissions, {**permissions, "metadata": "read"}),
                "wrong_grants",
            )
            if "repositories" in result:
                p.require([i["id"] for i in result["repositories"]] == [p.RID], "wrong_repository")
            yield token
        finally:
            self._request(token, "DELETE", "/installation/token")

    def get(self, token, path):
        p.require((not path or path.startswith("/")) and ".." not in path, "invalid_path")
        return self._request(token, "GET", PREFIX + path)

    def squash(self, token, number, sha, work):
        return self._request(
            token,
            "PUT",
            PREFIX + f"/pulls/{number}/merge",
            dict(sha=sha, merge_method="squash", commit_message="Bead: " + work),
        )


def target(branch, rule_id):
    return Boundary(p.REPO, p.RID, branch, rule_id, APP, BOT, p.APP)


def trial_scope(get, boundary, expected):
    """The rehearsal must never be selectable for main or any other revision."""
    p.require(
        boundary.branch.startswith("codex/merge-trial-")
        and boundary.branch != "main"
        and expected["boundary"] == vars(boundary),
        "not_a_trial",
    )
    files = get(f"/pulls/{expected['number']}/files?per_page=100")
    p.require(
        len(files) == 1
        and files[0]["filename"] == ".github/beadloom-app/merge-rehearsal.md"
        and files[0]["status"] == "added",
        "trial_file_scope",
    )
    return True


def window(branch):
    p.require(branch.startswith("codex/merge-trial-"), "invalid_trial_branch")
    return {
        "name": "Beadloom rehearsal temporary update lock",
        "target": "branch",
        "enforcement": "active",
        "bypass_actors": [],
        "conditions": {
            "ref_name": {
                "include": ["~ALL"],
                "exclude": ["refs/heads/main", "refs/heads/" + branch],
            }
        },
        "rules": [{"type": "update"}],
    }


def check_window(get, cfg):
    """Block retargeting to other branches during the isolated one-file trial."""
    pinned = cfg["window"]
    expected = window(cfg["branch"])
    live = get(f"/rulesets/{pinned['id']}")
    _revision(pinned, live)
    for data in (pinned, live):
        p.require(
            data["id"] == pinned["id"]
            and data["source"] == p.REPO
            and data["source_type"] == "Repository"
            and all(
                p.canonical(data.get(k)) == p.canonical(v)
                for k, v in expected.items()
                if k != "bypass_actors"
            )
            and not data.get("bypass_actors"),
            "wrong_update_lock",
        )
    p.require(
        pinned.get("bypass_actors") == [] and live["current_user_can_bypass"] == "never",
        "bypass_not_excluded",
    )
    p.require(p.protection(get("/branches/main/protection")) == 9, "main_changed")
    checks = get("/commits/" + cfg["candidate"]["head"] + "/check-runs?filter=latest&per_page=100")
    p.require(
        not any(
            row["name"].casefold() == p.CHECK.casefold() for row in p.page(checks, "check_runs")
        ),
        "unexpected_trial_check",
    )
    return True


def signed_merge(client, home, cfg, packet):
    pinned = cfg["ruleset"]
    b = target(cfg["branch"], pinned["id"])
    expected = cfg["candidate"]

    def fresh():
        return consent(packet, expected, cfg["owner"], now=int(time.time()))

    with client.lease(READ) as reader:

        def get(suffix):
            return client.get(reader, suffix)

        landed = Merger(home, b, get, _disabled, pinned).recover(expected)
        if landed:
            return landed
        fresh()
        trial_scope(get, b, expected)
        check_window(get, cfg)
        with client.lease(WRITE) as writer:

            def send(number, head):
                return client.squash(writer, number, head, "beadloom-sa7s.21")

            merger = Merger(home, b, get, send, pinned)
            return merger.apply(
                expected, lambda: check_window(get, cfg) and fresh(), before_send=fresh
            )


def nine(get, intent, proof):
    """Re-establish all source identities without the check App's credentials."""
    scope = proof["scope"]
    number, head, base = intent["number"], intent["head"], intent["base"]
    p.require(
        all(scope[name] == intent[name] for name in ("number", "head", "base", "tree"))
        and scope["merge_tree"] == intent["tree"]
        and scope["branch"] == intent["source"],
        "handoff_mismatch",
    )
    if proof.get("policy", p.POLICY) != p.POLICY:
        from .config_transition import verify_pair

        verify_pair(get, proof["policy"], scope)
    p.require(p.protection(get("/branches/main/protection")) == 9, "missing_checks")
    runs = p.page(
        get(
            f"/actions/workflows/{p.WORKFLOW}/runs?event=pull_request&head_sha={head}&per_page=100"
        ),
        "workflow_runs",
    )
    run_id = scope["run"]
    attempt = scope["attempt"]
    p.require(
        len(runs) == 1 and runs[0]["id"] == run_id and runs[0]["run_attempt"] == attempt,
        "ambiguous_workflow_run",
    )
    run = get(f"/actions/runs/{run_id}")
    p.require(
        run["id"] == run_id
        and run["run_attempt"] == attempt
        and run["head_branch"] == scope["branch"],
        "attempt_changed",
    )
    jobs = get(f"/actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100")
    checks = get(f"/commits/{head}/check-runs?filter=latest&per_page=100")
    rows = p.page(checks, "check_runs")
    if p.contradicts(rows, head, proof.get("workflow_check_id"), proof["receipt"]):
        raise WorkflowDisputeError(next(row for row in rows if row["name"] == p.CHECK))
    p.require(p.results(number, head, base, run, jobs, checks) == proof["jobs"], "jobs_changed")
    p.workflow_result(head, checks, proof.get("workflow_check_id"), proof["receipt"])
    p.final_attempt(get, scope, jobs, checks, proof["jobs"])
    return True


def _private_directory(home):
    info = home.lstat()
    p.require(
        home.resolve() == home
        and stat.S_ISDIR(info.st_mode)
        and info.st_uid == os.geteuid()
        and info.st_mode & 0o077 == 0,
        "unsafe_receipt_directory",
    )


def init_receipt_key(home: Path) -> str:
    """Explicit one-time operation as the Merge identity. Never called by the service."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    _private_directory(home)
    key = Ed25519PrivateKey.generate()
    fd = os.open(home / "receipt.key", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(key.private_bytes_raw())
        stream.flush()
        os.fsync(stream.fileno())
    return key.public_key().public_bytes_raw().hex()


def _receipt_key(home, cfg):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    _private_directory(home)
    path = home / "receipt.key"
    p.require(stat.S_ISREG(path.lstat().st_mode), "unsafe_receipt_key")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        info = os.fstat(stream.fileno())
        p.require(
            stat.S_ISREG(info.st_mode)
            and info.st_uid == os.geteuid()
            and info.st_mode & 0o077 == 0
            and info.st_nlink == 1
            and info.st_size == 32,
            "unsafe_receipt_key",
        )
        key = Ed25519PrivateKey.from_private_bytes(stream.read(33))
    public = key.public_key().public_bytes_raw()
    p.require(
        public.hex() == cfg.get("receipt_public")
        and public not in (bytes.fromhex(cfg["owner"]), bytes.fromhex(cfg["check_key"])),
        "receipt_key_mismatch",
    )
    return key


def _disabled(*args):
    raise RuntimeError("transport_disabled")


def export_receipt(home, cfg, packet):
    """The original reservation is the only source of order attribution."""
    from . import config_transition as config

    signed = packet["claims"]["intent"]
    candidate = signed["candidate"]
    boundary = target("main", cfg["ruleset"]["id"])
    key = _receipt_key(home, cfg)
    p.require(signed["proof"]["policy"] == config.TRANSITION, "wrong_config_order")
    consent(packet, signed, cfg["owner"], now=packet["claims"]["issued"])
    p.require(signed.get("receipt_public") == cfg["receipt_public"], "receipt_key_mismatch")

    result = Merger(home, boundary, _disabled, _disabled).confirmed_order(
        candidate, packet, cfg["receipt_public"]
    )
    claims = config.execution(packet, result)
    raw = p.canonical(
        dict(claims=claims, signature=key.sign(config.RECEIPT_DOMAIN + p.canonical(claims)).hex())
    )
    path = home / config.RECEIPT
    with tempfile.NamedTemporaryFile(dir=home, delete=False) as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    pending = Path(stream.name)
    try:
        try:
            os.link(pending, path)
        except FileExistsError:
            p.require(
                not path.is_symlink()
                and path.is_file()
                and path.stat().st_size == len(raw)
                and path.read_bytes() == raw,
                "different_merge_receipt",
            )
    finally:
        pending.unlink(missing_ok=True)
    return result


def main_merge(client, home, cfg, packet):
    """Pre-conversion path only. Workflow approval cannot serve as a merge instruction."""
    from . import config_transition as config
    from . import handoff
    from .events import PRIMARY

    p.require(
        PRIMARY and cfg["branch"] == "main" and cfg["mode"] == "owner-review-v1", "wrong_mode"
    )
    pinned = cfg["ruleset"]
    b = target("main", pinned["id"])
    signed = packet["claims"]["intent"]
    intent = signed["candidate"]
    p.require(intent["boundary"] == vars(b), "wrong_boundary")
    number = intent["number"]
    attest = signed["proof"].get("policy") == config.TRANSITION
    issuer = cfg.get("receipt_public") if attest else None

    def complete(result):
        if attest:
            p.require(export_receipt(home, cfg, packet) == result, "receipt_result_changed")
        return result

    def fresh():
        now = int(time.time())
        consent(packet, signed, cfg["owner"], now=now)
        proof = handoff.read(cfg, number, now=now)
        p.require(
            p.canonical(handoff.stable(proof)) == p.canonical(signed["proof"]), "handoff_changed"
        )
        # A read or signature verification may span any deadline. The proof
        # itself is capped by the owner decision and active config permit.
        deadline = min(proof["expires"], packet["claims"]["expires"])
        p.require(now <= int(time.time()) < deadline, "merge_authority_expired")
        return True

    with client.lease(READ) as reader:

        def get(suffix):
            return client.get(reader, suffix)

        landed = Merger(home, b, get, _disabled, pinned).recover(
            intent, order=packet, receipt_public=issuer
        )
        if landed:
            return complete(landed)
        # Authenticate the claims before allowing their fingerprint to be spent.
        # All live authorization follows reservation under the sole writer lock.
        consent(packet, signed, cfg["owner"], now=int(time.time()))

        def authorize():
            return fresh() and nine(get, intent, signed["proof"]) and fresh()

        def confirm_reservation():
            # The destination read follows the full source sample.
            # Recheck all nine identities on the read lease before entering transport.
            nine(get, intent, signed["proof"])
            if attest:
                _receipt_key(home, cfg)
            return fresh()

        with ExitStack() as stack:

            def open_sender():
                fresh()
                if attest:
                    p.require(
                        issuer and signed.get("receipt_public") == issuer, "receipt_key_mismatch"
                    )
                    _receipt_key(home, cfg)
                authorize()
                writer = stack.enter_context(client.lease(WRITE))

                def send(number, head):
                    return client.squash(writer, number, head, signed["proof"]["work"])

                return send

            merger = Merger(home, b, get, _disabled, pinned)
            result = merger.apply(
                intent,
                authorize,
                before_send=fresh,
                final_sources=authorize,
                confirm_reservation=confirm_reservation,
                order=packet,
                receipt_public=issuer,
                open_sender=open_sender,
            )
        return complete(result)


def state_directory(path):
    """systemd maps DynamicUser state through a root-controlled link to /var/lib/private."""
    location = Path(path)
    resolved = location.resolve(strict=True)
    p.require(
        location == Path("/var/lib/beadloom-merge")
        and resolved in (location, Path("/var/lib/private/beadloom-merge")),
        "unexpected_state_directory",
    )
    return resolved


def main():
    os.umask(0o077)
    home = state_directory(os.environ["STATE_DIRECTORY"])
    credentials = Path(os.environ["CREDENTIALS_DIRECTORY"])
    cfg = json.loads((credentials / "policy.json").read_bytes())
    packet = json.loads((credentials / "approval.json").read_bytes())
    p.require(cfg["mode"] in ("trial", "owner-review-v1"), "wrong_merge_mode")
    client = Client()
    try:
        if cfg["mode"] == "trial":
            result = signed_merge(client, home, cfg, packet)
        else:
            result = main_merge(client, home, cfg, packet)
        (home / ("confirmed-" + cfg["mode"])).write_text(result, encoding="ascii")
    finally:
        client.connection.close()


if __name__ == "__main__":
    main()
