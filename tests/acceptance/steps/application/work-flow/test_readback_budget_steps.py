"""Exercise shared and independent control channels for protected completion."""

from dataclasses import replace

from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.managed_integration import ChangingTarget, MeasuredReadback

from beadloom.application.work.protocol import dispatch

scenarios(
    "../../../application/work-flow/readback_budget.feature",
    "../../../application/work-flow/readback_authority.feature",
)


@given(
    "the tracker saved the completion marker but its acknowledgement was lost",
    target_fixture="probe",
)
def _interrupted(tmp_path):
    return MeasuredReadback(tmp_path)


@given("the records channel independently verifies the same protected result")
def _separate(probe):
    channel = probe.host.controls
    probe.record_observations = []

    def observe():
        probe.record_observations.append(len(probe.samples))
        return channel.readback()

    reader = replace(channel.readback, observe=observe)
    probe.host.ports.records.controls = replace(channel, readback=reader)


@then("both channels independently check each recovery decision within 25 observations")
def _separate_budget(probe):
    first, recovery, last = probe.samples
    assert (len(first), len(recovery), len(last)) == (128, 800, 128)
    assert first == last == first[:32] * 4
    assert recovery == first[:32] * 25
    assert probe.record_observations == [1] * 2 + [2] * 12 + [3] * 2
    assert probe.case.journal_state() == (19, False, 1)
    assert probe.case.forge.calls == 1


@when("the replacement coordinator inspects, resumes and reads the completed task")
def _recover(probe):
    view = probe.call()
    request = view["requests"]["complete"]
    assert request["request_id"] == probe.case.request["request_id"]
    assert probe.call(request)["outcome"] == "ok"
    completed = probe.call()
    assert completed["item_status"] == "completed" and not completed["allowed_actions"]
    for read in (view, completed):
        assert read["trust"] == "managed"
        checks = read["protected_checks"]
        assert len(checks) == 9 and all(c["outcome"] == "success" for c in checks)


@then("each inspection uses two independent observations of the protected result")
def _inspect(probe):
    first, _, last = probe.samples
    assert (len(first), len(last)) == (64, 64)
    assert first[:32] == first[32:] == last[:32] == last[32:]


@then("recovery checks each journal boundary within fourteen observations")
def _recovery(probe):
    first, recovery, _ = probe.samples
    assert 8 * 32 <= len(recovery) <= 14 * 32
    assert recovery == first[:32] * (len(recovery) // 32)


@then("the original merge and marker remain unique after a fresh session reads by ID")
def _unique(probe):
    assert probe.case.fresh_read()["item_status"] == "completed"
    assert probe.case.forge.calls == 1
    assert probe.case.journal_state() == (19, False, 1)


@when("the supervisor revokes replacement during the final forge observation")
def _revoke(probe):
    host = probe.host
    active = True

    def revoke(endpoint, count):
        nonlocal active
        if count == 33:
            active = False

    channel = replace(
        host.controls, replaces=lambda *args: active and host.controls.replaces(*args)
    )
    host.ports.records.controls = channel
    probe.before_get = revoke
    probe.answer = probe.call(host=replace(host, controls=channel))
    assert not active and channel.current() == channel.binding


@then("the coordinator receives no permission to resume the pending operation")
def _refused(probe):
    assert probe.answer["outcome"] != "ok"
    assert not probe.answer.get("requests")
    assert not probe.answer.get("context_receipt")
    assert probe.case.journal_state() == (18, True, 1)


@given("the original writer is about to record a protected squash", target_fixture="case")
def _original_writer(tmp_path):
    case = ChangingTarget(tmp_path)
    case.land()
    return case


@when(
    parsers.parse(
        "the tracker reveals a {marker} completion marker during the last permission check"
    )
)
def _late_marker(case, marker):
    host = case._host(case.controls)
    tracker = host.ports.tracker
    waiting = None
    visible = False

    def settled(token):
        nonlocal waiting
        waiting = token
        return host.ports.settled(token)

    def permit(binding, action):
        nonlocal visible
        if waiting and action == "certify" and not visible:
            visible = True
            text = f"WORK COMPLETE [flow:{waiting}] ORD-17 {case.cert.candidate}"
            messages = tracker._task(case.request["task"]).setdefault("messages", [])
            messages.append(text + (" altered" if marker == "mismatched" else ""))
            if marker == "duplicate":
                messages.append(text)
        return host.ports.roles.permit(binding, action)

    roles = replace(host.ports.roles, permit=permit)
    ports = replace(host.ports, settled=settled, roles=roles)
    case.marker = marker
    case.count = tracker.events.count("comment")
    case.result = dispatch(
        case.root, case.request, write=True, tracker=lambda _: (), host=replace(host, ports=ports)
    )
    assert visible


@then(parsers.parse("the writer posts no comment and reports {outcome}"))
def _no_repeat(case, outcome):
    assert case.ready.project.tracker.events.count("comment") == case.count
    assert case.result["outcome"] == outcome
    assert case.journal_state() == (
        19 if outcome == "ok" else 18,
        outcome == "partial",
        2 if case.marker == "duplicate" else 1,
    )
    assert case.forge.calls == 1
