"""Verify the owner-approved pre-migration workflow using GitHub data only."""
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import json
import logging
import re
import time
from contextlib import closing
from pathlib import Path

from . import config_transition as config
from . import handoff
from . import primary as policy
from .config_transition import verify_definition
from .events import PRIMARY, require
from .github import PREFIX, confirmed, grant, unique_run
from .ledger import Ledger, canonical
from .server import call
from .worker import PROBLEMS, Repository


def transition(cfg):
    """A missing operator switch or managed enrolment disables legacy approvals."""
    path = Path(cfg["mode_file"])
    require(
        not path.is_symlink() and path.read_bytes() == b"owner-review-v1\n",
        "trusted_journal_required",
    )


def remember(ledger, number, head=None, base=None, *, clear=False):
    """Write intent before success so a crash cannot lose a future withdrawal."""
    with closing(ledger.connect()) as db, db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS granted (pr INTEGER PRIMARY KEY, head TEXT, base TEXT)"
        )
        if clear:
            db.execute("DELETE FROM granted WHERE pr=?", (number,))
        elif head:
            db.execute("INSERT OR REPLACE INTO granted VALUES (?,?,?)", (number, head, base))
        return db.execute("SELECT head,base FROM granted WHERE pr=?", (number,)).fetchone()


def withdraw(remote, ledger, cfg, number, keep=None):
    row = remember(ledger, number)
    if not row:
        return
    head, base = row
    receipt = policy.digest([policy.POLICY, number, head, base, "refused"])
    if tuple(row) == keep:
        # A newer serial is only an intent. Reconcile a lost withdrawal before
        # requesting another success, even on the same base and head.
        with closing(ledger.connect()) as db:
            if not db.execute(
                "SELECT 1 FROM decisions WHERE pr=? AND fingerprint=?", (number, receipt)
            ).fetchone():
                return
    state = dict(number=number, head=head, base=base, version=decision_id(ledger, number, receipt))
    body = dict(
        name=policy.CHECK,
        head_sha=head,
        status="completed",
        conclusion="failure",
        external_id=receipt,
    )
    reply = remote.put(grant(state, body, cfg["signing"], now=int(time.time())))
    require(
        reply["external_id"] == receipt and reply["conclusion"] == "failure",
        "withdrawal_unconfirmed",
    )
    _record_failure(ledger, number, state["version"], body, reply["run"])
    ledger.log(number, "withdrawn", str(reply["run"]))
    remember(ledger, number, clear=True)


def decision_id(ledger, number, fingerprint):
    """Monotonic publisher sequence includes automatic refusals before enrolment."""
    with closing(ledger.connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "CREATE TABLE IF NOT EXISTS decisions (pr INTEGER PRIMARY KEY, "
            "serial INTEGER NOT NULL, fingerprint TEXT NOT NULL)"
        )
        previous = db.execute(
            "SELECT serial,fingerprint FROM decisions WHERE pr=?", (number,)
        ).fetchone()
        if previous and previous[1] == fingerprint:
            return previous[0]
        serial = previous[0] + 1 if previous else 1
        db.execute(
            "INSERT OR REPLACE INTO decisions VALUES (?,?,?)", (number, serial, fingerprint)
        )
        return serial


class _DisputedApprovalError(ValueError):
    """The approved generation must not be used to repair a contradictory result."""


def _check_table(db):
    db.execute(
        "CREATE TABLE IF NOT EXISTS verified_checks (pr INTEGER, generation INTEGER, "
        "serial INTEGER, head TEXT, run INTEGER, receipt TEXT, disputed INTEGER DEFAULT 0, "
        "conclusion TEXT NOT NULL DEFAULT 'success', PRIMARY KEY(pr,generation))"
    )
    if not any(row[1] == "conclusion" for row in db.execute("PRAGMA table_info(verified_checks)")):
        db.execute(
            "ALTER TABLE verified_checks ADD COLUMN conclusion TEXT NOT NULL DEFAULT 'success'"
        )


def _record_failure(ledger, number, serial, body, run):
    """Only an authenticated publisher confirmation may replace a success witness."""
    require(type(run) is int and run > 0, "withdrawal_unconfirmed")
    with closing(ledger.connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        _check_table(db)
        db.execute(
            "UPDATE verified_checks SET serial=?,receipt=?,conclusion='failure' "
            "WHERE pr=? AND head=? AND run=? AND disputed=0 AND serial<=? "
            "AND generation=(SELECT MAX(generation) FROM verified_checks WHERE pr=? AND head=?)",
            (
                serial,
                body["external_id"],
                number,
                body["head_sha"],
                run,
                serial,
                number,
                body["head_sha"],
            ),
        )


def _witness(ledger, number, generation, *, accepted=None):
    """Retain disputes across withdrawals and restarts, separately from publication serials."""
    with closing(ledger.connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        _check_table(db)
        current = db.execute(
            "SELECT disputed,serial,head,run,receipt,conclusion FROM verified_checks "
            "WHERE pr=? AND generation=?",
            (number, generation),
        ).fetchone()
        require(not current or not current[0], "owner_approval_disputed")
        if accepted is not None:
            db.execute(
                "INSERT OR REPLACE INTO verified_checks(pr,generation,serial,head,run,receipt) "
                "VALUES(?,?,?,?,?,?)",
                (number, generation, *accepted),
            )
            return (number, generation, *accepted, "success")
        if current:
            return (number, generation, *current[1:])
    return None


def _observe(ledger, witness, rows):
    if witness is None:
        return
    number, generation, serial, head, run, receipt, conclusion = witness
    if not policy.contradicts(rows, head, run, receipt, conclusion):
        return
    with closing(ledger.connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        blocked = db.execute(
            "UPDATE verified_checks SET disputed=1 WHERE pr=? AND generation=? AND serial=?",
            (number, generation, serial),
        )
        require(blocked.rowcount == 1, "witness_changed")
        db.execute(
            "INSERT INTO audit(pr,at,event,details) VALUES (?,unixepoch(),?,?)",
            (
                number,
                "disputed",
                canonical(dict(generation=generation, serial=serial, run=run)).decode(),
            ),
        )
    # The original write is different from the one requested. A changed
    # withdrawal, in contrast, contests an already closed publication.
    raise _DisputedApprovalError(
        "different_write_grant" if conclusion == "success" else "owner_approval_disputed"
    )


def current(get, number):
    pr = get(f"/pulls/{number}")
    require(pr["number"] == number and pr["base"]["repo"]["id"] == policy.RID, "pr_identity")
    if pr["state"] != "open" or pr["merged"] or pr["base"]["ref"] != "main":
        return None
    for ref in (pr["base"], pr["head"]):
        require(
            ref["repo"]["full_name"] == policy.REPO and ref["repo"]["id"] == policy.RID,
            "foreign_repository",
        )
        require(re.fullmatch(r"[a-f0-9]{40}", ref["sha"]), "invalid_sha")
    return pr


def facts(get, pr):
    """Reconstruct PR scope from GitHub rather than trusting an approval's file list."""
    n, head, base = pr["number"], pr["head"]["sha"], pr["base"]["sha"]
    associated = get(f"/commits/{head}/pulls?per_page=100")
    require(len(associated) == 1 and associated[0]["number"] == n, "ambiguous_pr")
    require(get("/git/ref/heads/main")["object"]["sha"] == base, "base_moved")
    count = pr["changed_files"]
    require(type(count) is int and 0 < count <= 3000, "unsupported_file_count")
    files = []
    for index in range((count + 99) // 100):
        rows = get(f"/pulls/{n}/files?per_page=100&page={index + 1}")
        require(len(rows) == min(100, count - index * 100), "incomplete_files")
        files.extend(rows)
    require(len({x["filename"] for x in files}) == len(files), "duplicate_files")
    paths = sorted(
        [
            [x["filename"], x["status"], x["sha"]]
            + ([x["previous_filename"]] if x["status"] == "renamed" else [])
            for x in files
        ]
    )
    require(
        all(x[1] in ("added", "modified", "removed", "renamed") for x in paths),
        "unsupported_change",
    )
    merge = pr["merge_commit_sha"]
    require(isinstance(merge, str) and re.fullmatch(r"[a-f0-9]{40}", merge), "merge_unavailable")
    candidate = get(f"/git/commits/{head}")
    combined = get(f"/git/commits/{merge}")
    require(
        candidate["sha"] == head
        and combined["sha"] == merge
        and [p["sha"] for p in combined["parents"]] == [base, head]
        and candidate["tree"]["sha"] == combined["tree"]["sha"],
        "merge_tree_changed",
    )
    runs = policy.page(
        get(
            f"/actions/workflows/{policy.WORKFLOW}/runs?event=pull_request&head_sha={head}&per_page=100"
        ),
        "workflow_runs",
    )
    require(len(runs) == 1 and runs[0]["head_branch"] == pr["head"]["ref"], "ambiguous_run")
    run = runs[0]
    return dict(
        number=n,
        head=head,
        base=base,
        branch=pr["head"]["ref"],
        files=paths,
        tree=candidate["tree"]["sha"],
        merge_tree=combined["tree"]["sha"],
        run=run["id"],
        attempt=run["run_attempt"],
    )


def check_boundary(get, cfg):
    if "boundary" not in cfg:
        require(get("/rules/branches/main") == [], "additional_rules")
        return
    from .integration import Boundary

    pinned = cfg["boundary"]
    b = Boundary(
        policy.REPO, policy.RID, "main", pinned["id"], cfg["merger"], cfg["bot"], policy.APP
    )
    b.verify(get, pinned, observer=True)


def evaluate(get, pr, decision, cfg):
    """Never use the owner's transition approval for a converted project."""
    start = time.monotonic()
    n = pr["number"]
    rules = get("/branches/main/protection")
    count = policy.protection(rules)
    require(count == 9, "missing_ninth")
    check_boundary(get, cfg)
    observed = facts(get, pr)
    profile = cfg.get("policy", policy.POLICY)
    policy.authorize(
        decision,
        observed,
        cfg["authority"],
        cfg["reviewers"],
        now=int(time.time()),
        policy=profile,
    )
    head, base = observed["head"], observed["base"]
    config.live(cfg, profile, decision, now=int(time.time()))
    if profile == policy.POLICY:
        for ref in (base, head):
            for path, digest in policy.DEFINITIONS.items():
                verify_definition(get(f"/contents/{path}?ref={ref}"), path, digest)
    else:
        require("boundary" in cfg, "exclusive_writer_required")
        config.verify_pair(get, profile, observed)
    run_id = observed["run"]
    attempt = observed["attempt"]

    def sample():
        run = get(f"/actions/runs/{run_id}")
        require(
            run["id"] == run_id
            and run["run_attempt"] == attempt
            and run["head_branch"] == observed["branch"],
            "attempt_changed",
        )
        jobs = get(f"/actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100")
        checks = get(f"/commits/{head}/check-runs?filter=latest&per_page=100")
        return policy.results(n, head, base, run, jobs, checks)

    jobs = sample()
    again = current(get, n)
    require(again and facts(get, again) == observed and sample() == jobs, "candidate_changed")
    require(
        get("/branches/main/protection") == rules and time.monotonic() - start < 30,
        "unstable_policy",
    )
    require(decision["issued"] <= int(time.time()) < decision["expires"], "stale_approval")
    config.live(cfg, profile, observed, now=int(time.time()))
    inputs = [profile, decision, jobs]
    if profile != policy.POLICY:
        inputs.append(cfg["config_sha256"])
    return policy.digest(inputs), jobs, observed, rules, start


def final_sample(
    get, number, expected, identities, expected_rules, start, body, cfg, *, workflow_check_id=None
):
    check_boundary(get, cfg)
    pr = current(get, number)
    require(pr and facts(get, pr) == expected, "candidate_changed")
    profile = cfg.get("policy", policy.POLICY)
    require(policy.protection(expected_rules) == 9, "missing_ninth")
    if profile != policy.POLICY:
        config.verify_pair(get, profile, expected)
    run_id = expected["run"]
    attempt = expected["attempt"]
    run = get(f"/actions/runs/{run_id}")
    require(
        run["id"] == run_id
        and run["run_attempt"] == attempt
        and run["head_branch"] == expected["branch"],
        "attempt_changed",
    )
    jobs = get(f"/actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100")
    checks = get(f"/commits/{expected['head']}/check-runs?filter=latest&per_page=100")
    require(
        policy.results(number, expected["head"], expected["base"], run, jobs, checks) == identities
        and get("/branches/main/protection") == expected_rules
        and time.monotonic() - start < 30,
        "unstable_final_verification",
    )
    if body is not None:
        row = unique_run(checks["check_runs"])
        policy.check_identity(workflow_check_id, identities)
        require(confirmed(row, body) and row["id"] == workflow_check_id, "unverified_workflow")
    policy.final_attempt(get, expected, jobs, checks, identities)
    config.live(cfg, profile, expected, now=int(time.time()))
    require(time.monotonic() - start < 30, "stale_results")


def load(ledger, cfg, number, *, raw=None):
    path = Path(cfg["inbox"]) / f"{number}.sealed"
    require(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= 5 * 1024 * 1024,
        "missing_approval",
    )
    now = int(time.time())
    ledger.accept(
        json.loads(path.read_bytes() if raw is None else raw), now=now, expected_number=number
    )
    data = ledger.latest(number)
    require(
        data and data["number"] == number and data["active"] and data["expires"] > now, "withdrawn"
    )
    return data


def inspect_pr(remote, ledger, cfg, number):
    try:
        result = _inspect(remote, ledger, cfg, number)
        if result[0] != "accepted":
            handoff.retire(cfg, number)
        return result
    except PROBLEMS:
        handoff.retire(cfg, number)
        withdraw(remote, ledger, cfg, number)
        raise


def _inspect(remote, ledger, cfg, number):
    witness = None

    def get(suffix):
        result = remote.get(PREFIX + suffix)
        if witness and "/check-runs?" in suffix:
            _observe(ledger, witness, policy.page(result, "check_runs"))
        return result

    pr = current(get, number)
    if pr is None:
        withdraw(remote, ledger, cfg, number)
        return "closed", 86400
    head, base = pr["head"]["sha"], pr["base"]["sha"]
    withdraw(remote, ledger, cfg, number, keep=(head, base))
    expires = int(time.time()) + 30
    try:
        transition(cfg)
        decision = load(ledger, cfg, number)
        witness = _witness(ledger, number, decision["version"])
        receipt, identities, expected, rules, start = evaluate(get, pr, decision, cfg)
        transition(cfg)
        require(load(ledger, cfg, number) == decision, "approval_changed")
        expires = decision["expires"]
        outcome = "success"
    except _DisputedApprovalError:
        raise
    except PROBLEMS as exc:
        reason = (
            str(exc)
            if type(exc) is ValueError and re.fullmatch("[a-z_]{1,48}", str(exc))
            else type(exc).__name__
        )
        ledger.log(number, "refused", reason)
        receipt = policy.digest([policy.POLICY, number, head, base, "refused"])
        outcome = "failure"
    body = dict(
        name=policy.CHECK,
        head_sha=head,
        status="completed",
        conclusion=outcome,
        external_id=receipt,
    )
    serial = decision_id(ledger, number, receipt)
    state = dict(number=number, head=head, base=base, version=serial, expires=expires)
    rows = remote.check_runs(head)
    _observe(ledger, witness, rows)
    prior = unique_run(rows)
    if outcome == "success":
        remember(ledger, number, head, base)
        policy.latest(head, dict(check_runs=rows, total_count=len(rows)), identities)
        state["jobs"] = identities
        require(time.monotonic() - start < 30, "stale_results")
    existing = confirmed(prior, body)
    if outcome == "success" or not existing or remember(ledger, number):
        if outcome == "success":
            transition(cfg)
            require(int(time.time()) < expires, "stale_approval")
            state["observed_run"] = prior["id"] if prior is not None else None
            if prior is not None:
                policy.check_identity(state["observed_run"], identities)
            if existing:
                # A green GitHub row does not attest to the current publisher policy.
                state["confirm_run"] = prior["id"]
            if decision.get("policy", policy.POLICY) != policy.POLICY:
                final_sample(get, number, expected, identities, rules, start, None, cfg)
            raw = (Path(cfg["inbox"]) / f"{number}.sealed").read_bytes()
            require(load(ledger, cfg, number, raw=raw) == decision, "approval_changed")
            state["approval"] = hashlib.sha256(raw).hexdigest()
            state["approval_generation"] = decision["version"]
            state["policy"] = decision.get("policy", policy.POLICY)
            if state["policy"] != policy.POLICY:
                state["config_sha256"] = cfg["config_sha256"]
            config.live(
                cfg, state["policy"], expected, now=int(time.time()), evidence=state["approval"]
            )
        packet = grant(state, body, cfg["signing"], now=int(time.time()))
        request = packet["request"]
        require(request["issued"] <= int(time.time()) < request["expires"], "grant_expired")
        reply = remote.put(packet)
        require(
            reply["external_id"] == receipt
            and reply["conclusion"] == outcome
            and (
                outcome != "success"
                or state["observed_run"] is None
                or reply["run"] == state["observed_run"]
            ),
            "publication_mismatch",
        )
        if outcome == "failure":
            _record_failure(ledger, number, serial, body, reply["run"])
        ledger.log(number, "reconfirmed" if existing else "published", canonical(reply).decode())
    if outcome == "success":
        transition(cfg)
        require(int(time.time()) < expires, "stale_approval")
        check_id = reply["run"]
        policy.check_identity(check_id, identities)
        witness = _witness(
            ledger, number, decision["version"], accepted=(serial, head, check_id, receipt)
        )
        final_sample(
            get, number, expected, identities, rules, start, body, cfg, workflow_check_id=check_id
        )
        transition(cfg)
        raw = (Path(cfg["inbox"]) / f"{number}.sealed").read_bytes()
        require(
            load(ledger, cfg, number, raw=raw) == decision and int(time.time()) < expires,
            "stale_approval",
        )
        handoff.publish(
            cfg,
            expected,
            decision,
            identities,
            receipt,
            raw,
            workflow_check_id=check_id,
            publication_serial=serial,
            now=packet["request"]["issued"],
            clock=time.time,
        )
        require(
            request["issued"]
            <= int(time.time())
            < min(request["issued"] + handoff.LIFETIME, expires),
            "handoff_expired",
        )
        ledger.log(
            number,
            "accepted",
            canonical(
                dict(
                    head=head,
                    base=base,
                    receipt=receipt,
                    generation=decision["version"],
                    workflow_check_id=check_id,
                    publication_serial=serial,
                    run=decision["run"],
                    attempt=decision["attempt"],
                )
            ).decode(),
        )
        return "accepted", max(0, min(90, expires - int(time.time())))
    remember(ledger, number, clear=True)
    return "refused", 45


def run(home, cfg):
    require(
        PRIMARY and cfg["policy"] in (policy.POLICY, config.TRANSITION, config.PROMOTED),
        "profile_mismatch",
    )
    ledger = Ledger(home, cfg["key"], cfg["authority"])
    remote = Repository(cfg)
    sync = 0.0
    while True:
        try:
            for event in call("receiver", "/pending", cfg["queue"]):
                ledger.schedule(event["pr"])
                ledger.log(event["pr"], "webhook", event["id"])
                call("receiver", "/ack", cfg["queue"], {"id": event["id"]})
        except PROBLEMS as exc:
            logging.warning("Receiver unavailable (%s)", type(exc).__name__)
        if time.monotonic() >= sync:
            try:
                # Discover a PR opened while the receiver was being deployed.
                rows = remote.get(PREFIX + "/pulls?state=open&base=main&per_page=100")
                for pr in rows:
                    ledger.schedule(pr["number"])
                sync = time.monotonic() + 300
            except PROBLEMS as exc:
                sync = time.monotonic() + 45
                logging.warning("Reconciliation delayed (%s)", type(exc).__name__)
        number = ledger.next_pr()
        if number:
            try:
                state, delay = inspect_pr(remote, ledger, cfg, number)
            except PROBLEMS as exc:
                ledger.log(number, "blocked", type(exc).__name__)
                state, delay = "blocked", 25
            ledger.reschedule(number, state, delay)
        time.sleep(3)
