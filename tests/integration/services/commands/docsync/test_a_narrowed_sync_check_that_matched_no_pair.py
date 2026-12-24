"""Guards for BDL-UX #420: what the empty narrowed case's fix must leave byte for byte.

BDL-083 S4, ``beadloom-tnyn``. The fix moves one branch of the human output: a narrowed
``sync-check`` that matched no pair now counts its zero rows under :class:`CheckPopulation`'s
lead instead of printing ``No sync pairs found``. The scenarios hold the new line; these tests
hold what must not move with it, each against the output the tree at ``73564924`` printed
(measured before this bead), up to the instrument clause, whose path names the room:

- the plain output of a narrowed run that matched pairs, over both fixtures;
- the plain output of an empty narrowed run over the reference-bearing project, which already
  printed the counted lead;
- ``--json`` over empty and non-empty narrowed runs, updated for #455 and #439.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner

from beadloom.application.instrument import MEASURED_BY
from beadloom.services.cli import main
from tests.support import committed_check_project

if TYPE_CHECKING:
    from pathlib import Path

#: The line every run over a project with no recorded surface prints before its closing line.
SURFACE_NOT_RECORDED = (
    "  [warn] declared surface not recorded — run `beadloom sync-check --record-surface` to "
    "record it, so a future run can tell when the surface shrinks"
)

#: The two reference rows of the reference-bearing project, as the plain run prints them.
REFERENCE_ROWS = (
    "  [ok] docs/commands.md (watches=cli)\n"
    "  [warn] docs/overview.md (surface drift: watches=graph; run "
    "`beadloom sync-update docs/overview.md`)\n"
)

#: The reach of each project's untracked check, as the narrowed line labels it.
EVERY_VERDICT_REACH = (
    "untracked check read across the project: 6 file(s) under 7 source(s), 20 extension(s), "
    "depth unlimited"
)
REFERENCE_REACH = (
    "untracked check read across the project: 1 file(s) under 1 source(s), 20 extension(s), "
    "depth unlimited"
)

#: The zero counts of a line over no row.
NO_ROW = "0 row(s): 0 ok, 0 stale, 0 missing, 0 unverified, 0 exempt, 0 incomplete, 0 doc_changed"

#: Plain output at ``73564924``, keyed by (project, arguments).
PLAIN_BEFORE: dict[tuple[str, str], str] = {
    ("every", "--ref steady"): (
        "  [ok] steady: steady.md <-> src/steady/steady.py\n"
        f"{SURFACE_NOT_RECORDED}\n"
        "Sync check of steady: 1 row(s): 1 ok, 0 stale, 0 missing, 0 unverified, 0 exempt, "
        f"0 incomplete, 0 doc_changed; {EVERY_VERDICT_REACH}"
    ),
    ("every", "--staged"): (
        "Scoped to the commit: 1 pair(s) checked, 7 pair(s) outside this commit were not "
        "checked — the pre-push Gate judges the whole tree.\n"
        "  [stale] moved: moved.md <-> src/moved/moved.py (hash_changed)\n"
        f"{SURFACE_NOT_RECORDED}\n"
        "Sync check of the staged pairs: 1 row(s): 0 ok, 1 stale, 0 missing, 0 unverified, "
        f"0 exempt, 0 incomplete, 0 doc_changed; {EVERY_VERDICT_REACH}"
    ),
    ("reference", "--ref steady"): (
        "  [ok] steady: steady.md <-> src/steady/steady.py\n"
        f"{REFERENCE_ROWS}"
        f"{SURFACE_NOT_RECORDED}\n"
        "Sync check of steady: 1 row(s): 1 ok, 0 stale, 0 missing, 0 unverified, 0 exempt, "
        f"0 incomplete, 0 doc_changed; {REFERENCE_REACH}"
    ),
    ("reference", "--ref NOPE"): (
        f"{REFERENCE_ROWS}{SURFACE_NOT_RECORDED}\nSync check of NOPE: {NO_ROW}; {REFERENCE_REACH}"
    ),
    ("reference", "--staged"): (
        "Scoped to the commit: 0 pair(s) checked, 1 pair(s) outside this commit were not "
        "checked — the pre-push Gate judges the whole tree.\n"
        f"{REFERENCE_ROWS}{SURFACE_NOT_RECORDED}\n"
        f"Sync check of the staged pairs: {NO_ROW}; {REFERENCE_REACH}"
    ),
}

#: ``declared_surface`` of both projects, which record no surface.
DECLARED_SURFACE: dict[str, Any] = {
    "recorded": False,
    "shrank": False,
    "message": SURFACE_NOT_RECORDED.removeprefix("  [warn] "),
    "dropped": [],
}

#: ``references`` of the reference-bearing project.
REFERENCES: list[dict[str, str]] = [
    {
        "status": "ok",
        "doc_path": "docs/commands.md",
        "watches": "cli",
        "reason": "ok",
        "severity": "warning",
    },
    {
        "status": "surface_drift",
        "doc_path": "docs/overview.md",
        "watches": "graph",
        "reason": "surface_drift",
        "severity": "warning",
    },
]

#: The steady node's one pair, as ``--json`` lists it.
STEADY_PAIR: dict[str, str] = {
    "status": "ok",
    "ref_id": "steady",
    "doc_path": "steady.md",
    "code_path": "src/steady/steady.py",
    "reason": "ok",
    "baseline": "index",
}


def _summary(**fields: Any) -> dict[str, Any]:
    """A summary in the key order ``sync-check --json`` writes, every count zero unless given."""
    keys = (
        "total", "ok", "stale", "not_checked_outside_commit", "commit_scope", "scope",
        "missing", "unverified", "exempt", "incomplete", "doc_changed", "unchecked",
        "untracked_check", "surface_drift", "declared_docs", "refused_docs",
    )  # fmt: skip
    staged = ("not_checked_outside_commit", "commit_scope")
    return {key: fields.get(key, 0) for key in keys if key not in staged or key in fields}


def _reach(files: int, sources: int) -> dict[str, Any]:
    return {"files": files, "sources": sources, "extensions": 20, "depth": "unlimited"}


def _json(summary: dict[str, Any], *, pairs: list[Any], references: list[Any]) -> dict[str, Any]:
    return {
        "summary": summary,
        "pairs": pairs,
        "unchecked": [],
        "declared_without_row": [],
        "declared_surface": DECLARED_SURFACE,
        "references": references,
    }


_EVERY = {"untracked_check": _reach(6, 7), "declared_docs": 7}
_REFERENCE = {"untracked_check": _reach(1, 1), "surface_drift": 1, "declared_docs": 1}
_STAGED_NOTHING = {"not_checked_outside_commit": 0, "commit_scope": "narrowed"}
_NOPE = {"ref": "NOPE", "staged": False}
_STAGED_NOPE = {"ref": "NOPE", "staged": True}
_STEADY = {"ref": "steady", "staged": False}

#: Baseline at ``73564924`` without the instrument, plus #455's two keys and #439's scope.
EXPECTED_JSON: dict[tuple[str, str], dict[str, Any]] = {
    ("every", "--ref NOPE"): _json(_summary(scope=_NOPE, **_EVERY), pairs=[], references=[]),
    ("every", "--ref NOPE --staged"): _json(
        _summary(scope=_STAGED_NOPE, **_STAGED_NOTHING, **_EVERY), pairs=[], references=[]
    ),
    ("every", "--ref steady"): _json(
        _summary(total=1, ok=1, scope=_STEADY, **_EVERY), pairs=[STEADY_PAIR], references=[]
    ),
    ("reference", "--ref NOPE"): _json(
        _summary(scope=_NOPE, **_REFERENCE), pairs=[], references=REFERENCES
    ),
    ("reference", "--ref NOPE --staged"): _json(
        _summary(scope=_STAGED_NOPE, **_STAGED_NOTHING, **_REFERENCE),
        pairs=[],
        references=REFERENCES,
    ),
    ("reference", "--ref steady"): _json(
        _summary(total=1, ok=1, scope=_STEADY, **_REFERENCE),
        pairs=[STEADY_PAIR],
        references=REFERENCES,
    ),
}


@pytest.fixture(scope="module")
def projects(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    """Both fixtures, committed: the every-verdict one with the stale node's document staged."""
    workdir = tmp_path_factory.mktemp("narrowed")
    return {
        "every": committed_check_project.every_verdict(workdir / "every", staged=True),
        "reference": committed_check_project.with_reference_documents(workdir / "reference"),
    }


def _sync_check(root: Path, arguments: str, *flags: str) -> str:
    result = CliRunner().invoke(
        main, ["sync-check", *arguments.split(), *flags, "--project", str(root)]
    )
    assert result.exit_code in (0, 2), result.output
    return str(result.stdout)


@pytest.mark.parametrize(("project", "arguments"), sorted(PLAIN_BEFORE))
def test_the_plain_output_of_a_narrowed_run_is_the_one_printed_before(
    projects: dict[str, Path], project: str, arguments: str
) -> None:
    output = _sync_check(projects[project], arguments)
    lines = [line.split(f"; {MEASURED_BY}", 1)[0] for line in output.splitlines()]
    assert "\n".join(lines) == PLAIN_BEFORE[(project, arguments)]


@pytest.mark.parametrize(("project", "arguments"), sorted(EXPECTED_JSON))
def test_the_json_of_a_narrowed_run_preserves_the_full_summary_and_rows(
    projects: dict[str, Path], project: str, arguments: str
) -> None:
    data = json.loads(_sync_check(projects[project], arguments, "--json"))
    data.pop("instrument")
    assert json.dumps(data, ensure_ascii=False) == json.dumps(
        EXPECTED_JSON[(project, arguments)], ensure_ascii=False
    )


def test_porcelain_scope_describes_commit_counts_only_when_staged(
    projects: dict[str, Path],
) -> None:
    root = projects["every"]
    ref_only = _sync_check(root, "--ref NOPE", "--porcelain")
    assert not any(line.startswith("scope\t") for line in ref_only.splitlines())
    staged = _sync_check(root, "--ref NOPE --staged", "--porcelain")
    assert staged.splitlines()[0].split("\t") == [
        "scope",
        "",
        "",
        "",
        "Scoped to the commit: 0 pair(s) checked, 0 pair(s) outside this commit were not checked "
        "— the pre-push Gate judges the whole tree.",
    ]
