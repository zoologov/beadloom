"""Corroborate a protected GitHub branch from an independent, read-only provider."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass
from typing import TYPE_CHECKING
from urllib.parse import quote

from beadloom.application.work.protection import Integration, Observation

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from beadloom.application.work.protection import HostBinding


def _flag(rules: Mapping[str, object], field: str, expected: bool) -> None:
    block = rules.get(field)
    if not isinstance(block, dict) or block.get("enabled") is not expected:
        raise ValueError("unsafe_" + field)


def _required_checks(
    rules: Mapping[str, object], binding: HostBinding
) -> tuple[tuple[str, str], ...]:
    _flag(rules, "enforce_admins", True)
    _flag(rules, "allow_force_pushes", False)
    _flag(rules, "allow_deletions", False)
    reviews = rules.get("required_pull_request_reviews")
    if not isinstance(reviews, dict):
        raise ValueError("pull_request_not_required")
    bypass = reviews.get("bypass_pull_request_allowances", {})
    if not isinstance(bypass, dict) or any(entries != [] for entries in bypass.values()):
        raise ValueError("pull_request_bypass")
    required = rules.get("required_status_checks")
    if not isinstance(required, dict) or required.get("strict") is not True:
        raise ValueError("strict_checks_missing")
    checks = required.get("checks")
    if not isinstance(checks, list) or not all(isinstance(c, dict) for c in checks):
        raise ValueError("check_issuer_missing")
    matches = [check.get("app_id") for check in checks if check.get("context") == binding.check]
    if len(matches) != 1 or type(matches[0]) is not int or matches[0] <= 0:
        raise ValueError("check_issuer_unpinned")
    issuer = f"github-app:{matches[0]}"
    if issuer != binding.verifier:
        raise ValueError("check_issuer_mismatch")
    # A pinned workflow verifier is necessary for preflight. The separate
    # completion check also needs every other required job, including any
    # legacy context whose issuer could not be established.
    result: dict[str, str] = {}
    for check in checks:
        name = check.get("context")
        if not isinstance(name, str) or not name.strip() or name in result:
            raise ValueError("ambiguous_required_check")
        app_id = check.get("app_id")
        result[name] = f"github-app:{app_id}" if type(app_id) is int and app_id > 0 else ""
    contexts = required.get("contexts", [])
    if not isinstance(contexts, list):
        raise ValueError("invalid_required_contexts")
    for name in contexts:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("invalid_required_contexts")
        result.setdefault(name, "")
    return tuple(result.items())


@dataclass(frozen=True, kw_only=True)
class GitHubTarget:
    """Pinned by the operator. No repository name, app ID or target comes from the worker.

    This provider supports classic branch protection. Rulesets alone are
    insufficient evidence here. Candidate check runs are a separate decision.
    """

    project: str
    repo: str
    repository_id: int
    get: Callable[[str], Mapping[str, object]]
    clock: Callable[[], float] = time.monotonic

    def _identity(self, endpoint: str) -> None:
        info = self.get(endpoint)
        if (
            type(info.get("id")) is not int
            or info["id"] != self.repository_id
            or info.get("full_name") != self.repo
        ):
            raise ValueError("repository_mismatch")

    def _head(self, endpoint: str, branch: str, expected: str) -> str:
        response = self.get(endpoint)
        commit = response.get("commit")
        if (
            response.get("name") != branch
            or response.get("protected") is not True
            or not isinstance(commit, dict)
            or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", str(commit.get("sha")))
            or expected != "git:" + str(commit["sha"])
        ):
            raise ValueError("protected_head_mismatch")
        return expected

    def observe(self, binding: HostBinding) -> Integration:
        """Reject changes during sampling and measure freshness from the first request."""
        return self.observe_tip(binding, binding.base)[0]

    def observe_tip(self, binding: HostBinding, tip: str) -> tuple[Integration, str]:
        """Measure the real tip and reconstruct the admission reference with today's rules.

        A squash changes the observed head. Its original workflow receipt still
        commits to the rules at the original base. Never present that base as
        the observed head, or reuse a cached protection response.
        """
        started = self.clock()
        branch = binding.target.removeprefix("refs/heads/")
        if (
            binding.project != self.project
            or not re.fullmatch(r"[\w.-]+/[\w.-]+", self.repo, re.ASCII)
            or type(self.repository_id) is not int
            or self.repository_id <= 0
            or not binding.target.startswith("refs/heads/")
            or not branch
            or any(p in ("", ".", "..") for p in (self.repo + "/" + branch).split("/"))
        ):
            raise ValueError("invalid_target")
        project = f"repos/{self.repo}"
        endpoint = f"{project}/branches/{quote(branch, safe='')}"
        self._identity(project)
        head = self._head(endpoint, branch, tip)
        rules = self.get(endpoint + "/protection")
        checks = _required_checks(rules, binding)
        self._head(endpoint, branch, head)
        self._identity(project)

        def reference(revision: str) -> str:
            encoded = json.dumps([self.repository_id, branch, revision, rules], sort_keys=True)
            return f"github:{self.repository_id}:{hashlib.sha256(encoded.encode()).hexdigest()}"

        proof = Observation(binding, reference(head), started, started + 30.0)
        state = Integration(proof, binding.target, head, checks, frozenset(), requires_merge=True)
        return state, reference(binding.base)
