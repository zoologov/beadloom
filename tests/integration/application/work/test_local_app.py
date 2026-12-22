"""A public status can never replace an independently verified generation."""

from __future__ import annotations

import pytest


@pytest.mark.parametrize(
    "change",
    ["signature", "head", "base", "pull", "receipt", "epoch", "time", "future", "key", "extra"],
)
def test_scoped_attestation_rejects_substitution(change):
    from ops.github_app.protocol import attestation, keypair, verify_ticket

    private, public = keypair()
    binding = {"head": "a", "base": "b", "pull": 17, "epoch": "one"}
    current = {"generation": 1, "receipt": "proof", "active": True}
    ticket = attestation(private, binding, current, now=100)
    now = 101
    if change == "signature":
        ticket["signature"] = "00" * 64
    elif change == "key":
        public = keypair()[1]
    elif change == "time":
        now = 1000
    elif change == "future":
        now = 5
    elif change == "receipt":
        current["receipt"] = "different"
    elif change == "extra":
        ticket["claims"]["approval"] = True
    else:
        binding[change] = "different"
    with pytest.raises(ValueError):
        verify_ticket(public, binding, current, ticket, now=now)


@pytest.mark.parametrize("change", ["event", "body", "id", "key", "head"])
def test_delivery_is_bound_to_the_raw_request(change):
    from ops.github_app.protocol import delivery, webhook

    raw, headers = webhook("test", "abc", "A")
    if change == "event":
        headers["X-GitHub-Event"] = "push"
    elif change == "body":
        raw += b" "
    elif change == "id":
        headers["X-GitHub-Delivery"] = ""
    with pytest.raises(ValueError):
        delivery(
            "other" if change == "key" else "test",
            "def" if change == "head" else "abc",
            raw,
            headers,
        )


def test_coordinator_requires_the_signed_git_receipt_and_actual_head(tmp_path):
    import json

    from ops.github_app.protocol import attestation, digest, encode, keypair
    from ops.github_app.run import confirm_receipt
    from tests.support.committed_project import commit_project, git

    root = tmp_path / "lab"
    root.mkdir()
    (root / "payload").write_text("before")
    before = commit_project(root)
    (root / "payload").write_text("after")
    head = commit_project(root)
    git(root, "update-ref", "refs/heads/main", head)
    scope = {"head": head, "base": before}
    proof = {
        "receipt": "approved",
        "active": True,
        "generation": 2,
        "result": {"candidate": "git:" + head},
    }
    private, public = keypair()
    signed_scope = {**scope, "operation": "merge", "proof": digest(encode(proof))}
    permit = attestation(private, signed_scope, proof, now=100)

    def write_marker(value):
        file = root / "receipt.json"
        file.write_text(json.dumps(value))
        marker = git(root, "hash-object", "-w", file.name)
        git(root, "update-ref", "refs/lab/receipt", marker)

    write_marker({"proof": proof, "permit": permit, "accepted_at": 101})
    confirm_receipt(root / ".git", scope, public, "approved", proof)
    with pytest.raises(ValueError):
        confirm_receipt(root / ".git", scope, public, "different", proof)
    with pytest.raises(ValueError):
        confirm_receipt(root / ".git", scope, public, "approved", dict(proof, generation=3))
    with pytest.raises(ValueError):
        confirm_receipt(root / ".git", scope, keypair()[1], "approved", proof)
    git(root, "update-ref", "refs/heads/main", before)
    with pytest.raises(ValueError):
        confirm_receipt(root / ".git", scope, public, "approved", proof)
