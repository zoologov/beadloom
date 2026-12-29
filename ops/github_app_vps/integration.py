"""Separate, owner-authorised merge authority. No permission to publish checks."""

from __future__ import annotations

import fcntl
import hashlib
import http.client
import json
import os
import re
import secrets
import sqlite3
from contextlib import closing, contextmanager, suppress
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import TYPE_CHECKING
from urllib.parse import quote

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from .primary import GITHUB_ACTIONS, canonical, digest, require

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

MERGE = b"beadloom-owner-squash-v1\0"
MergeDecision = tuple[dict[str, object], str, dict[str, object]]


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict) or not all(type(k) is str for k in value):
        raise ValueError("invalid_merge_record")
    return value


def _timestamp(value: object) -> datetime:
    if not isinstance(value, str):
        raise ValueError("invalid_ruleset_revision")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def sign(private, intent, *, issued, expires):
    claims = dict(action="squash", intent=intent, issued=issued, expires=expires)
    if "proof" in intent:
        # Distinguish two explicit orders even if signed in the same second.
        claims["order_id"] = secrets.token_hex(16)
    return {"claims": claims, "signature": private.sign(MERGE + canonical(claims)).hex()}


def consent(packet, intent, authority, *, now):
    body = packet["claims"]
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(authority)).verify(
            bytes.fromhex(packet["signature"]), MERGE + canonical(body)
        )
    except InvalidSignature as exc:
        raise ValueError("invalid_merge_signature") from exc
    require(
        body["action"] == "squash"
        and canonical(intent) == canonical(body["intent"])
        and ("proof" not in intent or re.fullmatch("[a-f0-9]{32}", body.get("order_id", "")))
        and type(body["issued"]) is int
        and type(body["expires"]) is int
        and body["issued"] <= now < body["expires"] <= body["issued"] + 1800,
        "stale_merge_approval",
    )
    return True


@dataclass(frozen=True)
class Boundary:
    repo: str
    repository: int
    branch: str
    ruleset: int
    merger: int
    bot: int
    verifier: int

    def __post_init__(self) -> None:
        require(
            all(
                type(v) is int and v > 0
                for v in (self.repository, self.ruleset, self.merger, self.bot, self.verifier)
            )
            and len({self.verifier, self.merger, GITHUB_ACTIONS}) == 3
            and re.fullmatch(r"[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+", self.repo)
            and re.fullmatch(r"[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_-]+)*", self.branch),
            "invalid_boundary",
        )

    def definition(self) -> dict[str, object]:
        """Only the update restriction is bypassable. The nine classic checks stay separate."""
        return {
            "name": "Beadloom single merge writer",
            "target": "branch",
            "enforcement": "active",
            "bypass_actors": [
                {
                    "actor_type": "Integration",
                    "actor_id": self.merger,
                    "bypass_mode": "pull_request",
                }
            ],
            "conditions": {"ref_name": {"include": ["refs/heads/" + self.branch], "exclude": []}},
            "rules": [{"type": "update"}],
        }

    def check(self, rules: dict[str, object], visible: object) -> None:
        expected = self.definition()
        require(
            rules.get("id") == self.ruleset
            and rules.get("source_type") == "Repository"
            and rules.get("source") == self.repo
            and all(
                canonical(rules.get(key)) == canonical(value) for key, value in expected.items()
            )
            and isinstance(visible, list)
            and len(visible) == 1
            and isinstance(visible[0], dict)
            and visible[0].get("type") == "update"
            and visible[0].get("ruleset_id") == self.ruleset
            and visible[0].get("ruleset_source_type") == "Repository"
            and visible[0].get("ruleset_source") == self.repo,
            "exclusive_writer_unverified",
        )

    def verify(
        self,
        get: Callable[[str], object],
        pinned: dict[str, object] | None = None,
        *,
        observer: bool = False,
    ) -> dict[str, object]:
        """Only an administrator can enrol an exception list. Pin its exact live revision."""
        repo = _object(get(""))
        require(
            (repo["id"], repo["full_name"]) == (self.repository, self.repo), "wrong_repository"
        )
        rules = _object(get(f"/rulesets/{self.ruleset}"))
        visible = get(f"/rules/branches/{quote(self.branch, safe='')}")
        if pinned is not None:
            self.check(pinned, visible)
            _revision(pinned, rules)
            if "bypass_actors" not in rules:
                require(
                    rules.get("current_user_can_bypass")
                    == ("never" if observer else "pull_requests_only"),
                    "wrong_credential",
                )
                rules = {**rules, "bypass_actors": pinned["bypass_actors"]}
        self.check(rules, visible)
        return rules

    def confirm(
        self,
        get: Callable[[str], object],
        intent: dict[str, object],
        reply: dict[str, object] | None = None,
    ) -> str:
        """Check the actual result from the caller's own authenticated read port."""
        pr = _object(get(f"/pulls/{intent['number']}"))
        require(pr["state"] == "closed" and pr["merged"] is True, "merge_unconfirmed")
        sha = _sha(pr["merge_commit_sha"])
        if reply is not None:
            require(reply.get("merged") is True and reply.get("sha") == sha, "unexpected_reply")
        commit = _object(get("/git/commits/" + sha))
        parents = commit["parents"]
        head, base = _object(pr["head"]), _object(pr["base"])
        bot = _object(pr["merged_by"])
        ref = _object(get("/git/ref/heads/" + self.branch))
        require(
            pr["number"] == intent["number"]
            and head["sha"] == intent["head"]
            and base["ref"] == self.branch
            and base["sha"] == intent["base"]
            and all(
                repo["id"] == self.repository and repo["full_name"] == self.repo
                for repo in (_object(base["repo"]), _object(head["repo"]))
            )
            and head["ref"] == intent["source"]
            and type(bot["id"]) is int
            and bot["id"] == self.bot
            and bot["type"] == "Bot"
            and commit["sha"] == sha
            and isinstance(parents, list)
            and [_object(x)["sha"] for x in parents] == [intent["base"]]
            and _object(commit["tree"])["sha"] == intent["tree"]
            and _object(ref["object"])["sha"] == sha,
            "squash_proof_mismatch",
        )
        return sha


def _revision(pinned: dict[str, object], live: dict[str, object]) -> None:
    require(pinned["node_id"] and pinned["node_id"] == live["node_id"], "wrong_rule")
    for field in ("created_at", "updated_at"):
        start, end = (_timestamp(r[field]) for r in (pinned, live))
        require(start.tzinfo and end.tzinfo and start == end, "ruleset_changed")


def _sha(value: object) -> str:
    if type(value) is not str or not re.fullmatch("[a-f0-9]{40}", value):
        raise ValueError("invalid_sha")
    return value


class WorkflowDisputeError(ValueError):
    """A positive conflict with the same completed workflow check."""

    def __init__(self, observed: dict[str, object]) -> None:
        super().__init__("owner_approval_disputed")
        self.observed = canonical(
            {name: observed[name] for name in ("id", "head_sha", "external_id", "conclusion")}
        )


def _record_unsent(
    db: sqlite3.Connection,
    key: str,
    encoded: bytes,
    reason: str,
    order: str | None,
    managed_evidence: bytes | None = None,
    *,
    early: bool = False,
    dispute: WorkflowDisputeError | None = None,
) -> None:
    """Archive this reservation while still under the sole writer's lock."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "CREATE TABLE IF NOT EXISTS unsent_merges (request TEXT NOT NULL, "
            "intent BLOB NOT NULL, created INTEGER NOT NULL, refused INTEGER NOT NULL, "
            "reason TEXT NOT NULL)"
        )
        if managed_evidence is not None:
            # Preserve the failed attempt without consuming this PR's unique landing slot.
            db.execute(
                "CREATE TABLE IF NOT EXISTS unsent_managed (request TEXT NOT NULL, "
                "repository INTEGER NOT NULL, number INTEGER NOT NULL, evidence BLOB NOT NULL, "
                "reason TEXT NOT NULL, refused INTEGER NOT NULL)"
            )
            archived = db.execute(
                "INSERT INTO unsent_managed "
                "SELECT request,repository,number,evidence,?,unixepoch() "
                "FROM managed WHERE request=? AND evidence=?",
                (reason, key, managed_evidence),
            )
            require(archived.rowcount == 1, "reservation_changed")
            db.execute("DELETE FROM managed WHERE request=?", (key,))
        if early:
            saved = db.execute(
                "INSERT INTO unsent_merges SELECT request,?,unixepoch(),unixepoch(),? "
                "FROM owner_orders WHERE request=? AND fingerprint=? "
                "AND NOT EXISTS (SELECT 1 FROM merges WHERE request=?)",
                (encoded, reason, key, order, key),
            )
        else:
            saved = db.execute(
                "INSERT INTO unsent_merges SELECT request,intent,created,unixepoch(),? "
                "FROM merges WHERE request=? AND intent=? AND result IS NULL "
                "AND NOT EXISTS (SELECT 1 FROM managed WHERE request=?)",
                (reason, key, encoded, key),
            )
        require(saved.rowcount == 1, "reservation_changed")
        if order is not None:
            if dispute is not None:
                # Bind the observed contradiction to the exact signed order before
                # releasing it. A later order for this generation cannot clear it.
                packet = db.execute(
                    "SELECT packet FROM owner_orders WHERE request=? AND fingerprint=?",
                    (key, order),
                ).fetchone()
                require(packet is not None, "reservation_changed")
                signed = json.loads(packet[0])["claims"]["intent"]
                proof = signed["proof"]
                db.execute(
                    "INSERT INTO disputed_approvals VALUES(?,?,?,?,?,?,?,unixepoch())",
                    (
                        signed["candidate"]["boundary"]["repository"],
                        signed["candidate"]["number"],
                        proof["version"],
                        proof["publication_serial"],
                        order,
                        proof["receipt"],
                        dispute.observed,
                    ),
                )
            db.execute("INSERT INTO retired_orders VALUES (?,?)", (order, key))
            removed_order = db.execute(
                "DELETE FROM owner_orders WHERE request=? AND fingerprint=?", (key, order)
            )
            require(removed_order.rowcount == 1, "reservation_changed")
        if early:
            return
        removed = db.execute(
            "DELETE FROM merges WHERE request=? AND intent=? AND result IS NULL", (key, encoded)
        )
        require(removed.rowcount == 1, "reservation_changed")


def _claim_order(db, key, encoded, order, receipt_public):
    """Claim the authenticated order separately from any possible dispatch."""
    claims = order["claims"]
    signed = claims["intent"]
    require(canonical(signed["candidate"]) == encoded, "wrong_intent")
    fingerprint = digest(claims)
    db.execute(
        "CREATE TABLE IF NOT EXISTS retired_orders ("
        "fingerprint TEXT PRIMARY KEY, request TEXT NOT NULL)"
    )
    require(
        not db.execute(
            "SELECT 1 FROM retired_orders WHERE fingerprint=?", (fingerprint,)
        ).fetchone(),
        "order_retired",
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS disputed_approvals ("
        "repository INTEGER NOT NULL, number INTEGER NOT NULL, "
        "generation INTEGER NOT NULL, serial INTEGER NOT NULL, "
        "fingerprint TEXT NOT NULL, receipt TEXT NOT NULL, "
        "observed BLOB NOT NULL, disputed INTEGER NOT NULL, "
        "PRIMARY KEY(repository, number, generation))"
    )
    generation = signed["proof"]["version"]
    require(type(generation) is int and generation > 0, "invalid_generation")
    candidate = signed["candidate"]
    require(
        not db.execute(
            "SELECT 1 FROM disputed_approvals WHERE repository=? AND number=? AND generation>=?",
            (candidate["boundary"]["repository"], candidate["number"], generation),
        ).fetchone(),
        "owner_approval_disputed",
    )
    with db:
        db.execute(
            "INSERT INTO owner_orders VALUES(?,?,?,?)",
            (key, fingerprint, canonical(order), receipt_public),
        )
    return fingerprint


@contextmanager
def _order_checks(db, key, encoded, fingerprint, *, early=False):
    """Only checks before entering the sender can prove the order was never sent."""
    try:
        yield
    except Exception as exc:
        if fingerprint is None:
            raise
        reason = type(exc).__name__
        if type(exc) is ValueError and re.fullmatch("[a-z_]{1,48}", str(exc)):
            reason = str(exc)
        dispute = exc if isinstance(exc, WorkflowDisputeError) else None
        _record_unsent(db, key, encoded, reason, fingerprint, early=early, dispute=dispute)
        raise


def _match_order(db, request, order, receipt_public):
    """Match the original envelope before observing or reconciling its result."""
    stored = db.execute(
        "SELECT fingerprint,packet,issuer FROM owner_orders WHERE request=?", (request,)
    ).fetchone()
    expected = None
    if order is not None:
        expected = (digest(order["claims"]), canonical(order), receipt_public)
    require(stored == expected, "wrong_execution_order")


@dataclass(frozen=True)
class Merger:
    """Private, one-writer transport. The trusted launcher supplies all four ports."""

    home: Path
    boundary: Boundary
    get: Callable
    send: Callable
    pinned: dict[str, object] | None = None

    @contextmanager
    def locked(self) -> Iterator[sqlite3.Connection]:
        home = self.home
        st = home.lstat()
        require(
            home.resolve() == home
            and home.is_dir()
            and st.st_uid == os.geteuid()
            and st.st_mode & 0o077 == 0,
            "unsafe_integration_store",
        )
        with os.fdopen(
            os.open(home / "integration.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600),
            "r+b",
        ) as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise ValueError("integration_busy") from exc
            path = home / "integration.db"
            require(not path.is_symlink(), "unsafe_integration_store")
            with closing(sqlite3.connect(path, timeout=1)) as db:
                db.execute("PRAGMA synchronous=FULL")
                db.execute(
                    "CREATE TABLE IF NOT EXISTS merges (request TEXT PRIMARY KEY, "
                    "intent BLOB NOT NULL, result TEXT, created INTEGER NOT NULL)"
                )
                db.execute(
                    "CREATE TABLE IF NOT EXISTS managed (request TEXT PRIMARY KEY, "
                    "repository INTEGER NOT NULL, number INTEGER NOT NULL, evidence BLOB NOT NULL,"
                    " UNIQUE(repository, number))"
                )
                db.execute(
                    "CREATE TABLE IF NOT EXISTS owner_orders (request TEXT PRIMARY KEY, "
                    "fingerprint TEXT NOT NULL UNIQUE, packet BLOB NOT NULL, issuer TEXT)"
                )
                yield db

    def candidate(self, number):
        b = self.boundary
        require(type(number) is int and number > 0, "invalid_pr")
        rules = b.verify(self.get, self.pinned)
        pr = self.get(f"/pulls/{number}")
        require(
            pr["number"] == number
            and pr["state"] == "open"
            and pr["merged"] is False
            and pr["draft"] is False
            and pr["mergeable"] is True
            and pr["base"]["ref"] == b.branch,
            "not_ready",
        )
        for side in ("base", "head"):
            require(
                pr[side]["repo"]["id"] == b.repository and pr[side]["repo"]["full_name"] == b.repo,
                "foreign_pr",
            )
        head, base = _sha(pr["head"]["sha"]), _sha(pr["base"]["sha"])
        related = self.get(f"/commits/{head}/pulls?per_page=100")
        require(len(related) == 1 and related[0]["number"] == number, "ambiguous_pr")
        tree = self.get(f"/git/commits/{head}")
        merge = self.get("/git/commits/" + _sha(pr["merge_commit_sha"]))
        require(
            tree["sha"] == head
            and merge["sha"] == pr["merge_commit_sha"]
            and [p["sha"] for p in merge["parents"]] == [base, head]
            and merge["tree"]["sha"] == tree["tree"]["sha"],
            "merged_tree_changed",
        )
        require(self.get("/git/ref/heads/" + b.branch)["object"]["sha"] == base, "base_moved")
        return dict(
            boundary=asdict(b),
            number=number,
            source=pr["head"]["ref"],
            head=head,
            base=base,
            tree=_sha(tree["tree"]["sha"]),
            rules_version=_timestamp(rules["updated_at"]).timestamp(),
        )

    def managed_decision(self, number: int) -> MergeDecision:
        """Read a durable automatic decision. A restart may require GET-only reconciliation."""
        with self.locked() as db:
            row = db.execute(
                "SELECT request,intent,result,evidence FROM merges JOIN managed USING(request) "
                "WHERE repository=? AND number=?",
                (self.boundary.repository, number),
            ).fetchone()
        require(row is not None, "managed_decision_unavailable")
        request, encoded, result, evidence = row
        intent = _object(json.loads(encoded))
        proof = _object(json.loads(evidence))
        require(
            hashlib.sha256(encoded).hexdigest() == request
            and canonical(intent) == encoded
            and canonical(proof) == evidence
            and intent["number"] == number
            and intent["boundary"] == asdict(self.boundary),
            "wrong_intent",
        )
        if result is None:
            result = self.recover(intent)
        return intent, _sha(result), proof

    def confirmed_order(self, intent, order, receipt_public):
        """Read a completed order under the writer lock without any remote capability."""
        encoded = canonical(intent)
        key = hashlib.sha256(encoded).hexdigest()
        require(intent["boundary"] == asdict(self.boundary), "wrong_boundary")
        with self.locked() as db:
            row = db.execute("SELECT intent,result FROM merges WHERE request=?", (key,)).fetchone()
            require(row and row[0] == encoded and row[1] is not None, "execution_unconfirmed")
            _match_order(db, key, order, receipt_public)
            return _sha(row[1])

    def recover(self, intent: dict[str, object], *, order=None, receipt_public=None) -> str | None:
        """Only reconcile a previously durable intent. Never issue or retry a PUT."""
        encoded = canonical(intent)
        key = hashlib.sha256(encoded).hexdigest()
        require(intent["boundary"] == asdict(self.boundary), "wrong_boundary")
        with self.locked() as db:
            row = db.execute("SELECT intent,result FROM merges WHERE request=?", (key,)).fetchone()
            if not row:
                return None
            require(row[0] == encoded, "wrong_intent")
            _match_order(db, key, order, receipt_public)
            if row[1]:
                return _sha(row[1])
            sha = self.boundary.confirm(self.get, intent)
            with db:
                db.execute("UPDATE merges SET result=? WHERE request=?", (sha, key))
            return sha

    def _check_candidate(self, intent, encoded, authorize, final_sources, before_send):
        require(canonical(self.candidate(intent["number"])) == encoded, "stale_candidate")
        require(authorize() is True, "merge_not_authorized")
        require(canonical(self.candidate(intent["number"])) == encoded, "stale_candidate")
        if final_sources is not None:
            require(final_sources() is True, "integration_sources_changed")
        if before_send is not None:
            require(before_send() is True, "final_recheck_failed")
        # GitHub's PUT compares the head SHA only. Re-read the destination
        # under the lock and keep the external fence live.
        final = self.get(f"/pulls/{intent['number']}")
        require(
            final["number"] == intent["number"]
            and final["state"] == "open"
            and final["draft"] is False
            and final["merged"] is False
            and final["base"]["ref"] == self.boundary.branch
            and final["base"]["repo"]["id"] == self.boundary.repository
            and final["base"]["sha"] == intent["base"]
            and final["head"]["sha"] == intent["head"],
            "retargeted",
        )
        if before_send is not None:
            require(before_send() is True, "final_recheck_failed")

    def apply(
        self,
        intent,
        authorize,
        *,
        before_send=None,
        final_sources=None,
        managed=None,
        confirm_reservation=None,
        order=None,
        receipt_public=None,
        open_sender=None,
    ):
        """Persist intent before the only PUT. Ambiguous writes are reconciled by GET only."""
        require(managed is None or confirm_reservation is None, "managed_reservation")
        require(managed is None or before_send is not None, "managed_recheck_required")
        require(order is None or confirm_reservation is not None, "reservation_check_required")
        require(
            order is not None or (confirm_reservation is None and open_sender is None),
            "order_required",
        )
        encoded = canonical(intent)
        key = hashlib.sha256(encoded).hexdigest()
        with self.locked() as db:
            previous = db.execute("SELECT result FROM merges WHERE request=?", (key,)).fetchone()
            if previous:
                _match_order(db, key, order, receipt_public)
                saved = db.execute(
                    "SELECT evidence FROM managed WHERE request=?", (key,)
                ).fetchone()
                expected = (canonical(managed),) if managed is not None else None
                require(saved == expected, "managed_decision_changed")
            if previous and previous[0]:
                return previous[0]
            reply = None
            if not previous:
                sender = self.send
                require(
                    not db.execute("SELECT 1 FROM merges WHERE result IS NULL").fetchone(),
                    "unresolved_previous_merge",
                )
                # A crash or failed refusal transaction can strand an order before
                # dispatch. It fences new writes but cannot certify a past squash.
                require(
                    not db.execute(
                        "SELECT 1 FROM owner_orders LEFT JOIN merges USING(request) "
                        "WHERE merges.request IS NULL"
                    ).fetchone(),
                    "incomplete_order_checks",
                )
                fingerprint = None
                if order is not None:
                    fingerprint = _claim_order(db, key, encoded, order, receipt_public)
                with _order_checks(db, key, encoded, fingerprint, early=True):
                    if open_sender is not None:
                        sender = open_sender()
                    self._check_candidate(intent, encoded, authorize, final_sources, before_send)
                with db:
                    db.execute("INSERT INTO merges VALUES(?,?,NULL,unixepoch())", (key, encoded))
                    if managed is not None:
                        db.execute(
                            "INSERT INTO managed VALUES(?,?,?,?)",
                            (key, self.boundary.repository, intent["number"], canonical(managed)),
                        )
                # Commit can outlive a managed checkpoint or its freshness window.
                # Revalidate under the writer lock. Never retire an ambiguous PUT.
                if managed is not None:
                    try:
                        require(before_send() is True, "final_recheck_failed")
                    except Exception:
                        _record_unsent(
                            db, key, encoded, "managed_recheck_failed", None, canonical(managed)
                        )
                        raise
                if order is not None:
                    with _order_checks(db, key, encoded, fingerprint):
                        require(confirm_reservation() is True, "reservation_refused")
                with suppress(OSError, http.client.HTTPException):
                    reply = sender(intent["number"], intent["head"])
            sha = self.boundary.confirm(self.get, intent, reply)
            with db:
                db.execute("UPDATE merges SET result=? WHERE request=?", (sha, key))
            return sha
