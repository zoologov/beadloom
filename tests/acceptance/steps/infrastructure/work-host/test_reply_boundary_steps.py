"""Exercise the inherited stream with both ordinary and high-numbered duplicates."""

from __future__ import annotations

import fcntl
import json
import os
import resource
import socket
from contextlib import suppress
from unittest.mock import patch

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.infrastructure.work_host import channel

scenarios("../../../infrastructure/work-host/reply_boundary.feature")

_FD_SETSIZE = 1024


@pytest.fixture(autouse=True, params=["native", "high"])
def descriptor(request):
    """Raise only the duplicate inside call(). The launcher keeps its original socket."""
    if request.param == "native":
        yield
        return

    def duplicate(fd):
        high = fcntl.fcntl(fd, fcntl.F_DUPFD_CLOEXEC, _FD_SETSIZE)
        assert high >= _FD_SETSIZE
        return high

    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    if 0 <= hard <= _FD_SETSIZE:
        pytest.fail(
            f"High descriptor tests require hard RLIMIT_NOFILE > {_FD_SETSIZE}, got {hard}"
        )
    if 0 <= soft <= _FD_SETSIZE:
        resource.setrlimit(resource.RLIMIT_NOFILE, (_FD_SETSIZE + 1, hard))
    try:
        with patch.object(channel, "os", wraps=os, environ=os.environ) as api:
            api.dup.side_effect = duplicate
            yield
            assert api.dup.called
    finally:
        if 0 <= soft <= _FD_SETSIZE:
            resource.setrlimit(resource.RLIMIT_NOFILE, (soft, hard))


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


@when("the host sends data before the request")
def pending(peer):
    peer.sendall(b"late")


@when("the host closes its sending side")
def eof(peer):
    peer.shutdown(socket.SHUT_WR)


@then("the client refuses the command before dispatch")
def no_dispatch(peer, tmp_path):
    with patch.object(channel, "_send", wraps=channel._send) as dispatch:
        assert channel.call(tmp_path, {"request_id": "second"}, write=True) is None
        dispatch.assert_not_called()
    # A half-closed Unix socket can stay open for reading on macOS.
    peer.setblocking(False)
    with suppress(BlockingIOError):
        assert peer.recv(1) == b""


@then("a second command cannot consume that reply")
def second(peer, tmp_path):
    assert channel.call(tmp_path, {"request_id": "second"}, write=True) is None
    assert peer.recv(1) == b""


@when(parsers.parse("a response for the {which} exchange arrives"), target_fixture="result")
def response(peer, monkeypatch, tmp_path, which):
    assert which in {"same", "wrong"}
    send = channel._send
    replies = []

    def after_dispatch(client, packet):
        send(client, packet)
        request = channel._receive(peer)
        exchange = request["exchange"]
        if which == "wrong":
            exchange = ("1" if exchange[0] == "0" else "0") + exchange[1:]
        send(peer, {"exchange": exchange, "result": {"outcome": "ok"}})
        replies.append(json.loads(request["body"]))

    monkeypatch.setattr(channel, "_send", after_dispatch)
    result = channel.call(tmp_path, {"request_id": "second"}, write=True)
    assert replies == [{"request_id": "second"}]
    return result


@then("the client accepts the acknowledgement")
def accept(result):
    assert result == {"outcome": "ok"}


@then("the client refuses the mismatched response")
def reject(result, peer):
    assert result is None
    assert peer.recv(1) == b""
