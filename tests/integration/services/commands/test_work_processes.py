"""Separate CLI and MCP processes receive only a preconnected host capability."""

from __future__ import annotations

import json

from tests.support.role_authority import Scenario
from tests.support.work_process import cli_once, connected, mcp_once, rpc
from tests.support.work_protocol import role_host


def test_cli_claim_then_real_mcp_checkpoint_and_cli_replay(tmp_path):
    s = Scenario(tmp_path)
    task = s.ids["dev"]
    grant = role_host(s, "dev")
    workspace = grant.controls.binding.workspace
    assert not list(workspace.iterdir())
    before = cli_once(grant, "--task", task)
    request = dict(before["requests"]["claim"], request_id="initial")
    assert (
        cli_once(role_host(s, "dev"), "coordinator", "--request", "-", body=request)[
            "claim_version"
        ]
        == 1
    )
    with connected(role_host(s, "dev"), "mcp-serve") as p:
        rpc(
            p,
            "initialize",
            {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "plain", "version": "1"},
            },
            1,
        )
        rpc(p, "notifications/initialized", {}, None)
        tools = rpc(p, "tools/list", {}, 2)["tools"]
        assert {t["name"] for t in tools} == {"work_inspect", "work_apply"}
        info = rpc(p, "tools/call", {"name": "work_inspect", "arguments": {"task": task}}, 3)
        view = json.loads(info["content"][0]["text"])
        save = dict(view["requests"]["checkpoint"], request_id="save")
        save["input"].update(
            done=["First step"],
            decisions=["D1"],
            questions=[],
            blockers=[],
            issues=[],
            next_action="Measure",
        )
        result = rpc(p, "tools/call", {"name": "work_apply", "arguments": save}, 4)
        receipt = json.loads(result["content"][0]["text"])
        assert receipt["outcome"] == "ok"
    assert cli_once(role_host(s, "dev"), "checkpoint", "--request", "-", body=save) == receipt
    assert len(s.project.tracker.comments(task)) == 1
    assert not list(workspace.iterdir())


def test_real_beads_fresh_processes_keep_the_same_assignments(tmp_path, monkeypatch):
    import shutil
    from dataclasses import replace

    import pytest

    from beadloom.application.work.bridge import WorkHost
    from beadloom.services.bd_seam.work import BeadsTracker
    from tests.support.bd_rig import bd_in
    from tests.support.committed_project import git
    from tests.support.transfer_authority import prepared

    if not shutil.which("bd"):
        pytest.skip("Requires the embedded Beads tracker")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("BD_NON_INTERACTIVE", "1")
    for name in ("BEADS_DIR", "BEADS_DB", "BD_DB"):
        monkeypatch.delenv(name, raising=False)
    project = prepared(tmp_path, versioned=True, issues=(), approve=False)
    rig = project.rig
    controls = rig.controls
    root = controls.root
    init = bd_in(
        root,
        "init",
        "--sandbox",
        "--skip-hooks",
        "--skip-agents",
        "--non-interactive",
        "-p",
        "shop",
    )
    assert init.returncode == 0, init.stderr
    identity = json.loads((root / ".beads/metadata.json").read_text(encoding="utf-8"))[
        "project_id"
    ]
    project.tracker = BeadsTracker(root, tracker_id=identity)
    base = "git:" + git(root, "rev-parse", "HEAD")
    controls.binding = replace(controls.binding, base=base)
    for name in ("transitions", "integration", "isolation"):
        old = getattr(controls, name)
        setattr(
            controls,
            name,
            replace(old, observation=replace(old.observation, subject=controls.binding)),
        )
    controls.integration = replace(controls.integration, head=base)
    planner = rig.service()
    for stage in ("scope", "brief"):
        planner.apply(rig.draft(planner, stage, "submit-" + stage))
        planner.apply(rig.approve(planner, stage, "decide-" + stage))
    s = Scenario(tmp_path, project=project, activate=False)

    def planning():
        return WorkHost(
            rig.journal, controls.channel(), s.ports(), b"k" * 32, planner=rig.service()
        )

    ready = cli_once(planning(), "task-init", "--key", "ORD-17")
    request = dict(ready["requests"]["create"], request_id="initial")
    created = mcp_once(planning(), "work_apply", request)
    assert created["outcome"] == "ok", created
    assert cli_once(planning(), "task-init", "--request", "-", body=request) == created
    s.ids = created["tasks"]
    task = s.ids["dev"]
    grant = role_host(s, "dev")
    view = mcp_once(grant, "work_inspect", {"task": task})
    take = dict(view["requests"]["claim"], request_id="claim")
    cli_once(grant, "coordinator", "--request", "-", body=take)
    point = cli_once(grant, "checkpoint", "--task", task)
    save = dict(point["requests"]["checkpoint"], request_id="save")
    save["input"].update(
        done=["First step"],
        decisions=["D1"],
        questions=[],
        blockers=[],
        issues=[],
        next_action="Verify counts",
    )
    receipt = mcp_once(grant, "work_apply", save)
    assert receipt["outcome"] == "ok", receipt
    assert cli_once(grant, "checkpoint", "--request", "-", body=save) == receipt
    report = mcp_once(grant, "work_inspect", {"task": task})
    assert report["checkpoint"]["number"] == 1 and report["decisions"][0]["id"] == "D1"
    assert len(s.ids) == len(project.tracker.read()) == 4
    assert len(project.tracker.comments(task)) == 1
    assert (project.folder / "ACTIVE.md").read_text(encoding="utf-8").count("First step") == 1
    assert not list(controls.binding.workspace.iterdir())
