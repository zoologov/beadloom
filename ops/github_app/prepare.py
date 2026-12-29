"""Generate one disposable ORD-17 project outside the checkout. Never use a real token."""

from __future__ import annotations

import json
import os
import secrets
import shutil
from dataclasses import asdict, replace
from pathlib import Path

from cryptography.fernet import Fernet

from .protocol import digest, encode, keypair

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROLES = ("receiver", "evidence", "verifier", "publisher", "gate", "integration", "probe")


def _secret():
    return secrets.token_hex(32)


def build_context(path):
    """Only trusted source and the pinned dependency recipe reach the Docker builder."""
    path.mkdir(mode=0o700)
    shutil.copyfile(HERE / "Dockerfile", path / "Dockerfile")
    shutil.copytree(
        ROOT / "src/beadloom",
        path / "src/beadloom",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    app = path / "ops/github_app"
    app.mkdir(parents=True)
    for name in ("__init__", "protocol", "common", "service", "forge", "checks", "probe"):
        shutil.copyfile(HERE / (name + ".py"), app / (name + ".py"))


def prepare(path):
    from tests.support.committed_project import git
    from tests.support.independent_verifier import Trial, candidate_scenario

    os.umask(0o077)
    uid, gid = os.getuid() or 10101, os.getgid() or 10101
    scenario = candidate_scenario(path / "writer")
    owner = scenario.coordinator()
    trial = Trial(path, (scenario.rig.controls.root, owner.controls.binding, owner.certificate()))
    if (trial.root / ".beads").exists() or git(trial.root, "ls-files", ".beads"):
        raise ValueError("unexpected_live_data")
    for folder in ("objects", "forge-state", "private/database"):
        (path / folder).mkdir(mode=0o700, parents=True)
    shutil.copyfile(HERE / "compose.yaml", path / "compose.yaml")
    credentials = {role: _secret() for role in (*ROLES, "forge")}
    sql = "".join(
        f"CREATE ROLE {role} LOGIN PASSWORD '{secret}';\n" for role, secret in credentials.items()
    ) + (HERE / "schema.sql").read_text(encoding="utf-8")
    database = path / "private/database"
    (database / "init.sql").write_text(sql, encoding="utf-8")
    (database / "admin").write_text(_secret(), encoding="ascii")
    # Only postgres gets this read-only directory under its own container UID.
    database.chmod(0o755)
    for file in database.iterdir():
        file.chmod(0o444)
    private, public = keypair()
    merge_private, merge_public = keypair()
    encryption = Fernet.generate_key().decode()
    channels = {
        k: _secret()
        for k in (
            "hook",
            "writer",
            "review",
            "read",
            "publish",
            "ci",
            "merge",
            "control",
            "request",
        )
    }
    tokens = {
        "verifier": "read",
        "publisher": "publish",
        "integration": "merge",
        "gate": "ci",
        "probe": "control",
    }
    settings = asdict(trial.binding)
    settings.pop("root")
    settings.pop("workspace")
    policy = asdict(trial.verifier().policy)
    scope = dict(
        repository=42,
        pull=17,
        installation=314,
        head=trial.cert.candidate[4:],
        base=trial.cert.base[4:],
        epoch=trial.cert.epoch,
        policy=trial.cert.policy,
        check=policy["check"],
        app=policy["app_id"],
    )
    config = {role: dict(role=role, db=credentials[role], scope=scope) for role in ROLES}
    config["receiver"].update(hook=channels["hook"])
    config["forge"] = dict(
        role="forge",
        db=credentials["forge"],
        merge_public=merge_public,
        scope=scope,
        public=public,
        tokens={name: channels[name] for name in ("read", "publish", "ci", "merge", "control")},
    )
    config["evidence"].update(
        writer=channels["writer"],
        review=channels["review"],
        encryption=encryption,
        approved={},
        certificates={},
    )
    config["verifier"].update(private=private)
    config["integration"].update(merge_private=merge_private)
    config["probe"].update(
        documents={}, **{k: channels[k] for k in ("writer", "review", "hook", "request")}
    )
    for generation in (1, 2):
        # The test authority supplies expected values separately from the writer upload.
        cert = replace(trial.cert, sequence=trial.cert.sequence + generation - 2)
        approved = dict(trial.approved, sequence=cert.sequence, fingerprint=cert.fingerprint)
        current = {"target": approved, "witnesses": trial.proofs}
        config["probe"]["documents"][generation] = {
            "certificate": asdict(cert),
            "current": current,
        }
        config["evidence"]["approved"][generation] = digest(encode(current))
        config["evidence"]["certificates"][generation] = cert.fingerprint.removeprefix("sha256:")
    for role, name in tokens.items():
        config[role].update(forge=channels[name], public=public)
    for role in ("verifier", "integration"):
        config[role].update(binding=settings, policy=policy, encryption=encryption)
    for role in ("integration", "gate"):
        config[role].update(request=channels["request"])
    for role, data in config.items():
        folder = path / "private" / role
        folder.mkdir(mode=0o700)
        (folder / "config.json").write_bytes(encode(data))
    forge = path / "private/forge"
    git(trial.root, "bundle", "create", str(forge / "repo.bundle"), "HEAD")
    (forge / "api.json").write_bytes(encode(vars(trial.api)))
    if os.getuid() == 0:
        for folder in [
            path / "objects",
            path / "forge-state",
            *(path / "private" / r for r in config),
        ]:
            for item in (folder, *folder.iterdir()):
                os.chown(item, uid, gid)
    (path / ".env").write_text(
        f"LAB_UID={uid}\nLAB_GID={gid}\nLAB_IMAGE={path.name}:local\n", encoding="ascii"
    )
    (path / "manifest.json").write_text(
        json.dumps({"project": path.name, "scope": scope}, indent=2), encoding="utf-8"
    )
    return scenario, trial, scope, merge_public
