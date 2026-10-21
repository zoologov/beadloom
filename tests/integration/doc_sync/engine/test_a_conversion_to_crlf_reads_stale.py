"""An attested LF module converted to CRLF and committed reads stale (BDL-UX #370).

BDL-083 S4. By the owner's ruling of 2026-10-21 the index and the freshness check hash a
file's bytes as stored, so a line-ending conversion is a change of content, as it is for git.
The tests beside this one convert a CRLF project to LF. This file holds the other direction,
the one an LF project meets when a checkout converts a module to CRLF and the conversion is
committed: on the S3 version (``68e8aa8d``) the check hashed the newline-translated text, the
conversion was invisible, and ``sync-check`` exited 0 with the pair ``ok``, by itself and
since the LF commit alike.

Measured on the monorepo fixture through the CLI, as an adopter runs it.
"""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support.committed_project import git
from tests.support.crlf_project import to_crlf
from tests.support.monorepo_fixture import monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The converted module, as the pairs name it.
MODULE = "backend/src/digest/sections.py"
#: A committer identity, so the commit does not depend on the machine's git configuration.
_IDENTITY = ("-c", "user.name=Test Committer", "-c", "user.email=committer@example.invalid")


def _cli(root: Path, *args: str) -> tuple[int, str]:
    result = CliRunner().invoke(main, [*args, "--project", str(root)])
    return result.exit_code, result.stdout


def _head_bytes(root: Path, rel: str) -> bytes:
    """The bytes HEAD holds for *rel*, so the test states what it committed."""
    return subprocess.run(  # noqa: S603 - fixed git arguments
        ["git", "cat-file", "blob", f"HEAD:{rel}"],  # noqa: S607 - the git on PATH
        cwd=root,
        check=True,
        capture_output=True,
    ).stdout


def _converted_after_an_attested_lf_baseline(workdir: Path) -> tuple[Path, str]:
    """The fixture indexed and checked in LF, then *MODULE* converted to CRLF and committed.

    Returns the checkout and the LF commit, the ref ``--since`` compares with.
    """
    root = monorepo_checkout(workdir)
    git(root, "config", "core.autocrlf", "false")
    assert _cli(root, "reindex", "--full")[0] == 0
    assert _cli(root, "sync-check")[0] == 0
    lf_commit = git(root, "rev-parse", "HEAD")
    module = root / MODULE
    module.write_bytes(to_crlf(module.read_bytes()))
    git(root, "add", MODULE)
    git(root, *_IDENTITY, "commit", "-q", "-m", "the sections module in CRLF")
    assert b"\r\n" in _head_bytes(root, MODULE), "the commit does not hold the CRLF bytes"
    return root, lf_commit


@pytest.mark.parametrize("since", [False, True], ids=["against-the-index", "since-the-lf-commit"])
def test_a_committed_conversion_to_crlf_reads_stale(tmp_path: Path, since: bool) -> None:
    # Arrange
    root, lf_commit = _converted_after_an_attested_lf_baseline(tmp_path)
    args = ["sync-check", "--json", *(["--since", lf_commit] if since else [])]

    # Act
    exit_code, stdout = _cli(root, *args)

    # Assert
    rows = {
        (row["code_path"], row["status"], row["reason"])
        for row in json.loads(stdout)["pairs"]
        if row.get("code_path") == MODULE
    }
    assert (exit_code, rows) == (2, {(MODULE, "stale", "hash_changed")})
