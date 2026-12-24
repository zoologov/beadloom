"""Independent workflow check and subsequent GitHub integration decision."""
# beadloom:component=work-flow

from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, Any

import yaml

from beadloom.application.work.acceptance import (
    Check,
    MissingEvidenceError,
    ProtectedHead,
    require_protected,
    verify_publication,
)
from beadloom.application.work.catalog import DUTIES, ENTRIES, templates
from beadloom.application.work.plan_model import canonical
from beadloom.application.work.policy import read_policy
from beadloom.application.work.projection import digest
from beadloom.application.work.protection import valid_binding
from beadloom.application.work.tracker import TrackerError
from beadloom.infrastructure.work_host.tree import verify_inputs

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from beadloom.application.work.acceptance import Certificate, GateSource
    from beadloom.application.work.protection import HostBinding, Integration
    from beadloom.application.work.target import GitHubTarget
    from beadloom.infrastructure.work_host.journal import JournalSeal


_ACTIONS = 15368  # GitHub Actions on github.com


def _positive(value: object) -> bool:
    return type(value) is int and value > 0


def _require(condition: bool, reason: str) -> None:
    if not condition:
        raise TrackerError(reason)


def _local_actions(workflow: str, definitions: dict[str, bytes]) -> None:
    """Follow local workflow and composite action references in the approved Git blobs."""
    pending = [workflow]
    seen = set()
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        seen.add(path)
        try:
            spec = yaml.safe_load(definitions[path])
        except (KeyError, yaml.YAMLError, RecursionError) as exc:
            raise TrackerError("unverified_definition") from exc
        if not isinstance(spec, dict):
            raise TrackerError("invalid_definition")
        jobs = spec.get("jobs")
        if path.startswith(".github/workflows/"):
            if not isinstance(jobs, dict) or not jobs:
                raise TrackerError("invalid_workflow")
            blocks = list(jobs.values())
        else:
            blocks = [spec.get("runs")]
        for block in blocks:
            if not isinstance(block, dict) or not isinstance(block.get("steps", []), list):
                raise TrackerError("invalid_job")
            for step in (block, *block.get("steps", [])):
                if not isinstance(step, dict) or not isinstance(step.get("uses", ""), str):
                    raise TrackerError("invalid_step")
                ref = step.get("uses", "").strip()
                if not ref.startswith("./"):
                    continue
                relative = ref[2:]
                if relative.startswith(".github/workflows/"):
                    pending.append(relative)
                else:
                    # Restrict the supported local action layout to the canonical filename.
                    pending.append(relative.rstrip("/") + "/action.yml")


@dataclass(frozen=True, kw_only=True)
class CheckPolicy:
    """Operator configuration outside the PR. Pin every local action used by the workflow."""

    check: str
    app_id: int
    actions: tuple[str, ...]
    workflow_id: int
    workflow_path: str
    definitions: tuple[tuple[str, str], ...]

    def required(self) -> dict[str, str]:
        names = (*self.actions, self.check)
        _require(
            _positive(self.app_id)
            and self.app_id != _ACTIONS
            and _positive(self.workflow_id)
            and bool(self.actions)
            and all(isinstance(n, str) and n.strip() == n and n for n in names)
            and len({n.casefold() for n in names}) == len(names)
            and bool(re.fullmatch(r"\.github/workflows/[^/]+\.ya?ml", self.workflow_path))
            and self.workflow_path in dict(self.definitions)
            and len(dict(self.definitions)) == len(self.definitions),
            "invalid_check_policy",
        )
        return {
            **dict.fromkeys(self.actions, f"github-app:{_ACTIONS}"),
            self.check: f"github-app:{self.app_id}",
        }


def _page(data: Mapping[str, Any], key: str) -> dict[str, list[dict[str, Any]]]:
    rows = data.get(key)
    if (
        not isinstance(rows, list)
        or type(data.get("total_count")) is not int
        or data["total_count"] != len(rows)
        or len(rows) > 100
    ):
        raise MissingEvidenceError("incomplete_" + key)
    grouped: dict[str, list[dict[str, Any]]] = {}
    seen = set()
    for row in rows:
        if (
            not isinstance(row, dict)
            or not isinstance(row.get("name"), str)
            or not _positive(row.get("id"))
            or row["id"] in seen
        ):
            raise MissingEvidenceError("ambiguous_" + key)
        seen.add(row["id"])
        grouped.setdefault(row["name"].casefold(), []).append(row)
    return grouped


def _success(rows: dict[str, list[dict[str, Any]]], name: str, head: str) -> dict[str, Any]:
    matches = rows.get(name.casefold(), [])
    if (
        len(matches) != 1
        or matches[0]["name"] != name
        or matches[0].get("head_sha") != head
        or matches[0].get("status") != "completed"
        or matches[0].get("conclusion") != "success"
    ):
        raise TrackerError("protected_check:" + name)
    return matches[0]


@dataclass(frozen=True, kw_only=True)
class GitHubVerifier:
    """Run from a trusted installation with an isolated clone and read-only GitHub access."""

    target: GitHubTarget
    binding: HostBinding
    policy: CheckPolicy
    number: int
    gate: GateSource
    journal: Callable[[], tuple[JournalSeal, int]] | None = None

    def observe(self) -> Integration:
        """Admission requires the entire independently provisioned set, before any results."""
        return self._observe_tip(self.binding.base)[0]

    def _observe_tip(self, tip: str) -> tuple[Integration, str]:
        expected = self.policy.required()
        _require(
            valid_binding(self.binding)
            and self.binding.check == self.policy.check
            and self.binding.verifier == expected[self.policy.check],
            "verifier_mismatch",
        )
        try:
            state, reference = self.target.observe_tip(self.binding, tip)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise MissingEvidenceError("protection_unavailable") from exc
        _require(dict(state.required) == expected, "required_checks_changed")
        self._fresh(state)
        return state, reference

    def _fresh(self, state: Integration) -> None:
        now = self.target.clock()
        proof = state.observation
        _require(
            all(math.isfinite(t) for t in (now, proof.observed_at, proof.expires_at))
            and proof.observed_at <= now < proof.expires_at,
            "stale_protection",
        )

    def _get(self, suffix: str) -> Mapping[str, Any]:
        try:
            return self.target.get(f"repos/{self.target.repo}/{suffix}")
        except (OSError, ValueError) as exc:
            raise MissingEvidenceError("github_read_unavailable") from exc

    def _pull(self, head: str, commit: str | None = None) -> tuple[int, str]:
        _require(_positive(self.number), "invalid_pull_request")
        pr = self._get(f"pulls/{self.number}")
        base = pr.get("base")
        branch = pr.get("head")
        if (
            not _positive(pr.get("number"))
            or pr.get("number") != self.number
            or pr.get("state") != ("closed" if commit else "open")
            or pr.get("merged") is not (commit is not None)
            or (commit is not None and pr.get("merge_commit_sha") != commit)
            or not isinstance(base, dict)
            or not isinstance(branch, dict)
            or base.get("sha") != self.binding.base[4:]
            or "refs/heads/" + str(base.get("ref")) != self.binding.target
            or not isinstance(base.get("repo"), dict)
            or not _positive(base["repo"].get("id"))
            or base["repo"]["id"] != self.target.repository_id
            or base["repo"].get("full_name") != self.target.repo
            or branch.get("sha") != head
            or not isinstance(branch.get("repo"), dict)
            or not _positive(branch["repo"].get("id"))
            or not isinstance(branch.get("ref"), str)
            or not branch["ref"]
        ):
            raise TrackerError("pull_request_changed")
        return branch["repo"]["id"], branch["ref"]

    def _inputs(self, candidate: str) -> None:
        b = self.binding
        files = (
            ".beadloom/config.yml",
            ".beadloom/flow.yml",
            ".beadloom/flow/project.md",
            *(f".beadloom/flow/roles/{key}.md" for key in DUTIES),
            *(f".beadloom/flow/commands/{key}.md" for key in ENTRIES),
            *(f".beadloom/flow/templates/{key}.md" for key in templates()),
        )
        try:
            definitions = verify_inputs(b.root, candidate, self.policy.definitions, files)
            _local_actions(self.policy.workflow_path, definitions)
            effective = read_policy(b.root)
        except (OSError, ValueError) as exc:
            raise TrackerError("unverified_candidate") from exc
        _require(effective.project == b.project and effective.digest == b.policy, "policy_changed")

    def _evaluate(
        self, run_id: int | None = None, *, commit: str | None = None
    ) -> tuple[Certificate, str, tuple[ProtectedHead, tuple[int, ...]] | None, Integration]:
        b = self.binding
        tip = b.base if commit is None else "git:" + commit
        before, reference = self._observe_tip(tip)
        current = self.gate.current(b.root)
        if current is None or not re.fullmatch(r"git:[a-f0-9]{40}", current.candidate):
            raise MissingEvidenceError("missing_candidate")
        _require(
            (
                current.project,
                current.key,
                current.epoch,
                current.policy,
                current.base,
                current.issuer,
            )
            == (b.project, b.key, b.epoch, b.policy, b.base, b.writer)
            and b.candidate in (None, current.candidate),
            "binding_changed",
        )
        head = current.candidate[4:]
        fork = self._pull(head, commit)
        self._inputs(current.candidate)
        cert = verify_publication(b.root, self.gate)
        history = self.journal() if self.journal is not None else None
        if self.journal is not None:
            if history is None:
                raise MissingEvidenceError("journal_unavailable")
            seal, generation = history
            _require(
                _positive(generation)
                and _positive(seal.sequence)
                and seal.sequence == cert.sequence
                and _positive(seal.records)
                and _positive(seal.requests)
                and seal.requests >= seal.records + seal.sequence
                and _positive(seal.effects)
                and re.fullmatch(r"sha256:[0-9a-f]{64}", seal.digest) is not None,
                "journal_mismatch",
            )
        receipt = digest(
            canonical(
                (
                    self.target.repository_id,
                    self.number,
                    fork,
                    b.target,
                    asdict(self.policy),
                    reference,
                    cert.fingerprint,
                )
            ).encode()
        )
        if history is not None:
            receipt = digest(
                canonical(("journal-v1", receipt, asdict(history[0]), history[1])).encode()
            )
        # Bracket both samples with a single publication and time window.
        # Verification for the App never waits for a check it has yet to emit.
        first = None if run_id is None else self._results(cert, receipt, fork, run_id)
        if run_id is not None:
            _require(self._results(cert, receipt, fork, run_id) == first, "results_changed")
        _require(self._pull(head, commit) == fork, "pull_request_changed")
        _require(
            self._observe_tip(tip)[0].observation.reference == before.observation.reference,
            "verification_changed",
        )
        self._inputs(current.candidate)
        _require(
            self.gate.current(b.root) == current and verify_publication(b.root, self.gate) == cert,
            "publication_changed",
        )
        if self.journal is not None:
            _require(self.journal() == history, "journal_changed")
        self._fresh(before)
        return cert, receipt, first, before

    def verify(self) -> dict[str, str]:
        """Prepare the independent App's result. Never wait for checks or publish from here."""
        cert, receipt, _, _ = self._evaluate()
        return dict(
            name=self.policy.check,
            head_sha=cert.candidate[4:],
            status="completed",
            conclusion="success",
            external_id=receipt,
        )

    def _run(self, run_id: int, head: str, fork: tuple[int, str]) -> tuple[int, int]:
        _require(_positive(run_id), "invalid_run")
        run = self._get(f"actions/runs/{run_id}")
        associated = run.get("pull_requests")
        if not isinstance(associated, list) or len(associated) != 1:
            raise TrackerError("run_pull_request_unverified")
        pull = associated[0]
        if (
            not isinstance(pull, dict)
            or not _positive(pull.get("number"))
            or pull["number"] != self.number
        ):
            raise TrackerError("run_pull_request_unverified")
        for side, expected in (
            (
                "base",
                (
                    self.target.repository_id,
                    self.binding.target.removeprefix("refs/heads/"),
                    self.binding.base[4:],
                ),
            ),
            ("head", (*fork, head)),
        ):
            info = pull.get(side)
            if (
                not isinstance(info, dict)
                or not isinstance(info.get("repo"), dict)
                or not _positive(info["repo"].get("id"))
                or (info["repo"]["id"], info.get("ref"), info.get("sha")) != expected
            ):
                raise TrackerError("run_pull_request_unverified")
        repo = run.get("repository")
        source = run.get("head_repository")
        if (
            not _positive(run.get("id"))
            or run["id"] != run_id
            or not isinstance(repo, dict)
            or not _positive(repo.get("id"))
            or repo["id"] != self.target.repository_id
            or repo.get("full_name") != self.target.repo
            or not isinstance(source, dict)
            or not _positive(source.get("id"))
            or (source["id"], run.get("head_branch")) != fork
            or run.get("event") != "pull_request"
            or run.get("head_sha") != head
            or not _positive(run.get("workflow_id"))
            or run["workflow_id"] != self.policy.workflow_id
            or run.get("path") != self.policy.workflow_path
            or not _positive(run.get("run_attempt"))
            or not _positive(run.get("check_suite_id"))
        ):
            raise TrackerError("wrong_workflow_run")
        return run["run_attempt"], run["check_suite_id"]

    def _results(
        self, cert: Certificate, receipt: str, fork: tuple[int, str], run_id: int
    ) -> tuple[ProtectedHead, tuple[int, ...]]:
        sha = cert.candidate[4:]
        attempt, suite = self._run(run_id, sha, fork)
        identities = [attempt, suite]
        jobs = _page(
            self._get(f"actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100"), "jobs"
        )
        checks = _page(
            self._get(f"commits/{sha}/check-runs?filter=latest&per_page=100"), "check_runs"
        )
        results = []
        expected = self.policy.required()
        for name, issuer in expected.items():
            row = _success(checks, name, sha)
            identities.append(row["id"])
            app = row.get("app")
            _require(
                isinstance(app, dict)
                and _positive(app.get("id"))
                and f"github-app:{app['id']}" == issuer,
                "unverified_issuer:" + name,
            )
            if name == self.policy.check:
                _require(row.get("external_id") == receipt, "receipt_mismatch")
            else:
                job = _success(jobs, name, sha)
                identities.append(job["id"])
                owner = row.get("check_suite")
                link = f"https://api.github.com/repos/{self.target.repo}/check-runs/{row['id']}"
                _require(
                    isinstance(owner, dict)
                    and _positive(owner.get("id"))
                    and owner["id"] == suite
                    and _positive(job.get("run_id"))
                    and job["run_id"] == run_id
                    and _positive(job.get("run_attempt"))
                    and job["run_attempt"] == attempt
                    and job.get("check_run_url") == link,
                    "job_mismatch:" + name,
                )
            results.append(Check(name, issuer, cert.candidate, "success"))
        _require(
            self._run(run_id, sha, fork) == (attempt, suite),
            "verification_changed",
        )
        result = ProtectedHead(cert.base, cert.candidate, tuple(results))
        require_protected(cert, result, tuple(expected.items()))
        return result, tuple(identities)

    def complete(self, *, run_id: int) -> ProtectedHead:
        """Obtain fresh final evidence for Coordinator.remote. The host supplies the run ID."""
        return self.final_evidence(run_id=run_id)[2]

    def final_evidence(
        self, *, run_id: int
    ) -> tuple[Certificate, str, ProtectedHead, tuple[int, ...]]:
        """Retain the attempt, suite and exact job identities for the independent merger."""
        certificate, receipt, result, _ = self._evaluate(run_id)
        if result is None:
            raise MissingEvidenceError("missing_run")
        return certificate, receipt, result[0], result[1]

    def merged_evidence(
        self, *, run_id: int, commit: str
    ) -> tuple[Certificate, str, ProtectedHead, tuple[int, ...], Integration]:
        """Re-evaluate the exact original jobs and receipt on the confirmed squash tip.

        The independent integration adapter checks the writer, sole parent,
        tree and durable intent separately. This is never admission evidence.
        """
        _require(
            self.journal is not None
            and re.fullmatch(r"[a-f0-9]{40}", commit) is not None
            and "git:" + commit != self.binding.base,
            "unconfirmed_merge",
        )
        cert, receipt, result, observed = self._evaluate(run_id, commit=commit)
        if result is None:
            raise MissingEvidenceError("missing_run")
        return cert, receipt, result[0], result[1], observed
