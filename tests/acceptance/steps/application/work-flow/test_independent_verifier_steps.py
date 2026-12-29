"""An issuer-pinned workflow check and the later protected result."""

from __future__ import annotations

import pytest
from pytest_bdd import given, scenarios, then, when
from tests.support.independent_verifier import CHECK, Trial, real_candidate

from beadloom.application.work.tracker import TrackerError

scenarios("../../../application/work-flow/independent_verifier.feature")


@given(
    "a real candidate with a separate authority and nine required issuers", target_fixture="trial"
)
def _trial(tmp_path):
    return Trial(tmp_path, real_candidate(tmp_path / "authority"))


@when("the verifier evaluates the candidate without its own check run", target_fixture="body")
def _verify(trial):
    return trial.verifier().verify()


@then("the application can report success on this exact revision")
def _verdict(trial, body):
    assert body["name"] == CHECK and body["head_sha"] == trial.cert.candidate[4:]
    assert body["conclusion"] == "success"
    assert not any("check-runs" in path or "/actions/" in path for path in trial.api.calls)


@then("completion still needs all nine successful checks")
def _finish(trial):
    with pytest.raises(TrackerError):
        trial.verifier().complete(run_id=79)
    trial.publish_check()
    result = trial.verifier().complete(run_id=79)
    assert len(result.checks) == 9 and result.candidate == trial.cert.candidate


@when("GitHub Actions reports success under the independent name")
def _fake(trial):
    trial.publish_check()
    trial.api.runs[-1]["app"]["id"] = 15368


@then("the verifier rejects final acceptance")
def _reject(trial):
    with pytest.raises(TrackerError):
        trial.verifier().complete(run_id=79)
