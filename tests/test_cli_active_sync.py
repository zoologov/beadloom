"""The active-sync diagnostic cannot write, export or stage workflow state."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from beadloom.services.bd_seam import BdResult, BdUnavailableError
from beadloom.services.cli import _bd_statuses_from_list, main

if TYPE_CHECKING:
    from pathlib import Path


_ACTIVE_TABLE = """\
# ACTIVE: DEMO

## Beads

| Bead | Role | Status |
|------|------|--------|
| demo-a.1 | dev | ready |
| demo-a.2 | dev | in progress |
| demo-a.3 | review | ready |

## Progress Log
- something human-authored
"""


def _write_active(project: Path, epic: str, body: str = _ACTIVE_TABLE) -> Path:
    epic_dir = project / ".claude" / "development" / "docs" / "features" / epic
    epic_dir.mkdir(parents=True)
    path = epic_dir / "ACTIVE.md"
    path.write_text(body, encoding="utf-8")
    return path


def _bd_list_json(beads: list[dict[str, object]]) -> str:
    return json.dumps(beads)


def _result_ok(stdout: str) -> BdResult:
    return BdResult(returncode=0, stdout=stdout, stderr="")


# ---------------------------------------------------------------------------
# _bd_statuses_from_list — status derivation (blocked detection)
# ---------------------------------------------------------------------------


def test_bd_statuses_open_with_no_blocker_stays_open() -> None:
    beads = [{"id": "x.1", "status": "open", "dependency_count": 0, "dependencies": []}]
    assert _bd_statuses_from_list(beads) == {"x.1": "open"}


def test_bd_statuses_open_with_open_blocker_is_blocked() -> None:
    beads = [
        {"id": "x.1", "status": "open", "dependency_count": 0, "dependencies": []},
        {
            "id": "x.2",
            "status": "open",
            "dependency_count": 1,
            "dependencies": [{"type": "blocks", "depends_on_id": "x.1"}],
        },
    ]
    assert _bd_statuses_from_list(beads) == {"x.1": "open", "x.2": "blocked"}


def test_bd_statuses_open_with_closed_blocker_stays_open() -> None:
    beads = [
        {"id": "x.1", "status": "closed", "dependency_count": 0, "dependencies": []},
        {
            "id": "x.2",
            "status": "open",
            "dependency_count": 1,
            "dependencies": [{"type": "blocks", "depends_on_id": "x.1"}],
        },
    ]
    assert _bd_statuses_from_list(beads) == {"x.1": "closed", "x.2": "open"}


def test_bd_statuses_parent_child_dep_does_not_block() -> None:
    beads = [
        {"id": "x", "status": "open", "dependency_count": 0, "dependencies": []},
        {
            "id": "x.1",
            "status": "open",
            "dependency_count": 0,
            "dependencies": [{"type": "parent-child", "depends_on_id": "x"}],
        },
    ]
    assert _bd_statuses_from_list(beads) == {"x": "open", "x.1": "open"}


# ---------------------------------------------------------------------------
# fix mode — rewrites drifted Status cells from the mocked bd statuses
# ---------------------------------------------------------------------------


def test_direct_fix_is_refused_even_on_a_drifted_table(tmp_path: Path) -> None:
    active = _write_active(tmp_path, "DEMO")
    before = active.read_bytes()
    with patch("beadloom.services.bd_seam.run_bd") as bd:
        result = CliRunner().invoke(
            main, ["active-sync", "--project", str(tmp_path), "--no-export"]
        )
    assert result.exit_code == 1 and "workflow" in result.output
    assert active.read_bytes() == before
    bd.assert_not_called()


def test_check_mode_exits_1_on_drift(tmp_path: Path) -> None:
    active = _write_active(tmp_path, "DEMO")
    before = active.read_text(encoding="utf-8")
    beads = [{"id": "demo-a.1", "status": "closed", "dependencies": []}]
    with patch(
        "beadloom.services.bd_seam.run_bd",
        return_value=_result_ok(_bd_list_json(beads)),
    ):
        result = CliRunner().invoke(main, ["active-sync", "--check", "--project", str(tmp_path)])
    assert result.exit_code == 1, result.output
    # --check must not write.
    assert active.read_text(encoding="utf-8") == before


def test_check_mode_exits_0_when_clean(tmp_path: Path) -> None:
    _write_active(tmp_path, "DEMO")
    beads = [
        {"id": "demo-a.1", "status": "open", "dependencies": []},
        {"id": "demo-a.2", "status": "in_progress", "dependencies": []},
        {"id": "demo-a.3", "status": "open", "dependencies": []},
    ]
    with patch(
        "beadloom.services.bd_seam.run_bd",
        return_value=_result_ok(_bd_list_json(beads)),
    ):
        result = CliRunner().invoke(main, ["active-sync", "--check", "--project", str(tmp_path)])
    assert result.exit_code == 0, result.output


def test_json_output_shape(tmp_path: Path) -> None:
    _write_active(tmp_path, "DEMO")
    beads = [{"id": "demo-a.1", "status": "closed", "dependencies": []}]
    with patch(
        "beadloom.services.bd_seam.run_bd",
        return_value=_result_ok(_bd_list_json(beads)),
    ):
        result = CliRunner().invoke(
            main, ["active-sync", "--check", "--json", "--project", str(tmp_path)]
        )
    assert result.exit_code == 1, result.output
    payload = json.loads(result.stdout)
    assert "changed_files" in payload
    assert "drifted_rows" in payload
    assert any(row["bead_id"] == "demo-a.1" for row in payload["drifted_rows"])


@pytest.mark.parametrize(
    ("config_name", "root"),
    [("config", "development/docs/features"), ("flow", "planning/work")],
)
@pytest.mark.parametrize("drift", [False, True])
def test_managed_check_uses_only_the_bound_tree_in_a_disposable_project(
    tmp_path: Path, config_name: str, root: str, drift: bool
) -> None:
    config = tmp_path / ".beadloom" / f"{config_name}.yml"
    config.parent.mkdir()
    config.write_text(json.dumps({"work": {"version": 1, "root": root}}), encoding="utf-8")
    current = tmp_path / root / "DEMO" / "ACTIVE.md"
    current.parent.mkdir(parents=True)
    current.write_text(_ACTIVE_TABLE, encoding="utf-8")
    previous = _write_active(tmp_path, "OLD", _ACTIVE_TABLE.replace("ready", "closed"))
    inputs = {path: path.read_bytes() for path in (config, current, previous)}
    beads = [
        {"id": "demo-a.1", "status": "closed" if drift else "open", "dependencies": []},
        {"id": "demo-a.2", "status": "in_progress", "dependencies": []},
        {"id": "demo-a.3", "status": "open", "dependencies": []},
    ]
    with patch("beadloom.services.bd_seam.run_bd", return_value=_result_ok(_bd_list_json(beads))):
        result = CliRunner().invoke(
            main, ["active-sync", "--check", "--json", "--project", str(tmp_path)]
        )
    assert result.exit_code == int(drift), result.exception
    report = json.loads(result.stdout)
    assert report["rows_read"] == report["rows_resolved"] == 3
    assert len(report["drifted_rows"]) == int(drift)
    if drift:
        assert report["drifted_rows"][0]["bead_id"] == "demo-a.1"
        assert report["drifted_rows"][0]["path"] == str(current)
    assert inputs == {path: path.read_bytes() for path in inputs}


def test_epic_option_limits_to_one(tmp_path: Path) -> None:
    a = _write_active(tmp_path, "EPIC-A")
    b = _write_active(tmp_path, "EPIC-B")
    beads = [{"id": "demo-a.1", "status": "closed", "dependencies": []}]
    with patch(
        "beadloom.services.bd_seam.run_bd",
        return_value=_result_ok(_bd_list_json(beads)),
    ):
        result = CliRunner().invoke(
            main,
            ["active-sync", "--check", "--json", "--epic", "EPIC-A", "--project", str(tmp_path)],
        )
    assert result.exit_code == 1 and "EPIC-A" in result.stdout and "EPIC-B" not in result.stdout
    assert "✓ done" not in a.read_text(encoding="utf-8")
    # EPIC-B untouched.
    assert "✓ done" not in b.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# no-op contract
# ---------------------------------------------------------------------------


def test_noop_when_bd_unavailable(tmp_path: Path) -> None:
    active = _write_active(tmp_path, "DEMO")
    before = active.read_text(encoding="utf-8")
    with patch(
        "beadloom.services.bd_seam.run_bd",
        side_effect=BdUnavailableError("no bd"),
    ):
        result = CliRunner().invoke(main, ["active-sync", "--check", "--project", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert active.read_text(encoding="utf-8") == before


def test_noop_when_bd_unavailable_check_mode(tmp_path: Path) -> None:
    _write_active(tmp_path, "DEMO")
    with patch(
        "beadloom.services.bd_seam.run_bd",
        side_effect=BdUnavailableError("no bd"),
    ):
        result = CliRunner().invoke(main, ["active-sync", "--check", "--project", str(tmp_path)])
    assert result.exit_code == 0, result.output


def test_noop_when_no_active_files(tmp_path: Path) -> None:
    # No .claude/development/docs/features/*/ACTIVE.md at all.
    beads = [{"id": "demo-a.1", "status": "closed", "dependencies": []}]
    with patch(
        "beadloom.services.bd_seam.run_bd",
        return_value=_result_ok(_bd_list_json(beads)),
    ) as mocked:
        result = CliRunner().invoke(main, ["active-sync", "--check", "--project", str(tmp_path)])
    assert result.exit_code == 0, result.output
    # bd must not even be queried when there is no table to reconcile.
    mocked.assert_not_called()


# ---------------------------------------------------------------------------
# jsonl export — only when tracked + bd available
# ---------------------------------------------------------------------------


def _git(cwd: Path, *args: str) -> None:
    import subprocess

    subprocess.run(["git", *args], cwd=cwd, check=True)  # noqa: S603, S607


def _make_tracked_jsonl(tmp_path: Path) -> None:
    beads_dir = tmp_path / ".beads"
    beads_dir.mkdir()
    (beads_dir / "issues.jsonl").write_text("{}\n", encoding="utf-8")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", ".beads/issues.jsonl")


@pytest.mark.parametrize(
    "flags", [[], ["--no-export"], ["--stage"], ["--stage", "--no-export"], ["--check", "--stage"]]
)
@pytest.mark.parametrize("tracked", [True, False])
@pytest.mark.parametrize("staged", [True, False])
def test_no_direct_writer_can_change_the_index_or_the_worktree(
    tmp_path: Path, flags: list[str], tracked: bool, staged: bool
) -> None:
    from tests.support.committed_project import git

    active = _write_active(tmp_path, "DEMO")
    _git(tmp_path, "init", "-q")
    if tracked:
        _make_tracked_jsonl(tmp_path)
    if staged:
        _git(tmp_path, "add", str(active))
    before = active.read_bytes()
    original = git(tmp_path, "ls-files", "--stage")
    with patch("beadloom.services.bd_seam.run_bd") as bd:
        result = CliRunner().invoke(main, ["active-sync", "--project", str(tmp_path), *flags])
    assert result.exit_code == 1 and "workflow" in result.output
    assert active.read_bytes() == before
    assert git(tmp_path, "ls-files", "--stage") == original
    export = tmp_path / ".beads/issues.jsonl"
    if tracked:
        assert export.read_bytes() == b"{}\n"
    else:
        assert not export.exists()
    bd.assert_not_called()


def test_check_mode_does_not_export(tmp_path: Path) -> None:
    _write_active(tmp_path, "DEMO")
    _make_tracked_jsonl(tmp_path)
    beads = [{"id": "demo-a.1", "status": "closed", "dependencies": []}]
    calls: list[list[str]] = []

    def fake_run_bd(
        args: list[str], *, cwd: str | None = None, project_only: bool = False
    ) -> BdResult:
        calls.append(args)
        return _result_ok(_bd_list_json(beads))

    with patch("beadloom.services.bd_seam.run_bd", side_effect=fake_run_bd):
        CliRunner().invoke(main, ["active-sync", "--check", "--project", str(tmp_path)])
    assert not any(c[:1] == ["export"] for c in calls), calls


def test_only_managed_coordinator_parents_are_tracking() -> None:
    metadata = {
        "beadloom_format": "1",
        "beadloom_assignment": "parent",
        "beadloom_role": "coordinator",
    }
    parent = {"status": "open", "issue_type": "epic", "metadata": metadata}
    rows = [
        dict(parent, id="a"),
        dict(parent, id="b", dependencies=[{"type": "blocks", "depends_on_id": "a"}]),
        dict(parent, id="c", issue_type="task"),
        dict(parent, id="d", status="closed"),
        dict(parent, id="e", metadata={}),
        dict(parent, id="f", status="closed", metadata={}),
    ]
    assert _bd_statuses_from_list(rows) == {
        "a": "tracking",
        "b": "blocked",
        "c": "open",
        "d": "tracking",
        "e": "open",
        "f": "closed",
    }


@pytest.mark.parametrize("kind", ["feature", "epic"])
def test_managed_parent_projection_survives_completion(tmp_path, monkeypatch, kind):
    from beadloom.application.work.policy import read_policy
    from beadloom.application.work.role_model import Complete
    from beadloom.application.work.snapshot import public_snapshot
    from beadloom.services.commands import docsync
    from tests.support.role_authority import B, Scenario, green, publication

    s = Scenario(tmp_path, kind)
    root = s.rig.controls.root
    monkeypatch.setattr(docsync, "_query_bd_beads", lambda root: s.project.tracker.read())

    def check(status):
        rows = s.project.tracker.read()
        report = public_snapshot(root, read_policy(root), rows, key=None, task=s.ids["parent"])
        assert report["status"] == status
        assert report["active_row"] == "matches" and "active_row" not in report["missing"]
        result = CliRunner().invoke(main, ["active-sync", "--check", "--project", str(root)])
        assert result.exit_code == 0, result.output

    check("open")
    cert = s.through_docs()
    s.channel = publication(cert)
    s.remote = green(cert)
    path = s.project.folder / "ACTIVE.md"
    sealed = path.read_bytes()
    service = s.coordinator()
    view = service.inspect()
    result = service.apply(view, Complete(B), "complete")
    assert result == service.apply(view, Complete(B), "complete")
    assert path.read_bytes() == sealed
    check("closed")


@pytest.mark.parametrize("kind", ["feature", "epic"])
@pytest.mark.parametrize("child_first", [False, True])
def test_parent_tracking_cannot_change_dependency_readiness(kind, child_first):
    parent = {
        "id": "p",
        "status": "closed",
        "issue_type": kind,
        "metadata": {
            "beadloom_format": "1",
            "beadloom_assignment": "parent",
            "beadloom_role": "coordinator",
        },
    }
    child = {
        "id": "c",
        "status": "open",
        "issue_type": "task",
        "dependencies": [{"type": "blocks", "depends_on_id": "p"}],
    }
    rows = [child, parent] if child_first else [parent, child]
    assert _bd_statuses_from_list(rows) == {"p": "tracking", "c": "open"}
    parent["status"] = "open"
    assert _bd_statuses_from_list(rows) == {"p": "tracking", "c": "blocked"}
