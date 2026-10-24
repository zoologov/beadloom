"""``sync-update`` attests only what an attestation can bring current, and names the rest.

BDL-083 S4, BDL-UX #395 and #399, ``beadloom-pnpr``, the owner's rule of 2026-10-24. The modes
that attest judged a ref by ``stale`` alone. Measured on f990f5f3 over
:mod:`tests.support.every_verdict_project`, one fresh build per run:

- the interactive run printed 'All docs for <ref> are up to date.' over the missing, unverified,
  exempt, incomplete and doc_changed nodes;
- ``--yes``, ``--pair``, ``--code`` and ``--all-pairs`` over the missing node crashed with
  ``sqlite3.IntegrityError: NOT NULL constraint failed: sync_state.code_hash_at_sync``, exit
  code 1 and nothing on stdout (``beadloom-y1ew``);
- ``--pair`` and ``--code`` wrote an attested baseline for the doc_changed, exempt, incomplete
  and ok pairs, turning the doc_changed pair ok without the reindex that records it;
- ``--all --yes`` reached only the stale node and closed 'Re-checked after attesting: no pair
  is still stale.' with the missing pair left.

Every mode now reads the ref through the one reader with the section requirements, prints its
rows through ``sync-check``'s formatter, attests the stale and unverified pairs only, names
every other row with what clears it, and closes with a line that counts by verdict.
"""

from __future__ import annotations

import json
import re
import sqlite3
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from click.testing import CliRunner

from beadloom.application.reindex import reindex
from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

#: The verdicts an attestation can bring current; every other one is named and left.
ATTESTABLE = ("stale", "unverified")

#: The words a line of one ref's rows states the project's reach under (BDL-UX #410).
PROJECT_REACH = "untracked check read across the project: "

#: The arguments each mode adds after ``sync-update <ref>``; interactive adds none.
MODES = {
    "interactive": lambda ref_id: [],
    "--yes": lambda ref_id: ["--yes"],
    "--pair": lambda ref_id: ["--yes", "--pair", project.doc_path(ref_id)],
    "--code": lambda ref_id: ["--yes", "--code", project.code_path(ref_id)],
    "--all-pairs": lambda ref_id: ["--yes", "--all-pairs"],
}

#: The editor the interactive mode opens: it changes nothing and exits 0.
EDITOR = {"EDITOR": "true", "VISUAL": "true"}

#: What the named line says clears each verdict an attestation cannot bring current.
REMEDIES = {
    "missing": "`beadloom reindex`",
    "exempt": "exempt from freshness",
    "doc_changed": "`beadloom reindex`",
    "incomplete": "add the section(s) Features",
}


def _cli(root: Path, *args: str, answers: str | None = None) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)], input=answers, env=EDITOR)


def _update(root: Path, mode: str, ref_id: str) -> Any:
    return _cli(root, "sync-update", ref_id, *MODES[mode](ref_id), answers="y\n" * 4)


def _rows(output: str) -> list[str]:
    return [line for line in output.splitlines() if line.startswith("  [")]


def _sync_check_rows_of(root: Path, ref_id: str) -> list[str]:
    return [row for row in _rows(_cli(root, "sync-check").output) if f"] {ref_id}: " in row]


def _verdicts(root: Path, ref_id: str | None = None) -> list[str]:
    data = json.loads(_cli(root, "sync-check", "--json").stdout)
    return [
        str(pair["status"]) for pair in data["pairs"] if ref_id is None or pair["ref_id"] == ref_id
    ]


def _closing_line(output: str) -> str:
    lines = [line for line in output.splitlines() if line.startswith("Sync update of ")]
    assert len(lines) == 1, output
    return lines[0]


def _project_reach(root: Path) -> str:
    """The reach ``sync-check``'s whole-project line states, without its clause's words."""
    output = _cli(root, "sync-check").output
    lines = [ln for ln in output.splitlines() if ln.startswith("Sync check: ")]
    assert len(lines) == 1, output
    return lines[0].split("; untracked check read: ", 1)[1].split("; ", 1)[0]


def _counts_after(line: str) -> dict[str, int]:
    clause = line.split("after the run: ", 1)[1].split(" row(s): ", 1)[1].split(";", 1)[0]
    return {verdict: int(count) for count, verdict in re.findall(r"(\d+) (\w+)", clause)}


def _sync_state_row(root: Path, ref_id: str) -> dict[str, Any]:
    conn = sqlite3.connect(root / ".beadloom" / "beadloom.db")
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute(
            "SELECT code_hash_at_sync, doc_hash_at_sync, synced_at, baseline_source "
            "FROM sync_state WHERE ref_id = ?",
            (ref_id,),
        ).fetchone()
    finally:
        conn.close()
    return dict(row)


@pytest.fixture()
def root(tmp_path: Path) -> Path:
    """A fresh project per test: every mode here but ``--check`` writes."""
    return project.build(tmp_path / "proj")


@pytest.mark.parametrize("verdict", sorted(project.REFS))
@pytest.mark.parametrize("mode", sorted(MODES))
class TestEveryModeOverEveryVerdict:
    """The rule, mode by mode and verdict by verdict."""

    def test_the_run_exits_0_and_raises_nothing(self, root: Path, mode: str, verdict: str) -> None:
        result = _update(root, mode, project.REFS[verdict])

        assert result.exception is None or isinstance(result.exception, SystemExit), repr(
            result.exception
        )
        assert result.exit_code == 0, result.output

    def test_the_rows_are_the_rows_sync_check_printed(
        self, root: Path, mode: str, verdict: str
    ) -> None:
        ref_id = project.REFS[verdict]
        before = _sync_check_rows_of(root, ref_id)

        rows = _rows(_update(root, mode, ref_id).output)

        assert before, "the node was expected to have rows"
        assert rows[: len(before)] == before, rows

    def test_only_a_stale_or_unverified_pair_moves(
        self, root: Path, mode: str, verdict: str
    ) -> None:
        ref_id = project.REFS[verdict]
        before = _verdicts(root, ref_id)

        _update(root, mode, ref_id)

        after = _verdicts(root, ref_id)
        assert after == (["ok"] if verdict in ATTESTABLE else before), (before, after)

    def test_the_closing_line_counts_the_rows_after_the_run(
        self, root: Path, mode: str, verdict: str
    ) -> None:
        ref_id = project.REFS[verdict]

        line = _closing_line(_update(root, mode, ref_id).output)

        after = _verdicts(root, ref_id)
        counts = _counts_after(line)
        assert sum(counts.values()) == len(after), line
        assert {status: counts[status] for status in after} == {
            status: after.count(status) for status in after
        }, line
        attested = 1 if verdict in ATTESTABLE else 0
        assert line.startswith(f"Sync update of {ref_id}: {attested} pair(s) attested"), line
        assert "measured by beadloom" in line, line

    def test_the_closing_line_names_the_reach_as_the_projects(
        self, root: Path, mode: str, verdict: str
    ) -> None:
        """BDL-UX #410: the line counts one ref's rows; the reach it states is the project's."""
        reach = _project_reach(root)

        line = _closing_line(_update(root, mode, project.REFS[verdict]).output)

        assert f"; {PROJECT_REACH}{reach}; " in line, line
        assert "; untracked check read: " not in line, line


@pytest.mark.parametrize("verdict", sorted(REMEDIES))
@pytest.mark.parametrize("mode", sorted(MODES))
def test_a_row_left_is_named_with_what_clears_it(root: Path, mode: str, verdict: str) -> None:
    ref_id = project.REFS[verdict]

    output = _update(root, mode, ref_id).output

    named = [ln for ln in output.splitlines() if ln.startswith(f"  {ref_id}: ") and " — " in ln]
    assert any(REMEDIES[verdict] in line for line in named), output


@pytest.mark.parametrize("mode", ["--yes", "--pair", "--code", "--all-pairs", "interactive"])
def test_no_baseline_is_written_for_a_missing_pair(root: Path, mode: str) -> None:
    """``beadloom-y1ew``: the row that failed NOT NULL is not written at all."""
    before = _sync_state_row(root, project.MISSING)

    result = _update(root, mode, project.MISSING)

    assert result.exit_code == 0, result.output
    assert _sync_state_row(root, project.MISSING) == before


def test_the_y1ew_case_names_the_gone_file_and_exits_0(root: Path) -> None:
    """The exact form ``beadloom-y1ew`` was filed with: ``<ref> --yes --pair <doc>``."""
    result = _cli(
        root, "sync-update", project.MISSING, "--yes", "--pair", project.doc_path(project.MISSING)
    )

    assert result.exit_code == 0, result.output
    lines = result.output.splitlines()
    named = next(ln for ln in lines if ln.startswith(f"  {project.MISSING}: "))
    assert project.code_path(project.MISSING) in named, named
    assert "`beadloom reindex`" in named, named


def test_the_interactive_run_says_up_to_date_only_when_every_row_reads_ok(root: Path) -> None:
    said = {
        verdict: "are up to date" in _update(root, "interactive", ref_id).output
        for verdict, ref_id in sorted(project.REFS.items())
    }

    assert said == {verdict: verdict == "ok" for verdict in project.REFS}, said


def test_the_interactive_run_leaves_a_pair_the_person_declined(root: Path) -> None:
    result = _cli(root, "sync-update", project.STALE, answers="n\n")

    assert result.exit_code == 0, result.output
    assert _verdicts(root, project.STALE) == ["stale"]
    line = _closing_line(result.output)
    assert line.startswith(f"Sync update of {project.STALE}: 0 pair(s) attested"), line
    assert "1 attestable pair(s) left unclaimed" in line, line


class TestAllReachesEveryRefThatIsNotOk:
    """``--all --yes`` selects by any row that is not ok, not by ``stale`` alone."""

    def test_the_missing_ref_is_reached_and_named(self, root: Path) -> None:
        result = _cli(root, "sync-update", "--all", "--yes")

        assert result.exit_code == 0, result.output
        gone = f"  {project.MISSING}: {project.doc_path(project.MISSING)} <-> "
        named = [ln for ln in result.output.splitlines() if ln.startswith(gone)]
        assert any("`beadloom reindex`" in line for line in named), result.output

    def test_every_ref_that_is_not_ok_prints_its_rows(self, root: Path) -> None:
        before = {
            verdict: _sync_check_rows_of(root, ref_id)
            for verdict, ref_id in project.REFS.items()
            if verdict != "ok"
        }

        rows = _rows(_cli(root, "sync-update", "--all", "--yes").output)

        for verdict, expected in before.items():
            assert all(row in rows for row in expected), (verdict, rows)

    def test_the_stale_and_unverified_pairs_are_attested_and_nothing_else(
        self, root: Path
    ) -> None:
        before = {ref_id: _verdicts(root, ref_id) for ref_id in project.REFS.values()}

        _cli(root, "sync-update", "--all", "--yes")

        for verdict, ref_id in project.REFS.items():
            expected = ["ok"] if verdict in ATTESTABLE else before[ref_id]
            assert _verdicts(root, ref_id) == expected, verdict

    def test_the_closing_line_counts_the_project_after_the_run(self, root: Path) -> None:
        output = _cli(root, "sync-update", "--all", "--yes").output

        line = _closing_line(output)
        after = _verdicts(root)
        counts = _counts_after(line)
        assert sum(counts.values()) == len(after), line
        assert counts["missing"] == 1, line
        assert "2 pair(s) attested" in line, line
        assert "no pair is still stale" not in output, output

    def test_the_closing_line_states_the_projects_reach_unlabelled(self, root: Path) -> None:
        """The rows it counts are the project's, so its two clauses state one population."""
        reach = _project_reach(root)

        line = _closing_line(_cli(root, "sync-update", "--all", "--yes").output)

        assert f"; untracked check read: {reach}; " in line, line
        assert PROJECT_REACH not in line, line

    def test_a_project_with_every_row_ok_attests_nothing_and_says_so(self, tmp_path: Path) -> None:
        root = _one_node(tmp_path, files=("only",))
        assert set(_verdicts(root)) == {"ok"}

        output = _cli(root, "sync-update", "--all", "--yes").output

        assert "Every row reads ok" in output, output
        assert _closing_line(output).startswith("Sync update of 0 ref(s): 0 pair(s) attested")


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


#: The sections a domain's document carries in a project of the shipped templates.
_SECTIONS = ("Source", "Dependencies", "Features")


def _one_node(tmp_path: Path, *, files: tuple[str, ...]) -> Path:
    """One node, one document naming *files*, each file a module of the node; attested."""
    root = tmp_path / "proj"
    node = {"ref_id": "pair", "kind": "domain", "summary": "pair", "source": "src/pair/"}
    graph = {"nodes": [{**node, "docs": ["pair.md"]}]}
    _write(root, ".beadloom/_graph/graph.yml", yaml.dump(graph))
    names = " and ".join(f"`{name}.py`" for name in files)
    sections = "".join(f"\n## {name}\n\nNames {names}.\n" for name in _SECTIONS)
    _write(root, "docs/pair.md", f"# pair\n\nNames {names}.\n{sections}")
    for name in files:
        _write(root, f"src/pair/{name}.py", f"# beadloom:domain=pair\ndef {name}():\n    pass\n")
    reindex(root)
    attested = _cli(root, "sync-update", "pair", "--yes", "--all-pairs")
    assert attested.exit_code == 0, attested.output
    return root


def _two_file_node(tmp_path: Path) -> Path:
    """One node, one document, two code files: one edited after the attestation, one deleted."""
    root = _one_node(tmp_path, files=("kept", "lost"))
    _write(root, "src/pair/kept.py", "# beadloom:domain=pair\ndef kept():\n    return 1\n")
    (root / "src/pair/lost.py").unlink()
    return root


@pytest.mark.parametrize(
    "args", [["--yes"], ["--yes", "--pair", "pair.md"], ["--yes", "--all-pairs"]]
)
def test_the_refs_other_pairs_are_attested_beside_a_missing_one(
    tmp_path: Path, args: list[str]
) -> None:
    root = _two_file_node(tmp_path)

    result = _cli(root, "sync-update", "pair", *args)

    assert result.exit_code == 0, result.output
    assert "attested: pair.md <-> src/pair/kept.py" in result.output, result.output
    assert sorted(_verdicts(root, "pair")) == ["missing", "ok"]
