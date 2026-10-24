"""The MCP ``mark_synced`` tool attests only what an attestation can bring current.

BDL-083 S4, BDL-UX #403, ``beadloom-9xb1``: the owner's #395 rule applied to the MCP surface,
one reader and one attesting function for every surface. The tool called
``mark_synced_by_ref`` with no scope. Measured on 28a45c20 over
:mod:`tests.support.every_verdict_project`, one fresh build per verdict:

- over the missing pair it raised ``sqlite3.IntegrityError: NOT NULL constraint failed:
  sync_state.code_hash_at_sync``, the crash ``sync-update --yes`` had before 28a45c20;
- it wrote an attested baseline for the doc_changed, exempt, incomplete and ok pairs, and
  the doc_changed pair then read ok without the reindex that records it;
- it returned ``{"ref_id": ..., "pairs_synced": 1}`` for every verdict but the missing one,
  naming nothing.

The tool now reads the ref through the reader ``sync-update`` reads it through, attests
through the function ``sync-update --yes`` attests through, names every row it leaves with
the sentence the CLI names it with, and closes with the CLI's closing line.

The handler is called through the dispatcher, below the transport, whose auto-reindex on a
newer document would record the doc_changed edit before the tool reads it.
"""

from __future__ import annotations

import json
import sqlite3
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from click.testing import CliRunner

from beadloom.application.instrument import MEASURED_BY
from beadloom.application.reindex import reindex
from beadloom.infrastructure.db import create_schema, open_db
from beadloom.services.cli import main
from beadloom.services.mcp_server import _TOOLS, _dispatch_tool
from tests.support import every_verdict_project as project
from tests.support.one_node_two_files import (
    move_alpha_symbols,
    one_node_two_files,
    record_baseline,
)

if TYPE_CHECKING:
    from pathlib import Path

#: The verdicts an attestation can bring current; every other one is named and left.
ATTESTABLE = ("stale", "unverified")

#: The verdicts the closing line counts, in its order.
COUNTED = ("ok", "stale", "missing", "unverified", "exempt", "incomplete", "doc_changed")

#: What the named row's remedy says clears each verdict an attestation cannot bring current.
REMEDIES = {
    "missing": "`beadloom reindex`",
    "exempt": "exempt from freshness",
    "doc_changed": "`beadloom reindex`",
    "incomplete": "add the section(s) Features",
}


def _mark_synced(root: Path, ref_id: str) -> dict[str, Any]:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        result = _dispatch_tool(conn, "mark_synced", {"ref_id": ref_id}, project_root=root)
    finally:
        conn.close()
    assert isinstance(result, dict), result
    # What the transport sends is the JSON of the result; it must survive the trip.
    return dict(json.loads(json.dumps(result)))


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _verdicts(root: Path, ref_id: str | None = None) -> list[str]:
    data = json.loads(_cli(root, "sync-check", "--json").stdout)
    return [
        str(pair["status"]) for pair in data["pairs"] if ref_id is None or pair["ref_id"] == ref_id
    ]


def _sync_state(root: Path, ref_id: str) -> list[dict[str, Any]]:
    conn = sqlite3.connect(root / ".beadloom" / "beadloom.db")
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT doc_path, code_path, code_hash_at_sync, doc_hash_at_sync, synced_at, "
            "baseline_source FROM sync_state WHERE ref_id = ? ORDER BY doc_path, code_path",
            (ref_id,),
        ).fetchall()
    finally:
        conn.close()
    return [dict(row) for row in rows]


def _cli_closing_line(output: str) -> str:
    lines = [line for line in output.splitlines() if line.startswith("Sync update of ")]
    assert len(lines) == 1, output
    return lines[0]


@pytest.fixture()
def root(tmp_path: Path) -> Path:
    """A fresh project per test: the tool writes."""
    return project.build(tmp_path / "proj")


@pytest.mark.parametrize("verdict", sorted(project.REFS))
class TestEveryVerdict:
    """The rule, verdict by verdict, through the tool."""

    def test_the_tool_answers_and_raises_nothing(self, root: Path, verdict: str) -> None:
        result = _mark_synced(root, project.REFS[verdict])

        assert result["ref_id"] == project.REFS[verdict]

    def test_only_a_stale_or_unverified_pair_moves(self, root: Path, verdict: str) -> None:
        ref_id = project.REFS[verdict]
        before = _verdicts(root, ref_id)

        _mark_synced(root, ref_id)

        after = _verdicts(root, ref_id)
        assert after == (["ok"] if verdict in ATTESTABLE else before), (before, after)

    def test_a_row_is_written_only_for_an_attested_pair(self, root: Path, verdict: str) -> None:
        ref_id = project.REFS[verdict]
        before = _sync_state(root, ref_id)

        _mark_synced(root, ref_id)

        after = _sync_state(root, ref_id)
        if verdict in ATTESTABLE:
            assert [row["baseline_source"] for row in after] == ["attested"], after
        else:
            assert after == before

    def test_the_attested_pairs_are_named(self, root: Path, verdict: str) -> None:
        ref_id = project.REFS[verdict]

        result = _mark_synced(root, ref_id)

        expected = (
            [{"doc_path": project.doc_path(ref_id), "code_path": project.code_path(ref_id)}]
            if verdict in ATTESTABLE
            else []
        )
        assert result["attested"] == expected, result
        assert result["pairs_synced"] == len(expected), result

    def test_the_counts_are_the_rows_after_the_run_by_verdict(
        self, root: Path, verdict: str
    ) -> None:
        ref_id = project.REFS[verdict]

        result = _mark_synced(root, ref_id)

        after = _verdicts(root, ref_id)
        assert list(result["counts"]) == list(COUNTED), result
        assert result["counts"] == {status: after.count(status) for status in COUNTED}, result

    def test_the_summary_is_the_closing_line_sync_update_prints(
        self, tmp_path: Path, verdict: str
    ) -> None:
        """Two builds of one project: the tool over one, ``sync-update --yes`` over the other."""
        ref_id = project.REFS[verdict]
        tool_root = project.build(tmp_path / "tool")
        cli_root = project.build(tmp_path / "cli")

        summary = _mark_synced(tool_root, ref_id)["summary"]

        line = _cli_closing_line(_cli(cli_root, "sync-update", ref_id, "--yes").output)
        verdict_words, instrument = line.split(f"; {MEASURED_BY}", 1)
        assert instrument, line
        assert summary == verdict_words, (summary, line)

    def test_the_summary_names_the_reach_as_the_projects(self, root: Path, verdict: str) -> None:
        """BDL-UX #410: the summary counts one ref's rows; the reach it states is the project's."""
        summary = _mark_synced(root, project.REFS[verdict])["summary"]

        assert "; untracked check read across the project: " in summary, summary
        assert "; untracked check read: " not in summary, summary


@pytest.mark.parametrize("verdict", sorted(REMEDIES))
def test_a_row_left_is_named_with_what_clears_it(root: Path, verdict: str) -> None:
    ref_id = project.REFS[verdict]

    named = _mark_synced(root, ref_id)["named"]

    assert len(named) == 1, named
    assert named[0]["status"] == verdict, named
    assert REMEDIES[verdict] in named[0]["remedy"], named


@pytest.mark.parametrize("verdict", sorted(REMEDIES))
def test_the_remedy_is_the_sentence_sync_update_names_the_row_with(
    tmp_path: Path, verdict: str
) -> None:
    ref_id = project.REFS[verdict]
    tool_root = project.build(tmp_path / "tool")
    cli_root = project.build(tmp_path / "cli")

    remedy = _mark_synced(tool_root, ref_id)["named"][0]["remedy"]

    output = _cli(cli_root, "sync-update", ref_id, "--yes").output
    named = [ln for ln in output.splitlines() if ln.startswith(f"  {ref_id}: ") and " — " in ln]
    assert [line.split(" — ", 1)[1] for line in named] == [remedy], output


@pytest.mark.parametrize("verdict", ["ok", *ATTESTABLE])
def test_nothing_is_named_over_a_pair_that_is_ok_or_attested(root: Path, verdict: str) -> None:
    result = _mark_synced(root, project.REFS[verdict])

    assert result["named"] == [], result
    assert result["unclaimed"] == [], result


def test_a_named_row_carries_the_keys_sync_check_gives_it(root: Path) -> None:
    named = _mark_synced(root, project.MISSING)["named"][0]

    rows = json.loads(_cli(root, "sync-check", "--json").stdout)["pairs"]
    row = next(r for r in rows if r["ref_id"] == project.MISSING)
    assert named == {**row, "remedy": named["remedy"]}, named


def test_the_tool_takes_the_arguments_it_took(root: Path) -> None:
    """The rule is about what the tool attests; its one argument stays ``ref_id``."""
    tool = next(t for t in _TOOLS if t.name == "mark_synced")

    assert tool.input_schema["properties"].keys() == {"ref_id"}
    assert tool.input_schema["required"] == ["ref_id"]


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _two_file_node(tmp_path: Path) -> Path:
    """One node, one document, two code files: one edited after the attestation, one deleted."""
    root = tmp_path / "proj"
    node = {"ref_id": "pair", "kind": "domain", "summary": "pair", "source": "src/pair/"}
    _write(
        root, ".beadloom/_graph/graph.yml", yaml.dump({"nodes": [{**node, "docs": ["pair.md"]}]})
    )
    names = "`kept.py` and `lost.py`"
    sections = "".join(
        f"\n## {name}\n\nNames {names}.\n" for name in ("Source", "Dependencies", "Features")
    )
    _write(root, "docs/pair.md", f"# pair\n\nNames {names}.\n{sections}")
    for name in ("kept", "lost"):
        _write(root, f"src/pair/{name}.py", f"# beadloom:domain=pair\ndef {name}():\n    pass\n")
    reindex(root)
    attested = _cli(root, "sync-update", "pair", "--yes", "--all-pairs")
    assert attested.exit_code == 0, attested.output
    _write(root, "src/pair/kept.py", "# beadloom:domain=pair\ndef kept():\n    return 1\n")
    (root / "src/pair/lost.py").unlink()
    return root


def test_the_refs_other_pair_is_attested_beside_a_missing_one(tmp_path: Path) -> None:
    root = _two_file_node(tmp_path)

    result = _mark_synced(root, "pair")

    assert result["attested"] == [{"doc_path": "pair.md", "code_path": "src/pair/kept.py"}]
    assert [(row["code_path"], row["status"]) for row in result["named"]] == [
        ("src/pair/lost.py", "missing")
    ], result
    assert sorted(_verdicts(root, "pair")) == ["missing", "ok"]
    assert result["counts"]["missing"] == 1, result


def test_a_siblings_unverified_pair_is_left_unclaimed_and_named_as_carried(
    tmp_path: Path,
) -> None:
    """The claim ``sync-update <ref> --yes`` makes: the file that moved, not its sibling.

    A sibling's ``unverified`` pair did not move, so a call that names no pair does not claim
    it (BDL-UX #163); the attestation of the file that did move gives it the node's current
    symbol surface, which clears its verdict, and the tool says that it did.
    """
    project_dir = tmp_path / "proj"
    for folder in ("docs", "src", ".beadloom"):
        (project_dir / folder).mkdir(parents=True)
    conn = open_db(project_dir / ".beadloom" / "beadloom.db")
    try:
        create_schema(conn)
        one_node_two_files(conn, project_dir)
        record_baseline(conn, project_dir)
        move_alpha_symbols(conn, project_dir)
        result = _dispatch_tool(conn, "mark_synced", {"ref_id": "D1"}, project_root=project_dir)
    finally:
        conn.close()

    assert result["attested"] == [{"doc_path": "readme.md", "code_path": "src/alpha.py"}]
    assert [
        (row["code_path"], row["reason"], row["carried_surface"]) for row in result["unclaimed"]
    ] == [("src/beta.py", "sibling_symbols_changed", True)], result
    assert result["counts"]["ok"] == 2, result
    assert "1 attestable pair(s) left unclaimed" in result["summary"], result
