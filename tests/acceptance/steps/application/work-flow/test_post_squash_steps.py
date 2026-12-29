"""The independent reader and writer observe the same changing target."""

from pytest_bdd import given, scenarios, then, when
from tests.support.managed_integration import ChangingTarget

scenarios("../../../application/work-flow/post_squash.feature")


@given(
    "the coordinator has a completion request for an open protected pull request",
    target_fixture="case",
)
def _admit(tmp_path):
    return ChangingTarget(tmp_path)


@when("the merge writer squashes the approved candidate and loses its reply")
def _land(case):
    case.forge.lost = True
    case.land()


@then("the coordinator can complete and replay the same request exactly once")
def _complete(case):
    first = case.apply()
    assert first["outcome"] == "ok", first
    assert first["version"] == 19
    assert case.apply() == first
    assert case.journal_state() == (19, False, 1)
    assert case.forge.calls == 1


@then("a fresh authenticated session sees the completed task by ID")
def _resume(case):
    result = case.fresh_read()
    assert result["outcome"] == "ok" and result["trust"] == "managed", result
    assert result["item_status"] == "completed" and not result["allowed_actions"]
    assert result["version"] == 19 and result["task"] == case.request["task"]
    assert result["base"] == case.cert.base and result["candidate"] == case.cert.candidate
    assert len(result["protected_checks"]) == 9
    assert {check["outcome"] for check in result["protected_checks"]} == {"success"}
    assert case.journal_state() == (19, False, 1)
    assert case.forge.calls == 1
