"""Mandatory detached workflow verification for a bound project."""
# beadloom:domain=application
# beadloom:feature=ci-gate

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.gate_step import GateStep
from beadloom.application.work.acceptance import (
    GateSource,
    MissingEvidenceError,
    verify_publication,
)
from beadloom.application.work.policy import InvalidPolicyError, read_policy, workflow_state
from beadloom.application.work.tracker import TrackerError

if TYPE_CHECKING:
    from pathlib import Path


def workflow_step(root: Path, channel: GateSource | None) -> GateStep:
    """The host binds the requirement even if a PR removes all workflow files."""
    if not isinstance(channel, GateSource):
        raise MissingEvidenceError("workflow_provider_unavailable")
    try:
        if workflow_state(root) == "migration_required":
            raise TrackerError("migration_required")
        cert = verify_publication(root, channel)
        policy = read_policy(root)
        if policy.project != cert.project or policy.digest != cert.policy:
            raise TrackerError("policy_changed")
    except MissingEvidenceError:
        raise
    except (TrackerError, InvalidPolicyError) as exc:
        return GateStep(
            name="workflow",
            passed=False,
            summary=f"Workflow refused ({exc})",
            findings=[
                {
                    "kind": "workflow",
                    "rule": "workflow.candidate",
                    "severity": "error",
                    "locations": [],
                    "why": str(exc),
                    "remediation": "Verify the latest candidate and refresh its evidence.",
                }
            ],
        )
    count = len(cert.obligations) + sum(len(e.evidence) for e in cert.finished) + len(cert.tests)
    return GateStep(
        name="workflow",
        summary=(
            f"{cert.key} at {cert.candidate} · {count} obligations verified "
            f"({len(cert.assignments)} assignments, {len(cert.tests)} tests) "
            f"· receipt {cert.fingerprint}"
        ),
    )
