"""Launch-scoped local transport. Only the authority holds the writer and signing key."""
# beadloom:domain=infrastructure
# beadloom:component=work-host

from __future__ import annotations

import json
import os
import socket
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


def call(
    root: Path, raw: object, *, write: bool, entry: str | None = None
) -> dict[str, object] | None:
    """Use only the already connected descriptor inherited from the launcher."""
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
                raw.decode("utf-8") if isinstance(raw, bytes) else json.dumps(raw, allow_nan=False)
            )
            _send(
                peer,
                {"workspace": str(root.resolve()), "write": write, "entry": entry, "body": body},
            )
            return _receive(peer)
    except (OSError, ValueError, TypeError, EOFError, OverflowError, RecursionError):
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
            result = handler(packet)
            _send(peer, result)
    except (OSError, EOFError, ValueError, RecursionError):
        return
