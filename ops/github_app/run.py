"""Run with .venv/bin/python -m ops.github_app.run from the checkout root."""

from __future__ import annotations

import argparse
import json
import logging
import os
import secrets
import shutil
import subprocess
import tempfile
from dataclasses import replace
from pathlib import Path

from .prepare import build_context, prepare
from .protocol import digest, encode, verify_ticket

LOG = logging.getLogger(__name__)
DOCKER = shutil.which("docker")


def check_engine():
    if not DOCKER:
        raise SystemExit("Install Docker with the Compose plugin first.")
    if os.getenv("DOCKER_HOST") or os.getenv("BUILDKIT_HOST"):
        raise SystemExit("Use a local Docker context without host overrides.")
    endpoint = subprocess.check_output(  # noqa: S603 - fixed context inspection
        [DOCKER, "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"], text=True
    ).strip()
    if not endpoint.startswith("unix://"):
        raise SystemExit("This lab accepts a local Unix Docker socket only.")


def rehearse(compose, path):
    def probe(name):
        compose("exec", "-T", "probe", "python", "-IBu", "-m", "ops.github_app.probe", name)

    compose("up", "-d", "--wait", "--wait-timeout", "90")
    compose("stop", "verifier", "publisher")
    probe("initial")
    compose("stop", "db")
    probe("unavailable")
    compose("up", "-d", "--wait", "db", "verifier")
    probe("queued")
    compose("up", "-d", "--wait", "publisher")
    probe("published")
    compose("stop", "publisher")
    probe("revoked")
    compose("up", "-d", "--wait", "publisher")
    probe("renewed")
    # Disturb only the temporary, generated archive while the PR is otherwise eligible.
    archive = path / "objects"
    saved = {p: p.read_bytes() for p in archive.iterdir() if p.is_file()}
    if len(saved) != 4 or any(b"ORD-17" in data for data in saved.values()):
        raise RuntimeError("unexpected_archive")
    try:
        for file in saved:
            file.write_bytes(b"corrupt")
        probe("corrupt")
    finally:
        for file, original in saved.items():
            file.write_bytes(original)
    compose("stop", "forge")
    probe("disconnected")
    compose("up", "-d", "--wait", "forge")
    probe("finish")
    compose("down", "--timeout", "5")
    compose("up", "-d", "--wait", "--wait-timeout", "90")
    probe("replay")
    raw = compose(
        "exec", "-T", "probe", "python", "-IB", "-m", "ops.github_app.probe", "proof", output=True
    )
    return json.loads(raw)


def confirm_receipt(repository, scope, merge_public, expected, proof):
    """Verify the durable Git marker against the host pins, independently of probe output."""
    from tests.support.committed_project import git

    marker = json.loads(git(repository, "cat-file", "blob", "refs/lab/receipt"))
    if (
        git(repository, "rev-parse", "refs/heads/main") != scope["head"]
        or encode(marker["proof"]) != encode(proof)
        or proof["receipt"] != expected
    ):
        raise ValueError("unrelated_receipt")
    signed_scope = {**scope, "operation": "merge", "proof": digest(encode(proof))}
    # This verifies the historical outcome only. It never grants a new merge.
    verify_ticket(merge_public, signed_scope, proof, marker["permit"], now=marker["accepted_at"])


def close_assignment(scenario, trial, proof):
    """Deliver the durable pre-merge observation to the original disposable coordinator."""
    from beadloom.application.work.acceptance import Check, ProtectedHead
    from beadloom.application.work.publication import external_gate
    from beadloom.application.work.role_model import Complete

    result = proof["result"]
    remote = ProtectedHead(
        result["base"], result["candidate"], tuple(Check(**c) for c in result["checks"])
    )
    if proof["generation"] != 2 or remote.candidate != trial.cert.candidate:
        raise RuntimeError("unrelated_receipt")
    controls = scenario.rig.controls
    controls.binding = replace(
        controls.binding, verifier=trial.binding.verifier, check=trial.binding.check
    )
    scenario.channel = external_gate(controls.root, trial.vault)
    scenario.remote = remote
    coordinator = scenario.coordinator()
    # The generic test rig has two synthetic checks. Pin the nine lab issuers instead.
    target = replace(
        coordinator.controls.integration(),
        required=tuple(trial.verifier().policy.required().items()),
    )
    coordinator.controls = replace(coordinator.controls, integration=lambda: target)
    view = coordinator.inspect()
    cmd = Complete(remote.candidate)
    answer = coordinator.apply(view, cmd, "local-merge")
    if coordinator.apply(view, cmd, "local-merge") != answer or coordinator.inspect().actions:
        raise RuntimeError("non_idempotent_close")
    if sum(str(row).count("WORK COMPLETE") for row in scenario.project.tracker.read()) != 1:
        raise RuntimeError("missing_completion_marker")
    LOG.info("PASS coordinator closed ORD-17 exactly once")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--keep", action="store_true", help="Keep this isolated project for inspection."
    )
    opts = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    check_engine()
    project = "bl545-" + secrets.token_hex(6)
    path = Path(tempfile.mkdtemp(prefix=project + "-")).resolve()
    # mkdtemp suffixes may contain characters not permitted by Compose.
    path = path / project
    path.mkdir(mode=0o700)
    LOG.info("Private lab %s", path)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("COMPOSE_", "LAB_"))}

    def compose(*args, output=False):
        return subprocess.run(  # noqa: S603 - fixed commands for the private Compose project
            [DOCKER, "compose", "-p", project, "-f", "compose.yaml", *args],
            cwd=path,
            env=env,
            stdout=subprocess.PIPE if output else None,
            check=True,
        ).stdout

    up = False
    try:
        scenario, trial, scope, merge_public = prepare(path)
        build_context(path / "build")
        subprocess.run(  # noqa: S603 - trusted, allowlisted build context
            [DOCKER, "build", "-t", project + ":local", "build"], cwd=path, env=env, check=True
        )
        compose("config", "--quiet")
        up = True
        proof = rehearse(compose, path)
        confirm_receipt(
            path / "forge-state/git",
            scope,
            merge_public,
            trial.verifier().verify()["external_id"],
            proof,
        )
        close_assignment(scenario, trial, proof)
    finally:
        if not opts.keep:
            if up:
                compose("down", "--volumes", "--timeout", "5")
            shutil.rmtree(path.parent)
        else:
            LOG.info("Kept disposable lab in %s", path)


if __name__ == "__main__":
    main()
