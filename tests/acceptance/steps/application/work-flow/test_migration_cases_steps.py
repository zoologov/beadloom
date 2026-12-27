"""Approved migration cases from agent-flow.feature, exercised on private Git copies."""

from __future__ import annotations

import json
import re
import sys
from dataclasses import replace
from itertools import pairwise

import pytest
import yaml
from click.testing import CliRunner
from migration import MigrationError
from migration.inventory import Rule
from migration.storage import tree
from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.committed_project import git
from tests.support.previous_scaffold import previous_scaffold
from tests.support.role_authority import Scenario
from tests.support.work_migration import assigned, reconnect, session, write
from tests.support.work_protocol import catalog, cli, role_host

from beadloom.application.work.project_documents import render
from beadloom.application.work.project_model import Book
from beadloom.application.work.protection import assess
from beadloom.graph.federation import EXPORT_SCHEMA_VERSION
from beadloom.infrastructure.work_host.journal import Journal, JournalError
from beadloom.onboarding.config_sync import apply_config_fixes, refresh_agentic_flow_files
from beadloom.services.cli import main

scenarios("../../../application/work-flow/migration_cases.feature")


def _runtime_only(monkeypatch):
    for name in tuple(sys.modules):
        if name == "migration" or name.startswith("migration."):
            monkeypatch.setitem(sys.modules, name, None)


@given(
    "the legacy Claude project fragment also supplies shared rules to Cursor", target_fixture="run"
)
def _shared(tmp_path):
    run = session(tmp_path)
    assert yaml.safe_load((run.source / ".beadloom/flow.yml").read_bytes())["tools"] == ["cursor"]
    return run


@when("the maintainer performs the verified project-wide conversion", target_fixture="installed")
@when(
    "the converter switches the project to the neutral planning root", target_fixture="installed"
)
@when("the operator converts them into the common Issues collection", target_fixture="installed")
def _apply(run):
    plan = run.preview()
    assert not plan.blockers
    return run.apply(plan.digest)


@then("every common rule is resolved once without requiring a Claude client")
def _common(run, installed):
    rule = (run.source / ".beadloom/flow/claude/CLAUDE.md").read_text(encoding="utf-8").strip()
    assert cli(installed.root, {})["guidance"] == rule
    assert not (installed.root / ".beadloom/flow/claude/CLAUDE.md").exists()


@then("the converted project runs without old client files or the migration tool")
def _without_converter(installed, monkeypatch, tmp_path):
    root = installed.root
    for client in (".claude", ".cursor"):
        (root / client).rename(tmp_path / client)
    _runtime_only(monkeypatch)
    view = cli(root, {})
    assert view["outcome"] == "ok" and view["project"] == "shop"
    assert "Use a test database." in view["roles"]["test"]


@then("a second conversion of the same version changes nothing")
def _idempotent(run, installed):
    snapshot = tree(run.vault)
    assert run.apply(run.preview().digest) == installed
    assert tree(run.vault) == snapshot


@given("the planning tree includes a roadmap, features, archived work and an issue log")
@given("an unfinished task has a claim, dependencies, comments and uncommitted changes")
def _preconditions(run):
    old = run.source / run.recipe.old_home
    assert all(
        (old / name).is_file() for name in ("ROADMAP.md", "Feedback.md", "archive/older.md")
    )
    assert git(run.source, "show", ":orders.py") == "staged"
    assert (run.source / "orders.py").read_bytes() == b"unstaged\n"


@pytest.fixture
def scenario(tmp_path):
    s = Scenario(tmp_path / "source")
    s.take("dev")
    return s


@pytest.fixture
def run(tmp_path, scenario):
    return assigned(tmp_path, scenario.project)


@then("every document has one destination and every active link resolves")
def _links(run, installed):
    root = installed.root
    assert not (root / run.recipe.old_home).exists()
    planned = run.preview().destinations
    for name in tree(run.source):
        if name.startswith(run.recipe.old_home + "/") and name.endswith(".md"):
            dest = planned[name] or "development/Issues/0002.md"
            assert (root / dest).is_file()
    directory = root / "development"
    assert (directory / "archive/older.md").read_bytes() == (
        run.source / run.recipe.old_home / "archive/older.md"
    ).read_bytes()
    links = []
    for path in directory.rglob("*.md"):
        if "archive" not in path.parts:
            links.extend(
                path.parent / ref
                for ref in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8"))
            )
    assert len(links) >= 3 and all(path.is_file() for path in links)


@then("all task IDs, dependencies, owners, comments, decisions and pending edits survive")
@then("the same task graph, approvals and local edits are present exactly once")
def _survival(run, installed, scenario):
    old = run.recipe.items[0]
    rows = scenario.project.tracker.read()
    assert len(rows) == 4 and sum(len(r["dependencies"]) for r in rows) == 3
    assert len(scenario.project.tracker.comments(scenario.ids["dev"])) == 1
    current = reconnect(run, scenario)
    assert scenario.project.tracker.read() == rows
    assert current.approval == old.approval and current.notes == old.notes
    assert current.created.tasks == old.created.tasks
    assert git(installed.root, "show", ":orders.py") == "staged"
    for path in ("orders.py", "private.txt", "pending.txt"):
        assert (installed.root / path).read_bytes() == (run.source / path).read_bytes()


@then(
    "a fresh inspection by ID returns the same next step with a new authority epoch",
    target_fixture="resumed",
)
def _fresh(run, installed, scenario):
    task = scenario.ids["dev"]
    current = reconnect(run, scenario)
    host = role_host(scenario, "dev", lease=current.claims[task].lease)
    view = cli(installed.root, {"task": task}, host)
    assert view["next"] == [run.recipe.items[0].claims[task].next_action]
    assert view["owner"] == "dev"
    assert view["authority_epoch"] == installed.epoch != run.recipe.old_epoch
    return host, view


def _attempt(root, host, view, epoch):
    body = dict(view["requests"]["checkpoint"], authority_epoch=epoch, request_id="old")
    body["input"].update(
        done=["late edit"], decisions=[], questions=[], blockers=[], issues=[], next_action="Retry"
    )
    before = tree(root)
    result = cli(root, body, host, write=True)
    assert result["outcome"] in {"conflict", "refused", "unavailable"}
    assert tree(root) == before


@then("an attempt to write with the old authority cannot change the project")
def _stale(run, installed, resumed, scenario):
    host, view = resumed
    before = tree(run.vault)
    _attempt(installed.root, host, view, run.recipe.old_epoch)
    assert len(scenario.project.tracker.comments(scenario.ids["dev"])) == 1
    assert tree(run.vault) == before


@given(parsers.parse("the conversion inventory reports {gap}"), target_fixture="unsafe")
def _unsafe(tmp_path, gap, monkeypatch):
    import migration.switch as switch

    run = session(tmp_path)
    options = {}
    if gap.startswith("a backup"):
        original = switch.copy_verified

        def missing(source, destination, expected):
            original(source, destination, expected)
            if destination == run.vault / "backup/repository":
                (destination / "pending.txt").unlink()

        monkeypatch.setattr(switch, "copy_verified", missing)
        reason = "source_changed"
    elif gap.startswith("a tracker"):
        options["live"] = lambda _: b'{"id":"shop-extra"}'
        reason = "tracker_mismatch"
    elif gap.startswith("a failed"):
        options["restore_check"] = lambda repo, _: git(repo, "show", ":orders.py") == "wrong"
        reason = "restore_unverified"
    elif gap.startswith("two source"):
        write(run.source, ".claude/development/archive/Issues-history.md", "personal archive")
        reason = "destination_collision"
    elif gap.startswith("a private file"):
        write(run.source, ".claude/development/Issues/notes.md", "private notes")
        reason = "destination_collision"
    elif gap.startswith("the log and archive"):
        write(run.source, ".claude/development/Feedback.md", "## Closed\n2. Refund failure\n")
        conflict = "disagree" in gap
        write(
            run.source,
            ".claude/development/archive/Feedback-closed.md",
            "## Excluded\n2. Refund failure\n" if conflict else "## Closed\n2. Login failure\n",
        )
        reason = "conflicting_issue_disposition" if conflict else "conflicting_issue_description"
    elif gap.startswith("a managed"):
        settings = run.source / ".claude/settings.json"
        body = json.loads(settings.read_bytes())
        body["hooks"]["PreToolUse"][0]["hooks"].append({"command": "private"})
        settings.write_text(json.dumps(body), encoding="utf-8")
        reason = "ambiguous_hook"
    elif gap.startswith("another writer"):
        options["frozen"] = lambda: False
        reason = "writers_not_fenced"
    else:
        assert gap.startswith("a source file")
        reason = "source_changed"
    run = replace(run, operator=replace(run.operator, **options))
    approved = run.preview().digest
    if gap.startswith("a source file"):
        write(run.source, "pending.txt", "new work")
    return run, approved, reason, tree(run.source)


@when("an operator requests the project-wide switch", target_fixture="diagnosis")
@when("an adopter requests an upgrade", target_fixture="diagnosis")
def _refuse(unsafe):
    run, approved, _, _ = unsafe
    with pytest.raises(MigrationError) as error:
        run.apply(approved)
    if str(error.value) == "preview_blocked":
        return {block.reason for block in run.preview().blockers}
    return {str(error.value)}


@then("no new installation is activated and the failing prerequisite is named")
@then("a mandatory obligation cannot be removed by the upgrade")
def _not_activated(unsafe, diagnosis):
    run, _, reason, _ = unsafe
    assert reason in diagnosis and run.active() is None
    assert not (run.vault / "authority").exists()


@then("the old project data remains intact")
@then("setup names the conflict and preserves all disputed files")
def _intact(unsafe, diagnosis):
    run, _, reason, before = unsafe
    assert reason in diagnosis and tree(run.source) == before


@given(
    "a frozen project with a verified backup and a recorded conversion", target_fixture="frozen"
)
def _frozen(run, scenario):
    host = role_host(scenario, "dev")
    root = host.controls.binding.root
    view = cli(root, {"task": scenario.ids["dev"]}, host)
    revoked = replace(host, controls=replace(host.controls, current=lambda: None))
    return root, revoked, view, run.preview().digest


@when(parsers.parse("the process stops {point}"), target_fixture="paused")
def _pause(run, frozen, point):
    phase = {
        "after staging documents but before rebinding": "staged",
        "after rebinding but before activation": "bound",
        "after activation but before final verification": "published",
    }[point]

    def stop(name):
        if name == phase:
            raise OSError("shutdown")

    with pytest.raises(OSError, match="shutdown"):
        run.apply(frozen[-1], checkpoint=stop)
    state = json.loads((run.vault / "state.json").read_bytes())
    assert state["phase"] == phase
    assert tree(run.vault / "backup/repository") == tree(run.source)
    return state


@then("both installations refuse normal writes until verified recovery")
def _fenced(run, paused, frozen):
    assert run.active() is None
    _attempt(*frozen[:3], run.recipe.old_epoch)
    with (
        pytest.raises(JournalError),
        Journal(run.vault / "authority", "shop", paused["epoch"]).locked(),
    ):
        pytest.fail("A migration writer was exposed")


@when("the operator resumes that conversion from recorded effects", target_fixture="installed")
def _resume(run, frozen):
    return replace(run).apply(frozen[-1])


@then("exactly one root and one writer become active after all controls pass")
def _one(run, paused, installed):
    assert installed.epoch == paused["epoch"] and installed == run.active()
    assert not (installed.root / run.recipe.old_home).exists()
    assert assess(run.operator.verify(installed.root, installed.epoch)).eligible
    with Journal(run.vault / "authority", "shop", installed.epoch).locked() as tx:
        assert tx.read("@publication").version == tx.read("ORD-17").version == 1
    with (
        pytest.raises(JournalError, match="authority_mismatch"),
        Journal(run.vault / "authority", "shop", run.recipe.old_epoch).locked(),
    ):
        pytest.fail("The old epoch acquired a second writer")


@given("conversion failed and a newer local edit exists", target_fixture="failed")
def _failure(run):
    def fail(phase):
        if phase == "published":
            raise OSError("stopped")

    with pytest.raises(OSError, match="stopped"):
        run.apply(run.preview().digest, checkpoint=fail)
    return write(run.vault / "candidate", "pending.txt", "newer")


@when(
    "the operator fences all writers and restores the verified backup", target_fixture="restored"
)
def _restore(run, failed):
    unguarded = replace(run, operator=replace(run.operator, frozen=lambda: False))
    with pytest.raises(MigrationError, match="writers_not_fenced"):
        unguarded.restore()
    return run.restore()


@then("the newer edit is preserved separately for reconciliation")
def _edits(failed, restored):
    assert failed.read_bytes() == b"newer"
    assert (restored / "pending.txt").read_bytes() == b"untracked\n"


@then("the original release, working tree, configuration and tracker agree")
def _original(run, restored):
    assert tree(restored) == tree(run.source)
    assert tree(restored.parent / "private") == tree(run.private)
    assert run.operator.live(restored) == run.operator.live(run.source)


@then("external changes are reconciled before one writer is allowed to resume")
def _external(run, restored, failed):
    external = replace(run, operator=replace(run.operator, live=lambda _: b'{"id":"changed"}'))
    with pytest.raises(MigrationError, match="tracker_mismatch"):
        external.restore()
    assert run.active() is None and failed.read_bytes() == b"newer"
    assert run.restore() == restored and run.active() is None
    with pytest.raises(MigrationError, match="conversion_closed"):
        run.apply(run.preview().digest)


@then("the new release has no switch for running the old process")
def _no_switch(restored):
    attempt = CliRunner().invoke(main, ["flow", "--legacy", "--project", str(restored)])
    assert attempt.exit_code == 2 and "--legacy" in attempt.output
    assert "setup-agentic-flow" not in main.commands


@given(
    "equivalent policies and the installed release without the converter",
    target_fixture="projects",
)
def _projects(tmp_path, monkeypatch):
    legacy = session(tmp_path)
    converted = _apply(legacy).root
    fresh = tmp_path / "fresh"
    write(fresh, "orders.py", "unstaged\n")
    _runtime_only(monkeypatch)
    result = CliRunner().invoke(main, ["init", "--bootstrap", "--yes", "--project", str(fresh)])
    assert result.exit_code == 0, result.output
    for name in ("config.yml", "flow.yml", "flow/project.md", "flow/roles/test.md"):
        data = (converted / ".beadloom" / name).read_text(encoding="utf-8")
        write(fresh / ".beadloom", name, data)
    write(fresh, ".cursor/agents/mentor.md", "A private role\n")
    write(fresh, ".claude/settings.json", '{"theme":"dark"}')
    assert cli(fresh, {})["policy_digest"] == cli(converted, {})["policy_digest"]
    return fresh, converted


@when(
    "the operator lists commands and MCP tools and runs setup, refresh and repair",
    target_fixture="inventories",
)
def _inventory(projects):
    results = []
    for project in projects:
        result = CliRunner().invoke(
            main, ["init", "--bootstrap", "--yes", "--project", str(project)]
        )
        assert result.exit_code != 0 and "workflow" in result.output
        assert not refresh_agentic_flow_files(project)
        apply_config_fixes(project)
        results.append((cli(project, {}), {t.name for t in catalog(project)}))
    return results


@then("both installations expose the same four workflow commands")
def _entries(inventories):
    assert inventories[0] == inventories[1]
    assert set(inventories[0][0]["commands"]) == {
        "task-init",
        "coordinator",
        "checkpoint",
        "templates",
    }


@then("the generic bridge has only work_inspect and work_apply for this workflow")
def _tools(inventories):
    for _, tools in inventories:
        assert {k for k in tools if k.startswith("work_")} == {"work_inspect", "work_apply"}
        assert tools.isdisjoint({"task_init", "checkpoint", "complete_bead", "bead_context"})


@then("old process tools, client setup commands and managed editor hooks stay absent")
def _retired(projects):
    assert {"setup-agentic-flow", "setup-mcp", "setup-rules"}.isdisjoint(main.commands)
    for project in projects:
        assert not (project / ".claude/hooks/beadloom-guard.sh").exists()
        assert b"beadloom-guard.sh" not in (project / ".claude/settings.json").read_bytes()
        assert not (project / ".cursor/agents/dev.md").exists()


@then("unrelated commands, user files and human-owned settings remain intact")
def _personal(projects, inventories):
    for project, (_, tools) in zip(projects, inventories, strict=True):
        assert "get_context" in tools and "reindex" in main.commands
        assert (project / ".cursor/agents/mentor.md").read_bytes() == b"A private role\n"
        assert json.loads((project / ".claude/settings.json").read_bytes())["theme"] == "dark"
    assert b"user-only" in (projects[1] / ".claude/settings.json").read_bytes()


@given(
    parsers.re(
        r"(?P<condition>(?:the legacy and|a managed file|a local override|an inherited"
        r"|a Python-only|a project-only|a legacy command|the proposed|an unresolved) .+)"
    ),
    target_fixture="unsafe",
)
def _configuration(tmp_path, condition):
    run = session(tmp_path)
    recipe = run.recipe
    core, role = recipe.rules
    if condition.startswith("the legacy and"):
        write(run.source, ".beadloom/flow/project.md", "Another policy.")
        reason = "conflicting_rules"
    elif condition.startswith("a managed file"):
        write(run.source, role.path, "Custom guidance.")
        reason = "modified_managed_file"
    elif condition.startswith("a local override"):
        write(run.source, ".beadloom/flow.yml", "skip_review: true\n")
        reason = "unsafe_override"
    elif condition.startswith("an inherited"):
        recipe = replace(recipe, rules=(replace(core, owner=""), role))
        reason = "unassigned_rule:M01"
    elif condition.startswith("a legacy command"):
        recipe = replace(
            recipe,
            replacements=(
                (".beadloom/flow/commands/task-init.md", "Use a shared writable checkout."),
            ),
        )
        reason = "unsafe_instruction"
    elif condition.startswith("the proposed"):
        recipe = replace(recipe, replacements=((".beadloom/flow/project.md", "Drop human text."),))
        reason = "discarded_addition"
    else:
        # The operator owns the applicability and enforcement evidence. The
        # conversion input alone cannot establish that its replacement is safe.
        if condition.startswith("a Python-only"):
            write(run.source, ".beadloom/flow.yml", "stack: [typescript]\n")
            core = replace(core, destination="python.pytest")
        elif condition.startswith("a project-only"):
            core = replace(core, destination="core.orders")
        else:
            assert condition.startswith("an unresolved")
            core = replace(core, verification="warning")

        def accepts(rule):
            profile = yaml.safe_load((run.source / ".beadloom/flow.yml").read_bytes())
            if rule.destination == "python.pytest":
                return "python" in profile["stack"]
            if rule.destination.startswith("core."):
                return rule.owner == "core-maintainer"
            return rule.group != "M01" or rule.verification == "verified-guard"

        recipe = replace(recipe, rules=(core, role))
        run = replace(run, operator=replace(run.operator, check_rule=accepts))
        reason = "missing_rule_evidence:.claude/CLAUDE.md:M01"
    run = replace(run, recipe=recipe)
    return run, run.preview().digest, reason, tree(run.source)


@given(
    "the baseline instructions, project overlays, four commands and five role files",
    target_fixture="baseline",
)
def _baseline(tmp_path):
    run = session(tmp_path)
    root = run.source
    write(
        root,
        ".beadloom/flow/claude/CLAUDE.md",
        "Keep order rules local.\nProtect main.\nUse separate workspaces.\n"
        "Export after release.\nVerify both README files.\n",
    )
    result = CliRunner().invoke(previous_scaffold, ["--project", str(root), "--tool", "claude"])
    assert result.exit_code == 0, result.output
    manifest = json.loads((root / ".beadloom/flow-manifest.json").read_bytes())["written"]
    assert sum(path.startswith(".claude/commands/") for path in manifest) == 4
    assert sum(path.startswith(".claude/agents/") for path in manifest) == 5
    rules = []
    for path in manifest:
        lines = (root / path).read_text(encoding="utf-8").splitlines()
        if path != ".claude/CLAUDE.md":
            rules.append(
                Rule(path, 1, len(lines), path, "workflow.catalog", "entry-probe", "owner")
            )
            continue
        # The previous release renders shorter project facts in this small
        # Python project. The five project rules follow the stack clauses.
        starts = [
            1,
            6,
            16,
            43,
            56,
            63,
            86,
            95,
            117,
            125,
            142,
            175,
            195,
            224,
            251,
            257,
            277,
            302,
            318,
            333,
            364,
            378,
            387,
            398,
            410,
            415,
            436,
            446,
            *range(len(lines) - 4, len(lines) + 2),
        ]
        for n, (first, next_start) in enumerate(pairwise(starts), 1):
            rules.append(
                Rule(
                    path,
                    first,
                    next_start - 1,
                    f"M{n:02}",
                    "project.md" if n >= 29 else "workflow",
                    "operator-review",
                    "" if n == 28 else "owner",
                )
            )
    run = replace(run, recipe=replace(run.recipe, rules=tuple(rules)))
    return run, tree(root)


@when("the maintainer runs a read-only migration preview against a copy", target_fixture="report")
def _preview(baseline):
    return baseline[0].preview().report()


@then("every baseline line belongs to a migration group")
def _coverage(baseline, report):
    source = baseline[0].source
    assert {rule["group"] for rule in report["rules"] if rule["path"] == ".claude/CLAUDE.md"} == {
        f"M{i:02}" for i in range(1, 34)
    }
    for path in report["managed"]:
        ranges = [rule for rule in report["rules"] if rule["path"] == path]
        lines = [n for row in ranges for n in range(row["start"], row["end"] + 1)]
        assert lines == list(range(1, len((source / path).read_bytes().splitlines()) + 1))


@then("each obligation names its source, destination and verification method")
def _mapped(report):
    for rule in report["rules"]:
        assert rule["path"] in report["managed"]
        assert rule["destination"] and rule["verification"]


@then("the report separates approved replacements from unresolved conflicts")
def _separate(report):
    assert report["blockers"] == [{"path": ".claude/CLAUDE.md", "reason": "unassigned_rule:M28"}]
    assert all(rule["owner"] for rule in report["rules"] if rule["group"] != "M28")
    assert report["destinations"][".beadloom/flow/claude/CLAUDE.md"] == ".beadloom/flow/project.md"


@then("the original source bytes, tracker state and client settings are unchanged")
def _readonly(baseline):
    run, before = baseline
    assert tree(run.source) == before and not run.vault.exists()


@given(
    "a legacy example says export version 1 and the installed exporter declares 2",
    target_fixture="run",
)
def _version(tmp_path):
    from beadloom.onboarding.composed_core import core_digest

    run = session(tmp_path)
    name = ".claude/CLAUDE.md"
    content = "Use beadloom export (schema v1).\n"
    write(run.source, name, content)
    manifest = run.source / ".beadloom/flow-manifest.json"
    values = json.loads(manifest.read_bytes())
    values["written"][name] = core_digest(content)
    manifest.write_text(json.dumps(values), encoding="utf-8")
    rule = Rule(name, 1, 1, "M13", "federation.export", "schema-owner", "owner")
    assert EXPORT_SCHEMA_VERSION == 2
    return replace(run, recipe=replace(run.recipe, rules=(rule, run.recipe.rules[1])))


@when("a caller asks for current federation guidance", target_fixture="guidance")
def _guide(run):
    return cli(_apply(run).root, {})["guidance"]


@then("the active reference uses version 2 and identifies the implementation source")
def _current_version(guidance):
    assert f"schema v{EXPORT_SCHEMA_VERSION}" in guidance
    assert "beadloom.graph.federation.export.EXPORT_SCHEMA_VERSION" in guidance


@then("the historical example remains available only as migration evidence")
def _history(run, guidance):
    assert "schema v1" not in guidance
    assert b"schema v1" in (run.vault / "backup/repository/.claude/CLAUDE.md").read_bytes()
    assert not (run.active().root / ".claude/CLAUDE.md").exists()


@given("old descriptions, separate number reservations and an archive", target_fixture="run")
def _issues(tmp_path):
    from tests.support.project_records import book
    from tests.support.transfer_authority import prepared

    from beadloom.application.work.project_model import Historical

    project = prepared(tmp_path, issues=(2,))
    project.records = book(project.rig)
    project.records.initialise(
        history=(Historical(2, "Count refunds", "high", "open", "Expected one. See #70."),)
    )
    project.activate()
    return assigned(tmp_path, project)


@given("some original entries predate reservations")
def _no_reservation(run):
    root = run.source / run.recipe.old_home
    assert not (root / "Feedback/0001.md").exists()
    assert (root / "Feedback/0002.md").is_file()
    assert b"1. Earlier decision" in (root / "archive/Feedback-closed.md").read_bytes()


@then("historical numbers, bodies, dispositions and work links survive")
def _historical(installed):
    issues = installed.root / "development/Issues"
    first = (issues / "0001.md").read_bytes()
    second = (issues / "0002.md").read_bytes()
    assert b"Original evidence." in first and b"Current status \xc2\xb7 closed" in first
    assert b"Expected one. See #70." in second and b"Current status \xc2\xb7 open" in second
    assert b"ORD-17 shop-1" in second


@then("no invented owner or duplicate reservation appears")
def _allocation(installed):
    issues = installed.root / "development/Issues"
    assert sorted(p.name for p in issues.iterdir()) == ["0001.md", "0002.md"]
    assert b"Holder:" not in (issues / "0001.md").read_bytes()
    assert (issues / "0002.md").read_bytes().count(b"**Holder:** shop-1") == 1


@then("the index agrees with the canonical records after regeneration")
def _regenerate(run, installed):
    with Journal(run.vault / "authority", "shop", installed.epoch).locked() as tx:
        records = Book.unpack(tx.read("@project-records").payload)
    assert set(records.entries) == {1, 2} and records.linked("ORD-17") == (2,)
    for name, image in render(records, "docs/features").items():
        assert (installed.root / "development" / name).read_bytes() == image
