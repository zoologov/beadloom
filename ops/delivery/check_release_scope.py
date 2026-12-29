"""Recompute the bounded PR 114 delivery scope for 10.0.0 on an immutable revision.

Run the independently reviewed copy with python -I -B. The authenticated operator
installation owns the decision sidecar. There is intentionally no way to specify
an approval file or an override through the CLI. This is a scope result only.
"""

# beadloom:feature=ci-gate
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import stat
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from typing import TYPE_CHECKING, Any

import beadloom
from beadloom.doc_sync.scope_check import check_commit_scope

HERE = Path(__file__).resolve().parent
APPROVAL = HERE / "approved-scope.json"
BASELINE_SHA = "8708bec1af00d5d0cbf54126a2c34dc437f160a608e3aca8f1d0e2d221d61336"
LINEAGE = "19652d889309cb29b48c5f62cde60f8d14aa1378"

if TYPE_CHECKING or __package__:
    from ops.delivery import check_delivery_scope as baseline
else:
    # Under -I the standalone tool directory is not on sys.path. Check the
    # trusted sibling before importing it, never search the proposed checkout.
    original = HERE / "check_delivery_scope.py"
    if (
        not sys.flags.isolated
        or not sys.dont_write_bytecode
        or original.is_symlink()
        or not original.is_file()
        or hashlib.sha256(original.read_bytes()).hexdigest() != BASELINE_SHA
    ):
        sys.stdout.write('{"status":"blocked","blocked":true,"publication_authorized":false}\n')
        raise SystemExit(1)
    sys.path.insert(0, str(HERE))
    import check_delivery_scope as baseline

# SHA-256 of sorted tuples for the twelve portal paths and five reindex paths
# measured at 19652d88. This fixes the byte boundary, not permission for any head.
SUPPLEMENT_SHA = "e0177d47f235e92311a4ba3626624c5ac20787ccf5c2f56a6668c9a03cd4499c"


def _file_hash(path: Path) -> str:
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError("Expected a regular operator file")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _installation() -> str:
    """Bind the trusted Beadloom sources without exposing host paths."""
    if not beadloom.__file__:
        raise ValueError("Missing installation")
    package = Path(beadloom.__file__).resolve().parent
    files = sorted(package.rglob("*.py"))
    if not files or package.name != "beadloom":
        raise ValueError("Missing installation inventory")
    return baseline._digest(
        [(path.relative_to(package).as_posix(), _file_hash(path)) for path in files]
    )


def _unique(rows: list[tuple[str, Any]]) -> dict[str, Any]:
    data = dict(rows)
    if len(data) != len(rows):
        raise ValueError("Duplicate approval field")
    return data


def _approval(repo: Path, manifest: str, paths: list[str]) -> str:
    """The trust boundary is the separate, operator-controlled installation."""
    if APPROVAL.resolve().is_relative_to(repo):
        raise ValueError("Approval inside candidate")
    info = APPROVAL.lstat()
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_nlink != 1
        or info.st_uid != os.getuid()
        or stat.S_IMODE(info.st_mode) != 0o400
        or APPROVAL.resolve(strict=True) != APPROVAL
        or info.st_size > 4_000_000
    ):
        raise ValueError("Unsafe approval file")
    raw = APPROVAL.read_bytes()
    record = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    if not isinstance(record, dict) or set(record) != {
        "manifest_sha256",
        "owner_decision",
        "independent_review",
        "dispositions",
    }:
        raise ValueError("Incomplete operator decision")
    reviews = record["dispositions"]
    if (
        record["manifest_sha256"] != manifest
        or not isinstance(reviews, dict)
        or set(reviews) != set(paths)
        or record["owner_decision"] == record["independent_review"]
        or not all(
            isinstance(ref, str) and re.fullmatch("[0-9a-f]{64}", ref)
            for ref in (record["owner_decision"], record["independent_review"], *reviews.values())
        )
    ):
        raise ValueError("Missing or stale operator decision")
    return hashlib.sha256(raw).hexdigest()


def _supplements(
    reference: Path,
    base: baseline.Tree,
    head: baseline.Tree,
    raw: dict[str, Any],
) -> list[list[str | None]]:
    """Check all additional findings as a single pinned set. Never allow an entire node."""
    paths = sorted(f["path"] for f in raw["remaining_findings"])
    pair = set(baseline.PAIR)
    if (
        raw["errors"]
        or not raw["blocked"]
        or raw["status"] != "blocked"
        or raw["publication_authorized"]
        or {f["path"] for f in raw["verified_deltas"]} != pair
        or len(paths) != len(set(paths))
        or pair.intersection(paths)
        or len(raw["raw_findings"]) != len(paths) + len(pair)
        or {f["path"] for f in raw["raw_findings"]} != pair.union(paths)
    ):
        raise ValueError("Unexpected original scope result")
    records: list[list[str | None]] = []
    with closing(sqlite3.connect(":memory:")) as conn:
        graph, scope = baseline._scope(reference, conn)
        for path in paths:
            old, new = base.get(path), head.get(path)
            if new is None or new.mode != "100644" or (old and old.mode != "100644"):
                raise ValueError("Unexpected supplemental mode or deletion")
            owner = graph.owner_of(path)
            records.append(
                [path, owner.node, owner.domain, new.mode, old.sha256 if old else None, new.sha256]
            )
        if baseline._digest(records) != SUPPLEMENT_SHA:
            raise ValueError("Unexpected supplemental set, ownership or content")
        # Judge the remaining inventory again under all original Axes rules.
        rest = [p for p in raw["paths"] if p not in pair and p not in paths]
        owners = {p: (o.node, o.domain) for p in rest for o in (graph.owner_of(p),)}
        remaining = check_commit_scope(rest, scope, ownership=owners)
        if remaining.findings or [p for p in rest if owners[p][0] is None] != raw["unowned"]:
            raise ValueError("Unresolved delivery scope")
    return records


def check(
    reference: Path,
    repo: Path,
    base: str,
    head: str,
    run: int,
    attempt: int,
    merge: str,
    *,
    inspect: bool = False,
) -> dict[str, Any]:
    """Build the evidence from local Git objects. Approvals never supply candidate content."""
    repo = repo.resolve(strict=True)
    reference = reference.resolve(strict=True)
    script = Path(__file__).resolve(strict=True)
    original = HERE / "check_delivery_scope.py"
    if (
        script.is_relative_to(repo)
        or Path(baseline.__file__).resolve() != original
        or _file_hash(original) != BASELINE_SHA
        or not all(isinstance(s, str) and re.fullmatch("[0-9a-f]{40}", s) for s in (head, merge))
        or not all(type(n) is int and 0 < n < 2**63 for n in (run, attempt))
        or base != baseline.BASE
    ):
        raise ValueError("Untrusted checker or invalid immutable subject")
    tool = _file_hash(script)
    installation = _installation()
    raw = baseline.check(reference, repo, base, head)
    baseline._git(repo, "merge-base", "--is-ancestor", LINEAGE, head)
    if baseline._git(repo, "cat-file", "-t", merge) != b"commit\n":
        raise ValueError("Expected the GitHub merge commit")
    tree = baseline._git(repo, "rev-parse", head + "^{tree}").decode().strip()
    if baseline._git(repo, "show", "-s", "--format=%T %P", merge).decode().split() != [
        tree,
        base,
        head,
    ]:
        raise ValueError("Unexpected merge tree or parents")
    trusted = baseline.reference_files(reference)
    supplements = _supplements(
        reference, baseline._commit(repo, base), baseline._commit(repo, head), raw
    )
    if baseline.reference_files(reference) != trusted:
        raise ValueError("Reference changed during review")
    if (
        tool != _file_hash(script)
        or installation != _installation()
        or _file_hash(original) != BASELINE_SHA
    ):
        raise ValueError("Trusted installation changed")
    subject = {
        "repository": "zoologov/beadloom",
        "pr": 114,
        "release": "10.0.0",
        "base": base,
        "head": head,
        "tree": tree,
        "merge": merge,
        "run": run,
        "attempt": attempt,
    }
    inputs = {
        "raw_checker": BASELINE_SHA,
        "release_checker": tool,
        "installation_sources": installation,
        "interpreter": _file_hash(Path(sys.executable).resolve()),
        "rfc": baseline.RFC_SHA,
        "graph": baseline.GRAPH_SHA,
        "ownership": baseline.OWNERSHIP_SHA,
        "targets": baseline.TARGETS_SHA,
        "supplement": SUPPLEMENT_SHA,
        "lineage": LINEAGE,
    }
    manifest = baseline._digest([subject, inputs, raw, supplements])
    report = dict(
        subject=subject,
        inputs=inputs,
        manifest_sha256=manifest,
        raw_report=raw,
        raw_findings=raw["raw_findings"],
        verified_deltas=raw["verified_deltas"],
        verified_supplements=supplements,
        unowned=raw["unowned"],
        publication_authorized=False,
    )
    if inspect:
        return dict(
            report,
            status="review_required",
            blocked=True,
            remaining_findings=raw["remaining_findings"],
        )
    approval = _approval(
        repo, manifest, raw["unowned"] + [finding["path"] for finding in raw["raw_findings"]]
    )
    return dict(
        report, status="scope_pass", blocked=False, remaining_findings=[], approval_sha256=approval
    )


def main() -> int:
    parser = baseline._Parser(description=__doc__, allow_abbrev=False, add_help=False)
    for name in ("reference", "repo", "base", "head", "merge", "run", "attempt"):
        parser.add_argument("--" + name, action="append", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--inspect", action="store_true")
    mode.add_argument("--verify", action="store_true")
    try:
        args = parser.parse_args()
        if not sys.flags.isolated or not sys.dont_write_bytecode:
            raise ValueError("Use trusted Python with -I -B")
        params = vars(args)
        inspect = params.pop("inspect")
        params.pop("verify")
        if any(len(values) != 1 for values in params.values()):
            raise ValueError("Supply each input once")
        report = check(
            Path(args.reference[0]),
            Path(args.repo[0]),
            args.base[0],
            args.head[0],
            int(args.run[0]),
            int(args.attempt[0]),
            args.merge[0],
            inspect=inspect,
        )
    except (OSError, ValueError, sqlite3.Error, subprocess.TimeoutExpired, RuntimeError) as exc:
        report = dict(status="blocked", blocked=True, error=str(exc), publication_authorized=False)
    sys.stdout.write(json.dumps(report, sort_keys=True) + "\n")
    return {"scope_pass": 0, "blocked": 1, "review_required": 2}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
