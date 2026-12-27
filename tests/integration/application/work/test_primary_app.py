"""Source binding tests for the owner-operated Beadloom installation."""

import copy
import json

import pytest
from ops.github_app_vps import primary
from tests.support.primary_forge import branch_protection, ci_results


def _approved():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    def sign(key, domain, body):
        return key.sign(
            domain + json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
        ).hex()

    owner, peer = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
    peer_id = peer.public_key().public_bytes_raw().hex()
    files = [["public.md", "added", "f" * 40]]
    review = dict(
        repository=1152008756,
        number=12,
        head="a" * 40,
        base="b" * 40,
        files=files,
        reviewer="peer",
        approval_generation=1,
        run=45,
        attempt=1,
        verdict="PASS",
        findings=[],
    )
    record = dict(
        review=review, public=peer_id, signature=sign(peer, b"beadloom-review-v2\0", review)
    )
    expected = dict(
        number=12,
        head="a" * 40,
        base="b" * 40,
        branch="codex/test",
        files=files,
        run=45,
        attempt=1,
        tree="d" * 40,
        merge_tree="e" * 40,
    )
    payload = dict(
        **expected,
        repository=primary.RID,
        app=primary.APP,
        installation=primary.INSTALLATION,
        work="beadloom-abcd.1",
        policy=primary.POLICY,
        version=1,
        active=True,
        issued=100,
        expires=1000,
        review=record,
    )
    return expected, payload, owner.public_key().public_bytes_raw().hex(), peer_id


@pytest.mark.parametrize(
    "problem",
    [
        "missing",
        "embedded-key",
        "same-principal",
        "altered",
        "signature",
        "scope",
        "tree",
        "attempt",
        "expired",
        "future",
        "wrong-policy",
        "wrong-repo",
        "no-work",
        "withdrawn",
    ],
)
def test_review_and_owner_scope_are_both_required(problem):
    observed, payload, owner, peer = _approved()

    def check(now=200):
        primary.authorize(payload, observed, owner, [peer], now=now)

    check()
    now = 200
    if problem == "missing":
        payload.pop("review")
    elif problem == "embedded-key":
        peer = "1" * 64
    elif problem == "same-principal":
        owner = peer
    elif problem == "altered":
        payload["review"]["review"]["reviewer"] = "other"
    elif problem == "signature":
        payload["review"]["signature"] = "0" * 128
    elif problem == "scope":
        observed["files"] = []
    elif problem == "tree":
        observed["merge_tree"] = "a" * 40
    elif problem == "attempt":
        observed["attempt"] = 2
    elif problem == "expired":
        now = 1000
    elif problem == "future":
        now = 99
    elif problem == "wrong-policy":
        payload["policy"] = "managed"
    elif problem == "wrong-repo":
        payload["repository"] = 1501004300
    elif problem == "no-work":
        payload["work"] = ""
    elif problem == "withdrawn":
        payload["active"] = False
    with pytest.raises((KeyError, ValueError)):
        check(now)


def test_changes_to_governance_inputs_or_untrusted_candidate_are_blocked():
    import base64
    import hashlib

    from ops.github_app_vps.production import verify_definition

    source = b"checked source"
    content = dict(
        type="file",
        path=primary.FILE,
        encoding="base64",
        content=base64.b64encode(source).decode(),
    )
    verify_definition(content, primary.FILE, hashlib.sha256(source).hexdigest())
    for bad in [
        dict(content, type="symlink"),
        dict(content, path="other"),
        dict(content, content=""),
        dict(content, encoding="other"),
    ]:
        with pytest.raises(ValueError):
            verify_definition(bad, primary.FILE, hashlib.sha256(source).hexdigest())


def test_repeated_delivery_reuses_decision_but_reversal_advances(tmp_path):
    from ops.github_app_vps.ledger import Ledger, keys
    from ops.github_app_vps.production import decision_id

    key, _, public = keys()
    db = Ledger(tmp_path, key, public)
    assert decision_id(db, 12, "first") == decision_id(db, 12, "first") == 1
    assert decision_id(db, 12, "withdrawn") == 2
    assert decision_id(db, 12, "first") == 3
    assert decision_id(db, 13, "other") == 1


def test_missing_or_changed_external_mode_disables_owner_only_path(tmp_path):
    from ops.github_app_vps.production import transition

    mode = tmp_path / "mode"
    cfg = {"mode_file": str(mode)}
    with pytest.raises(OSError):
        transition(cfg)
    mode.write_text("owner-review-v1\n")
    transition(cfg)
    mode.write_text("managed\n")
    with pytest.raises(ValueError, match="journal"):
        transition(cfg)


def test_pending_success_is_withdrawn_on_close_or_lost_binding(tmp_path):
    from ops.github_app_vps import production
    from ops.github_app_vps.ledger import Ledger, keys

    encryption, signing, public = keys()
    ledger = Ledger(tmp_path, encryption, public)
    head, base = "a" * 40, "b" * 40
    production.remember(ledger, 12, head, base)
    packets = []

    class Remote:
        def put(self, packet):
            body = packet["request"]["body"]
            packets.append(body)
            return {**body, "run": 1}

        def get(self, path):
            return {"number": 12, "state": "closed", "base": {"repo": {"id": primary.RID}}}

    for _ in range(2):
        assert production.inspect_pr(Remote(), ledger, {"signing": signing}, 12)[0] == "closed"
    assert len(packets) == 1
    assert packets[0]["head_sha"] == head and packets[0]["conclusion"] == "failure"


def test_approval_substitution_does_not_import_another_pr(tmp_path, monkeypatch):
    from ops.github_app_vps import ledger, production

    _, data, _, _ = _approved()
    key, secret, public = ledger.keys()
    monkeypatch.setattr(ledger, "PRIMARY", True)
    monkeypatch.setattr(production.time, "time", lambda: 200)
    db = ledger.Ledger(tmp_path, key, public)
    db.accept(ledger.seal(data, key, secret), now=200)
    wrong = ledger.seal(dict(data, number=13), key, secret)
    (tmp_path / "12.sealed").write_bytes(ledger.canonical(wrong))
    with pytest.raises(ValueError, match="wrong_pr_file"):
        production.load(db, {"inbox": str(tmp_path)}, 12)
    assert db.latest(13) is None


@pytest.mark.parametrize("stage", ["read", "write"])
def test_expiry_while_check_is_in_flight_revokes_success(tmp_path, monkeypatch, stage):
    from ops.github_app_vps import github, production
    from ops.github_app_vps.ledger import Ledger, keys

    key, signing, public = keys()
    db = Ledger(tmp_path, key, public)
    mode = tmp_path / "mode"
    mode.write_text("owner-review-v1\n")
    (tmp_path / "12.sealed").write_text("test")
    head, base = "a" * 40, "b" * 40
    receipt = "sha256:" + "e" * 64
    pr = {"head": {"sha": head}, "base": {"sha": base}}
    decision = dict(expires=100, version=1, run=1, attempt=1)
    t = [93]
    monkeypatch.setattr(production.time, "time", lambda: t[0])
    monkeypatch.setattr(production, "current", lambda *a: pr)
    monkeypatch.setattr(production, "load", lambda *a, **k: decision)
    monkeypatch.setattr(
        production, "evaluate", lambda *a: (receipt, {}, None, None, production.time.monotonic())
    )
    monkeypatch.setattr(primary, "latest", lambda *a: None)
    sent = []

    class Remote:
        def check_runs(self, sha):
            if stage == "read":
                t[0] = 101
                return [
                    dict(
                        name=primary.CHECK,
                        app={"id": github.APP},
                        head_sha=head,
                        status="completed",
                        conclusion="success",
                        external_id=receipt,
                    )
                ]
            return []

        def put(self, packet):
            body = packet["request"]["body"]
            sent.append(body["conclusion"])
            t[0] = 101
            return dict(body, run=1)

    with pytest.raises(ValueError, match="stale_approval"):
        production.inspect_pr(
            Remote(), db, dict(mode_file=str(mode), signing=signing, inbox=str(tmp_path)), 12
        )
    assert sent[-1] == "failure" and not production.remember(db, 12)
    with db.connect() as c:
        assert c.execute("SELECT COUNT(*) FROM audit WHERE event='accepted'").fetchone()[0] == 0


def test_existing_failure_targets_known_run_even_with_ambiguous_names():
    from ops.github_app_vps import github

    body = dict(
        name=primary.CHECK,
        head_sha="b" * 40,
        status="completed",
        conclusion="failure",
        external_id="sha256:" + "a" * 64,
    )
    last = dict(body, id=71, app={"id": github.APP}, conclusion="success")

    def api(path, method="GET", data=None):
        assert path.endswith("/check-runs/71")
        if method == "PATCH":
            last.update(data)
        return dict(last)

    assert github.publish(api, body, known_id=71)["conclusion"] == "failure"
    last["app"]["id"] = 1
    with pytest.raises(ValueError, match="wrong_prior_run"):
        github.publish(api, body, known_id=71)


@pytest.mark.parametrize("stage", ["latest", "after_write", "stable"])
def test_new_attempt_blocks_publication_and_revokes_racing_success(tmp_path, monkeypatch, stage):
    from ops.github_app_vps import github, production
    from ops.github_app_vps.ledger import Ledger, keys

    key, signing, public = keys()
    db = Ledger(tmp_path, key, public)
    mode = tmp_path / "mode"
    mode.write_text("owner-review-v1\n")
    (tmp_path / "12.sealed").write_text("test")
    run, jobs, checks = ci_results()
    run["head_branch"] = "codex/test"
    observed, decision, owner, peer = _approved()
    pr = {
        "number": 12,
        "head": {"sha": observed["head"], "ref": observed["branch"]},
        "base": {"sha": observed["base"]},
        "merge_commit_sha": "e" * 40,
    }
    monkeypatch.setattr(production.time, "time", lambda: 200)
    monkeypatch.setattr(production, "current", lambda *a: pr)
    monkeypatch.setattr(production, "facts", lambda *a: observed)
    monkeypatch.setattr(production, "load", lambda *a, **k: decision)
    monkeypatch.setattr(production, "verify_definition", lambda *a: None)
    outcomes = []

    class Remote:
        def get(self, path):
            if path.endswith("/protection"):
                return branch_protection(primary.REQUIRED)
            if "/rules/" in path:
                return []
            if "/contents/" in path:
                return {}
            if "/jobs?" in path:
                return jobs
            if "/check-runs?" in path:
                return checks
            if path.endswith("/runs/45"):
                return run
            raise AssertionError(path)

        def check_runs(self, sha):
            if stage == "latest":
                checks["check_runs"][0]["status"] = "in_progress"
            return checks["check_runs"]

        def put(self, packet):
            body = packet["request"]["body"]
            outcomes.append(body["conclusion"])
            if stage == "after_write":
                run["run_attempt"] = 2
            checks["check_runs"] = [
                *checks["check_runs"][:8],
                dict(body, id=1234, app={"id": github.APP}),
            ]
            checks["total_count"] = 9
            return dict(body, run=1234)

    cfg = dict(
        mode_file=str(mode),
        signing=signing,
        inbox=str(tmp_path),
        authority=owner,
        reviewers=[peer],
    )
    if stage == "stable":
        assert production.inspect_pr(Remote(), db, cfg, 12)[0] == "accepted"
        assert outcomes == ["success"]
    else:
        with pytest.raises(ValueError):
            production.inspect_pr(Remote(), db, cfg, 12)
        if stage == "latest":
            assert "success" not in outcomes
        else:
            assert outcomes == ["success", "failure"]


def test_pin_only_the_existing_contexts_then_add_the_app():
    assert len(primary.ACTIONS) == len(set(primary.ACTIONS)) == 8
    before = branch_protection(
        {n: 15368 if n.startswith("tests-locale") else None for n in primary.ACTIONS}
    )
    unchanged = copy.deepcopy(before)
    pinned = primary.patch(before, add_app=False)
    assert before == unchanged
    assert set(pinned) == {"strict", "checks"}
    assert pinned["strict"] is True
    assert pinned["checks"] == [{"context": n, "app_id": 15368} for n in primary.ACTIONS]
    bound = branch_protection(dict.fromkeys(primary.ACTIONS, 15368))
    after = primary.patch(bound, add_app=True)
    assert after["checks"] == [
        *pinned["checks"],
        {"context": "beadloom/workflow", "app_id": 6274449},
    ]
    assert primary.protection(bound) == 8
    assert primary.protection(branch_protection(primary.REQUIRED)) == 9


def test_primary_callbacks_require_real_installation_and_correct_workflow(tmp_path, monkeypatch):
    import hmac

    from ops.github_app_vps import events

    for field in ("RID", "REPO", "INSTALLATION", "WORKFLOW", "APP"):
        monkeypatch.setattr(events, field, getattr(primary, field))
    monkeypatch.setattr(events, "PRIMARY", True)

    def send(payload, key="delivery-1"):
        body = json.dumps(payload).encode()
        signature = "sha256=" + hmac.digest(b"test", body, "sha256").hex()
        return events.accept(tmp_path, b"test", "workflow_run", key, signature, body)

    data = dict(
        repository={"id": primary.RID, "full_name": primary.REPO},
        workflow_run={
            "event": "pull_request",
            "workflow_id": primary.WORKFLOW,
            "head_sha": "a" * 40,
        },
    )
    for case in [data, dict(data, installation={"id": 194171932})]:
        with pytest.raises(ValueError):
            send(case)
    data["installation"] = {"id": primary.INSTALLATION}
    assert send(data) == "queued"
    assert send(data) == "duplicate"
    data["workflow_run"]["workflow_id"] = 458261549
    assert send(data, "delivery-2") == "ignored"
    assert len(events.pending(tmp_path)) == 1


def test_checkout_control_files_never_replace_deployed_policy():
    # A proposal can change its own config, but the approved digests stay external.
    import base64

    from ops.github_app_vps.production import verify_definition

    for path, digest in primary.DEFINITIONS.items():
        changed = dict(
            path=path,
            type="file",
            encoding="base64",
            content=base64.b64encode(b"work: {}").decode(),
        )
        with pytest.raises(ValueError, match="pinned_input_changed"):
            verify_definition(changed, path, digest)


def test_primary_credentials_omit_private_owner_key_and_separate_leases(tmp_path, monkeypatch):
    from ops.github_app_vps import events, package
    from ops.github_app_vps.ledger import keys

    monkeypatch.setattr(events, "PRIMARY", True)
    key, _, owner = keys()
    _, _, reviewer = keys()
    (tmp_path / "webhook.key").write_text("fixture")
    (tmp_path / "owner.json").write_text(json.dumps(dict(authority=owner, key=key)))
    (tmp_path / "reviewers.json").write_text(json.dumps([reviewer]))
    (tmp_path / "owner.pem").write_bytes(b"fixture-pem")
    out = tmp_path / "services"
    package.primary_ingress(tmp_path, out)
    package.primary_services(tmp_path, out, observe_until=0)
    roles = {f.stem: json.loads(f.read_bytes()) for f in out.iterdir()}
    assert set(roles) == {"issuer", "receiver", "publisher", "worker"}
    assert roles["worker"]["queue"] == roles["receiver"]["queue"]
    assert roles["worker"]["lease"] == roles["issuer"]["read"] != roles["publisher"]["lease"]
    assert roles["worker"]["authority"] == owner and roles["worker"]["reviewers"] == [reviewer]
    assert roles["worker"]["observe_until"] == 0
    assert "fixture-pem" not in json.dumps(roles)
    assert all("authority_secret" not in cfg for cfg in roles.values())


@pytest.mark.parametrize(
    "problem",
    ["issuer", "extra", "duplicate", "strict", "admin", "force", "context", "pr", "partial"],
)
def test_unknown_or_weakened_protection_is_never_replaced(problem):
    rules = branch_protection(dict.fromkeys(primary.ACTIONS, 15368))
    status = rules["required_status_checks"]
    if problem == "issuer":
        status["checks"][0]["app_id"] = 6270967
    elif problem == "extra":
        status["checks"].append({"context": "site-e2e", "app_id": 15368})
    elif problem == "duplicate":
        status["checks"][-1] = status["checks"][0]
    elif problem == "strict":
        status["strict"] = False
    elif problem == "admin":
        rules["enforce_admins"]["enabled"] = False
    elif problem == "force":
        rules["allow_force_pushes"]["enabled"] = True
    elif problem == "context":
        status["contexts"][-1] = "unknown"
    elif problem == "pr":
        rules.pop("required_pull_request_reviews")
    else:
        status["checks"][2]["app_id"] = None
    with pytest.raises(ValueError):
        primary.patch(rules, add_app=True)


@pytest.mark.parametrize(
    "problem",
    [
        "other-pr",
        "other-workflow",
        "issuer",
        "old-base",
        "attempt",
        "duplicate",
        "truncated",
        "job",
        "same-name",
        "skipped",
        "run",
        "different-sha",
        "fork",
    ],
)
def test_jobs_bind_workflow_attempt_pr_and_provider(problem):
    run, jobs, checks = ci_results()

    def verify():
        return primary.results(12, "a" * 40, "b" * 40, run, jobs, checks)

    assert len(verify()) == 8
    if problem == "other-pr":
        run["pull_requests"].append(dict(number=23))
    elif problem == "other-workflow":
        run["workflow_id"] = 458261549
    elif problem == "issuer":
        checks["check_runs"][0]["app"]["id"] = 6274449
    elif problem == "old-base":
        run["pull_requests"][0]["base"]["sha"] = "e" * 40
    elif problem == "attempt":
        jobs["jobs"][0]["run_attempt"] = 2
    elif problem == "duplicate":
        checks["check_runs"].append(checks["check_runs"][0])
        checks["total_count"] += 1
    elif problem == "truncated":
        jobs["total_count"] += 1
    elif problem == "job":
        jobs["jobs"][0]["id"] = 666
    elif problem == "same-name":
        checks["check_runs"].append(dict(checks["check_runs"][0], id=101, name="Gate"))
        checks["total_count"] += 1
    elif problem == "skipped":
        checks["check_runs"][2]["conclusion"] = "skipped"
    elif problem == "run":
        jobs["jobs"][0]["run_id"] = 40
    elif problem == "different-sha":
        checks["check_runs"][0]["head_sha"] = "c" * 40
    else:
        run["head_repository"]["id"] = 1
    with pytest.raises(ValueError):
        verify()


def test_reviewer_must_authorize_this_generation_even_with_the_same_git_inputs():
    observed, payload, owner, peer = _approved()
    primary.authorize(payload, observed, owner, [peer], now=200)
    renewed = dict(payload, version=payload["version"] + 1)
    with pytest.raises(ValueError, match="review_generation"):
        primary.authorize(renewed, observed, owner, [peer], now=200)


@pytest.mark.parametrize("value", [True, 1.0, "1", None, 0, 2])
def test_review_generation_is_a_required_exact_integer(value):
    observed, payload, owner, peer = _approved()
    review = payload["review"]["review"]
    if value is None:
        del review["approval_generation"]
    else:
        review["approval_generation"] = value
    with pytest.raises(ValueError, match="review_generation"):
        primary.authorize(payload, observed, owner, [peer], now=200)


def test_relabelling_the_signed_generation_or_ci_attempt_cannot_renew_it():
    observed, payload, owner, peer = _approved()
    renewed = copy.deepcopy(payload)
    renewed["version"] = renewed["review"]["review"]["approval_generation"] = 2
    with pytest.raises(ValueError, match="review_signature"):
        primary.authorize(renewed, observed, owner, [peer], now=200)
    for field in ("run", "attempt"):
        changed = dict(payload)
        changed[field] += 1
        with pytest.raises(ValueError, match="review_changed"):
            primary.authorize(
                changed, dict(observed, **{field: changed[field]}), owner, [peer], now=200
            )
