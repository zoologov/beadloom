"""Prepare an explicit transition-period order on the owner workstation only."""
# beadloom:component=work-flow

from __future__ import annotations

import getpass
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from cryptography.hazmat.primitives import serialization

from . import config_transition as config
from . import handoff
from . import primary as p
from .integration import Merger, consent, sign
from .merge_host import _disabled, nine, target
from .package import _write


def prepare(get, cfg, proof):
    p.require(cfg["branch"] == "main" and cfg["mode"] == "owner-review-v1", "transition_only")
    boundary = target("main", cfg["ruleset"]["id"])
    subject = Merger(Path.cwd(), boundary, get, _disabled, cfg["ruleset"]).candidate(
        proof["scope"]["number"]
    )
    nine(get, subject, proof)
    current = handoff.read(cfg, subject["number"], now=int(time.time()))
    p.require(
        p.canonical(handoff.stable(current)) == p.canonical(handoff.stable(proof)),
        "handoff_changed",
    )
    intent = {"candidate": subject, "proof": handoff.stable(proof)}
    if proof["policy"] == config.TRANSITION:
        intent["receipt_public"] = cfg["receipt_public"]
    return intent


def main():
    os.umask(0o077)
    p.require(sys.stdin.isatty(), "interactive_owner_required")
    vault, staging, number, output = sys.argv[1:]
    folder, home = Path(staging), Path(vault)
    for path in (folder, home):
        p.require(
            path.resolve() == path
            and path.stat().st_mode & 0o077 == 0
            and path.stat().st_uid == os.geteuid(),
            "unsafe_folder",
        )
    cfg = json.loads((folder / "main.json").read_bytes())
    cfg.update(handoff=str(folder), inbox=str(folder), mode_file=str(folder / "mode"))
    operator = json.loads((home / "owner.json").read_bytes())
    if cfg.get("policy") in (config.TRANSITION, config.PROMOTED):
        p.require(
            operator.get("receipt_public")
            and cfg.get("receipt_public") == operator["receipt_public"],
            "unknown_receipt_issuer",
        )
    p.require(
        cfg["owner"] == operator["authority"]
        and cfg["check_key"]
        == json.loads((home / "services/publisher.json").read_bytes())["public"],
        "unknown_signer",
    )
    gh = shutil.which("gh")
    if not gh or not Path(gh).is_absolute():
        raise RuntimeError("absolute_gh_required")

    def get(path):
        return json.loads(
            subprocess.check_output(  # noqa: S603
                [gh, "api", f"repos/{p.REPO}{path}"], timeout=15
            )
        )

    proof = handoff.read(cfg, int(number), now=int(time.time()))
    intent = prepare(get, cfg, proof)
    label = f"MERGE {number} {intent['candidate']['head'][:8]}"
    sys.stdout.write(json.dumps(intent, indent=2, ensure_ascii=True) + "\n")
    p.require(input(f"Одно слияние в main. Введите {label}: ").strip() == label, "cancelled")
    private = serialization.load_pem_private_key(
        (home / "owner.pem").read_bytes(),
        password=getpass.getpass("Парольная фраза владельца: ").encode(),
    )
    # Interactive review may outlast a check run. Pin the same nine at signing.
    nine(get, intent["candidate"], intent["proof"])
    now = int(time.time())
    proof = handoff.read(cfg, int(number), now=now)
    p.require(
        p.canonical(handoff.stable(proof)) == p.canonical(intent["proof"]), "handoff_changed"
    )
    packet = sign(private, intent, issued=now, expires=now + 1800)
    consent(packet, intent, cfg["owner"], now=now)
    p.require(now <= int(time.time()) < proof["expires"], "handoff_expired")
    _write(Path(output), packet)


if __name__ == "__main__":
    main()
