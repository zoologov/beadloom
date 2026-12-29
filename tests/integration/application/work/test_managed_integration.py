"""Protected integration uses the actual writer, a detached verifier and a separate writer."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from dataclasses import replace

import pytest
from tests.support.independent_verifier import APP, Trial, candidate_scenario
from tests.support.managed_integration import (
    ChangingTarget,
    Forge,
    _journal,
    _managed_path,
    _merger,
)

from beadloom.application.work.tracker import TrackerError
from beadloom.infrastructure.work_host.journal import JournalError


@pytest.fixture
def ready(tmp_path):
    return candidate_scenario(tmp_path / "host")


def test_locked_publication_covers_every_confirmed_step_and_excludes_other_writers(ready):
    owner = ready.coordinator()
    certificate = owner.certificate()
    with owner.publication() as (observed, seal):
        assert observed == certificate and seal.sequence == certificate.sequence == 18
        assert seal.requests == 28 and seal.effects == 47 and seal.records == 10
        assert seal.digest.startswith("sha256:")
        with pytest.raises(JournalError, match="authority_busy"):
            owner.certificate()
    with ready.coordinator().publication() as (_, reopened):
        assert reopened == seal


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE requests SET receipt=NULL WHERE request_id='submit-scope'",
        "UPDATE effects SET evidence=NULL WHERE rowid=1",
        "UPDATE effects SET position=31 WHERE rowid=1",
        "UPDATE requests SET expected=2 WHERE request_id='submit-scope'",
        "DELETE FROM requests WHERE request_id='approve-scope'",
        "UPDATE requests SET receipt=NULL WHERE item='@project-records' AND expected=0",
    ],
)
def test_incomplete_or_discontinuous_history_cannot_be_published(ready, statement):
    owner = ready.coordinator()
    with closing(sqlite3.connect(owner.store.directory / "journal.db")) as db, db:
        assert db.execute(statement).rowcount == 1
    with pytest.raises(JournalError), owner.publication():
        pytest.fail("accepted damaged history")


def test_unchanged_certificate_does_not_conceal_rewritten_effect_evidence(ready):
    owner = ready.coordinator()
    with owner.publication() as (before, seal):
        pass
    with closing(sqlite3.connect(owner.store.directory / "journal.db")) as db, db:
        db.execute("UPDATE effects SET evidence='changed' WHERE rowid=1")
    with owner.publication() as (after, changed):
        assert after == before
        assert changed.digest != seal.digest


@pytest.fixture
def independent(ready, tmp_path):
    coordinator = ready.coordinator()
    trial = Trial(tmp_path, (ready.rig.controls.root, coordinator.b, coordinator.certificate()))
    with coordinator.publication() as (certificate, seal):
        verifier = replace(trial.verifier(), journal=lambda: (seal, 1))
    return trial, verifier, certificate, seal


def test_published_check_binds_the_journal_and_revocation_generation(independent):
    trial, verifier, _, seal = independent
    result = verifier.verify()
    assert result["external_id"] != trial.verifier().verify()["external_id"]
    trial.api.runs.append(dict(result, id=733, app={"id": APP}))
    assert len(verifier.complete(run_id=79).checks) == 9
    changed = replace(seal, digest="sha256:" + "c" * 64)
    for channel in [lambda: (changed, 1), lambda: (seal, 2)]:
        with pytest.raises(TrackerError, match="receipt_mismatch"):
            replace(verifier, journal=channel).complete(run_id=79)


def test_journal_changes_inside_a_verification_are_refused(independent):
    _, verifier, _, seal = independent
    history = iter([(seal, 1), (seal, 2)])
    with pytest.raises(TrackerError, match="journal_changed"):
        replace(verifier, journal=lambda: next(history)).verify()
    with pytest.raises(TrackerError, match="journal_mismatch"):
        replace(verifier, journal=lambda: (replace(seal, sequence=seal.sequence - 1), 1)).verify()


def test_signed_writer_and_independent_vault_are_both_required(ready, independent):
    from ops.github_app_vps import managed
    from ops.github_app_vps.ledger import keys

    trial, _, _, _ = independent
    state, opened = _journal(ready, trial)
    signed = opened()
    result = signed.verify()
    trial.api.runs.append(dict(result, id=733, app={"id": APP}))
    assert len(signed.complete(run_id=79).checks) == 9
    with pytest.raises(ValueError):
        managed.attach(
            trial.verifier(),
            public=keys()[2],
            generation=3,
            current=lambda: state["current"],
            clock=lambda: 110,
        )
    trial.proofs.pop()
    trial.publish()
    with pytest.raises(TrackerError):
        signed.verify()


@pytest.mark.parametrize(
    "change", ["expiry", "revoked", "different_pr", "changed_history", "rollback"]
)
def test_journal_head_must_remain_current_during_remote_checks(ready, independent, change):
    from copy import deepcopy

    trial, _, _, _ = independent
    state, opened = _journal(ready, trial)
    verifier = opened()
    trial.api.runs.append(dict(verifier.verify(), id=733, app={"id": APP}))

    def during_sample(path):
        if "/jobs?" not in path:
            return
        trial.api.change = None
        packet = deepcopy(state["current"])
        if change == "expiry":
            state["now"] = 200
        if change == "revoked":
            packet = None
        if change == "different_pr":
            packet["claims"]["number"] = 18
        if change == "changed_history":
            packet["claims"]["seal"]["digest"] = "sha256:" + "d" * 64
        if change == "rollback":
            packet["claims"]["generation"] = 2
        if change in {"different_pr", "changed_history", "rollback"}:
            packet["signature"] = state["reissue"](packet["claims"])
        state["current"] = packet

    trial.api.change = during_sample
    reason = "checkpoint_unavailable" if change == "revoked" else "checkpoint_changed"
    with pytest.raises(ValueError, match=reason):
        verifier.complete(run_id=79)


@pytest.mark.parametrize(
    "bad", ["second", "always", "hidden", "extra", "target", "inactive", "other", "wrong-role"]
)
def test_exclusive_writer_must_be_verified_from_full_server_policy(bad):
    from ops.github_app_vps.integration import Boundary

    fence = Boundary("team/shop", 42, "main", 91, 6543, 88, APP)
    rules = dict(fence.definition(), id=91, source_type="Repository", source="team/shop")
    visible = [
        dict(
            type="update",
            ruleset_id=91,
            ruleset_source_type="Repository",
            ruleset_source="team/shop",
        )
    ]
    fence.check(rules, visible)
    if bad == "second":
        rules["bypass_actors"].append(
            dict(actor_type="RepositoryRole", actor_id=5, bypass_mode="always")
        )
    if bad == "always":
        rules["bypass_actors"][0]["bypass_mode"] = "always"
    if bad == "hidden":
        rules.pop("bypass_actors")
    if bad == "extra":
        visible.append({"type": "update", "ruleset_id": 88})
    if bad == "target":
        rules["conditions"]["ref_name"]["include"] = ["~ALL"]
    if bad == "inactive":
        rules["enforcement"] = "disabled"
    if bad == "other":
        rules["source"] = "someone/else"
    if bad == "wrong-role":
        rules["bypass_actors"][0]["actor_id"] = APP
    with pytest.raises(ValueError):
        fence.check(rules, visible)


def test_merger_cannot_be_check_issuer_or_use_administrative_bypass():
    from ops.github_app_vps.integration import Boundary

    with pytest.raises(ValueError):
        Boundary("team/shop", 42, "main", 91, APP, 88, APP)


def test_trial_branch_window_cannot_cover_main_or_authorize_another_repository():
    from copy import deepcopy

    from ops.github_app_vps import merge_host, primary

    f = Forge()
    b = "codex/merge-trial-demo"
    rules = dict(f.rules, **merge_host.window(b))
    rules.update(source=primary.REPO, current_user_can_bypass="never")
    live = deepcopy(rules)
    cfg = dict(window=rules, branch=b, candidate={"head": f.head})

    def get(path):
        if path == "/rulesets/91":
            return live
        if path == "/branches/main/protection":
            return dict(
                enforce_admins={"enabled": True},
                allow_force_pushes={"enabled": False},
                allow_deletions={"enabled": False},
                required_pull_request_reviews={},
                required_status_checks=dict(
                    strict=True,
                    contexts=list(primary.REQUIRED),
                    checks=[dict(context=k, app_id=v) for k, v in primary.REQUIRED.items()],
                ),
            )
        return dict(check_runs=[], total_count=0)

    assert merge_host.check_window(get, cfg)
    for label, value in [
        ("source", "another/repo"),
        ("current_user_can_bypass", "always"),
        ("bypass_actors", [{"actor_id": 1}]),
        ("conditions", {}),
        ("enforcement", "disabled"),
    ]:
        live = deepcopy(rules)
        live[label] = value
        with pytest.raises(ValueError):
            merge_host.check_window(get, cfg)
    with pytest.raises(ValueError):
        merge_host.window("main")


def test_retarget_after_reservation_stops_before_transport(tmp_path):
    f = Forge()
    runner = _merger(tmp_path, f)
    identity = runner.candidate(17)

    def change():
        f.pr["base"]["ref"] = "other"
        return True

    with pytest.raises(ValueError, match="retargeted"):
        runner.apply(identity, lambda: True, before_send=change)
    assert f.calls == 0
    with runner.locked() as db:
        assert db.execute("SELECT COUNT(*) FROM merges").fetchone() == (0,)


def test_read_back_after_a_lost_reply_needs_no_write_or_fresh_consent(tmp_path):
    f = Forge()
    runner = _merger(tmp_path, f)
    intent = runner.candidate(17)
    prior = f.get

    def offline(path):
        if f.calls:
            raise ConnectionError()
        return prior(path)

    with pytest.raises(ConnectionError):
        replace(runner, get=offline).apply(intent, lambda: True)
    observer = replace(_merger(tmp_path, f), send=None)
    assert observer.recover(intent) == f.merge
    assert observer.recover(intent) == f.merge
    assert f.calls == 1


def test_last_check_timeout_before_put_never_leaves_a_pending_write(tmp_path):
    f = Forge()
    runner = _merger(tmp_path, f)
    intent = runner.candidate(17)
    t = iter([True, False])
    with pytest.raises(ValueError, match="final_recheck_failed"):
        runner.apply(intent, lambda: True, before_send=lambda: next(t))
    assert f.calls == 0
    assert runner.apply(intent, lambda: True) == f.merge


def test_unrelated_state_link_is_not_a_systemd_credential(tmp_path):
    from ops.github_app_vps.merge_host import state_directory

    stub = tmp_path / "beadloom-merge"
    stub.symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(ValueError, match="unexpected_state_directory"):
        state_directory(stub)


@pytest.mark.parametrize("switch", ["stable", "rerun", "expired", "replay"])
def test_main_candidate_and_approval_are_rechecked_after_last_rule_read(
    tmp_path, monkeypatch, switch
):
    from contextlib import contextmanager

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from ops.github_app_vps import events, handoff, merge_host, primary
    from ops.github_app_vps.integration import sign
    from tests.support.primary_forge import branch_protection, ci_results

    f = Forge()
    b = merge_host.target("main", 91)
    f.boundary = b
    f.info.update(id=primary.RID, full_name=primary.REPO)
    f.visible[0]["ruleset_source"] = primary.REPO
    f.rules.update(b.definition(), source=primary.REPO)
    intent = _merger(tmp_path, f).candidate(17)
    run, jobs, checks = ci_results()
    run["head_branch"] = "change"
    run["pull_requests"][0]["number"] = 17
    proof = dict(
        scope=dict(
            number=17,
            head=f.head,
            base=f.base,
            tree=f.tree,
            merge_tree=f.tree,
            branch="change",
            run=45,
            attempt=1,
        ),
        jobs={row["name"]: row["id"] for row in jobs["jobs"]},
        receipt="sha256:" + "d" * 64,
        workflow_check_id=88,
        version=1,
        publication_serial=1,
        work="beadloom-test",
    )
    checks["check_runs"].append(
        dict(
            name=primary.CHECK,
            id=88,
            app={"id": primary.APP},
            head_sha=f.head,
            conclusion="success",
            status="completed",
            external_id=proof["receipt"],
        )
    )
    checks["total_count"] += 1
    key = Ed25519PrivateKey.generate()
    monkeypatch.setattr(events, "PRIMARY", True)
    monkeypatch.setattr(handoff, "read", lambda *a, **k: dict(proof, issued=90, expires=250))
    clock = [101]
    monkeypatch.setattr(merge_host.time, "time", lambda: clock[0])
    cfg = dict(
        mode="owner-review-v1",
        branch="main",
        ruleset=f.rules,
        owner=key.public_key().public_bytes_raw().hex(),
    )
    permit = sign(key, dict(candidate=intent, proof=proof), issued=100, expires=200)

    class Client:
        reads = 0
        writes = 0

        @contextmanager
        def lease(self, kind):
            if kind == merge_host.WRITE:
                self.writes += 1
            yield kind

        def get(self, token, path):
            assert token == merge_host.READ
            if switch == "replay" and f.calls and clock[0] == 101:
                raise ConnectionError
            if path == "/rulesets/91":
                self.reads += 1
                if self.reads == 2:
                    if switch == "rerun":
                        run["run_attempt"] = 2
                    if switch == "expired":
                        clock[0] = 201
            if path == "/branches/main/protection":
                return branch_protection(primary.REQUIRED)
            if path == "/actions/runs/45":
                return run
            if "/jobs?" in path:
                return jobs
            if "/check-runs?" in path:
                return checks
            if "/workflows/" in path:
                return dict(total_count=1, workflow_runs=[run])
            return f.get(path)

        def squash(self, token, number, head, work):
            assert token == merge_host.WRITE
            result = f.send(number, head)
            f.pr["merged_by"]["id"] = b.bot
            return result

    client = Client()
    if switch in ("stable", "replay"):
        if switch == "replay":
            with pytest.raises(ConnectionError):
                merge_host.main_merge(client, tmp_path, cfg, permit)
        else:
            assert merge_host.main_merge(client, tmp_path, cfg, permit) == f.merge
        clock[0] = 9999
        assert merge_host.main_merge(client, tmp_path, cfg, permit) == f.merge
        assert f.calls == client.writes == 1
    else:
        with pytest.raises(ValueError):
            merge_host.main_merge(client, tmp_path, cfg, permit)
        assert f.calls == 0


@pytest.mark.parametrize(
    "change", ["ok", "changed", "attempt", "expired", "withdrawn", "source", "disabled"]
)
def test_main_merger_repeats_all_checks_independently(change):
    from ops.github_app_vps import merge_host, primary
    from tests.support.primary_forge import branch_protection, ci_results

    run, jobs, checks = ci_results()
    intent = dict(number=12, head="a" * 40, base="b" * 40, tree="c" * 40, source="branch")
    run["head_branch"] = "branch"
    proof = dict(
        scope=dict(
            number=12,
            head="a" * 40,
            base="b" * 40,
            tree="c" * 40,
            merge_tree="c" * 40,
            branch="branch",
            run=45,
            attempt=1,
        ),
        jobs={row["name"]: row["id"] for row in jobs["jobs"]},
        receipt="sha256:" + "d" * 64,
        workflow_check_id=88,
    )
    checks["check_runs"].append(
        dict(
            name=primary.CHECK,
            id=88,
            app={"id": primary.APP},
            head_sha=intent["head"],
            conclusion="success",
            status="completed",
            external_id=proof["receipt"],
        )
    )
    checks["total_count"] += 1
    protection = branch_protection(primary.REQUIRED)
    if change == "changed":
        checks["check_runs"][1]["id"] = 999
    if change == "attempt":
        run["run_attempt"] = 2
    if change == "expired":
        checks["check_runs"][-1]["external_id"] = "old"
    if change == "withdrawn":
        checks["check_runs"][-1]["conclusion"] = "failure"
    if change == "source":
        checks["check_runs"][-1]["app"]["id"] = 1
    if change == "disabled":
        protection["enforce_admins"]["enabled"] = False

    def get(path):
        if path == "/branches/main/protection":
            return protection
        if path == "/actions/runs/45":
            return run
        if "/jobs?" in path:
            return jobs
        if "/check-runs?" in path:
            return checks
        if "/workflows/" in path:
            return dict(total_count=1, workflow_runs=[run])
        raise AssertionError(path)

    if change == "ok":
        assert merge_host.nine(get, intent, proof)
    else:
        with pytest.raises(ValueError):
            merge_host.nine(get, intent, proof)


@pytest.mark.parametrize(
    "reason", ["mode", "expired", "withdrawn", "change", "verifier", "another", "owner"]
)
def test_handoff_requires_live_verifier_owner_and_original_envelope(tmp_path, reason):
    from ops.github_app_vps import handoff, primary
    from ops.github_app_vps.ledger import keys, seal

    key, secret, authority = keys()
    _, signing, public = keys()
    envelope = seal({"opaque": "private"}, key, secret)
    data = tmp_path / "17.sealed"
    data.write_bytes(primary.canonical(envelope))
    mode = tmp_path / "mode"
    mode.write_text("owner-review-v1\n")
    cfg = dict(
        owner=authority,
        check_key=public,
        mode_file=str(mode),
        inbox=str(tmp_path),
        handoff=str(tmp_path),
    )
    scope = dict(number=17, head="a" * 40, base="b" * 40, tree="c" * 40)
    claim = dict(work="beadloom-abc", version=2, expires=155)
    jobs = {k: i for i, k in enumerate(primary.ACTIONS, 1)}
    handoff.publish(
        dict(cfg, signing=signing),
        scope,
        claim,
        jobs,
        "sha256:" + "d" * 64,
        data.read_bytes(),
        workflow_check_id=88,
        publication_serial=3,
        now=100,
    )
    body = handoff.read(cfg, 17, now=101)
    assert body["scope"] == scope and body["version"] == 2
    assert body["workflow_check_id"] == 88
    assert body["publication_serial"] == 3
    assert "opaque" not in str(body) and "private" not in str(body)
    now = 103
    if reason == "mode":
        mode.write_text("managed\n")
    if reason == "expired":
        now = 155
    if reason == "withdrawn":
        handoff.retire(cfg, 17)
    if reason == "change":
        data.write_bytes(b"{}")
    if reason == "verifier":
        cfg["check_key"] = authority
    if reason == "owner":
        cfg["owner"] = public
    with pytest.raises((OSError, ValueError)):
        handoff.read(cfg, 18 if reason == "another" else 17, now=now)


def test_lost_reply_has_one_squash_and_verified_replay_after_restart(tmp_path):
    f = Forge()
    f.lost = True
    first = _merger(tmp_path, f)
    intent = first.candidate(17)
    assert first.apply(intent, lambda: True) == f.merge
    assert _merger(tmp_path, f).apply(intent, lambda: False) == f.merge
    assert f.calls == 1


@pytest.mark.parametrize("reason", ["base", "head", "draft", "bypass", "wrong-tree", "revoked"])
def test_no_mutation_when_state_changes_after_preparation(tmp_path, reason):
    f = Forge()
    runner = _merger(tmp_path, f)
    intent = runner.candidate(17)
    if reason == "base":
        f.tip = "f" * 40
    if reason == "head":
        f.pr["head"]["sha"] = f.head = "f" * 40
    if reason == "draft":
        f.pr["draft"] = True
    if reason == "bypass":
        f.rules["bypass_actors"].clear()
    if reason == "wrong-tree":
        f.tree = "f" * 40
    with pytest.raises(ValueError):
        runner.apply(intent, lambda: reason != "revoked")
    assert f.calls == 0


def test_uncertain_reply_fences_other_writers_and_never_blindly_retries(tmp_path):
    f = Forge()

    def lost():
        raise TimeoutError

    f.before = lost
    runner = _merger(tmp_path, f)
    intent = runner.candidate(17)
    for _ in range(2):
        with pytest.raises(ValueError, match="unconfirmed"):
            runner.apply(intent, lambda: True)
    with pytest.raises(ValueError, match="unresolved"):
        runner.apply(dict(intent, number=18), lambda: True)
    assert f.calls == 1


def test_nine_successes_on_an_open_pr_cannot_complete_managed_work(tmp_path):
    case = ChangingTarget(tmp_path)
    case.ready.remote = case.state["verifier"]().complete(run_id=79)
    controls = case._host(case.controls).controls
    assert controls.readback is None and controls.integration().requires_merge
    report = case.apply()
    assert report["outcome"] == "refused" and report["reason"] == "protection_unavailable"
    assert case.journal_state() == (18, False, 0)
    assert case.forge.calls == 0


def test_restart_after_lost_put_and_tracker_replies_never_sends_either_again(tmp_path):
    case = ChangingTarget(tmp_path)
    case.forge.lost = case.forge.offline_after_send = True
    with pytest.raises(TimeoutError, match="read-back offline"):
        case.integrate()
    with closing(sqlite3.connect(tmp_path / "integration.db")) as db:
        assert db.execute("SELECT result FROM merges").fetchall() == [(None,)]
    case.landed = True
    assert case.apply()["outcome"] == "unavailable"
    assert case.journal_state() == (18, False, 0)
    case.forge.offline_after_send = False
    case.ready.project.tracker.lose_after = "comment"
    assert case.apply()["outcome"] == "partial"
    assert case.journal_state() == (18, True, 1)
    with closing(sqlite3.connect(tmp_path / "integration.db")) as db:
        assert db.execute("SELECT result FROM merges").fetchall() == [(case.forge.tip,)]
    view = case._call(case.controls, {"task": case.request["task"]})
    retry = view["requests"]["complete"]
    assert retry["request_id"] == case.request["request_id"]
    done = case._call(case.controls, retry, write=True)
    assert done["outcome"] == "ok" and done == case.apply()
    assert case.journal_state() == (19, False, 1)
    assert case.forge.calls == 1


def test_replaced_coordinator_can_only_confirm_the_existing_completion(tmp_path):
    from beadloom.application.work.protocol import dispatch

    case = ChangingTarget(tmp_path)
    case.forge.lost = True
    case.land()
    tracker = case.ready.project.tracker
    tracker.lose_after = "comment"
    assert case.apply()["outcome"] == "partial"
    with case.ready.rig.journal.locked() as tx:
        pending = tx.pending("ORD-17")
    assert case.journal_state() == (18, True, 1)
    first = case.controls.binding
    rig = case.ready.rig.controls
    rig.binding = replace(rig.binding, generation="lead-after-interruption")
    new = case.ready.controls()
    assert new.binding == replace(first, generation="lead-after-interruption")
    replacement = (new.binding, first.generation, pending.request.id)
    permission = {"replace": True, "settled": True}

    def replaces(binding, generation, request):
        return permission["replace"] and (binding, generation, request) == replacement

    def settled(token):
        return permission["settled"] and token == pending.token

    host = case._host(replace(new, replaces=replaces))
    host = replace(host, ports=replace(host.ports, settled=settled))
    task = case.request["task"]

    def call(request=None, *, grant=host):
        return dispatch(
            case.root,
            request or {"task": task},
            write=request is not None,
            tracker=lambda _: (),
            host=grant,
        )

    initial = call()
    resume = initial["requests"]["complete"]
    assert resume["request_id"] == case.request["request_id"]
    assert resume["context_receipt"] != case.request["context_receipt"]
    for grant in (case._host(new), case._host(case.ready.controls(principal="other"))):
        assert not call(grant=grant)["allowed_actions"]
        assert call(resume, grant=grant)["outcome"] != "ok"
    for key in permission:
        permission[key] = False
        assert not call()["allowed_actions"]
        assert call(resume)["outcome"] != "ok"
        permission[key] = True
    case.ready.denied.add("complete")
    assert call(resume)["outcome"] != "ok"
    case.ready.denied.clear()
    assert call(case.request)["outcome"] != "ok"
    assert call(dict(resume, request_id="other"))["outcome"] != "ok"

    messages = tracker._task(task)["messages"]
    marker = messages.pop()
    assert marker.startswith("WORK COMPLETE")
    assert call(resume)["outcome"] != "ok"
    assert case.journal_state() == (18, True, 0)
    messages.extend((marker, marker))
    assert call(resume)["outcome"] != "ok"
    assert case.journal_state() == (18, True, 2)
    messages.pop()
    result = call(resume)
    assert result["outcome"] == "ok", result
    assert call(resume) == result
    assert call(grant=case._host(new))["item_status"] == "completed"
    assert case.forge.calls == 1 and case.journal_state() == (19, False, 1)


def test_post_squash_does_not_weaken_preflight_or_accept_stale_proof(tmp_path):
    case = ChangingTarget(tmp_path)
    case.land()
    with pytest.raises(TrackerError, match="protection_unavailable"):
        case.state["verifier"]().complete(run_id=79)
    with pytest.raises(TrackerError, match="pull_request_changed"):
        case.trial.verifier()._pull(case.forge.head)
    with pytest.raises(ValueError, match="not_ready"):
        case.state["merger"].candidate(17)
    forge = case.forge
    api = case.trial.api
    for row, name, wrong in (
        (forge.pr, "number", 19),
        (forge.pr, "merged", False),
        (forge.pr, "state", "open"),
        (forge.pr, "merge_commit_sha", "3" * 40),
        (forge.pr["head"], "sha", "4" * 40),
        (forge.pr["head"], "ref", "other"),
        (forge.pr["base"], "ref", "other"),
        (forge.pr["merged_by"], "id", 100),
        (forge.pr["merged_by"], "type", "User"),
        (forge.rules, "bypass_actors", []),
        (api.runs[-1], "external_id", "stale"),
        (api.runs[-1], "id", 913),
        (api.runs[1], "conclusion", "failure"),
        (api.runs[2]["app"], "id", 999),
        (api.jobs[0], "id", 153),
        (api.run, "run_attempt", 2),
        (case.state["policy"], "automatic", False),
        (case.state, "current", None),
        (case.state, "now", 200),
    ):
        original, row[name] = row[name], wrong
        result = case.apply()
        assert result["outcome"] != "ok", (name, wrong)
        assert case.journal_state() == (18, False, 0)
        row[name] = original
    for name in ("tip", "base", "tree"):
        old = getattr(forge, name)
        setattr(forge, name, "1" * 40)
        assert case.apply()["outcome"] != "ok", name
        assert case.journal_state() == (18, False, 0)
        setattr(forge, name, old)
    assert case.apply()["outcome"] == "ok"
    assert case.journal_state() == (19, False, 1)
    assert forge.calls == 1
    with closing(sqlite3.connect(case.ready.rig.journal.directory / "journal.db")) as db, db:
        db.execute("UPDATE effects SET evidence='changed' WHERE rowid=1")
    assert case.apply()["outcome"] != "ok"
    assert case._call(case.controls, {"task": case.request["task"]})["outcome"] != "ok"
    assert case.journal_state() == (19, False, 1)


def test_automatic_merge_with_full_journal_and_no_per_pr_owner_key(ready, independent, tmp_path):
    from tests.support.committed_project import git

    from beadloom.application.work.role_model import Complete

    state, integrate = _managed_path(ready, independent, tmp_path)
    target = state["forge"]

    def competing():
        with pytest.raises(JournalError, match="authority_busy"):
            ready.coordinator().certificate()

    target.before = competing
    proof = integrate()
    root = state["trial"].root
    assert git(root, "rev-parse", "refs/heads/main") == proof.commit == target.merge
    assert git(root, "rev-parse", proof.commit + "^") == target.base
    assert git(root, "rev-parse", proof.commit + "^{tree}") == target.tree
    assert target.calls == 1 and len(proof.verified.checks) == 9
    from beadloom.application.work.publication import external_gate

    ready.channel = external_gate(ready.rig.controls.root, state["trial"].vault)
    ready.remote = proof.verified
    ctl = ready.rig.controls
    ctl.binding = replace(ctl.binding, verifier=f"github-app:{APP}", check="beadloom/workflow")
    owner = ready.coordinator()
    bound = replace(
        owner.controls.integration(), required=tuple(state["policy"]["checks"].items())
    )
    owner.controls = replace(owner.controls, integration=lambda: bound)
    view = owner.inspect()
    command = Complete(ready.revision)
    assert owner.apply(view, command, "land-once") == owner.apply(view, command, "land-once")
    assert sum(str(r).count("WORK COMPLETE") for r in ready.project.tracker.read()) == 1


@pytest.mark.parametrize("flag", ["skipped", "not_verified", "error"])
def test_managed_gate_cannot_treat_an_unmeasured_step_as_pass(monkeypatch, flag, tmp_path):
    from types import SimpleNamespace

    from ops.github_app_vps import managed

    from beadloom.application.gate_step import GateStep

    step = GateStep(name="workflow", **{flag: "failure" if flag == "error" else True})
    monkeypatch.setattr(
        managed, "run_ci_gate", lambda *a, **kw: SimpleNamespace(ok=True, steps=[step])
    )
    with pytest.raises(ValueError, match="gate_refused"):
        managed.trusted_gate(
            SimpleNamespace(
                binding=SimpleNamespace(root=tmp_path), journal=lambda: 1, gate=object()
            )
        )


@pytest.mark.parametrize(
    "reason",
    ["unapproved", "history", "revoked", "check", "attempt", "second", "moved", "draft", "reader"],
)
def test_automatic_integration_requires_live_trust_and_all_jobs(
    ready, independent, tmp_path, reason
):
    state, integrate = _managed_path(ready, independent, tmp_path)
    trial = state["trial"]
    if reason == "unapproved":
        state["policy"]["automatic"] = False
    elif reason == "history":
        with closing(sqlite3.connect(ready.rig.journal.directory / "journal.db")) as db, db:
            db.execute("UPDATE effects SET evidence='changed' WHERE rowid=1")
    elif reason == "revoked":
        state["current"] = None
    elif reason == "check":
        trial.api.runs[1]["conclusion"] = "neutral"
    elif reason == "attempt":
        trial.api.jobs[0]["run_attempt"] = 2
    elif reason == "second":
        state["forge"].rules["bypass_actors"].clear()
    elif reason == "moved":
        state["forge"].tip = "e" * 40
    elif reason == "draft":
        state["forge"].pr["draft"] = True
    elif reason == "reader":
        trial.proofs.pop()
        trial.publish()
    with pytest.raises((TrackerError, JournalError, ValueError)):
        integrate()
    assert state["forge"].calls == 0
    assert not any("WORK COMPLETE" in str(r) for r in ready.project.tracker.read())


def test_hidden_actors_need_an_exact_privileged_pin_and_an_eligible_identity():
    from copy import deepcopy

    f = Forge()
    trusted = deepcopy(f.rules)
    f.rules.pop("bypass_actors")
    f.rules["current_user_can_bypass"] = "pull_requests_only"
    f.boundary.verify(f.get, trusted)
    with pytest.raises(ValueError):
        f.boundary.verify(f.get)
    f.rules["current_user_can_bypass"] = "always"
    with pytest.raises(ValueError):
        f.boundary.verify(f.get, trusted)
    f.rules["current_user_can_bypass"] = "pull_requests_only"
    f.rules["updated_at"] = "2026-12-17T23:23:36.933Z"
    with pytest.raises(ValueError):
        f.boundary.verify(f.get, trusted)


def test_another_writer_is_fenced_even_inside_the_http_call(tmp_path):
    f = Forge()
    first, second = _merger(tmp_path, f), _merger(tmp_path, f)
    intent = first.candidate(17)

    def try_again():
        with pytest.raises(ValueError, match="integration_busy"):
            second.apply(intent, lambda: True)

    f.before = try_again
    assert first.apply(intent, lambda: True) == f.merge
    assert f.calls == 1


@pytest.mark.parametrize("problem", ["owner", "expiry", "tree", "replay", "purpose", "unsigned"])
def test_merge_consent_never_aliases_another_owner_or_approval(tmp_path, problem):
    from copy import deepcopy

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from ops.github_app_vps.integration import consent, sign

    f = Forge()
    key = Ed25519PrivateKey.generate()
    user = key.public_key().public_bytes_raw().hex()
    intent = _merger(tmp_path, f).candidate(17)
    packet = sign(key, intent, issued=100, expires=300)
    assert consent(packet, intent, user, now=200)
    now = 200
    if problem == "owner":
        user = "a" * 64
    if problem == "expiry":
        now = 300
    if problem == "tree":
        intent = deepcopy(intent)
        intent["tree"] = "f" * 40
    if problem == "replay":
        intent = deepcopy(intent)
        intent["number"] = 18
    if problem == "purpose":
        packet["claims"]["action"] = "approve"
    if problem == "unsigned":
        packet["signature"] = "00"
    with pytest.raises(ValueError):
        consent(packet, intent, user, now=now)


@pytest.mark.parametrize("stage", ["completed", "pending"])
def test_fresh_squash_witness_after_checkpoint_expiry(tmp_path, stage):
    """A new read after T0 + 24 h cannot revive the merge or change the approved evidence."""
    from ops.github_app_vps import managed
    from ops.github_app_vps.ledger import keys

    from beadloom.application.work.bridge import WorkHost
    from beadloom.application.work.protocol import dispatch

    case = ChangingTarget(tmp_path)
    case.land()
    if stage == "pending":
        case.ready.project.tracker.lose_after = "comment"
    first = case.apply()
    assert first["outcome"] == ("partial" if stage == "pending" else "ok")
    case.state["now"] += 86401
    with pytest.raises(ValueError, match="checkpoint_changed"):
        case.state["verifier"]()
    case.state["current"] = None
    # The independent reader opens its own candidate and vault. Only the
    # observation transport is shared with the synthetic forge.
    verifier = case.trial.verifier()
    verifier = replace(verifier, target=replace(verifier.target, get=case.verifier.target.get))
    _, secret, public = keys()
    scope = dict(
        decision=_merger(tmp_path, case.forge).managed_decision,
        enrollment=lambda: case.state["policy"],
    )
    live = {"generation": 3}

    def generation():
        return live["generation"]

    def clock():
        return case.state["now"]

    def attest():
        return managed.attest_result(
            case.state["owner"],
            verifier,
            case.forge.boundary,
            secret,
            generation=generation,
            clock=clock,
            **scope,
        )

    packet = attest()
    source = managed.ResultSource(
        public=public, current=lambda: packet, generation=generation, clock=clock
    )
    with pytest.raises(ValueError):
        managed.attach(verifier, public=public, generation=3, current=lambda: packet, clock=clock)
    with pytest.raises(ValueError, match="untrusted_checkpoint"):
        managed.attach(
            verifier,
            public=public,
            generation=3,
            current=lambda: dict(packet, certificate={}),
            clock=clock,
        )

    rig = case.ready.rig.controls
    rig.binding = replace(rig.binding, generation="lead-at-24h")
    controls = case.ready.controls()
    if stage == "pending":
        replacement = (controls.binding, case.controls.binding.generation, "land-once")
        controls = replace(controls, replaces=lambda *args: args == replacement)
    channel = managed.readback(controls, verifier, case.forge.boundary, result=source, **scope)
    host = WorkHost(
        replace(case.ready.rig.journal),
        channel,
        case.ready.ports(),
        b"s" * 32,
        rooms=case.ready.rooms,
        gate=case.ready.channel,
    )

    def call(body=None):
        return dispatch(
            case.root,
            body or {"task": case.request["task"]},
            write=body is not None,
            tracker=lambda _: (),
            host=host,
        )

    signature, packet["signature"] = packet["signature"], "00" * 64
    assert call()["outcome"] != "ok"
    packet["signature"] = signature
    view = call()
    assert view["outcome"] == "ok" and view["trust"] == "managed", view
    if stage == "pending":
        retry = view["requests"]["complete"]
        assert retry["request_id"] == case.request["request_id"]
        assert call(retry)["outcome"] == "ok"
        view = call()
    assert view["item_status"] == "completed" and not view["allowed_actions"]
    assert view["task"] == case.request["task"] and view["version"] == 19
    live["generation"] = 4
    assert call()["outcome"] != "ok"
    with pytest.raises((ValueError, TrackerError)):
        attest()
    live["generation"] = 3
    case.state["now"] += 301
    assert call()["outcome"] != "ok"
    comments = case.ready.project.tracker._task(case.request["task"])["messages"]
    marker = comments.pop()
    with pytest.raises(TrackerError, match="completion"):
        attest()
    comments.append(marker)
    packet = attest()
    case.trial.api.runs[1]["conclusion"] = "failure"
    assert call()["outcome"] != "ok"
    with pytest.raises((ValueError, TrackerError)):
        attest()
    assert case.journal_state() == (19, False, 1)
    assert case.forge.calls == 1


def test_managed_lease_expiring_during_durable_reservation_stops_send(
    ready, independent, tmp_path, monkeypatch
):
    from types import SimpleNamespace

    from ops.github_app_vps import managed

    state, integrate = _managed_path(ready, independent, tmp_path)
    store = tmp_path / "integration.db"

    def clock():
        if store.exists():
            with closing(sqlite3.connect(store)) as witness:
                if witness.execute("SELECT COUNT(*) FROM managed").fetchone()[0]:
                    return 130.0
        return 100.0

    real_time = managed.time
    monkeypatch.setattr(managed, "time", SimpleNamespace(monotonic=clock))
    with pytest.raises(ValueError, match="stale_integration"):
        integrate()
    assert state["forge"].calls == 0
    with state["merger"].locked() as db:
        assert db.execute("SELECT COUNT(*) FROM managed").fetchone() == (0,)
        assert db.execute("SELECT COUNT(*) FROM merges").fetchone() == (0,)
        assert db.execute("SELECT reason FROM unsent_merges").fetchall() == [
            ("managed_recheck_failed",)
        ]
    monkeypatch.setattr(managed, "time", real_time)
    integrate()
    assert state["forge"].calls == 1


def test_main_checkout_keeps_the_reviewed_head_when_the_forge_updates_main(
    ready, independent, tmp_path
):
    from tests.support.committed_project import git

    trial, _, _, _ = independent
    head = git(trial.root, "rev-parse", "HEAD")
    git(trial.root, "checkout", "-q", "-B", "main", head)
    state, _ = _managed_path(ready, independent, tmp_path)
    assert git(trial.root, "rev-parse", "main") == state["forge"].base
    assert git(trial.root, "rev-parse", "HEAD") == head
    assert not git(trial.root, "status", "--porcelain")


def test_checkpoint_expires_during_last_publication_read(
    ready, independent, tmp_path, monkeypatch
):
    from ops.github_app_vps import managed

    state, integrate = _managed_path(ready, independent, tmp_path)
    verify = managed.verify_publication

    def expiring(*args):
        cert = verify(*args)
        store = tmp_path / "integration.db"
        if store.exists():
            with closing(sqlite3.connect(store)) as witness:
                if witness.execute("SELECT COUNT(*) FROM managed").fetchone()[0]:
                    state["now"] = 200
        return cert

    monkeypatch.setattr(managed, "verify_publication", expiring)
    with pytest.raises(ValueError, match=r"checkpoint_changed|stale_integration"):
        integrate()
    assert state["now"] == 200 and state["forge"].calls == 0
    with state["merger"].locked() as db:
        assert db.execute("SELECT COUNT(*) FROM merges").fetchone() == (0,)
        assert db.execute("SELECT reason FROM unsent_merges").fetchall() == [
            ("managed_recheck_failed",)
        ]
