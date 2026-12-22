"""Candidate files come from Git objects and return through a checked manifest."""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

import pytest
from tests.support.committed_project import commit_project

from beadloom.infrastructure.work_host.tree import TreeError, provision, seal

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def project(tmp_path: Path) -> tuple[Path, Path, str]:
    root, work = tmp_path / "repo", tmp_path / "scratch"
    root.mkdir()
    work.mkdir(mode=0o700)
    (root / "code").mkdir()
    file = root / "code/app"
    file.write_bytes(b"approved\x00bytes")
    file.chmod(0o755)
    (root / "private").write_text("other file", encoding="utf-8")
    (root / "link").symlink_to("private")
    revision = "git:" + commit_project(root)
    file.write_text("local edit", encoding="utf-8")
    return root, work, revision


def test_only_named_bytes_and_modes_from_the_verified_commit_are_provisioned(project) -> None:
    root, work, revision = project
    original = provision(root, work, revision, ("code/app",))
    assert (work / "code/app").read_bytes() == b"approved\x00bytes"
    assert os.access(work / "code/app", os.X_OK)
    assert not (work / ".git").exists() and not (work / "private").exists()
    assert seal(work, original, ()).changes == ()
    (work / "code/app").write_bytes(b"selected")
    (work / "code/new").write_bytes(b"added")
    result = seal(work, original, ("code/app", "code/new"))
    assert result.changes == ("code/app", "code/new")
    assert result.digest != original.digest
    assert (root / "code/app").read_text(encoding="utf-8") == "local edit"
    assert result.digest == seal(work, original, ("code/new", "code/app")).digest
    (work / "code/app").write_bytes(b"later")
    assert result.files[0].content == b"selected"


def test_a_deletion_requires_ownership_and_stays_in_the_manifest(project) -> None:
    root, work, revision = project
    original = provision(root, work, revision, ("code/app",))
    (work / "code/app").unlink()
    with pytest.raises(TreeError):
        seal(work, original, ())
    result = seal(work, original, ("code/app",))
    assert result.changes == ("code/app",) and result.files == ()


@pytest.mark.parametrize(
    "bad",
    [
        "link",
        "unknown",
        "code",
        "../private",
        ".git/HEAD",
        ".beads/issues.jsonl",
        "/outside/escape",
        "code//app",
        "code/./app",
        "code/app\\extra",
    ],
)
def test_invalid_sources_do_not_leave_partially_materialised_work(project, bad: str) -> None:
    root, work, revision = project
    with pytest.raises(TreeError):
        provision(root, work, revision, ("code/app", bad))
    assert not list(work.iterdir())


@pytest.mark.parametrize("bad", ["new", "link", "hardlink", "mode", "pipe"])
def test_unapproved_or_unsafe_outputs_cannot_be_sealed(project, bad: str) -> None:
    root, work, revision = project
    original = provision(root, work, revision, ("code/app",))
    new = work / "code/out"
    if bad == "new":
        new.write_text("other", encoding="utf-8")
    elif bad == "link":
        new.symlink_to(root / "private")
    elif bad == "hardlink":
        new.hardlink_to(work / "code/app")
    elif bad == "mode":
        (work / "code/app").chmod(0o644)
    elif bad == "pipe":
        if not hasattr(os, "mkfifo"):
            pytest.skip("This host has no named pipes")
        os.mkfifo(new)
    with pytest.raises(TreeError):
        seal(work, original, () if bad == "new" else ("code/out",))


def test_reject_an_existing_workspace_without_overwriting_it(project) -> None:
    root, work, revision = project
    sentinel = work / "sentinel"
    sentinel.write_bytes(b"preserve")
    with pytest.raises(TreeError):
        provision(root, work, revision, ("code/app",))
    assert sentinel.read_bytes() == b"preserve"
