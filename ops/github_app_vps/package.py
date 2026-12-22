"""Local operator preparation. Never transfer operator.json to the service."""

from __future__ import annotations

import json
import os
import secrets
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

from .events import APP, INSTALLATION, RID, require
from .ledger import canonical, keys, seal


def _write(path: Path, data: dict) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(canonical(data))
        stream.flush()
        os.fsync(stream.fileno())


def provision(home: Path) -> None:
    """Allocate isolated credentials exactly once in a new private folder."""
    home.mkdir(mode=0o700)
    encryption, authority, public = keys()
    _, signing, verify = keys()
    read, write, queue, ingress, send = [secrets.token_hex(32) for _ in range(5)]
    configurations = {
        "operator": dict(authority_secret=authority, key=encryption),
        "receiver": dict(webhook=ingress, queue=queue),
        "issuer": dict(read=read, publish=write),
        "worker": dict(
            queue=queue,
            lease=read,
            publish=send,
            signing=signing,
            authority=public,
            key=encryption,
            inbox="/etc/beadloom545/approved",
        ),
        "publisher": dict(public=verify, inbound=send, lease=write),
    }
    for role, config in configurations.items():
        _write(home / (role + ".json"), dict(role=role, **config))


def primary_ingress(operator: Path, output: Path) -> None:
    """Provision the receiver without requiring an active approval authority."""
    from .events import PRIMARY

    require(PRIMARY, "primary_only")
    output.mkdir(mode=0o700)
    _write(
        output / "receiver.json",
        dict(
            role="receiver",
            webhook=(operator / "webhook.key").read_text(),
            queue=secrets.token_hex(32),
        ),
    )


def primary_services(operator: Path, output: Path, *, observe_until: int) -> None:
    """Issue fresh IPC credentials. Never include the approval or App keys here."""
    from . import primary
    from .events import PRIMARY

    require(PRIMARY, "primary_only")
    receiver = json.loads((output / "receiver.json").read_bytes())
    require(receiver["webhook"] == (operator / "webhook.key").read_text(), "receiver_mismatch")
    authority = json.loads((operator / "owner.json").read_bytes())
    reviewers = json.loads((operator / "reviewers.json").read_bytes())
    require(
        reviewers
        and authority["authority"] not in reviewers
        and all(len(bytes.fromhex(r)) == 32 for r in reviewers),
        "reviewers",
    )
    _, signing, public = keys()
    read, publish, send = [secrets.token_hex(32) for _ in range(3)]
    configs = {
        "issuer": dict(read=read, publish=publish),
        "worker": dict(
            queue=receiver["queue"],
            lease=read,
            publish=send,
            signing=signing,
            key=authority["key"],
            authority=authority["authority"],
            reviewers=reviewers,
            mode_file="/etc/beadloom-main/mode",
            inbox="/etc/beadloom-main/approved",
            observe_until=observe_until,
            policy=primary.POLICY,
        ),
        "publisher": dict(
            public=public,
            owner=authority["authority"],
            policy=primary.POLICY,
            inbound=send,
            lease=publish,
            mode_file="/etc/beadloom-main/mode",
            inbox="/etc/beadloom-main/approved",
        ),
    }
    for role, config in configs.items():
        _write(output / (role + ".json"), dict(role=role, **config))


def approve(
    home: Path,
    source: Path,
    *,
    number: int,
    version: int,
    expires: int,
    active: bool,
    output: Path,
) -> None:
    """Seal the external commitment and certificate for the exact approved work."""
    cfg = json.loads((home / "operator.json").read_bytes())
    item = json.loads(source.read_bytes())
    require(
        (item["repository"], item["app"], item["installation"]) == (RID, APP, INSTALLATION),
        "scope",
    )
    require(type(active) is bool and type(version) is int and version > 0, "decision")
    value = dict(item, number=number, version=version, expires=expires, active=active)
    _write(output, seal(value, cfg["key"], cfg["authority_secret"]))
