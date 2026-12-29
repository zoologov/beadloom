# beadloom:feature=reindex
"""A configuration-only change must replace the same planning rows as a fresh build."""

from __future__ import annotations

from contextlib import closing
from typing import TYPE_CHECKING

import pytest

from beadloom.application.reindex import incremental_reindex, reindex
from beadloom.context_oracle.search import search_fts5
from beadloom.infrastructure.db import get_meta, open_db, readonly_connection
from tests.support.reindex_project import empty_project, index_path

if TYPE_CHECKING:
    from pathlib import Path

_FLOW = ".beadloom/flow.yml"
_CONFIG = ".beadloom/config.yml"
_WORK = "work: {version: 1, project_id: tea, root: sprint/work}\n"
_OVERRIDE = 'doc_roots: {to_be: {roots: ["outline/*/*.md"]}}\n'
_OLD = ".claude/development/docs/features/LEG-1/CONTEXT.md"
_NEW = "sprint/work/NEW-1/CONTEXT.md"
_CUSTOM = "outline/ALT-1/CONTEXT.md"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = empty_project(tmp_path / "project")
    for rel in (_OLD, _NEW, _CUSTOM, "sprint/work/NEW-1/ACTIVE.md", "docs/DOC.md"):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# Teashop\n\nInventory for {rel}.\n", encoding="utf-8")
    return root


def _check_index(root: Path, expected: str | None) -> list[tuple[str, ...]]:
    paths = [] if expected is None else [expected]
    with readonly_connection(index_path(root)) as conn:
        assert [r["ref_id"] for r in search_fts5(conn, "inventory", kind="to_be")] == paths
        assert [r[0] for r in conn.execute("SELECT path FROM docs WHERE space='to_be'")] == paths
        assert not conn.execute("PRAGMA foreign_key_check").fetchall()
        return [
            tuple(row)
            for row in conn.execute(
                "SELECT d.path, d.space, d.hash, c.content FROM docs d "
                "LEFT JOIN chunks c ON c.doc_id=d.id ORDER BY d.path, c.chunk_index"
            )
        ]


@pytest.mark.parametrize(
    ("declaration", "before", "after", "old_path", "new_path"),
    [
        (_FLOW, None, _WORK, _OLD, _NEW),
        (_CONFIG, None, _WORK, _OLD, _NEW),
        (_FLOW, _WORK, _WORK.replace("sprint/work", "outline"), _NEW, _CUSTOM),
        (_FLOW, _WORK, _WORK.replace("sprint/work", "empty/tasks"), _NEW, None),
        (_FLOW, _WORK, "work: [", _NEW, None),
        (_FLOW, _WORK, _WORK.replace("tea", "[]"), _NEW, None),
        (_CONFIG, None, _OVERRIDE, _OLD, _CUSTOM),
        (_CONFIG, _OVERRIDE, "doc_roots: {to_be: {roots: []}}", _CUSTOM, None),
        (
            _CONFIG,
            _OVERRIDE,
            _OVERRIDE.replace("}}", "}, working: {kinds: [CONTEXT]}}"),
            _CUSTOM,
            None,
        ),
    ],
)
def test_only_the_selection_changes_in_both_directions(
    project: Path,
    declaration: str,
    before: str | None,
    after: str,
    old_path: str | None,
    new_path: str | None,
) -> None:
    settings = project / declaration
    if before is not None:
        settings.write_text(before, encoding="utf-8")
    reindex(project)
    _check_index(project, old_path)
    for body, expected in ((after, new_path), (before, old_path)):
        if body is None:
            settings.unlink()
        else:
            settings.write_text(body, encoding="utf-8")
        assert not incremental_reindex(project).nothing_changed
        indexed = _check_index(project, expected)
        assert incremental_reindex(project).nothing_changed
        reindex(project)
        assert _check_index(project, expected) == indexed


def test_a_masked_binding_change_skips_the_planning_walk(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (project / _CONFIG).write_text(_OVERRIDE, encoding="utf-8")
    reindex(project)

    def unexpected_walk(*args: object) -> None:
        pytest.fail("the selection did not change")

    monkeypatch.setattr("beadloom.infrastructure.doc_roots.DocSpaces.classify", unexpected_walk)
    (project / _FLOW).write_text(_WORK, encoding="utf-8")
    assert incremental_reindex(project).nothing_changed
    _check_index(project, _CUSTOM)


@pytest.mark.parametrize("restore", [False, True])
def test_retry_after_search_failed(
    project: Path, monkeypatch: pytest.MonkeyPatch, restore: bool
) -> None:
    reindex(project)
    (project / _FLOW).write_text(_WORK, encoding="utf-8")

    def interrupt(*args: object) -> None:
        raise RuntimeError("interrupted")

    with monkeypatch.context() as patch:
        patch.setattr("beadloom.context_oracle.search.populate_search_index", interrupt)
        with pytest.raises(RuntimeError, match="interrupted"):
            incremental_reindex(project)

    if restore:
        (project / _FLOW).unlink()
    assert not incremental_reindex(project).nothing_changed
    _check_index(project, _OLD if restore else _NEW)
    assert incremental_reindex(project).nothing_changed


def test_an_index_without_a_selection_record_refreshes_once(project: Path) -> None:
    reindex(project)
    with closing(open_db(index_path(project))) as conn, conn:
        conn.execute("DELETE FROM meta WHERE key='to_be_selection'")
    assert not incremental_reindex(project).nothing_changed
    _check_index(project, _OLD)
    assert incremental_reindex(project).nothing_changed


def _linked_manual(project: Path) -> None:
    # AS-IS paths are relative to docs/, TO-BE paths to the project. The
    # planning row takes precedence while selected and readable.
    reference = project / "docs" / _NEW
    reference.parent.mkdir(parents=True)
    reference.write_text("# Manual\n\nReference.\n", encoding="utf-8")
    (project / "docs/z-guide.md").write_text("# Extra\n\nLast chapter.\n", encoding="utf-8")
    (project / "src/tea.py").write_text("def brew(): pass\n", encoding="utf-8")
    (project / ".beadloom/_graph/tea.yml").write_text(
        "nodes:\n  - ref_id: tea\n    kind: service\n    source: src/\n"
        f"    docs: [docs/{_NEW}, docs/z-guide.md]\n",
        encoding="utf-8",
    )


def test_a_reference_and_a_plan_share_an_index_key(project: Path) -> None:
    _linked_manual(project)
    reindex(project)
    for bound in (True, False):
        if bound:
            (project / _FLOW).write_text(_WORK, encoding="utf-8")
        else:
            (project / _FLOW).unlink()
        incremental_reindex(project)
        with readonly_connection(index_path(project)) as conn:
            entry = conn.execute("SELECT space,ref_id FROM docs WHERE path=?", (_NEW,)).fetchone()
            expected = ("to_be", None) if bound else ("as_is", "tea")
            assert entry is not None and tuple(entry) == expected
            pairs = conn.execute("SELECT doc_path FROM sync_state WHERE ref_id='tea'").fetchall()
            assert sorted(r[0] for r in pairs) == (
                ["z-guide.md"] if bound else [_NEW, "z-guide.md"]
            )
            if not bound:
                snippet = search_fts5(conn, "reference", kind="service")[0]["snippet"]
                assert snippet.index("Reference") < snippet.index("Last chapter")
            assert bool(search_fts5(conn, "reference", kind="service")) == (not bound)


@pytest.mark.parametrize("edit_source", [False, True])
def test_retry_restores_a_manual_missing_from_an_earlier_refresh(
    project: Path, edit_source: bool
) -> None:
    _linked_manual(project)
    (project / _FLOW).write_text(_WORK, encoding="utf-8")
    reindex(project)
    assert incremental_reindex(project).nothing_changed

    # State left by an old refresh that removed the plan after discovery:
    # file_index retains the manual, but neither space owns the key in docs.
    (project / _NEW).unlink()
    with closing(open_db(index_path(project))) as conn, conn:
        removed = conn.execute("DELETE FROM docs WHERE path=? AND space='to_be'", (_NEW,))
        assert removed.rowcount == 1
        conn.execute("DELETE FROM search_index WHERE ref_id=?", (_NEW,))
    if edit_source:
        (project / "src/tea.py").write_text("def brew(): return 2\n", encoding="utf-8")

    def manual() -> tuple[object, ...]:
        with readonly_connection(index_path(project)) as conn:
            entry = conn.execute("SELECT space,ref_id FROM docs WHERE path=?", (_NEW,)).fetchone()
            pairs = conn.execute("SELECT doc_path FROM sync_state WHERE ref_id='tea'")
            return (
                tuple(entry) if entry else None,
                sorted(r[0] for r in pairs),
                [r["ref_id"] for r in search_fts5(conn, "reference", kind="service")],
            )

    assert manual() == (None, ["z-guide.md"], [])
    assert not incremental_reindex(project).nothing_changed
    restored = manual()
    assert restored == (("as_is", "tea"), [_NEW, "z-guide.md"], ["tea"])
    assert incremental_reindex(project).nothing_changed
    assert manual() == restored
    reindex(project)
    assert manual() == restored


@pytest.mark.parametrize("condition", ["invalid_utf8", "unreadable", "empty"])
def test_only_readable_plans_displace_a_manual(
    project: Path, condition: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    _linked_manual(project)
    (project / _FLOW).write_text(_WORK, encoding="utf-8")
    plan = project / _NEW
    original = plan.read_bytes()

    def state() -> tuple[object, ...]:
        with readonly_connection(index_path(project)) as conn:
            row = conn.execute("SELECT space,ref_id FROM docs WHERE path=?", (_NEW,)).fetchone()
            pairs = conn.execute("SELECT doc_path FROM sync_state WHERE ref_id='tea'")
            return (
                tuple(row) if row else None,
                sorted(r[0] for r in pairs),
                [r["ref_id"] for r in search_fts5(conn, "reference", kind="service")],
                [r["ref_id"] for r in search_fts5(conn, "inventory", kind="to_be")],
            )

    reindex(project)
    baseline = state()
    assert baseline == (("to_be", None), ["z-guide.md"], [], [_NEW])
    with monkeypatch.context() as patch:
        if condition == "unreadable":
            # A chmod-only test gives a different result when run as root.
            open_file = type(plan).open

            def denied(path: Path, *args: object, **kwargs: object):
                if path == plan:
                    raise PermissionError
                return open_file(path, *args, **kwargs)

            patch.setattr(type(plan), "open", denied)
        else:
            plan.write_bytes(b"\xff\xfe" if condition == "invalid_utf8" else b"")
        assert not incremental_reindex(project).nothing_changed
        ordinary = state()
        if condition == "empty":
            assert ordinary == (("to_be", None), ["z-guide.md"], [], [])
        else:
            assert ordinary == (("as_is", "tea"), [_NEW, "z-guide.md"], ["tea"], [])
        assert incremental_reindex(project).nothing_changed
        assert state() == ordinary
        reindex(project)
        assert state() == ordinary

    plan.write_bytes(original)
    assert not incremental_reindex(project).nothing_changed
    assert state() == baseline
    assert incremental_reindex(project).nothing_changed


@pytest.mark.parametrize("directory", ["manual", "docs/manual", "../manual"])
@pytest.mark.parametrize("name", ["DOC.md", "notes.md"])
def test_reference_and_planning_roots_move_together(
    project: Path, directory: str, name: str
) -> None:
    custom = project / directory
    custom.mkdir(parents=True)
    (custom / name).write_text("# Catalogue\n\nCustom catalogue.\n", encoding="utf-8")
    config = project / _CONFIG
    reindex(project)
    for bound in (True, False):
        if bound:
            config.write_text(f"docs_dir: {directory}\n{_WORK}", encoding="utf-8")
        else:
            config.unlink()
        assert not incremental_reindex(project).nothing_changed
        expected = _NEW if bound else _OLD
        indexed = _check_index(project, expected)
        assert incremental_reindex(project).nothing_changed
        reindex(project)
        assert indexed == _check_index(project, expected)


@pytest.mark.parametrize("with_record", [True, False])
def test_a_nested_directory_change_can_keep_exactly_the_same_files(
    project: Path, with_record: bool
) -> None:
    reference = project / "docs/DOC.md"
    manual = project / "docs/manual"
    manual.mkdir()
    reference.rename(manual / "DOC.md")
    reindex(project, docs_dir=manual)
    if not with_record:
        with closing(open_db(index_path(project))) as conn, conn:
            conn.execute("DELETE FROM meta WHERE key='docs_dir'")
    assert not incremental_reindex(project).nothing_changed
    assert {row[0] for row in _check_index(project, _OLD)} == {"manual/DOC.md", _OLD}
    assert incremental_reindex(project).nothing_changed


@pytest.mark.parametrize("bad_data", [b"work: [PRIVATE", b"\xff", b"- PRIVATE"])
@pytest.mark.parametrize("full", [True, False])
def test_an_unusable_config_leaves_the_database_untouched(
    project: Path, bad_data: bytes, full: bool
) -> None:
    config = project / _CONFIG
    config.write_bytes(bad_data)
    run = reindex if full else incremental_reindex
    with pytest.raises(ValueError, match=r"config\.yml"):
        run(project)
    assert not index_path(project).exists()
    config.unlink()
    reindex(project)
    snapshot = index_path(project).read_bytes()
    config.write_bytes(bad_data)
    with pytest.raises(ValueError, match=r"config\.yml"):
        run(project)
    assert index_path(project).read_bytes() == snapshot
    _check_index(project, _OLD)
    config.write_text(_WORK, encoding="utf-8")
    incremental_reindex(project)
    _check_index(project, _NEW)


def test_switching_to_an_empty_reference_directory_leaves_only_plans(project: Path) -> None:
    reindex(project)
    (project / _CONFIG).write_text(f"docs_dir: manual\n{_WORK}", encoding="utf-8")
    assert not incremental_reindex(project).nothing_changed
    assert {row[0] for row in _check_index(project, _NEW)} == {_NEW}
    assert incremental_reindex(project).nothing_changed
    (project / _CONFIG).unlink()
    assert not incremental_reindex(project).nothing_changed
    assert {row[0] for row in _check_index(project, _OLD)} == {"DOC.md", _OLD}


def test_edits_and_deletions_are_still_visible_in_a_planning_only_project(project: Path) -> None:
    (project / _CONFIG).write_text(f"docs_dir: manual\n{_WORK}", encoding="utf-8")
    reindex(project)
    (project / _NEW).write_text("# Teashop\n\nRevised inventory.\n", encoding="utf-8")
    assert not incremental_reindex(project).nothing_changed
    with readonly_connection(index_path(project)) as conn:
        assert search_fts5(conn, "revised", kind="to_be")[0]["ref_id"] == _NEW
    (project / _NEW).unlink()
    assert not incremental_reindex(project).nothing_changed
    assert _check_index(project, None) == []
    assert incremental_reindex(project).nothing_changed


@pytest.mark.parametrize("edit", ["add", "modify", "delete"])
def test_planning_content_changes_with_unchanged_code(project: Path, edit: str) -> None:
    (project / "src/tea.py").write_text("def brew(): pass\n", encoding="utf-8")
    (project / _FLOW).write_text(_WORK, encoding="utf-8")
    plan = project / _NEW
    if edit == "add":
        plan.unlink()
    reindex(project)
    assert incremental_reindex(project).nothing_changed
    if edit == "delete":
        plan.unlink()
    else:
        plan.write_text("# Tea\n\nRevised inventory.\n", encoding="utf-8")
    assert not incremental_reindex(project).nothing_changed
    expected = None if edit == "delete" else _NEW
    indexed = _check_index(project, expected)
    assert incremental_reindex(project).nothing_changed
    reindex(project)
    assert _check_index(project, expected) == indexed


def test_declarations_and_refusals_survive_a_missing_directory(project: Path) -> None:
    (project / "docs/DOC.md").unlink()
    (project / "docs").rmdir()
    (project / ".beadloom/_graph/tea.yml").write_text(
        "nodes:\n  - {ref_id: tea, kind: service, docs: [docs/guide.md, ../outside.md]}\n",
        encoding="utf-8",
    )
    for run in (reindex, incremental_reindex, incremental_reindex, reindex):
        run(project)
        with readonly_connection(index_path(project)) as conn:
            declared = conn.execute("SELECT declared_path,doc_path,ref_id FROM declared_docs")
            refused = conn.execute("SELECT ref_id,entry,docs_dir FROM refused_docs")
            assert [tuple(row) for row in declared] == [("docs/guide.md", "guide.md", "tea")]
            assert [tuple(row) for row in refused] == [("tea", "../outside.md", "docs")]
        (project / _FLOW).write_text(_WORK, encoding="utf-8")


@pytest.mark.parametrize("full", [True, False])
@pytest.mark.parametrize("directory", [r'"PRIVATE\0"', r'"PRIVATE\uD800"'])
def test_an_unusable_directory_does_not_replace_the_index(
    project: Path, full: bool, directory: str
) -> None:
    reindex(project)
    snapshot = index_path(project).read_bytes()
    (project / _CONFIG).write_text(f"docs_dir: {directory}", encoding="utf-8")
    run = reindex if full else incremental_reindex
    with pytest.raises(ValueError, match="docs_dir") as error:
        run(project)
    assert "PRIVATE" not in str(error.value)
    assert index_path(project).read_bytes() == snapshot


@pytest.mark.parametrize("change", ["none", "delete_manual", "delete_code", "rebind"])
def test_hidden_baseline_only_follows_the_surviving_pair(project: Path, change: str) -> None:
    from beadloom.doc_sync.engine import mark_synced

    _linked_manual(project)
    reindex(project)
    code = "src/tea.py"
    query = (
        "SELECT baseline_source, code_hash_at_sync, doc_hash_at_sync, doc_hash_at_last_edit, "
        "symbols_hash, file_symbols_hash, file_symbols FROM sync_state WHERE doc_path=?"
    )
    with closing(open_db(index_path(project))) as conn:
        mark_synced(conn, _NEW, code, project)
        original = tuple(conn.execute(query, (_NEW,)).fetchone())
        assert original[0] == "attested"
    (project / _FLOW).write_text(_WORK, encoding="utf-8")
    reindex(project)
    with readonly_connection(index_path(project)) as conn:
        assert conn.execute(query, (_NEW,)).fetchone() is None
    assert incremental_reindex(project).nothing_changed
    if change in {"delete_manual", "delete_code"}:
        path = project / (code if change == "delete_code" else f"docs/{_NEW}")
        contents = path.read_bytes()
        path.unlink()
        incremental_reindex(project)
        path.write_bytes(contents)
    elif change == "rebind":
        graph = project / ".beadloom/_graph/tea.yml"
        text = graph.read_text(encoding="utf-8").replace("ref_id: tea", "ref_id: coffee")
        graph.write_text(text, encoding="utf-8")
    (project / _FLOW).unlink()
    incremental_reindex(project)
    with readonly_connection(index_path(project)) as conn:
        restored = tuple(conn.execute(query, (_NEW,)).fetchone())
        if change == "none":
            assert restored == original
        else:
            assert restored[0] == "index_build"


@pytest.mark.parametrize("full_retry", [False, True])
def test_full_build_commits_the_directory_with_the_pairs_before_search(
    project: Path, monkeypatch: pytest.MonkeyPatch, full_retry: bool
) -> None:
    from beadloom.doc_sync.engine import mark_synced

    _linked_manual(project)
    reindex(project)
    with closing(open_db(index_path(project))) as conn:
        for doc in (_NEW, "z-guide.md"):
            mark_synced(conn, doc, "src/tea.py", project)
    (project / _FLOW).write_text(_WORK, encoding="utf-8")

    def interrupt(*args: object) -> None:
        raise RuntimeError("interrupted")

    with monkeypatch.context() as patch:
        patch.setattr("beadloom.doc_sync.engine.build_reference_state", interrupt)
        with pytest.raises(RuntimeError, match="interrupted"):
            reindex(project)

    # A separate connection sees the committed pairs before any search work.
    query = "SELECT doc_path FROM sync_state WHERE baseline_source='attested'"
    with readonly_connection(index_path(project)) as conn:
        assert [row[0] for row in conn.execute(query)] == ["z-guide.md"]
        assert get_meta(conn, "displaced_sync_pairs")
        assert get_meta(conn, "docs_dir") == "docs"
        assert get_meta(conn, "last_reindex_at") is None
        assert get_meta(conn, "to_be_selection") is None

    retry = reindex if full_retry else incremental_reindex
    assert not retry(project).nothing_changed
    with readonly_connection(index_path(project)) as conn:
        hits = search_fts5(conn, "inventory", kind="to_be")
        assert [hit["ref_id"] for hit in hits] == [_NEW]
        assert [row[0] for row in conn.execute(query)] == ["z-guide.md"]
    (project / _FLOW).unlink()
    incremental_reindex(project)
    with readonly_connection(index_path(project)) as conn:
        assert sorted(row[0] for row in conn.execute(query)) == [_NEW, "z-guide.md"]
    assert incremental_reindex(project).nothing_changed


def test_unknown_previous_docs_directory_cannot_certify_a_pair(project: Path) -> None:
    from beadloom.doc_sync.engine import mark_synced

    _linked_manual(project)
    reindex(project)
    with closing(open_db(index_path(project))) as conn, conn:
        mark_synced(conn, _NEW, "src/tea.py", project)
        conn.execute("DELETE FROM meta WHERE key='docs_dir'")
    assert not incremental_reindex(project).nothing_changed
    with readonly_connection(index_path(project)) as conn:
        provenance = conn.execute(
            "SELECT baseline_source FROM sync_state WHERE doc_path=?", (_NEW,)
        )
        assert provenance.fetchone()[0] == "index_build"
    assert incremental_reindex(project).nothing_changed


@pytest.mark.parametrize("changed", ["src/tea.py", f"docs/{_NEW}"])
def test_interrupted_incremental_displacement_keeps_the_attestation(
    project: Path, changed: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    from beadloom.doc_sync.engine import mark_synced

    _linked_manual(project)
    reindex(project)
    query = (
        "SELECT baseline_source, code_hash_at_sync, symbols_hash FROM sync_state WHERE doc_path=?"
    )
    with closing(open_db(index_path(project))) as conn:
        mark_synced(conn, _NEW, "src/tea.py", project)
        original = tuple(conn.execute(query, (_NEW,)).fetchone())
        assert original[0] == "attested"
    (project / _FLOW).write_text(_WORK, encoding="utf-8")
    (project / changed).write_text(
        "def serve(): pass\n" if changed.startswith("src/") else "# Revised manual\n",
        encoding="utf-8",
    )

    def interrupt(*args: object, **kwargs: object) -> None:
        raise RuntimeError("interrupted after file commit")

    with monkeypatch.context() as patch:
        patch.setattr("beadloom.application.reindex.incremental._refresh_imports", interrupt)
        with pytest.raises(RuntimeError, match="interrupted after file commit"):
            incremental_reindex(project)

    with readonly_connection(index_path(project)) as conn:
        assert get_meta(conn, "to_be_selection") is None
        if changed.startswith("src/"):
            assert conn.execute("SELECT symbol_name FROM code_symbols").fetchone()[0] == "serve"
    assert not incremental_reindex(project).nothing_changed
    with readonly_connection(index_path(project)) as conn:
        assert conn.execute(query, (_NEW,)).fetchone() is None
    (project / _FLOW).unlink()
    incremental_reindex(project)
    with readonly_connection(index_path(project)) as conn:
        assert tuple(conn.execute(query, (_NEW,)).fetchone()) == original


def test_reverted_manual_is_recovered_after_a_partial_commit(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manual = project / "docs/DOC.md"
    manual.write_text("# Manual\n\nDurabletea.\n", encoding="utf-8")
    reindex(project)
    baseline = _check_index(project, _OLD)
    manual.write_text("# Manual\n\nCancelledtea.\n", encoding="utf-8")

    def interrupt(*args: object, **kwargs: object) -> None:
        raise RuntimeError("interrupted")

    with monkeypatch.context() as patch:
        patch.setattr("beadloom.application.reindex.incremental._refresh_imports", interrupt)
        with pytest.raises(RuntimeError, match="interrupted"):
            incremental_reindex(project)
    manual.write_text("# Manual\n\nDurabletea.\n", encoding="utf-8")
    assert not incremental_reindex(project).nothing_changed
    assert incremental_reindex(project).nothing_changed
    with readonly_connection(index_path(project)) as conn:
        assert not search_fts5(conn, "cancelledtea")
        assert search_fts5(conn, "durabletea")
    assert _check_index(project, _OLD) == baseline
