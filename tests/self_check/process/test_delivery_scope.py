"""Regression cases for the detached 10.0.0 scope check on local Git objects."""

# beadloom:feature=ci-gate
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from typing import TYPE_CHECKING, Any

import pytest
from ops.delivery import check_delivery_scope as delivery

from tests.support.committed_project import commit_project, git
from tests.support.package_under_test import SHIPPED_FROM

if TYPE_CHECKING:
    from pathlib import Path

VERSION = "src/beadloom/__init__.py"
SURFACE = "src/beadloom/doc_sync/surface.py"
EXTRA = "src/beadloom/doc_sync/another.py"
GRAPH_NODE = ".beadloom/_graph/doc-sync.yml"
ORIGINAL_SIGNATURE = '''\
    Returns ``""`` when the file is absent or empty/invalid YAML. Otherwise the
    parsed mapping is re-serialized with sorted keys, so comments, key order and
    whitespace do not move the signature — only the effective config does.
    """
    flow_path = project_root / ".beadloom" / "flow.yml"
    if not flow_path.is_file():
        return ""
    try:
        data = yaml.safe_load(flow_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return ""
    if data is None:
        return ""
    canonical = yaml.safe_dump(data, sort_keys=True, default_flow_style=False)
'''


@pytest.fixture()
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Substitute only the fixture commit ID. All four file digests stay pinned."""
    for key in list(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "")
    template = tmp_path / "empty"
    template.mkdir()
    monkeypatch.setenv("GIT_TEMPLATE_DIR", str(template))
    root = tmp_path / "candidate"
    (root / delivery.GRAPH).mkdir(parents=True)
    for declaration in (SHIPPED_FROM / delivery.GRAPH).glob("*.yml"):
        shutil.copyfile(declaration, root / delivery.GRAPH / declaration.name)
    for name in (VERSION, SURFACE, delivery.RFC):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SHIPPED_FROM / name, root / name)
    original = (root / VERSION).read_bytes().replace(b"10.0.0", b"9.0.0")
    (root / VERSION).write_bytes(original)
    text = (root / SURFACE).read_text(encoding="utf-8")
    start = text.index("    Returns", text.index("def flow_signature("))
    end = text.index("    return _digest(canonical)", start)
    (root / SURFACE).write_text(text[:start] + ORIGINAL_SIGNATURE + text[end:], encoding="utf-8")
    monkeypatch.setattr(delivery, "BASE", commit_project(root))
    for name in (VERSION, SURFACE):
        shutil.copyfile(SHIPPED_FROM / name, root / name)
    return root


def _check(repo: Path, head: str | None = None) -> dict[str, Any]:
    return delivery.check(SHIPPED_FROM, repo, delivery.BASE, head)


def test_commit_ignores_checkout_index_and_environment(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (repo / "extra file\nwith newline").write_bytes(b"unowned")
    head = commit_project(repo)
    (repo / VERSION).write_bytes(b"other")
    git(repo, "add", VERSION)
    monkeypatch.setenv("GIT_DIR", str(repo / "missing"))
    report = _check(repo, head)
    assert report["head"] == head
    assert report["unowned"] == ["extra file\nwith newline"]
    assert report["status"] == "scope_pass"
    assert report["publication_authorized"] is False
    assert _check(repo)["blocked"]


@pytest.mark.parametrize("path", [VERSION, SURFACE, delivery.RFC, GRAPH_NODE])
@pytest.mark.parametrize("change", ["delete", "tamper", "executable"])
def test_any_drift_blocks_the_whole_pair(repo: Path, path: str, change: str) -> None:
    target = repo / path
    if change == "delete":
        target.unlink()
    elif change == "tamper":
        target.write_bytes(target.read_bytes() + b"\n")
    else:
        target.chmod(0o755)
    report = _check(repo, commit_project(repo))
    assert report["status"] == "blocked"
    assert report["verified_deltas"] == []
    assert report["raw_findings"] == report["remaining_findings"]


@pytest.mark.parametrize("path", [VERSION, SURFACE])
def test_bad_original_even_with_approved_proposal(
    repo: Path, path: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    (repo / path).write_bytes(b"wrong baseline")
    monkeypatch.setattr(delivery, "BASE", commit_project(repo))
    for name in (VERSION, SURFACE):
        shutil.copyfile(SHIPPED_FROM / name, repo / name)
    report = _check(repo, commit_project(repo))
    assert report["blocked"]
    assert report["verified_deltas"] == []


def test_preview_sees_new_and_staged_files_without_clean_filters(repo: Path) -> None:
    (repo / EXTRA).write_bytes(b"outside")
    new = "src/beadloom/adjacent.py"
    (repo / new).write_bytes(b"new")
    git(repo, "add", new)
    (repo / ".gitattributes").write_bytes(b"*.py filter=disabled\n")
    git(repo, "config", "filter.disabled.clean", "false")
    git(repo, "config", "filter.disabled.required", "true")
    report = _check(repo)
    assert report["status"] == "blocked"
    assert {row["path"] for row in report["remaining_findings"]} == {new, EXTRA}
    (repo / EXTRA).unlink()
    (repo / new).unlink()
    assert _check(repo)["status"] == "preview"


def test_rename_checks_deleted_and_added_side(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (repo / EXTRA).write_bytes(b"outside")
    git(repo, "add", EXTRA)
    git(repo, "-c", "user.name=Test", "-c", "user.email=t@example.invalid", "commit", "-qm", "a")
    monkeypatch.setattr(delivery, "BASE", git(repo, "rev-parse", "HEAD"))
    (repo / EXTRA).rename(repo / "moved")
    report = _check(repo, commit_project(repo))
    assert [row["path"] for row in report["remaining_findings"]] == [EXTRA]
    assert report["unowned"] == ["moved"]


def test_symlink_with_matching_bytes_is_never_an_input(repo: Path) -> None:
    target = repo / SURFACE
    target.unlink()
    target.symlink_to(SHIPPED_FROM / SURFACE)
    for head in (None, commit_project(repo)):
        with pytest.raises(ValueError, match="regular"):
            _check(repo, head)


def test_rejects_bad_revision_and_root(repo: Path) -> None:
    head = commit_project(repo)
    for rev in ("HEAD", head[:-1], head + "^", git(repo, "rev-parse", "HEAD^{tree}")):
        with pytest.raises(ValueError):
            _check(repo, rev)
    with pytest.raises(ValueError):
        _check(repo / "src", head)
    for reference in (repo, repo / "src"):
        with pytest.raises(ValueError, match="separate"):
            delivery.check(reference, repo, delivery.BASE, head)
    git(repo, "replace", head, delivery.BASE)
    with pytest.raises(ValueError, match="replace"):
        _check(repo, head)


def test_cli_rejects_an_unreviewed_base_even_when_it_has_the_right_bytes(repo: Path) -> None:
    command = [
        sys.executable,
        "-I",
        "-B",
        str(SHIPPED_FROM / "ops/delivery/check_delivery_scope.py"),
        "--reference",
        str(SHIPPED_FROM),
        "--repo",
        str(repo),
        "--base",
        delivery.BASE,
        "--head",
        commit_project(repo),
    ]
    result = subprocess.run(command, cwd=repo, capture_output=True, timeout=30)  # noqa: S603
    assert result.returncode == 1
    assert "base" in json.loads(result.stdout)["error"]


def test_unrelated_commit_with_matching_tree_does_not_count(repo: Path) -> None:
    head = commit_project(repo)
    orphan = git(
        repo,
        "-c",
        "user.name=Test",
        "-c",
        "user.email=t@example.invalid",
        "commit-tree",
        git(repo, "rev-parse", head + "^{tree}"),
        "-m",
        "unrelated",
    )
    with pytest.raises(ValueError, match="merge-base"):
        _check(repo, orphan)


def test_matching_one_file_does_not_waive_the_other(repo: Path) -> None:
    git(repo, "restore", SURFACE)
    report = _check(repo, commit_project(repo))
    assert report["blocked"]
    assert report["verified_deltas"] == []
    assert [row["path"] for row in report["remaining_findings"]] == [VERSION]


def test_preview_rejects_replaced_directories_and_dangling_links(repo: Path) -> None:
    target = (repo / SURFACE).parent
    moved = repo.parent / "moved"
    target.rename(moved)
    target.symlink_to(moved, target_is_directory=True)
    with pytest.raises(ValueError, match="regular"):
        _check(repo)
    target.unlink()
    moved.rename(target)
    version = repo / VERSION
    version.unlink()
    version.symlink_to(repo / "missing")
    with pytest.raises(ValueError, match="regular"):
        _check(repo)


def test_ignored_new_graph_declaration_is_visible_to_preview(repo: Path) -> None:
    (repo / ".gitignore").write_bytes(b"added.yml\n")
    (repo / delivery.GRAPH / "added.yml").write_bytes(b"nodes: []\n")
    assert _check(repo)["blocked"]


def test_a_changed_reference_cannot_authorize_the_same_changed_candidate(repo: Path) -> None:
    other = repo.parent / "separate"
    shutil.copytree(repo / delivery.GRAPH, other / delivery.GRAPH)
    (other / delivery.RFC).parent.mkdir(parents=True)
    for path in (repo, other):
        (path / delivery.RFC).write_bytes(b"# No decisions\n")
    with pytest.raises(ValueError, match="reference RFC"):
        delivery.check(other, repo, delivery.BASE, commit_project(repo))


def test_a_missing_original_owner_blocks_the_addendum(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from beadloom.application.impact.boundary import GraphBoundary, Ownership

    owner = GraphBoundary.owner_of

    def missing(self: GraphBoundary, path: str) -> Ownership:
        if path == SURFACE:
            return Ownership(None, None)
        return owner(self, path)

    monkeypatch.setattr(GraphBoundary, "owner_of", missing)
    report = _check(repo, commit_project(repo))
    assert report["unowned"] == [SURFACE]
    assert report["blocked"]
    assert report["verified_deltas"] == []


def test_local_settings_cannot_enter_either_inventory(repo: Path) -> None:
    name = ".claude/settings.local.json"
    (repo / name).write_bytes(b"fixture")
    git(repo, "add", "-f", name)
    head = commit_project(repo)
    for revision in (None, head):
        with pytest.raises(ValueError, match="local settings"):
            _check(repo, revision)


def test_preview_never_needs_bytes_of_an_unknown_new_file(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    note = repo / "personal-notes"
    note.write_bytes(b"fixture")
    original = type(note).read_bytes

    def read(path: Path) -> bytes:
        assert path != note
        return original(path)

    monkeypatch.setattr(type(note), "read_bytes", read)
    assert _check(repo)["unowned"] == [note.name]


def test_ignore_local_graph_cache_but_reject_its_inclusion(repo: Path) -> None:
    name = ".beadloom/_graph/index.db"
    (repo / name).write_bytes(b"fixture")
    (repo / ".gitignore").write_bytes(b"*.db\n")
    assert _check(repo)["status"] == "preview"
    git(repo, "add", "-f", name)
    for revision in (None, commit_project(repo)):
        with pytest.raises(ValueError, match="database"):
            _check(repo, revision)


def _install_test_decision(pin, measured):
    decision = {
        "manifest_sha256": measured["manifest_sha256"],
        "owner_decision": hashlib.sha256(b"fixture scope decision").hexdigest(),
        "independent_review": hashlib.sha256(b"independent fixture review").hexdigest(),
        "dispositions": {
            name: hashlib.sha256(("reviewed " + name).encode()).hexdigest()
            for name in (measured["unowned"] + [item["path"] for item in measured["raw_findings"]])
        },
    }
    pin.write_text(json.dumps(decision), encoding="utf-8")
    pin.chmod(0o400)
    return decision


def _release_fixture(repo, tmp_path, monkeypatch):
    """Use a real two-parent tree and the original graph, without granting live authority."""
    from ops.delivery import check_release_scope as release

    for key in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{key}_NAME", "Fixture")
        monkeypatch.setenv(f"GIT_{key}_EMAIL", "fixture@example.invalid")
    paths = (
        "src/beadloom/application/reindex/full.py",
        "src/beadloom/site_scaffold/e2e/support/hoverGraph.js",
    )
    for name in paths:
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_bytes(b"fixture")
    (repo / "unowned.md").write_bytes(b"review me")
    head = commit_project(repo)
    tree = git(repo, "rev-parse", head + "^{tree}")
    merge = git(repo, "commit-tree", tree, "-p", delivery.BASE, "-p", head, "-m", "temporary")
    pin = tmp_path / "trusted" / "approved-scope.json"
    pin.parent.mkdir(mode=0o700)
    monkeypatch.setattr(release, "APPROVAL", pin)
    monkeypatch.setattr(release, "LINEAGE", head)
    # Substitute only the supplemental byte commitment for the two synthetic paths.
    expected = [
        [
            paths[0],
            "reindex",
            "application",
            "100644",
            None,
            hashlib.sha256(b"fixture").hexdigest(),
        ],
        [
            paths[1],
            "vitepress-site",
            "vitepress-site",
            "100644",
            None,
            hashlib.sha256(b"fixture").hexdigest(),
        ],
    ]
    monkeypatch.setattr(release, "SUPPLEMENT_SHA", delivery._digest(expected))
    return (
        release,
        pin,
        {
            "reference": SHIPPED_FROM,
            "repo": repo,
            "base": delivery.BASE,
            "head": head,
            "run": 51,
            "attempt": 2,
            "merge": merge,
        },
    )


def test_release_scope_preserves_the_original_refusal(repo, tmp_path, monkeypatch):
    release, pin, inputs = _release_fixture(repo, tmp_path, monkeypatch)
    before = _check(repo, inputs["head"])
    assert before["status"] == "blocked" and len(before["remaining_findings"]) == 2
    measured = release.check(**inputs, inspect=True)
    assert measured["status"] == "review_required" and measured["blocked"]
    assert measured["raw_report"] == before
    assert measured["unowned"] == ["unowned.md"]
    with pytest.raises((OSError, ValueError)):
        release.check(**inputs)
    decision = _install_test_decision(pin, measured)
    assert "unowned.md" in decision["dispositions"]
    final = release.check(**inputs)
    assert final["status"] == "scope_pass" and not final["blocked"]
    assert measured["inputs"] == final["inputs"]
    assert len(final["inputs"]["installation_sources"]) == 64
    assert not final["remaining_findings"] and not final["publication_authorized"]
    assert len(final["raw_findings"]) == 4 and len(final["verified_deltas"]) == 2
    assert len(final["verified_supplements"]) == 2
    assert final["raw_report"] == _check(repo, inputs["head"]) == before
    assert release.check(**inputs, inspect=True)["blocked"]


@pytest.mark.parametrize(
    "fault",
    [
        "new-head",
        "lineage",
        "install",
        "baseline",
        "original-pair",
        "merge",
        "run",
        "attempt",
        "approval",
        "symlink",
        "local",
        "base",
        "preview",
        "unowned",
        "extra",
        "missing",
        "self",
        "duplicate",
        "owner",
        "empty",
        "mode",
        "zero",
        "bool",
    ],
)
def test_release_cannot_reuse_a_scope_decision(repo, tmp_path, monkeypatch, fault):
    release, pin, inputs = _release_fixture(repo, tmp_path, monkeypatch)
    measured = release.check(**inputs, inspect=True)
    decision = _install_test_decision(pin, measured)
    pin.chmod(0o600)
    if fault == "new-head":
        git(repo, "commit", "--allow-empty", "-qm", "identical tree")
        inputs["head"] = git(repo, "rev-parse", "HEAD")
        inputs["merge"] = git(
            repo,
            "commit-tree",
            git(repo, "rev-parse", "HEAD^{tree}"),
            "-p",
            delivery.BASE,
            "-p",
            inputs["head"],
            "-m",
            "changed",
        )
    elif fault in ("attempt", "run"):
        inputs[fault] += 1
    elif fault == "merge":
        inputs["merge"] = inputs["head"]
    elif fault in ("unowned", "extra", "missing", "self", "owner", "empty"):
        if fault == "unowned":
            decision["dispositions"].pop("unowned.md")
        if fault == "missing":
            decision["dispositions"].pop("src/beadloom/application/reindex/full.py")
        if fault == "extra":
            decision["dispositions"]["additional.py"] = "untested"
        if fault == "self":
            decision["independent_review"] = decision["owner_decision"]
        if fault == "owner":
            decision["owner_decision"] = " "
        if fault == "empty":
            decision["dispositions"]["unowned.md"] = ""
        pin.write_text(json.dumps(decision), encoding="utf-8")
    elif fault == "duplicate":
        pin.write_text('{"manifest_sha256": "wrong",' + json.dumps(decision)[1:], encoding="utf-8")
    elif fault == "mode":
        pin.chmod(0o666)
    elif fault == "zero":
        inputs["attempt"] = 0
    elif fault == "bool":
        inputs["attempt"] = True
    elif fault == "install":
        monkeypatch.setattr(release, "_installation", lambda: "1" * 64)
    elif fault == "baseline":
        monkeypatch.setattr(release, "BASELINE_SHA", "1" * 64)
    elif fault == "original-pair":
        decision["dispositions"].pop(SURFACE)
        pin.write_text(json.dumps(decision), encoding="utf-8")
    elif fault == "lineage":
        monkeypatch.setattr(release, "LINEAGE", inputs["merge"])
    elif fault == "approval":
        pin.write_text("0" * 64 + "\n", encoding="ascii")
    elif fault == "symlink":
        copy = pin.rename(pin.with_suffix(".prior"))
        pin.symlink_to(copy)
    elif fault == "local":
        monkeypatch.setattr(release, "APPROVAL", pin.rename(repo / "forged"))
    elif fault == "base":
        inputs["base"] = inputs["head"]
    else:
        inputs["head"] = None
    if fault not in ("mode", "local", "symlink"):
        pin.chmod(0o400)
    with pytest.raises(ValueError):
        release.check(**inputs)


@pytest.mark.parametrize("fault", ["bytes", "mode", "extra", "deleted", "pair", "graph"])
def test_changed_boundary_is_rejected_even_during_release_inspection(
    repo, tmp_path, monkeypatch, fault
):
    release, _, inputs = _release_fixture(repo, tmp_path, monkeypatch)
    target = repo / "src/beadloom/application/reindex/full.py"
    if fault == "extra":
        target.with_name("another.py").write_bytes(b"unapproved")
    elif fault == "deleted":
        target.unlink()
    elif fault == "mode":
        target.chmod(0o755)
    elif fault == "graph":
        (repo / GRAPH_NODE).write_bytes(b"tampered")
    elif fault == "pair":
        (repo / SURFACE).write_bytes(b"tampered")
    else:
        target.write_bytes(b"not the approved bytes")
    inputs["head"] = commit_project(repo)
    inputs["merge"] = git(
        repo,
        "commit-tree",
        git(repo, "rev-parse", "HEAD^{tree}"),
        "-p",
        delivery.BASE,
        "-p",
        inputs["head"],
        "-m",
        "changed",
    )
    with pytest.raises(ValueError):
        release.check(**inputs, inspect=True)
