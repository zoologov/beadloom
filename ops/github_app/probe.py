"""In-network assertions. This test client has no GitHub credentials or database write grants."""

from __future__ import annotations

import logging
import sys
import time

from .common import demand, forge, request, settings, transaction
from .protocol import encode, sign, webhook

logging.basicConfig(level=logging.INFO, format="%(message)s")
LOG = logging.getLogger(__name__)
CFG = settings()
SCOPE = CFG["scope"]


def expect(service, path, data, code=200, *, credential_name="request", headers=None):
    status, result = request(
        service,
        path,
        data=data,
        token=CFG[credential_name] if credential_name else None,
        headers=headers,
        timeout=40,
    )
    demand(status == code, f"{service}{path} expected {code}, got {status}")
    return result


def event(name="delivery-1", code=200):
    raw, headers = webhook(CFG["hook"], SCOPE["head"], name)
    return expect("receiver", "/hook", raw, code, credential_name=None, headers=headers)


def doc(gen, kind, code=200, credential_name=None):
    return expect(
        "evidence",
        "/" + kind,
        {"generation": gen, "data": CFG["documents"][str(gen)][kind]},
        code,
        credential_name=credential_name or ("writer" if kind == "certificate" else "review"),
    )


def counts():
    with transaction(CFG, lock=False) as db:
        return db.execute("""
        SELECT (SELECT count(*) FROM deliveries) events,
               (SELECT count(generation) FROM decisions) decisions,
               (SELECT count(*) FROM sent) sent,
               (SELECT count(*) FROM merges) merges,
               (SELECT count(*) FROM audit WHERE event='reconciled') recovered
        """).fetchone()


def wait_until(check):
    end = time.monotonic() + 45
    while time.monotonic() < end:
        if check():
            return
        time.sleep(0.35)
    raise RuntimeError(f"timeout {counts()}")


def mode(name):
    forge(CFG, "/control", {"mode": name})


def snapshot():
    return forge(CFG, "/snapshot")


def initial():
    raw, headers = webhook(CFG["hook"], SCOPE["head"], "delivery-1")
    expect("receiver", "/hook", raw + b" ", 409, credential_name=None, headers=headers)
    other = raw.replace(b'"id":314', b'"id":999')
    headers["X-Hub-Signature-256"] = sign(CFG["hook"], other)
    expect("receiver", "/hook", other, 409, credential_name=None, headers=headers)
    demand(counts()["events"] == 0, "bad_event_queued")
    demand(event()["queued"] and not event()["queued"], "not_idempotent")
    headers["X-Hub-Signature-256"] = sign(CFG["hook"], raw + b" ")
    expect("receiver", "/hook", raw + b" ", 409, credential_name=None, headers=headers)
    expect("forge", "/check", {"unauthorised": True}, 403, credential_name="forge")
    doc(1, "current", 403, "writer")
    expect(
        "evidence",
        "/current",
        {"generation": 1, "data": {"witnesses": []}},
        409,
        credential_name="review",
    )
    expect(
        "evidence", "/certificate", {"generation": 1, "data": {}}, 409, credential_name="writer"
    )
    with transaction(CFG, lock=False) as db:
        for actor, table, permission in (
            ("receiver", "decisions", "INSERT"),
            ("publisher", "objects", "SELECT"),
            ("verifier", "sent", "INSERT"),
            ("gate", "registry", "UPDATE"),
            ("probe", "merges", "INSERT"),
        ):
            denied = db.execute(
                "SELECT has_table_privilege(%s,%s,%s) allowed", (actor, table, permission)
            ).fetchone()
            demand(denied["allowed"] is False, "excessive_grant")
    doc(1, "certificate")
    expect("integration", "/decide", {}, 409)
    demand(snapshot()["posts"] == 0, "early_post")
    doc(1, "current")
    doc(1, "current")
    demand(counts()["decisions"] == 0 and counts()["events"] == 1, "unexpected_work")
    LOG.info(
        "PASS signed delivery, duplicates, replay conflict, scoped grants, independent inputs"
    )


def unavailable():
    event("db-offline", 503)
    expect("integration", "/decide", {}, 503)
    demand(snapshot()["main"] == SCOPE["base"], "merged_during_outage")
    LOG.info("PASS database unavailable, no acknowledgement and no merge")


def queued():
    demand(not event()["queued"], "forgot_delivery")
    demand(event("db-offline")["queued"], "redelivery_missing")
    wait_until(lambda: counts()["decisions"] == 1)
    demand(snapshot()["posts"] == 0, "publisher_was_not_down")
    expect("gate", "/decide", {}, 409)
    mode("drop")
    LOG.info("PASS restart recovered the inbox and durable encrypted evidence, publisher paused")


def published():
    wait_until(lambda: counts()["sent"] == 1)
    remote = snapshot()
    demand(remote["posts"] == remote["lost"] == counts()["recovered"] == 1, "double_post")
    expect("integration", "/decide", {}, 409)
    expect("gate", "/decide", {"ticket": {"claims": {}, "signature": "00"}}, 409)
    expect("gate", "/decide", {})
    demand(snapshot()["gate_generation"] == 1, "gate_failed")
    LOG.info("PASS lost reply reconciled with exactly one POST, forged Gate ticket rejected")


def revoked():
    expect("evidence", "/revoke", {"generation": 1}, credential_name="review")
    demand(snapshot()["app"]["conclusion"] == "success", "expected_old_green")
    expect("gate", "/decide", {}, 409)
    expect("integration", "/decide", {}, 409)
    doc(1, "current", 409)
    demand(snapshot()["main"] == SCOPE["base"], "revoked_merge")
    LOG.info("PASS same-SHA revocation denied despite stale visible success")


def renewed():
    wait_until(lambda: snapshot()["app"]["conclusion"] == "failure")
    doc(2, "current")
    doc(2, "certificate")
    wait_until(lambda: counts()["sent"] == 2)
    with transaction(CFG, lock=False) as db:
        ticket = db.execute("SELECT ticket FROM decisions WHERE generation=1").fetchone()["ticket"]
    expect("gate", "/decide", {"ticket": ticket}, 409)
    expect("gate", "/decide", {})
    demand(snapshot()["posts"] == 3, "wrong_publication_count")
    for incident in ("issuer", "base", "skipped", "association", "move"):
        mode(incident)
        before = snapshot()["attempts"]
        expect("integration", "/decide", {}, 409)
        after = snapshot()
        demand(after["main"] == SCOPE["base"], "wrong_merge")
        demand(after["attempts"] == before + int(incident == "move"), "wrong_refusal_layer")
        mode("restore" if incident == "move" else "")
    LOG.info(
        "PASS stale ticket, issuer, base drift, skipped job, missing PR link and Git head race"
    )


def corrupt():
    before = snapshot()
    expect("integration", "/decide", {}, 409)
    demand(snapshot() == before and counts()["merges"] == 0, "corrupt_archive_accepted")
    LOG.info("PASS damaged evidence blocked integration without a merge request")


def disconnected():
    expect("integration", "/decide", {}, 503)
    demand(counts()["merges"] == 0, "merged_without_forge")
    LOG.info("PASS unavailable forge withheld integration")


def finish():
    mode("unrecorded")
    expect("integration", "/decide", {}, 409)
    demand(counts()["merges"] == 0, "unrecorded_merge")
    mode("reset")
    mode("lose-merge")
    expect("integration", "/decide", {}, 503)
    lost = snapshot()
    demand(
        lost["main"] == SCOPE["head"] and lost["proof"] and counts()["merges"] == 0,
        "missing_commit",
    )
    result = expect("integration", "/decide", {})
    demand(snapshot()["attempts"] == lost["attempts"], "duplicate_merge_attempt")
    demand(result.get("checks") == 9 and result["merged"] == SCOPE["head"], "wrong_head")
    LOG.info("PASS fresh nine-check decision and atomic merge on real Git refs")


def replay():
    initial = snapshot()
    demand(
        initial["main"] == SCOPE["head"]
        and initial["proof"]
        and initial["proof"]["generation"] == 2,
        "lost_git_state",
    )
    prior = expect("integration", "/decide", {})
    demand(prior.get("duplicate") and prior["merged"] == SCOPE["head"], "not_restored")
    mode("reset")
    expect("integration", "/decide", {}, 409)
    mode("unrecorded")
    mode("")
    result = expect("integration", "/decide", {})
    demand(result.get("duplicate") and result["merged"] == SCOPE["head"], "lost_completion")
    demand(not event()["queued"], "lost_inbox")
    demand(
        counts() == dict(events=2, decisions=2, sent=2, merges=1, recovered=1), "incorrect_state"
    )
    remote = snapshot()
    demand(remote["main"] == SCOPE["head"] and remote["posts"] == 3, "incorrect_forge")
    LOG.info("PASS full recreation retained exactly one merge %s", encode(counts()).decode())


def proof():
    sys.stdout.buffer.write(encode(snapshot()["proof"]))


if __name__ == "__main__":
    {
        f.__name__: f
        for f in (
            initial,
            unavailable,
            queued,
            published,
            revoked,
            renewed,
            corrupt,
            disconnected,
            finish,
            replay,
            proof,
        )
    }[sys.argv[1]]()
