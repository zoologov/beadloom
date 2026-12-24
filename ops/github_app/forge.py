"""A single synthetic GitHub repository. Record the merge in real, private Git refs."""

from __future__ import annotations

import base64
import hmac
import json
import os
import subprocess
from pathlib import Path

from .common import PRIVATE, active, demand, timestamp, transaction
from .protocol import CHECK, digest, encode, verify_ticket

ROOT = Path("/state")
REPO = ROOT / "git"
STATE = ROOT / "forge.json"
PREFIX = "/repos/team/shop"


def git(*args, stdin=None):
    return subprocess.run(  # noqa: S603 - fixed Git plumbing in the synthetic repository
        ["/usr/bin/git", "--git-dir", str(REPO), *args],
        check=True,
        input=stdin,
        text=True,
        capture_output=True,
        timeout=10,
    ).stdout.strip()


def save(data):
    temp = STATE.with_suffix(".tmp")
    with temp.open("wb") as file:
        file.write(encode(data))
        file.flush()
        os.fsync(file.fileno())
    Path(temp).replace(STATE)
    directory = os.open(ROOT, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def initialise(cfg):
    if STATE.exists():
        demand(REPO.is_dir(), "lost_git")
        return
    demand(not REPO.exists(), "partial_forge_restore")
    scope = cfg["scope"]
    git("init", "--bare", "-q")
    git("bundle", "unbundle", str(PRIVATE / "repo.bundle"))
    git("update-ref", "refs/heads/main", scope["base"])
    git("update-ref", "refs/heads/change", scope["head"])
    api = json.loads((PRIVATE / "api.json").read_bytes())
    for row in api["runs"] + api["jobs"]:
        if row["name"] == "gate":
            row.update(status="queued", conclusion=None)
    save(
        dict(
            api=api,
            app=None,
            posts=0,
            drop=False,
            incident="",
            lost=0,
            attempts=0,
            gate_generation=0,
        )
    )


def merged_proof(cfg):
    ref = "refs/lab/receipt"
    if not git("for-each-ref", "--format=%(refname)", ref):
        return None
    marker = json.loads(git("cat-file", "blob", ref))
    proof = marker["proof"]
    scope = {**cfg["scope"], "operation": "merge", "proof": digest(encode(proof))}
    verify_ticket(cfg["merge_public"], scope, proof, marker["permit"], now=marker["accepted_at"])
    return proof


def _get(data, path, scope):
    api = data["api"]
    runs = api["runs"] + ([data["app"]] if data["app"] else [])
    head = scope["head"]
    if data["incident"] == "base":
        api["pr"]["base"]["sha"] = "0" * 40
    if data["incident"] == "issuer":
        api["rules"]["required_status_checks"]["checks"][-1]["app_id"] = 15368
    if data["incident"] == "skipped":
        runs[1]["conclusion"] = "skipped"
    if data["incident"] == "association":
        api["run"]["pull_requests"] = []
    routes = {
        "": api["repo"],
        "/branches/main": api["branch"],
        "/branches/main/protection": api["rules"],
        "/pulls/17": api["pr"],
        "/actions/runs/79": api["run"],
        "/actions/runs/79/attempts/1/jobs?per_page=100": dict(
            total_count=len(api["jobs"]), jobs=api["jobs"]
        ),
        f"/commits/{head}/check-runs?filter=latest&per_page=100": dict(
            total_count=len(runs), check_runs=runs
        ),
    }
    return routes[path.removeprefix(PREFIX)]


def dispatch(cfg, path, body, token):
    role = next((k for k, v in cfg["tokens"].items() if hmac.compare_digest(token, v)), None)
    if not role:
        raise PermissionError
    data = json.loads(STATE.read_bytes())
    scope = cfg["scope"]
    if path == "/snapshot" and body is None and role in ("control", "publish", "merge"):
        return dict(
            app=data["app"],
            posts=data["posts"],
            lost=data["lost"],
            main=git("rev-parse", "refs/heads/main"),
            proof=merged_proof(cfg),
            attempts=data["attempts"],
            gate_generation=data["gate_generation"],
        )
    if path == "/control" and role == "control" and body:
        mode = body["mode"]
        demand(
            mode
            in (
                "",
                "drop",
                "issuer",
                "base",
                "skipped",
                "association",
                "move",
                "restore",
                "unrecorded",
                "reset",
                "lose-merge",
            ),
            "invalid_fault",
        )
        if mode in ("move", "restore"):
            git("update-ref", "refs/heads/change", scope["base" if mode == "move" else "head"])
        if mode in ("unrecorded", "reset"):
            git("update-ref", "refs/heads/main", scope["head" if mode == "unrecorded" else "base"])
        data.update(incident=mode if mode not in ("restore", "reset") else "", drop=mode == "drop")
        save(data)
        return {"mode": mode}
    if role in ("read", "merge") and body is None:
        if path == "/bundle":
            return {"bundle": base64.b64encode((PRIVATE / "repo.bundle").read_bytes()).decode()}
        if path.startswith(PREFIX):
            return _get(data, path, scope)
    if path == "/check" and role == "publish" and body:
        result = body["result"]
        demand(result["name"] == CHECK and result["head_sha"] == scope["head"], "wrong_target")
        if result["conclusion"] == "success":
            verify_ticket(cfg["public"], scope, body["state"], body["ticket"], now=timestamp())
            demand(result["external_id"] == body["state"]["receipt"], "wrong_receipt")
        else:
            demand(
                result["conclusion"] == "failure"
                and data["app"]
                and result["external_id"] == data["app"]["external_id"],
                "wrong_failure",
            )
        data["app"] = dict(
            id=733,
            name=CHECK,
            app={"id": scope["app"]},
            head_sha=scope["head"],
            status="completed",
            conclusion=result["conclusion"],
            external_id=result["external_id"],
        )
        data["posts"] += 1
        data["gate_generation"] = 0
        for row in data["api"]["runs"] + data["api"]["jobs"]:
            if row["name"] == "gate":
                row.update(status="queued", conclusion=None)
        drop = data["drop"]
        if drop:
            data.update(drop=False, incident="", lost=data["lost"] + 1)
        save(data)
        if drop:
            raise ConnectionAbortedError
        return data["app"]
    if path == "/gate" and role == "ci" and body:
        verify_ticket(cfg["public"], scope, body["state"], body["ticket"], now=timestamp())
        demand(
            data["app"]
            and data["app"]["external_id"] == body["state"]["receipt"]
            and data["app"]["conclusion"] == "success",
            "wrong_receipt",
        )
        data["gate_generation"] = body["state"]["generation"]
        for row in data["api"]["runs"] + data["api"]["jobs"]:
            if row["name"] == "gate":
                row.update(status="completed", conclusion="success")
        save(data)
        return {"gate": "success"}
    if path == "/merge" and role == "merge" and body:
        data["attempts"] += 1
        save(data)
        proof = body["proof"]
        signed_scope = {**scope, "operation": "merge", "proof": digest(encode(proof))}
        # The integration service holds the PR lock. Read the committed revocation
        # state independently at the point where the refs would change.
        with transaction(cfg, lock=False) as db:
            current = active(db)
            row = db.execute(
                "SELECT receipt FROM sent WHERE generation=%s", (current["generation"],)
            ).fetchone()
            demand(row and current["active"], "inactive")
            current["receipt"] = row["receipt"]
            accepted = timestamp()
            verify_ticket(cfg["merge_public"], signed_scope, current, body["permit"], now=accepted)
        demand(
            proof["generation"] == current["generation"] == data["gate_generation"]
            and proof["receipt"] == current["receipt"] == data["app"]["external_id"]
            and data["app"]["conclusion"] == "success",
            "changed",
        )
        record = {"proof": proof, "permit": body["permit"], "accepted_at": accepted}
        marker = git("hash-object", "-w", "--stdin", stdin=encode(record).decode())
        git(
            "update-ref",
            "--stdin",
            stdin=(
                f"verify refs/heads/change {scope['head']}\n"
                f"update refs/heads/main {scope['head']} {scope['base']}\n"
                f"create refs/lab/receipt {marker}\n"
            ),
        )
        if data["incident"] == "lose-merge":
            data["incident"] = ""
            save(data)
            raise ConnectionAbortedError
        return {"merged": git("rev-parse", "refs/heads/main")}
    raise PermissionError
