# beadloom:feature=reindex
"""Exercise planning edits and configuration changes through the public CLI."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    import pytest

scenarios("../../../application/reindex/a_planning_root_change_refreshes_search.feature")

_OLD = ".claude/development/docs/features/LEG-1/CONTEXT.md"
_NEW = "sprint/work/NEW-1/CONTEXT.md"
_PLAN = "sprint/work/TEA-1/notes.md"


def _cli(root: Path, *args: str) -> str:
    result = CliRunner().invoke(main, [*args, "--project", str(root)])
    assert result.exit_code == 0, result.output
    return result.stdout


def _plans(root: Path) -> list[str]:
    hits = json.loads(_cli(root, "search", "teashop", "--json", "--kind", "to_be"))
    return [hit["ref_id"] for hit in hits]


@given(parsers.parse('a project with code and the planning pattern "{pattern}"'))
def _pattern(tmp_path: Path, pattern: str) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src/app.py").write_text("def brew(): pass\n", encoding="utf-8")
    (tmp_path / ".beadloom").mkdir()
    (tmp_path / ".beadloom/config.yml").write_text(
        f'doc_roots: {{to_be: {{roots: ["{pattern}"]}}}}\n', encoding="utf-8"
    )
    _cli(tmp_path, "reindex", "--full")
    assert _plans(tmp_path) == []


@when("I add a matching plan without editing the code and run reindex")
def _add_plan(tmp_path: Path) -> None:
    plan = tmp_path / "outline/A1/notes.md"
    plan.parent.mkdir(parents=True)
    plan.write_text("# Goal\n\nOpen a teashop.\n", encoding="utf-8")
    _cli(tmp_path, "reindex")


@then("search finds it on the first refresh, a repeat and a full build")
def _listed(tmp_path: Path) -> None:
    assert _plans(tmp_path) == ["outline/A1/notes.md"]
    for mode in ((), ("--full",), ()):
        output = _cli(tmp_path, "reindex", *mode)
        if not mode:
            assert output.startswith("No changes detected.")
        assert _plans(tmp_path) == ["outline/A1/notes.md"]


@given("a searchable plan and a second plan in a different tree")
def _indexed(tmp_path: Path) -> None:
    for name in ("docs/DOC.md", _OLD, _NEW):
        path = tmp_path / name
        path.parent.mkdir(parents=True)
        path.write_text("# Goal\n\nOpen a teashop.\n", encoding="utf-8")
    _cli(tmp_path, "reindex", "--full")
    assert _plans(tmp_path) == [_OLD]


@given("a configured plan with an unchanged source file")
def _with_source(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src/app.py").write_text("def brew(): pass\n", encoding="utf-8")
    (tmp_path / ".beadloom").mkdir()
    (tmp_path / ".beadloom/flow.yml").write_text(
        "work: {version: 1, project_id: tea, root: sprint/work}\n", encoding="utf-8"
    )
    (tmp_path / _PLAN).parent.mkdir(parents=True)
    (tmp_path / _PLAN).write_text("# Tea\n\nOpen a teashop.\n", encoding="utf-8")
    _cli(tmp_path, "reindex", "--full")
    assert _plans(tmp_path) == [_PLAN]


@when("I edit only the plan and refresh the index")
def _edit_plan(tmp_path: Path) -> None:
    (tmp_path / _PLAN).write_text("# Tea\n\nOpen a tearoom.\n", encoding="utf-8")
    _cli(tmp_path, "reindex")


@then("search returns the revised plan and forgets its previous wording")
def _new_text(tmp_path: Path) -> None:
    assert _plans(tmp_path) == []
    current = _cli(tmp_path, "search", "tearoom", "--json", "--kind", "to_be")
    assert [row["ref_id"] for row in json.loads(current)] == [_PLAN]
    _cli(tmp_path, "reindex", "--full")
    assert _cli(tmp_path, "search", "tearoom", "--json", "--kind", "to_be") == current


@given("a plan and a linked manual sharing one index key")
def _shared_key(tmp_path: Path) -> None:
    _with_source(tmp_path)
    guide = tmp_path / "docs" / _PLAN
    guide.parent.mkdir(parents=True)
    # A work-only binding keeps the service template's required sections.
    guide.write_text(
        "# Reference\n\n## Source\n\nKettles in `app.py` use `brew`.\n\n"
        "## Dependencies\n\nNone.\n",
        encoding="utf-8",
    )
    graph = tmp_path / ".beadloom/_graph/tea.yml"
    graph.parent.mkdir(exist_ok=True)
    graph.write_text(
        "nodes:\n  - ref_id: tea\n    kind: service\n    source: src/\n"
        f"    docs: [docs/{_PLAN}]\n",
        encoding="utf-8",
    )
    _cli(tmp_path, "reindex", "--full")
    assert _plans(tmp_path) == [_PLAN]
    assert json.loads(_cli(tmp_path, "search", "kettles", "--json")) == []


@when("I delete the plan and edit the source without changing the binding")
def _remove_plan(tmp_path: Path) -> None:
    (tmp_path / _PLAN).unlink()
    (tmp_path / "src/app.py").write_text("def brew(): return 2\n", encoding="utf-8")
    _cli(tmp_path, "reindex")


@when("the selected plan disappears before the index reads its text")
def _disappearing_plan(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    plan = tmp_path / _PLAN
    read_text = type(plan).read_text

    def remove_before_read(
        path: Path, encoding: str, errors: str | None = None, newline: str | None = None
    ) -> str:
        assert encoding, f"Expected an explicit encoding when reading {path}"
        if path == plan and path.exists():
            plan.unlink()
        # Path.read_text gained the newline parameter in Python 3.13.
        options = {} if newline is None else {"newline": newline}
        return read_text(path, encoding=encoding, errors=errors, **options)

    (tmp_path / "src/app.py").write_text("def brew(): return 2\n", encoding="utf-8")
    with monkeypatch.context() as patch:
        patch.setattr(type(plan), "read_text", remove_before_read)
        _cli(tmp_path, "reindex")
    assert not plan.exists()


@when(parsers.parse("the listing omits that readable plan {change}"))
def _omit_plan(tmp_path: Path, change: str, monkeypatch: pytest.MonkeyPatch) -> None:
    # Model a directory with search permission but no listing permission,
    # including on platforms where chmod cannot reproduce that distinction.
    plan = tmp_path / _PLAN
    glob = type(tmp_path).glob

    def listing(root: Path, pattern: str, **options: bool | None) -> Iterator[Path]:
        yield from (path for path in glob(root, pattern, **options) if path != plan)

    monkeypatch.setattr(type(tmp_path), "glob", listing)
    assert "teashop" in plan.read_text(encoding="utf-8")
    if change == "with a source edit":
        (tmp_path / "src/app.py").write_text("def brew(): return 2\n", encoding="utf-8")
    _cli(tmp_path, "reindex")


@then("search and documentation sync recover the manual as in a full build")
def _manual_restored(tmp_path: Path) -> None:
    assert _plans(tmp_path) == []
    hits = json.loads(_cli(tmp_path, "search", "kettles", "--kind", "service", "--json"))
    assert [row["ref_id"] for row in hits] == ["tea"]
    pairs = json.loads(_cli(tmp_path, "sync-check", "--json"))["pairs"]
    assert [(r["doc_path"], r["code_path"]) for r in pairs] == [(_PLAN, "src/app.py")]
    assert _cli(tmp_path, "reindex").startswith("No changes detected.")
    _cli(tmp_path, "reindex", "--full")
    assert json.loads(_cli(tmp_path, "search", "kettles", "--kind", "service", "--json")) == hits
    assert json.loads(_cli(tmp_path, "sync-check", "--json"))["pairs"] == pairs
    assert _cli(tmp_path, "reindex").startswith("No changes detected.")


@when("I bind the project to the second tree and run reindex")
def _bind(tmp_path: Path) -> None:
    (tmp_path / ".beadloom/flow.yml").write_text(
        "work: {version: 1, project_id: tea, root: sprint/work}\n", encoding="utf-8"
    )
    _cli(tmp_path, "reindex")


@when("I write invalid flow YAML and run reindex")
def _break_binding(tmp_path: Path) -> None:
    (tmp_path / ".beadloom/flow.yml").write_text("work: [\n", encoding="utf-8")
    _cli(tmp_path, "reindex")


@then("planning search finds only the second plan")
def _new_tree(tmp_path: Path) -> None:
    assert _plans(tmp_path) == [_NEW]


@then("planning search finds neither plan")
def _no_tree(tmp_path: Path) -> None:
    assert _plans(tmp_path) == []


@given("a configuration selecting the second plan and a custom reference directory")
def _custom(tmp_path: Path) -> None:
    (tmp_path / "manual").mkdir()
    (tmp_path / "manual/DOC.md").write_text("# Catalogue\n\nCustom catalogue.\n", encoding="utf-8")
    (tmp_path / ".beadloom/config.yml").write_text(
        "docs_dir: manual\nwork: {version: 1, project_id: tea, root: sprint/work}\n",
        encoding="utf-8",
    )
    _cli(tmp_path, "reindex", "--full")
    assert _plans(tmp_path) == [_NEW]


@when("I remove the configuration and run reindex")
def _remove_config(tmp_path: Path) -> None:
    (tmp_path / ".beadloom/config.yml").unlink()
    _cli(tmp_path, "reindex")


@then("search finds the original plan and the default reference")
def _defaults(tmp_path: Path) -> None:
    assert _plans(tmp_path) == [_OLD]
    hits = json.loads(_cli(tmp_path, "search", "teashop", "--json", "--kind", "as_is"))
    assert [row["ref_id"] for row in hits] == ["DOC.md"]
    assert json.loads(_cli(tmp_path, "search", "catalogue", "--json")) == []


@when("I break the project configuration")
def _break_config(tmp_path: Path) -> None:
    (tmp_path / ".beadloom/config.yml").write_text("private_value: [", encoding="utf-8")


@then("both reindex modes report the failure and preserve the previous search results")
def _keeps_previous(tmp_path: Path) -> None:
    for mode in ([], ["--full"]):
        result = CliRunner().invoke(main, ["reindex", *mode, "--project", str(tmp_path)])
        assert result.exit_code == 1
        assert "config.yml" in result.stderr and "unchanged" in result.stderr
        assert not result.stdout
        assert "private_value" not in result.stderr
        assert _plans(tmp_path) == [_OLD]


@then("repairing the configuration restores ordinary indexing")
def _retry(tmp_path: Path) -> None:
    (tmp_path / ".beadloom/config.yml").write_text(
        "work: {version: 1, project_id: tea, root: sprint/work}\n", encoding="utf-8"
    )
    _cli(tmp_path, "reindex")
    assert _plans(tmp_path) == [_NEW]


@when("I run reindex with the default directory specified explicitly")
def _override_reference(tmp_path: Path) -> None:
    _cli(tmp_path, "reindex", "--docs-dir", str(tmp_path / "docs"))


@then("search finds the default reference and keeps the selected plan")
def _separate_sources(tmp_path: Path) -> None:
    assert _plans(tmp_path) == [_NEW]
    hits = json.loads(_cli(tmp_path, "search", "teashop", "--json", "--kind", "as_is"))
    assert [row["ref_id"] for row in hits] == ["DOC.md"]
    assert _cli(tmp_path, "reindex", "--docs-dir", str(tmp_path / "docs")).startswith(
        "No changes detected."
    )


@given("a project configured to read a manual in a sibling directory")
def _shared_manual(tmp_path: Path) -> None:
    project = tmp_path / "project"
    (project / ".beadloom").mkdir(parents=True)
    (project / "docs").mkdir()
    (project / "docs/local.md").write_text("# Local\n\nTeahouse.\n", encoding="utf-8")
    (tmp_path / "manual").mkdir()
    (tmp_path / "manual/intro.md").write_text("# Shared\n\nTeahouse.\n", encoding="utf-8")
    (project / ".beadloom/config.yml").write_text("docs_dir: ../manual\n", encoding="utf-8")


def _manual(root: Path) -> list[str]:
    hits = json.loads(_cli(root, "search", "teahouse", "--json", "--kind", "as_is"))
    return [hit["ref_id"] for hit in hits]


@when("I build the full index and temporarily select the local documentation")
def _override_manual(tmp_path: Path) -> None:
    shared = tmp_path / "project"
    _cli(shared, "reindex", "--full")
    assert _manual(shared) == ["intro.md"]
    _cli(shared, "reindex", "--docs-dir", str(shared / "docs"))
    assert _manual(shared) == ["local.md"]


@then("an ordinary reindex finds the shared manual again")
def _shared_again(tmp_path: Path) -> None:
    shared = tmp_path / "project"
    _cli(shared, "reindex")
    assert _manual(shared) == ["intro.md"]
    assert _cli(shared, "reindex").startswith("No changes detected.")


@given("a declared guide in a missing docs directory")
def _missing_guide(tmp_path: Path) -> None:
    (tmp_path / "docs/DOC.md").unlink()
    (tmp_path / "docs").rmdir()
    graph = tmp_path / ".beadloom/_graph"
    graph.mkdir()
    (graph / "tea.yml").write_text(
        "nodes:\n  - {ref_id: tea, kind: service, docs: [docs/guide.md]}\n", encoding="utf-8"
    )
    _cli(tmp_path, "reindex", "--full")


@then("sync-check reports the missing guide after refresh, repeat and full rebuild")
def _still_missing(tmp_path: Path) -> None:
    for mode in ((), ("--full",), ()):
        _cli(tmp_path, "reindex", *mode)
        assert _plans(tmp_path) == [_NEW]
        result = CliRunner().invoke(main, ["sync-check", "--project", str(tmp_path)])
        assert result.exit_code == 2, result.output
        assert "[missing] tea: docs/guide.md" in result.stdout


@given("only the manual in the original directory was attested", target_fixture="plan_text")
def _attest_original(tmp_path: Path) -> str:
    from contextlib import closing

    from beadloom.doc_sync.engine import mark_synced
    from beadloom.infrastructure.db import open_db

    plan = tmp_path / _PLAN
    text = plan.read_text(encoding="utf-8")
    plan.unlink()
    _cli(tmp_path, "reindex")
    with closing(open_db(tmp_path / ".beadloom/beadloom.db")) as conn:
        mark_synced(conn, _PLAN, "src/app.py", tmp_path)
        assert conn.execute("SELECT baseline_source FROM sync_state").fetchone()[0] == "attested"
    return text


@given("the manual was attested before the plan took precedence")
def _attest_manual(tmp_path: Path) -> None:
    text = _attest_original(tmp_path)
    (tmp_path / _PLAN).write_text(text, encoding="utf-8")
    _cli(tmp_path, "reindex")
    assert _plans(tmp_path) == [_PLAN]


@when("I change the code while the manual is hidden and remove the plan")
def _change_hidden(tmp_path: Path) -> None:
    (tmp_path / "src/app.py").write_text("def brew(cups): return cups\n", encoding="utf-8")
    _cli(tmp_path, "reindex")
    _cli(tmp_path, "reindex", "--full")
    assert _plans(tmp_path) == [_PLAN]
    (tmp_path / _PLAN).unlink()
    _cli(tmp_path, "reindex")


@then("the restored manual is stale against its attested baseline")
def _still_stale(tmp_path: Path) -> None:
    from contextlib import closing

    from beadloom.doc_sync.engine import check_sync
    from beadloom.infrastructure.db import open_db

    with closing(open_db(tmp_path / ".beadloom/beadloom.db")) as conn:
        pair = conn.execute("SELECT * FROM sync_state WHERE doc_path=?", (_PLAN,)).fetchone()
        assert pair["baseline_source"] == "attested"
        assert any(
            row["doc_path"] == _PLAN and row["status"] == "stale"
            for row in check_sync(conn, tmp_path)
        )


def _path_cli(root: Path, directory: str, *args: str) -> str:
    """Keep the caller's locale. Only a filesystem that can name the path can walk it."""
    import subprocess
    import sys

    from tests.support.filesystem_names import filesystem_can_name

    if filesystem_can_name(directory):
        return _cli(root, *args)
    # The fixture writes the original UTF-8 bytes even on ASCII/Latin-1 hosts.
    # Run the actual filesystem operations in a process that can address those
    # bytes. The parent still reads and compares both bindings in its own locale.
    return subprocess.run(  # noqa: S603 - fixed CLI entry point and scenario options
        [
            sys.executable,
            "-X",
            "utf8",
            "-c",
            "from beadloom.services.cli import main; main()",
            *args,
            "--project",
            str(root),
        ],
        capture_output=True,
        encoding="utf-8",
        check=True,
        timeout=60,
    ).stdout


@when(parsers.parse('I move the plan and its binding to "{directory}"'))
def _move_plan(tmp_path: Path, directory: str) -> None:
    from tests.support.filesystem_names import as_the_process_receives

    target = tmp_path / as_the_process_receives(directory)
    target.parent.mkdir()
    (tmp_path / "sprint/work").rename(target)
    (tmp_path / ".beadloom/flow.yml").write_text(
        f'work: {{version: 1, project_id: tea, root: "{directory}"}}\n', encoding="utf-8"
    )
    _path_cli(tmp_path, directory, "reindex")


@then(parsers.parse('the plan is searchable at "{directory}" and ACTIVE uses the same folder'))
def _same_path(tmp_path: Path, directory: str) -> None:
    from beadloom.application.work.policy import read_policy
    from beadloom.infrastructure.doc_roots import work_features

    hits = json.loads(
        _path_cli(tmp_path, directory, "search", "teashop", "--json", "--kind", "to_be")
    )
    assert [hit["ref_id"] for hit in hits] == [directory + "/TEA-1/notes.md"]
    assert work_features(tmp_path) == read_policy(tmp_path).root == directory


@when(parsers.parse("a {mode} refresh changes the directory and selects the plan together"))
def _replace_manual(tmp_path: Path, plan_text: str, mode: str) -> None:
    manual = tmp_path / "manual" / _PLAN
    manual.parent.mkdir(parents=True)
    manual.write_text("# A replacement manual\n\nSee app.py for new steps.\n", encoding="utf-8")
    graph = tmp_path / ".beadloom/_graph/tea.yml"
    text = graph.read_text(encoding="utf-8").replace("docs/", "manual/")
    graph.write_text(text, encoding="utf-8")
    (tmp_path / ".beadloom/config.yml").write_text("docs_dir: manual\n", encoding="utf-8")
    (tmp_path / _PLAN).write_text(plan_text, encoding="utf-8")
    _cli(tmp_path, "reindex", *(["--full"] if mode == "full" else []))
    assert _plans(tmp_path) == [_PLAN]
    # Change the file hash but leave its public symbols intact.
    (tmp_path / "src/app.py").write_text("def brew(): pass\n# revised\n", encoding="utf-8")
    (tmp_path / _PLAN).unlink()
    _cli(tmp_path, "reindex", *(["--full"] if mode == "full" else []))


@then("removing the plan after a code edit leaves the replacement manual unverified")
def _replacement_unverified(tmp_path: Path) -> None:
    from contextlib import closing

    from beadloom.doc_sync.engine import check_sync
    from beadloom.infrastructure.db import open_db

    with closing(open_db(tmp_path / ".beadloom/beadloom.db")) as conn:
        pair = conn.execute("SELECT * FROM sync_state WHERE doc_path=?", (_PLAN,)).fetchone()
        verdict = next(row for row in check_sync(conn, tmp_path) if row["doc_path"] == _PLAN)
        assert (pair["baseline_source"], verdict["status"]) == ("index_build", "unverified")


@when(parsers.parse("full indexing fails during search with the manual {visibility}"))
def _interrupt_search(
    tmp_path: Path, plan_text: str, visibility: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    if visibility == "hidden by a plan":
        (tmp_path / _PLAN).write_text(plan_text, encoding="utf-8")

    def interrupt(*args: object) -> None:
        raise RuntimeError("interrupted search build")

    with monkeypatch.context() as patch:
        patch.setattr("beadloom.context_oracle.search.populate_search_index", interrupt)
        result = CliRunner().invoke(main, ["reindex", "--full", "--project", str(tmp_path)])
        assert result.exit_code == 1 and str(result.exception) == "interrupted search build"


@when("I retry indexing after a code edit with the manual visible")
def _retry_for_manual(tmp_path: Path) -> None:
    (tmp_path / _PLAN).unlink(missing_ok=True)
    (tmp_path / "src/app.py").write_text("def brew(cups): return cups\n", encoding="utf-8")
    _cli(tmp_path, "reindex")
    assert _plans(tmp_path) == []
    hits = json.loads(_cli(tmp_path, "search", "kettles", "--kind", "service", "--json"))
    assert [row["ref_id"] for row in hits] == ["tea"]
