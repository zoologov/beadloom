"""Launch-scoped local transport. Only the authority holds the writer and signing key."""
# beadloom:domain=infrastructure
# beadloom:component=work-host

from __future__ import annotations

import json
import os
import secrets
import selectors
import socket
from contextlib import suppress
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

MAX_BODY = 1_048_576
_DESCRIPTOR = "BEADLOOM_WORK_FD"


def connected() -> bool:
    """An invalid capability must never cause a fallback to a local writer."""
    return _DESCRIPTOR in os.environ


def _send(peer: socket.socket, packet: dict[str, object]) -> None:
    data = json.dumps(packet, allow_nan=False, ensure_ascii=False).encode()
    if len(data) > 4 * MAX_BODY:
        raise ValueError("packet_too_large")
    peer.sendall(len(data).to_bytes(4, "big") + data)


def _read(peer: socket.socket, size: int) -> bytes:
    result = bytearray()
    while len(result) < size:
        chunk = peer.recv(size - len(result))
        if not chunk:
            raise EOFError
        result.extend(chunk)
    return bytes(result)


def _receive(peer: socket.socket) -> dict[str, object]:
    size = int.from_bytes(_read(peer, 4), "big")
    if size > 4 * MAX_BODY:
        raise ValueError("packet_too_large")
    data = json.loads(_read(peer, size))
    if not isinstance(data, dict):
        raise ValueError("invalid_packet")
    return data


class ReplyLostError(RuntimeError):
    """The host may have acted. The caller must reconcile the original request."""


def call(
    root: Path,
    raw: object,
    *,
    write: bool,
    entry: str | None = None,
    report_loss: bool = False,
) -> dict[str, object] | None:
    """Use only the inherited descriptor. Preserve the low-level no-reply API."""
    attempted = False
    try:
        fd = int(os.environ[_DESCRIPTOR])
        if fd < 3:
            raise ValueError("invalid_channel")
        os.set_inheritable(fd, False)
        with socket.socket(fileno=os.dup(fd)) as peer:
            if peer.family != socket.AF_UNIX or peer.type != socket.SOCK_STREAM:
                raise ValueError("invalid_channel")
            peer.settimeout(120)
            body = (
                raw.decode("utf-8")
                if isinstance(raw, bytes)
                else json.dumps(raw, allow_nan=False, separators=(",", ":"))
            )
            exchange = secrets.token_hex(16)
            packet = {
                "exchange": exchange,
                "workspace": str(root.resolve()),
                "write": write,
                "entry": entry,
                "body": body,
            }
            try:
                # A response before the request, or EOF after shutdown, cannot
                # belong to this call. Do not dispatch on an ambiguous stream.
                # The duplicate can exceed select()'s descriptor range.
                with selectors.DefaultSelector() as selector:
                    selector.register(peer, selectors.EVENT_READ)
                    if selector.select(timeout=0):
                        raise ValueError("unexpected_reply")
                # sendall can fail after handing off the whole frame. Once sending
                # starts we can no longer promise an absent effect.
                attempted = True
                _send(peer, packet)
                reply = _receive(peer)
                result = reply.get("result")
                if reply.get("exchange") != exchange or not isinstance(result, dict):
                    raise ValueError("invalid_reply")
                return result
            except BaseException:
                # Closing a duplicate leaves the launcher's original stream alive.
                # A partial frame or late reply makes every descriptor unsafe to reuse.
                with suppress(OSError):
                    peer.shutdown(socket.SHUT_RDWR)
                raise
    except (OSError, ValueError, TypeError, EOFError, OverflowError, RecursionError) as exc:
        if write and report_loss and attempted:
            raise ReplyLostError from exc
        return None


def serve_packets(
    peer: socket.socket, handler: Callable[[dict[str, object]], dict[str, object]]
) -> None:
    """Serve one pre-authenticated socket pair. No listener or project-discovered endpoint."""
    if peer.family != socket.AF_UNIX or peer.type != socket.SOCK_STREAM:
        raise ValueError("invalid_channel")
    peer.set_inheritable(False)
    try:
        while True:
            packet = _receive(peer)
            exchange = packet.pop("exchange", None)
            if not isinstance(exchange, str) or len(exchange) != 32:
                raise ValueError("invalid_exchange")
            result = handler(packet)
            _send(peer, {"exchange": exchange, "result": result})
    except (OSError, EOFError, ValueError, RecursionError):
        return
