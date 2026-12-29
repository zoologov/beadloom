"""A checkout never selects its verifier or the evidence used to accept it."""

from __future__ import annotations

from dataclasses import replace

import pytest
from tests.support.independent_verifier import Trial, real_candidate

from beadloom.application.work.tracker import TrackerError


@pytest.fixture(scope="module")
def published(tmp_path_factory):
    return real_candidate(tmp_path_factory.mktemp("writer"))


@pytest.fixture
def trial(tmp_path, published):
    return Trial(tmp_path, published)


def test_admission_before_first_publication_cannot_issue_a_result(trial):
    from beadloom.application.work.acceptance import GateSource

    receipt = trial.vault / "current.json"
    payload = receipt.read_bytes()
    probe = replace(
        trial.verifier(),
        gate=GateSource(current=lambda _: None, load=lambda _: None, verified=lambda _: False),
    )
    receipt.unlink()
    assert len(probe.observe().required) == 9
    with pytest.raises(TrackerError):
        probe.verify()
    with pytest.raises(TrackerError):
        trial.verifier()
    receipt.write_bytes(payload)
    receipt.chmod(0o600)
    assert trial.verifier().verify()["conclusion"] == "success"


def test_controlled_positive(trial):
    app = trial.verifier()
    assert len(app.observe().required) == 9
    payload = trial.publish_check()
    assert payload["status"] == "completed" and payload["external_id"]
    assert app.complete(run_id=79).base == trial.cert.base


@pytest.mark.parametrize(
    "problem",
    [
        "missing_proof",
        "revoked",
        "stale_sequence",
        "wrong_epoch",
        "writer",
        "wrong_policy",
        "evidence_under_checkout",
        "alias",
        "duplicate_field",
        "no_control",
        "dirty",
        "no_git",
        "workflow",
        "issuer",
        "action_issuer",
        "fewer_checks",
        "legacy",
        "bypass",
        "wrong_head",
        "wrong_base",
        "wrong_repository",
        "closed",
        "not_enrolled",
    ],
)
def test_preflight_is_independent_of_the_change(trial, problem):
    from tests.support.independent_verifier import WORKFLOW

    api = trial.api
    rules = api.rules["required_status_checks"]
    if problem == "missing_proof":
        trial.proofs.pop()
        trial.publish()
    elif problem == "revoked":
        (trial.vault / "current.json").unlink()
    elif problem == "stale_sequence":
        trial.approved["sequence"] += 1
        trial.publish()
    elif problem == "wrong_epoch":
        trial.binding = replace(trial.binding, epoch="next")
    elif problem == "writer":
        trial.binding = replace(trial.binding, writer="unknown")
    elif problem == "wrong_policy":
        trial.binding = replace(trial.binding, policy="new-policy")
    elif problem == "evidence_under_checkout":
        trial.vault = trial.vault.rename(trial.root / "receipts")
    elif problem == "alias":
        path = trial.vault / "current.json"
        outside = path.rename(trial.root / "untrusted")
        path.symlink_to(outside)
    elif problem == "duplicate_field":
        path = trial.vault / "current.json"
        path.write_text('{"target":{},' + path.read_text(encoding="utf-8")[1:], encoding="utf-8")
    elif problem == "no_control":
        (trial.root / ".beadloom/config.yml").unlink()
    elif problem == "dirty":
        (trial.root / "src/orders.py").write_text("different")
    elif problem == "no_git":
        (trial.root / ".git").rename(trial.root / "history")
    elif problem == "workflow":
        (trial.root / WORKFLOW).write_text("name: fake")
    elif problem == "issuer":
        rules["checks"][-1]["app_id"] = 15368
    elif problem == "action_issuer":
        rules["checks"][0]["app_id"] = None
    elif problem == "fewer_checks":
        rules["checks"].pop(0)
        rules["contexts"].pop(0)
    elif problem == "legacy":
        rules["contexts"].append("missing")
    elif problem == "bypass":
        api.rules["enforce_admins"]["enabled"] = False
    elif problem == "wrong_head":
        api.pr["head"]["sha"] = "4" * 40
    elif problem == "wrong_base":
        api.pr["base"]["sha"] = "5" * 40
    elif problem == "wrong_repository":
        api.pr["base"]["repo"] = {"id": 41, "full_name": "another/project"}
    elif problem == "closed":
        api.pr["state"] = "closed"
    else:
        trial.binding = replace(trial.binding, project="other")
    with pytest.raises(TrackerError):
        trial.verifier().verify()


@pytest.mark.parametrize(
    "problem",
    [
        "pending",
        "skipped",
        "neutral",
        "failure",
        "wrong_candidate",
        "same_name",
        "missing",
        "missing_app",
        "another_attempt",
        "workflow_id",
        "path",
        "event",
        "suite",
        "other_job",
        "job_candidate",
        "wrong_receipt",
        "other_issuer",
        "truncated",
        "moved",
        "revoked",
    ],
)
def test_final_result_needs_the_current_nine_explicit_successes(trial, problem):
    trial.publish_check()
    api = trial.api
    if problem == "pending":
        api.runs[1]["status"] = "queued"
    elif problem in ("skipped", "neutral", "failure"):
        api.runs[1]["conclusion"] = problem
    elif problem == "wrong_candidate":
        api.runs[0]["head_sha"] = "7" * 40
    elif problem == "same_name":
        api.runs.append(api.runs[0])
    elif problem == "missing":
        api.runs.pop(1)
    elif problem == "missing_app":
        api.runs[2]["app"] = None
    elif problem == "another_attempt":
        api.jobs[2]["run_attempt"] = 2
    elif problem == "workflow_id":
        api.run["workflow_id"] = 77
    elif problem == "path":
        api.run["path"] = "different.yml"
    elif problem == "event":
        api.run["event"] = "workflow_dispatch"
    elif problem == "suite":
        api.runs[2]["check_suite"]["id"] = 77
    elif problem == "other_job":
        api.jobs[1]["check_run_url"] = api.jobs[3]["check_run_url"]
    elif problem == "job_candidate":
        api.jobs[1]["head_sha"] = "8" * 40
    elif problem == "wrong_receipt":
        api.runs[-1]["external_id"] = "old"
    elif problem == "other_issuer":
        api.runs[2]["app"] = {"id": 1}
    elif problem == "truncated":
        api.extra = 1
    else:

        def after_check(path):
            if "check-runs" in path:
                if problem == "moved":
                    api.pr["head"]["sha"] = "5" * 40
                else:
                    (trial.vault / "current.json").unlink(missing_ok=True)

        api.change = after_check
    with pytest.raises(TrackerError):
        trial.verifier().complete(run_id=79)


@pytest.mark.parametrize("problem", ["other_pr", "no_pr", "base", "head", "repo", "duplicate"])
def test_run_must_identify_the_same_pull_request(trial, problem):
    trial.publish_check()
    related = trial.api.run["pull_requests"]
    if problem == "other_pr":
        related[0]["number"] += 1
    elif problem == "no_pr":
        related.clear()
    elif problem == "repo":
        related[0]["head"]["repo"]["id"] = 99
    elif problem == "duplicate":
        related.append(related[0])
    else:
        related[0][problem]["sha"] = "2" * 40
    with pytest.raises(TrackerError):
        trial.verifier().complete(run_id=79)


@pytest.mark.parametrize("problem", ["failure", "replacement", "replaced_job"])
def test_check_withdrawn_while_verifying_the_run(trial, problem):
    trial.publish_check()
    api = trial.api

    def change(path):
        if path == "/actions/runs/79" and any("check-runs" in call for call in api.calls):
            if problem == "failure":
                api.runs[-1]["conclusion"] = "failure"
            elif problem == "replacement":
                api.runs[-1]["id"] += 1
            else:
                api.jobs[0]["id"] += 10

    api.change = change
    with pytest.raises(TrackerError):
        trial.verifier().complete(run_id=79)


@pytest.mark.parametrize(
    "name", ["src/orders.py", ".beadloom/config.yml", ".github/workflows/ci.yml"]
)
def test_final_remote_observation_cannot_hide_a_changed_checkout(trial, name):
    def edit(path):
        if path == "/pulls/17" and trial.api.calls.count(path) == 2:
            (trial.root / name).write_text("different")

    trial.api.change = edit
    with pytest.raises(TrackerError):
        trial.verifier().verify()


def test_verifier_cannot_be_its_own_executor(trial):
    trial.binding = replace(trial.binding, principal=trial.binding.verifier)
    with pytest.raises(TrackerError):
        trial.verifier().observe()


@pytest.mark.parametrize("clock", ["expired", "invalid"])
def test_duration_of_protection_read_is_part_of_the_decision(trial, clock):
    app = trial.verifier()
    times = iter((0.0, 31.0) if clock == "expired" else (float("nan"), 1.0))
    app = replace(app, target=replace(app.target, clock=lambda: next(times)))
    with pytest.raises(TrackerError):
        app.observe()


def test_local_action_missing_from_the_independent_pins(trial):
    app = trial.verifier()
    app = replace(app, policy=replace(app.policy, definitions=app.policy.definitions[:1]))
    with pytest.raises(TrackerError):
        app.verify()


def test_verification_fits_the_protection_window_with_one_second_per_get(trial):
    trial.publish_check()
    trial.api.calls.clear()
    check = trial.verifier()
    check = replace(check, target=replace(check.target, clock=lambda: float(len(trial.api.calls))))
    assert check.complete(run_id=79).candidate == trial.cert.candidate
    assert len(trial.api.calls) <= 20
    assert sum("check-runs" in path for path in trial.api.calls) == 2


def test_last_check_run_read_cannot_hide_a_protection_change(trial):
    trial.publish_check()
    api = trial.api

    def change(path):
        if "check-runs" in path and api.calls.count(path) == 2:
            api.rules["enforce_admins"]["enabled"] = False

    api.change = change
    with pytest.raises(TrackerError):
        trial.verifier().complete(run_id=79)
