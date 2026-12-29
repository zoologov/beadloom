"""Verify the frozen publication, dispatch the outbox and finish through separate principals."""

from __future__ import annotations

import base64
import subprocess
import tempfile
from dataclasses import asdict
from pathlib import Path

from cryptography.fernet import Fernet
from psycopg.types.json import Jsonb

from beadloom.application.gate_workflow import workflow_step
from beadloom.application.work.protection import HostBinding
from beadloom.application.work.publication import external_gate
from beadloom.application.work.target import GitHubTarget
from beadloom.application.work.verifier import CheckPolicy, GitHubVerifier

from .common import active, audit, demand, forge, timestamp, transaction
from .protocol import CHECK, PR, RUN, attestation, digest, encode, verify_ticket


def read_publication(db, cfg, directory, generation):
    rows = db.execute(
        "SELECT kind, digest FROM objects WHERE generation=%s", (generation,)
    ).fetchall()
    demand(len(rows) == 2, "evidence_missing")
    for row in rows:
        key = row["digest"]
        content = Fernet(cfg["encryption"].encode()).decrypt((Path("/objects") / key).read_bytes())
        demand(digest(content) == key, "corrupt_evidence")
        (directory / (row["kind"] + ".json")).write_bytes(content)


def evaluate(db, cfg, generation, *, final=False):
    with tempfile.TemporaryDirectory() as work:
        root = Path(work) / "candidate"
        vault = Path(work) / "vault"
        vault.mkdir(mode=0o700)
        read_publication(db, cfg, vault, generation)
        bundle = Path(work) / "input.bundle"
        bundle.write_bytes(base64.b64decode(forge(cfg, "/bundle")["bundle"], validate=True))
        subprocess.run(  # noqa: S603 - fixed Git plumbing in the synthetic repository
            [
                "/usr/bin/git",
                "-c",
                "core.hooksPath=/dev/null",
                "clone",
                "-q",
                str(bundle),
                str(root),
            ],
            check=True,
            capture_output=True,
            timeout=10,
        )
        binding = HostBinding(**cfg["binding"], root=root, workspace=Path(work) / "isolated")
        policy = CheckPolicy(
            **{
                **cfg["policy"],
                "actions": tuple(cfg["policy"]["actions"]),
                "definitions": tuple(tuple(d) for d in cfg["policy"]["definitions"]),
            }
        )
        target = GitHubTarget(
            project="shop",
            repo="team/shop",
            repository_id=42,
            get=lambda endpoint: forge(cfg, "/" + endpoint),
        )
        source = external_gate(root, vault)
        app = GitHubVerifier(target=target, binding=binding, policy=policy, number=PR, gate=source)
        demand(workflow_step(root, source).passed, "workflow_refused")
        if final:
            result = app.complete(run_id=RUN)
            demand(len(result.checks) == 9, "incomplete_results")
            return result
        return app.verify()


def issue(cfg):
    with transaction(cfg) as db:
        state = active(db)
        gen = state["generation"]
        if not state["active"] or not db.execute("SELECT 1 FROM deliveries LIMIT 1").fetchone():
            return
        if db.execute("SELECT 1 FROM decisions WHERE generation=%s", (gen,)).fetchone():
            return
        payload = evaluate(db, cfg, gen)
        state["receipt"] = payload["external_id"]
        ticket = attestation(cfg["private"], cfg["scope"], state, now=timestamp())
        db.execute(
            "INSERT INTO decisions(generation,receipt,ticket,payload) VALUES (%s,%s,%s,%s)",
            (gen, state["receipt"], Jsonb(ticket), Jsonb(payload)),
        )
        audit(db, "verified", gen)


def matches(row, cfg, receipt):
    return (
        row
        and row.get("external_id") == receipt
        and row.get("app", {}).get("id") == cfg["scope"]["app"]
        and row.get("head_sha") == cfg["scope"]["head"]
        and row.get("name") == CHECK
        and row.get("status") == "completed"
        and row.get("conclusion") == "success"
    )


def publish(cfg):
    with transaction(cfg) as db:
        state = active(db)
        gen = state["generation"]
        decision = db.execute("SELECT * FROM decisions WHERE generation=%s", (gen,)).fetchone()
        if not decision:
            return
        receipt = decision["receipt"]
        sent = db.execute("SELECT 1 FROM sent WHERE generation=%s", (gen,)).fetchone()
        if sent and state["active"]:
            return
        seen = forge(cfg, "/snapshot")["app"]
        if not state["active"]:
            if matches(seen, cfg, receipt):
                forge(cfg, "/check", {"result": dict(decision["payload"], conclusion="failure")})
                audit(db, "withdrawn", gen)
            return
        state["receipt"] = receipt
        verify_ticket(cfg["public"], cfg["scope"], state, decision["ticket"], now=timestamp())
        if not matches(seen, cfg, receipt):
            forge(
                cfg,
                "/check",
                {"result": decision["payload"], "state": state, "ticket": decision["ticket"]},
            )
        else:
            audit(db, "reconciled", gen)
        confirmed = forge(cfg, "/snapshot")["app"]
        demand(matches(confirmed, cfg, receipt), "readback_failed")
        db.execute("INSERT INTO sent VALUES (%s,%s,%s,now())", (gen, confirmed["id"], receipt))
        audit(db, "published", gen)


def decide(cfg, ticket_override=None):
    """The public Gate and the merge identity consult the current generation separately."""
    with transaction(cfg) as db:
        state = active(db)
        gen = state["generation"]
        demand(state["active"], "inactive")
        decision = db.execute(
            "SELECT d.receipt,d.ticket FROM decisions d JOIN sent s USING(generation,receipt) "
            "WHERE generation=%s",
            (gen,),
        ).fetchone()
        demand(decision, "unpublished")
        state["receipt"] = decision["receipt"]
        ticket = decision["ticket"] if ticket_override is None else ticket_override
        if cfg["role"] == "gate":
            verify_ticket(cfg["public"], cfg["scope"], state, ticket, now=timestamp())
            return forge(cfg, "/gate", {"state": state, "ticket": ticket})
        previous = db.execute("SELECT * FROM merges WHERE generation=%s", (gen,)).fetchone()
        snapshot = forge(cfg, "/snapshot")
        demand(matches(snapshot["app"], cfg, decision["receipt"]), "missing_app_result")
        demand(snapshot["gate_generation"] == gen, "gate_pending")
        head = cfg["scope"]["head"]
        if previous or snapshot["main"] == head:
            proof = snapshot["proof"]
            demand(
                proof
                and proof["receipt"] == state["receipt"]
                and proof["generation"] == gen
                and proof["result"]["candidate"] == "git:" + head
                and snapshot["main"] == head,
                "merge_proof_missing",
            )
            if previous:
                demand(
                    previous["commit_sha"] == head and previous["receipt"] == proof["receipt"],
                    "wrong_prior",
                )
                return {"merged": head, "duplicate": True}
            audit(db, "merge_reconciled", gen)
        else:
            verify_ticket(cfg["public"], cfg["scope"], state, ticket, now=timestamp())
            result = evaluate(db, cfg, gen, final=True)
            verify_ticket(cfg["public"], cfg["scope"], state, ticket, now=timestamp())
            proof = {**state, "result": asdict(result)}
            signed_scope = {**cfg["scope"], "operation": "merge", "proof": digest(encode(proof))}
            permit = attestation(cfg["merge_private"], signed_scope, state, now=timestamp())
            merged = forge(cfg, "/merge", {"proof": proof, "permit": permit})["merged"]
            demand(merged == head and forge(cfg, "/snapshot")["proof"] == proof, "merge_failed")
        db.execute("INSERT INTO merges VALUES (%s,%s,%s)", (gen, state["receipt"], head))
        audit(db, "merged", gen)
        return {"merged": head, "checks": len(proof["result"]["checks"])}
