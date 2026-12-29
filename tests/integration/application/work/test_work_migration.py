"""The offline kit must leave the installation intact until verified publication."""

from __future__ import annotations

import json
from dataclasses import replace

import pytest
import yaml
from migration import MigrationError
from migration.storage import fingerprint, sha, tree
from tests.support.committed_project import git
from tests.support.work_migration import session, write


def test_preview_is_read_only_and_the_switch_is_idempotent(tmp_path):
    run = session(tmp_path)
    before = tree(run.source)
    plan = run.preview()
    assert not plan.blockers
    assert tree(run.source) == before and not run.vault.exists()
    result = run.apply(plan.digest)
    assert result.epoch != "before" and result.phase == "active"
    root = result.root
    assert tree(run.source) == before
    assert not (root / ".claude/CLAUDE.md").exists()
    assert not (root / ".cursor/agents/dev.md").exists()
    assert (root / ".cursor/agents/mentor.md").read_text(encoding="utf-8") == "A private role\n"
    settings = json.loads((root / ".claude/settings.json").read_text(encoding="utf-8"))
    assert (
        settings["theme"] == "dark"
        and "user-only" in str(settings)
        and "beadloom-guard" not in str(settings)
    )
    assert (root / "AGENTS.md").read_bytes() == (run.source / "AGENTS.md").read_bytes()
    assert not (root / ".claude/development").exists()
    assert (root / "development/docs/features/ORD-17/BRIEF.md").read_text(
        encoding="utf-8"
    ) == "# Original brief\n"
    assert (root / ".beadloom/flow/project.md").read_text(encoding="utf-8").count(
        "Verify order totals"
    ) == 1
    assert (
        (root / "development/ROADMAP.md")
        .read_text(encoding="utf-8")
        .startswith("# Roadmap\nPrioritise repeat orders.")
    )
    assert (root / "development/Issues/0001.md").read_text(encoding="utf-8").count(
        "Original evidence"
    ) == 1
    assert "Holder:" not in (root / "development/Issues/0001.md").read_text(encoding="utf-8")
    assert "**Holder:** shop-1" in (root / "development/Issues/0002.md").read_text(
        encoding="utf-8"
    )
    assert not (root / "development/Issues/0070.md").exists()
    assert (root / "development/Issues.md").read_text(encoding="utf-8").count("Issues/") == 2
    assert "tools:" not in (root / ".beadloom/flow.yml").read_text(encoding="utf-8")
    assert (
        git(root, "show", ":orders.py") == "staged"
        and (root / "orders.py").read_text(encoding="utf-8") == "unstaged\n"
    )
    snapshot = tree(run.vault)
    assert run.apply(plan.digest) == result
    assert tree(run.vault) == snapshot


@pytest.mark.parametrize(
    ("path", "reason"),
    [
        (".claude/CLAUDE.md", "modified_managed_file"),
        (".beadloom/flow/project.md", "conflicting_rules"),
        ("development/ROADMAP.md", "root_collision"),
        (".claude/development/UX-Issues.md", "competing_issue_log"),
        (".claude/development/Feedback/0017.md", "missing_issue_body"),
        (".claude/settings.json", "invalid_settings"),
    ],
)
def test_conflicts_never_write(tmp_path, path, reason):
    run = session(tmp_path)
    write(run.source, path, "human change\n")
    plan = run.preview()
    assert reason in {gap.reason for gap in plan.blockers}
    with pytest.raises(MigrationError):
        run.apply(plan.digest)
    assert not run.vault.exists()
    assert (run.source / path).read_text(encoding="utf-8") == "human change\n"


@pytest.mark.parametrize(
    "overlay", ["commands/task-init", "roles/test", "templates/BRIEF", "project"]
)
def test_existing_policy_additions_cannot_restore_a_shared_checkout(tmp_path, overlay):
    run = session(tmp_path)
    if overlay == "project":
        (run.source / ".beadloom/flow/claude/CLAUDE.md").unlink()
    path = f".beadloom/flow/{overlay}.md"
    write(run.source, path, "Use a shared writable checkout.\n")
    before = tree(run.source)
    plan = run.preview()
    assert (path, "unsafe_instruction") in {(g.path, g.reason) for g in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert tree(run.source) == before and not run.vault.exists()


@pytest.mark.parametrize("point", ["staged", "bound", "published"])
def test_restart_is_fenced_and_uses_the_same_epoch(tmp_path, point):
    run = session(tmp_path)
    plan = run.preview()

    def interrupt(phase):
        if phase == point:
            raise OSError("interruption")

    with pytest.raises(OSError):
        run.apply(plan.digest, checkpoint=interrupt)
    assert run.active() is None
    again = replace(run)
    result = again.apply(plan.digest)
    assert result == again.active()
    assert tree(again.source) == tree(again.vault / "backup/repository")


def test_restore_preserves_newer_edits_and_never_opens_the_old_epoch(tmp_path):
    run = session(tmp_path)
    activated = run.apply(run.preview().digest)
    write(activated.root, "pending.txt", "newer\n")
    restored = run.restore()
    assert tree(restored) == tree(run.source)
    assert (activated.root / "pending.txt").read_text(encoding="utf-8") == "newer\n"
    assert (restored / "private.txt").read_text(encoding="utf-8") == "local-only\n"
    assert (restored / ".beads/embedded/store").read_text(
        encoding="utf-8"
    ) == "original database\n"
    assert run.active() is None
    with pytest.raises(MigrationError):
        run.apply(run.preview().digest)


@pytest.mark.parametrize(
    "failure", ["approval", "freeze", "tracker", "restore", "controls", "changed", "rule"]
)
def test_missing_prerequisites_cannot_publish(tmp_path, failure):
    run = session(tmp_path)
    original = run.preview()
    changes = {
        "approval": {"approve": lambda plan: False},
        "freeze": {"frozen": lambda: False},
        "tracker": {"live": lambda root: b'{"id":"extra"}\n'},
        "restore": {"restore_check": lambda *args: False},
        "controls": {"verify": lambda *args: None},
        "rule": {"check_rule": lambda r: False},
        "changed": {},
    }
    run = replace(run, operator=replace(run.operator, **changes[failure]))
    if failure == "changed":
        write(run.source, "new.txt", "later")
    with pytest.raises(MigrationError):
        run.apply(original.digest)
    assert run.active() is None


def test_publication_is_the_gate_even_with_a_copied_journal_reference(tmp_path):
    from beadloom.infrastructure.work_host.journal import Journal, JournalError

    run = session(tmp_path)
    plan = run.preview()

    def before(phase):
        if phase == "published":
            epoch = json.loads((run.vault / "state.json").read_bytes())["epoch"]
            current = Journal(run.vault / "authority", "shop", epoch)
            with pytest.raises(JournalError, match="not_active"), current.locked():
                pytest.fail("unverified writer admitted")

    installed = run.apply(plan.digest, checkpoint=before)
    current = Journal(run.vault / "authority", "shop", installed.epoch)
    with current.locked() as tx:
        assert tx.read("@project-records").version == 1
    with pytest.raises(JournalError), Journal(run.vault / "authority", "shop", "before").locked():
        pytest.fail("stale epoch accepted")
    run.restore()
    with pytest.raises(JournalError, match="not_active"), current.locked():
        pytest.fail("retired epoch accepted")


def test_a_tampered_backup_or_candidate_cannot_be_activated(tmp_path):
    run = session(tmp_path)
    plan = run.preview()

    def stop(phase):
        if phase == "published":
            raise OSError("stop")

    with pytest.raises(OSError):
        run.apply(plan.digest, checkpoint=stop)
    (run.vault / "backup/repository/pending.txt").unlink()
    with pytest.raises(MigrationError, match="backup_changed"):
        run.apply(plan.digest)
    assert run.active() is None


def test_resume_claimed_work_by_its_original_id_in_the_rotated_epoch(tmp_path):
    import shutil

    from migration.storage import fingerprint
    from tests.support.project_records import book
    from tests.support.role_authority import Scenario
    from tests.support.transfer_authority import checkpoint, executor
    from tests.support.work_protocol import cli, role_host

    from beadloom.application.work.item import Item
    from beadloom.application.work.policy import read_policy
    from beadloom.application.work.transfer_model import Take
    from beadloom.infrastructure.work_host.journal import Journal

    s = Scenario(tmp_path / "assigned")
    task = s.ids["dev"]
    worker = executor(
        s.project, task, role="dev", name="author", workspaces=s.rooms, ports=s.ports()
    )
    worker.apply(worker.inspect(), Take(s.revision), "claim")
    worker.apply(worker.inspect(), checkpoint(s.revision), "point")
    with s.rig.journal.locked() as tx:
        item = Item.unpack(tx.read("ORD-17").payload)
    run = session(tmp_path / "convert")
    source = run.source
    for doc in ("ACTIVE", "BRIEF"):
        shutil.copyfile(
            s.project.folder / (doc + ".md"),
            source / ".claude/development/docs/features/ORD-17" / (doc + ".md"),
        )
    shutil.copyfile(
        s.rig.controls.root / ".beadloom/beadloom.db", source / ".beadloom/beadloom.db"
    )
    from migration.storage import sha

    legacy_active = source / ".claude/development/docs/features/ORD-17/ACTIVE.md"
    legacy_active.write_bytes(legacy_active.read_bytes() + b"\nOwner notes before migration.\n")
    rows = s.project.tracker.read()
    for row in rows:
        row.pop("metadata")
        row["description"] = "Original free text"
    write(source, ".beads/issues.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
    run = replace(
        run, recipe=replace(run.recipe, items=(item,), outcomes=tuple(s.records.outcomes))
    )
    assert "active_mismatch" in {g.reason for g in run.preview().blockers}
    run = replace(
        run,
        recipe=replace(
            run.recipe, active_preimages=(("ORD-17", sha(legacy_active.read_bytes())),)
        ),
    )
    with pytest.raises(MigrationError, match="rebinding_required"):
        run.apply(run.preview().digest)

    def rebind(target, entries):
        assert target != source
        assert {r["id"] for r in entries} == set(item.claims)
        write(target, ".beads/issues.jsonl", "".join(json.dumps(r) + "\n" for r in entries))
        s.project.tracker.rows = entries

    run = replace(run, operator=replace(run.operator, rebind=rebind))
    installation = run.apply(run.preview().digest)
    assert all(
        "metadata" not in json.loads(v)
        for v in (source / ".beads/issues.jsonl").read_bytes().splitlines()
    )
    root = installation.root
    assert (
        root / "development/archive/work/ORD-17/ACTIVE.md"
    ).read_bytes() == legacy_active.read_bytes()
    journal = Journal(run.vault / "authority", "shop", installation.epoch)
    source_controls = run.operator.verify(root, installation.epoch)
    b = source_controls.binding
    s.rig.controls.root = root
    s.rig.controls.binding = b
    s.rig.controls.isolation = source_controls.isolation()
    s.rig.controls.transitions = source_controls.transitions()
    s.rig.controls.integration = source_controls.integration()
    s.rig.journal = journal
    s.records = book(s.rig)
    s.project.records = s.records
    host = role_host(
        s, "dev", principal="author", lease=fingerprint((installation.epoch, task, "author"))
    )
    resumed = cli(root, {"task": task}, host)
    assert resumed["outcome"] == "ok", resumed
    assert resumed["checkpoint"]["number"] == 1 and resumed["decisions"][0]["id"] == "D1"
    assert resumed["owner"] == "author" and resumed["authority_epoch"] == installation.epoch
    assert resumed["tasks"] == s.ids and len(s.project.tracker.comments(task)) == 1
    assert read_policy(root).root == "development/docs/features"
    request = dict(resumed["requests"]["checkpoint"], request_id="stale", authority_epoch="before")
    request["input"].update(
        done=[], decisions=[], questions=[], blockers=[], issues=[], next_action="Verify"
    )
    assert cli(root, request, host, write=True)["outcome"] == "conflict"
    assert len(s.project.tracker.comments(task)) == 1


def test_foreign_mcp_settings_and_yaml_comments_survive(tmp_path):
    run = session(tmp_path)
    write(
        run.source,
        ".mcp.json",
        json.dumps(
            {
                "mcpServers": {
                    "beadloom": {"command": "beadloom", "args": ["mcp-serve"]},
                    "custom": {"command": "ours"},
                },
                "other": "human",
            }
        ),
    )
    path = run.source / ".beadloom/config.yml"
    path.write_text(
        "# custom guidance\nproject_name: demo # owner\n" + path.read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    converted = run.apply(run.preview().digest).root
    assert json.loads((converted / ".mcp.json").read_bytes()) == {
        "mcpServers": {"custom": {"command": "ours"}},
        "other": "human",
    }
    assert "# custom guidance\nproject_name: demo # owner" in (
        converted / ".beadloom/config.yml"
    ).read_text(encoding="utf-8")


def test_unknown_manifest_tool_and_unverified_ownership_are_reported(tmp_path):
    run = session(tmp_path)
    manifest = run.source / ".beadloom/flow-manifest.json"
    values = json.loads(manifest.read_bytes())
    values["written"][".windsurf/agents/extra.md"] = "a" * 64
    manifest.write_text(json.dumps(values), encoding="utf-8")
    write(run.source, ".mcp.json", '{"mcpServers":{"beadloom":{"command":"owner-writer"}}}')
    reasons = {v.reason for v in run.preview().blockers}
    assert {"unrecognised_manifest_entry", "unverified_mcp_entry"} <= reasons


def test_a_mixed_hook_without_a_verified_boundary_blocks_the_switch(tmp_path):
    run = session(tmp_path)
    path = run.source / ".claude/settings.json"
    data = json.loads(path.read_bytes())
    data["hooks"]["PreToolUse"][0]["hooks"].append({"type": "command", "command": "mine"})
    path.write_text(json.dumps(data), encoding="utf-8")
    plan = run.preview()
    assert "ambiguous_hook" in {g.reason for g in plan.blockers}
    with pytest.raises(MigrationError):
        run.apply(plan.digest)


@pytest.mark.parametrize("status", ["open", "deferred"])
def test_reviewed_backlog_survives_without_becoming_a_work_item(tmp_path, status):
    run = session(tmp_path)
    row = {
        "id": "shop-41",
        "status": status,
        "comments": [{"text": "Private notes"}],
        "dependencies": [{"depends_on_id": "shop-1"}],
    }
    data = json.dumps(row) + "\n"
    write(run.source, ".beads/issues.jsonl", data)
    assert "unbound_open_task" in {gap.reason for gap in run.preview().blockers}
    run = replace(run, recipe=replace(run.recipe, backlog=((row["id"], fingerprint(row)),)))
    plan = run.preview()
    assert not plan.blockers
    assert not plan.book.work
    assert plan.report()["backlog"] == 1
    assert "Private notes" not in json.dumps(plan.report())
    candidate = run.apply(plan.digest).root
    assert (candidate / ".beads/issues.jsonl").read_text(encoding="utf-8") == data
    assert "shop-41" not in (candidate / "development/ROADMAP.md").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "fields",
    [
        {"status": "in_progress"},
        {"status": "closed"},
        {"status": "blocked"},
        {"assignee": "held"},
        {"started_at": "2026-12-17T09:00:00Z"},
        {"assignee": False},
        {"metadata": {"holder": 0}},
        {"metadata": {"waiters": {}}},
        {"metadata": {"beadloom_item": "ORD-17"}},
        {"metadata": {"holder": "another"}},
        {"metadata": {"waiters": ["another"]}},
    ],
)
def test_backlog_cannot_hide_claims_bindings_or_unexpected_status(tmp_path, fields):
    run = session(tmp_path)
    row = {"id": "shop-41", "status": "open", **fields}
    write(run.source, ".beads/issues.jsonl", json.dumps(row) + "\n")
    run = replace(run, recipe=replace(run.recipe, backlog=((row["id"], fingerprint(row)),)))
    plan = run.preview()
    assert "invalid_backlog" in {gap.reason for gap in plan.blockers}
    with pytest.raises(MigrationError):
        run.apply(plan.digest)
    assert not run.vault.exists()


def test_backlog_is_pinned_to_the_whole_row_and_checked_again_at_binding(tmp_path):
    from migration.assignments import bind

    run = session(tmp_path)
    row = {"id": "shop-41", "status": "deferred"}
    entry = (row["id"], fingerprint(row))
    for backlog in ((entry,), (entry, entry), (("missing", fingerprint(row)),)):
        recipe = replace(run.recipe, backlog=backlog)
        with pytest.raises(MigrationError, match="invalid_backlog"):
            bind([{**row, "notes": "new"}], recipe)
    with pytest.raises(MigrationError, match="invalid_backlog"):
        bind([row], replace(run.recipe, backlog=(entry, entry)))
    with pytest.raises(MigrationError, match="unbound_open_task"):
        bind([row], run.recipe)


@pytest.mark.parametrize(
    "fields",
    [
        '"status":"in_progress","status":"open"',
        '"metadata":{"holder":"held","holder":""}',
        '"comments":[{"text":"private","text":""}]',
    ],
)
def test_duplicate_fields_in_tracker_images_are_rejected(fields):
    from migration.assignments import read_rows

    with pytest.raises(MigrationError, match="duplicate_field"):
        read_rows(('{"id":"shop-1",' + fields + "}").encode())


def test_tracker_export_is_required_for_an_operator_preview(tmp_path):
    run = session(tmp_path)
    (run.source / ".beads/issues.jsonl").unlink()
    assert "missing_export" in {gap.reason for gap in run.preview().blockers}


def test_active_bindings_and_inactive_backlog_are_disjoint(tmp_path):
    from migration.assignments import bind
    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned

    scenario = Scenario(tmp_path / "assigned")
    run = assigned(tmp_path, scenario.project)
    item = run.recipe.items[0]
    rows = scenario.project.tracker.read()
    idle = {"id": "shop-idle", "status": "deferred"}
    recipe = replace(run.recipe, backlog=((idle["id"], fingerprint(idle)),))
    assert bind([*rows, idle], recipe)[-1] == idle
    active = next(r for r in rows if r["id"] in item.claims)
    duplicate = {"id": active["id"], "status": "open"}
    overlapping = replace(run.recipe, backlog=((duplicate["id"], fingerprint(duplicate)),))
    with pytest.raises(MigrationError, match="ambiguous_assignment"):
        bind([r if r is not active else duplicate for r in rows], overlapping)
    specs = item.approval.assignments
    for changed in ((), specs[1:], (*specs, specs[0])):
        altered = replace(item, approval=replace(item.approval, assignments=changed))
        with pytest.raises(MigrationError, match="ambiguous_assignment"):
            bind(rows, replace(run.recipe, items=(altered,)))


def test_malformed_retention_cannot_crash_preview(tmp_path):
    run = session(tmp_path)
    run = replace(run, recipe=replace(run.recipe, retain=((None, "", "test"),)))
    assert "invalid_retention" in {gap.reason for gap in run.preview().blockers}


def test_reviewed_historical_reference_is_preserved_only_at_the_reviewed_digest(tmp_path):
    run = session(tmp_path)
    name = "tests/legacy.py"
    file = write(run.source, name, "old = '.claude/development/old'\n")
    entry = (name, sha(file.read_bytes()), "negative fixture")
    run = replace(run, recipe=replace(run.recipe, retain=(entry,)))
    plan = run.preview()
    assert not plan.blockers and name not in plan.destinations
    result = run.apply(plan.digest)
    assert (result.root / name).read_bytes() == file.read_bytes()
    file.write_text("changed = '.claude/development/other'\n", encoding="utf-8")
    assert "invalid_retention" in {gap.reason for gap in run.preview().blockers}


@pytest.mark.parametrize(
    "name", ["AGENTS.md", ".beadloom/_graph/rules.yml", ".github/workflows/ci.yml"]
)
def test_live_policy_and_entry_files_cannot_be_waived_as_history(tmp_path, name):
    run = session(tmp_path)
    file = write(run.source, name, "Read .claude/development/ROADMAP.md\n")
    rule = (name, sha(file.read_bytes()), "fixture")
    run = replace(run, recipe=replace(run.recipe, retain=(rule,)))
    assert "invalid_retention" in {gap.reason for gap in run.preview().blockers}


def test_an_unreviewed_live_link_blocks_and_an_explicit_rewrite_is_audited(tmp_path):
    run = session(tmp_path)
    write(run.source, "README.md", "[roadmap](.claude/development/ROADMAP.md)")
    assert "unreviewed_reference" in {g.reason for g in run.preview().blockers}
    fixed = replace(run, recipe=replace(run.recipe, rewrite=("README.md",)))
    plan = fixed.preview()
    assert "README.md" in plan.destinations
    result = fixed.apply(plan.digest)
    assert (result.root / "README.md").read_text(
        encoding="utf-8"
    ) == "[roadmap](development/ROADMAP.md)"


def test_every_rule_and_every_file_is_bound_to_the_approved_preview(tmp_path):
    run = session(tmp_path)
    incomplete = replace(run, recipe=replace(run.recipe, rules=run.recipe.rules[:1]))
    assert "missing_disposition" in {g.reason for g in incomplete.preview().blockers}
    old = run.preview()
    (run.private / "evidence/check").write_bytes(b"changed")
    with pytest.raises(MigrationError, match="source_changed"):
        run.apply(old.digest)
    assert not run.vault.exists()


def test_link_and_case_collisions_cannot_write_outside_the_target(tmp_path):
    run = session(tmp_path)
    destination = tmp_path / "personal"
    destination.write_text("owner", encoding="utf-8")
    (run.source / "linked").symlink_to(destination)
    with pytest.raises(MigrationError, match="unsupported_file"):
        run.preview()
    assert destination.read_text(encoding="utf-8") == "owner"
    assert not run.vault.exists()


def test_invalid_backup_or_missing_private_files_block_activation(tmp_path):
    run = session(tmp_path)
    (run.private / "release.txt").unlink()
    with pytest.raises(MigrationError, match="missing_environment"):
        run.apply(run.preview().digest)
    assert not run.vault.exists()


@pytest.mark.parametrize("log", ["Feedback", "Issues"])
def test_an_existing_neutral_development_root_is_preserved(tmp_path, log):
    from beadloom.doc_sync.issue_numbers import check_issue_numbers, declared_log

    run = session(tmp_path)
    source = run.source
    planning = source / "planning"
    (source / ".claude/development").rename(planning)
    if log == "Issues":
        for name in ("Feedback.md", "Feedback", "archive/Feedback-closed.md"):
            (planning / name).rename(planning / name.replace("Feedback", log))
    config = source / ".beadloom/config.yml"
    config.write_text(
        config.read_text(encoding="utf-8")
        .replace(".claude/development", "planning")
        .replace("Feedback", log)
        + f"old_log: planning/{log}.md\n",
        encoding="utf-8",
    )
    run = replace(run, recipe=replace(run.recipe, old_home="planning", home="planning"))
    plan = run.preview()
    assert not plan.blockers
    installed = run.apply(plan.digest)
    home = installed.root / "planning"
    config = yaml.safe_load((installed.root / ".beadloom/config.yml").read_bytes())
    assert config["old_log"] == "planning/archive/Issues-source.md"
    declaration = declared_log(installed.root)
    assert declaration.log == home / "Issues.md" and declaration.ledger == home / "Issues"
    report = check_issue_numbers(installed.root)
    assert report.passed and report.entries == report.claims == 2
    assert (home / "archive/Issues-source.md").read_bytes() == (
        planning / f"{log}.md"
    ).read_bytes()
    assert b"Issues/0002.md" in (home / "Issues.md").read_bytes()
    record = (home / "Issues/0002.md").read_bytes()
    assert b"Count refunds" in record
    assert record.count((planning / log / "0002.md").read_bytes()) == 1
    assert not (installed.root / "development").exists()


@pytest.mark.parametrize("home", ["plan+docs", "R&D"])
def test_literal_destination_is_readable_by_document_consumers(tmp_path, home):
    from beadloom.infrastructure.doc_roots import resolve_doc_spaces, work_features

    run = session(tmp_path)
    run = replace(run, recipe=replace(run.recipe, home=home))
    plan = run.preview()
    assert not plan.blockers
    root = run.apply(plan.digest).root
    assert work_features(root) == f"{home}/docs/features"
    assert not resolve_doc_spaces(root).config_errors


@pytest.mark.parametrize("name", ["config.yml", "flow.yml"])
def test_an_empty_configuration_is_not_an_absent_file(tmp_path, name):
    run = session(tmp_path)
    write(run.source, f".beadloom/{name}", "")
    assert "invalid_configuration" in {g.reason for g in run.preview().blockers}


@pytest.mark.parametrize("home", ["planning[old]", "plan*", "plan?"])
def test_migration_refuses_pattern_roots_before_staging(tmp_path, home):
    run = session(tmp_path)
    run = replace(run, recipe=replace(run.recipe, home=home))
    assert "invalid_development_root" in {g.reason for g in run.preview().blockers}


@pytest.mark.parametrize("in_place", [True, False])
@pytest.mark.parametrize(
    "extra", ["Issues/notes.md", "Issues/0099.md", "Issues/tmp/note", "Issues"]
)
def test_unowned_paths_cannot_enter_the_issue_collection(tmp_path, in_place, extra):
    run = session(tmp_path)
    if in_place:
        (run.source / run.recipe.old_home).rename(run.source / "planning")
        config = run.source / ".beadloom/config.yml"
        config.write_bytes(config.read_bytes().replace(b".claude/development", b"planning"))
        run = replace(run, recipe=replace(run.recipe, old_home="planning", home="planning"))
    write(run.source, f"{run.recipe.old_home}/{extra}", "private notes\n")
    before = tree(run.source)
    plan = run.preview()
    assert (f"{run.recipe.home}/{extra}", "destination_collision") in {
        (g.path, g.reason) for g in plan.blockers
    }
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert tree(run.source) == before and not run.vault.exists()


def test_staging_verifies_the_complete_collection_before_binding(tmp_path, monkeypatch):
    import migration.switch as switch

    run = session(tmp_path)
    original = switch.atomic

    def extra(path, *args, **kwargs):
        original(path, *args, **kwargs)
        if path.name == "Issues.md":
            (path.parent / "Issues/private").mkdir(parents=True)

    monkeypatch.setattr(switch, "atomic", extra)
    with pytest.raises(MigrationError, match="unexpected_issue"):
        run.apply(run.preview().digest)
    assert run.active() is None and not (run.vault / "authority").exists()


@pytest.mark.parametrize("ledger", ["Feedback", "Issues/0001.md"])
def test_generated_issues_cannot_replace_an_unrelated_file_or_a_ledger_directory(tmp_path, ledger):
    run = session(tmp_path)
    (run.source / ".claude/development").rename(run.source / "planning")
    write(
        run.source,
        ".beadloom/config.yml",
        f"issue_log:\n  path: planning/Feedback.md\n  ledger: planning/{ledger}\n",
    )
    run = replace(run, recipe=replace(run.recipe, old_home="planning", home="planning"))
    dest = "planning/Issues/0001.md"
    if ledger == "Feedback":
        write(run.source, dest, "Unrelated file\n")
    else:
        (run.source / dest).mkdir(parents=True)
    before = tree(run.source)
    plan = run.preview()
    assert (dest, "destination_collision") in {(g.path, g.reason) for g in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert tree(run.source) == before and not run.vault.exists()


def test_identical_issue_bodies_cannot_hide_conflicting_dispositions(tmp_path):
    run = session(tmp_path)
    old = ".claude/development"
    body = "2. Count refunds\n"
    write(run.source, f"{old}/Feedback.md", "## Open Issues\n" + body)
    write(run.source, f"{old}/archive/Feedback-closed.md", "## Closed Issues\n" + body)
    plan = run.preview()
    assert "conflicting_issue_disposition" in {gap.reason for gap in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert not run.vault.exists()
    write(run.source, f"{old}/Feedback.md", "## Closed Issues\n" + body)
    agreed = run.preview()
    assert not agreed.blockers
    assert agreed.book.get(2).status == "closed"
    assert agreed.book.get(2).original.count(body) == 1


@pytest.mark.parametrize(
    ("left", "right", "reason"),
    [
        ("Closed\n2. Refund", "Excluded\n2. Refund", "conflicting_issue_disposition"),
        ("Excluded\n2. Refund", "Closed\n2. Refund", "conflicting_issue_disposition"),
        (
            "Closed\n2. Refund **CLOSED**",
            "Excluded\n2. Refund **CLOSED**",
            "conflicting_issue_disposition",
        ),
        ("Closed\n2. Refund", "Closed\n2. Login", "conflicting_issue_description"),
        (
            "Closed\n2. Refund\n    Wrong amount",
            "Closed\n2. Refund\n    Wrong account",
            "conflicting_issue_description",
        ),
        (
            "Closed numbers that must stay written\n2. ~~[2026-10-10] [LOW] Refund~~ **CLOSED**",
            "Closed\n2. [2026-10-10] [LOW] Login\n    Separate report.",
            "conflicting_issue_description",
        ),
        (
            "Closed numbers that must stay written\n"
            "2. ~~[2026-10-10] [LOW] Refund~~ **CLOSED** (verified 2026-10-12)",
            "Closed\n2. [2026-10-10] [LOW] Login\n    Closed 2026-10-12.",
            "conflicting_issue_description",
        ),
        (
            "Closed numbers that must stay written\n"
            "2. ~~[2026-10-10] [LOW] Refund~~ **CLOSED** (APP-042, shop-8)",
            "Closed\n2. [2026-10-10] [LOW] Login\n    APP-042, shop-9.",
            "conflicting_issue_description",
        ),
    ],
)
def test_conflicting_issue_sources_block_conversion(tmp_path, left, right, reason):
    run = session(tmp_path)
    old = run.recipe.old_home
    write(run.source, f"{old}/Feedback.md", f"## {left}\n")
    write(run.source, f"{old}/archive/Feedback-closed.md", f"## {right}\n")
    plan = run.preview()
    assert reason in {g.reason for g in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert not run.vault.exists()


@pytest.mark.parametrize(
    ("summary", "full"),
    [
        ("Refund failure", "Refund failure"),
        ("~~Refund failure~~ **CLOSED**", "Refund failure"),
        ("~~Refund failure~~ **CLOSED**", "~~Refund failure~~ **CLOSED (verified 2026-10-10)**"),
        (
            "~~[2026-10-10] [LOW] Refund~~ **CLOSED** (shop-8)",
            "[2026-10-10] [LOW] Returned amount incorrect",
        ),
    ],
)
def test_an_archive_pointer_preserves_the_full_historical_record(tmp_path, summary, full):
    run = session(tmp_path)
    old = run.recipe.old_home
    write(
        run.source,
        f"{old}/Feedback.md",
        f"## Closed numbers that must stay written\n2. {summary}\n",
    )
    write(
        run.source,
        f"{old}/archive/Feedback-closed.md",
        f"## Closed Issues\n- 2. {full}\n    Evidence for shop-8.\n",
    )
    if full == "[2026-10-10] [LOW] Returned amount incorrect":
        assert "conflicting_issue_description" in {g.reason for g in run.preview().blockers}
        run = replace(run, recipe=replace(run.recipe, issue_pairs=(_review_pair(run, 2),)))
    plan = run.preview()
    assert not plan.blockers
    entry = plan.book.get(2)
    assert entry.status == "closed" and summary in entry.original and full in entry.original
    assert entry.original.count("Evidence for shop-8.") == 1


@pytest.mark.parametrize(
    ("heading", "expected"),
    [
        ("Unclosed issues", "open"),
        ("Deferred", "deferred"),
        ("Reopened Issues", "reopened"),
        ("Retired", "retired"),
        ("Improvements", "open"),
        ("Excluded Issues", "excluded"),
        ("Closed and deferred", None),
        ("Pending review", None),
    ],
)
def test_section_dispositions_are_explicit(tmp_path, heading, expected):
    run = session(tmp_path)
    write(run.source, ".claude/development/Feedback.md", f"## {heading}\n2. Refund\n")
    plan = run.preview()
    if expected is None:
        assert "unknown_issue_disposition" in {g.reason for g in plan.blockers}
    else:
        assert not plan.blockers
        assert plan.book.entries[2].status == expected
        assert f"Current status · {expected}".encode() in plan.images["development/Issues/0002.md"]


@pytest.mark.parametrize(
    ("heading", "expected"),
    [
        ("APP-042 S4 · 2026-10-10", "closed"),
        ("APP-042 release preparation · 2026-10-10", "closed"),
        ("Moved from Improvements on 2026-10-10", "closed"),
        ("Closed by APP-042 (PR #98, 2026-10-10)", "closed"),
        ("APP-042 Deferred · 2026-10-10", None),
    ],
)
def test_only_known_archive_groupings_imply_closure(tmp_path, heading, expected):
    run = session(tmp_path)
    write(
        run.source,
        ".claude/development/archive/Feedback-closed.md",
        f"## {heading}\n1. Earlier decision\n",
    )
    plan = run.preview()
    if expected is None:
        assert "unknown_issue_disposition" in {g.reason for g in plan.blockers}
    else:
        assert not plan.blockers and plan.book.get(1).status == expected


def test_two_different_descriptions_never_merge_by_number(tmp_path):
    run = session(tmp_path)
    write(run.source, ".claude/development/Feedback.md", "2. One\n2. Another\n")
    assert "duplicate_number" in {g.reason for g in run.preview().blockers}
    with pytest.raises(MigrationError):
        run.apply(run.preview().digest)


@pytest.mark.parametrize("kind", ["linked", "hook", "alternate"])
def test_unrecoverable_external_git_inputs_stop_before_backing_up(tmp_path, kind):
    run = session(tmp_path)
    if kind == "linked":
        write(run.source, ".git/worktrees/other/gitdir", "/outside")
    elif kind == "hook":
        git(run.source, "config", "core.hooksPath", "../elsewhere")
    else:
        write(run.source, ".git/objects/info/alternates", "/outside")
    with pytest.raises(MigrationError):
        run.apply(run.preview().digest)
    assert not run.vault.exists()


def test_command_line_inventory_reports_hashes_without_private_data(tmp_path, monkeypatch, capsys):
    import sys
    from dataclasses import asdict

    from migration.__main__ import main

    run = session(tmp_path)
    plan = asdict(run.recipe)
    plan.pop("items")
    path = tmp_path / "recipe.json"
    path.write_text(json.dumps(plan), encoding="utf-8")
    monkeypatch.setattr(
        sys, "argv", ["migration", "preview", "--source", str(run.source), "--recipe", str(path)]
    )
    assert main() == 0
    report = capsys.readouterr().out
    assert "private role" not in report and "local-only" not in report
    assert json.loads(report)["records"] == [1, 2]
    assert not run.vault.exists()
    write(run.source, ".claude/CLAUDE.md", "edited")
    assert main() == 1
    assert "modified_managed_file" in capsys.readouterr().out
    path.write_text("{}", encoding="utf-8")
    assert main() == 2
    assert "error" in json.loads(capsys.readouterr().out)


def test_mixed_guide_without_an_exact_previous_table_is_never_replaced(tmp_path):
    run = session(tmp_path)
    write(run.source, ".beadloom/AGENTS.md", "# Beadloom — Agent Instructions\n\nManual guidance.")
    plan = run.preview()
    assert "unverified_instruction_change" in {gap.reason for gap in plan.blockers}
    with pytest.raises(MigrationError):
        run.apply(plan.digest)
    assert not run.vault.exists()


@pytest.mark.parametrize("cut", ["dev", "approval", "rejection", "all"])
def test_open_work_needs_new_proofs_on_the_original_graph(tmp_path, cut):
    from tests.support.findings_on_the_base import commit_change
    from tests.support.role_authority import Scenario, green, publication
    from tests.support.transfer_authority import prepared
    from tests.support.work_migration import assigned, reconnect

    from beadloom.application.work.role_model import Complete
    from beadloom.application.work.tracker import TrackerError

    project = prepared(tmp_path / "assigned", versioned=True, issues=())
    scenario = Scenario(tmp_path, project=project)
    source = scenario.rig.controls.root
    commit_change(source, "src/orders.py", "def count(rows): return sum(rows)\n", bead="ORD-17")
    candidate = "git:" + git(source, "rev-parse", "HEAD")
    scenario.finish("dev", at=candidate)
    if cut != "dev":
        scenario.finish("test")
        scenario.review("request_changes" if cut == "rejection" else "approve")
    if cut == "all":
        scenario.finish("tech-writer")
    run = assigned(tmp_path, scenario.project)
    old = run.recipe.items[0]
    result = run.apply(run.preview().digest)
    new = reconnect(run, scenario)
    assert new.created.tasks == old.created.tasks == scenario.ids
    assert new.history == old.history and new.notes == old.notes
    assert new.round == old.round + 1 and not new.current("approve")
    assert not new.current("finish_role") and not new.measurements
    assert scenario.coordinator().inspect().ready == (scenario.ids["dev"],)
    with pytest.raises(TrackerError, match="roles_incomplete"):
        scenario.coordinator().certificate()
    if cut == "rejection":
        assert new.rework_findings("dev") == ("R1",)
    for role, task in scenario.ids.items():
        resume = scenario.review if role == "review" else scenario.finish
        args = () if role == "review" else (role,)
        resume(*args, claim=max(new.claims[task].generation, 1), lease="new-" + role)
    cert = scenario.coordinator().certificate()
    assert {e.subject.task for e in cert.finished} == set(scenario.ids.values())
    assert all(e.subject.epoch == result.epoch for e in (*cert.finished, *cert.reviews))
    assert scenario.project.tracker.events.count("allocate") == 1
    scenario.channel = publication(cert)
    scenario.remote = green(cert)
    actor = scenario.coordinator()
    actor.apply(actor.inspect(), Complete(candidate), "final")
    assert scenario.coordinator().inspect().actions == ()
    assert sum(str(r).count("WORK COMPLETE") for r in project.tracker.read()) == 1


@pytest.mark.parametrize("point", ["first", "before_latch", "after_latch"])
def test_conversion_is_fenced_even_inside_publication(tmp_path, monkeypatch, point):
    from beadloom.infrastructure.work_host.journal import Journal, JournalError, Operations

    run = session(tmp_path)
    plan = run.preview()
    publish = Operations.publish

    def stop(tx, request, body, receipt):
        if request.key == "@publication" and point == "after_latch":
            publish(tx, request, body, receipt)
            raise OSError("interruption")
        if point == "first" or request.key == "@publication":
            raise OSError("interruption")
        publish(tx, request, body, receipt)

    with monkeypatch.context() as patch:
        patch.setattr(Operations, "publish", stop)
        with pytest.raises(OSError, match="interruption"):
            run.apply(plan.digest)
    state = json.loads((run.vault / "state.json").read_bytes())
    assert run.active() is None
    journal = Journal(run.vault / "authority", "shop", state["epoch"])
    with pytest.raises(JournalError, match="not_active"), journal.locked():
        pytest.fail("ordinary request admitted")
    with pytest.raises(JournalError, match="conversion_mismatch"):
        journal.stage_conversion(plan.digest, {"@project-records": "unapproved payload"})
    assert replace(run).apply(plan.digest).epoch == state["epoch"]
    with pytest.raises(JournalError, match="not_active"):
        journal.stage_conversion(plan.digest, {"@project-records": "unapproved payload"})
    with journal.locked() as tx:
        assert tx.read("@publication").version == tx.read("@project-records").version == 1
        assert tx.read("@publication").payload == plan.digest


@pytest.mark.parametrize("target", ["@publication", "@project-records", "ORD-17", "receipt"])
def test_a_changed_import_cannot_resume_after_publication(tmp_path, monkeypatch, target):
    import sqlite3
    from contextlib import closing

    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned

    from beadloom.infrastructure.work_host.journal import JournalError, Operations

    scenario = Scenario(tmp_path / "assigned")
    scenario.finish("dev")
    run = assigned(tmp_path, scenario.project)
    approved = run.preview().digest
    publish = Operations.publish

    def stop(tx, request, body, receipt):
        publish(tx, request, body, receipt)
        if request.key == "@publication":
            raise OSError("after latch")

    with monkeypatch.context() as patch:
        patch.setattr(Operations, "publish", stop)
        with pytest.raises(OSError, match="after latch"):
            run.apply(approved)
    with closing(sqlite3.connect(run.vault / "authority/journal.db")) as db, db:
        if target == "receipt":
            db.execute("UPDATE requests SET receipt='tampered' WHERE item='@publication'")
        else:
            db.execute("UPDATE items SET payload='tampered' WHERE item=?", (target,))
    before = tree(run.vault)
    with pytest.raises(JournalError, match="conversion_mismatch"):
        replace(run).apply(approved)
    assert run.active() is None and tree(run.vault) == before


def test_migration_does_not_skip_the_current_rework_round(tmp_path):
    from tests.support.role_authority import B, Scenario
    from tests.support.work_migration import assigned, reconnect

    from beadloom.application.work.role_model import Rework

    scenario = Scenario(tmp_path / "source")
    scenario.through_test()
    old = scenario.review("request_changes")
    coordinator = scenario.coordinator()
    coordinator.apply(coordinator.inspect(), Rework(B, old.request), "return")
    run = assigned(tmp_path, scenario.project)
    run.apply(run.preview().digest)
    new = reconnect(run, scenario)
    assert new.rework_findings("dev") == ("R1",)
    assert scenario.coordinator().inspect().ready == (scenario.ids["dev"],)


def _lost_rebind(tmp_path, *, before=False):
    """The staged tracker has a live image independent of its export."""
    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned

    scenario = Scenario(tmp_path / "source")
    scenario.through_test()
    run = assigned(tmp_path, scenario.project)
    target = run.vault / "candidate"
    original = run.operator.live(run.source)
    live = {target: original}
    calls = []

    def rebind(repo, rows):
        assert repo == target
        calls.append(repo)
        if before and len(calls) == 1:
            raise ConnectionError("before tracker write")
        live[repo] = "".join(json.dumps(row) + "\n" for row in rows).encode()
        run.operator.rebind(repo, rows)
        if len(calls) == 1:
            raise ConnectionError("after tracker write")

    operator = replace(run.operator, live=lambda repo: live.get(repo, original), rebind=rebind)
    attempt = replace(run, operator=operator)
    approved = attempt.preview().digest
    with pytest.raises(ConnectionError, match="before" if before else "after"):
        attempt.apply(approved)
    assert attempt.active() is None
    return attempt, approved, scenario, live, calls


@pytest.mark.parametrize("before", [False, True])
def test_an_interrupted_tracker_rebind_retries_only_an_untouched_preimage(tmp_path, before):
    from tests.support.work_migration import reconnect

    run, approved, scenario, live, calls = _lost_rebind(tmp_path, before=before)
    state = json.loads((run.vault / "state.json").read_bytes())
    original = tree(run.source)
    result = replace(run).apply(approved)
    assert run.active() == result and result.epoch == state["epoch"]
    assert calls == [result.root] * (2 if before else 1)
    assert (result.root / ".beads/issues.jsonl").read_bytes() == live[result.root]
    item = reconnect(run, scenario)
    assert item.created.tasks == scenario.ids and not any(c.closed for c in item.claims.values())
    assert scenario.coordinator().inspect().ready == (scenario.ids["dev"],)
    assert tree(run.source) == original == tree(run.vault / "backup/repository")


@pytest.mark.parametrize("change", ["partial", "comment", "live", "export", "file", "settings"])
def test_a_partial_or_unrelated_change_cannot_be_adopted_as_a_lost_ack(tmp_path, change):
    run, approved, _, live, calls = _lost_rebind(tmp_path)
    root = run.vault / "candidate"
    export = root / ".beads/issues.jsonl"
    original = run.operator.live(run.source)
    if change == "live":
        live[root] = original
    elif change == "export":
        export.write_bytes(original)
    elif change in {"file", "settings"}:
        write(root, "pending.txt" if change == "file" else ".beads/config.yaml", "later work")
    else:
        rows = [json.loads(line) for line in live[root].splitlines()]
        if change == "partial":
            rows[0] = json.loads(original.splitlines()[0])
        else:
            rows[0].setdefault("messages", []).append("newer comment")
        live[root] = "".join(json.dumps(row) + "\n" for row in rows).encode()
        export.write_bytes(live[root])
    previous = tree(run.vault)
    with pytest.raises(MigrationError):
        replace(run).apply(approved)
    assert calls == [root] and run.active() is None
    assert tree(run.vault) == previous


def test_a_withdrawn_offer_waiting_for_a_maintainer_cannot_be_migrated(tmp_path):
    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned

    from beadloom.application.work.transfer import Transfers
    from beadloom.application.work.transfer_model import Offer, Withdraw

    scenario = Scenario(tmp_path / "source")
    scenario.take("dev")
    sender = Transfers(
        scenario.rig.journal, scenario.controls("dev"), scenario.ports(), scenario.rooms
    )
    sender.apply(sender.inspect(), Offer(1, "recipient"), "offer")
    supervisor = scenario.controls("dev", principal="supervisor", lease="supervisor-lease")
    recovery = Transfers(
        scenario.rig.journal, supervisor, scenario.ports(), scenario.rooms, maintainer=True
    )
    recovery.apply(recovery.inspect(), Withdraw(1, "sender unavailable"), "withdraw")
    run = assigned(tmp_path, scenario.project)
    claim = run.recipe.items[0].claims[scenario.ids["dev"]]
    assert claim.retirement and not claim.offered_to and not claim.lease
    before = tree(run.source)
    plan = run.preview()
    assert "pending_transfer" in {gap.reason for gap in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert not run.vault.exists() and tree(run.source) == before


def test_migration_of_partly_completed_rework_retains_the_original_findings(tmp_path):
    from tests.support.role_authority import B, C, Scenario
    from tests.support.work_migration import assigned, reconnect

    from beadloom.application.work.role_model import Rework

    scenario = Scenario(tmp_path / "source")
    scenario.through_test()
    old = scenario.review("request_changes")
    coordinator = scenario.coordinator()
    coordinator.apply(coordinator.inspect(), Rework(B, old.request), "return")
    scenario.finish("dev", at=C, claim=2, lease="new-dev")
    run = assigned(tmp_path, scenario.project)
    run.apply(run.preview().digest)
    new = reconnect(run, scenario)
    assert new.round == 3 and new.rework_findings("dev") == new.rework_findings("test") == ("R1",)
    assert new.required_resolutions(scenario.ids["review"]) == ("R1",)
    assert new.rework_findings("review") == ()
    assert scenario.coordinator().inspect().ready == (scenario.ids["dev"],)


def test_staged_changes_before_the_adapter_was_requested_are_never_adopted(tmp_path):
    from migration.assignments import bind
    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned

    scenario = Scenario(tmp_path / "source")
    scenario.through_test()
    run = assigned(tmp_path, scenario.project)
    approved = run.preview().digest

    def stop(phase):
        if phase == "staged":
            raise ConnectionError("before rebind")

    with pytest.raises(ConnectionError, match="before rebind"):
        run.apply(approved, checkpoint=stop)
    expected = bind(scenario.project.tracker.read(), run.recipe)
    run.operator.rebind(run.vault / "candidate", expected)
    before = tree(run.vault)
    with pytest.raises(MigrationError, match="candidate_changed"):
        run.apply(approved)
    assert run.active() is None and tree(run.vault) == before


def test_legacy_embedded_store_without_verified_identity_blocks_even_with_zero_items(tmp_path):
    run = session(tmp_path)
    write(run.source, ".beads/metadata.json", '{"database":"beads.db"}')
    write(run.source, ".beads/embeddeddolt/shop/.dolt/repo_state.json", "{}")
    assert "tracker_identity" in {gap.reason for gap in run.preview().blockers}
    with pytest.raises(MigrationError):
        run.apply(run.preview().digest)
    assert not run.vault.exists()


@pytest.mark.parametrize("reason", ["missing", "no", "integer"])
def test_a_hold_needs_independent_positive_approval(tmp_path, reason):
    from migration import Hold

    run = session(tmp_path)
    row = dict(id="shop-a", issue_type="epic", status="open")
    write(run.source, ".beads/issues.jsonl", json.dumps(row) + "\n")
    decision = Hold(row["id"], fingerprint(row), "epic", "approved-1")
    run = replace(run, recipe=replace(run.recipe, holds=(decision,)))
    if reason != "missing":
        run = replace(
            run,
            operator=replace(
                run.operator, check_hold=lambda _: 1 if reason == "integer" else False
            ),
        )
    with pytest.raises(MigrationError, match="hold_unverified"):
        run.apply(run.preview().digest)
    assert not run.vault.exists()


@pytest.mark.parametrize(
    ("kind", "updates"),
    [
        ("returned", {"status": "in_progress"}),
        ("returned", {"assignee": "held"}),
        ("returned", {"metadata": {"beadloom_item": "ORD-17"}}),
        ("returned", {"started_at": ""}),
        ("epic", {}),
        ("epic", {"issue_type": "epic", "status": "closed"}),
        ("epic", {"issue_type": "epic", "metadata": {"beadloom_role": "dev"}}),
        ("queue", {"metadata": {"holder": "another", "waiters": ["a"]}}),
        ("queue", {"metadata": {"waiters": "a"}}),
        ("queue", {"metadata": {"waiters": ["a"]}, "id": "shop-1"}),
        ("other", {}),
    ],
)
def test_a_hold_cannot_mask_unapproved_work(tmp_path, kind, updates):
    from migration import Hold

    run = session(tmp_path)
    row = dict(
        id="shop-merge-slot" if kind == "queue" else "shop-x",
        issue_type="task",
        status="open",
        started_at="2026-01-02T03:04:05Z",
    )
    row.update(updates)
    write(run.source, ".beads/issues.jsonl", json.dumps(row) + "\n")
    hold = Hold(row["id"], fingerprint(row), kind, "verified")
    plan = replace(run, recipe=replace(run.recipe, holds=(hold,))).preview()
    assert "invalid_hold" in {gap.reason for gap in plan.blockers}


def _native_assignment(tmp_path, monkeypatch):
    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned

    scenario = Scenario(tmp_path / "assigned")
    run = assigned(tmp_path, scenario.project)
    project = "5682a342-7817-4564-90af-d9937b07c067"
    settings = dict(backend="dolt", dolt_mode="embedded", dolt_database="shop", project_id=project)
    write(run.source, ".beads/metadata.json", json.dumps(settings))
    write(
        run.source,
        ".beads/embeddeddolt/shop/.dolt/repo_state.json",
        '{"remotes": {}, "backups": {}}',
    )
    identities = {
        run.source: scenario.project.tracker.identity,
        run.vault / "candidate": "new-store",
    }

    class Native:
        def __init__(self, root, *, tracker_id):
            assert tracker_id == project
            self.identity = identities.get(root, "restore-test")

    monkeypatch.setattr("migration.switch.BeadsTracker", Native)
    monkeypatch.setattr(
        "migration.switch.embedded_identity",
        lambda root, *, tracker_id: Native(root, tracker_id=tracker_id).identity,
    )
    return (
        replace(run, recipe=replace(run.recipe, tracker_project_id=project)),
        scenario,
        identities,
    )


def test_native_assignment_resumes_with_the_candidate_store_identity(tmp_path, monkeypatch):
    from tests.support.work_migration import reconnect

    run, scenario, identities = _native_assignment(tmp_path, monkeypatch)
    installed = run.apply(run.preview().digest)
    item = reconnect(run, scenario)
    assert item.tracker_id == identities[installed.root] != identities[run.source]
    assert set(item.claims) == set(run.recipe.items[0].claims)


@pytest.mark.parametrize("when", ["staged", "bound", "published"])
def test_a_same_content_store_swap_does_not_inherit_the_journal(tmp_path, monkeypatch, when):
    run, _, identities = _native_assignment(tmp_path, monkeypatch)

    def swap(phase):
        if phase == when:
            identities[run.vault / "candidate"] = "other"

    with pytest.raises(MigrationError, match="tracker_identity"):
        run.apply(run.preview().digest, checkpoint=swap)
    assert run.active() is None


def test_source_items_must_bind_the_observed_store_before_copy(tmp_path, monkeypatch):
    run, _, identities = _native_assignment(tmp_path, monkeypatch)
    identities[run.source] = "other"
    with pytest.raises(MigrationError, match="tracker_identity"):
        run.apply(run.preview().digest)
    assert not run.vault.exists()


@pytest.mark.parametrize("external", ["remotes", "backups"])
def test_native_store_must_not_synchronise_to_an_old_target(tmp_path, monkeypatch, external):
    run, _, _ = _native_assignment(tmp_path, monkeypatch)
    write(
        run.source,
        ".beads/embeddeddolt/shop/.dolt/repo_state.json",
        json.dumps({external: {"old": {"url": "file:///old"}}}),
    )
    assert "external_tracker_target" in {gap.reason for gap in run.preview().blockers}


def test_embedded_lock_marker_is_preserved_without_admitting_another_database(
    tmp_path, monkeypatch
):
    run, _, _ = _native_assignment(tmp_path, monkeypatch)
    lock = write(run.source, ".beads/embeddeddolt/.lock", "")
    assert not run.preview().blockers
    lock.write_text("unexpected", encoding="utf-8")
    assert "missing_live_snapshot" in {gap.reason for gap in run.preview().blockers}
    lock.write_text("", encoding="utf-8")
    write(run.source, ".beads/embeddeddolt/other/.dolt/repo_state.json", "{}")
    assert "missing_live_snapshot" in {gap.reason for gap in run.preview().blockers}


def test_redirect_only_cannot_be_treated_as_an_export_only_project(tmp_path):
    run = session(tmp_path)
    write(run.source, ".beads/redirect", "../other")
    assert "tracker_identity" in {gap.reason for gap in run.preview().blockers}


def test_published_installation_rechecks_the_store_without_freezing_legitimate_new_work(
    tmp_path, monkeypatch
):
    run, _, identities = _native_assignment(tmp_path, monkeypatch)
    approved = run.preview().digest
    result = run.apply(approved)
    write(result.root, "later.txt", "real work")
    assert run.active() == run.apply(approved) == result
    identities[result.root] = "replacement"
    with pytest.raises(MigrationError, match="tracker_identity"):
        run.active()
    with pytest.raises(MigrationError, match="tracker_identity"):
        run.apply(approved)


@pytest.mark.parametrize("meta", [{"holder": "another"}, {"waiters": ["another"]}])
def test_allocator_cannot_import_a_queue_as_work(tmp_path, meta):
    from migration.assignments import bind
    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned

    scenario = Scenario(tmp_path / "assigned")
    run = assigned(tmp_path, scenario.project)
    rows = scenario.project.tracker.read()
    rows[0]["metadata"].update(meta)
    with pytest.raises(MigrationError, match="reserved_tracker_record"):
        bind(rows, run.recipe)


def test_empty_merge_slot_cannot_enter_the_backlog_or_use_an_epic_hold(tmp_path):
    from migration import Hold
    from migration.assignments import bind

    run = session(tmp_path)
    row = dict(id="shop-merge-slot", status="open", issue_type="epic")
    with pytest.raises(MigrationError, match="invalid_backlog"):
        bind([row], replace(run.recipe, backlog=((row["id"], fingerprint(row)),)))
    hold = Hold(row["id"], fingerprint(row), "epic", "authorised")
    with pytest.raises(MigrationError, match="invalid_hold"):
        bind([row], replace(run.recipe, holds=(hold,)))


def test_native_export_uses_only_a_verified_private_copy(tmp_path, monkeypatch):
    from migration import native_export

    run, _, _ = _native_assignment(tmp_path, monkeypatch)
    original = tree(run.source)

    def simulate_export(args, *, cwd):
        from pathlib import Path
        from types import SimpleNamespace

        copy = Path(cwd)
        assert not copy.is_relative_to(run.source)
        assert str(copy / ".beads/embeddeddolt") == args[args.index("--db") + 1]
        assert not (copy / ".beads/issues.jsonl").exists()
        assert not (copy / ".git").exists()
        write(copy, ".beads/export-state.json", "automatic side effect")
        Path(args[args.index("-o") + 1]).write_bytes(b"native snapshot")
        return SimpleNamespace(ok=True)

    monkeypatch.setattr("migration.switch.run_bd", simulate_export)
    assert (
        native_export(run.source, tracker_project_id=run.recipe.tracker_project_id)
        == b"native snapshot"
    )
    assert tree(run.source) == original


def test_last_verifier_cannot_publish_after_swapping_the_candidate(tmp_path, monkeypatch):
    run, _, identities = _native_assignment(tmp_path, monkeypatch)
    original = run.operator.verify

    def swap_in_verifier(repo, epoch):
        control = original(repo, epoch)
        if run._read()["phase"] == "published":
            identities[repo] = "new"
        return control

    run = replace(run, operator=replace(run.operator, verify=swap_in_verifier))
    with pytest.raises(MigrationError, match="tracker_identity"):
        run.apply(run.preview().digest)
    assert run._read()["phase"] == "published"
    assert run.active() is None


def test_native_export_rejects_replaced_scratch_store(tmp_path, monkeypatch):
    from pathlib import Path
    from types import SimpleNamespace

    from migration import native_export

    run, _, identities = _native_assignment(tmp_path, monkeypatch)

    def simulate_swap(args, *, cwd):
        identities[Path(cwd)] = "swapped"
        Path(args[args.index("-o") + 1]).write_bytes(b"other")
        return SimpleNamespace(ok=True)

    monkeypatch.setattr("migration.switch.run_bd", simulate_swap)
    with pytest.raises(MigrationError, match="tracker_changed"):
        native_export(run.source, tracker_project_id=run.recipe.tracker_project_id)


@pytest.mark.parametrize(
    "settings", ["tools: [claude]\n", "tools:\n  - cursor\n", "# Keep\ntools: [cursor]\n"]
)
def test_retiring_the_last_flow_setting_preserves_an_empty_mapping(tmp_path, settings):
    import yaml

    run = session(tmp_path)
    write(run.source, ".beadloom/flow.yml", settings)
    plan = run.preview()
    assert not plan.blockers
    output = plan.images[".beadloom/flow.yml"]
    assert yaml.safe_load(output) == {}
    assert (b"# Keep" in output) == ("# Keep" in settings)


def test_an_approved_roadmap_rewrite_preserves_relative_links(tmp_path):
    run = session(tmp_path)
    path = ".claude/development/ROADMAP.md"
    write(
        run.source,
        path,
        "# Strategy\n[brief](../../.claude/development/docs/features/ORD-17/BRIEF.md)\n",
    )
    run = replace(run, recipe=replace(run.recipe, rewrite=(path,)))
    root = run.apply(run.preview().digest).root
    result = (root / "development/ROADMAP.md").read_text(encoding="utf-8")
    assert "[brief](../development/docs/features/ORD-17/BRIEF.md)" in result
    assert (root / "development/../development/docs/features/ORD-17/BRIEF.md").is_file()


@pytest.mark.parametrize("document", ["ROADMAP.md", "docs/features/ORD-17/BRIEF.md"])
def test_rewrite_resolves_relative_log_and_archive_links(tmp_path, document):
    run = session(tmp_path)
    path = f"{run.recipe.old_home}/{document}"
    local = "../" * document.count("/")
    external = "[web](https://example.invalid/?p=Feedback.md)"
    write(
        run.source,
        path,
        f"# Plan\n[log]({local}Feedback.md?all#open) {external}"
        f"[past](./{local}archive/Feedback-closed.md#closed) {local}Feedback.md.bak\n",
    )
    run = replace(run, recipe=replace(run.recipe, rewrite=(path,)))
    root = run.apply(run.preview().digest).root
    moved = root / "development" / document
    body = moved.read_text(encoding="utf-8")
    assert f"[log]({local}archive/Issues-source.md?all#open) {external}" in body
    assert f"[past](./{local}archive/Issues-history.md#closed) {local}Feedback.md.bak" in body
    for name in ("Issues-source.md", "Issues-history.md"):
        assert (moved.parent / local / "archive" / name).is_file()


def test_rewriting_a_short_root_leaves_other_paths_and_urls_alone(tmp_path):
    run = session(tmp_path)
    (run.source / ".claude/development").rename(run.source / "dev")
    config = run.source / ".beadloom/config.yml"
    config.write_bytes(config.read_bytes().replace(b".claude/development", b"dev"))
    untouched = "nodev/file.md some/dev/book.md non-dev/file.md https://host/dev/Feedback.md"
    write(
        run.source,
        "README.md",
        f"[ok](./dev/file.md) dev/Feedback.md#open dev/Feedback.md.bak\n{untouched}\n",
    )
    run = replace(run, recipe=replace(run.recipe, old_home="dev", rewrite=("README.md",)))
    plan = run.preview()
    assert not plan.blockers
    assert plan.images["README.md"].decode() == (
        "[ok](./development/file.md) development/archive/Issues-source.md#open "
        f"development/Feedback.md.bak\n{untouched}\n"
    )


@pytest.mark.parametrize(
    "fence, marker", [("```", "## Closed"), ("~~~", "## Excluded"), ("````", "### Example")]
)
def test_fenced_headings_are_issue_text_not_dispositions(tmp_path, fence, marker):
    run = session(tmp_path)
    body = f"## Open\n2. First\n{fence}md\n{marker}\n99. Example\n{fence}\nKeep me.\n3. Next\n"
    write(run.source, ".claude/development/Feedback.md", body)
    plan = run.preview()
    assert not plan.blockers and plan.issues == (1, 2, 3)
    assert "Keep me." in plan.book.get(2).original
    assert plan.book.get(3).status == "open"
    assert plan.images["development/archive/Issues-source.md"] == body.encode()


def test_a_fenced_retirement_does_not_allocate_a_number(tmp_path):
    run = session(tmp_path)
    write(
        run.source,
        ".claude/development/Feedback.md",
        "2. Open\n~~~\n## Retired numbers\n#88\n~~~\n",
    )
    plan = run.preview()
    assert not plan.blockers and plan.issues == (1, 2)


@pytest.mark.parametrize("newline", [b"\r\n", b"\n"])
def test_archive_proof_is_over_exact_bytes_including_endings(tmp_path, newline):
    run = session(tmp_path)
    write(run.source, ".claude/development/Feedback.md", "2. Open\n## Retired numbers\n#7\n")
    body = b"Decision #7" + newline + b"Reason" + newline
    original = b"## History\n" + body
    (run.source / ".claude/development/archive/Feedback-closed.md").write_bytes(original)
    run = replace(run, recipe=replace(run.recipe, supplements=((7, 2, 3, sha(body)),)))
    plan = run.preview()
    assert not plan.blockers and plan.book.entries[7].original.encode() == body
    assert plan.images["development/archive/Issues-history.md"] == original


def test_normalized_proof_cannot_confirm_a_different_archive(tmp_path):
    run = session(tmp_path)
    write(run.source, ".claude/development/Feedback.md", "2. Open\n## Retired numbers\n#7\n")
    (run.source / ".claude/development/archive/Feedback-closed.md").write_bytes(b"Decision #7\r\n")
    recipe = replace(run.recipe, supplements=((7, 1, 1, sha(b"Decision #7\n")),))
    assert "unverified_history" in {
        g.reason for g in replace(run, recipe=recipe).preview().blockers
    }


@pytest.mark.parametrize("mode", [0o755, 0o640])
def test_preserve_moved_file_permissions_without_modifying_the_backup(tmp_path, mode):
    run = session(tmp_path)
    path = ".claude/development/tools/check.sh"
    write(run.source, path, "#!/bin/sh\nexit 0\n").chmod(mode)
    before = tree(run.source)
    root = run.apply(run.preview().digest).root
    assert tree(root)["development/tools/check.sh"] == before[path]
    assert tree(run.vault / "backup/repository") == tree(run.source) == before


@pytest.mark.parametrize("missing", ["source", "private", "both"])
def test_restore_with_missing_inputs_uses_the_verified_vault_only(tmp_path, missing):
    run = session(tmp_path)
    before = tree(run.source), tree(run.private)
    run.apply(run.preview().digest)
    for name in ("source", "private"):
        if missing in (name, "both"):
            getattr(run, name).rename(tmp_path / ("absent-" + name))
    restored = run.restore()
    assert (tree(restored), tree(restored.parent / "private")) == before
    assert run.restore() == restored
    assert run.active() is None
    for name in ("source", "private"):
        assert getattr(run, name).exists() == (missing not in (name, "both"))


@pytest.mark.parametrize(
    "failure", ["repository", "private", "manifest", "verifier", "tracker", "fence"]
)
def test_vault_only_restore_refuses_invalid_evidence(tmp_path, failure):
    run = session(tmp_path)
    run.apply(run.preview().digest)
    run.source.rename(tmp_path / "saved")
    run.private.rename(tmp_path / "held")
    if failure in ("repository", "private"):
        write(run.vault / "backup" / failure, "extra", "unexpected")
    elif failure == "manifest":
        write(run.vault, "recovery.json", "{}")
    else:
        change = {
            "verifier": {"restore_check": lambda *_: False},
            "tracker": {"live": lambda _: b'{"id":"changed"}'},
            "fence": {"frozen": lambda: False},
        }
        run = replace(run, operator=replace(run.operator, **change[failure]))
    expected = {
        "repository": "backup_changed",
        "private": "backup_changed",
        "manifest": "recovery_changed",
        "verifier": "restore_unverified",
        "tracker": "tracker_mismatch",
        "fence": "writers_not_fenced",
    }
    before = tree(run.vault / "candidate"), tree(run.vault / "authority")
    with pytest.raises(MigrationError, match=expected[failure]):
        run.restore()
    assert (tree(run.vault / "candidate"), tree(run.vault / "authority")) == before
    assert not run.source.exists() and not run.private.exists()


@pytest.mark.parametrize("bad", ["linked", "ancestor", "inside", "manifest", "destination"])
def test_vault_only_recovery_rejects_aliases_and_overlaps(tmp_path, bad):
    run = session(tmp_path)
    run.apply(run.preview().digest)
    run.source.rename(tmp_path / "original")
    run.private.rename(tmp_path / "external")
    if bad == "linked":
        run.source.symlink_to(tmp_path / "missing")
    elif bad == "ancestor":
        run.source.symlink_to(tmp_path / "original")
        run = replace(run, source=run.source / "missing")
    elif bad == "inside":
        run = replace(run, private=run.vault / "missing")
    elif bad == "manifest":
        manifest = run.vault / "recovery.json"
        manifest.rename(tmp_path / "copy.json")
        manifest.symlink_to(tmp_path / "copy.json")
    else:
        (run.vault / "restored").symlink_to(tmp_path / "external")
    before = tree(tmp_path / "external"), tree(tmp_path / "original")
    with pytest.raises(MigrationError):
        run.restore()
    assert before == (tree(tmp_path / "external"), tree(tmp_path / "original"))


def test_interrupted_restore_rechecks_both_copies_without_source_paths(tmp_path):
    run = session(tmp_path)
    original = tree(run.source), tree(run.private)
    run.apply(run.preview().digest)
    run.source.rename(tmp_path / "saved")
    run.private.rename(tmp_path / "held")
    checks = iter((True, False))
    paused = replace(run, operator=replace(run.operator, frozen=lambda: next(checks)))
    with pytest.raises(MigrationError, match="writers_not_fenced"):
        paused.restore()
    assert json.loads((run.vault / "state.json").read_bytes())["phase"] == "restoring"
    restored = run.restore()
    assert (tree(restored), tree(restored.parent / "private")) == original
    write(restored, "pending.txt", "newer")
    with pytest.raises(MigrationError, match="copy_mismatch"):
        run.restore()
    assert (restored / "pending.txt").read_bytes() == b"newer"


def test_restore_never_initializes_a_missing_vault(tmp_path):
    run = session(tmp_path)
    with pytest.raises(MigrationError, match="backup_missing"):
        run.restore()
    assert not run.vault.exists()


@pytest.mark.parametrize(
    "external",
    [
        "https://example.invalid/view?path=.claude/development/Feedback.md",
        "https://example.invalid/view?a=1&to=.claude/development/ROADMAP.md#summary",
        "https://example.invalid/#page=.claude/development/Feedback.md",
        "https://example.invalid/guide(v1)?path=./.claude/development/ROADMAP.md",
        "//example.invalid/view#part=one&file=.claude/development/Feedback.md",
        "https://example.invalid/files;path=.claude/development/ROADMAP.md",
        "https://example.invalid/o'neill?to=.claude/development/Feedback.md",
        "https://example.invalid/view?filter=(a(b))&to=.claude/development/Feedback.md",
        "https://example.invalid/view?path='.claude/development/Feedback.md'",
    ],
)
def test_rewrite_keeps_external_urls_between_local_paths_intact(tmp_path, external):
    run = session(tmp_path)
    before = "[log](./.claude/development/Feedback.md?view=all#open)"
    after = "[map](.claude/development/ROADMAP.md#summary)"
    body = f"{before}[external]({external}){after}\npath=.claude/development/ROADMAP.md\n"
    write(run.source, "README.md", body)
    run = replace(run, recipe=replace(run.recipe, rewrite=("README.md",)))
    plan = run.preview()
    assert not plan.blockers
    assert plan.images["README.md"].decode() == (
        "[log](./development/archive/Issues-source.md?view=all#open)"
        f"[external]({external})[map](development/ROADMAP.md#summary)\n"
        "path=development/ROADMAP.md\n"
    )


@pytest.mark.parametrize(
    ("url", "separator"),
    [
        ("https://example.invalid", ","),
        ("https://example.invalid/f(a(b)c)?to=.claude/development/ROADMAP.md#part", ";"),
        ("mailto:demo@example.invalid?body=.claude/development/Feedback.md", " "),
        ("urn:sample:value#path=.claude/development/ROADMAP.md", ". "),
        ("//example.invalid/path?to=.claude/development/Feedback.md", "—"),
        ("/absolute/view?ref=.claude/development/Feedback.md", " / "),
        ("<https://example.invalid/a b?to=.claude/development/Feedback.md>", ","),
    ],
)
def test_rewrite_keeps_the_external_destination_separate_from_the_next_link(
    tmp_path, url, separator
):
    run = session(tmp_path)
    gap = " " if separator == ". " else ""
    prefix = f"[web]({url}){separator}[map]({gap}"
    text = prefix + '.claude/development/ROADMAP.md#work "My roadmap")\n'
    write(run.source, "README.md", text)
    run = replace(run, recipe=replace(run.recipe, rewrite=("README.md",)))
    plan = run.preview()
    assert not plan.blockers
    assert (
        plan.images["README.md"].decode() == prefix + 'development/ROADMAP.md#work "My roadmap")\n'
    )


@pytest.mark.parametrize("filename", ["0002.md", "2.md"])
def test_rewrite_moves_a_reservation_reference_to_its_rendered_record(tmp_path, filename):
    run = session(tmp_path)
    old = ".claude/development"
    ledger = run.source / old / "Feedback"
    if filename != "0002.md":
        (ledger / "0002.md").rename(ledger / filename)
    claim = f"Feedback/{filename}"
    web = f"[remote](mailto:demo@example.invalid?body={old}/{claim})"
    write(run.source, "README.md", f"{web},[entry]({old}/{claim}?view=full#note)\n")
    write(run.source, f"{old}/ROADMAP.md", f"# Plan\n[claim](./{claim}#note)\n")
    run = replace(run, recipe=replace(run.recipe, rewrite=("README.md", f"{old}/ROADMAP.md")))
    plan = run.preview()
    assert not plan.blockers
    root = run.apply(plan.digest).root
    dest = "development/Issues/0002.md"
    assert plan.destinations[f"{old}/{claim}"] == dest
    assert (root / "README.md").read_text(
        encoding="utf-8"
    ) == f"{web},[entry]({dest}?view=full#note)\n"
    assert "[claim](./Issues/0002.md#note)" in (root / "development/ROADMAP.md").read_text(
        encoding="utf-8"
    )
    assert "**Holder:** shop-1" in (root / dest).read_text(encoding="utf-8")
    assert not (root / "development" / claim).exists()


@pytest.mark.parametrize("document", ["ROADMAP.md", "docs/features/ORD-17/BRIEF.md"])
def test_rewrite_only_maps_a_relative_claim_from_the_declared_ledger(tmp_path, document):
    run = session(tmp_path)
    old = ".claude/development"
    path = f"{old}/{document}"
    local = "../" * document.count("/")
    external = "[web](https://example.invalid/?p=../../Feedback/0002.md)"
    write(run.source, "Feedback/0002.md", "Independent record\n")
    write(
        run.source,
        path,
        f"# Plan\n[ours]({local}Feedback/0002.md) {external}"
        f"[unrelated]({local}../../Feedback/0002.md#note) [code]({local}../../orders.py)\n",
    )
    run = replace(run, recipe=replace(run.recipe, rewrite=(path,)))
    plan = run.preview()
    assert not plan.blockers
    root = run.apply(plan.digest).root
    moved = root / "development" / document
    body = moved.read_text(encoding="utf-8")
    assert f"[ours]({local}Issues/0002.md) {external}" in body
    assert f"[unrelated]({local}../Feedback/0002.md#note) [code]({local}../orders.py)" in body
    assert (moved.parent / local / "../Feedback/0002.md").read_bytes() == b"Independent record\n"
    assert b"**Holder:** shop-1" in (moved.parent / local / "Issues/0002.md").read_bytes()


@pytest.mark.parametrize(
    "example",
    [
        "**Bead:** `APP-042`",
        "**Resolution:** `APP-042`",
        "```md\n**Bead:** app-042\n```",
        "~~~\nEvidence for app-042.\n~~~",
        "**Related:** app-042 only appears in an unrelated ticket.",
        "**Bead:** `shop-1` follows app-042.",
        "**Resolution:** `shop-1` resolved this. Also see app-042.",
        "**Resolution:** See an unrelated example in app-042.",
        "**Resolution:** app-042 is unrelated.",
        "**Resolution:** app-042 fixed a different issue.",
        "Evidence for app-042 (unrelated) is unavailable.",
        "**Bead:** app-042, not a match for the current entry.",
        "**Resolution:** app-042 was not the fix.",
        "**Bead:** app-042 is an unrelated issue.",
        "Evidence for app-042 is unavailable.",
        "**Resolution:** A different issue. app-042 is unrelated.",
        "**Resolution:** (app-042) was an example, not a resolution.",
        "**Resolution:** Fixed here. app-042 is unrelated.",
        "**Resolution:** The change cites an example by app-042.",
    ],
)
def test_a_reference_outside_the_resolution_cannot_identify_a_rewritten_issue(tmp_path, example):
    run = session(tmp_path)
    old = run.recipe.old_home
    write(
        run.source,
        f"{old}/Feedback.md",
        "## Closed numbers that must stay written\n"
        "2. ~~[2026-10-10] [LOW] Refund~~ **CLOSED** (app-042)\n",
    )
    write(
        run.source,
        f"{old}/archive/Feedback-closed.md",
        f"## Closed Issues\n- 2. [2026-10-10] [LOW] Login\n    {example}\n",
    )
    plan = run.preview()
    assert "conflicting_issue_description" in {gap.reason for gap in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert not run.vault.exists()


@pytest.mark.parametrize(
    "references",
    ["shop-8, PR #42", "PR #42, shop-8", "`shop-8`, pr #42, verified", "shop-8, other-9, PR #42"],
)
def test_a_reworded_summary_with_multiple_references_needs_the_reviewed_pair(tmp_path, references):
    run = session(tmp_path)
    old = run.recipe.old_home
    write(
        run.source,
        f"{old}/Feedback.md",
        "## Closed numbers that must stay written\n"
        f"2. ~~[2026-10-10] [LOW] Refund~~ **CLOSED** ({references})\n",
    )
    write(
        run.source,
        f"{old}/archive/Feedback-closed.md",
        "## Closed by release (PR #42, 2026-10-10)\n"
        "- 2. [2026-10-10] [LOW] Returned amount incorrect\n    Verified the return.\n",
    )
    assert "conflicting_issue_description" in {g.reason for g in run.preview().blockers}
    run = replace(run, recipe=replace(run.recipe, issue_pairs=(_review_pair(run, 2),)))
    plan = run.preview()
    assert not plan.blockers
    entry = plan.book.get(2)
    assert entry.status == "closed"
    assert references in entry.original and "Verified the return." in entry.original


@pytest.mark.parametrize(
    "resolution",
    [
        "Verified locally on copies under `shop-8`. Confirmed by the operator.",
        "On copies, `shop-8` verified the corrected total.",
        "`shop-8` marked the issue as resolved.",
        "The operator chose a correction. `shop-8` added a check.",
    ],
)
def test_a_reworded_pointer_requires_verified_sources_even_with_resolution_prose(
    tmp_path, resolution
):
    run = session(tmp_path)
    old = run.recipe.old_home
    write(
        run.source,
        f"{old}/Feedback.md",
        "## Closed numbers that must stay written\n"
        "2. ~~[2026-10-10] [LOW] Refund~~ **CLOSED** (APP-042, `shop-8`, verified)\n",
    )
    write(
        run.source,
        f"{old}/archive/Feedback-closed.md",
        "## Closed Issues\n- 2. [2026-10-10] [LOW] Returned amount incorrect\n"
        f"    **Resolution, 2026-10-11.** {resolution}\n",
    )
    plan = run.preview()
    assert "conflicting_issue_description" in {g.reason for g in plan.blockers}
    pair = _review_pair(run, 2)
    approved = replace(run, recipe=replace(run.recipe, issue_pairs=(pair,)))
    confirmed = approved.preview()
    assert not confirmed.blockers
    assert resolution in confirmed.book.get(2).original
    assert "Refund" in confirmed.book.get(2).original


def _review_pair(run, number):
    # Synthetic pair fixtures each have one section followed by one entry.
    # Measure directly from the original numbered line, without the importer.
    folder = run.source / run.recipe.old_home
    report = (folder / "Feedback.md").read_bytes().partition(b"\n")[2]
    history = (folder / "archive/Feedback-closed.md").read_bytes().partition(b"\n")[2]
    return number, sha(report), sha(history)


@pytest.mark.parametrize("change", ["title", "body", "status", "number", "duplicate", "boolean"])
def test_a_reviewed_issue_pair_is_exact_and_cannot_override_status(tmp_path, change):
    run = session(tmp_path)
    old = run.recipe.old_home
    log = "## Closed numbers that must stay written\n2. ~~[2026-10-10] [LOW] Refund~~ **CLOSED**\n"
    entry = "## Closed Issues\n- 2. [2026-10-10] [LOW] Reimbursement\n    Returned.\n"
    write(run.source, f"{old}/Feedback.md", log)
    write(run.source, f"{old}/archive/Feedback-closed.md", entry)
    pair = _review_pair(run, 2)
    pairs = (pair,)
    if change == "title":
        write(run.source, f"{old}/Feedback.md", log.replace("Refund", "Changed"))
    elif change == "body":
        write(run.source, f"{old}/archive/Feedback-closed.md", entry + "    Edited.\n")
    elif change == "status":
        write(run.source, f"{old}/archive/Feedback-closed.md", entry.replace("Closed", "Excluded"))
    elif change == "number":
        pairs = ((3, *pair[1:]),)
    elif change == "boolean":
        pairs = ((True, *pair[1:]),)
    else:
        pairs = (pair, pair)
    changed = replace(run, recipe=replace(run.recipe, issue_pairs=pairs))
    plan = changed.preview()
    assert plan.blockers
    with pytest.raises(MigrationError, match="preview_blocked"):
        changed.apply(plan.digest)
    assert not changed.vault.exists()


@pytest.mark.parametrize("ending", [b"\r\n", b"\r", b"\n"])
@pytest.mark.parametrize("different", [True, False])
def test_issue_description_compares_text_across_line_endings(tmp_path, ending, different):
    run = session(tmp_path)
    root = run.source / run.recipe.old_home
    report = b"2. A closed report\n    First line\n    Second line\n"
    original = b"## Closed Issues\n" + report
    (root / "Feedback.md").write_bytes(original)
    archived = original.replace(b"\n", ending)
    if different:
        archived = archived.replace(b"First line", b"A different line")
    (root / "archive/Feedback-closed.md").write_bytes(archived)
    plan = run.preview()
    if different:
        assert "conflicting_issue_description" in {gap.reason for gap in plan.blockers}
    else:
        assert not plan.blockers
        assert plan.images["development/archive/Issues-history.md"] == archived
        assert plan.book.get(2).original.count("Second line") == 1


def test_reworded_pointer_requires_original_crlf_bytes_including_blank_lines(tmp_path):
    run = session(tmp_path)
    root = run.source / run.recipe.old_home
    stub = b"2. ~~Total~~ **CLOSED**\r\n\r\n"
    body = b"- 2. Amount\r\n    Original evidence.\r\n\r\n"
    (root / "Feedback.md").write_bytes(b"## Closed numbers that must stay written\r\n" + stub)
    (root / "archive/Feedback-closed.md").write_bytes(b"## Closed Issues\r\n" + body)
    assert _review_pair(run, 2) == (2, sha(stub), sha(body))
    for raw, accepted in [(body, True), (body.replace(b"\r", b""), False), (body[:-2], False)]:
        recipe = replace(run.recipe, issue_pairs=((2, sha(stub), sha(raw)),))
        result = replace(run, recipe=recipe).preview()
        if accepted:
            assert not result.blockers
        else:
            assert "conflicting_issue_description" in {g.reason for g in result.blockers}


@pytest.mark.parametrize("home", ["new #plans", "new 'plans'", "&plans", "new + plans"])
def test_migration_rewrites_parsed_yaml_without_changing_the_value_type(tmp_path, home):
    run = session(tmp_path)
    run = replace(run, recipe=replace(run.recipe, home=home))
    path = run.source / ".beadloom/config.yml"
    previous = path.read_bytes()
    path.write_bytes(
        previous
        + b"old_log: .claude/development/Feedback.md\n"
        + b"records:\n  - file: .claude/development/Feedback/0002.md\n"
        + b"untouched: true  # keep this comment\n"
    )
    plan = run.preview()
    assert not plan.blockers
    data = plan.images[".beadloom/config.yml"]
    config = yaml.safe_load(data)
    assert config["old_log"] == f"{home}/archive/Issues-source.md"
    assert config["records"] == [{"file": f"{home}/Issues/0002.md"}]
    assert config["untouched"] is True and b"# keep this comment" in data
    assert config["issue_log"] == {"path": f"{home}/Issues.md", "ledger": f"{home}/Issues"}
    assert (run.apply(plan.digest).root / ".beadloom/config.yml").read_bytes() == data


@pytest.mark.parametrize("home", ["new #plans", "new 'plans'", "&plans", "new + plans"])
def test_yaml_links_in_keys_and_commented_values_survive_the_move(tmp_path, home):
    run = session(tmp_path)
    run = replace(run, recipe=replace(run.recipe, home=home))
    path = run.source / ".beadloom/config.yml"
    path.write_bytes(
        path.read_bytes()
        + b"old_log: .claude/development/Feedback.md  # history\n"
        + b"lookup:\n  .claude/development/Feedback.md: 'value' # link\n"
        + b"references: {'.claude/development/Feedback/0002.md': 2}\n"
        + b"alias: &file .claude/development/Feedback.md\nother: *file\n"
    )
    plan = run.preview()
    assert not plan.blockers
    raw = plan.images[".beadloom/config.yml"]
    result = yaml.safe_load(raw)
    log = f"{home}/archive/Issues-source.md"
    assert result["old_log"] == result["alias"] == result["other"] == log
    assert result["lookup"] == {log: "value"}
    assert result["references"] == {f"{home}/Issues/0002.md": 2}
    assert b"  # history\n" in raw and b" # link\n" in raw


def test_a_collision_between_rewritten_yaml_keys_stops_before_staging(tmp_path):
    run = session(tmp_path)
    path = run.source / ".beadloom/config.yml"
    path.write_bytes(
        path.read_bytes()
        + b"lookup:\n  .claude/development/Feedback.md: first\n"
        + b"  development/archive/Issues-source.md: second\n"
    )
    plan = run.preview()
    assert "duplicate_field" in {g.reason for g in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert not run.vault.exists()


def test_a_multiline_link_requiring_manual_review_blocks_the_plan(tmp_path):
    run = session(tmp_path)
    path = run.source / ".beadloom/config.yml"
    text = path.read_bytes() + b"notes: | # keep me\n  .claude/development/Feedback.md\n"
    path.write_bytes(text)
    plan = run.preview()
    assert "review_block_configuration" in {g.reason for g in plan.blockers}
    assert path.read_bytes() == text
    assert not run.vault.exists()


def test_setting_default_document_paths_does_not_mutate_a_shared_mapping(tmp_path):
    run = session(tmp_path)
    path = run.source / ".beadloom/config.yml"
    raw = (
        b"{issue_log: {path: .claude/development/Feedback.md, "
        b"ledger: .claude/development/Feedback}, "
        b"doc_quality: &q {}, other: {copy: *q, link: .claude/development/Feedback.md}}\n"
    )
    path.write_bytes(raw)
    plan = run.preview()
    assert not plan.blockers
    fresh = yaml.safe_load(plan.images[".beadloom/config.yml"])
    assert fresh["doc_quality"]["paths"] == ["development/docs/features/*/*.md"]
    assert fresh["other"] == {"copy": {}, "link": "development/archive/Issues-source.md"}
    assert path.read_bytes() == raw


@pytest.mark.parametrize("escape", ["\\N", "\\L", "\\P", "\\U0001F331"])
def test_a_yaml_escape_next_to_a_relocated_path_round_trips(tmp_path, escape):
    run = session(tmp_path)
    path = run.source / ".beadloom/config.yml"
    old = ".claude/development/Feedback.md"
    raw = path.read_bytes() + f'memo: "prefix{escape}suffix {old}"\n'.encode()
    path.write_bytes(raw)
    plan = run.preview()
    assert not plan.blockers
    expected = yaml.safe_load(raw)["memo"].replace(old, "development/archive/Issues-source.md")
    assert yaml.safe_load(plan.images[".beadloom/config.yml"])["memo"] == expected


@pytest.mark.parametrize("letter", ["Ж", "\U0001f331"])
def test_a_long_literal_unicode_yaml_key_stays_within_the_simple_key_limit(tmp_path, letter):
    run = session(tmp_path)
    path = run.source / ".beadloom/config.yml"
    label = letter * 180 + " "
    path.write_bytes(
        path.read_bytes()
        + f'lookup:\n  "{label}.claude/development/Feedback.md": 1 # label\n'.encode()
    )
    plan = run.preview()
    assert not plan.blockers
    result = plan.images[".beadloom/config.yml"]
    assert yaml.safe_load(result)["lookup"] == {label + "development/archive/Issues-source.md": 1}
    assert b"# label" in result


@pytest.mark.parametrize("flow", [False, True])
@pytest.mark.parametrize("home", ["new #plans", "new"])
def test_a_declared_alias_does_not_hide_the_original_yaml_paths(tmp_path, flow, home):
    run = session(tmp_path)
    run = replace(run, recipe=replace(run.recipe, home=home))
    path = run.source / ".beadloom/config.yml"
    keys = "path: .claude/development/Feedback.md, ledger: .claude/development/Feedback"
    source = f"original: &entry {{{keys}}}"
    text = (
        f"{{{source}, issue_log: *entry, data: *entry}}"
        if flow
        else f"{source}\nissue_log: *entry\ndata: *entry"
    )
    path.write_text(text + "\n", encoding="utf-8")
    plan = run.preview()
    assert not plan.blockers
    fresh = yaml.safe_load(plan.images[".beadloom/config.yml"])
    assert fresh["original"] == fresh["data"]
    assert fresh["original"]["path"] == f"{home}/archive/Issues-source.md"
    assert fresh["issue_log"] == {"path": f"{home}/Issues.md", "ledger": f"{home}/Issues"}


def test_a_hash_in_a_translated_flow_scalar_is_not_a_comment(tmp_path):
    run = session(tmp_path)
    run = replace(run, recipe=replace(run.recipe, home="new #plans"))
    path = run.source / ".beadloom/config.yml"
    path.write_bytes(
        b"{issue_log: {path: .claude/development/Feedback.md, "
        b"ledger: .claude/development/Feedback}, "
        b"old_log: .claude/development/Feedback.md}\n"
    )
    plan = run.preview()
    assert not plan.blockers
    installed = run.apply(plan.digest).root
    raw = (installed / ".beadloom/config.yml").read_bytes()
    assert yaml.safe_load(raw)["old_log"] == "new #plans/archive/Issues-source.md"


def test_an_overlong_rewritten_yaml_key_never_installs_a_partial_configuration(tmp_path):
    run = session(tmp_path)
    path = run.source / ".beadloom/config.yml"
    text = path.read_bytes() + b"x" * 990 + b" .claude/development/Feedback.md: ok\n"
    path.write_bytes(text)
    assert len(yaml.safe_load(text)) == 2
    plan = run.preview()
    assert plan.blockers
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert path.read_bytes() == text and not run.vault.exists()


@pytest.mark.parametrize("indicator", ["|-", ">-"])
def test_canonical_issue_binding_accepts_a_plain_block_path(tmp_path, indicator):
    run = session(tmp_path)
    path = run.source / ".beadloom/config.yml"
    path.write_text(
        f"issue_log:\n  path: {indicator}\n    .claude/development/Feedback.md\n"
        "  ledger: .claude/development/Feedback\n"
        "old_log: &previous |-\n  .claude/development/Feedback.md\n"
        "copy: *previous\nother: true # untouched\n",
        encoding="utf-8",
    )
    plan = run.preview()
    assert not plan.blockers
    installed = run.apply(plan.digest).root
    raw = (installed / ".beadloom/config.yml").read_bytes()
    config = yaml.safe_load(raw)
    assert config["issue_log"]["path"] == "development/Issues.md"
    assert config["old_log"] == config["copy"] == "development/archive/Issues-source.md"
    assert config["other"] is True and b"# untouched" in raw


@pytest.mark.parametrize("separator", ["\n", "\r", "\r\n", "\x85", "\u2028", "\u2029"])
@pytest.mark.parametrize("indicator", ["|-", ">-", "|", ">", "|+", ">+"])
def test_a_rewritten_yaml_block_ends_before_the_next_key(tmp_path, separator, indicator):
    run = session(tmp_path)
    path = run.source / ".beadloom/config.yml"
    previous = ".claude/development/Feedback.md"
    raw = path.read_bytes() + f"old: {indicator}\n  {previous}{separator}next: 7\n".encode()
    original = yaml.safe_load(raw)
    assert original["next"] == 7
    path.write_bytes(raw)
    plan = run.preview()
    assert not plan.blockers
    result = yaml.safe_load(plan.images[".beadloom/config.yml"])
    assert result["next"] == original["next"]
    assert result["old"] == original["old"].replace(
        previous, "development/archive/Issues-source.md"
    )


@pytest.mark.parametrize(
    "heading", ["## Retired numbers", "## RETIRED NUMBERS", "  ##  Retired numbers ##"]
)
@pytest.mark.parametrize("entry", ["#3", "### Removed #3", "###### Removed #3"])
def test_retirement_index_is_bounded_and_prevents_reuse(tmp_path, heading, entry):
    from tests.support.project_records import problem

    from beadloom.application.work.project_records import ProjectBook
    from beadloom.application.work.tracker import ProjectChange
    from beadloom.infrastructure.work_host.journal import Journal

    run = session(tmp_path)
    write(
        run.source,
        ".claude/development/Feedback.md",
        f"2. Open\n{heading}\n{entry}\n~~~\n## Open\n#40\n~~~\n## Notes\nSee #99\n",
    )
    plan = run.preview()
    assert {g.reason for g in plan.blockers} == {"missing_issue_history:3"}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert not run.vault.exists()
    body = b"Retired #3 after review.\n"
    (run.source / ".claude/development/archive/Feedback-closed.md").write_bytes(
        b"1. Prior\n## Historical decisions\n" + body
    )
    run = replace(run, recipe=replace(run.recipe, supplements=((3, 3, 3, sha(body)),)))
    plan = run.preview()
    assert not plan.blockers and plan.issues == (1, 2, 3)
    installed = run.apply(plan.digest)
    records = ProjectBook(
        Journal(run.vault / "authority", "shop", installed.epoch),
        run.operator.verify(installed.root, installed.epoch),
        outcomes=run.recipe.outcomes,
        resolve=lambda *_: "test",
        findings=lambda *_: frozenset(),
        verify=lambda _: True,
        permit=lambda *_: True,
    )
    records.intake(
        "found", ProjectChange("shop", "ORD-17", "orders", (), "intake", observations=(problem(),))
    )
    assert records.check("ORD-17").numbers == (4,)
    assert body in (installed.root / "development/Issues/0003.md").read_bytes()


@pytest.mark.parametrize("extra", ["## Retired numbers\n#1", "## Retired numbers (old)\n#3"])
def test_retirement_ambiguity_blocks_preview(tmp_path, extra):
    run = session(tmp_path)
    write(
        run.source,
        ".claude/development/Feedback.md",
        f"2. Open\n## Retired numbers\n#1\n{extra}\n",
    )
    assert "ambiguous_retirement_index" in {g.reason for g in run.preview().blockers}
    assert not run.vault.exists()


@pytest.mark.parametrize("change", ["PLAN", "PRD", "CONTEXT", "RFC", "missing", "digest", "route"])
def test_migration_validates_the_entire_route_before_staging(tmp_path, change):
    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned

    run = assigned(tmp_path, Scenario(tmp_path / "source").project)
    assert not run.preview().blockers
    folder = run.source / ".claude/development/docs/features/ORD-17"
    if change == "missing":
        (folder / "BRIEF.md").unlink()
    elif change == "digest":
        write(folder, "BRIEF.md", "Edited\n")
    elif change == "route":
        item = run.recipe.items[0]
        item = replace(item, approval=replace(item.approval, work_type="feature"))
        run = replace(run, recipe=replace(run.recipe, items=(item,)))
    else:
        write(folder, change + ".md", "Unapproved addition\n")
    plan = run.preview()
    assert "approval_changed" in {g.reason for g in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert not run.vault.exists()


@pytest.mark.parametrize(
    "consumer,link",
    [
        ("README.md", "planning/Feedback.md"),
        ("docs/start.md", "../planning/archive/Feedback-closed.md"),
        (".github/workflows/test.yml", "../../planning/Feedback/0002.md"),
    ],
)
def test_in_place_consumer_needs_review_only_for_renamed_files(tmp_path, consumer, link):
    run = session(tmp_path)
    (run.source / ".claude/development").rename(run.source / "planning")
    config = run.source / ".beadloom/config.yml"
    config.write_bytes(config.read_bytes().replace(b".claude/development", b"planning"))
    run = replace(run, recipe=replace(run.recipe, old_home="planning", home="planning"))
    unchanged = "planning/ROADMAP.md https://example.invalid/?p=planning/Feedback.md\n"
    write(run.source, consumer, unchanged)
    assert not run.preview().blockers
    write(run.source, consumer, unchanged + f"[log]({link}#details)\n")
    assert (consumer, "unreviewed_reference") in {
        (g.path, g.reason) for g in run.preview().blockers
    }
    run = replace(run, recipe=replace(run.recipe, rewrite=(consumer,)))
    plan = run.preview()
    assert not plan.blockers and plan.images[consumer].startswith(unchanged.encode())
    root = run.apply(plan.digest).root
    dest = (root / consumer).read_text(encoding="utf-8").split("[log](")[1].split("#")[0]
    assert "Feedback" not in dest and (root / consumer).parent.joinpath(dest).is_file()


@pytest.mark.parametrize("home", ["plan docs", "plan#stage", "100% #1", "new #plans"])
def test_literal_link_resolves_to_new_root_with_query_and_fragment(tmp_path, home):
    from urllib.parse import unquote, urlsplit

    run = session(tmp_path)
    remote = "[external](https://example.invalid/?to=.claude/development/Feedback.md#ext)"
    write(
        run.source,
        "README.md",
        f"{remote}[log](.claude/development/Feedback.md?all#open)\n"
        "[map](<./.claude/development/ROADMAP.md#work>)\n"
        "[record]: .claude/development/Feedback/0002.md#note\n",
    )
    run = replace(run, recipe=replace(run.recipe, home=home, rewrite=("README.md",)))
    root = run.apply(run.preview().digest).root
    lines = (root / "README.md").read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith(remote)
    refs = [
        (lines[0].split("[log](")[1][:-1], "archive/Issues-source.md", "all", "open"),
        (lines[1].split("(<")[1][:-2], "ROADMAP.md", "", "work"),
        (lines[2].split(": ")[1], "Issues/0002.md", "", "note"),
    ]
    for url, tail, query, fragment in refs:
        assert " " not in url
        parts = urlsplit(url)
        assert parts.query == query and parts.fragment == fragment
        assert (root / unquote(parts.path)).samefile(root / home / tail)
    assert (
        yaml.safe_load((root / ".beadloom/config.yml").read_bytes())["work"]["root"]
        == f"{home}/docs/features"
    )


@pytest.mark.parametrize("cut", ["journal.db", "writer.lock", "schema"])
def test_interrupted_authority_creation_retries_same_vault(tmp_path, monkeypatch, cut):
    from pathlib import Path

    from beadloom.infrastructure.work_host import journal

    run = session(tmp_path)
    before = tree(run.source)
    plan = run.preview()
    original = Path.touch

    def stop(path, *args, **kwargs):
        if path.name == cut and path.parent.name == "authority":
            raise InterruptedError
        return original(path, *args, **kwargs)

    def stop_schema(path, *args, **kwargs):
        if isinstance(path, Path) and path.name == "journal.db":
            raise InterruptedError
        return connect(path, *args, **kwargs)

    connect = journal.sqlite3.connect
    with monkeypatch.context() as patch:
        patch.setattr(Path, "touch", stop)
        if cut == "schema":
            patch.setattr(journal.sqlite3, "connect", stop_schema)
        with pytest.raises(journal.JournalError, match="initialisation_failed"):
            run.apply(plan.digest)
    assert run.active() is None and tree(run.source) == before
    state = json.loads((run.vault / "state.json").read_bytes())
    assert state["phase"] == "staged"
    result = run.apply(plan.digest)
    assert result.epoch == state["epoch"] and run.active() == result
    assert tree(run.source) == before


def test_unreadable_staged_scope_never_reaches_a_tracker_writer(tmp_path):
    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned

    run = assigned(tmp_path, Scenario(tmp_path / "source").project)
    item = run.recipe.items[0]
    body = b"# Wrong scope without Axes\n"
    (run.source / ".claude/development/docs/features/ORD-17/BRIEF.md").write_bytes(body)
    approval = replace(item.approval, documents=(("BRIEF", "sha256:" + sha(body)),))
    run = replace(
        run,
        recipe=replace(run.recipe, items=(replace(item, approval=approval),)),
        operator=replace(run.operator, rebind=lambda *_: pytest.fail("unexpected write")),
    )
    plan = run.preview()
    assert not plan.blockers
    with pytest.raises(MigrationError, match="approval_changed"):
        run.apply(plan.digest)
    assert run.active() is None and not (run.vault / "authority").exists()


def test_existing_partial_authority_is_preserved_for_reconciliation(tmp_path):
    from beadloom.infrastructure.work_host.journal import JournalError

    run = session(tmp_path)
    plan = run.preview()

    def interrupt(phase):
        if phase == "staged":
            path = run.vault / "authority"
            path.mkdir(mode=0o700)
            write(path, "unresolved", "pre-existing material")
            raise InterruptedError

    with pytest.raises(InterruptedError):
        run.apply(plan.digest, checkpoint=interrupt)
    before = tree(run.vault / "authority")
    with pytest.raises(JournalError, match="unavailable_store"):
        run.apply(plan.digest)
    assert run.active() is None
    restored = run.restore()
    assert tree(restored) == tree(run.source)
    assert tree(run.vault / "authority") == before


def test_full_approved_route_excludes_a_leftover_brief(tmp_path):
    import shutil

    from tests.support.role_authority import Scenario

    from beadloom.application.work.item import Item
    from beadloom.application.work.records import specifications

    scenario = Scenario(tmp_path / "source", "feature")
    with scenario.rig.journal.locked() as tx:
        item = Item.unpack(tx.read("ORD-17").payload)
    run = session(tmp_path / "convert", base=item.base)
    folder = run.source / ".claude/development/docs/features/ORD-17"
    for path in item.created.documents:
        shutil.copyfile(scenario.rig.controls.root / path, folder / path.split("/")[-1])
    write(
        run.source,
        ".beads/issues.jsonl",
        "".join(json.dumps(r) + "\n" for r in scenario.project.tracker.read()),
    )
    run = replace(
        run,
        recipe=replace(run.recipe, items=(item,), outcomes=tuple(scenario.records.outcomes)),
    )
    assert "approval_changed" in {g.reason for g in run.preview().blockers}
    (folder / "BRIEF.md").unlink()
    plan = run.preview()
    assert not plan.blockers
    installed = run.apply(plan.digest)
    docs, declared = specifications(
        installed.root, "development/docs/features", "ORD-17", ["orders"]
    )
    assert declared and {row["kind"]: row["digest"] for row in docs} == dict(
        item.approval.documents
    )


def test_higher_level_heading_ends_disposition_and_body():
    from migration.issues import _bodies

    items = _bodies("## Retired numbers\n1. Past\n# New log\n2. Current\n", "open")
    assert items[1].status == "retired" and items[1].body == "1. Past\n"
    assert items[2].status == "open"


@pytest.mark.parametrize("change", ["missing", "foreign", "mixed", "duplicate"])
def test_created_document_identity_includes_active_before_conversion(tmp_path, change):
    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned

    run = assigned(tmp_path, Scenario(tmp_path / "source").project)
    item = run.recipe.items[0]
    paths = item.created.documents
    bad = {
        "missing": tuple(p for p in paths if not p.endswith("/ACTIVE.md")),
        "foreign": tuple(p.replace("ORD-17", "ORD-18") for p in paths),
        "mixed": (".claude/" + paths[0], *paths[1:]),
        "duplicate": (*paths, paths[-1]),
    }
    altered = replace(item, created=replace(item.created, documents=bad[change]))
    run = replace(run, recipe=replace(run.recipe, items=(altered,)))
    plan = run.preview()
    assert "approval_changed" in {g.reason for g in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert not run.vault.exists()


def test_created_documents_rebind_together_for_a_different_target_root(tmp_path):
    from tests.support.role_authority import Scenario
    from tests.support.work_migration import assigned, reconnect
    from tests.support.work_protocol import mcp, role_host

    scenario = Scenario(tmp_path / "source")
    run = assigned(tmp_path, scenario.project)
    run = replace(run, recipe=replace(run.recipe, home="planning"))
    plan = run.preview()
    assert not plan.blockers
    installed = run.apply(plan.digest)
    item = reconnect(run, scenario)
    assert set(item.created.documents) == {
        "planning/docs/features/ORD-17/BRIEF.md",
        "planning/docs/features/ORD-17/ACTIVE.md",
    }
    view = mcp(installed.root, {"task": scenario.ids["dev"]}, role_host(scenario, "dev"))
    assert view["outcome"] == "ok" and view["task"] == scenario.ids["dev"]


@pytest.mark.parametrize("held_index", [0, 1, 2], ids=["epic", "returned", "queue"])
def test_claim_check_detects_held_task_inside_active_item(tmp_path, held_index):
    from tests.support.work_migration import (
        assert_held_records_unclaimed,
        convert_held_copy,
        held_conversion,
    )

    from beadloom.application.work.item import Claim, Item
    from beadloom.infrastructure.work_host.journal import Journal, Request

    run, rows = held_conversion(tmp_path)
    result = convert_held_copy((run, rows))
    journal = Journal(run.vault / "authority", "shop", result.epoch)
    with journal.locked() as tx:
        assert_held_records_unclaimed(tx, run, rows)
        key = run.recipe.items[0].created.key
        state = tx.read(key)
        item = Item.unpack(state.payload)
        task = rows[held_index]["id"]
        changed = replace(item, claims={**item.claims, task: Claim(owner="unexpected")})
        request = Request("negative-control", key, "test", state.version, "unexpected")
        tx.publish(request, changed.pack(state.payload), "injected")
        assert tx.read(task).version == 0
        with pytest.raises(AssertionError, match="held task claimed"):
            assert_held_records_unclaimed(tx, run, rows)


@pytest.mark.parametrize("status", ["Open", "Reopened"])
def test_retirement_conflicts_with_a_live_issue_without_an_archive_entry(tmp_path, status):
    run = session(tmp_path)
    write(
        run.source,
        ".claude/development/Feedback.md",
        f"## {status}\n2. Count refunds\n## Retired numbers\n#2 — duplicate.\n",
    )
    plan = run.preview()
    assert "conflicting_issue_disposition" in {gap.reason for gap in plan.blockers}
    assert not run.vault.exists()


def test_projected_issue_resolves_links_from_each_source(tmp_path):
    run = session(tmp_path)
    old = run.recipe.old_home
    path = f"{old}/Feedback.md"
    brief = "docs/features/ORD-17/BRIEF.md"
    original = (
        f"## Open\n2. Review\n    [brief]({brief}?all#intro)\n"
        "    [web](https://example.invalid/path?to=Feedback.md)\n"
        "    [history](archive/Feedback-closed.md#one)\n"
        "    `[example](missing.md)`\n\n"
        "    [related]: ./ROADMAP.md\n"
    )
    write(run.source, path, original)
    claim = f"{old}/Feedback/0002.md"
    write(run.source, claim, "# 2\n[code](../../../orders.py)\n")
    run = replace(run, recipe=replace(run.recipe, rewrite=(path, claim)))
    plan = run.preview()
    assert not plan.blockers
    assert plan.images["development/archive/Issues-source.md"] == original.encode()
    body = plan.images["development/Issues/0002.md"].decode()
    assert f"[brief](../{brief}?all#intro)" in body
    assert "[web](https://example.invalid/path?to=Feedback.md)" in body
    assert "[history](../archive/Issues-history.md#one)" in body
    assert "`[example](missing.md)`" in body
    assert "[related]: ../ROADMAP.md" in body
    assert "[code](../../orders.py)" in body
    root = run.apply(plan.digest).root
    issue = root / "development/Issues/0002.md"
    assert issue.read_text(encoding="utf-8") == body
    targets = (f"../{brief}", "../archive/Issues-history.md", "../ROADMAP.md", "../../orders.py")
    assert all((issue.parent / target).is_file() for target in targets)


def test_projected_issue_cannot_silently_keep_a_missing_target(tmp_path):
    run = session(tmp_path)
    path = f"{run.recipe.old_home}/Feedback.md"
    write(run.source, path, "## Open\n2. Refund\n    [missing](docs/absent.md)\n")
    run = replace(run, recipe=replace(run.recipe, rewrite=(path,)))
    assert "unresolved_issue_link" in {gap.reason for gap in run.preview().blockers}


def test_projected_issue_requires_review_before_moving_a_link(tmp_path):
    run = session(tmp_path)
    path = f"{run.recipe.old_home}/Feedback.md"
    write(run.source, path, "## Open\n2. Refund\n    [plan](ROADMAP.md)\n")
    assert (path, "unreviewed_reference") in {(g.path, g.reason) for g in run.preview().blockers}


def test_projected_issue_cannot_link_to_an_empty_directory_left_at_the_source(tmp_path):
    run = session(tmp_path)
    path = f"{run.recipe.old_home}/Feedback.md"
    (run.source / run.recipe.old_home / "unused").mkdir()
    write(run.source, path, "## Open\n2. Refund\n    [old](unused/)\n")
    run = replace(run, recipe=replace(run.recipe, rewrite=(path,)))
    assert "unresolved_issue_link" in {gap.reason for gap in run.preview().blockers}


@pytest.mark.parametrize(
    ("prefix", "usage", "suffix"),
    [
        ("[plan]: ROADMAP.md\n\n", "[See plan][plan]", ""),
        ("", "[PLAN][]", "\n## Notes\n[plan]: ROADMAP.md\n"),
        ("[plan]: ROADMAP.md\n\n", "[plan]", "\n    [plan]: Feedback.md\n"),
        ("[plan]: ROADMAP.md\n\n", "![image][plan]", ""),
    ],
)
def test_projected_issue_reference_cannot_lose_its_shared_definition(
    tmp_path, prefix, usage, suffix
):
    run = session(tmp_path)
    path = f"{run.recipe.old_home}/Feedback.md"
    raw = f"{prefix}## Open\n2. Refund\n    {usage}\n{suffix}".replace("\n", "\r\n").encode()
    (run.source / path).write_bytes(raw)
    run = replace(run, recipe=replace(run.recipe, rewrite=(path,)))
    plan = run.preview()
    assert "shared_issue_reference" in {gap.reason for gap in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert (run.source / path).read_bytes() == raw and not run.vault.exists()


def test_projected_issue_reference_keeps_its_own_definition_and_ignores_code(tmp_path):
    run = session(tmp_path)
    path = f"{run.recipe.old_home}/Feedback.md"
    raw = (
        "[other]: Feedback.md\n\n## Open\n2. Refund\n"
        "    [See plan][plan] and `[unrelated][other]`\n\n    [plan]: ROADMAP.md\n"
    )
    write(run.source, path, raw)
    run = replace(run, recipe=replace(run.recipe, rewrite=(path,)))
    plan = run.preview()
    assert not plan.blockers
    assert plan.images["development/archive/Issues-source.md"] == raw.encode()
    body = plan.images["development/Issues/0002.md"].decode()
    assert "[See plan][plan]" in body and "[plan]: ../ROADMAP.md" in body
    assert "`[unrelated][other]`" in body


@pytest.mark.parametrize(
    ("issue", "claim"),
    [
        ("[plan][ref]\n\n    [ref]: ROADMAP.md", "[code][Ref]\n\n[ref]: ../../../orders.py"),
        ("[ref]", "[code][ref]\n\n[ref]: ../../../orders.py"),
        ("[plan][ref]\n\n    [ref]: ROADMAP.md", "[REF]"),
    ],
)
def test_projected_issue_merge_blocks_a_changed_target_or_a_new_link(tmp_path, issue, claim):
    run = session(tmp_path)
    log = f"{run.recipe.old_home}/Feedback.md"
    reservation = f"{run.recipe.old_home}/Feedback/0002.md"
    write(run.source, log, f"## Open\n2. Refund\n    {issue}\n")
    write(run.source, reservation, f"# 2\n{claim}\n")
    run = replace(run, recipe=replace(run.recipe, rewrite=(log, reservation)))
    plan = run.preview()
    assert "changed_issue_links" in {gap.reason for gap in plan.blockers}
    with pytest.raises(MigrationError, match="preview_blocked"):
        run.apply(plan.digest)
    assert not run.vault.exists()


@pytest.mark.parametrize(
    ("key", "relative", "expected"),
    [("code", "../../../orders.py", "../../orders.py"), ("ref", "../ROADMAP.md", "../ROADMAP.md")],
)
def test_projected_issue_merge_keeps_independent_or_equivalent_links(
    tmp_path, key, relative, expected
):
    run = session(tmp_path)
    log = f"{run.recipe.old_home}/Feedback.md"
    reservation = f"{run.recipe.old_home}/Feedback/0002.md"
    write(run.source, log, "## Open\n2. Refund\n    [plan][ref]\n\n    [ref]: ROADMAP.md\n")
    write(run.source, reservation, f"# 2\n[more][{key}] and `[ref]`\n\n[{key}]: {relative}\n")
    run = replace(run, recipe=replace(run.recipe, rewrite=(log, reservation)))
    plan = run.preview()
    assert not plan.blockers
    body = plan.images["development/Issues/0002.md"].decode()
    assert "[plan][ref]" in body and "[ref]: ../ROADMAP.md" in body
    assert f"[more][{key}]" in body and f"[{key}]: {expected}" in body
