"""Contract of the hosted test application's ingress."""

from __future__ import annotations

import hashlib
import hmac
import json

import pytest
from pytest_bdd import given, scenarios, then, when

scenarios("../../../application/work-flow/hosted_app.feature")


@given("a valid sandbox pull request delivery", target_fixture="payload")
def _delivery():
    from ops.github_app_vps.events import REPO, RID

    repository = {"id": RID, "full_name": REPO}
    return {
        "repository": repository,
        "action": "opened",
        "number": 2,
        "pull_request": {
            "number": 2,
            "base": {"ref": "main", "repo": dict(repository)},
            "head": {"sha": "a" * 40, "repo": dict(repository)},
        },
    }


def _receive(payload, folder):
    from ops.github_app_vps.events import accept

    body = json.dumps(payload).encode()
    secret = b"fixture"
    signature = "sha256=" + hmac.digest(secret, body, hashlib.sha256).hex()
    return accept(folder, secret, "pull_request", "delivery-7", signature, body)


@when("the same delivery is received after reopening the durable inbox")
def _replay(payload, tmp_path):
    assert _receive(payload, tmp_path) == "queued"
    assert _receive(payload, tmp_path) == "duplicate"


@then("exactly one work item is available")
def _count(tmp_path):
    from ops.github_app_vps.events import pending

    assert len(pending(tmp_path)) == 1


@when("the signed event belongs to another repository")
def _different(payload):
    payload["repository"]["id"] += 1


@then("the receiver refuses it before writing any work")
def _refused(payload, tmp_path):
    from ops.github_app_vps.events import pending

    with pytest.raises(ValueError):
        _receive(payload, tmp_path)
    assert not pending(tmp_path)
