"""Disposable old-release project with staged, local, private and historical data."""

from __future__ import annotations

import json
import shutil
from dataclasses import replace

from migration import Operator, Recipe, Switch
from migration.inventory import Rule

from beadloom.application.work.project_model import Outcome
from beadloom.onboarding.composed_core import core_digest
from beadloom.onboarding.flow_manifest import digest
from beadloom.onboarding.guard_hooks import _HOOK_SCRIPT, EDIT_MATCHER, HOOK_EVENT, hook_command
from tests.support.committed_project import commit_project, git
from tests.support.flow_controls import control_rig


def write(root, name, body):
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body, encoding="utf-8")
    return p


def legacy(tmp_path, repository=None):
    root = tmp_path.resolve() / "old"
    root.mkdir(parents=True)
    write(
        root,
        ".beadloom/config.yml",
        "issue_log:\n  path: .claude/development/Feedback.md\n"
        "  ledger: .claude/development/Feedback\n",
    )
    write(root, ".beadloom/flow.yml", "tools: [cursor]\narchitecture: [ddd]\nstack: [python]\n")
    write(
        root, "AGENTS.md", "# Maintainer\n\nKeep this text.\n\n<!-- beads -->\nUse the tracker.\n"
    )
    write(root, ".beadloom/flow/claude/CLAUDE.md", "Verify order totals before publication.\n")
    write(root, ".beadloom/flow/roles/test.md", "Use a test database.\n")
    core = write(root, ".claude/CLAUDE.md", "Verify every claim.\nUse the tracker.\n")
    role = write(root, ".cursor/agents/dev.md", "Check implementation evidence.\n")
    manifest = {
        ".claude/CLAUDE.md": core_digest(core.read_text(encoding="utf-8")),
        ".cursor/agents/dev.md": digest(role.read_text(encoding="utf-8")),
    }
    write(root, ".beadloom/flow-manifest.json", json.dumps({"version": 1, "written": manifest}))
    write(root, ".claude/hooks/beadloom-guard.sh", _HOOK_SCRIPT)
    hooks = [
        dict(
            matcher=EDIT_MATCHER,
            hooks=[{"type": "command", "command": hook_command("working-branch")}],
        ),
        dict(matcher="Edit", hooks=[dict(type="command", command="user-only")]),
    ]
    write(root, ".claude/settings.json", json.dumps(dict(theme="dark", hooks={HOOK_EVENT: hooks})))
    write(root, ".cursor/agents/mentor.md", "A private role\n")
    write(root, ".claude/development/ROADMAP.md", "# Roadmap\nPrioritise repeat orders.\n")
    write(root, ".claude/development/docs/features/ORD-17/BRIEF.md", "# Original brief\n")
    write(
        root,
        ".claude/development/archive/older.md",
        "Historical quotation of .claude/development/.\n",
    )
    write(
        root,
        ".claude/development/Feedback.md",
        "# Open\n\n2. [HIGH] Count refunds\n\n    Expected one. See #70.\n",
    )
    write(
        root,
        ".claude/development/archive/Feedback-closed.md",
        "## Closed\n1. Earlier decision\n\n    Original evidence.\n",
    )
    write(
        root,
        ".claude/development/Feedback/0002.md",
        "# 2\n**Allocated:** 2026-01-03\n**Holder:** shop-1\n",
    )
    write(root, ".beads/issues.jsonl", "")
    write(root, ".gitignore", "private.txt\n.beads/embedded/\n")
    write(root, "orders.py", "initial\n")
    if repository:
        for folder in (".git", "src"):
            shutil.copytree(repository / folder, root / folder)
    else:
        commit_project(root)
    write(root, "orders.py", "staged\n")
    git(root, "add", "orders.py")
    write(root, "orders.py", "unstaged\n")
    write(root, "pending.txt", "untracked\n")
    write(root, "private.txt", "local-only\n")
    write(root, ".beads/embedded/store", "original database\n")
    private = tmp_path.resolve() / "private"
    write(private, "release.txt", "original installation and protections\n")
    write(private, "evidence/check", "measurement\n")
    return root, private


def recipe():
    return Recipe(
        project="shop",
        old_epoch="before",
        outcomes=(Outcome("orders", "Repeat orders", "P0", "owner-1"),),
        rules=(
            Rule(".claude/CLAUDE.md", 1, 2, "M01", "work.claim", "verified-guard", "owner-1"),
            Rule(
                ".cursor/agents/dev.md",
                1,
                1,
                "D1",
                "dev.implementation",
                "test-implementation",
                "owner-1",
            ),
        ),
    )


def operator(tmp_path, base=None):
    controls = control_rig(tmp_path / "trusted")

    def channel(root, epoch):
        from beadloom.application.work.policy import read_policy

        binding = replace(
            controls.binding,
            root=root,
            epoch=epoch,
            policy=read_policy(root).digest,
            base=base or controls.binding.base,
        )
        copy = replace(controls, binding=binding, root=root)
        for name in ("transitions", "integration", "isolation"):
            value = getattr(copy, name)
            if name == "integration":
                value = replace(value, head=binding.base)
            setattr(
                copy, name, replace(value, observation=replace(value.observation, subject=binding))
            )
        return copy.channel()

    return Operator(
        frozen=lambda: True,
        live=lambda root: (root / ".beads/issues.jsonl").read_bytes(),
        restore_check=lambda root, private: (
            (private / "release.txt").is_file() and git(root, "show", ":orders.py") == "staged"
        ),
        verify=lambda root, epoch: channel(root, epoch),
        approve=lambda plan: True,
        check_rule=lambda rule: True,
    )


def session(tmp_path, *, repository=None, base=None):
    source, private = legacy(tmp_path, repository)
    return Switch(
        source, private, tmp_path.resolve() / "vault", recipe(), operator(tmp_path, base)
    )


def assigned(tmp_path, project):
    """Freeze a real assignment snapshot and export it to an old project copy."""
    from beadloom.application.work.item import Item

    with project.rig.journal.locked() as tx:
        item = Item.unpack(tx.read("ORD-17").payload)
    root = project.rig.controls.root
    run = session(
        tmp_path / "convert", repository=root if (root / ".git").exists() else None, base=item.base
    )
    for name in ("ACTIVE.md", "BRIEF.md"):
        shutil.copyfile(
            project.folder / name,
            run.source / ".claude/development/docs/features/ORD-17" / name,
        )
    shutil.copyfile(
        project.rig.controls.root / ".beadloom/beadloom.db",
        run.source / ".beadloom/beadloom.db",
    )

    def export(root, rows):
        write(root, ".beads/issues.jsonl", "".join(json.dumps(r) + "\n" for r in rows))

    export(run.source, project.tracker.read())
    return replace(
        run,
        recipe=replace(
            run.recipe,
            old_epoch=project.rig.journal.epoch,
            items=(item,),
            outcomes=tuple(project.records.outcomes),
        ),
        operator=replace(run.operator, rebind=export),
    )


def reconnect(run, scenario):
    """Reconstruct the runtime from the converted tracker and journal, not the source."""
    from beadloom.application.work.item import Item
    from beadloom.infrastructure.work_host.journal import Journal
    from tests.support.project_records import book

    installation = run.active()
    root = installation.root
    channel = run.operator.verify(root, installation.epoch)
    controls = scenario.rig.controls
    controls.root = root
    controls.binding = channel.binding
    controls.isolation = channel.isolation()
    controls.transitions = channel.transitions()
    controls.integration = channel.integration()
    scenario.rig.journal = Journal(run.vault / "authority", "shop", installation.epoch)
    scenario.records = book(scenario.rig)
    scenario.project.records = scenario.records
    rows = (root / ".beads/issues.jsonl").read_bytes()
    scenario.project.tracker.rows = [json.loads(row) for row in rows.splitlines()]
    with scenario.rig.journal.locked() as tx:
        return Item.unpack(tx.read("ORD-17").payload)


def held_conversion(tmp_path):
    """Prepare a real assignment plus held epic, returned task and free queue."""
    from migration import Hold
    from migration.storage import fingerprint

    from tests.support.role_authority import Scenario

    rows = [
        dict(
            id="shop-a",
            issue_type="epic",
            status="in_progress",
            assignee="owner",
            metadata=dict(
                beadloom_project="shop",
                beadloom_item="PAUSED-5",
                beadloom_format="1",
                beadloom_assignment="parent",
                beadloom_role="coordinator",
            ),
        ),
        dict(id="shop-b", issue_type="task", status="open", started_at="2026-01-02T03:04:05Z"),
        dict(
            id="shop-merge-slot",
            issue_type="task",
            status="open",
            metadata={"waiters": ["a", "b"]},
        ),
    ]
    holds = tuple(
        Hold(row["id"], fingerprint(row), kind, f"decision-{i}")
        for i, (row, kind) in enumerate(zip(rows, ("epic", "returned", "queue"), strict=True))
    )
    run = assigned(tmp_path, Scenario(tmp_path / "source").project)
    with (run.source / ".beads/issues.jsonl").open("a", encoding="utf-8") as export:
        export.writelines(json.dumps(row) + "\n" for row in rows)
    return replace(run, recipe=replace(run.recipe, holds=holds)), rows


def convert_held_copy(case):
    """Verify all hold decisions and convert the disposable installation."""
    run, _ = case
    decisions = set(run.recipe.holds)
    run = replace(run, operator=replace(run.operator, check_hold=decisions.__contains__))
    plan = run.preview()
    assert not plan.blockers and plan.report()["holds"] == 3
    return run.apply(plan.digest)


def assert_held_records_unclaimed(tx, run, rows):
    """Read claims by the real work key, including every held tracker ID."""
    from beadloom.application.work.item import Item

    held = {r["id"] for r in rows}
    for row in rows:
        key = row.get("metadata", {}).get("beadloom_item")
        if key:
            assert tx.read(key).version == 0
    for original in run.recipe.items:
        current = Item.unpack(tx.read(original.created.key).payload)
        assert current and current.created.key == original.created.key
        assert held.isdisjoint(current.claims), "held task claimed"
        assert current.claims.keys() == original.claims.keys()
