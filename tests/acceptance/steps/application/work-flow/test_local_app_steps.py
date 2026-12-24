"""Contract checks shared with the Docker-only recovery exercise."""

from __future__ import annotations

import pytest
from pytest_bdd import given, scenarios, then, when

scenarios("../../../application/work-flow/local_app.feature")


@given("a signed PR event from the disposable repository", target_fixture="event")
def _event():
    from ops.github_app.protocol import delivery, webhook

    raw, headers = webhook("test", "abc", "A")
    assert delivery("test", "abc", raw, headers) == "A"
    return raw, headers


@when("the installation changes even with a valid delivery signature")
def _other(event):
    import json

    from ops.github_app.protocol import encode, sign

    raw, headers = event
    obj = json.loads(raw)
    obj["installation"]["id"] += 1
    headers["X-Hub-Signature-256"] = sign("test", encode(obj))


@then("the receiver rejects the event before it becomes work")
def _refuse(event):
    import json

    from ops.github_app.protocol import delivery, encode

    raw, headers = event
    obj = json.loads(raw)
    obj["installation"]["id"] += 1
    with pytest.raises(ValueError, match="wrong_subject"):
        delivery("test", "abc", encode(obj), headers)


@given("a current signed Gate decision for the disposable PR", target_fixture="case")
def _case():
    from ops.github_app.protocol import attestation, keypair, verify_ticket

    private, public = keypair()
    binding = {"repository": 42, "pull": 17, "head": "abc", "base": "def"}
    current = {"generation": 1, "active": True, "receipt": "abc123"}
    ticket = attestation(private, binding, current, now=100)
    verify_ticket(public, binding, current, ticket, now=101)
    return public, binding, current, ticket


@when("its evidence generation is revoked")
def _revoke(case):
    case[2]["active"] = False


@then("the old success cannot grant admission")
def _deny(case):
    from ops.github_app.protocol import verify_ticket

    with pytest.raises(ValueError):
        verify_ticket(*case, now=102)
