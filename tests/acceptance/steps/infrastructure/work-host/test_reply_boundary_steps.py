"""Exercise the real inherited stream with a deterministic timeout after dispatch."""

from __future__ import annotations

import socket
from contextlib import suppress

from pytest_bdd import given, scenarios, then, when

from beadloom.infrastructure.work_host import channel

scenarios("../../../infrastructure/work-host/reply_boundary.feature")


@given("a connected host socket", target_fixture="peer")
def connected(monkeypatch):
    host, client = socket.socketpair()
    with host, client:
        monkeypatch.setenv("BEADLOOM_WORK_FD", str(client.fileno()))
        host.settimeout(2)
        yield host


@when("the client times out after sending its first command")
def timeout(monkeypatch, peer, tmp_path):
    def expire(_peer):
        raise TimeoutError

    with monkeypatch.context() as context:
        context.setattr(channel, "_receive", expire)
        assert channel.call(tmp_path, {"request_id": "first"}, write=True) is None
    assert "first" in str(channel._receive(peer)["body"])


@when("the host replies late")
def reply(peer):
    peer.setblocking(True)
    with suppress(BrokenPipeError):
        channel._send(peer, {"request_id": "first", "outcome": "ok"})
    peer.settimeout(2)


@then("a second command cannot consume that reply")
def second(peer, tmp_path):
    assert channel.call(tmp_path, {"request_id": "second"}, write=True) is None
    assert peer.recv(1) == b""


@when("a response for the wrong exchange arrives")
def mismatch(peer, monkeypatch):
    send = channel._send

    def after_dispatch(client, packet):
        send(client, packet)
        late = channel._receive(peer)
        assert "second" in str(late["body"])
        send(peer, {"exchange": "other", "result": {"outcome": "ok"}})

    monkeypatch.setattr(channel, "_send", after_dispatch)


@then("the client refuses the mismatched response")
def reject(tmp_path):
    assert channel.call(tmp_path, {"request_id": "second"}, write=True) is None
