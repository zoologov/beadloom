"""Authenticate deliveries and the short-lived, public part of a decision."""

from __future__ import annotations

import hashlib
import hmac
import json
import re
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

REPO = 42
INSTALLATION = 314
PR = 17
RUN = 79
CHECK = "beadloom/workflow"


def encode(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sign(secret: str, body: bytes) -> str:
    return "sha256=" + hmac.digest(secret.encode(), body, "sha256").hex()


def webhook(secret: str, head: str, delivery_id: str) -> tuple[bytes, dict[str, str]]:
    raw = encode(
        {
            "action": "synchronize",
            "installation": {"id": INSTALLATION},
            "repository": {"id": REPO},
            "number": PR,
            "pull_request": {"head": {"sha": head}},
        }
    )
    return raw, {
        "X-Hub-Signature-256": sign(secret, raw),
        "X-GitHub-Event": "pull_request",
        "X-GitHub-Delivery": delivery_id,
    }


def delivery(secret: str, head: str, raw: bytes, headers: Any) -> str:
    if not hmac.compare_digest(sign(secret, raw), headers.get("X-Hub-Signature-256", "")):
        raise ValueError("invalid_signature")
    name = headers.get("X-GitHub-Delivery", "")
    if headers.get("X-GitHub-Event") != "pull_request" or not re.fullmatch(
        r"[a-zA-Z0-9-]{1,80}", name
    ):
        raise ValueError("invalid_event")
    event = json.loads(raw)
    if (
        event["repository"]["id"] != REPO
        or event["installation"]["id"] != INSTALLATION
        or event["number"] != PR
        or event["pull_request"]["head"]["sha"] != head
        or event["action"] not in ("opened", "reopened", "synchronize")
    ):
        raise ValueError("wrong_subject")
    return name


def keypair() -> tuple[str, str]:
    key = Ed25519PrivateKey.generate()
    return key.private_bytes_raw().hex(), key.public_key().public_bytes_raw().hex()


def _claims(binding: dict, state: dict, now: int) -> dict:
    if state["active"] is not True or not state["receipt"]:
        raise ValueError("inactive")
    return {
        "scope": dict(binding),
        "generation": state["generation"],
        "receipt": state["receipt"],
        "issued": now,
        "expires": now + 120,
        "audience": "lab-gate-v1",
    }


def attestation(private: str, binding: dict, state: dict, *, now: int) -> dict:
    claims = _claims(binding, state, now)
    key = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(private))
    return {"claims": claims, "signature": key.sign(encode(claims)).hex()}


def verify_ticket(public: str, binding: dict, state: dict, ticket: dict, *, now: int) -> None:
    claims = ticket["claims"]
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public)).verify(
            bytes.fromhex(ticket["signature"]), encode(claims)
        )
    except InvalidSignature as exc:
        raise ValueError("bad_signature") from exc
    if (
        encode(claims) != encode(_claims(binding, state, claims["issued"]))
        or not claims["issued"] <= now < claims["expires"]
    ):
        raise ValueError("stale_verdict")
