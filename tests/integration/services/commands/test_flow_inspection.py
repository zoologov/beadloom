"""Inspect a project and one task without a caller session or implicit edits."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from beadloom.services.bd_seam import BdResult, BdUnavailableError
from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def shop(tmp_path: Path) -> Path:
    (tmp_path / ".beads").mkdir()
    (tmp_path / ".beadloom").mkdir()
    (tmp_path / ".beadloom/config.yml").write_text(
        "work: {version: 1, project_id: shop, root: planning/tasks}\n", encoding="utf-8"
    )
    folder = tmp_path / "planning/tasks/ORD-17"
    folder.mkdir(parents=True)
    (folder / "BRIEF.md").write_text("# ORD-17\n\n## Goal\n\nCount orders.", encoding="utf-8")
    (folder / "ACTIVE.md").write_text("Author believes this passes.", encoding="utf-8")
    return tmp_path


def _record(task: str, role: str, **fields: object) -> dict[str, object]:
    return {
        "id": task,
        "status": "open",
        "metadata": {
            "beadloom_project": "shop",
            "beadloom_item": "ORD-17",
            "beadloom_assignment": role,
            "beadloom_format": "1",
            "beadloom_operation": "one",
            "beadloom_role": role,
        },
        "description": "epic: ORD-17\nrefs: shop-order, shop-stock",
        **fields,
    }


def _inspect(
    project: Path, rows: list[dict[str, object]], *args: str, code: int = 0
) -> dict[str, object]:
    with patch("beadloom.services.bd_seam.work.run_bd") as bd:
        bd.return_value = BdResult(0, json.dumps(rows), "")
        result = CliRunner().invoke(main, ["flow", "--project", str(project), *args, "--json"])
        assert result.exit_code == code, (result.exception, result.output)
        assert bd.call_count == 1
        argv = bd.call_args.args[0]
        assert argv[0] == "list"
        assert {"--sandbox", "--readonly", "--all", "--limit", "0"} <= set(argv)
        assert bd.call_args.kwargs["cwd"] == str(project)
        parsed: dict[str, object] = json.loads(result.stdout)
        assert parsed["allowed_actions"] == []
        assert "context_receipt" not in parsed
        return parsed


def test_resume_resolves_all_refs_and_verified_document_bytes(shop: Path) -> None:
    dev = _record("shop-a", "dev", status="in_progress", assignee="owner")
    direct = _inspect(shop, [dev], "--task", "shop-a")
    other = _inspect(shop, [dev], "checkpoint", "--task", "shop-a")
    assert direct["key"] == "ORD-17"
    assert direct["task"] == "shop-a"
    assert direct["refs"] == ["shop-order", "shop-stock"]
    assert direct["role"] == "dev"
    assert direct["ownership_verified"] is False
    assert direct["documents"] == other["documents"]
    assert "planning/tasks/ORD-17/BRIEF.md" in str(direct["documents"])
    assert "sha256:" in str(direct["documents"])
    assert "authority_unbound" in direct["missing"]
    assert direct["next"]


def test_inspection_by_key_never_selects_the_first_assignment(shop: Path) -> None:
    dev = _record("shop-a", "dev")
    test = _record("shop-b", "test", dependencies=[{"type": "blocks", "depends_on_id": "shop-a"}])
    result = _inspect(shop, [test, dev], "coordinator", "--key", "ORD-17")
    assert result["key"] == "ORD-17"
    assert result["task"] is None
    assert result["tasks"] == ["shop-a", "shop-b"]
    blocked = _inspect(shop, [test, dev], "--task", "shop-b")
    assert blocked["blockers"] == ["shop-a"]
    dev["status"] = "closed"
    assert _inspect(shop, [test, dev], "--task", "shop-b")["blockers"] == []


def test_a_reviewer_cannot_obtain_author_material_from_a_task_or_key(shop: Path) -> None:
    record = _record(
        "shop-r",
        "review",
        title="Author says it is perfect",
        notes="Author proposes approval",
        comments=[{"text": "Author wants a green verdict"}],
    )
    for args in [("--task", "shop-r"), ("--key", "ORD-17")]:
        result = _inspect(shop, [record], *args)
        assert "Author" not in str(result)
        assert "ACTIVE.md" not in str(result)


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        ("beadloom_project", "other", "project_mismatch"),
        ("beadloom_item", "../outside", "invalid_binding"),
        ("beadloom_format", 1, "invalid_binding"),
        ("beadloom_role", "administrator", "invalid_binding"),
        ("beadloom_assignment", "", "invalid_binding"),
    ],
)
def test_inconsistent_bindings_are_not_guessed(
    shop: Path, field: str, value: object, reason: str
) -> None:
    record = _record("shop-a", "dev")
    metadata = record["metadata"]
    assert isinstance(metadata, dict)
    metadata[field] = value
    assert _inspect(shop, [record], "--task", "shop-a", code=1)["reason"] == reason


def test_a_second_dag_with_the_same_key_is_a_conflict(shop: Path) -> None:
    rows = [_record("shop-a", "dev"), _record("shop-c", "dev")]
    assert _inspect(shop, rows, "--task", "shop-a", code=1)["reason"] == "ambiguous_assignment"
    assert _inspect(shop, rows, "--key", "ORD-17", code=1)["reason"] == "ambiguous_assignment"


def test_an_unknown_dependency_is_not_treated_as_done(shop: Path) -> None:
    row = _record("shop-a", "test", dependencies=[{"type": "blocks", "depends_on_id": "other"}])
    result = _inspect(shop, [row], "--task", "shop-a", code=1)
    assert result["reason"] == "unresolved_dependency"


def test_legacy_task_without_a_work_key_has_no_implicit_branch_binding(shop: Path) -> None:
    record = {"id": "shop-a", "title": "ORD-17", "description": "refs: shop-order"}
    assert _inspect(shop, [record], "--task", "shop-a", code=1)["reason"] == "missing_binding"


def test_ambiguous_document_roots_block_a_read(shop: Path) -> None:
    other = shop / "development/docs/features/ORD-17"
    other.mkdir(parents=True)
    (other / "BRIEF.md").write_text("another copy", encoding="utf-8")
    rows = [_record("shop-a", "dev")]
    assert _inspect(shop, rows, "--task", "shop-a", code=1)["reason"] == "ambiguous_root"


def test_an_unavailable_tracker_returns_a_diagnostic_instead_of_local_authority(
    shop: Path,
) -> None:
    with patch(
        "beadloom.services.bd_seam.work.run_bd",
        side_effect=BdUnavailableError("tracker not installed"),
    ):
        args = ["flow", "--project", str(shop), "--task", "x", "--json"]
        result = CliRunner().invoke(main, args)
        assert result.exit_code == 2
        report = json.loads(result.stdout)
        assert report["reason"] == "tracker_offline"
        assert report["allowed_actions"] == []


@pytest.mark.parametrize(
    "reply",
    [
        BdResult(1, "", "tracker refused"),
        BdResult(0, "bad output", ""),
        BdResult(0, "[null]", ""),
        BdResult(0, "[]", "Showing 0 of 2"),
    ],
)
def test_incomplete_tracker_answers_are_not_proof_of_absence(shop: Path, reply: BdResult) -> None:
    with patch("beadloom.services.bd_seam.work.run_bd", return_value=reply):
        args = ["flow", "checkpoint", "--project", str(shop), "--task", "shop-a", "--json"]
        result = CliRunner().invoke(main, args)
        assert result.exit_code == 2, result.output
        assert json.loads(result.stdout)["reason"] == "tracker_offline"


def test_an_incomplete_record_cannot_release_a_task(shop: Path) -> None:
    row = _record("shop-a", "dev", dependency_count=1, dependencies=[])
    assert _inspect(shop, [row], "--task", "shop-a", code=1)["reason"] == "unresolved_dependency"


def test_an_ambiguous_specification_family_cannot_be_chosen_by_file_order(shop: Path) -> None:
    (shop / "planning/tasks/ORD-17/PRD.md").write_text("extra", encoding="utf-8")
    rows = [_record("shop-a", "dev")]
    assert _inspect(shop, rows, "--key", "ORD-17", code=1)["reason"] == "ambiguous_route"


def test_a_symlinked_document_is_not_read(shop: Path) -> None:
    folder = shop / "planning/tasks/ORD-17"
    (folder / "PLAN.md").symlink_to(folder / "ACTIVE.md")
    rows = [_record("shop-a", "dev")]
    assert _inspect(shop, rows, "--key", "ORD-17", code=2)["reason"] == "unreadable_documents"


def test_a_changed_description_cannot_silently_change_the_recorded_key(shop: Path) -> None:
    rows = [_record("shop-a", "dev", description="feature: OTHER\nrefs: shop-order")]
    assert _inspect(shop, rows, "--key", "ORD-17", code=1)["reason"] == "conflicting_key"


def test_unbound_selection_does_not_read_an_ambient_database(tmp_path: Path) -> None:
    with patch("beadloom.services.bd_seam.work.run_bd") as bd:
        result = _read_unbound(tmp_path)
        assert result["reason"] == "migration_required"
        bd.assert_not_called()


def _read_unbound(root: Path) -> dict[str, object]:
    args = ["flow", "--project", str(root), "--task", "shop-a", "--json"]
    result = CliRunner().invoke(main, args)
    assert result.exit_code == 2
    report: dict[str, object] = json.loads(result.stdout)
    return report


def test_every_declared_ref_is_checked_against_an_existing_read_only_index(shop: Path) -> None:
    import sqlite3
    from contextlib import closing

    from beadloom.infrastructure.db import create_schema
    from tests.support.in_memory_graph import add_node

    database = shop / ".beadloom/beadloom.db"
    rows = [_record("shop-a", "dev")]
    before = _inspect(shop, rows, "--task", "shop-a")
    assert before["graph"] == {"status": "unavailable"}
    assert not database.exists()
    with closing(sqlite3.connect(database)) as conn:
        create_schema(conn)
        add_node(conn, "shop-order", "feature")
        conn.commit()
    unchanged = database.read_bytes()
    after = _inspect(shop, rows, "--task", "shop-a")
    assert after["graph"] == {"status": "incomplete", "unresolved": ["shop-stock"]}
    assert "graph_refs" in after["missing"]
    assert database.read_bytes() == unchanged


def test_a_matching_active_row_cannot_substitute_for_checkpoint_evidence(shop: Path) -> None:
    rows = [_record("shop-a", "dev", status="in_progress")]
    path = shop / "planning/tasks/ORD-17/ACTIVE.md"
    missing = _inspect(shop, rows, "--task", "shop-a")
    assert missing["active_row"] == "missing"
    prefix = "| Bead | Status | Notes |\n|---|---|---|\n"
    body = "| shop-a | in progress | Author narrative |\n"
    path.write_text(prefix + body, encoding="utf-8")
    found = _inspect(shop, rows, "--task", "shop-a")
    assert found["active_row"] == "matches"
    assert "checkpoint" in found["missing"]
    assert "Author narrative" not in str(found)
    path.write_text(prefix + body.replace("in progress", "done"), encoding="utf-8")
    assert _inspect(shop, rows, "--task", "shop-a")["active_row"] == "stale"
    path.write_text(prefix + body + body, encoding="utf-8")
    assert _inspect(shop, rows, "--task", "shop-a")["active_row"] == "ambiguous"


def test_human_task_view_names_missing_evidence_and_does_not_repeat_notes(shop: Path) -> None:
    dev = _record("shop-a", "dev", notes="private assessment")
    review = _record(
        "shop-b", "review", dependencies=[{"type": "blocks", "depends_on_id": "shop-a"}]
    )
    reply = BdResult(0, json.dumps([dev, review]), "")
    with patch("beadloom.services.bd_seam.work.run_bd", return_value=reply):
        result = CliRunner().invoke(main, ["flow", "--project", str(shop), "--task", "shop-b"])
    assert result.exit_code == 0
    assert "private assessment" not in result.output
    assert "shop-a" in result.output
    assert "authority_unbound" in result.output
    assert "ownership unverified" in result.output
    assert "planning/tasks/ORD-17/BRIEF.md" in result.output
    assert "Progress row: missing" in result.output


def test_a_local_declaration_still_needs_a_tracker(shop: Path) -> None:
    (shop / ".beads").rmdir()
    with patch("beadloom.services.bd_seam.work.run_bd") as bd:
        result = CliRunner().invoke(
            main, ["flow", "coordinator", "--project", str(shop), "--key", "ORD-17"]
        )
        assert result.exit_code == 2
        assert "tracker_offline" in result.output
        bd.assert_not_called()


def test_a_real_task_can_be_inspected_by_two_separate_invocations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import shutil

    from tests.support.bd_rig import a_bd_rig, bd_in

    if not shutil.which("bd"):
        pytest.skip("This cross-process check requires an installed tracker.")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("BD_NON_INTERACTIVE", "1")
    for selector in ("BEADS_DIR", "BEADS_DB", "BD_DB"):
        monkeypatch.delenv(selector, raising=False)
    rig = a_bd_rig(tmp_path)
    local = rig / ".beadloom"
    local.mkdir()
    (local / "config.yml").write_text("work: {project_id: shop, version: 1}", encoding="utf-8")
    folder = rig / "development/docs/features/ORD-17"
    folder.mkdir(parents=True)
    (folder / "BRIEF.md").write_text("Count orders.", encoding="utf-8")
    example = _record("template", "dev")
    created = bd_in(
        rig,
        "create",
        "Count non-cancelled orders",
        "--type",
        "task",
        "--description",
        str(example["description"]),
        "--metadata",
        json.dumps(example["metadata"]),
        "--json",
    )
    assert created.returncode == 0, created.stderr
    task = json.loads(created.stdout)["id"]
    before = bd_in(rig, "show", task, "--sandbox", "--readonly", "--json")
    assert before.returncode == 0
    for selection in (["--task", task], ["checkpoint", "--task", task]):
        args = ["flow", "--project", str(rig), *selection, "--json"]
        result = CliRunner().invoke(main, args)
        assert result.exit_code == 0, result.output
        report = json.loads(result.stdout)
        assert report["key"] == "ORD-17"
        assert report["refs"] == ["shop-order", "shop-stock"]
        assert report["task"] == task
        assert report["allowed_actions"] == []
    after = bd_in(rig, "show", task, "--sandbox", "--readonly", "--json")
    assert after.returncode == 0
    assert json.loads(before.stdout) == json.loads(after.stdout)
    assert not (folder / "ACTIVE.md").exists()


def test_a_fresh_clone_can_locate_specifications_but_cannot_claim_from_an_export(
    shop: Path,
) -> None:
    exported = shop / ".beads/issues.jsonl"
    record = _record("shop-a", "dev", comments=[{"text": "Author believes this passes."}])
    exported.write_text(json.dumps(record) + "\n", encoding="utf-8")
    before = exported.read_bytes()
    with patch(
        "beadloom.services.bd_seam.work.run_bd", side_effect=BdUnavailableError("no tracker")
    ):
        args = ["flow", "--project", str(shop), "--task", "shop-a", "--json"]
        result = CliRunner().invoke(main, args)
    assert result.exit_code == 2
    report = json.loads(result.stdout)
    assert report["source"] == "export"
    assert report["outcome"] == "unavailable"
    assert report["reason"] == "tracker_offline"
    assert report["key"] == "ORD-17"
    assert report["refs"] == ["shop-order", "shop-stock"]
    assert report["ownership_verified"] is False
    assert "Author believes" not in result.output
    assert report["allowed_actions"] == []
    assert exported.read_bytes() == before


def test_a_stale_export_cannot_replace_the_live_answer(shop: Path) -> None:
    exported = shop / ".beads/issues.jsonl"
    exported.write_text(json.dumps(_record("shop-a", "dev")) + "\n", encoding="utf-8")
    result = _inspect(shop, [], "--task", "shop-a", code=1)
    assert result["reason"] == "task_not_found"
    assert "key" not in result


def test_an_incomplete_export_does_not_return_a_partial_item(shop: Path) -> None:
    exported = shop / ".beads/issues.jsonl"
    exported.write_text(json.dumps(_record("shop-a", "dev")) + "\n{", encoding="utf-8")
    with patch(
        "beadloom.services.bd_seam.work.run_bd", side_effect=BdUnavailableError("no tracker")
    ):
        result = _read_unbound(shop)
    assert result["reason"] == "tracker_offline"
    assert "key" not in result


def test_a_declaration_and_a_tracker_row_cannot_silently_disagree_on_scope(shop: Path) -> None:
    brief = shop / "planning/tasks/ORD-17/BRIEF.md"
    brief.write_text(
        "# Brief\n\n## Axes\n\n"
        "| Axis | Node | Sites | Owns unread | In scope | Why |\n"
        "|---|---|---|---|---|---|\n"
        "| branches | shop-order | measure | none | yes | target |\n"
        "| callers | shop-stock | measure | none | no | excluded |\n",
        encoding="utf-8",
    )
    report = _inspect(shop, [_record("shop-a", "dev")], "--task", "shop-a", code=1)
    assert report["reason"] == "scope_conflict"


def test_inspecting_a_checkpointed_wal_index_creates_no_sidecars(shop: Path) -> None:
    import sqlite3
    from contextlib import closing

    from beadloom.infrastructure.db import create_schema
    from tests.support.in_memory_graph import add_node

    database = shop / ".beadloom/beadloom.db"
    with closing(sqlite3.connect(database)) as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        create_schema(conn)
        add_node(conn, "shop-order", "feature")
        add_node(conn, "shop-stock", "feature")
        conn.commit()
    before = {p: p.read_bytes() for p in shop.rglob("*") if p.is_file()}
    rows = [_record("shop-a", "dev")]
    report = _inspect(shop, rows, "--task", "shop-a")
    assert report["graph"] == {"status": "indexed", "unresolved": []}
    assert {p: p.read_bytes() for p in shop.rglob("*") if p.is_file()} == before


def test_a_live_wal_cannot_be_silently_excluded_from_the_read(shop: Path) -> None:
    import sqlite3
    from contextlib import closing

    from beadloom.infrastructure.db import create_schema

    database = shop / ".beadloom/beadloom.db"
    with closing(sqlite3.connect(database)) as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        create_schema(conn)
        conn.commit()
        report = _inspect(shop, [_record("shop-a", "dev")], "--task", "shop-a")
        assert report["graph"]["status"] == "unavailable"
        assert "graph_refs" in report["missing"]


@pytest.mark.parametrize("selector", ["BEADS_DIR", "BEADS_DB", "BD_DB"])
def test_bd_rig_never_inherits_a_tracker_selector(tmp_path, monkeypatch, selector):
    from tests.support.bd_rig import bd_in

    monkeypatch.setenv(selector, str(tmp_path / "unrelated"))
    with patch("tests.support.bd_rig.subprocess.run") as run:
        bd_in(tmp_path, "create", "local only")
    assert selector not in run.call_args.kwargs["env"]


def test_public_work_reads_ignore_ambient_tracker_selectors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import shutil

    from tests.support.bd_rig import a_bd_rig, bd_in
    from tests.support.work_protocol import mcp

    if not shutil.which("bd"):
        pytest.skip("This cross-process check requires an installed tracker.")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("BD_NON_INTERACTIVE", "1")
    roots = []
    ids = []
    for name in ("local", "elsewhere"):
        directory = tmp_path / name
        directory.mkdir()
        root = a_bd_rig(directory)
        roots.append(root)
        (root / ".beadloom").mkdir()
        (root / ".beadloom/config.yml").write_text(
            "work: {project_id: shop, version: 1}", encoding="utf-8"
        )
        example = _record("template", "dev")
        created = bd_in(
            root,
            "create",
            name,
            "--type",
            "task",
            "--description",
            f"epic: ORD-17\nrefs: shop-{name}",
            "--metadata",
            json.dumps(example["metadata"]),
            "--json",
        )
        assert created.returncode == 0, created.stderr
        ids.append(json.loads(created.stdout)["id"])
    other = roots[1] / ".beads"
    monkeypatch.setenv("BEADS_DIR", str(other))
    monkeypatch.setenv("BEADS_DB", str(other / "embeddeddolt"))
    monkeypatch.setenv("BD_DB", str(other / "embeddeddolt"))
    result = CliRunner().invoke(
        main, ["flow", "--project", str(roots[0]), "--key", "ORD-17", "--json"]
    )
    assert result.exit_code == 0, result.output
    view = json.loads(result.stdout)
    assert view == mcp(roots[0], {"key": "ORD-17"})
    assert view["source"] == "tracker" and view["tasks"] == [ids[0]]
    assert view["refs"] == ["shop-local"] and view["allowed_actions"] == []


@pytest.mark.parametrize(("flag", "value"), [("--task", "shop-b"), ("--key", "ORD-18")])
def test_export_cannot_prove_absence(shop: Path, flag: str, value: str) -> None:
    exported = shop / ".beads/issues.jsonl"
    row = _record("shop-a", "dev")
    exported.write_text(json.dumps(row) + "\n", encoding="utf-8")
    with patch(
        "beadloom.services.bd_seam.work.run_bd", side_effect=BdUnavailableError("no tracker")
    ):
        args = ["flow", "--project", str(shop), flag, value, "--json"]
        result = CliRunner().invoke(main, args)
    assert result.exit_code == 2, result.stdout
    report = json.loads(result.stdout)
    assert report["source"] == "export"
    assert report["outcome"] == "unavailable" and report["reason"] == "tracker_offline"
    assert not report["allowed_actions"] and not report["may_close"]
    assert "context_receipt" not in report and "key" not in report
    live = _inspect(shop, [row], flag, value, code=1)
    assert live["reason"] == ("task_not_found" if flag == "--task" else "item_not_found")
