"""Local operator tool. Never copy the signing key or its passphrase to the verifier."""

from __future__ import annotations

import getpass
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from . import primary as p
from .events import PRIMARY
from .ledger import seal
from .package import _write


def create(home: Path) -> None:
    key = Ed25519PrivateKey.generate()
    password = getpass.getpass("Новая парольная фраза ключа владельца: ")
    p.require(len(password) >= 12 and password == getpass.getpass("Повторите фразу: "), "password")
    protected = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.BestAvailableEncryption(password.encode()),
    )
    with (home / "owner.pem").open("xb") as stream:
        stream.write(protected)
    _write(
        home / "owner.json",
        {
            "authority": key.public_key().public_bytes_raw().hex(),
            "key": Fernet.generate_key().decode(),
        },
    )


def prepare(scope, review, work, version, active, *, now, policy=p.POLICY):
    from .config_transition import CHANGE, TRANSITION

    p.require(
        set(scope)
        == {"number", "head", "base", "branch", "files", "tree", "merge_tree", "run", "attempt"},
        "unknown_scope",
    )
    return {
        **scope,
        "review": review,
        "work": work,
        "issued": now,
        "expires": now + 72 * 3600,
        "version": version,
        "active": active,
        "policy": policy,
        **({"change": CHANGE} if policy == TRANSITION else {}),
        "repository": p.RID,
        "app": p.APP,
        "installation": p.INSTALLATION,
    }


def _private(home, operator):
    key = serialization.load_pem_private_key(
        (home / "owner.pem").read_bytes(),
        password=getpass.getpass("Парольная фраза ключа владельца: ").encode(),
    )
    p.require(
        isinstance(key, Ed25519PrivateKey)
        and key.public_key().public_bytes_raw().hex() == operator["authority"],
        "wrong_key",
    )
    return key


def _get(suffix):
    gh = shutil.which("gh")
    if not gh or not Path(gh).is_absolute():
        raise RuntimeError("absolute_gh_required")
    raw = subprocess.check_output(  # noqa: S603
        [gh, "api", f"repos/{p.REPO}{suffix}"], timeout=30
    )
    return json.loads(raw)


def _state(output, packet):
    raw = p.canonical(packet)
    if output.exists():
        p.require(not output.is_symlink() and output.read_bytes() == raw, "different_config_state")
    else:
        _write(output, packet)
    sys.stdout.write(f"policy={packet['claims']['policy']}\n")
    sys.stdout.write(f"config_sha256={hashlib.sha256(raw).hexdigest()}\n")


def _promote(home, staging, order, output):
    from .config_transition import promote

    folder = Path(staging)
    p.require(
        folder.resolve() == folder
        and folder.stat().st_mode & 0o077 == 0
        and folder.stat().st_uid == os.geteuid(),
        "private_directory_required",
    )
    cfg = json.loads((folder / "main.json").read_bytes())
    cfg.update(mode_file=str(folder / "mode"), inbox=str(folder))
    packet = json.loads(Path(order).read_bytes())
    operator = json.loads((home / "owner.json").read_bytes())
    p.require(
        operator.get("receipt_public") and cfg.get("receipt_public") == operator["receipt_public"],
        "unknown_receipt_issuer",
    )
    key = _private(home, operator)
    state = promote(_get, cfg, packet, key)
    sys.stdout.write(json.dumps(state["claims"], indent=2) + "\n")
    phrase = f"PROMOTE {state['claims']['squash']}"
    p.require(input(f"Для подтверждения введите {phrase}: ").strip() == phrase, "cancelled")
    _state(Path(output), state)


def main():
    from .config_transition import PROMOTED, STATE, TRANSITION, permit, verify_pair

    os.umask(0o077)
    action, folder, *args = sys.argv[1:]
    p.require(
        PRIMARY and (action == "snapshot" or sys.stdin.isatty()), "primary_terminal_required"
    )
    home = Path(folder)
    p.require(
        home.resolve() == home and home.is_dir() and home.stat().st_mode & 0o077 == 0,
        "private_directory_required",
    )
    if action == "create":
        create(home)
        return
    if action == "snapshot":
        from .production import current, facts

        number, output = args
        pr_number = int(number)
        p.require(pr_number > 0, "positive_pr_required")
        pr = current(_get, pr_number)
        p.require(pr is not None, "open_pr_required")
        _write(Path(output), facts(_get, pr))
        return
    if action == "promote-config":
        _promote(home, *args)
        return
    profiles = {
        "approve": p.POLICY,
        "revoke": p.POLICY,
        "approve-config": TRANSITION,
        "approve-promoted": PROMOTED,
    }
    p.require(action in profiles, "unknown_action")
    profile = profiles[action]
    scope_file, review_file, work, version, output = args
    inputs = json.loads(Path(scope_file).read_bytes())
    review = json.loads(Path(review_file).read_bytes())
    operator = json.loads((home / "owner.json").read_bytes())
    reviewers = json.loads((home / "reviewers.json").read_bytes())
    if profile != p.POLICY:
        from .production import current, facts

        number = inputs["number"]
        p.require(type(number) is int and number > 0, "positive_pr_required")
        pr = current(_get, number)
        p.require(pr and p.canonical(facts(_get, pr)) == p.canonical(inputs), "candidate_changed")
        p.require(p.protection(_get("/branches/main/protection")) == 9, "missing_checks")
        verify_pair(_get, profile, inputs)
    now = int(time.time())
    data = prepare(inputs, review, work, int(version), action != "revoke", now=now, policy=profile)
    p.scope(data)
    if data["active"]:
        p.authorize(data, inputs, operator["authority"], reviewers, now=now, policy=profile)
    sys.stdout.write(f"Beadloom · {p.REPO} · {work}\n")
    sys.stdout.write(json.dumps(data, indent=2, ensure_ascii=True) + "\n")
    sys.stdout.write(
        "Подпись действует 72 часа. Новый коммит, база или попытка CI требуют новой подписи.\n"
        "Подпись не выполняет слияние.\n"
    )
    phrase = f"{action.upper()} {data['number']} {data['head'][:8]}"
    p.require(input(f"Для подтверждения введите {phrase}: ").strip() == phrase, "cancelled")
    private = _private(home, operator)
    p.require(now <= int(time.time()) < data["expires"], "expired")
    envelope = seal(data, operator["key"], private.private_bytes_raw().hex())
    _write(Path(output), envelope)
    if profile == TRANSITION:
        _state(Path(output).with_name(STATE), permit(private, data, p.canonical(envelope)))
    sys.stdout.write("Подпись сохранена локально.\n")


if __name__ == "__main__":
    main()
