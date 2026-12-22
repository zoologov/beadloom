"""One operator-installed change to the primary repository's pinned definitions.

The worker, publisher and merger read the same root-controlled state beside
the mode switch. Each role separately pins the exact state bytes in its
deployment credential. Missing or mismatched generations disable approval.
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from . import primary as p

CONFIG = ".beadloom/config.yml"
BASE = "2f71bfa4f1698535730fe825291e951f68be3d03"
NEW_PINS = {
    **p.DEFINITIONS,
    CONFIG: "b1b0f540df2d602433a1dc9ec64eba1779d94d64ab189cf35f1cbcdcf3253936",
}
CHANGE = dict(
    repo=p.REPO,
    repository=p.RID,
    target="main",
    base=BASE,
    path=CONFIG,
    old=p.DEFINITIONS[CONFIG],
    new=NEW_PINS[CONFIG],
    previous=p.POLICY,
)
TRANSITION = p.digest(["owner-config-transition-v1", CHANGE])
PROMOTED = p.digest(
    ["owner-review-v1", p.REPO, p.RID, p.APP, p.INSTALLATION, p.WORKFLOW, NEW_PINS, p.REQUIRED]
)
DOMAIN = b"beadloom-config-state-v1\0"
STATE = "config-state.json"
RECEIPT = "merge-receipt.json"
RECEIPT_DOMAIN = b"beadloom-merge-receipt-v1\0"
FIELDS = ("number", "base", "head", "tree", "branch", "run", "attempt", "merge_tree", "files")


def check_change(data):
    """The detached reviewer explicitly covers both hashes and the exact changed blob."""
    p.require(
        isinstance(data["files"], list)
        and all(isinstance(row, list) and len(row) in (3, 4) for row in data["files"]),
        "invalid_change_rows",
    )
    entries = [r for r in data["files"] if r[0] == CONFIG or CONFIG in r[3:]]
    p.require(
        data["base"] == BASE
        and data["head"] != BASE
        and data["tree"] == data["merge_tree"]
        and len(entries) == 1
        and len(entries[0]) == 3
        and entries[0][1] == "modified"
        and re.fullmatch("[a-f0-9]{40}", entries[0][2])
        and p.canonical(data["change"]) == p.canonical(CHANGE)
        and p.canonical(data["review"]["review"]["change"]) == p.canonical(CHANGE),
        "config_review_required",
    )


def _sign(key, claims):
    return dict(claims=claims, signature=key.sign(DOMAIN + p.canonical(claims)).hex())


def permit(key, decision, raw):
    """Pin one encrypted owner decision, including its review, generation and lifetime."""
    p.scope(decision)
    p.require(decision["active"] and decision["policy"] == TRANSITION, "wrong_transition")
    return _sign(
        key,
        dict(
            policy=TRANSITION,
            change=CHANGE,
            approval=hashlib.sha256(raw).hexdigest(),
            decision=p.digest(decision),
            scope=p.digest({k: decision[k] for k in FIELDS}),
            **{
                k: decision[k]
                for k in (
                    "number",
                    "base",
                    "head",
                    "run",
                    "attempt",
                    "version",
                    "issued",
                    "expires",
                    "work",
                )
            },
        ),
    )


def _read(cfg, policy):
    mode = Path(cfg["mode_file"])
    p.require(
        not mode.is_symlink() and mode.read_bytes() == b"owner-review-v1\n", "transition_disabled"
    )
    path = mode.with_name(STATE)
    p.require(cfg.get("policy", p.POLICY) == policy, "config_policy_changed")
    if policy == p.POLICY:
        try:
            path.lstat()
        except FileNotFoundError:
            p.require("config_sha256" not in cfg, "config_state_missing")
            return None
        raise ValueError("config_state_unexpected")
    p.require(
        policy in (TRANSITION, PROMOTED)
        and path.resolve(strict=True) == path
        and path.is_file()
        and path.stat().st_size <= 8192,
        "unsafe_config_state",
    )
    raw = path.read_bytes()
    p.require(hashlib.sha256(raw).hexdigest() == cfg["config_sha256"], "config_state_changed")
    packet = json.loads(raw)
    claims = packet["claims"]
    p.require(
        raw == p.canonical(packet)
        and claims["policy"] == policy
        and p.canonical(claims["change"]) == p.canonical(CHANGE),
        "invalid_config_state",
    )
    public = cfg["authority"] if "authority" in cfg else cfg["owner"]
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public)).verify(
            bytes.fromhex(packet["signature"]), DOMAIN + p.canonical(claims)
        )
    except InvalidSignature as exc:
        raise ValueError("config_state_signature") from exc
    return claims


def execution(order, squash):
    """Narrow receipt without the signed order's file list or handoff evidence."""
    signed = order["claims"]["intent"]
    candidate, proof = signed["candidate"], signed["proof"]
    return dict(
        repository=p.RID,
        target="main",
        policy=TRANSITION,
        predecessor=proof["config_sha256"],
        number=candidate["number"],
        base=candidate["base"],
        head=candidate["head"],
        tree=candidate["tree"],
        workflow_check_id=proof["workflow_check_id"],
        order=p.digest(order),
        squash=squash,
    )


def _verify_receipt(cfg, packet, expected):
    p.require(cfg.get("receipt_public"), "unknown_receipt_issuer")
    public = bytes.fromhex(cfg["receipt_public"])
    p.require(
        all(
            public != bytes.fromhex(cfg[k])
            for k in ("owner", "authority", "check_key", "public")
            if k in cfg
        )
        and p.canonical(packet["claims"]) == p.canonical(expected),
        "wrong_merge_receipt",
    )
    try:
        Ed25519PublicKey.from_public_bytes(public).verify(
            bytes.fromhex(packet["signature"]), RECEIPT_DOMAIN + p.canonical(expected)
        )
    except InvalidSignature as exc:
        raise ValueError("merge_receipt_signature") from exc


def live(cfg, policy, scope, *, now, evidence=None):
    """Never select a phase from PR content or from a message alone."""
    state = _read(cfg, policy)
    if state is None:
        return
    if policy == PROMOTED:
        packet = state["execution"]
        _verify_receipt(
            cfg,
            packet,
            dict(
                repository=p.RID,
                target="main",
                policy=TRANSITION,
                base=BASE,
                **{
                    k: state[k]
                    for k in (
                        "order",
                        "number",
                        "head",
                        "tree",
                        "workflow_check_id",
                        "squash",
                        "predecessor",
                    )
                },
            ),
        )
        p.require(
            re.fullmatch("[a-f0-9]{40}", state["squash"])
            and scope["base"] != BASE
            and scope["number"] != state["number"],
            "retired_transition",
        )
        return
    p.require(
        state["base"] == BASE
        and state["head"] != BASE
        and all(p.canonical(state[k]) == p.canonical(scope[k]) for k in ("head", "base", "number"))
        and state["issued"] <= now < state["expires"] <= state["issued"] + 72 * 3600,
        "wrong_config_transition",
    )
    if "approval_generation" in scope:
        p.require(scope["approval_generation"] == state["version"], "config_generation_changed")
    if "review" in scope:
        p.require(p.digest(scope) == state["decision"], "config_decision_changed")
    if "files" in scope:
        p.require(
            state["scope"] == p.digest({k: scope[k] for k in FIELDS}),
            "config_candidate_changed",
        )
    if evidence is not None:
        p.require(evidence == state["approval"], "config_approval_changed")
    path = Path(cfg["inbox"]) / f"{state['number']}.sealed"
    p.require(
        path.is_file()
        and not path.is_symlink()
        and path.stat().st_size <= 5 * 1024 * 1024
        and hashlib.sha256(path.read_bytes()).hexdigest() == state["approval"],
        "config_approval_changed",
    )
    return state["expires"]


def verify_definition(content, path, digest):
    p.require(
        content["path"] == path
        and content["type"] == "file"
        and content["encoding"] == "base64"
        and "target" not in content
        and hashlib.sha256(
            base64.b64decode(content["content"].replace("\n", ""), validate=True)
        ).hexdigest()
        == digest,
        "pinned_input_changed",
    )


def verify_tree(get, ref, pins, *, tree=None):
    """Contents can follow a symlink. Verify regular blobs against the Git tree too."""
    commit = get(f"/git/commits/{ref}")
    actual = commit["tree"]["sha"]
    p.require(
        commit["sha"] == ref
        and re.fullmatch("[a-f0-9]{40}", actual)
        and (tree is None or actual == tree),
        "config_commit_changed",
    )
    listing = get(f"/git/trees/{actual}?recursive=1")
    rows = [r for r in listing["tree"] if r["path"] in pins]
    paths = {r["path"]: r for r in rows}
    p.require(
        listing["truncated"] is False
        and listing["sha"] == actual
        and len(paths) == len(rows)
        and set(paths) == set(pins),
        "incomplete_config_tree",
    )
    for name, digest in pins.items():
        row = paths[name]
        obj = get(f"/contents/{name}?ref={ref}")
        p.require(
            row["type"] == "blob"
            and row["mode"] == "100644"
            and re.fullmatch("[a-f0-9]{40}", row["sha"])
            and obj["sha"] == row["sha"]
            and "submodule_git_url" not in obj,
            "config_blob_changed",
        )
        verify_definition(obj, name, digest)
    return paths[CONFIG]["sha"]


def verify_pair(get, policy, scope):
    p.require(policy in (TRANSITION, PROMOTED), "unknown_config_policy")
    old = verify_tree(get, scope["base"], p.DEFINITIONS if policy == TRANSITION else NEW_PINS)
    new = verify_tree(get, scope["head"], NEW_PINS, tree=scope["tree"])
    if policy == TRANSITION:
        p.require(
            scope["base"] == BASE and old != new and [CONFIG, "modified", new] in scope["files"],
            "wrong_config_pair",
        )
    else:
        p.require(old == new and scope["base"] != BASE, "retired_config")


def promote(get, cfg, order, key):
    """GET-only reconciliation. A signed request alone never ratifies a new pin."""
    from .integration import _timestamp, consent
    from .merge_host import target

    claims = order["claims"]
    signed = claims["intent"]
    candidate, proof = signed["candidate"], signed["proof"]
    scope = proof["scope"]
    p.check_identity(proof.get("workflow_check_id"), proof["jobs"])
    boundary = target("main", cfg["ruleset"]["id"])
    p.require(
        cfg["branch"] == "main"
        and cfg["mode"] == "owner-review-v1"
        and key.public_key().public_bytes_raw().hex() == cfg["owner"]
        and candidate["boundary"] == vars(boundary)
        and signed.get("receipt_public") == cfg["receipt_public"]
        and proof["policy"] == TRANSITION
        and proof["config_sha256"] == cfg["config_sha256"]
        and all(candidate[k] == scope[k] for k in ("head", "base", "tree", "number"))
        and candidate["source"] == scope["branch"],
        "wrong_config_order",
    )
    # Validate the original order at issue. No expired credential can authorise another PUT.
    consent(order, signed, cfg["owner"], now=claims["issued"])
    live(cfg, TRANSITION, scope, now=claims["issued"], evidence=proof["evidence"])
    boundary.verify(get, cfg["ruleset"])
    p.require(p.protection(get("/branches/main/protection")) == 9, "missing_checks")
    verify_pair(get, TRANSITION, scope)
    sha = boundary.confirm(get, candidate)
    merged_at = _timestamp(get(f"/pulls/{candidate['number']}")["merged_at"])
    p.require(merged_at.tzinfo is not None, "missing_merge_timestamp")
    consent(order, signed, cfg["owner"], now=merged_at.timestamp())
    verify_tree(get, sha, NEW_PINS, tree=candidate["tree"])
    boundary.verify(get, cfg["ruleset"])
    p.require(p.protection(get("/branches/main/protection")) == 9, "missing_checks")
    p.require(sha == boundary.confirm(get, candidate), "config_squash_changed")
    live(cfg, TRANSITION, scope, now=merged_at.timestamp(), evidence=proof["evidence"])
    path = Path(cfg["mode_file"]).with_name(RECEIPT)
    p.require(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= 4096,
        "missing_merge_receipt",
    )
    receipt = json.loads(path.read_bytes())
    _verify_receipt(cfg, receipt, execution(order, sha))
    return _sign(
        key,
        dict(
            policy=PROMOTED,
            execution=receipt,
            change=CHANGE,
            number=scope["number"],
            head=scope["head"],
            tree=scope["tree"],
            workflow_check_id=proof["workflow_check_id"],
            squash=sha,
            predecessor=cfg["config_sha256"],
            order=p.digest(order),
        ),
    )
