"""Supervised, single-repository App worker. A webhook is a hint, never a grant."""
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import http.client
import json
import logging
import sqlite3
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
from dataclasses import asdict
from pathlib import Path

from beadloom.application.gate_workflow import workflow_step
from beadloom.application.work.protection import HostBinding
from beadloom.application.work.publication import external_gate
from beadloom.application.work.target import GitHubTarget
from beadloom.application.work.tracker import TrackerError
from beadloom.application.work.verifier import CheckPolicy, GitHubVerifier

from .events import APP, CHECK, REPO, RID, WORKFLOW, require
from .github import API, PREFIX, ApiError, confirmed, grant, unique_run
from .ledger import Ledger, canonical
from .server import call

ACTIONS = (
    "gate",
    "tests (3.10)",
    "tests (3.11)",
    "tests (3.12)",
    "tests (3.13)",
    "site-build",
    "tests-locale (C)",
    "tests-locale (en_US.ISO-8859-1)",
)
FILE = ".github/workflows/ci.yml"
DEFINITION = "sha256:97f7c2460708bef99561692c6238c4780628199259c73926d611d3fb41cd360d"
POLICY = CheckPolicy(
    check=CHECK,
    app_id=APP,
    actions=ACTIONS,
    workflow_id=WORKFLOW,
    workflow_path=FILE,
    definitions=((FILE, DEFINITION),),
)
PROBLEMS = (
    OSError,
    ValueError,
    TypeError,
    KeyError,
    AttributeError,
    sqlite3.Error,
    http.client.HTTPException,
    ApiError,
    TrackerError,
    subprocess.SubprocessError,
)


def bundle_source(folder, state):
    """Optional exact object transport. Live PR and protection reads are still mandatory."""
    bundle = folder / (state["head"] + ".bundle")
    require(
        not bundle.is_symlink()
        and bundle.is_file()
        and bundle.stat().st_size <= 5 * 1024 * 1024
        and hashlib.sha256(bundle.read_bytes()).hexdigest() == state["bundle_sha256"],
        "bundle_changed",
    )
    return bundle


class Repository:
    """Local service transport and read-only GitHub access for a pinned target."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.reader = None
        self.expires = 0.0

    def get(self, endpoint):
        if self.reader is None or time.monotonic() >= self.expires:
            token = call("issuer", "/read", self.cfg["lease"], timeout=25)["token"]
            self.reader = API(token)
            self.expires = time.monotonic() + 2400
        try:
            return self.reader(endpoint)
        except ApiError:
            self.reader.close()
            self.reader = None
            raise
        except (OSError, http.client.HTTPException):
            self.reader.close()
            raise

    def pr(self, number):
        return self.get(f"{PREFIX}/pulls/{number}")

    def check_runs(self, head):
        page = self.get(f"{PREFIX}/commits/{head}/check-runs?filter=latest&per_page=100")
        require(page["total_count"] == len(page["check_runs"]), "truncated")
        return page["check_runs"]

    def run_id(self, number, sha):
        page = self.get(
            f"{PREFIX}/actions/workflows/{WORKFLOW}/runs?event=pull_request&head_sha={sha}&per_page=100"
        )
        require(page["total_count"] == len(page["workflow_runs"]), "truncated")
        candidates = [
            r
            for r in page["workflow_runs"]
            if r["head_sha"] == sha and any(p["number"] == number for p in r["pull_requests"])
        ]
        require(len(candidates) == 1, "run_ambiguous")
        return candidates[0]["id"]

    def put(self, packet):
        return call("publisher", "/check", self.cfg["publish"], packet, timeout=40)

    @contextmanager
    def prepare(self):
        # No grant or GitHub credentials exist on either standby connection.
        # Failed preparation falls back to the normal direct connection.
        def warm(role, key):
            try:
                call(role, "/prepare", self.cfg[key], timeout=18)
            except (OSError, http.client.HTTPException):
                logging.info("No standby connection for %s", role)

        with ThreadPoolExecutor(max_workers=2) as pool:
            issuer = pool.submit(warm, "issuer", "lease")
            publisher = pool.submit(warm, "publisher", "publish")
            yield
            issuer.result()
            publisher.result()


class Sandbox(Repository):
    @contextmanager
    def load(self, data):
        """Use a fresh private clone with no write credential and no project commands."""
        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder).resolve()
            root = temp / "checkout"
            vault = temp / "trusted"
            vault.mkdir(mode=0o700)
            for name in ("current", "certificate"):
                (vault / (name + ".json")).write_bytes(canonical(data[name]))
            env = {
                "HOME": str(temp),
                "PATH": "/usr/bin:/bin",
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": "/dev/null",
                "GIT_TERMINAL_PROMPT": "0",
                "GIT_ALLOW_PROTOCOL": "https",
            }

            def git(*args):
                subprocess.run(  # noqa: S603 - fixed Git program and repository, no shell
                    ["/usr/bin/git", "-c", "core.hooksPath=/dev/null", *args],
                    cwd=temp,
                    env=env,
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    timeout=40,
                    check=True,
                )

            source = f"https://github.com/{REPO}.git"
            if "bundle_sha256" in data:
                source = str(bundle_source(Path(self.cfg["inbox"]), data))
                env["GIT_ALLOW_PROTOCOL"] = "file"
            git(
                "clone",
                "--no-tags",
                "--no-checkout",
                "--quiet",
                source,
                str(root),
            )
            git("-C", str(root), "checkout", "--detach", "--quiet", data["head"])
            cfg = data["binding"]
            binding = HostBinding(**cfg, root=root, workspace=temp / "other")
            require(
                binding.base == "git:" + data["base"]
                and binding.project == "shop"
                and binding.target == "refs/heads/main",
                "binding",
            )
            channel = external_gate(root, vault)
            require(workflow_step(root, channel).passed, "workflow")
            yield GitHubVerifier(
                target=GitHubTarget(project="shop", repo=REPO, repository_id=RID, get=self.get),
                binding=binding,
                policy=POLICY,
                number=data["number"],
                gate=channel,
            )


def evaluate(ledger, number, remote, load, signing, clock, refresh=lambda: None):
    """Persist each decision and reconcile lost replies by the exact App receipt."""
    state = ledger.latest(number)
    if not state:
        return "absent"
    pr = remote.pr(number)
    if pr["state"] != "open":
        return "closed"
    head = state["head"]
    moved = (pr["number"], pr["head"]["sha"], pr["base"]["sha"]) != (number, head, state["base"])
    rows = remote.check_runs(head)
    prior = unique_run(rows)

    def fresh():
        refresh()
        require(ledger.current(number, now=clock()) == state, "generation_changed")

    if not state["active"] or moved or state["expires"] <= clock():
        refusal = dict(
            name=CHECK,
            head_sha=head,
            status="completed",
            conclusion="failure",
            external_id="sha256:"
            + hashlib.sha256(canonical(["revoked", number, head, state["version"]])).hexdigest(),
        )
        if not confirmed(prior, refusal):
            refresh()
            require(ledger.latest(number) == state, "generation_changed")
            result = remote.put(grant(state, refusal, signing, now=clock()))
            ledger.log(number, "withdrawn", str(result["run"]))
        return "refused"
    with load(state) as app:
        prepare = getattr(remote, "prepare", nullcontext)
        pending = not prior or prior.get("conclusion") != "success"
        with prepare() if pending else nullcontext():
            body = app.verify()
        require(body["head_sha"] == head and body["name"] == CHECK, "head_changed")
        fresh()
        if not confirmed(prior, body):
            ledger.log(number, "publication_intent", body["external_id"])
            reply = remote.put(grant(state, body, signing, now=clock()))
            ledger.log(number, "published", str(reply["run"]))
            return "published"
        if not all(
            any(
                r.get("name") == name
                and r.get("status") == "completed"
                and r.get("conclusion") == "success"
                for r in rows
            )
            for name in ACTIONS
        ):
            return "waiting"
        run_id = remote.run_id(number, head)
        started = time.monotonic()
        result = app.complete(run_id=run_id)
        require(len(result.checks) == len(ACTIONS) + 1, "incomplete")
        fresh()
        ledger.log(
            number,
            "accepted",
            canonical(
                {
                    "version": state["version"],
                    "run": run_id,
                    "head": head,
                    "base": state["base"],
                    "receipt": body["external_id"],
                    "seconds": round(time.monotonic() - started, 3),
                    "checks": [asdict(c) for c in result.checks],
                }
            ).decode(),
        )
        return "accepted"


def ingest(ledger, cfg):
    for path in sorted(Path(cfg["inbox"]).glob("*.sealed")):
        try:
            require(
                path.is_file()
                and not path.is_symlink()
                and path.stat().st_size <= 5 * 1024 * 1024,
                "size",
            )
            ledger.accept(json.loads(path.read_bytes()), now=int(time.time()))
        except (OSError, ValueError, KeyError, TypeError):
            logging.error("Evidence submission refused")


def tick(ledger, cfg, remote):
    ingest(ledger, cfg)
    try:
        for row in call("receiver", "/pending", cfg["queue"]):
            number = row["pr"]
            ledger.schedule(number)
            ledger.log(number, "webhook", row["id"])
            call("receiver", "/ack", cfg["queue"], {"id": row["id"]})
    except PROBLEMS as exc:
        # A receiver restart must not suspend an existing revocation or expiry.
        logging.warning("Webhook queue unavailable (%s)", type(exc).__name__)
    number = ledger.next_pr()
    if not number:
        return
    try:
        outcome = evaluate(
            ledger,
            number,
            remote,
            remote.load,
            cfg["signing"],
            lambda: int(time.time()),
            lambda: ingest(ledger, cfg),
        )
        retry = {
            "published": 3,
            "waiting": 10,
            "absent": 60,
            "refused": 90,
            "accepted": 180,
            "closed": 86400,
            "moved": 180,
        }.get(outcome, 45)
    except PROBLEMS as exc:
        outcome, retry = "blocked", 25
        ledger.log(number, "blocked", type(exc).__name__)
        logging.warning("Evaluation blocked for PR %s (%s)", number, type(exc).__name__)
    if outcome not in ("refused", "closed", "absent"):
        latest = ledger.latest(number)
        if latest:
            left = latest["expires"] - int(time.time())
            if left > 0 or outcome == "accepted":
                retry = min(retry, max(0, left))
    ledger.reschedule(number, outcome, retry)


def run(home, cfg):
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ledger = Ledger(home, cfg["key"], cfg["authority"])
    remote = Sandbox(cfg)
    while True:
        try:
            tick(ledger, cfg, remote)
        except PROBLEMS as exc:
            logging.warning("Waiting for dependencies (%s)", type(exc).__name__)
        time.sleep(3)
