"""Exercise review → test → dev with a real, throwaway tracker."""

from __future__ import annotations

import json
import shutil
from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support.bd_rig import a_bd_rig, bd_in

if TYPE_CHECKING:
    from pathlib import Path


def _assignment(rig: Path, role: str, actor: str, *blockers: str) -> str:
    created = bd_in(
        rig,
        "create",
        "Check rounding",
        "--description",
        f"Billing\nrole: {role}",
        "--assignee",
        actor,
        "--json",
        *(["--deps", ",".join(blockers)] if blockers else []),
    )
    assert created.returncode == 0, created.stderr
    return str(json.loads(created.stdout)["id"])


@pytest.mark.skipif(not shutil.which("bd"), reason="requires the bd executable")
def test_release_follows_blocking_edges_and_keeps_other_comments_private(tmp_path: Path) -> None:
    rig = a_bd_rig(tmp_path)
    one = _assignment(rig, "dev", "Pat")
    two = _assignment(rig, "dev", "Robin")
    test = _assignment(rig, "test", "Sam", one, two)
    review = _assignment(rig, "review", "Lee", test)
    added = bd_in(rig, "comments", "add", one, "REVIEW PASSED: unrelated account")
    assert added.returncode == 0, added.stderr
    args = ["review-brief", review, "--release", "--json", "--project", str(rig)]
    withheld = CliRunner().invoke(main, args)
    assert withheld.exit_code == 3, withheld.output
    assert "unrelated account" not in withheld.output

    added = bd_in(rig, "comments", "add", review, "REVIEW ISSUES: missing case", "-a", "Lee")
    assert added.returncode == 0, added.stderr
    released = CliRunner().invoke(main, args)
    assert released.exit_code == 0, released.output
    assert "unrelated account" not in released.output
    payload = json.loads(released.stdout)
    assert payload["latest_verdict_marker"] == "REVIEW ISSUES"
    assert payload["latest_verdict_author"] == "Lee"
    assert {row["bead_id"] for row in payload["reviewed_assignments"]} == {one, two, test}
    assert len(payload["released"]) == 1
