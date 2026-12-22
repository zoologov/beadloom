"""Short-lived, read-only handoff. No check credential crosses to the merge service."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from . import config_transition as config
from . import primary as p
from .ledger import DOMAIN as APPROVAL

LIFETIME = 150
DOMAIN = b"beadloom-integration-handoff-v3\0"


def _file(cfg, number):
    p.require(type(number) is int and number > 0, "invalid_pr")
    return Path(cfg["handoff"]) / f"verified-{number}.json"


def retire(cfg, number):
    if "handoff" in cfg:
        _file(cfg, number).unlink(missing_ok=True)


def publish(
    cfg,
    observed,
    data,
    jobs,
    receipt,
    raw,
    *,
    now,
    workflow_check_id,
    publication_serial,
    clock=None,
):
    if "handoff" not in cfg:
        return
    p.check_identity(workflow_check_id, jobs)
    p.require(
        type(publication_serial) is int and publication_serial > 0, "invalid_publication_serial"
    )
    path = _file(cfg, observed["number"])
    claims = dict(
        scope=observed,
        work=data["work"],
        version=data["version"],
        publication_serial=publication_serial,
        repository=p.RID,
        app=p.APP,
        policy=data.get("policy", p.POLICY),
        **({"config_sha256": cfg["config_sha256"]} if "config_sha256" in cfg else {}),
        evidence=hashlib.sha256(raw).hexdigest(),
        receipt=receipt,
        workflow_check_id=workflow_check_id,
        jobs=jobs,
        issued=now,
        expires=min(now + LIFETIME, data["expires"]),
    )
    key = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(cfg["signing"]))
    packet = dict(claims=claims, signature=key.sign(DOMAIN + p.canonical(claims)).hex())
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        output.write(p.canonical(packet))
        output.flush()
        os.fsync(output.fileno())
        os.fchmod(output.fileno(), 0o640)
    pending = Path(output.name)
    try:
        path_to_evidence = Path(cfg["inbox"]) / f"{observed['number']}.sealed"
        p.require(
            not path_to_evidence.is_symlink()
            and hashlib.sha256(path_to_evidence.read_bytes()).hexdigest() == claims["evidence"],
            "approval_changed",
        )
        deadline = config.live(
            cfg, claims["policy"], observed, now=now, evidence=claims["evidence"]
        )
        p.require(deadline is None or claims["expires"] <= deadline, "config_expiry")
        current = int(clock()) if clock else now
        p.require(now <= current < claims["expires"], "handoff_expired")
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def _verify(public, signature, message):
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public)).verify(
            bytes.fromhex(signature), message
        )
    except InvalidSignature as exc:
        raise ValueError("invalid_handoff_signature") from exc


def read(cfg, number, *, now):
    mode = Path(cfg["mode_file"])
    p.require(
        not mode.is_symlink() and mode.read_bytes() == b"owner-review-v1\n", "transition_disabled"
    )
    proof = _file(cfg, number)
    path = Path(cfg["inbox"]) / f"{number}.sealed"
    p.require(
        not proof.is_symlink()
        and not path.is_symlink()
        and proof.stat().st_size <= 5 * 1024 * 1024
        and path.stat().st_size <= 5 * 1024 * 1024,
        "unsafe_handoff",
    )
    packet = json.loads(proof.read_bytes())
    claims = packet["claims"]
    _verify(cfg["check_key"], packet["signature"], DOMAIN + p.canonical(claims))
    p.check_identity(claims.get("workflow_check_id"), claims["jobs"])
    raw = path.read_bytes()
    p.require(
        claims["scope"]["number"] == number
        and type(claims["publication_serial"]) is int
        and claims["publication_serial"] > 0
        and claims["issued"] <= now < claims["expires"] <= claims["issued"] + LIFETIME
        and cfg["owner"] != cfg["check_key"]
        and claims["repository"] == p.RID
        and claims["app"] == p.APP
        and claims.get("config_sha256") == cfg.get("config_sha256")
        and set(claims["jobs"]) == set(p.ACTIONS)
        and claims["evidence"] == hashlib.sha256(raw).hexdigest(),
        "handoff_changed",
    )
    envelope = json.loads(raw)
    _verify(cfg["owner"], envelope["sig"], APPROVAL + envelope["blob"].encode("ascii"))
    deadline = config.live(
        cfg, claims["policy"], claims["scope"], now=now, evidence=claims["evidence"]
    )
    p.require(deadline is None or claims["expires"] <= deadline, "config_expiry")
    return claims


def stable(claims):
    """Keep the one-time approval valid across refreshes of the same decision only."""
    return {k: v for k, v in claims.items() if k not in ("issued", "expires")}
