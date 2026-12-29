"""One owner-reviewed config change through the real check and landing services."""

import base64
import hashlib
import json
from contextlib import contextmanager
from datetime import datetime, timezone

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from ops.github_app_vps import (
    events,
    github,
    handoff,
    integration,
    ledger,
    merge_host,
    merge_order,
    owner,
    production,
    server,
)
from ops.github_app_vps import (
    primary as p,
)
from tests.support.managed_integration import Forge
from tests.support.primary_forge import branch_protection, ci_results


def _hash(raw):
    return hashlib.sha256(raw).hexdigest()


def test_direction_and_default_are_deployment_constants():
    from ops.github_app_vps import config_transition as c

    assert c.BASE == "2f71bfa4f1698535730fe825291e951f68be3d03"
    assert c.CONFIG == ".beadloom/config.yml"
    assert p.DEFINITIONS[c.CONFIG] == (
        "aba7d62d7f2b7fb0816d19ca53c911d4f02f5437c96564d52a84e1e780209366"
    )
    assert c.NEW_PINS == {
        **p.DEFINITIONS,
        c.CONFIG: "b1b0f540df2d602433a1dc9ec64eba1779d94d64ab189cf35f1cbcdcf3253936",
    }
    assert len({p.POLICY, c.TRANSITION, c.PROMOTED}) == 3


class Installation(Forge):
    """Only transport and the bytes mapped to the deployment pins are synthetic."""

    def __init__(self, path, patch):
        from ops.github_app_vps import config_transition as c

        super().__init__()
        self.path = path
        self.mode = path / "mode"
        self.mode.write_bytes(b"owner-review-v1\n")
        self.marker = path / "config-state.json"
        self.sealed = path / "17.sealed"
        self.now = 1800000000
        patch.setattr(production.time, "time", lambda: self.now)
        for module in (events, github, production, server, ledger):
            patch.setattr(module, "PRIMARY", True)
        # Cross-module constants are bound at import, before this fixture runs.
        from ops.github_app_vps import worker

        for module in (events, github, ledger, worker):
            for field in ("REPO", "RID", "APP", "INSTALLATION", "WORKFLOW"):
                if hasattr(module, field):
                    patch.setattr(module, field, getattr(p, field))
        for module in (github, production, worker):
            patch.setattr(module, "PREFIX", "/repos/" + p.REPO)
        patch.setattr(github, "DOMAIN", b"beadloom-primary-check-v1\0")
        patch.setattr(ledger, "DOMAIN", b"beadloom-owner-evidence-v1\0")
        patch.setattr(handoff, "APPROVAL", ledger.DOMAIN)
        patch.setattr(events, "PROFILE", "primary")
        for module in (events, server):
            patch.setattr(module, "SERVICE", "beadloom-main")
        self.info.update(id=p.RID, full_name=p.REPO)
        self.boundary = merge_host.target("main", 91)
        self.rules.update(self.boundary.definition(), source=p.REPO)
        self.visible[0]["ruleset_source"] = p.REPO
        self.base = self.tip = self.pr["base"]["sha"] = c.BASE
        self.pr["changed_files"] = 1
        self.protection = branch_protection(p.REQUIRED)
        self.run, self.jobs, self.checks = ci_results()
        self.run.update(
            head_branch="change",
            pull_requests=[dict(number=17, base=dict(sha=self.base), head=dict(sha=self.head))],
        )
        self.old_tree = "1" * 40
        self.files = {}
        for tree, pins in [(self.old_tree, p.DEFINITIONS), (self.tree, c.NEW_PINS)]:
            blobs = self.files[tree] = {}
            for name in pins:
                raw = (tree if name == c.CONFIG else name).encode()
                patch.setitem(pins, name, _hash(raw))
                blobs[name] = dict(
                    sha=_hash(raw)[:40],
                    content=base64.b64encode(raw).decode(),
                    type="file",
                    path=name,
                    encoding="base64",
                )
        self.changed = [
            dict(filename=c.CONFIG, status="modified", sha=self.files[self.tree][c.CONFIG]["sha"])
        ]
        self.mode_bits = "100644"
        self.hook = lambda stage: None
        self.writes = []
        self.leases = []
        key, secret, public = ledger.keys()
        self.owner = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(secret))
        self.db = ledger.Ledger(path, key, public)
        self.peer = Ed25519PrivateKey.generate()
        _, signing, check_key = ledger.keys()
        self.worker = dict(
            inbox=str(path),
            mode_file=str(self.mode),
            policy=c.TRANSITION,
            handoff=str(path),
            signing=signing,
            authority=public,
            reviewers=[self.peer.public_key().public_bytes_raw().hex()],
            boundary=self.rules,
            merger=merge_host.APP,
            bot=merge_host.BOT,
            observe_until=self.now + 86400,
        )
        self.publisher = dict(
            public=check_key,
            owner=public,
            lease="fixture",
            policy=c.TRANSITION,
            mode_file=str(self.mode),
            inbox=str(path),
        )
        self.merge_cfg = dict(
            owner=public,
            check_key=check_key,
            policy=c.TRANSITION,
            mode_file=str(self.mode),
            inbox=str(path),
            handoff=str(path),
            mode="owner-review-v1",
            branch="main",
            ruleset=self.rules,
        )
        self.key = key
        receipt_public = merge_host.init_receipt_key(path)
        for cfg in (self.merge_cfg, self.publisher, self.worker):
            cfg["receipt_public"] = receipt_public
        patch.setattr(server, "call", lambda *a, **k: {"token": "fixture"})
        self.approve(c.TRANSITION)

    def approve(self, profile):
        from ops.github_app_vps import config_transition as c

        scope = production.facts(self.get, self.pr)
        review = dict(
            repository=p.RID,
            approval_generation=1,
            reviewer="independent",
            verdict="PASS",
            findings=[],
            **{k: scope[k] for k in ("head", "base", "number", "files", "run", "attempt")},
        )
        if profile == c.TRANSITION:
            review["change"] = c.CHANGE
        record = dict(
            review=review,
            public=self.worker["reviewers"][0],
            signature=self.peer.sign(b"beadloom-review-v2\0" + p.canonical(review)).hex(),
        )
        self.decision = owner.prepare(
            scope, record, "beadloom-test", 1, True, now=self.now, policy=profile
        )
        raw = p.canonical(
            ledger.seal(self.decision, self.key, self.owner.private_bytes_raw().hex())
        )
        self.sealed.write_bytes(raw)
        if profile == c.TRANSITION:
            self.install(c.permit(self.owner, self.decision, raw), profile)

    def install(self, packet, profile):
        self.marker.write_bytes(p.canonical(packet))
        for cfg in (self.worker, self.merge_cfg, self.publisher):
            cfg.update(policy=profile, config_sha256=_hash(self.marker.read_bytes()))

    def get(self, path, route=None):
        if route is not None:
            assert path == merge_host.READ
            path = route
        path = path.removeprefix(production.PREFIX)
        self.hook(path)
        if path == "/branches/main/protection":
            return self.protection
        if "/files?" in path:
            return self.changed
        if path.startswith("/actions/workflows/"):
            return dict(total_count=1, workflow_runs=[self.run])
        if path == "/actions/runs/45":
            return self.run
        if "/jobs?" in path:
            return self.jobs
        if "/check-runs?" in path:
            return self.checks
        if path == f"/git/commits/{self.base}":
            return dict(sha=self.base, tree=dict(sha=self.old_tree))
        if path.startswith("/git/trees/"):
            tree = path.split("/")[3].split("?")[0]
            rows = [
                dict(type="blob", mode=self.mode_bits, path=name, sha=item["sha"])
                for name, item in self.files[tree].items()
            ]
            return dict(tree=rows, truncated=False, sha=tree)
        if path.startswith("/contents/"):
            name, ref = path.removeprefix("/contents/").split("?ref=")
            return self.files[self.old_tree if ref == self.base else self.tree][name]
        return super().get("/pulls/17" if path == "/pulls/18" else path)

    def check_runs(self, sha):
        self.hook("latest")
        return self.checks["check_runs"]

    def put(self, packet):
        self.packet = packet
        return server.release(self.path, self.publisher, packet, open_api=lambda _: self)

    def __call__(self, path, method="GET", body=None):
        if method == "DELETE":
            return {}
        if method == "GET":
            self.hook("publisher")
            if "/check-runs/" in path:
                row = self.checks["check_runs"][-1]
                if not path.endswith(f"/check-runs/{row['id']}"):
                    raise ValueError("unavailable_check")
                return row
            return self.get(path)
        self.writes.append(body["conclusion"])
        self.hook("published")
        rows = self.checks["check_runs"]
        rows[8:] = [dict(body, head_sha=self.head, id=99, app={"id": p.APP})]
        self.checks["total_count"] = 9
        return rows[-1]

    def close(self):
        pass

    @contextmanager
    def lease(self, kind):
        self.leases.append(kind)
        yield kind

    def squash(self, token, number, head, work):
        assert token == merge_host.WRITE and work == "beadloom-test"
        result = self.send(number, head)
        self.pr.update(
            merged_at=datetime.fromtimestamp(self.now, timezone.utc).isoformat(),
            merged_by=dict(id=self.boundary.bot, type="Bot"),
        )
        return result

    def inspect(self):
        return production.inspect_pr(self, self.db, self.worker, self.pr["number"])[0]

    def order(self):
        proof = handoff.read(self.merge_cfg, 17, now=self.now)
        intent = merge_order.prepare(self.get, self.merge_cfg, proof)
        return integration.sign(self.owner, intent, issued=self.now, expires=self.now + 300)

    def apply(self, order):
        return merge_host.main_merge(self, self.path, self.merge_cfg, order)


@pytest.fixture
def app(tmp_path, monkeypatch):
    return Installation(tmp_path.resolve(), monkeypatch)


def test_one_exact_candidate_from_review_to_confirmed_squash(app):
    assert app.inspect() == "accepted"
    assert app.writes == ["success"]
    order = app.order()
    assert app.apply(order) == app.merge
    assert app.calls == 1
    assert app.apply(order) == app.merge
    assert app.calls == 1


def test_eight_sources_never_suffice_under_owner_review(tmp_path, monkeypatch):
    cfg = {"mode_file": str(tmp_path / "mode"), "observe_until": 2**50}
    (tmp_path / "mode").write_bytes(b"owner-review-v1\n")
    rules = branch_protection(dict.fromkeys(p.ACTIONS, p.GITHUB_ACTIONS))

    def get(path):
        assert path == "/branches/main/protection"
        return rules

    with pytest.raises(ValueError, match="missing_ninth"):
        production.evaluate(get, {"number": 17}, {}, cfg)


@pytest.mark.parametrize(
    "problem",
    [
        "reversed",
        "old-only",
        "new-only",
        "altered",
        "mode",
        "target",
        "submodule",
        "other-pin",
        "change-path",
        "attempt",
        "jobs",
        "issuer",
        "eight",
        "foreign",
        "retarget",
        "moved",
        "unknown-authority",
        "untrusted-review",
        "stale-policy",
        "missing-state",
        "unsigned",
        "corrupt",
        "missing-pin",
        "inactive",
        "self-promotion",
    ],
)
def test_transition_rejects_unreviewed_or_unbound_changes(app, problem):
    from ops.github_app_vps import config_transition as c

    base, head = app.files[app.old_tree], app.files[app.tree]
    if problem == "reversed":
        base[c.CONFIG], head[c.CONFIG] = head[c.CONFIG], base[c.CONFIG]
    elif problem == "old-only":
        head[c.CONFIG] = base[c.CONFIG]
    elif problem == "new-only":
        base[c.CONFIG] = head[c.CONFIG]
    elif problem == "altered":
        head[c.CONFIG]["content"] = "eA=="
    elif problem == "mode":
        app.mode_bits = "120000"
    elif problem == "target":
        head[c.CONFIG]["target"] = "other"
    elif problem == "submodule":
        head[c.CONFIG]["submodule_git_url"] = "other"
    elif problem == "other-pin":
        head[p.FILE]["content"] = "eA=="
    elif problem == "change-path":
        app.changed[0]["filename"] = "other"
    elif problem == "attempt":
        app.run["run_attempt"] += 1
    elif problem == "jobs":
        app.jobs["jobs"][0]["run_attempt"] += 1
    elif problem == "issuer":
        app.checks["check_runs"][0]["app"]["id"] = p.APP
    elif problem == "eight":
        app.protection = branch_protection(dict.fromkeys(p.ACTIONS, p.GITHUB_ACTIONS))
    elif problem == "foreign":
        app.info["full_name"] = "other/repo"
    elif problem == "retarget":
        app.pr["base"]["ref"] = "other"
    elif problem == "moved":
        app.tip = "0" * 40
    elif problem == "unknown-authority":
        app.worker["authority"] = "0" * 64
    elif problem == "untrusted-review":
        app.worker["reviewers"] = []
    elif problem == "stale-policy":
        app.worker["policy"] = p.POLICY
    elif problem == "missing-state":
        app.marker.unlink()
    elif problem == "unsigned":
        packet = json.loads(app.marker.read_bytes())
        packet["signature"] = "0" * 128
        app.install(packet, c.TRANSITION)
    elif problem == "corrupt":
        app.marker.write_bytes(b"{}")
    elif problem == "missing-pin":
        del app.worker["config_sha256"]
    elif problem == "inactive":
        app.mode.write_bytes(b"managed\n")
    else:
        app.worker["policy"] = c.PROMOTED
    try:
        assert app.inspect() in ("closed", "refused")
    except ValueError as exc:
        assert str(exc) == "foreign_repository"
    assert "success" not in app.writes
    assert not (app.path / "verified-17.json").exists()


@pytest.mark.parametrize("stage", ["latest", "publisher", "published"])
@pytest.mark.parametrize("loss", ["withdraw", "expire", "mode", "replace"])
def test_revocation_at_publication_retires_authority(app, stage, loss):
    def revoke(observed):
        if observed != stage:
            return
        if loss == "withdraw":
            app.sealed.write_bytes(b"{}")
        if loss == "mode":
            app.mode.write_bytes(b"managed\n")
        if loss == "expire":
            app.now = app.decision["expires"]
        if loss == "replace":
            app.marker.write_bytes(b"{}")

    app.hook = revoke
    with pytest.raises(ValueError):
        app.inspect()
    assert app.writes == (["success", "failure"] if stage == "published" else ["failure"])
    assert not (app.path / "verified-17.json").exists()


def test_detached_review_has_to_cover_the_exact_pair_and_blob(app):
    from ops.github_app_vps import config_transition as c

    scope = production.facts(app.get, app.pr)
    with pytest.raises(ValueError, match="wrong_policy"):
        p.authorize(
            app.decision, scope, app.worker["authority"], app.worker["reviewers"], now=app.now
        )
    with pytest.raises(ValueError, match="unknown_scope"):
        owner.prepare({**scope, "policy": c.TRANSITION}, {}, "beadloom-test", 2, True, now=app.now)
    review = app.decision["review"]["review"]
    review["change"] = dict(c.CHANGE, new=c.CHANGE["old"])
    app.decision["review"]["signature"] = app.peer.sign(
        b"beadloom-review-v2\0" + p.canonical(review)
    ).hex()
    with pytest.raises(ValueError, match="config_review_required"):
        p.authorize(
            app.decision,
            scope,
            app.worker["authority"],
            app.worker["reviewers"],
            now=app.now,
            policy=c.TRANSITION,
        )


@pytest.mark.parametrize(
    "problem",
    [
        "order",
        "workflow",
        "attempt",
        "pin",
        "late-mode",
        "late-revoke",
        "late-expiry",
        "late-state",
    ],
)
def test_order_fails_closed_even_after_write_lease(app, problem):
    assert app.inspect() == "accepted"
    order = app.order()
    if problem == "order":
        order["claims"]["intent"]["proof"]["scope"]["attempt"] = 2
    if problem == "workflow":
        app.checks["check_runs"][-1]["app"]["id"] = p.GITHUB_ACTIONS
    if problem == "attempt":
        app.run["run_attempt"] += 1
    if problem == "pin":
        app.mode_bits = "100755"
    reads = []

    def hook(path):
        if merge_host.WRITE in app.leases and path == "/pulls/17":
            reads.append(path)
            if len(reads) == 3:
                if problem == "late-mode":
                    app.mode.write_bytes(b"managed\n")
                if problem == "late-revoke":
                    app.sealed.write_bytes(b"{}")
                if problem == "late-expiry":
                    app.now += 301
                if problem == "late-state":
                    app.marker.write_bytes(b"{}")

    app.hook = hook
    with pytest.raises(ValueError):
        app.apply(order)
    assert app.calls == 0
    if problem.startswith("late"):
        assert len(reads) == 3


def test_recovery_is_read_only_even_after_losing_every_live_approval(app):
    assert app.inspect() == "accepted"
    order = app.order()
    app.offline_after_send = True
    with pytest.raises(TimeoutError):
        app.apply(order)
    app.offline_after_send = False
    app.marker.unlink()
    app.sealed.unlink()
    app.now += 300000
    assert app.apply(order) == app.merge
    assert app.leases.count(merge_host.WRITE) == app.calls == 1


@pytest.mark.parametrize("problem", ["open", "wrong-bot", "wrong-main", "wrong-time", "tampered"])
def test_no_promotion_without_confirmed_in_window_squash(app, problem):
    from ops.github_app_vps import config_transition as c

    assert app.inspect() == "accepted"
    order = app.order()
    if problem != "open":
        app.apply(order)
    if problem == "wrong-bot":
        app.pr["merged_by"]["id"] = p.APP
    if problem == "wrong-main":
        app.tip = app.head
    if problem == "wrong-time":
        app.pr["merged_at"] = "2010-01-01T00:00:00Z"
    if problem == "tampered":
        order["signature"] = "0" * 128
    with pytest.raises(ValueError):
        c.promote(app.get, app.merge_cfg, order, app.owner)


def test_promotion_recovery_then_only_new_pin_on_both_sides(app):
    from ops.github_app_vps import config_transition as c

    assert app.inspect() == "accepted"
    order = app.order()
    saved = app.marker.read_bytes()
    app.apply(order)
    state = c.promote(app.get, app.merge_cfg, order, app.owner)
    app.now += 300000
    assert c.promote(app.get, app.merge_cfg, order, app.owner) == state
    app.install(state, c.PROMOTED)
    assert app.apply(order) == app.merge
    assert app.calls == 1
    with pytest.raises(ValueError):
        c.promote(app.get, app.merge_cfg, order, app.owner)
    with pytest.raises(ValueError):
        c.live(app.worker, c.PROMOTED, app.decision, now=app.now)
    app.base = app.pr["base"]["sha"] = app.merge
    app.pr.update(number=18, state="open", merged=False, merge_commit_sha="e" * 40)
    app.run["pull_requests"] = [dict(number=18, base=dict(sha=app.base), head=dict(sha=app.head))]
    app.changed[0].update(filename="release.md")
    app.sealed = app.path / "18.sealed"
    old = app.files[app.old_tree]
    app.files[app.old_tree] = app.files[app.tree]
    app.approve(c.PROMOTED)
    assert app.inspect() == "accepted"
    app.files[app.tree] = old
    assert app.inspect() == "refused"
    app.marker.write_bytes(saved)
    with pytest.raises(ValueError):
        c.live(app.worker, c.PROMOTED, app.decision, now=app.now)
    app.marker.unlink()
    with pytest.raises(OSError):
        c.live(app.worker, c.PROMOTED, app.decision, now=app.now)


def test_publication_grant_does_not_authenticate_under_the_previous_domain(app):
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    assert app.inspect() == "accepted"
    key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(app.publisher["public"]))
    with pytest.raises(InvalidSignature):
        key.verify(
            bytes.fromhex(app.packet["signature"]),
            b"beadloom-primary-check-v1\0" + p.canonical(app.packet["request"]),
        )
    app.publisher["policy"] = p.POLICY
    with pytest.raises(ValueError):
        app.put(app.packet)
    assert app.writes == ["success"]


def test_newer_signed_withdrawal_survives_replay_of_the_original_file(app):
    original = app.sealed.read_bytes()
    assert app.inspect() == "accepted"
    revoke = dict(app.decision, active=False, version=2)
    raw = ledger.seal(revoke, app.key, app.owner.private_bytes_raw().hex())
    app.sealed.write_bytes(p.canonical(raw))
    assert app.inspect() == "refused"
    app.sealed.write_bytes(original)
    assert app.inspect() == "refused"
    assert app.writes == ["success", "failure"]
    assert app.db.latest(17)["version"] == 2


def test_owner_cli_checks_live_proposal_and_requires_distinct_confirmed_squash(app, monkeypatch):
    from ops.github_app_vps import config_transition as c

    vault = app.path / "operator"
    vault.mkdir(mode=0o700)
    folder = app.path / "signed"
    folder.mkdir(mode=0o700)
    fields = production.facts(app.get, app.pr)
    (vault / "owner.json").write_bytes(
        p.canonical(
            dict(
                authority=app.worker["authority"],
                key=app.key,
                receipt_public=app.merge_cfg["receipt_public"],
            )
        )
    )
    (vault / "reviewers.json").write_bytes(p.canonical(app.worker["reviewers"]))
    review = vault / "review.json"
    review.write_bytes(p.canonical(app.decision["review"]))
    scope = vault / "scope.json"
    sealed = folder / "17.sealed"
    monkeypatch.setattr(owner, "PRIMARY", True)
    monkeypatch.setattr(owner.sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(owner.os, "umask", lambda _: None)
    monkeypatch.setattr(owner, "_private", lambda *_: app.owner)
    monkeypatch.setattr(owner, "_get", app.get)
    monkeypatch.setattr("builtins.input", lambda _: "APPROVE-CONFIG 17 aaaaaaaa")
    monkeypatch.setattr(
        owner.sys,
        "argv",
        [
            "owner",
            "approve-config",
            str(vault),
            str(scope),
            str(review),
            "beadloom-test",
            "1",
            str(sealed),
        ],
    )
    scope.write_bytes(p.canonical(dict(fields, attempt=2)))
    with pytest.raises(ValueError, match="candidate_changed"):
        owner.main()
    assert not sealed.exists()
    scope.write_bytes(p.canonical(fields))
    owner.main()
    app.sealed.write_bytes(sealed.read_bytes())
    app.install(json.loads((folder / c.STATE).read_bytes()), c.TRANSITION)
    assert app.inspect() == "accepted"
    order = app.order()
    (app.path / "main.json").write_bytes(p.canonical(app.merge_cfg))
    order_file = vault / "order.json"
    order_file.write_bytes(p.canonical(order))
    promoted = vault / "promoted.json"
    monkeypatch.setattr(
        owner.sys,
        "argv",
        ["owner", "promote-config", str(vault), str(app.path), str(order_file), str(promoted)],
    )
    monkeypatch.setattr("builtins.input", lambda _: f"PROMOTE {app.merge}")
    with pytest.raises(ValueError, match="merge_unconfirmed"):
        owner.main()
    assert not promoted.exists()
    app.apply(order)
    owner.main()
    output = promoted.read_bytes()
    owner.main()
    assert promoted.read_bytes() == output
    assert json.loads(output)["claims"]["policy"] == c.PROMOTED
    local_pin = vault / "owner.json"
    local_pin.write_bytes(
        p.canonical(dict(json.loads(local_pin.read_bytes()), receipt_public="0" * 64))
    )
    with pytest.raises(ValueError, match="unknown_receipt_issuer"):
        owner.main()


def _attempts(app, table):
    import sqlite3
    from contextlib import closing

    with closing(sqlite3.connect(app.path / "integration.db")) as db:
        if table == "merges":
            return db.execute("SELECT request,intent FROM merges WHERE result IS NULL").fetchall()
        return db.execute("SELECT request,intent FROM unsent_merges ORDER BY rowid").fetchall()


@pytest.mark.parametrize("reason", ["mode", "expiry", "missing", "withdrawn"])
def test_failed_final_authorization_releases_only_an_unsent_request(app, monkeypatch, reason):
    assert app.inspect() == "accepted"
    order = app.order()
    read = handoff.read
    reservations = []
    original = app.sealed.read_bytes()

    def revoke_after_commit(*args, **kwargs):
        pending = _attempts(app, "merges")
        if pending and not reservations:
            reservations.extend(pending)
            if reason == "mode":
                app.mode.write_bytes(b"managed\n")
            elif reason == "missing":
                app.sealed.unlink()
            elif reason == "withdrawn":
                app.sealed.write_bytes(b"{}")
            else:
                app.now += 301
                raise ValueError("stale_merge_approval")
        return read(*args, **kwargs)

    monkeypatch.setattr(handoff, "read", revoke_after_commit)
    with pytest.raises((ValueError, FileNotFoundError)):
        app.apply(order)
    assert app.calls == 0 and len(reservations) == 1
    assert _attempts(app, "merges") == []
    assert _attempts(app, "unsent") == reservations
    app.mode.write_bytes(b"owner-review-v1\n")
    app.sealed.write_bytes(original)
    app.now += 1
    assert app.inspect() == "accepted"
    replacement = app.order()
    assert replacement != order
    assert app.apply(replacement) == app.merge
    assert app.apply(replacement) == app.merge
    assert app.calls == 1
    assert _attempts(app, "unsent") == reservations


@pytest.mark.parametrize(
    "error", [ValueError("transition_disabled"), FileNotFoundError("missing")]
)
def test_transport_exception_is_never_an_unsent_authorization_failure(app, monkeypatch, error):
    assert app.inspect() == "accepted"
    order = app.order()
    invoked = []

    def interrupted(*args):
        invoked.append(args)
        raise error

    monkeypatch.setattr(app, "squash", interrupted)
    with pytest.raises(ValueError):
        app.apply(order)
    pending = _attempts(app, "merges")
    assert len(pending) == 1
    with pytest.raises(ValueError, match="merge_unconfirmed"):
        app.apply(order)
    assert len(invoked) == app.leases.count(merge_host.WRITE) == 1
    assert _attempts(app, "merges") == pending
    merger = integration.Merger(app.path, app.boundary, app.get, interrupted, app.rules)
    other = dict(order["claims"]["intent"]["candidate"], number=18)
    with pytest.raises(ValueError, match="unresolved_previous_merge"):
        merger.apply(other, lambda: True)
    assert len(invoked) == 1


@pytest.mark.parametrize("problem", ["old-policy", "other-pin", "missing", "offline"])
def test_a_previous_success_cannot_refresh_a_handoff_without_the_publisher(
    app, problem, monkeypatch
):
    from contextlib import closing

    assert app.inspect() == "accepted"
    order = app.order()
    app.now += 151
    if problem == "old-policy":
        app.publisher["policy"] = p.POLICY
    if problem == "other-pin":
        app.publisher["config_sha256"] = "0" * 64
    if problem == "missing":
        app.publisher.clear()
    if problem == "offline":

        def offline(_packet):
            raise TimeoutError

        monkeypatch.setattr(app, "put", offline)
    with pytest.raises((ValueError, KeyError, TimeoutError)):
        app.inspect()
    assert not (app.path / "verified-17.json").exists()
    with pytest.raises(FileNotFoundError):
        app.apply(order)
    assert app.calls == 0
    with closing(app.db.connect()) as db:
        events = [r[0] for r in db.execute("SELECT event FROM audit ORDER BY id")]
    assert events.count("accepted") == 1
    if problem in ("offline", "missing"):
        assert "withdrawn" not in events
        assert production.remember(app.db, 17) is not None
        assert app.writes == ["success"]
    else:
        assert events.count("withdrawn") == 1
        assert app.writes == ["success", "failure"]


def test_reconfirmation_is_read_only_and_cannot_recreate_a_changed_check(app):
    assert app.inspect() == "accepted"
    app.now += 151
    assert app.inspect() == "accepted"
    assert app.writes == ["success"]
    assert app.packet["request"]["confirm_run"] == 99
    app.checks["check_runs"][-1]["id"] = 100
    with pytest.raises(ValueError, match="confirmation_changed"):
        app.put(app.packet)
    app.checks["check_runs"].pop()
    app.checks["total_count"] -= 1
    with pytest.raises(ValueError, match="confirmation_changed"):
        app.put(app.packet)
    assert app.writes == ["success"]


def test_publisher_readback_delay_does_not_extend_handoff(app):
    assert app.inspect() == "accepted"
    app.now += 151
    start = app.now

    def delay(stage):
        if stage == "publisher":
            app.now += 5

    app.hook = delay
    assert app.inspect() == "accepted"
    assert app.now == start + 5
    proof = handoff.read(app.merge_cfg, 17, now=app.now)
    assert proof["expires"] == start + 150


def _delay_state_read(app, monkeypatch, trigger, expires):
    from pathlib import Path

    read = Path.read_bytes
    seen = []

    def advance(path):
        result = read(path)
        if path == app.marker and not seen and trigger():
            seen.append(path)
            app.now = expires
        return result

    monkeypatch.setattr(Path, "read_bytes", advance)
    return seen


@pytest.mark.parametrize("lifetime", ["workflow", "handoff", "order"])
def test_expiry_inside_last_merge_authority_read_never_sends(app, monkeypatch, lifetime):
    if lifetime == "workflow":
        app.now = app.decision["expires"] - 1
    assert app.inspect() == "accepted"
    order = app.order()
    if lifetime == "order":
        order = integration.sign(
            app.owner, order["claims"]["intent"], issued=app.now, expires=app.now + 1
        )
    if lifetime == "handoff":
        app.now += 149
    seen = _delay_state_read(app, monkeypatch, lambda: bool(_attempts(app, "merges")), app.now + 1)
    with pytest.raises(ValueError):
        app.apply(order)
    assert seen and app.calls == 0
    assert not _attempts(app, "merges")
    assert len(_attempts(app, "unsent")) == 1


@pytest.mark.parametrize("operation", ["publication", "handoff"])
def test_expiry_inside_the_last_state_read_blocks_the_effect(app, monkeypatch, operation):
    app.now = app.decision["expires"] - 1
    stages = []
    if operation == "publication":
        app.hook = stages.append
    else:
        chmod = handoff.os.fchmod

        def written(fd, bits):
            chmod(fd, bits)
            stages.append("publishing-handoff")

        monkeypatch.setattr(handoff.os, "fchmod", written)
    boundary = "publisher" if operation == "publication" else "publishing-handoff"
    seen = _delay_state_read(app, monkeypatch, lambda: boundary in stages, app.now + 1)
    with pytest.raises(ValueError):
        app.inspect()
    assert seen
    assert "success" not in app.writes or operation == "handoff"
    assert not (app.path / "verified-17.json").exists()


def _read_only_restart(path, cfg, order, responses):
    """A fresh process gets no writer and no live owner approval."""
    import os

    class ReadOnly:
        @contextmanager
        def lease(self, kind):
            assert kind == merge_host.READ
            yield kind

        def get(self, token, route):
            assert token == merge_host.READ
            return responses[route]

    return os.getpid(), merge_host.main_merge(ReadOnly(), path, cfg, order)


def test_lost_merge_reply_is_reconciled_in_a_read_only_process(app, monkeypatch):
    import os
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context

    assert app.inspect() == "accepted"
    order = app.order()
    app.offline_after_send = True
    with pytest.raises(TimeoutError):
        app.apply(order)
    assert len(_attempts(app, "merges")) == 1
    app.offline_after_send = False
    app.sealed.unlink()
    app.marker.unlink()
    responses = {
        route: app.get(route)
        for route in ("/pulls/17", "/git/ref/heads/main", f"/git/commits/{app.merge}")
    }
    monkeypatch.setenv("BEADLOOM_APP_PROFILE", "primary")
    with ProcessPoolExecutor(1, mp_context=get_context("spawn")) as pool:
        pid, sha = pool.submit(
            _read_only_restart, app.path, app.merge_cfg, order, responses
        ).result(timeout=30)
    assert pid != os.getpid() and sha == app.merge
    assert not _attempts(app, "merges")
    assert app.apply(order) == app.merge
    assert app.calls == app.leases.count(merge_host.WRITE) == 1


def test_reconfirmation_cannot_be_repurposed_or_overwrite_a_newer_refusal(app):
    assert app.inspect() == "accepted"
    first = app.packet["request"]
    app.now += 151
    app.db = ledger.Ledger(app.path, app.key, app.worker["authority"])
    assert app.inspect() == "accepted"
    confirmation = app.packet
    request = confirmation["request"]
    assert request["version"] == first["version"]
    assert request["confirm_run"] == 99
    stripped = dict(request)
    del stripped["confirm_run"]
    with pytest.raises(ValueError, match="invalid_grant"):
        app.put(dict(confirmation, request=stripped))
    original = app.sealed.read_bytes()
    app.sealed.write_bytes(b"{}")
    assert app.inspect() == "refused"
    app.sealed.write_bytes(original)
    with pytest.raises(ValueError, match="stale_grant"):
        app.put(confirmation)
    assert app.writes == ["success", "failure"]


@pytest.mark.parametrize(
    "stage",
    [
        "published",
        "confirmed",
        "before-order",
        "after-order",
        "after-final-target",
    ],
)
def test_same_receipt_on_another_check_run_never_reaches_squash(app, monkeypatch, stage):
    def replace_id():
        row = app.checks["check_runs"][-1]
        assert row["id"] == 99 and row["name"] == p.CHECK
        row["id"] = 101

    if stage != "published":
        assert app.inspect() == "accepted"
    if stage in ("published", "confirmed"):
        send = app.put

        def put(packet):
            response = send(packet)
            if response["conclusion"] == "success":
                replace_id()
            return response

        monkeypatch.setattr(app, "put", put)
        with pytest.raises(ValueError):
            app.inspect()
        assert not (app.path / "verified-17.json").exists()
    elif stage == "before-order":
        replace_id()
        with pytest.raises(ValueError):
            app.order()
    else:
        order = app.order()
        if stage == "after-order":
            replace_id()
        else:
            reads = []

            def hook(route):
                if merge_host.WRITE in app.leases and route == "/pulls/17":
                    reads.append(route)
                    if len(reads) == 3:
                        replace_id()

            app.hook = hook
        with pytest.raises(ValueError):
            app.apply(order)
    assert app.calls == 0


@pytest.mark.parametrize("response", ["lost", "wrong-id", "boolean"])
def test_check_run_is_bound_to_publication_response_or_unique_readback(app, monkeypatch, response):
    original = Installation.__call__

    def publish(self, path, method="GET", body=None):
        row = original(self, path, method, body)
        if method == "POST":
            if response == "lost":
                raise TimeoutError
            return dict(row, id=101 if response == "wrong-id" else True)
        return row

    monkeypatch.setattr(Installation, "__call__", publish)
    if response == "lost":
        assert app.inspect() == "accepted"
        assert app.writes == ["success"]
        proof = handoff.read(app.merge_cfg, 17, now=app.now)
        assert proof["workflow_check_id"] == 99
        order = app.order()
        assert order["claims"]["intent"]["proof"]["workflow_check_id"] == 99
        assert app.apply(order) == app.merge
        assert app.calls == 1
    else:
        with pytest.raises(ValueError):
            app.inspect()
        assert not (app.path / "verified-17.json").exists()


@pytest.mark.parametrize(
    "stage", ["first-read", "before-lease", "authorize", "final-sources", "before-send", "last"]
)
def test_a_refused_order_stays_spent_after_unpause_but_fresh_consent_is_distinct(
    app, monkeypatch, stage
):
    assert app.inspect() == "accepted"
    order = app.order()
    read = handoff.read

    checks = []
    targets = []

    def observe(route):
        if "/check-runs?" in route:
            checks.append(route)
        if route == "/pulls/17":
            targets.append(route)

    def pause(*args, **kwargs):
        if stage == {
            (0, 0): "first-read",
            (1, 0): "before-lease",
            (1, 1): "authorize",
            (2, 2): "final-sources",
            (3, 3): "before-send",
            (4, 3): "last",
        }.get((len(checks), len(targets))):
            app.mode.write_bytes(b"paused\n")
        return read(*args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(app, "hook", observe)
        patch.setattr(handoff, "read", pause)
        with pytest.raises(ValueError, match="transition_disabled"):
            app.apply(order)
    assert app.calls == 0
    assert not _attempts(app, "merges")
    if stage in ("first-read", "before-lease"):
        assert merge_host.WRITE not in app.leases
    app.mode.write_bytes(b"owner-review-v1\n")
    for replay in (order, dict(order, signature=order["signature"].upper())):
        with pytest.raises(ValueError, match="order_retired"):
            app.apply(replay)
    assert app.calls == 0
    replacement = app.order()
    assert replacement["claims"]["issued"] == order["claims"]["issued"]
    assert replacement["claims"]["order_id"] != order["claims"]["order_id"]
    assert app.apply(replacement) == app.merge
    assert app.calls == 1


def test_bad_signature_cannot_consume_the_authentic_order(app):
    assert app.inspect() == "accepted"
    order = app.order()
    with pytest.raises(ValueError, match="invalid_merge_signature"):
        app.apply(dict(order, signature="00" * 64))
    assert merge_host.WRITE not in app.leases
    assert app.apply(order) == app.merge
    assert app.calls == 1


def test_unrecorded_early_refusal_blocks_writes_without_claiming_dispatch(app, monkeypatch):
    assert app.inspect() == "accepted"
    order = app.order()
    app.mode.write_bytes(b"paused\n")

    def unavailable(*args, **kwargs):
        raise OSError("archive unavailable")

    with monkeypatch.context() as patch:
        patch.setattr(integration, "_record_unsent", unavailable)
        with pytest.raises(OSError, match="archive unavailable"):
            app.apply(order)
    assert not _attempts(app, "merges")
    app.mode.write_bytes(b"owner-review-v1\n")
    for attempt in (order, app.order()):
        with pytest.raises(ValueError, match="incomplete_order_checks"):
            app.apply(attempt)
    with pytest.raises(ValueError, match="execution_unconfirmed"):
        merge_host.export_receipt(app.path, app.merge_cfg, order)
    assert app.calls == 0 and merge_host.WRITE not in app.leases


def test_missing_known_check_does_not_authorize_another_post(app):
    assert app.inspect() == "accepted"
    app.checks["check_runs"].pop()
    app.checks["total_count"] -= 1
    with pytest.raises(ValueError):
        app.inspect()
    assert app.writes == ["success"]
    assert production.remember(app.db, 17) is not None
    assert not (app.path / "verified-17.json").exists()


@pytest.mark.parametrize(
    "situation", ["unused", "cancelled", "other-attempt", "other-generation", "pending"]
)
def test_only_the_dispatched_order_can_recover_or_promote(app, monkeypatch, situation):
    from ops.github_app_vps import config_transition as c

    assert app.inspect() == "accepted"
    other = app.order()
    if situation == "cancelled":
        read = handoff.read

        def pause(*args, **kwargs):
            if _attempts(app, "merges"):
                app.mode.write_bytes(b"paused\n")
            return read(*args, **kwargs)

        with monkeypatch.context() as patch:
            patch.setattr(handoff, "read", pause)
            with pytest.raises(ValueError):
                app.apply(other)
        app.mode.write_bytes(b"owner-review-v1\n")
    actual = app.order()
    if situation in ("other-attempt", "other-generation"):
        intent = other["claims"]["intent"]
        if situation == "other-attempt":
            intent["proof"]["scope"]["attempt"] += 1
        else:
            intent["proof"]["version"] += 1
        other = integration.sign(app.owner, intent, issued=app.now, expires=app.now + 300)
    assert actual["claims"]["intent"]["candidate"] == other["claims"]["intent"]["candidate"]
    if situation == "pending":
        app.offline_after_send = True
        with pytest.raises(TimeoutError):
            app.apply(actual)
        app.offline_after_send = False
    else:
        assert app.apply(actual) == app.merge
    pending = _attempts(app, "merges")
    assert len(pending) == int(situation == "pending")
    issued = app.leases.count(merge_host.WRITE)
    assert issued == (2 if situation == "cancelled" else 1)
    with pytest.raises(ValueError, match="wrong_execution_order"):
        app.apply(other)
    assert _attempts(app, "merges") == pending
    assert app.apply(actual) == app.merge
    with pytest.raises(ValueError):
        c.promote(app.get, app.merge_cfg, other, app.owner)
    state = c.promote(app.get, app.merge_cfg, actual, app.owner)
    assert state["claims"]["order"] == p.digest(actual)
    assert app.calls == 1
    assert app.leases.count(merge_host.WRITE) == issued


def test_a_separate_receipt_is_required_even_with_a_confirmed_squash(app):
    from ops.github_app_vps import config_transition as c

    assert app.inspect() == "accepted"
    order = app.order()
    assert app.apply(order) == app.merge
    receipt = app.path / "merge-receipt.json"
    assert receipt.is_file()
    raw = receipt.read_bytes()
    receipt.unlink()
    with pytest.raises((ValueError, FileNotFoundError)):
        c.promote(app.get, app.merge_cfg, order, app.owner)
    assert app.apply(order) == app.merge
    assert receipt.read_bytes() == raw
    assert app.calls == 1


def test_receipt_key_is_explicit_private_and_never_automatically_replaced(app):
    key = app.path / "receipt.key"
    assert key.stat().st_mode & 0o777 == 0o600
    raw = key.read_bytes()
    with pytest.raises(FileExistsError):
        merge_host.init_receipt_key(app.path)
    assert key.read_bytes() == raw
    assert app.inspect() == "accepted"
    order = app.order()
    key.unlink()
    with pytest.raises(FileNotFoundError):
        app.apply(order)
    assert app.calls == 0 and not key.exists()


@pytest.mark.parametrize(
    "problem", ["mismatch", "public", "private", "hardlink", "symlink", "access"]
)
def test_untrusted_receipt_key_prevents_dispatch(app, problem):
    import os

    assert app.inspect() == "accepted"
    order = app.order()
    key = app.path / "receipt.key"
    if problem == "mismatch":
        app.merge_cfg["receipt_public"] = "0" * 64
    if problem == "public":
        app.merge_cfg["receipt_public"] = app.merge_cfg["owner"]
    if problem == "private":
        key.write_bytes(Ed25519PrivateKey.generate().private_bytes_raw())
    if problem == "hardlink":
        os.link(key, app.path / "another")
    if problem == "symlink":
        backing = key.rename(app.path / "moved")
        key.symlink_to(backing)
    if problem == "access":
        key.chmod(0o644)
    with pytest.raises(ValueError):
        app.apply(order)
    assert app.calls == 0 and merge_host.WRITE not in app.leases


@pytest.mark.parametrize("failure", ["lost", "wrong-receipt", "key-rotated", "delayed"])
def test_proof_issuance_faults_do_not_retry_an_already_confirmed_squash(app, monkeypatch, failure):
    from ops.github_app_vps import config_transition as c

    assert app.inspect() == "accepted"
    order = app.order()
    key = app.path / "receipt.key"
    original = key.read_bytes()
    proof = app.path / c.RECEIPT
    with monkeypatch.context() as patch:
        if failure == "lost":
            link = merge_host.os.link

            def unavailable(*args):
                link(*args)
                raise OSError("reply lost")

            patch.setattr(merge_host.os, "link", unavailable)
        elif failure == "wrong-receipt":
            proof.write_bytes(b"{}")
        elif failure == "key-rotated":
            app.before = lambda: key.write_bytes(Ed25519PrivateKey.generate().private_bytes_raw())
        else:

            def unavailable(*args):
                raise OSError("unavailable")

            patch.setattr(merge_host.os, "link", unavailable)
        with pytest.raises((ValueError, OSError)):
            app.apply(order)
    assert app.calls == 1 and not _attempts(app, "merges")
    if failure == "wrong-receipt":
        assert proof.read_bytes() == b"{}"
        proof.unlink()
    if failure == "key-rotated":
        key.write_bytes(original)
    app.now += 300000
    assert app.apply(order) == app.merge
    raw = proof.read_bytes()
    assert merge_host.export_receipt(app.path, app.merge_cfg, order) == app.merge
    assert proof.read_bytes() == raw
    assert app.calls == app.leases.count(merge_host.WRITE) == 1
    state = c.promote(app.get, app.merge_cfg, order, app.owner)
    assert state["claims"]["execution"] == json.loads(raw)


def test_an_owner_signature_cannot_replace_the_distinct_receipt_signer(app):
    from ops.github_app_vps import config_transition as c

    assert app.inspect() == "accepted"
    order = app.order()
    with pytest.raises(ValueError, match="execution_unconfirmed"):
        merge_host.export_receipt(app.path, app.merge_cfg, order)
    assert app.apply(order) == app.merge
    path = app.path / c.RECEIPT
    receipt = json.loads(path.read_bytes())
    receipt["signature"] = app.owner.sign(c.RECEIPT_DOMAIN + p.canonical(receipt["claims"])).hex()
    path.write_bytes(p.canonical(receipt))
    with pytest.raises(ValueError, match="merge_receipt_signature"):
        c.promote(app.get, app.merge_cfg, order, app.owner)
    assert app.calls == 1


def test_a_promoted_state_requires_matching_issuer_pins_even_after_installation(app):
    from ops.github_app_vps import config_transition as c

    assert app.inspect() == "accepted"
    order = app.order()
    app.apply(order)
    state = c.promote(app.get, app.merge_cfg, order, app.owner)
    app.install(state, c.PROMOTED)
    for cfg in (app.worker, app.publisher, app.merge_cfg):
        scope = dict(number=18, base=app.merge)
        c.live(cfg, c.PROMOTED, scope, now=app.now)
        with pytest.raises(ValueError):
            c.live(dict(cfg, receipt_public="0" * 64), c.PROMOTED, scope, now=app.now)


def _publisher_state(app):
    import sqlite3
    from contextlib import closing

    with closing(sqlite3.connect(app.path / "publications.sqlite3")) as db:
        return (
            db.execute("SELECT pr,version,body,run FROM publications").fetchall(),
            db.execute("SELECT head,run FROM known_runs").fetchall(),
        )


def test_initial_grant_replay_preserves_publication_and_allows_next_refresh(app):
    assert app.inspect() == "accepted"
    write = app.packet
    original = _publisher_state(app)
    assert original[0][0][-1] == 99
    seen = []
    app.hook = seen.append
    app.now += 1
    assert app.put(write)["run"] == 99
    assert "publisher" in seen
    assert _publisher_state(app) == original
    assert app.inspect() == "accepted"
    assert app.packet["request"]["confirm_run"] == 99
    assert app.put(write)["run"] == 99
    assert app.writes == ["success"]
    assert _publisher_state(app) == original


@pytest.mark.parametrize(
    "event",
    [
        "unknown",
        "reissued",
        "old-policy",
        "withdrawn",
        "deadline",
        "missing",
        "changed",
        "failed",
        "offline",
    ],
)
def test_failed_original_grant_replay_keeps_publisher_generation(app, event):
    assert app.inspect() == "accepted"
    write = app.packet
    app.now += 1
    if event == "unknown":
        write = dict(write, signature="0" * 128)
    elif event == "reissued":
        request = write["request"]
        write = github.grant(
            dict(request, expires=app.now + 30),
            request["body"],
            app.worker["signing"],
            now=app.now,
        )
    elif event == "old-policy":
        app.publisher["policy"] = p.POLICY
    elif event == "withdrawn":
        app.sealed.write_bytes(b"{}")
    elif event == "deadline":
        app.now = write["request"]["expires"]
    elif event == "missing":
        app.checks["check_runs"].pop()
        app.checks["total_count"] -= 1
    elif event == "changed":
        app.checks["check_runs"][-1]["id"] = 101
    elif event == "failed":
        app.checks["check_runs"][-1]["conclusion"] = "failure"
    else:

        def unavailable(stage):
            if stage == "publisher":
                raise TimeoutError

        app.hook = unavailable
    before = _publisher_state(app)
    with pytest.raises((ValueError, TimeoutError)):
        app.put(write)
    assert _publisher_state(app) == before
    assert app.writes == ["success"]


@pytest.mark.parametrize(
    "mutation", ["after-target", "during-final-checks", "queued", "new-suite"]
)
def test_changed_attempt_with_old_green_jobs_after_reservation_cannot_send(app, mutation):
    assert app.inspect() == "accepted"
    order = app.order()
    target_reads = []
    changed = []

    def hook(path):
        if merge_host.WRITE not in app.leases or changed:
            return
        if path == "/pulls/17":
            target_reads.append(path)
        if len(target_reads) != 3:
            return
        if mutation == "after-target" or "/check-runs?" in path:
            changed.append(path)
            if mutation == "new-suite":
                app.run["check_suite_id"] += 1
            elif mutation == "queued":
                app.run["status"] = "queued"
            else:
                app.run["run_attempt"] += 1
                app.run["status"] = "queued"

    app.hook = hook
    with pytest.raises(ValueError):
        app.apply(order)
    assert changed and app.calls == 0
    assert _attempts(app, "merges") == []
    assert len(_attempts(app, "unsent")) == 1


@pytest.mark.parametrize("stage", ["before-publication", "before-handoff"])
def test_worker_reads_attempt_again_after_last_results(app, monkeypatch, stage):
    from copy import deepcopy

    get = app.get
    selected = []
    touched = []
    returned = []
    send = app.put

    def put(packet):
        result = send(packet)
        returned.append(True)
        return result

    monkeypatch.setattr(app, "put", put)

    def hook(path):
        if path == "latest":
            selected.append(path)
        if (
            selected
            and "/check-runs?" in path
            and not touched
            and (stage == "before-publication") == (not returned)
        ):
            app.run.update(status="queued", run_attempt=2)
            touched.append(path)

    app.hook = hook
    monkeypatch.setattr(app, "get", lambda path: deepcopy(get(path)))
    with pytest.raises(ValueError):
        app.inspect()
    assert touched and not (app.path / "verified-17.json").exists()
    assert app.writes == (["failure"] if stage == "before-publication" else ["success", "failure"])


@pytest.mark.parametrize("answer", ["acknowledged", "lost"])
def test_a_delayed_check_creation_never_creates_a_second_check(app, monkeypatch, answer):
    actual = Installation.__call__
    methods = []
    hidden = [True]
    monkeypatch.setattr(github.time, "sleep", lambda _s: None)

    def delayed(self, path, method="GET", body=None):
        methods.append((method, path))
        row = actual(self, path, method, body)
        if method == "POST" and body["conclusion"] == "success" and answer == "lost":
            raise TimeoutError
        if hidden[0] and method == "GET" and "/check-runs?" in path and self.writes:
            return dict(total_count=8, check_runs=row["check_runs"][:8])
        return row

    monkeypatch.setattr(Installation, "__call__", delayed)
    with pytest.raises(ValueError):
        app.inspect()
    assert [m for m, _ in methods].count("POST") == 1
    assert not (app.path / "verified-17.json").exists()
    if answer == "lost":
        assert app.writes == ["success"]
        assert production.remember(app.db, 17) is not None
        app.db = ledger.Ledger(app.path, app.key, app.worker["authority"])
        for _ in range(2):
            with pytest.raises(ValueError):
                production.withdraw(app, app.db, app.worker, 17)
            assert production.remember(app.db, 17) is not None
        hidden[0] = False
        production.withdraw(app, app.db, app.worker, 17)
    assert app.writes == ["success", "failure"]
    assert any(method == "GET" and path.endswith("/check-runs/99") for method, path in methods)
    assert [m for m, _ in methods].count("POST") == 1
    assert not production.remember(app.db, 17)


def _signed_publication(app):
    receipt, jobs, *_ = production.evaluate(app.get, app.pr, app.decision, app.worker)
    state = dict(
        app.decision,
        jobs=jobs,
        observed_run=None,
        approval=_hash(app.sealed.read_bytes()),
        approval_generation=app.decision["version"],
        config_sha256=_hash(app.marker.read_bytes()),
    )
    body = dict(
        name=p.CHECK,
        head_sha=app.head,
        status="completed",
        conclusion="success",
        external_id=receipt,
    )
    return github.grant(state, body, app.worker["signing"], now=app.now)


@pytest.mark.parametrize("reply", ["known", "lost"])
@pytest.mark.parametrize("next_action", ["replay", "withdraw"])
def test_restart_after_unobserved_post_can_only_reconcile_the_original_id(
    app, monkeypatch, reply, next_action
):
    import sqlite3
    from contextlib import closing
    from copy import deepcopy

    initial = _signed_publication(app)
    original = Installation.__call__
    visible = [False]
    methods = []
    monkeypatch.setattr(github.time, "sleep", lambda _s: None)

    def delayed(self, path, method="GET", body=None):
        methods.append(method)
        row = original(self, path, method, body)
        if method == "POST" and reply == "lost":
            raise TimeoutError
        if not visible[0] and method == "GET" and self.writes:
            if "/check-runs?" in path:
                return dict(check_runs=deepcopy(row["check_runs"][:8]), total_count=8)
            raise TimeoutError
        return deepcopy(row)

    monkeypatch.setattr(Installation, "__call__", delayed)
    with pytest.raises(ValueError, match="unconfirmed_publication"):
        app.put(initial)

    def pending():
        with closing(sqlite3.connect(app.path / "publications.sqlite3")) as db:
            return db.execute("SELECT head FROM post_intents").fetchall()

    expected = [(app.head,)] if reply == "lost" else []
    assert pending() == expected
    assert _publisher_state(app)[1] == ([] if reply == "lost" else [(app.head, 99)])
    message = initial
    if next_action == "withdraw":
        state = dict(initial["request"], version=2)
        denial = dict(state["body"], conclusion="failure", external_id="sha256:" + "f" * 64)
        message = github.grant(state, denial, app.worker["signing"], now=app.now)
    with pytest.raises((ValueError, TimeoutError)):
        app.put(message)
    assert pending() == expected and methods.count("POST") == 1
    if next_action == "withdraw":
        with pytest.raises(ValueError, match="stale_grant"):
            app.put(initial)
    visible[0] = True
    assert app.put(message)["run"] == 99
    assert not pending()
    assert _publisher_state(app)[0][0][-1] == 99
    assert methods.count("POST") == 1
    assert methods.count("PATCH") == int(next_action == "withdraw")


def _renew_transition(app):
    from ops.github_app_vps import config_transition as c

    fresh = dict(
        app.decision,
        version=app.decision["version"] + 1,
        issued=app.now,
        expires=app.now + 72 * 3600,
    )
    reviewed = dict(fresh["review"]["review"], approval_generation=fresh["version"])
    fresh["review"] = dict(
        fresh["review"],
        review=reviewed,
        signature=app.peer.sign(b"beadloom-review-v2\0" + p.canonical(reviewed)).hex(),
    )
    raw = p.canonical(ledger.seal(fresh, app.key, app.owner.private_bytes_raw().hex()))
    app.sealed.write_bytes(raw)
    app.install(c.permit(app.owner, fresh, raw), c.TRANSITION)
    app.decision = fresh


@pytest.mark.parametrize("change", ["external_id", "conclusion"])
@pytest.mark.parametrize("stage", ["worker", "publisher", "final-worker"])
def test_disputed_result_cannot_revalidate_the_same_owner_generation(
    app, change, stage, monkeypatch
):
    from copy import deepcopy

    assert app.inspect() == "accepted"
    order = app.order()
    unused = app.order()
    original = deepcopy(app.checks["check_runs"][-1])

    def dispute():
        app.checks["check_runs"][-1][change] = (
            "failure" if change == "conclusion" else "sha256:" + "9" * 64
        )

    if stage == "worker":
        dispute()
    elif stage == "publisher":

        def hook(event):
            if event == "publisher":
                dispute()
                app.hook = lambda _: None

        app.hook = hook
    else:
        send = app.put

        def put(request):
            reply = send(request)
            if reply["conclusion"] == "success":
                dispute()
            return reply

        monkeypatch.setattr(app, "put", put)

    with pytest.raises(ValueError):
        app.inspect()
    if stage == "final-worker":
        monkeypatch.setattr(app, "put", send)
    assert app.writes == ["success", "failure"]
    assert not (app.path / "verified-17.json").exists()
    for restored in [False, True]:
        app.now += 45
        app.db = ledger.Ledger(app.path, app.key, app.worker["authority"])
        if restored:
            app.checks["check_runs"][-1] = deepcopy(original)
        if stage == "publisher":
            with pytest.raises(ValueError, match="owner_approval_disputed"):
                app.inspect()
        else:
            assert app.inspect() == "refused"
        assert not (app.path / "verified-17.json").exists()
        assert app.writes.count("success") == 1
        with pytest.raises((OSError, ValueError)):
            app.apply(order)
    _renew_transition(app)
    assert app.inspect() == "accepted"
    with pytest.raises(ValueError, match="order_retired"):
        app.apply(order)
    with pytest.raises(ValueError, match="handoff_changed"):
        app.apply(unused)
    assert app.apply(app.order()) == app.merge
    assert app.calls == 1


@pytest.mark.parametrize("change", ["external_id", "conclusion"])
@pytest.mark.parametrize("sample", [1, 2, 3, 4])
def test_merge_alone_remembers_a_disputed_generation(app, change, sample):
    import sqlite3
    from contextlib import closing

    assert app.inspect() == "accepted"
    order = app.order()
    original = dict(app.checks["check_runs"][-1])
    samples = []

    def dispute(route):
        if "/check-runs?" in route:
            samples.append(route)
            if len(samples) == sample:
                app.checks["check_runs"][-1][change] = (
                    "failure" if change == "conclusion" else "sha256:" + "9" * 64
                )

    app.hook = dispute
    with pytest.raises(ValueError, match="owner_approval_disputed"):
        app.apply(order)
    assert len(samples) == sample and app.calls == 0
    assert not _attempts(app, "merges")
    with closing(sqlite3.connect(app.path / "integration.db")) as db:
        proof = order["claims"]["intent"]["proof"]
        row = db.execute(
            "SELECT repository,number,generation,serial,fingerprint,receipt,observed "
            "FROM disputed_approvals"
        ).fetchone()
        assert row[:6] == (
            p.RID,
            17,
            proof["version"],
            proof["publication_serial"],
            p.digest(order["claims"]),
            original["external_id"],
        )
        observed = json.loads(row[6])
        assert observed["id"] == original["id"]
        assert observed[change] == app.checks["check_runs"][-1][change]
    app.hook = lambda _: None
    app.checks["check_runs"][-1] = original
    # Each invocation reopens the private Merge store. Neither of the other
    # services has observed the contradiction, even on a read-only refresh.
    assert app.inspect() == "accepted"
    with pytest.raises(ValueError, match="owner_approval_disputed"):
        app.apply(app.order())
    assert app.calls == 0
    _renew_transition(app)
    assert app.inspect() == "accepted"
    assert app.apply(app.order()) == app.merge
    assert app.calls == 1


def _restart_disputed_order(path, cfg, order):
    from unittest.mock import patch

    with patch.object(merge_host.time, "time", return_value=order["claims"]["issued"]):
        return _read_only_restart(path, cfg, order, {})


def test_merge_dispute_survives_republication_and_process_restart(app, monkeypatch):
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context

    assert app.inspect() == "accepted"
    order = app.order()
    app.checks["check_runs"][-1]["conclusion"] = "failure"
    with pytest.raises(ValueError, match="owner_approval_disputed"):
        app.apply(order)
    app.checks["check_runs"][-1]["conclusion"] = "success"
    app.mode.write_bytes(b"paused\n")
    assert app.inspect() == "refused"
    app.mode.write_bytes(b"owner-review-v1\n")
    assert app.inspect() == "accepted"
    replacement = app.order()
    initial = order["claims"]["intent"]["proof"]
    refreshed = replacement["claims"]["intent"]["proof"]
    assert refreshed["version"] == initial["version"]
    assert refreshed["publication_serial"] > initial["publication_serial"]
    monkeypatch.setenv("BEADLOOM_APP_PROFILE", "primary")
    with ProcessPoolExecutor(1, mp_context=get_context("spawn")) as pool:
        future = pool.submit(_restart_disputed_order, app.path, app.merge_cfg, replacement)
        with pytest.raises(ValueError, match="owner_approval_disputed"):
            future.result(timeout=30)
    assert app.calls == 0


@pytest.mark.parametrize("event", ["timeout", "missing", "different-id", "in-progress"])
def test_merge_does_not_dispute_an_unconfirmed_result(app, event):
    assert app.inspect() == "accepted"
    order = app.order()
    original = dict(app.checks["check_runs"][-1])

    def outage(route):
        if "/check-runs?" in route:
            raise TimeoutError

    if event == "timeout":
        app.hook = outage
    elif event == "missing":
        app.checks["check_runs"].pop()
        app.checks["total_count"] -= 1
    elif event == "different-id":
        app.checks["check_runs"][-1].update(id=101, conclusion="failure")
    else:
        app.checks["check_runs"][-1].update(status="in_progress", conclusion=None)
    with pytest.raises((ValueError, TimeoutError)):
        app.apply(order)
    assert app.calls == 0
    app.hook = lambda _: None
    app.checks["check_runs"][8:] = [original]
    app.checks["total_count"] = 9
    with pytest.raises(ValueError, match="order_retired"):
        app.apply(order)
    assert app.apply(app.order()) == app.merge
    assert app.calls == 1


def test_read_only_refresh_preserves_the_publication_serial_and_existing_order(app):
    assert app.inspect() == "accepted"
    order = app.order()
    app.now += 151
    assert app.inspect() == "accepted"
    current = handoff.read(app.merge_cfg, 17, now=app.now)
    assert (
        current["publication_serial"] == order["claims"]["intent"]["proof"]["publication_serial"]
    )
    assert app.apply(order) == app.merge
    assert app.writes == ["success"]


def test_temporary_pause_does_not_dispute_approval_but_republication_needs_new_order(app):
    assert app.inspect() == "accepted"
    order = app.order()
    app.mode.write_bytes(b"paused\n")
    assert app.inspect() == "refused"
    app.now += 1
    app.mode.write_bytes(b"owner-review-v1\n")
    app.db = ledger.Ledger(app.path, app.key, app.worker["authority"])
    assert app.inspect() == "accepted"
    assert app.decision["version"] == 1
    with pytest.raises(ValueError, match="handoff_changed"):
        app.apply(order)
    assert app.apply(app.order()) == app.merge
    assert app.calls == 1


@pytest.mark.parametrize("event", ["temporary-outage", "new-after-pause"])
def test_a_noncontradictory_failure_allows_a_fresh_publication_and_order(app, event):
    assert app.inspect() == "accepted"
    old = app.order()
    if event == "temporary-outage":

        def down(path):
            if "/check-runs?" in path:
                app.hook = lambda _: None
                raise TimeoutError

        app.hook = down
    else:
        app.mode.write_bytes(b"paused\n")
    assert app.inspect() == "refused"
    if event == "new-after-pause":
        _renew_transition(app)
        app.mode.write_bytes(b"owner-review-v1\n")
    app.db = ledger.Ledger(app.path, app.key, app.worker["authority"])
    assert app.inspect() == "accepted"
    new = app.order()
    new_proof = new["claims"]["intent"]["proof"]
    old_proof = old["claims"]["intent"]["proof"]
    assert new_proof["publication_serial"] > old_proof["publication_serial"]
    assert new_proof["version"] == (2 if event == "new-after-pause" else 1)
    with pytest.raises(ValueError, match="handoff_changed"):
        app.apply(old)
    assert app.calls == 0
    assert app.apply(new) == app.merge
    assert app.calls == 1


@pytest.mark.parametrize("event", ["grant", "decision", "mode", "sealed"])
def test_creation_commit_cannot_outlast_the_authority_for_post(app, monkeypatch, event):
    import sqlite3
    from contextlib import closing

    if event == "decision":
        app.now = app.decision["expires"] - 1
    original = sqlite3.connect
    committed = []

    class SlowStore(sqlite3.Connection):
        def __exit__(self, *args):
            result = super().__exit__(*args)
            if not committed and self.execute("SELECT COUNT(*) FROM post_intents").fetchone()[0]:
                committed.append(app.now)
                if event == "grant":
                    app.now += 30
                if event == "decision":
                    app.now += 1
                if event == "mode":
                    app.mode.write_bytes(b"managed\n")
                if event == "sealed":
                    app.sealed.write_bytes(b"{}")
            return result

    def connect(path, *args, **kw):
        if str(path).endswith("publications.sqlite3"):
            kw["factory"] = SlowStore
        return original(path, *args, **kw)

    monkeypatch.setattr(sqlite3, "connect", connect)
    with pytest.raises(ValueError):
        app.inspect()
    assert committed and app.writes == ["failure"]
    with closing(original(app.path / "publications.sqlite3")) as db:
        assert db.execute("SELECT count(*) FROM post_intents").fetchone() == (0,)
        assert db.execute("SELECT count(*) FROM unsent_posts").fetchone() == (1,)


@pytest.mark.parametrize(
    "failure", ["lost-before-dispatch", "lost-after-dispatch", "confirmed", "direct"]
)
@pytest.mark.parametrize("change", ["receipt", "conclusion", "none"])
def test_the_last_confirmed_check_survives_a_withdrawal_attempt(app, monkeypatch, failure, change):
    from copy import deepcopy

    assert app.inspect() == "accepted"
    order = app.order()

    def alter():
        row = app.checks["check_runs"][-1]
        if change == "receipt":
            row["external_id"] = "sha256:" + "f" * 64
        if change == "conclusion":
            row["conclusion"] = "cancelled"

    def inspect():
        try:
            return app.inspect()
        except (ValueError, OSError):
            return "blocked"

    if failure == "direct":
        alter()
        original = app.get

        def hidden(path):
            result = deepcopy(original(path))
            if "/check-runs?" in path:
                return dict(check_runs=result["check_runs"][:8], total_count=8)
            return result

        with monkeypatch.context() as patch:
            patch.setattr(app, "get", hidden)
            patch.setattr(app, "check_runs", lambda _: deepcopy(app.checks["check_runs"][:8]))
            assert inspect() != "accepted"
    else:
        app.mode.write_bytes(b"paused\n")
        original = app.put

        def interrupted(packet):
            if failure == "lost-before-dispatch":
                raise TimeoutError
            result = original(packet)
            if failure == "lost-after-dispatch":
                raise TimeoutError
            return result

        with monkeypatch.context() as patch:
            patch.setattr(app, "put", interrupted)
            assert inspect() != "accepted"
        app.mode.write_bytes(b"owner-review-v1\n")
        alter()

    for _ in range(3):
        app.now += 45
        app.db = ledger.Ledger(app.path, app.key, app.worker["authority"])
        outcome = inspect()
        if outcome == "accepted":
            break
    if change == "none":
        assert outcome == "accepted"
    else:
        assert outcome != "accepted" and app.writes.count("success") == 1
        assert not (app.path / "verified-17.json").exists()
        _renew_transition(app)
        assert app.inspect() == "accepted"
    with pytest.raises(ValueError, match="handoff_changed"):
        app.apply(order)
    assert app.apply(app.order()) == app.merge
    assert app.calls == 1


@pytest.mark.parametrize("event", ["grant", "sealed", "mode"])
def test_a_committed_patch_is_rechecked_before_entering_transport(app, monkeypatch, event):
    import sqlite3
    from contextlib import closing

    assert app.inspect() == "accepted"
    app.mode.write_bytes(b"paused\n")
    assert app.inspect() == "refused"
    _renew_transition(app)
    app.mode.write_bytes(b"owner-review-v1\n")
    original = sqlite3.connect
    reached = []

    class SlowStore(sqlite3.Connection):
        def __exit__(self, *args):
            result = super().__exit__(*args)
            if not reached and self.execute("SELECT COUNT(*) FROM pending_patches").fetchone()[0]:
                reached.append(True)
                if event == "grant":
                    app.now += 30
                if event == "mode":
                    app.mode.write_bytes(b"managed\n")
                if event == "sealed":
                    app.sealed.write_bytes(b"{}")
            return result

    def connect(path, *args, **kw):
        if str(path).endswith("publications.sqlite3"):
            kw["factory"] = SlowStore
        return original(path, *args, **kw)

    monkeypatch.setattr(sqlite3, "connect", connect)
    with pytest.raises(ValueError):
        app.inspect()
    assert reached and app.writes == ["success", "failure"]
    with closing(original(app.path / "publications.sqlite3")) as db:
        assert db.execute("SELECT count(*) FROM pending_patches").fetchone() == (0,)
        assert db.execute("SELECT run FROM unsent_posts").fetchall() == [(99,)]


@pytest.mark.parametrize("case", ["transport", "archive-failed"])
def test_incomplete_or_uncertain_cancellation_never_clears_the_post_fence(app, monkeypatch, case):
    import sqlite3
    from contextlib import closing

    write = _signed_publication(app)
    original = sqlite3.connect
    entered = []
    if case == "transport":
        api = Installation.__call__

        def transport(self, path, method="GET", body=None):
            if method == "POST":
                entered.append(True)
                raise ValueError("transition_disabled")
            return api(self, path, method, body)

        monkeypatch.setattr(Installation, "__call__", transport)
    else:

        class ReadonlyArchive(sqlite3.Connection):
            def __exit__(self, *args):
                result = super().__exit__(*args)
                if self.execute("SELECT count(*) FROM post_intents").fetchone()[0]:
                    self.execute(
                        "CREATE TRIGGER IF NOT EXISTS stop_record BEFORE DELETE ON post_intents "
                        "BEGIN SELECT RAISE(ABORT,'disk fault'); END;"
                    )
                    app.mode.write_bytes(b"paused\n")
                return result

        def connect(path, *args, **kw):
            if str(path).endswith("publications.sqlite3"):
                kw["factory"] = ReadonlyArchive
            return original(path, *args, **kw)

        monkeypatch.setattr(sqlite3, "connect", connect)

    with pytest.raises(ValueError if case == "transport" else sqlite3.IntegrityError):
        app.put(write)
    monkeypatch.setattr(sqlite3, "connect", original)
    app.mode.write_bytes(b"owner-review-v1\n")
    with pytest.raises(ValueError, match="publication_pending"):
        app.put(write)
    assert len(entered) == int(case == "transport")
    with closing(original(app.path / "publications.sqlite3")) as db:
        assert db.execute("SELECT COUNT(*) FROM post_intents").fetchone() == (1,)


def test_transition_fixture_uses_only_the_primary_deployment_profile(app):
    assert production.PREFIX == github.PREFIX == "/repos/" + p.REPO
    assert github.DOMAIN == b"beadloom-primary-check-v1\0"
    assert ledger.DOMAIN == b"beadloom-owner-evidence-v1\0"
    assert handoff.APPROVAL == ledger.DOMAIN
    assert events.RID == p.RID
    assert events.WORKFLOW == p.WORKFLOW


def test_repository_event_does_not_queue_closed_prs_before_active_work(app):
    for number in range(1, 51):
        app.db.schedule(number)
        app.db.reschedule(number, "closed", 86400)
    app.db.schedule(114)
    app.db.reschedule(114, "accepted", 90)
    app.db.schedule(0)
    assert app.db.next_pr() == 114
    app.db.reschedule(114, "accepted", 90)
    assert app.db.next_pr() is None
    app.db.schedule(1)
    assert app.db.next_pr() == 1


def test_transition_cannot_reuse_a_review_after_owner_renewal(app):
    from ops.github_app_vps import config_transition as c

    assert app.inspect() == "accepted"
    before = len(app.writes)
    fresh = dict(app.decision, version=app.decision["version"] + 1)
    raw = p.canonical(ledger.seal(fresh, app.key, app.owner.private_bytes_raw().hex()))
    app.sealed.write_bytes(raw)
    app.install(c.permit(app.owner, fresh, raw), c.TRANSITION)
    assert app.inspect() != "accepted"
    assert "success" not in app.writes[before:]
