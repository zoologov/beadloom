"""Pinned GitHub sources for the primary repository. No code from the PR runs here."""
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import json
import re

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

REVIEW_DOMAIN = b"beadloom-review-v2\0"
REPO = "zoologov/beadloom"
RID = 1152008756
OWNER = 1625074
INSTALLATION = 194257338
APP = 6274449
WORKFLOW = 231843118
FILE = ".github/workflows/ci.yml"
CHECK = "beadloom/workflow"
GITHUB_ACTIONS = 15368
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
REQUIRED = {**dict.fromkeys(ACTIONS, GITHUB_ACTIONS), CHECK: APP}
DEFINITIONS = {
    FILE: "0922bb11a9ec544bd42595f1be099a201607ef684322ecd23d19cf4da959b2ae",
    ".github/actions/beadloom-gate/action.yml": (
        "5f838b088456fac1c835629c295bd2f4a16adedea8da395f2e1d45e019310555"
    ),
    ".beadloom/config.yml": "aba7d62d7f2b7fb0816d19ca53c911d4f02f5437c96564d52a84e1e780209366",
    ".beadloom/flow.yml": "426307598c21d3cca7a83f0425f41c6ed527ae035fc7c178d8b3c9f1f90dee2c",
}


def require(condition: object, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return "sha256:" + hashlib.sha256(canonical(value)).hexdigest()


POLICY = digest(["owner-review-v1", REPO, RID, APP, INSTALLATION, WORKFLOW, DEFINITIONS, REQUIRED])


def scope(data):
    # The ledger authenticates generations before a role compares its external pin.
    if data["policy"] != POLICY:
        from .config_transition import PROMOTED, TRANSITION, check_change

        require(data["policy"] in (TRANSITION, PROMOTED), "unknown_policy")
        if data["policy"] == TRANSITION:
            check_change(data)
        else:
            require("change" not in data, "retired_transition")
    require(
        data["repository"] == RID
        and data["app"] == APP
        and data["installation"] == INSTALLATION
        and (data["policy"] != POLICY or "change" not in data)
        and type(data["active"]) is bool
        and all(
            type(data[k]) is int and 0 < data[k] < 2**63
            for k in ("number", "version", "issued", "expires", "run", "attempt")
        )
        and data["issued"] < data["expires"] <= data["issued"] + 7 * 86400
        and all(
            re.fullmatch(r"[a-f0-9]{40}", data[k]) for k in ("head", "base", "tree", "merge_tree")
        )
        and re.fullmatch(r"beadloom-[a-z0-9]+(?:\.\d+)*", data["work"]),
        "invalid_decision",
    )


def authorize(data, observed, authority, reviewers, *, now, policy=POLICY):
    """Validate an already owner-authenticated generation against independent live observations."""
    scope(data)
    require(data["policy"] == policy, "wrong_policy")
    require(data["active"] and data["issued"] <= now < data["expires"], "no_current_approval")
    fields = ("number", "head", "base", "branch", "files", "tree", "merge_tree", "run", "attempt")
    require(canonical({k: data[k] for k in fields}) == canonical(observed), "scope_changed")
    packet = data["review"]
    public = bytes.fromhex(packet["public"])
    require(public.hex() in reviewers and public != bytes.fromhex(authority), "untrusted_reviewer")
    review = packet["review"]
    # A new owner envelope cannot renew a review of a disputed generation.
    # Withdrawals are authenticated by the owner and never reach this branch.
    require(
        type(review.get("approval_generation")) is int
        and review["approval_generation"] == data["version"],
        "review_generation",
    )
    require(
        all(
            canonical(review[key]) == canonical(data[key])
            for key in ("repository", "number", "head", "base", "files", "run", "attempt")
        )
        and review["verdict"] == "PASS"
        and review["findings"] == []
        and isinstance(review["reviewer"], str)
        and review["reviewer"].strip(),
        "review_changed",
    )
    try:
        Ed25519PublicKey.from_public_bytes(public).verify(
            bytes.fromhex(packet["signature"]), REVIEW_DOMAIN + canonical(review)
        )
    except InvalidSignature as exc:
        raise ValueError("review_signature") from exc


def _bindings(rules):
    status = rules["required_status_checks"]
    require(
        rules["enforce_admins"]["enabled"] is True
        and isinstance(rules.get("required_pull_request_reviews"), dict)
        and rules["allow_force_pushes"]["enabled"] is False
        and rules["allow_deletions"]["enabled"] is False
        and status["strict"] is True,
        "protection_changed",
    )
    checks = status["checks"]
    bindings = {r["context"]: r["app_id"] for r in checks}
    require(
        len(bindings) == len(checks) == len(status["contexts"])
        and set(bindings) == set(status["contexts"]),
        "ambiguous_bindings",
    )
    return bindings


def patch(rules, *, add_app):
    """Return only the fields accepted by the status-check PATCH endpoint."""
    expected: dict[str, int | None] = dict.fromkeys(ACTIONS, GITHUB_ACTIONS)
    if not add_app:
        expected.update(dict.fromkeys(ACTIONS[:6]))
    require(_bindings(rules) == expected, "unexpected_source_baseline")
    desired = REQUIRED if add_app else dict.fromkeys(ACTIONS, GITHUB_ACTIONS)
    return {"strict": True, "checks": [{"context": k, "app_id": v} for k, v in desired.items()]}


def protection(rules):
    current = _bindings(rules)
    require(current in (dict.fromkeys(ACTIONS, GITHUB_ACTIONS), REQUIRED), "unexpected_sources")
    return len(current)


def page(data, name):
    rows = data[name]
    require(
        isinstance(rows, list)
        and type(data["total_count"]) is int
        and len(rows) == data["total_count"] <= 100,
        "incomplete_page",
    )
    return rows


def _index(data, name):
    selected = {}
    seen = set()
    for row in page(data, name):
        require(type(row["id"]) is int and row["id"] > 0 and row["id"] not in seen, "ambiguous_id")
        seen.add(row["id"])
        key = row["name"].casefold()
        if key in {n.casefold() for n in ACTIONS}:
            require(row["name"] in ACTIONS and key not in selected, "ambiguous_name")
            selected[key] = row
    require(len(selected) == len(ACTIONS), "missing_job")
    return selected


def latest(head, checks, identities):
    observed = _index(checks, "check_runs")
    for name in ACTIONS:
        row = observed[name.casefold()]
        require(
            row["app"]["id"] == GITHUB_ACTIONS
            and row["id"] == identities[name]
            and row["head_sha"] == head
            and row["status"] == "completed"
            and row["conclusion"] == "success",
            "changed_result",
        )


def contradicts(rows, head, check_id, receipt, conclusion="success"):
    """Only a positive observation of the same completed check can dispute an approval."""
    matches = [r for r in rows if r["name"].casefold() == CHECK.casefold()]
    if len(matches) != 1:
        return False
    row = matches[0]
    return (
        row["name"] == CHECK
        and row["app"]["id"] == APP
        and type(row["id"]) is int
        and row["id"] == check_id
        and row["head_sha"] == head
        and row["status"] == "completed"
        and (row["external_id"] != receipt or row["conclusion"] != conclusion)
    )


def check_identity(check_id, jobs):
    """The verifier check has its own numeric ID, distinct from all eight job IDs."""
    require(
        type(check_id) is int and check_id > 0 and check_id not in jobs.values(),
        "invalid_workflow_check",
    )


def workflow_result(head, checks, check_id, receipt):
    """A fresh check with an old receipt cannot stand in for the one published."""
    mine = [x for x in checks["check_runs"] if x["name"].casefold() == CHECK.casefold()]
    require(
        len(mine) == 1
        and type(check_id) is int
        and check_id > 0
        and type(mine[0]["id"]) is int
        and mine[0]["id"] == check_id
        and mine[0]["name"] == CHECK
        and mine[0]["app"]["id"] == APP
        and mine[0]["conclusion"] == "success"
        and mine[0]["status"] == "completed"
        and mine[0]["head_sha"] == head
        and mine[0]["external_id"] == receipt,
        "unverified_workflow",
    )


def final_attempt(get, scope, jobs, checks, identities):
    """The last check-run GET can race the start of another Actions attempt."""
    latest_run = get(f"/actions/runs/{scope['run']}")
    require(
        latest_run["id"] == scope["run"]
        and latest_run["run_attempt"] == scope["attempt"]
        and latest_run["head_branch"] == scope["branch"]
        and results(scope["number"], scope["head"], scope["base"], latest_run, jobs, checks)
        == identities,
        "attempt_changed",
    )


def results(number, head, base, run, jobs, checks):
    """Only these eight jobs count. Optional jobs cannot certify a required name."""
    refs = run["pull_requests"]
    require(
        run["workflow_id"] == WORKFLOW
        and run["path"] == FILE
        and run["repository"]["id"] == RID == run["head_repository"]["id"]
        and run["event"] == "pull_request"
        and run["head_sha"] == head
        and run["status"] == "completed"
        and len(refs) == 1
        and refs[0]["number"] == number
        and refs[0]["head"]["sha"] == head
        and refs[0]["base"]["sha"] == base
        and all(
            type(run[k]) is int and run[k] > 0 for k in ("id", "run_attempt", "check_suite_id")
        ),
        "workflow_changed",
    )
    by_job, by_check = _index(jobs, "jobs"), _index(checks, "check_runs")
    ids = {}
    for name in ACTIONS:
        job, check = by_job[name.casefold()], by_check[name.casefold()]
        require(
            job["run_id"] == run["id"]
            and job["run_attempt"] == run["run_attempt"]
            and job["id"] == check["id"]
            and job["check_run_url"]
            == f"https://api.github.com/repos/{REPO}/check-runs/{check['id']}"
            and check["app"]["id"] == GITHUB_ACTIONS
            and check["check_suite"]["id"] == run["check_suite_id"]
            and job["status"] == check["status"] == "completed"
            and job["head_sha"] == check["head_sha"] == head
            and job["conclusion"] == check["conclusion"] == "success",
            "unverified_job",
        )
        ids[name] = job["id"]
    return ids
