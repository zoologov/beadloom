"""Doc-sync + ACTIVE/tracker reconcile commands.

Owns ``sync-check``, ``install-hooks``, ``active-sync``, and ``sync-update``.
"""
# beadloom:component=cli-commands

from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING

import click

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Collection, Mapping, Sequence
    from types import ModuleType
    from typing import Any

    from beadloom.application.active_table import ReconcileResult, StagingDecision
    from beadloom.doc_sync.declared_docs import DeclaredWithoutRow
    from beadloom.doc_sync.engine import Attestation
    from beadloom.doc_sync.sync_rows import SyncRun

# The reader, the claim and the words an attesting run closes in are shared with the MCP
# `mark_synced` tool, a peer service, so they live in the application layer (BDL-UX #403);
# the names this module has always used are kept for its call sites.
from beadloom.application.ref_attestation import CheckPopulation, attest_ref_rows, closing_line
from beadloom.application.ref_attestation import claimed_by_default as _claimed_by_default
from beadloom.application.ref_attestation import is_attestable as _is_attestable
from beadloom.application.ref_attestation import pair_of as _pair
from beadloom.application.ref_attestation import population_line as _population_line
from beadloom.application.ref_attestation import read_pairs as _read_pairs
from beadloom.application.ref_attestation import why_named as _why_named
from beadloom.doc_sync.doc_shape import (
    REASON_MISSING_SECTIONS,
    REASON_SECTION_NOT_IN_USE,
    STATUS_INCOMPLETE,
)
from beadloom.doc_sync.engine import (
    REASON_MISSING_MODULES,
    REASON_SIBLING_SYMBOLS_CHANGED,
    REASON_SYMBOLS_CHANGED,
    REASON_UNTRACKED_FILES,
    REFERENCE_VERDICTS_WORST_FIRST,
    SINCE_VERDICTS,
    STATUS_DOC_CHANGED,
    STATUS_EXEMPT,
    STATUS_MISSING,
    STATUS_OK,
    STATUS_STALE,
    STATUS_SURFACE_DRIFT,
    STATUS_UNCHECKED,
    STATUS_UNVERIFIED,
    VERDICTS_WORST_FIRST,
    attestation_clears,
    content_remedy,
)
from beadloom.infrastructure.repository import StaleCount
from beadloom.services.commands._root import announce_instrument, main

# The hook text lives in `hook_templates` (BDL-083 S1a). This module writes the hooks and
# its markdown report shares the re-attest wording, so those names are imported back. They
# are public there since S1 fix 3 (`beadloom-7kas`): a name a second module imports is not
# private, and the callers import the hook text from `hook_templates` itself.
from beadloom.services.commands.hook_templates import (
    HOOK_ENCODING,
    HOOK_TEMPLATE_PRE_PUSH,
    REATTEST_INSTRUCTION,
    pre_commit_hook_body,
)


# beadloom:domain=doc-sync
@main.command("sync-check")
@click.option("--porcelain", is_flag=True, help="TAB-separated machine-readable output.")
@click.option("--json", "output_json", is_flag=True, help="Structured JSON output.")
@click.option("--report", "output_report", is_flag=True, help="Markdown report for CI posting.")
@click.option("--ref", "ref_filter", default=None, help="Filter by ref_id.")
@click.option(
    "--staged",
    is_flag=True,
    default=False,
    help="Judge only the pairs this commit stages, and say how many were left "
    "to the push gate. For a pre-commit hook in a shared working tree, where a "
    "whole-tree check fails one agent's commit on a neighbour's WIP (#118).",
)
@click.option(
    "--since",
    "since_ref",
    default=None,
    help="Baseline = code state at this git ref (e.g. the push's parent commit) "
    "instead of the stored sync_state. Reports pairs whose code drifted since "
    "the ref while the doc was not correspondingly updated.",
)
@click.option(
    "--record-surface",
    is_flag=True,
    default=False,
    help="Record the declared documentation surface (pair + declared-doc counts) "
    "to the committed `.beadloom/sync-surface.json`, so a later run can tell "
    "when the surface SHRANK. Deliberate act: no ordinary run rewrites it.",
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def sync_check(
    *,
    porcelain: bool,
    output_json: bool,
    output_report: bool,
    ref_filter: str | None,
    staged: bool,
    since_ref: str | None,
    record_surface: bool,
    project: Path | None,
) -> None:
    """Check doc-code synchronization status.

    Exit codes: 0 = all ok, 1 = error, 2 = a pair is stale or MISSING.

    A pair reads ``ok`` only when it was compared against a baseline and found
    fresh. ``doc_changed`` (the document changed after the index was built, beside
    code that did not move) names the reindex that records it and does not fail the
    check. ``missing`` (the doc or code file is gone, or the graph declares a doc
    that is not on disk) fails the check; ``unverified`` (the index was rebuilt,
    so its baseline is the tree it was built from, and git could not supply one)
    is reported by name and never counted as fresh.
    """
    from beadloom.application.doc_shape import section_requirements
    from beadloom.doc_sync.commit_scope import scope_to_commit
    from beadloom.doc_sync.declared_docs import (
        REASON_REFUSED,
        count_declared_docs,
        find_declared_docs_without_row,
    )
    from beadloom.doc_sync.engine import (
        BLOCKING_STATUSES,
        _validate_git_ref,
        check_reference_drift,
        check_sync_since,
        find_unchecked_doc_nodes,
        run_sync_check,
    )
    from beadloom.doc_sync.git_baseline import staged_paths
    from beadloom.doc_sync.surface_ledger import compare_surface, read_ledger, write_ledger
    from beadloom.doc_sync.sync_rows import public_row
    from beadloom.infrastructure.db import open_db
    from beadloom.infrastructure.doc_roots import resolve_docs_dir

    project_root = project or Path.cwd()
    instrument = announce_instrument(project_root)
    db_path = project_root / ".beadloom" / "beadloom.db"

    if not db_path.exists():
        click.echo("Error: database not found. Run `beadloom reindex` first.", err=True)
        sys.exit(1)

    if since_ref is not None:
        _refuse_since_below_the_git_root(project_root)
    if since_ref is not None and (
        set(since_ref) == {"0"} or not _validate_git_ref(project_root, since_ref)
    ):
        click.echo(f"Error: Invalid git ref: '{since_ref}'", err=True)
        sys.exit(1)

    conn = open_db(db_path)
    if since_ref is not None:
        results = check_sync_since(conn, project_root=project_root, since=since_ref)
        # `--since` is a ref-relative symbol-pair view; reference surfaces have no
        # git-ref baseline, so they are not evaluated in that mode.
        references: list[dict[str, Any]] = []
        unchecked: list[dict[str, str]] = []
        declared_without_row: list[DeclaredWithoutRow] = []
        # `--since` runs no untracked-file check, so it states no reach.
        run: SyncRun | None = None
    else:
        run = run_sync_check(
            conn,
            project_root=project_root,
            section_requirements=section_requirements(project_root),
        )
        results = run.rows
        references = check_reference_drift(conn, project_root)
        # Nodes that declare a doc but contribute no pair. Naming them is what
        # stops a green verdict from reading as "checked" (BDL-UX #146);
        # advisory, so the exit code is unaffected.
        unchecked = find_unchecked_doc_nodes(conn)
        # Every declared entry the count holds and no row shows, with its reason, so
        # `declared_docs` is the rows' documents plus the entries named (BDL-UX #455).
        declared_without_row = find_declared_docs_without_row(conn, project_root)
    # What the untracked-file check read, stated beside the verdict (BDL-UX #375), from the
    # reads the verdict was taken from: one run walks the scan paths once (`beadloom-j93v`).
    reach = run.reach if run is not None else None
    declared_docs = count_declared_docs(conn)
    # The project's, beside `declared_docs`, which is counted before any narrowing too.
    refused_docs = sum(1 for entry in declared_without_row if entry.reason == REASON_REFUSED)
    conn.close()

    # The DECLARED surface is the whole surface, counted before any narrowing.
    # `--ref` and `--staged` both restrict what is REPORTED; neither says the
    # project declared less. Counted after the filter, `--ref sync-check` read
    # "declared surface SHRANK: 322 -> 6 pair(s)", and `--record-surface` would
    # have written that 6 into the committed ledger (BDL-061 S6).
    declared = [(str(r["doc_path"]), str(r["code_path"])) for r in results if r.get("code_path")]
    declared_pairs = len(declared)

    if ref_filter:
        results = [r for r in results if r["ref_id"] == ref_filter]
        unchecked = [u for u in unchecked if u["ref_id"] == ref_filter]
        declared_without_row = [e for e in declared_without_row if e.ref_id == ref_filter]

    # `--staged` moves the question from "is this tree clean" to "is this commit
    # clean", which is the only form of the question a shared working tree can
    # answer for one agent (BDL-UX #118). The pairs it leaves out are COUNTED and
    # printed: a check that narrows itself in silence is the false green this
    # epic exists to remove.
    commit_scope = None
    if staged:
        commit_scope = scope_to_commit(
            results, staged_paths(project_root), docs_dir=resolve_docs_dir(project_root)
        )
        results = list(commit_scope.pairs)
    # The rows the closing line counts and `--json` names under `summary.scope`: the reach
    # stays the project's whichever rows are counted (BDL-UX #412). A `--staged` run git could
    # not answer narrowed nothing, so it counts the project's rows (or the ref's).
    population = CheckPopulation(
        ref_id=ref_filter or None,
        staged=commit_scope is not None and commit_scope.narrowed,
    )

    # ``missing`` blocks exactly like ``stale``: the gate is not satisfied by
    # having less to check (BDL-UX #174).
    has_blocking = any(r["status"] in BLOCKING_STATUSES for r in results)
    unverified = [r for r in results if r["status"] == STATUS_UNVERIFIED]
    # Surface drift is advisory (warning) — it NEVER affects the exit code.
    drifted_refs = [r for r in references if r["status"] == STATUS_SURFACE_DRIFT]

    pair_count = declared_pairs
    if record_surface:
        recorded_path = write_ledger(
            project_root,
            declared_pairs=pair_count,
            declared_docs=declared_docs,
            recorded_at=datetime.now(tz=timezone.utc).isoformat(),
            pairs=declared,
        )
        click.echo(
            f"Recorded declared surface: {pair_count} pair(s), "
            f"{declared_docs} declared doc(s) -> {recorded_path}"
        )
    surface = compare_surface(
        read_ledger(project_root),
        declared_pairs=pair_count,
        declared_docs=declared_docs,
        pairs=declared,
    )

    if output_json:
        ok_count = sum(1 for r in results if r["status"] == STATUS_OK)
        stale_count = sum(1 for r in results if r["status"] == "stale")
        summary: dict[str, Any] = {
            "total": len(results),
            "ok": ok_count,
            "stale": stale_count,
        }
        # Present only in commit-scoped mode: without `--staged` nothing was left
        # out, and a key reporting a narrowing that did not happen is a fact
        # rendered about a run that never made it.
        if commit_scope is not None:
            summary["not_checked_outside_commit"] = commit_scope.not_checked
            summary["commit_scope"] = (
                "narrowed" if commit_scope.narrowed else "not_narrowed"
            )
        data: dict[str, Any] = {
            "summary": summary,
            # The one key selection the MCP `sync_check` tool publishes its rows through
            # too. `baseline` says WHICH baseline produced the verdict (BDL-UX #175), and
            # only in the stored-baseline mode: `--since` is a ref-relative view whose JSON
            # shape is a fixed contract.
            "pairs": [public_row(r, with_baseline=since_ref is None) for r in results],
        }
        # Reference-doc surface drift (BDL-057 Layer 2) is additive and only
        # applies to the stored-baseline mode — `--since` is a ref-relative
        # symbol-pair view with no reference baseline, so its JSON shape is left
        # untouched (the `pairs` array above is unchanged in both modes).
        if since_ref is None:
            # Both additions belong to the stored-baseline mode only: `--since`
            # is a ref-relative pair view whose JSON shape is a fixed contract.
            # `scope` names the rows `total` counts, beside the project's
            # `untracked_check` and `declared_docs` (BDL-UX #412).
            summary["scope"] = population.scope
            summary["missing"] = sum(1 for r in results if r["status"] == "missing")
            summary["unverified"] = len(unverified)
            # Every verdict has a key, so `ok + stale + missing + unverified +
            # exempt + incomplete + doc_changed` sums to `total`. It did not while `exempt` and
            # `incomplete` had none, and a consumer computing `total - ok` read
            # unexplained pairs (`beadloom-mr2l.76`). `unchecked` is deliberately
            # NOT in that sum: it counts NODES that contribute no pair at all,
            # which is a different population from the pairs above it.
            summary["exempt"] = sum(1 for r in results if r["status"] == STATUS_EXEMPT)
            summary["incomplete"] = sum(
                1 for r in results if r["status"] == STATUS_INCOMPLETE
            )
            # A bucket of its own, not `ok` and not `stale` (BDL-UX #392).
            summary["doc_changed"] = sum(
                1 for r in results if r["status"] == STATUS_DOC_CHANGED
            )
            summary["unchecked"] = len(unchecked)
            if reach is not None:
                summary["untracked_check"] = reach.payload()
            data["unchecked"] = unchecked
            summary["surface_drift"] = len(drifted_refs)
            summary["declared_docs"] = declared_docs
            summary["refused_docs"] = refused_docs
            data["declared_without_row"] = [asdict(entry) for entry in declared_without_row]
            data["declared_surface"] = {
                "recorded": surface.recorded,
                "shrank": surface.shrank,
                "message": surface.message,
                "dropped": [list(pair) for pair in surface.dropped],
            }
            data["references"] = [
                {
                    "status": r["status"],
                    "doc_path": r["doc_path"],
                    "watches": r["watches"],
                    "reason": r["reason"],
                    "severity": r["severity"],
                }
                for r in references
            ]
        data["instrument"] = instrument.payload()
        click.echo(json.dumps(data, ensure_ascii=False, indent=2))
    elif output_report:
        click.echo(
            _build_sync_report(
                results,
                since_ref=since_ref,
                unchecked=unchecked,
                population=population,
                references=references,
                declared_without_row=declared_without_row,
            )
        )
        click.echo("")
        click.echo(f"_{instrument.measured('Doc sync report')}_")
    elif porcelain:
        # A record in the same five-column shape rather than a stray human line:
        # porcelain is what a hook parses, and a check that narrowed itself has
        # to say so THROUGH the contract its caller reads (BDL-UX #148).
        if commit_scope is not None:
            click.echo(f"scope\t\t\t\t{commit_scope.describe()}")
        for r in results:
            reason = r.get("reason", "ok")
            click.echo(
                f"{r['status']}\t{r['ref_id']}\t{r['doc_path']}\t{r['code_path']}\t{reason}"
            )
        for r in references:
            # ref_id/code_path columns are empty for a reference doc (no pairing).
            click.echo(f"{r['status']}\t\t{r['doc_path']}\t\t{r['reason']}")
        for u in unchecked:
            click.echo(f"{STATUS_UNCHECKED}\t{u['ref_id']}\t{u['doc_path']}\t\t{u['reason']}")
    else:
        if commit_scope is not None:
            click.echo(commit_scope.describe())
        # The bare sentence is the project's alone: a narrowed run that matched no pair counts its
        # zero rows under the lead that names them, whatever else the project declares — it
        # printed this sentence, naming neither the ref nor the staging, only when the project
        # held no reference document either (BDL-UX #420).
        if (
            not population.narrowed
            and not results
            and not references
            and not unchecked
            and not declared_without_row
        ):
            click.echo(instrument.measured("No sync pairs found."))
        else:
            for line in _row_lines(results, run):
                click.echo(line)

            for r in references:
                click.echo(_reference_line(r))

            for u in unchecked:
                click.echo(_unchecked_line(u))

            for entry in declared_without_row:
                click.echo(_declared_without_row_line(entry))

            if surface.message:
                click.echo(f"  [warn] {surface.message}")
            line = _population_line(
                results, reach, lead=population.lead, narrowed=population.narrowed
            )
            click.echo(instrument.measured(line))

    if has_blocking:
        sys.exit(2)


#: The reasons a stale row whose own branch did not print it carries no label for: ``ok``,
#: and the two content reasons when they hold no details to print.
_REASONS_WITHOUT_A_LABEL = ("ok", REASON_UNTRACKED_FILES, REASON_MISSING_MODULES)


def _row_lines(results: list[dict[str, Any]], run: SyncRun | None) -> list[str]:
    """The human lines of *results*: one per row, and what the untracked check read.

    The one formatter of a row's line. ``sync-check`` and ``sync-update --check`` both print
    through it, so a row of one is the row of the other and the two cannot name one pair with
    two verdicts: ``--check`` chose its marker from two words and printed ``[ok]`` for a pair
    the check read ``missing`` or ``unverified`` (BDL-UX #394).
    """
    read_lines = _read_lines(results, run)
    lines: list[str] = []
    for index, row in enumerate(results):
        lines.append(_row_line(row))
        if index in read_lines:
            lines.append(read_lines[index])
    return lines


def _row_line(row: dict[str, Any]) -> str:
    """One row: the marker of its own verdict, then what it is about and why.

    A status no marker is written for prints its own token rather than a neighbour's word:
    falling back to ``[ok]`` is how an exempt row read ``[ok]`` (``beadloom-mr2l.76``).
    """
    status = str(row["status"])
    return f"  {_STATUS_MARKER.get(status, f'[{status}]')} {_row_text(row)}"


def _unchecked_line(row: Mapping[str, str]) -> str:
    """A node that declares a document and contributes no pair, as ``sync-check`` prints it.

    One function, so the human output and the ``--report`` section name it in one set of words
    (BDL-UX #419). Read from the engine when called, so the sentence is the engine's.
    """
    from beadloom.doc_sync.engine import why_not_checked

    return f"  [warn] {row['ref_id']}: {row['doc_path']} (not checked: {why_not_checked(row)})"


def _declared_without_row_line(entry: DeclaredWithoutRow) -> str:
    """A declared entry the count holds and no row shows, as ``sync-check`` prints it.

    One function, so the human output and the ``--report`` section name it in one set of words
    (BDL-UX #455). It is not a row: the closing line does not count it.
    """
    return f"  [warn] {entry.ref_id}: {entry.entry} ({entry.why})"


def _row_text(row: dict[str, Any]) -> str:
    """What follows a row's marker, chosen by its verdict and then by its reason."""
    status = row["status"]
    reason = row.get("reason", "ok")
    details = row.get("details", "")
    ref_id = row["ref_id"]
    arrow = f"{row['doc_path']} <-> {row['code_path']}"
    if status == STATUS_MISSING:
        return f"{ref_id}: {_pair_label(row)} ({_MISSING_WHY[str(reason)]})"
    if status == STATUS_EXEMPT:
        return f"{ref_id}: {arrow} (not checked: {details or 'declared exempt from freshness'})"
    if status == STATUS_UNVERIFIED:
        return f"{ref_id}: {arrow} (not checked: {_unverified_why(str(reason), str(details))})"
    if status == STATUS_DOC_CHANGED:
        return f"{ref_id}: {_pair_label(row)} ({details})"
    if reason == REASON_UNTRACKED_FILES and details:
        # The files alone: what the check read is stated once per node, by `_read_lines`.
        return f"{ref_id}: {_pair_label(row)} (untracked: {row.get('untracked', details)})"
    if reason == REASON_MISSING_MODULES and details:
        return f"{ref_id}: {_pair_label(row)} (missing modules: {details})"
    if reason == REASON_SECTION_NOT_IN_USE:
        return (
            f"required section(s) {details} — not carried by a majority of {ref_id}, "
            f"so no document is reported for them"
        )
    if reason == REASON_MISSING_SECTIONS:
        return f"{ref_id}: {row['doc_path']} (missing sections: {details})"
    if status == STATUS_STALE and reason == REASON_SYMBOLS_CHANGED:
        return f"{ref_id}: {_symbols_changed_line(row)}"
    if status == STATUS_STALE and reason not in _REASONS_WITHOUT_A_LABEL:
        return f"{ref_id}: {arrow} ({reason})"
    return f"{ref_id}: {arrow}"


def _read_lines(results: list[dict[str, Any]], run: SyncRun | None) -> dict[int, str]:
    """What the untracked-file check read for each node with an ``untracked_files`` row.

    Keyed by the index of the node's last such row, so the line prints once per node, after
    its pairs, rather than on every pair after the ``untracked:`` label, where it read as
    though the files read were the files untracked (the pbi2 verdict on #375, Nitpick 4).
    """
    if run is None:
        return {}
    last_row = {
        str(r["ref_id"]): index
        for index, r in enumerate(results)
        if r.get("reason") == REASON_UNTRACKED_FILES
    }
    lines: dict[int, str] = {}
    for ref_id, index in last_row.items():
        read = run.read_of(ref_id)
        if read is not None:
            lines[index] = f"    {ref_id}: the untracked check {read.sentence()}"
    return lines


def _refuse_since_below_the_git_root(project_root: Path) -> None:
    """Exit 1 when ``--since`` would compare two empty sides (BDL-083 S2e, BDL-UX #325).

    ``--since`` reads ``git cat-file --filters <ref>:<path>`` with the project's path, and
    below the git root git holds no file at that path: both sides came back empty and every
    pair read ``ok``, a green verdict over nothing. The owner ruled a refusal rather than a
    translation (2026-10-12). ``sync-check`` without ``--since`` reads git through
    ``--show-prefix`` and is not refused.
    """
    from beadloom.infrastructure.git_root import nested_root

    found = nested_root(project_root)
    if found is None:
        return
    click.echo(
        f"Error: sync-check --since refused — {found.sentence()} Below the git root --since "
        "reads each file at the ref by the project's path, git holds none there, and every "
        "pair would read fresh over two empty sides.",
        err=True,
    )
    sys.exit(1)


def _pair_label(row: dict[str, Any]) -> str:
    """The pair a line is about: the document AND the code file, when there is one.

    Two code files of one package give two pairs over one document. The lines for
    ``missing_modules``, ``untracked_files`` and ``missing`` printed the document
    alone, so two different pairs rendered as two identical lines (BDL-069 Q3). A
    row with no code file is about the document only, and prints no arrow.
    """
    code_path = row.get("code_path")
    return f"{row['doc_path']} <-> {code_path}" if code_path else str(row["doc_path"])


#: What clears ``symbols_changed``, on the line that reports it. Measured on 2026-10-20
#: over the monorepo fixture: the document named the new symbol and three runs still read
#: ``stale (symbols_changed)``, because the reason compares the symbol surface against
#: the one recorded at the last attestation and a document edit records none. Only
#: ``--report`` said that re-attesting clears it (BDL-UX #346).
_SYMBOLS_CHANGED_REMEDY = (
    "editing the document does not clear it; re-attest with "
    "`beadloom sync-update {ref_id} --yes`, or `--pair {doc_path}` for this document only"
)


def _symbols_changed_line(row: dict[str, Any]) -> str:
    """A ``symbols_changed`` pair: the symbols that moved, when recorded, and what clears it.

    The details are the engine's account of the move (``added under``). A baseline that
    recorded no symbol list says only that the surface moved, and the line says no more.
    """
    details = row.get("details")
    found = f"{REASON_SYMBOLS_CHANGED}: {details}" if details else REASON_SYMBOLS_CHANGED
    remedy = _SYMBOLS_CHANGED_REMEDY.format(ref_id=row["ref_id"], doc_path=row["doc_path"])
    return f"{_pair_label(row)} ({found}) — {remedy}"


# The four verdicts, in the reader's terms. ``[missing]`` and ``[not verified]``
# exist because they used to print ``[ok]`` (BDL-UX #174/#175).
_STATUS_MARKER = {
    STATUS_INCOMPLETE: "[warn]",
    "ok": "[ok]",
    "stale": "[stale]",
    "missing": "[missing]",
    "unverified": "[not verified]",
    # Unverifiable, excused and clean are three states, and an exempt row read
    # `[ok]` — the word for a comparison that happened (`beadloom-mr2l.76`).
    STATUS_EXEMPT: "[exempt]",
    # Not `[stale]`: the document moved after the code, not the code after it (BDL-UX #392).
    STATUS_DOC_CHANGED: "[doc changed]",
}

#: Why an ``unverified`` pair was not verified, in the reader's terms. Keyed by
#: the same reason token the JSON and porcelain shapes carry, so the three
#: surfaces cannot drift apart. One sentence per reason: printing "no baseline"
#: over a pair that HAS a baseline and simply shares a node with a file that
#: moved described a different pair (BDL-UX #182).
_UNVERIFIED_WHY = {
    "no_baseline": "no baseline — the index was rebuilt and git could not supply one",
    REASON_SIBLING_SYMBOLS_CHANGED: (
        "this file's symbols did not move; {details} did — revise the document "
        "against that file, not against this pair"
    ),
}

_UNVERIFIED_WHY_SIBLING_UNNAMED = (
    "this file's symbols did not move; another file of this node did"
)


def _unverified_why(reason: str, details: str) -> str:
    """One sentence saying what was not verified, and what to look at instead.

    A sibling row with no named mover keeps the sentence and drops the claim it
    cannot support, rather than printing an empty list.
    """
    if reason == REASON_SIBLING_SYMBOLS_CHANGED and not details:
        return _UNVERIFIED_WHY_SIBLING_UNNAMED
    template = _UNVERIFIED_WHY.get(reason)
    if template is None:
        return f"not verified ({reason})"
    return template.format(details=details)


# What a ``missing`` verdict means, by reason.
_MISSING_WHY = {
    "doc_missing": "the linked doc file is gone",
    "code_missing": "the paired code file is gone",
    "declared_doc_missing": "declared in the graph, not on disk",
}

#: What clears a pair ``--since`` reports stale. That mode spells its verdict
#: ``hash_changed`` and compares against the code AT A GIT REF, which an
#: attestation does not write: measured, attesting every pair left
#: ``sync-check --since HEAD`` exactly as stale as before. The token alone cannot
#: choose the instruction, so the mode does.
_SINCE_REF_REMEDY = (
    "revise {doc_path} against the change to {code_path} since {since_ref}; a verdict "
    "against a git ref reads history, which re-attesting does not write"
)


def _stale_remedies(stale_pairs: list[dict[str, str]], since_ref: str | None) -> list[str]:
    """The report's closing instructions, one per kind of cause."""
    if since_ref is not None:
        return [
            f"- `{r['ref_id']}` `{_pair_label(r)}`: "
            + _SINCE_REF_REMEDY.format(since_ref=since_ref, **r)
            for r in stale_pairs
        ]
    lines: list[str] = []
    # Chosen per reason, as the gate chooses it: a pair stale on a reason
    # re-attesting cannot clear is told what does, and the re-attest line is
    # printed only when some pair can be cleared by it.
    content = [
        f"- `{r['ref_id']}` `{_pair_label(r)}`: {content_remedy(r)}"
        for r in stale_pairs
        if not attestation_clears(str(r.get("reason", "")))
    ]
    if any(attestation_clears(str(r.get("reason", ""))) for r in stale_pairs):
        lines.append(f"> {REATTEST_INSTRUCTION.format(ref_id='<ref_id>')}")
        # The blank line separates the quote from a list after it, and only from one: the next
        # section opens with its own, so a second stood after a quote with nothing below it.
        if content:
            lines.append("")
    lines.extend(content)
    return lines


#: The verdicts a row may carry with nothing for its reader to do: the report counts them and
#: lists no row of them (BDL-UX #419, the #395 ruling). Only ``ok`` of the two is a verdict the
#: check reached; an exempt row is one it did not judge (BDL-UX #450, #465).
_NOTHING_TO_ATTEND = frozenset({STATUS_OK, STATUS_EXEMPT})

#: The report's closing sentences, each naming its rows with :attr:`CheckPopulation.of_clause`,
#: the words the heading carries (BDL-UX #442). 'Up to date' is said of ``ok`` rows only, when
#: every judged row is one, and never of an exempt row, which the sentence counts as a row it did
#: not judge (BDL-UX #450, the owner's ruling of 2026-10-25); over exempt rows alone no pair was
#: judged, and over no pair row none was read (BDL-UX #440). An unverified row needs attention,
#: so no sentence closes a report that holds one (BDL-UX #465).
_UP_TO_DATE = "All documentation{of_clause} is up to date."
_JUDGED_UP_TO_DATE = (
    "All judged documentation{of_clause} is up to date; {exempt} row(s) exempt by declaration, "
    "not judged."
)
_NONE_JUDGED = "No pair judged{of_clause}; {exempt} row(s) exempt by declaration, not judged."
_NONE_READ = "No pair read{of_clause}; nothing judged."

#: The rows the note under the report's table says the other verdicts count, in the closing
#: sentences' words (BDL-UX #461, #465). The note counts the rows the check read, over every
#: population (the owner's ruling of 2026-10-27), and names the judged, the unverified and the
#: exempt rows apart whenever an unverified or an exempt row is among them: 'judged' is said of
#: the rows the check reached a verdict on, never of an unverified or an exempt row (the owner's
#: ruling of 2026-10-26). A part that counts no row is left out, the judged part excepted, which
#: names a zero too. ``not verified`` is the unverified row line's own marker.
_COUNTED_READ = "the {read} row(s) the check read"
_COUNTED_JUDGED = "{judged} judged"
_COUNTED_UNVERIFIED = "{unverified} not verified"
_COUNTED_EXEMPT = "{exempt} exempt by declaration"


@dataclass(frozen=True)
class ClosingSentence:
    """What a closing sentence may say of the rows it speaks of: one rule for every surface.

    BDL-UX #450, the owner's ruling of 2026-10-25: 'up to date' is said only of ``ok`` rows and
    never of an exempt row; the sentence states what it did not judge. BDL-UX #465, the owner's
    ruling of 2026-10-26: 'judged' covers every row the check reached a verdict on, and an
    unverified or an exempt row is never counted as judged. ``sync-check --report`` closes with
    :attr:`text` and counts its rows in :attr:`counted`; ``sync-update`` says its
    ``All docs for <ref> are up to date.`` only when :attr:`every_row_ok`, the #395 rule, which
    an exempt row withholds as well. Built by :meth:`over` from the rows the sentence speaks of
    and the population that names them (BDL-UX #442).
    """

    #: The rows the sentence speaks of, named after a title by ``population.of_clause``.
    population: CheckPopulation
    #: The pair rows read.
    read: int
    #: Of them, the rows exempt by declaration: read and not judged.
    exempt: int
    #: Of them, the rows with no baseline to compare with: read, not verified and not judged.
    unverified: int
    #: The reference rows the sentence speaks of, each a verdict the check reached.
    references: int
    #: Whether a pair row, a reference row or an unchecked node the sentence speaks of needs
    #: attention, which the report names in a section of its own.
    attention: bool

    @classmethod
    def over(
        cls,
        rows: Collection[Mapping[str, Any]],
        *,
        references: Collection[Mapping[str, Any]] = (),
        population: CheckPopulation | None = None,
        unchecked: bool = False,
    ) -> ClosingSentence:
        """The sentence over *rows* and *references*, the rows :meth:`text` speaks of.

        *unchecked* says a node the sentence speaks of declares a document and contributes no
        pair, so its document is not known to be current.
        """
        statuses = [str(r["status"]) for r in rows]
        return cls(
            population=population or CheckPopulation(),
            read=len(statuses),
            exempt=statuses.count(STATUS_EXEMPT),
            unverified=statuses.count(STATUS_UNVERIFIED),
            references=len(references),
            attention=unchecked
            or any(status not in _NOTHING_TO_ATTEND for status in statuses)
            or any(r["status"] != STATUS_OK for r in references),
        )

    @property
    def judged(self) -> int:
        """The pair rows the check reached a verdict on: every row read but the unverified and
        the exempt ones (BDL-UX #465)."""
        return self.read - self.unverified - self.exempt

    @property
    def counted(self) -> str:
        """The pair rows read, as the note under the report's table counts them (BDL-UX #461).

        The unverified and the exempt rows are named apart from the judged ones whenever there
        are any (BDL-UX #465), so the note and :attr:`text` call the same rows judged.
        """
        read = _COUNTED_READ.format(read=self.read)
        if not (self.unverified or self.exempt):
            return read
        parts = [_COUNTED_JUDGED.format(judged=self.judged)]
        if self.unverified:
            parts.append(_COUNTED_UNVERIFIED.format(unverified=self.unverified))
        if self.exempt:
            parts.append(_COUNTED_EXEMPT.format(exempt=self.exempt))
        return f"{read}: {', '.join(parts)}"

    @property
    def every_row_ok(self) -> bool:
        """True when the check judged a row and every row spoken of reads ``ok``, none exempt."""
        return self.read > 0 and not self.exempt and not self.attention

    @property
    def text(self) -> str | None:
        """The sentence, or ``None`` when no sentence is true of the rows spoken of.

        No pair row read says so, unless a reference row was: that is a verdict the check
        reached, so 'nothing judged' would be false there. A row that needs attention withholds
        the rest, because the report names it in a section of its own.
        """
        of_clause = self.population.of_clause
        if not self.read:
            return None if self.references else _NONE_READ.format(of_clause=of_clause)
        if self.attention:
            return None
        if not self.judged:
            return _NONE_JUDGED.format(of_clause=of_clause, exempt=self.exempt)
        if self.exempt:
            return _JUDGED_UP_TO_DATE.format(of_clause=of_clause, exempt=self.exempt)
        return _UP_TO_DATE.format(of_clause=of_clause)

#: The shortest Markdown code fence: three backticks.
_MIN_FENCE = 3


def _build_sync_report(
    results: list[dict[str, str]],
    *,
    since_ref: str | None = None,
    unchecked: Sequence[Mapping[str, str]] = (),
    population: CheckPopulation | None = None,
    references: Sequence[Mapping[str, Any]] = (),
    declared_without_row: Sequence[DeclaredWithoutRow] = (),
) -> str:
    """Build a Markdown report from sync-check results.

    *since_ref* is the ``--since`` ref when the results came from that mode, whose
    staleness no attestation clears. *unchecked* are the nodes that declare a document and
    contribute no pair, the rows the human output prints ``not checked``. *population* names the
    rows the heading says the report counts, in the words of ``sync-check``'s own lead
    (BDL-UX #412, #419); the project's when omitted. *references* are the reference documents'
    rows ``check_reference_drift`` produced, the project's under every narrowing (BDL-UX #425).

    The status table counts every verdict the run can give, worst first, zero included, and the
    note under it counts the pair rows read in :attr:`ClosingSentence.counted`'s words, the
    object the closing sentence is decided by (BDL-UX #461). Every row that needs attention is
    named under its verdict: a stale pair in the table of stale pairs, every other row in the
    words ``sync-check`` prints it in. A second table counts the reference rows, and a drifted
    one is named after the pairs, as the plain run prints it. A narrowed report names, under
    that table, the reference documents that are documents of its own rows (BDL-UX #445). The
    closing sentence is :func:`_report_closing`'s, said of the rows *population* names. With no
    reference row the report carries no reference line. *declared_without_row* are the declared
    entries no row shows, named in a section of their own in the plain run's words and needing
    attention as an unchecked node does (BDL-UX #455).
    """
    population = population or CheckPopulation()
    rows_of: dict[str, list[str]] = {}
    for row in results:
        rows_of.setdefault(str(row["status"]), []).append(_row_line(row))
    if since_ref is None:
        rows_of[STATUS_UNCHECKED] = [_unchecked_line(u) for u in unchecked]
    verdicts = _report_verdicts(rows_of, since_ref=since_ref)
    # The reference rows the sentence speaks of: the project's, or the documents of the narrowed
    # rows themselves (BDL-UX #445). The table stays the project's under every narrowing.
    spoken_of = population.references_of(results, references)
    closing = _report_closing(
        results,
        unchecked,
        spoken_of,
        population=population,
        declared_without_row=declared_without_row,
    )

    lines = [
        f"## Beadloom Doc Sync Report{population.of_clause}",
        "",
        "| Status | Count |",
        "|--------|-------|",
        *(f"| {verdict} | {len(rows_of.get(verdict, ()))} |" for verdict in verdicts),
    ]
    if STATUS_UNCHECKED in verdicts:
        # Two populations in one table, so the table says which is which (#181, #187).
        lines.extend(
            [
                "",
                f"`{STATUS_UNCHECKED}` counts the nodes that declare a document and contribute "
                f"no pair; the other verdicts count {closing.counted}.",
            ]
        )
    lines.extend(_reference_table(references))
    if population.narrowed and spoken_of:
        lines.extend(["", _own_references_line(spoken_of, len(references), population)])
    for verdict in verdicts:
        if verdict == STATUS_STALE:
            lines.extend(_stale_section(results, since_ref))
        elif verdict not in _NOTHING_TO_ATTEND and rows_of.get(verdict):
            lines.extend(_verdict_section(verdict, rows_of[verdict]))
    if declared_without_row:
        named = [_declared_without_row_line(entry) for entry in declared_without_row]
        lines.extend(_fenced_section(_DECLARED_WITHOUT_ROW_HEADING, named))
    drifted = [_reference_line(r) for r in references if r["status"] == STATUS_SURFACE_DRIFT]
    if drifted:
        lines.extend(_verdict_section(STATUS_SURFACE_DRIFT, drifted))
    if closing.text is not None:
        lines.extend(["", closing.text])

    return "\n".join(lines)


def _report_closing(
    results: list[dict[str, str]],
    unchecked: Sequence[Mapping[str, str]],
    references: Sequence[Mapping[str, Any]],
    *,
    population: CheckPopulation,
    declared_without_row: Sequence[DeclaredWithoutRow] = (),
) -> ClosingSentence:
    """The report's closing sentence over the rows it speaks of.

    The whole project's sentence speaks of every row the project holds: a node that contributes
    no pair was not checked, so its document is not known to be current, and a reference
    document whose watched surface drifted is one the plain run warns about. A declared entry
    no row shows was not checked either, and withholds the sentence as an unchecked node does
    (BDL-UX #455). Under ``--ref`` the entries named are the ref's own, so they withhold that
    ref's sentence too; under ``--staged`` they are no staged pair's, as the unchecked nodes.

    *references* are the reference rows the sentence speaks of, chosen by
    :meth:`CheckPopulation.references_of`: every one the project holds, or under a narrowing
    the documents of the narrowed pair rows (BDL-UX #445). A narrowed sentence names its rows
    (``of <ref>``, ``of the staged pairs``) and is judged over those pair rows and their own
    reference documents (BDL-UX #442); every other reference row is the project's, counted
    under a line that says so (#425, ruling 5 on #421), and under ``--staged`` so are the
    unchecked nodes. A ref's own unchecked node contributes no pair, so a ref that has one has
    no pair row to call up to date. Which sentence the rows earn is :class:`ClosingSentence`'s
    rule (BDL-UX #450, #440).
    """
    return ClosingSentence.over(
        results,
        references=references,
        population=population,
        unchecked=(not population.narrowed and bool(unchecked))
        or (not population.staged and bool(declared_without_row)),
    )


def _reference_table(references: Sequence[Mapping[str, Any]]) -> list[str]:
    """The reference rows counted by verdict, worst first, under the population they are.

    A table of its own beside the pairs' rather than rows in it: a reference document is not a
    pair, and one table counting both would be two populations under one total (#181, #187).
    The rows are the project's whichever pairs the run narrowed to, so the line says so. Empty
    when the project declares no reference document, so that report carries no reference line.
    """
    if not references:
        return []
    return [
        "",
        f"The project's {len(references)} reference document(s), each compared with the surface "
        "it watches:",
        "",
        "| Reference status | Count |",
        "|------------------|-------|",
        *(
            f"| {verdict} | {sum(1 for r in references if r['status'] == verdict)} |"
            for verdict in REFERENCE_VERDICTS_WORST_FIRST
        ),
    ]


def _own_references_line(
    own: Sequence[Mapping[str, Any]], total: int, population: CheckPopulation
) -> str:
    """The reference documents of a narrowed report's own rows, named under the project's table.

    Each is named with its verdict, so a reader can see which of the project's rows the
    report's up-to-date sentence speaks of and why a drifted one withholds it (BDL-UX #445).
    """
    names = ", ".join(
        f"`{r['doc_path']}` ({r['status']})" for r in sorted(own, key=lambda r: r["doc_path"])
    )
    verb = "is a document" if len(own) == 1 else "are documents"
    return f"{len(own)} of the {total} {verb}{population.of_clause}: {names}."


def _report_verdicts(rows_of: Mapping[str, list[str]], *, since_ref: str | None) -> list[str]:
    """The verdicts the report's table counts, worst first: every one the run can give.

    ``--since`` gives :data:`SINCE_VERDICTS` alone, so a ``missing 0`` there would claim a
    check that mode never makes. A verdict a row carries is counted whatever the mode, so no
    row is ever left out of the table.
    """
    can_give = set(VERDICTS_WORST_FIRST) if since_ref is None else set(SINCE_VERDICTS)
    present = {verdict for verdict, rows in rows_of.items() if rows}
    return [v for v in VERDICTS_WORST_FIRST if v in can_give or v in present]


def _stale_section(results: list[dict[str, str]], since_ref: str | None) -> list[str]:
    """The stale pairs, one table row per PAIR, and what clears each kind of cause.

    The table's own columns are node, doc and the code file that moved, and this is the report
    every other surface restates (BDL-069 `beadloom-rqma.5`).
    """
    stale_pairs = [r for r in results if r["status"] == STATUS_STALE]
    if not stale_pairs:
        return []
    noun = StaleCount.of_pairs(len(stale_pairs), recorded=False).noun
    lines = [
        "",
        f"### Stale {noun.capitalize()}s",
        "",
        "| Node | Doc | Changed Code |",
        "|------|-----|-------------|",
        *(f"| {r['ref_id']} | `{r['doc_path']}` | `{r['code_path']}` |" for r in stale_pairs),
        "",
    ]
    lines.extend(_stale_remedies(stale_pairs, since_ref))
    return lines


def _verdict_section(verdict: str, rows: list[str]) -> list[str]:
    """The rows of one verdict as ``sync-check`` prints them, in a fenced block."""
    return _fenced_section(f"`{verdict}` rows", rows)


#: The heading of the report's section that names the declared entries no row shows.
_DECLARED_WITHOUT_ROW_HEADING = "Declared documents no row shows"


def _fenced_section(heading: str, lines: list[str]) -> list[str]:
    """*lines* as ``sync-check`` prints them, under *heading*, in a fenced block.

    A block rather than a table: the lines are ``sync-check``'s own, and a block needs no
    escaping, so the report holds them byte for byte. The fence is longer than any run of
    backticks inside, so a line that quotes a fence cannot close the block early.
    """
    longest = max((len(run) for line in lines for run in re.findall(r"`+", line)), default=0)
    fence = "`" * max(_MIN_FENCE, longest + 1)
    return ["", f"### {heading}", "", f"{fence}text", *lines, fence]


# beadloom:domain=doc-sync
@main.command("install-hooks")
@click.option(
    "--mode",
    type=click.Choice(["warn", "block"]),
    default="warn",
    help="Hook mode: warn (default) or block commits on stale docs.",
)
@click.option("--remove", is_flag=True, help="Remove the selected hook(s).")
@click.option(
    "--pre-commit",
    "pre_commit",
    is_flag=True,
    help="Operate on the pre-commit hook only (default: both pre-commit + pre-push).",
)
@click.option(
    "--pre-push",
    "pre_push",
    is_flag=True,
    help="Operate on the pre-push Gate hook only (default: both pre-commit + pre-push).",
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def install_hooks(
    *,
    mode: str,
    remove: bool,
    pre_commit: bool,
    pre_push: bool,
    project: Path | None,
) -> None:
    """Install or remove beadloom git hooks.

    By default installs BOTH the pre-commit hook (lighter warn/block check) and
    the pre-push hook (the authoritative blocking Beadloom Gate). Use
    ``--pre-commit`` / ``--pre-push`` to select one. ``--remove`` removes the
    selected hook(s).
    """
    import stat

    project_root = project or Path.cwd()
    hooks_dir = project_root / ".git" / "hooks"

    if not hooks_dir.exists():
        click.echo("Error: .git/hooks not found. Is this a git repository?", err=True)
        sys.exit(1)

    # No selector -> operate on both hooks.
    do_pre_commit = pre_commit or not (pre_commit or pre_push)
    do_pre_push = pre_push or not (pre_commit or pre_push)

    if remove:
        _remove_hooks(hooks_dir, pre_commit=do_pre_commit, pre_push=do_pre_push)
        return

    if do_pre_commit:
        template = pre_commit_hook_body(blocking=mode == "block")
        _write_hook(hooks_dir / "pre-commit", template, stat)
        click.echo(f"Installed pre-commit hook (mode: {mode}).")
    if do_pre_push:
        _write_hook(hooks_dir / "pre-push", HOOK_TEMPLATE_PRE_PUSH, stat)
        click.echo("Installed pre-push hook (Beadloom Gate, blocking).")


def _write_hook(hook_path: Path, template: str, stat_mod: ModuleType) -> None:
    """Write an executable git hook (idempotent overwrite), always as UTF-8.

    The encoding is stated rather than inherited: the templates above contain an
    em dash, and ``write_text()`` without ``encoding=`` uses
    ``locale.getpreferredencoding(False)``. Measured under the locale CI leg
    (BDL-061.42): on an ASCII image the write RAISES and ``install-hooks`` aborts
    having written nothing; on an ISO-8859-1 image nothing raises and the byte
    lands mangled inside an executable script the adopter then keeps. A hook is a
    file we generate for other programs to read, not prose in the operator's
    locale, so UTF-8 is its contract.
    """
    hook_path.write_text(template, encoding=HOOK_ENCODING)
    hook_path.chmod(
        hook_path.stat().st_mode | stat_mod.S_IXUSR | stat_mod.S_IXGRP | stat_mod.S_IXOTH
    )


def _remove_hooks(hooks_dir: Path, *, pre_commit: bool, pre_push: bool) -> None:
    """Remove the selected git hook(s); report what was removed."""
    targets: list[str] = []
    if pre_commit:
        targets.append("pre-commit")
    if pre_push:
        targets.append("pre-push")
    removed_any = False
    for name in targets:
        path = hooks_dir / name
        if path.exists():
            path.unlink()
            click.echo(f"Removed {name} hook.")
            removed_any = True
    if not removed_any:
        click.echo("No matching hook to remove.")


# beadloom:component=active-table
def _bd_statuses_from_list(beads: list[dict[str, object]]) -> dict[str, str]:
    """Build ``{bead_id -> status_token}`` from a ``bd list --json`` payload.

    Each bead's own ``status`` is taken verbatim, except that an ``open`` bead
    with at least one *open blocker* is reported as ``"blocked"`` so the ACTIVE
    table reflects readiness. A blocker is a ``dependencies`` entry of type
    ``blocks`` whose target bead is not ``closed`` (parent-child links never
    block). Malformed entries are skipped defensively (best-effort, never raises).
    """
    statuses: dict[str, str] = {}
    blockers: dict[str, list[str]] = {}
    for bead in beads:
        bead_id = bead.get("id")
        status = bead.get("status")
        if not isinstance(bead_id, str) or not isinstance(status, str):
            continue
        statuses[bead_id] = status
        deps = bead.get("dependencies")
        targets: list[str] = []
        if isinstance(deps, list):
            for dep in deps:
                if not isinstance(dep, dict) or dep.get("type") != "blocks":
                    continue
                target = dep.get("depends_on_id")
                if isinstance(target, str):
                    targets.append(target)
        blockers[bead_id] = targets

    for bead_id, status in list(statuses.items()):
        if status != "open":
            continue
        if any(statuses.get(t) not in (None, "closed") for t in blockers.get(bead_id, [])):
            statuses[bead_id] = "blocked"
    return statuses


#: The tracker view the reconcile needs, stated as ``bd``'s own flags. ``bd list``
#: defaults to open beads capped at 50 rows: measured on this repository that is
#: 41 of 709 beads with every closed one missing, so the reconcile could never
#: write ``✓ done`` — the correction BDL-061.84 was filed for — and resolved every
#: short id against a view most of the tracker was absent from.
_BD_LIST_ARGV: list[str] = ["list", "--all", "--json", "-n", "0"]

#: The epic key an epic bead's title carries, in this flow's title convention:
#: ``[BDL-061] Enforced agentic flow``. It is the name of the epic's document
#: directory, which is how a short row id is tied to the epic that allocated it.
_EPIC_KEY_RE = re.compile(r"^\s*\[([A-Za-z][A-Za-z0-9_-]*)\]")


# beadloom:component=active-table
def _bd_epic_prefixes(beads: list[dict[str, object]]) -> dict[str, str]:
    """Map each epic's DOCUMENT directory name onto the tracker id of its bead.

    ``{"BDL-061": "beadloom-mr2l"}``. Only beads of type ``epic`` are read, so a
    child bead whose title also carries ``[BDL-061]`` never claims the prefix. A
    key claimed by two epics is dropped rather than guessed — a wrong prefix
    writes one epic's tracker state into another epic's table.
    """
    claimed: dict[str, set[str]] = {}
    for bead in beads:
        if bead.get("issue_type") != "epic":
            continue
        bead_id = bead.get("id")
        title = bead.get("title")
        if not isinstance(bead_id, str) or not isinstance(title, str):
            continue
        match = _EPIC_KEY_RE.match(title)
        if match is None:
            continue
        claimed.setdefault(match.group(1), set()).add(bead_id)
    return {key: next(iter(ids)) for key, ids in claimed.items() if len(ids) == 1}


# beadloom:component=active-table
def _query_bd_beads(project_root: Path) -> list[dict[str, object]] | None:
    """Return every bead ``bd`` knows, or ``None`` when ``bd`` cannot be read.

    Funnels through :func:`bd_seam.run_bd` (mockable). Returns ``None`` when ``bd``
    is not installed (``BdUnavailableError``) or the call/JSON fails — the caller
    treats ``None`` as "skip, no-op" so a non-flow repo is never affected.
    """
    from beadloom.services.bd_seam import BdUnavailableError, run_bd

    try:
        result = run_bd(_BD_LIST_ARGV, cwd=str(project_root))
    except BdUnavailableError:
        return None
    if not result.ok:
        return None
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, list):
        return None
    return [b for b in payload if isinstance(b, dict)]


# beadloom:component=active-table
def _query_bd_statuses(project_root: Path) -> dict[str, str] | None:
    """Return bead-id -> status from the tracker, or None if bd unavailable."""
    beads = _query_bd_beads(project_root)
    if beads is None:
        return None
    return _bd_statuses_from_list(beads)


# beadloom:component=active-table
def _jsonl_is_tracked(project_root: Path) -> bool:
    """True when ``.beads/issues.jsonl`` exists AND is git-tracked in *project_root*."""
    import subprocess

    jsonl = project_root / ".beads" / "issues.jsonl"
    if not jsonl.is_file():
        return False
    try:
        # Fixed argv, no shell; queries the index for the tracked path.
        # NOT decoded: only the exit status is read below, so `text=True` bought
        # nothing and cost a codec — under an ASCII image git's own message about
        # a non-ASCII path made this raise where a boolean was expected. Bytes are
        # the honest type for an answer nobody reads (BDL-061.42).
        completed = subprocess.run(
            ["git", "ls-files", "--error-unmatch", ".beads/issues.jsonl"],  # noqa: S607
            cwd=project_root,
            capture_output=True,
            check=False,
        )
    except OSError:
        return False
    return completed.returncode == 0


# beadloom:component=active-table
def _export_jsonl(project_root: Path) -> bool:
    """Best-effort ``bd export -o .beads/issues.jsonl`` when the jsonl is tracked.

    Keeps the tracked tracker artifact honest across branch/squash-merge (the
    bd-close jsonl-drift fix). Skips silently if ``bd`` is unavailable or the
    jsonl isn't tracked — never raises. Returns ``True`` when ``bd export`` was
    actually run (so a caller may stage the exact jsonl path), else ``False``.
    """
    from beadloom.services.bd_seam import BdUnavailableError, run_bd

    if not _jsonl_is_tracked(project_root):
        return False
    try:
        run_bd(["export", "-o", ".beads/issues.jsonl"], cwd=str(project_root))
    except BdUnavailableError:
        return False
    return True


#: The tracked tracker export, named once so the two places that reason about it
#: cannot spell it differently.
_TRACKER_EXPORT = ".beads/issues.jsonl"


# beadloom:component=active-table
def _restage_within_this_commit(
    project_root: Path,
    changed_files: list[Path],
    *,
    no_export: bool,
) -> StagingDecision:
    """Re-stage the corrected paths this commit ALREADY carries, and no others.

    **This no longer adds a path to a commit (BDL-UX #207).** It used to ``git
    add`` every path the reconcile had written, which put the tracker export back
    into a commit an agent had deliberately taken it out of. The paths it
    corrected and did not stage are returned so the caller names them: a tool
    that declines without saying so is the same fault as one that stages without
    saying so.

    **And ``bd export`` runs here only when this commit carries the export**, for
    a reason that follows from the fix rather than working around it. The export
    exists to keep the TRACKED artifact honest across a branch or a squash-merge,
    and it achieves that only when the refresh is committed. Once the refresh can
    no longer be staged into somebody else's commit, running it anyway would dirty
    a shared working tree for nothing and put one withheld line on every commit.
    That number is measured rather than feared: over the sixteen commits of
    ``features/BDL-068``, ``bd export`` moved the file in SIXTEEN. A line printed
    on every commit is a line nobody reads by the second day, and this project
    already commits the export where it belongs — four of those sixteen are
    ``chore: tracker export`` and nothing else.
    """
    from beadloom.application.active_table import (
        decide_staging,
        paths_the_index_has_not_taken,
        paths_this_commit_stages,
        stage_paths,
        stageable,
    )

    scope = paths_this_commit_stages(project_root)
    candidates = [_repo_relative(project_root, path) for path in changed_files]
    commit_carries_export = not no_export and scope is not None and _TRACKER_EXPORT in scope
    if commit_carries_export and _export_jsonl(project_root):
        candidates.append(_TRACKER_EXPORT)
    decision = decide_staging(
        stageable(candidates, paths_the_index_has_not_taken(project_root)), scope
    )
    stage_paths(project_root, decision.staged)
    return decision


# beadloom:component=active-table
def _repo_relative(project_root: Path, path: Path) -> str:
    """*path* as git names it — relative to the repository root when it is inside.

    The reconcile discovers ACTIVE.md files by globbing under *project_root*, so
    the paths it reports are already rooted there; a path from somewhere else is
    passed through unchanged rather than guessed at.
    """
    try:
        return str(path.relative_to(project_root))
    except ValueError:
        return str(path)


# beadloom:component=active-table
@main.command("active-sync")
@click.option("--epic", "epic", default=None, help="Reconcile only this epic's ACTIVE.md.")
@click.option(
    "--check",
    "check_only",
    is_flag=True,
    help="Report drift without writing; exit 1 if any drift, 0 if clean.",
)
@click.option("--json", "output_json", is_flag=True, help="Machine-readable JSON output.")
@click.option(
    "--no-export",
    "no_export",
    is_flag=True,
    help="Skip the `bd export` jsonl sync (fix mode only).",
)
@click.option(
    "--stage",
    "stage",
    is_flag=True,
    help="Re-stage the reconciled ACTIVE.md(s) + the exported jsonl that this "
    "commit ALREADY stages (fix mode only). Never adds a path to a commit; the "
    "ones it corrected and withheld are named. Best-effort (no git → skip).",
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def active_sync(
    *,
    epic: str | None,
    check_only: bool,
    output_json: bool,
    no_export: bool,
    stage: bool,
    project: Path | None,
) -> None:
    """Reconcile ACTIVE.md bead-status tables from ``bd`` (the source of truth).

    For each epic's ACTIVE.md, rewrites the bead-status table's Status cells to
    match ``bd`` (rich coordinator notes are preserved when the state agrees).
    Default = fix mode (writes + syncs the tracked ``.beads/issues.jsonl`` via
    ``bd export``); ``--check`` reports drift without writing (exit 1 on drift).

    No-op contract: if ``bd`` is unavailable OR there is no ACTIVE file with a
    bead-status table, this exits 0 and writes nothing (a non-flow repo is never
    affected).

    ``--stage`` (fix mode) re-stages the corrected content of the paths this
    commit ALREADY stages, and NAMES every path it corrected and did not stage.
    It never adds a path to a commit: the index at commit time is the set of
    paths the committer chose, and this command used to override that choice
    (BDL-UX #207).
    """
    from beadloom.application.active_table import reconcile_active_tables

    project_root = project or Path.cwd()

    if not _has_active_table(project_root, epic):
        click.echo("active-sync: no ACTIVE.md bead tables — nothing to reconcile (skipped).")
        return

    beads = _query_bd_beads(project_root)
    if beads is None:
        click.echo("active-sync: bd unavailable — skipped.")
        return
    bd_statuses = _bd_statuses_from_list(beads)
    prefixes = _bd_epic_prefixes(beads)

    if check_only:
        _active_sync_check(
            project_root,
            bd_statuses,
            epic=epic,
            output_json=output_json,
            epic_prefixes=prefixes,
        )
        return

    result = reconcile_active_tables(
        project_root, bd_statuses, epic=epic, epic_prefixes=prefixes
    )
    decision: StagingDecision | None = None
    if stage:
        decision = _restage_within_this_commit(
            project_root, result.changed_files, no_export=no_export
        )
    elif not no_export:
        _export_jsonl(project_root)
    _emit_active_sync(result, output_json=output_json, check=False, staging=decision)


# beadloom:component=active-table
def _has_active_table(project_root: Path, epic: str | None) -> bool:
    """True when at least one in-scope ACTIVE.md contains a bead-status table."""
    from beadloom.application.active_table import (
        discover_active_files,
        find_status_column,
    )

    for path in discover_active_files(project_root, epic):
        try:
            lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        except OSError:
            continue
        if find_status_column(lines) is not None:
            return True
    return False


# beadloom:component=active-table
def _active_sync_check(
    project_root: Path,
    bd_statuses: dict[str, str],
    *,
    epic: str | None,
    output_json: bool,
    epic_prefixes: dict[str, str] | None = None,
) -> None:
    """``--check`` mode: detect drift on a throwaway copy, never write; exit 1 on drift."""
    import shutil
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        sandbox = Path(tmp) / "proj"
        src = project_root / ".claude" / "development" / "docs" / "features"
        if src.is_dir():
            shutil.copytree(src, sandbox / ".claude" / "development" / "docs" / "features")
        from beadloom.application.active_table import reconcile_active_tables

        result = _rebased(
            reconcile_active_tables(
                sandbox, bd_statuses, epic=epic, epic_prefixes=epic_prefixes
            ),
            sandbox,
            project_root,
        )
    _emit_active_sync(result, output_json=output_json, check=True)
    if result.drifted_rows or result.is_inert:
        # An inert run exits with the drift code deliberately (BDL-061.84): a run
        # that read rows and resolved none of them compared nothing, and reporting
        # that as a pass is how this mechanism stayed broken for its whole life.
        # A run that resolved SOME rows does not fail on the rest — the unresolved
        # rows are printed, and a permanent failure over an old epic's table is how
        # a channel stops being read.
        sys.exit(1)


# beadloom:component=active-table
def _rebased(
    result: ReconcileResult, sandbox: Path, project_root: Path
) -> ReconcileResult:
    """Name the real files, not the throwaway copy `--check` reconciled.

    `--check` runs over a temporary tree so it can never write, and every path in
    the result therefore pointed inside a directory that is deleted before the
    report is printed. A finding that names a file the reader cannot open is a
    finding nobody acts on.
    """
    from beadloom.application.active_table import ReconcileResult, UnresolvedRow

    def rebase(path: Path) -> Path:
        try:
            return project_root / path.relative_to(sandbox)
        except ValueError:
            return path

    return ReconcileResult(
        changed_files=[rebase(p) for p in result.changed_files],
        drifted_rows=[
            (rebase(p), bead_id, old, new) for (p, bead_id, old, new) in result.drifted_rows
        ],
        rows_read=result.rows_read,
        rows_resolved=result.rows_resolved,
        unresolved_rows=[
            UnresolvedRow(rebase(row.path), row.cell, row.shape, row.reason)
            for row in result.unresolved_rows
        ],
        unlisted_beads=[(rebase(p), bead_id) for (p, bead_id) in result.unlisted_beads],
        beads_named_by_an_unresolved_row=[
            (rebase(p), bead_id, cell)
            for (p, bead_id, cell) in result.beads_named_by_an_unresolved_row
        ],
    )


# beadloom:component=active-table
def _emit_active_sync(
    result: ReconcileResult,
    *,
    output_json: bool,
    check: bool,
    staging: StagingDecision | None = None,
) -> None:
    """Print the reconcile outcome (JSON or human-readable).

    Every form states how many rows it RESOLVED out of how many it read
    (BDL-061.84). Without the denominator, ``already coherent`` is printed both by
    a run in which every row agreed with the tracker and by a run that compared
    nothing at all, and the second is what this command did on this repository.
    """
    if output_json:
        payload = {
            "changed_files": [str(p) for p in result.changed_files],
            "drifted_rows": [
                {"path": str(p), "bead_id": bid, "old": old, "new": new}
                for (p, bid, old, new) in result.drifted_rows
            ],
            "rows_read": result.rows_read,
            "rows_resolved": result.rows_resolved,
            "unresolved_rows": [
                {
                    "path": str(row.path),
                    "cell": row.cell,
                    "shape": row.shape,
                    "reason": row.reason,
                }
                for row in result.unresolved_rows
            ],
            "unresolved_by_shape": result.unresolved_by_shape,
            "unlisted_beads": [
                {"path": str(p), "bead_id": bead_id}
                for (p, bead_id) in result.unlisted_beads
            ],
            "beads_named_by_an_unresolved_row": [
                {"path": str(p), "bead_id": bead_id, "cell": cell}
                for (p, bead_id, cell) in result.beads_named_by_an_unresolved_row
            ],
        }
        if staging is not None:
            payload["staging"] = {
                "staged": list(staging.staged),
                "withheld": list(staging.withheld),
                "scope_unreadable": staging.scope_unreadable,
                "stated": staging.stated,
            }
        click.echo(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    if result.is_inert:
        click.echo(
            f"active-sync: read {result.rows_read} row(s) and resolved NONE against "
            f"bd — nothing was compared, so this is not a coherent table:"
        )
        _echo_unresolved(result)
        _echo_staging(staging)
        return
    click.echo(f"active-sync: resolved {result.rows_resolved} of {result.rows_read} row(s) read.")
    _echo_unresolved(result)
    _echo_named_by_an_unresolved_row(result)
    _echo_unlisted(result)
    if not result.drifted_rows:
        click.echo("active-sync: ACTIVE tables already coherent.")
        _echo_staging(staging)
        return
    verb = "would update" if check else "updated"
    click.echo(f"active-sync: {verb} {len(result.drifted_rows)} row(s):")
    for path, bead_id, old, new in result.drifted_rows:
        click.echo(f"  {path}: {bead_id}  {old!r} -> {new!r}")
    _echo_staging(staging)


#: How many unresolved rows are named before the list states its remainder. An
#: older epic's table can hold dozens, and a wall of them on every run is how a
#: channel stops being read; the COUNT is never truncated.
_UNRESOLVED_SHOWN = 5


# beadloom:component=active-table
def _echo_unresolved(result: ReconcileResult) -> None:
    """Name the rows the reconcile could not map onto a bead, with their reasons.

    The COUNT leads by shape, because a total is a number nobody acts on: on this
    repository the 118 unresolved rows were four different faults with four
    different remedies, reported under one sentence (BDL-UX #210).
    """
    if not result.unresolved_rows:
        return
    by_shape = result.unresolved_by_shape
    named = ", ".join(f"{count} {shape}" for shape, count in sorted(by_shape.items()))
    click.echo(
        f"active-sync: {len(result.unresolved_rows)} row(s) resolved to no bead "
        f"({named}):"
    )
    for row in result.unresolved_rows[:_UNRESOLVED_SHOWN]:
        click.echo(f"  {row.path}: {row.cell!r} — {row.reason}")
    remainder = len(result.unresolved_rows) - _UNRESOLVED_SHOWN
    if remainder > 0:
        click.echo(f"  … and {remainder} more")


# beadloom:component=active-table
def _echo_named_by_an_unresolved_row(result: ReconcileResult) -> None:
    """Name the beads whose row this run read and could not resolve.

    Printed BEFORE the unlisted beads, and separately from them, because the two
    remedies are different and this command used to give the wrong one: a bead a
    row names was reported as having no row, so a reader adding the row it was
    told to add would add a second one (BDL-068 S5, review Major 1). The cell is
    quoted so the reader can find the row; the shape and the remedy for it are in
    the unresolved-rows report above.
    """
    if not result.beads_named_by_an_unresolved_row:
        return
    click.echo(
        f"active-sync: {len(result.beads_named_by_an_unresolved_row)} bead(s) the "
        f"tracker holds have a row this run could not read:"
    )
    shown = result.beads_named_by_an_unresolved_row[:_UNRESOLVED_SHOWN]
    for path, bead_id, cell in shown:
        click.echo(f"  {path}: {bead_id}: the row {cell!r} names it")
    remainder = len(result.beads_named_by_an_unresolved_row) - _UNRESOLVED_SHOWN
    if remainder > 0:
        click.echo(f"  … and {remainder} more")


# beadloom:component=active-table
def _echo_unlisted(result: ReconcileResult) -> None:
    """Name the beads the tracker holds that NO row of a table names.

    Reported and never written: inserting a row into somebody's document is the
    same decision-for-an-agent as adding a path to their commit.
    """
    if not result.unlisted_beads:
        return
    click.echo(
        f"active-sync: {len(result.unlisted_beads)} bead(s) the tracker holds have "
        f"no row in their epic's table:"
    )
    for path, bead_id in result.unlisted_beads[:_UNRESOLVED_SHOWN]:
        click.echo(f"  {path}: {bead_id}")
    remainder = len(result.unlisted_beads) - _UNRESOLVED_SHOWN
    if remainder > 0:
        click.echo(f"  … and {remainder} more")


# beadloom:component=active-table
def _echo_staging(staging: StagingDecision | None) -> None:
    """State what `--stage` staged and what it corrected and did not stage.

    The withheld paths are printed one per line under a fixed `  withheld: `
    prefix so the pre-commit hook can show them without parsing the rest
    (BDL-UX #207).
    """
    if staging is None:
        return
    click.echo(f"active-sync: {staging.stated}.")
    for path in staging.withheld:
        click.echo(f"  withheld: {path}")


# beadloom:domain=doc-sync
def _report_named(rows: list[dict[str, Any]]) -> int:
    """Name every row of *rows* that is not ok and that no attestation can bring current.

    Returns how many it named. Before BDL-UX #395 the attesting modes judged a ref by
    ``stale`` alone, so these rows went unmentioned, or crashed the run (#399).
    """
    named = [r for r in rows if r["status"] != "ok" and not _is_attestable(r)]
    if not named:
        return 0
    click.echo(f"Named and left: {len(named)} row(s) an attestation cannot bring current:")
    for row in named:
        label = _pair_label(row) if row["doc_path"] else f"required section(s) {row['details']}"
        click.echo(f"  {row['ref_id']}: {label} ({row['status']}) — {_why_named(row)}")
    return len(named)


@dataclass(frozen=True)
class _Outcome:
    """What one ref's run did: attested, named and left unclaimed, and whether it wrote."""

    attested: tuple[tuple[str, str], ...] = ()
    named: int = 0
    unclaimed: int = 0
    wrote: bool = False

    def __add__(self, other: _Outcome) -> _Outcome:
        return _Outcome(
            attested=(*self.attested, *other.attested),
            named=self.named + other.named,
            unclaimed=self.unclaimed + other.unclaimed,
            wrote=self.wrote or other.wrote,
        )


def _report_attestation(
    ref_id: str,
    attestation: Attestation,
    *,
    unclaimed: Collection[tuple[str, str]],
    documents: Collection[str] = (),
    nothing: str | None = None,
) -> None:
    """Say what was claimed, pair by pair, and in the same breath what was not.

    Each attested pair is named on a line of its own under the count: ``attested 3
    pair(s)`` naming none hid that a spec file beside the code was one of the three
    (BDL-UX #349). Each document a pair was attested of, and each of *documents* (the
    ones the run named), then gets its population: how many of its pairs were attested
    and how many left as they were, zero included, because a narrowed attestation that
    printed one pair and turned the document's others ok had nothing in its output to
    show it (BDL-UX #372).

    *unclaimed* is the ref's stale and unverified pairs this run did not claim, counted
    whatever their number once something was attested or left. The ref's other pairs are not
    in it: an ok pair has nothing to attest and a named row was named (BDL-UX #395). *nothing* is
    why a run that attested nothing attested nothing, when the caller knows better than
    "no pair is stale or unverified".
    """
    claimed = len(attestation.attested)
    if claimed == 0:
        total = len(attestation.carried)
        # A sibling's unverified pair is left to the attestation of the file that moved.
        own = " by its own file" if unclaimed else ""
        click.echo(
            f"Nothing attested for {ref_id}: {nothing}"
            if nothing is not None
            else f"Nothing to attest for {ref_id}: no pair of its {total} pair(s) is "
            f"stale or unverified{own}."
        )
        _report_documents(attestation, documents)
        if unclaimed:
            _report_unclaimed(unclaimed, attestation.refreshed)
        return
    click.echo(f"Re-baselined {ref_id}: attested {claimed} pair(s).")
    for doc_path, code_path in attestation.attested:
        click.echo(f"  attested: {_pair_label({'doc_path': doc_path, 'code_path': code_path})}")
    _report_documents(attestation, documents)
    _report_unclaimed(unclaimed, attestation.refreshed)


def _report_unclaimed(
    unclaimed: Collection[tuple[str, str]], refreshed: Collection[tuple[str, str]]
) -> None:
    """The ref's stale and unverified pairs this run left, and how many the carry reached.

    A pair given the node's current symbol surface had a sibling verdict the attestation of
    its mover clears, so the way to attest it is offered only for the pairs still waiting.
    """
    if not unclaimed:
        click.echo("  Left unclaimed: 0 pair(s): every stale or unverified pair was attested.")
        return
    given = len(set(unclaimed) & set(refreshed))
    line = (
        f"  Left unclaimed: {len(unclaimed)} stale or unverified pair(s) nobody named — "
        f"their baseline stands"
    )
    if given:
        line += f"; {given} of them given only the node's current symbol surface"
    if len(unclaimed) > given:
        line += (
            ". Use `--pair <doc_path>` per document you have read, or `--all-pairs` to "
            "attest every stale or unverified pair of the ref."
        )
    click.echo(line if line.endswith(".") else f"{line}.")


def _report_documents(attestation: Attestation, named: Collection[str]) -> None:
    """One line per document the run attested a pair of or named: its population.

    The three counts add up to the document's pairs in the ref. A pair given only the
    node's current symbol surface is counted apart from one left as it was, because
    that fact clears its ``sibling_symbols_changed`` verdict; it is printed only when
    there is one, since the other two counts already close the sum without it.
    """
    attested = set(attestation.attested)
    refreshed = set(attestation.refreshed)
    pairs = [*attestation.attested, *attestation.carried]
    documents = sorted({doc for doc, _ in attestation.attested} | set(named))
    for document in documents:
        own = [pair for pair in pairs if pair[0] == document]
        claimed = sum(1 for pair in own if pair in attested)
        given = sum(1 for pair in own if pair in refreshed)
        line = (
            f"  {document}: {claimed} of its {len(own)} pair(s) attested, "
            f"{len(own) - claimed - given} left as they were"
        )
        if given:
            line += f", {given} given only the node's current symbol surface"
        click.echo(line)


def _attest_rows(
    conn: sqlite3.Connection,
    project_root: Path,
    run: SyncRun,
    ref_id: str,
    *,
    pair_docs: tuple[str, ...] = (),
    pair_codes: tuple[str, ...] = (),
    all_pairs: bool = False,
    references: Sequence[Mapping[str, Any]] = (),
) -> _Outcome:
    """``sync-update <ref> --yes``, and each ref of ``--all``: print, attest, name.

    The ref's rows print as ``sync-check`` prints them, and after them *references*, the
    reference rows of the ref's own documents (BDL-UX #447); ``--all`` passes none, because it
    prints the project's drifted ones once, after every ref. The pairs claimed are the
    attestable ones in the scope — every one ``--all-pairs`` names, the ones ``--pair`` and
    ``--code`` name, or by default the ones whose own file stands behind the verdict — and
    only those are written, so a ``missing`` pair writes no row and cannot fail the
    ``NOT NULL`` the index holds a code hash to (BDL-UX #399, ``beadloom-y1ew``). The claim
    is :func:`~beadloom.application.ref_attestation.attest_ref_rows`, the one the MCP
    ``mark_synced`` tool attests through (BDL-UX #403); this function prints it.
    """
    named_pairs: set[tuple[str, str]] | None = None
    if pair_docs or pair_codes:
        named_pairs = _named_pairs(
            conn, ref_id=ref_id, pair_docs=pair_docs, pair_codes=pair_codes
        )
    claim = attest_ref_rows(
        conn, project_root, run, ref_id, named_pairs=named_pairs, all_pairs=all_pairs
    )
    rows = list(claim.rows)
    attestation, unclaimed = claim.attestation, claim.unclaimed

    for line in _row_lines(rows, run):
        click.echo(line)
    for reference in references:
        click.echo(_reference_line(reference))
    nothing = None
    if named_pairs is not None and not named_pairs:
        nothing = "no pair it owns is both on --pair and on --code."
    elif named_pairs is not None:
        nothing = "no pair this run names is stale or unverified."
    _report_attestation(
        ref_id, attestation, unclaimed=unclaimed, documents=pair_docs, nothing=nothing
    )
    named = _report_named(rows)
    return _Outcome(
        attested=attestation.attested,
        named=named,
        unclaimed=len(unclaimed),
        wrote=claim.wrote,
    )


def _attest_interactively(
    conn: sqlite3.Connection,
    project_root: Path,
    run: SyncRun,
    ref_id: str,
    *,
    references: Sequence[Mapping[str, Any]] = (),
) -> _Outcome:
    """``sync-update <ref>``: print the rows, open each document a claim needs, name the rest.

    The documents opened are the ones a run that names no pair claims: their stale and
    unverified pairs, grouped by document. A document the person read is attested pair by
    pair through the one attestation ``--yes`` writes with. *references* are the reference
    rows of the ref's own documents, printed after its pair rows. 'All docs for <ref> are up
    to date.' is printed only when every row of the ref reads ok, each of those included: it
    was printed whenever no row read ``stale``, a missing pair included (BDL-UX #395), and over
    the ref's own document drifted from the surface it watches, whose row was not printed
    (BDL-UX #447). That row names the command that clears the drift. The rule is
    :attr:`ClosingSentence.every_row_ok`, the object the report's closing sentence is decided
    by, so an exempt row withholds this sentence as it withholds the report's 'up to date' of
    every row (BDL-UX #450).
    """
    from beadloom.doc_sync.engine import attest_ref
    from beadloom.infrastructure.doc_roots import resolve_docs_dir

    rows = [r for r in run.rows if r["ref_id"] == ref_id]
    for line in _row_lines(rows, run):
        click.echo(line)
    for reference in references:
        click.echo(_reference_line(reference))
    attestable = [r for r in rows if _is_attestable(r)]
    by_document: dict[str, list[dict[str, Any]]] = {}
    for row in attestable:
        if _claimed_by_default(row):
            by_document.setdefault(str(row["doc_path"]), []).append(row)

    docs_dir = resolve_docs_dir(project_root)
    attested: list[tuple[str, str]] = []
    wrote = False
    for doc_path, pairs in sorted(by_document.items()):
        click.echo(f"\n  Doc: {doc_path}")
        for row in pairs:
            click.echo(f"    {_STATUS_MARKER[row['status']]} {row['code_path']}")
        doc_full_path = project_root / docs_dir / doc_path
        if not doc_full_path.exists():
            click.echo(f"    Warning: {doc_full_path} does not exist, skipping.")
            continue
        if not click.confirm(f"\n  Open {doc_path} in editor?", default=True):
            continue
        click.edit(filename=str(doc_full_path))
        attestation = attest_ref(conn, ref_id, project_root, scope={_pair(r) for r in pairs})
        wrote = True
        click.echo(f"  Synced: {doc_path}")
        for doc, code in attestation.attested:
            click.echo(f"    attested: {_pair_label({'doc_path': doc, 'code_path': code})}")
        attested.extend(attestation.attested)

    named = _report_named(rows)
    population = CheckPopulation(ref_id=ref_id)
    if ClosingSentence.over(rows, references=references, population=population).every_row_ok:
        click.echo(f"All docs for {ref_id} are up to date.")
    return _Outcome(
        attested=tuple(attested),
        named=named,
        unclaimed=len({_pair(r) for r in attestable} - set(attested)),
        wrote=wrote,
    )


def _report_left(
    rows: list[dict[str, Any]],
    attested: Collection[tuple[str, str]],
    *,
    scope: str,
    references: Sequence[Mapping[str, Any]] = (),
) -> None:
    """Re-checked after attesting: name every pair the attestation could reach and did not move.

    BDL-069 Q1. ``sync-update --yes --all`` returned rc 0 and "Marked 2 ref(s) synced (4
    pair(s) total)" over a staleness re-attesting cannot clear, and the operator believed the
    defect fixed. The rows that are neither stale nor unverified were named before the
    attestation; the closing line counts every row, so no sentence here can call the run
    clean beside a pair that blocks the Gate (BDL-UX #395). *scope* is ``"of <ref> "``, or
    empty for ``--all``. *references* are the reference rows of one ref's own documents, which
    the run printed after its pair rows: 'every row reads ok' needs each of them ok too, or it
    stood beside a drifted one (BDL-UX #447). An attestation does not move them, and the row
    names the command that does.
    """
    stale = [r for r in rows if r["status"] == STATUS_STALE and r.get("code_path")]
    unverified = [r for r in rows if r["status"] == STATUS_UNVERIFIED]
    if ClosingSentence.over(rows, references=references).every_row_ok:
        click.echo(f"Re-checked after attesting: every row {scope}reads ok.")
        return
    if stale:
        click.echo(
            f"Still stale after this run: {len(stale)} pair(s) — the verdict on these did "
            f"not move:"
        )
    for r in stale:
        details = r.get("details")
        found = f"{r['reason']}: {details}" if details else str(r["reason"])
        click.echo(f"  {r['ref_id']}: {_pair_label(r)} ({found}) — {_why_left(r, attested)}")
    if unverified:
        click.echo(f"Still unverified after this run: {len(unverified)} pair(s):")
    for r in unverified:
        click.echo(f"  {r['ref_id']}: {_pair_label(r)} ({r['reason']}) — {_why_left(r, attested)}")


def _why_left(row: dict[str, Any], attested: Collection[tuple[str, str]]) -> str:
    """Why an attestation left *row* stale or unverified, in the words that say what clears it.

    Four causes read four ways: a sibling waits for the file that moved, the reason is one
    re-attesting cannot clear, the pair was outside what this run claimed, or it was attested
    and the re-check still found the reason.
    """
    reason = str(row.get("reason", ""))
    if reason == REASON_SIBLING_SYMBOLS_CHANGED:
        return f"{row.get('details') or 'another file of the node'} moved, not this file"
    if row["status"] == STATUS_STALE and not attestation_clears(reason):
        return content_remedy(row)
    if _pair(row) not in attested:
        return (
            f"not claimed by this run; attest it with "
            f"`--pair {row['doc_path']} --code {row['code_path']}`"
        )
    return f"attested by this run, and the re-check still found {reason}"


def _closing_line(
    population: str,
    outcome: _Outcome,
    rows: list[dict[str, Any]],
    run: SyncRun,
    *,
    of_one_ref: bool,
) -> str:
    """The closing line: what the run attested, named and left, then every row by verdict.

    The rows are the ones the re-check read after the run, counted as ``sync-check``'s
    closing line counts them, so 'no pair is still stale' cannot stand beside a pair that
    blocks the Gate (BDL-UX #395). The words are the MCP ``mark_synced`` tool's summary too
    (BDL-UX #403). *of_one_ref* says *rows* are one ref's, so the project's reach is named as
    the project's (BDL-UX #410).
    """
    return closing_line(
        population,
        attested=len(outcome.attested),
        named=outcome.named,
        unclaimed=outcome.unclaimed,
        rows=rows,
        reach=run.reach,
        of_one_ref=of_one_ref,
    )


def _update_ref(
    conn: sqlite3.Connection,
    project_root: Path,
    ref_id: str,
    *,
    interactive: bool,
    pair_docs: tuple[str, ...] = (),
    pair_codes: tuple[str, ...] = (),
    all_pairs: bool = False,
) -> None:
    """``sync-update <ref>``, interactive or ``--yes``: one reader, one formatter, one line."""
    instrument = announce_instrument(project_root)
    run = _read_pairs(conn, project_root)
    if not any(r["ref_id"] == ref_id for r in run.rows):
        _update_reference_doc(conn, project_root, ref_id, interactive=interactive)
        return
    references = _references_spoken_of(
        conn,
        project_root,
        CheckPopulation(ref_id=ref_id),
        [r for r in run.rows if r["ref_id"] == ref_id],
    )
    if interactive:
        outcome = _attest_interactively(conn, project_root, run, ref_id, references=references)
    else:
        outcome = _attest_rows(
            conn,
            project_root,
            run,
            ref_id,
            pair_docs=pair_docs,
            pair_codes=pair_codes,
            all_pairs=all_pairs,
            references=references,
        )
    after = _read_pairs(conn, project_root) if outcome.wrote else run
    rows = [r for r in after.rows if r["ref_id"] == ref_id]
    if outcome.attested:
        _report_left(rows, outcome.attested, scope=f"of {ref_id} ", references=references)
    click.echo(instrument.measured(_closing_line(ref_id, outcome, rows, after, of_one_ref=True)))


def _references_spoken_of(
    conn: sqlite3.Connection,
    project_root: Path,
    population: CheckPopulation,
    rows: Collection[Mapping[str, Any]],
) -> list[Mapping[str, Any]]:
    """The reference rows *population*'s *rows* speak of, read as ``sync-check`` reads them.

    One ref's rows speak of the reference documents that are documents of their own pair rows,
    by :meth:`CheckPopulation.references_of` (BDL-UX #445). ``sync-update <ref>`` printed none
    of them and called the ref's docs up to date over a drifted one (BDL-UX #447). The reader is
    :func:`~beadloom.doc_sync.engine.check_reference_drift`, the one ``sync-check`` reads them
    with, which records each verdict and re-baselines nothing.
    """
    from beadloom.doc_sync.engine import check_reference_drift

    return population.references_of(rows, check_reference_drift(conn, project_root))


def _update_all(conn: sqlite3.Connection, project_root: Path) -> None:
    """``sync-update --all --yes``: every ref holding a row that is not ok, then the references.

    A ref is reached by any row that is not ok, not by ``stale`` alone: a ref whose only bad
    pair was missing was never reached, and the run closed 'no pair is still stale' with that
    pair blocking the Gate (BDL-UX #395). A row about a node kind's sections names no ref, so
    it is named once after the refs and counted as no ref. A reference document is
    re-baselined only when its watched surface moved, and only those are counted.
    """
    from beadloom.doc_sync.engine import check_reference_drift, mark_reference_synced

    instrument = announce_instrument(project_root)
    run = _read_pairs(conn, project_root)
    # A section no document of a node kind carries is a row about the kind, not a ref.
    conventions = [r for r in run.rows if r.get("reason") == REASON_SECTION_NOT_IN_USE]
    selected = sorted(
        {str(r["ref_id"]) for r in run.rows if r["status"] != "ok" and r not in conventions}
    )
    outcome = _Outcome()
    for ref_id in selected:
        outcome += _attest_rows(conn, project_root, run, ref_id)
    if conventions:
        for line in _row_lines(conventions, run):
            click.echo(line)
        outcome += _Outcome(named=_report_named(conventions))

    drifted = [r for r in check_reference_drift(conn, project_root) if r["status"] != "ok"]
    for reference in drifted:
        click.echo(_reference_line(reference))
        mark_reference_synced(conn, str(reference["doc_path"]), project_root)
    if not selected and not conventions:
        click.echo("Every row reads ok: no ref holds a pair to attest or to name.")
    if drifted:
        click.echo(f"Re-baselined {len(drifted)} reference doc(s).")

    after = _read_pairs(conn, project_root) if outcome.wrote else run
    if outcome.attested:
        _report_left(after.rows, outcome.attested, scope="")
    # The rows counted are the project's, so the reach states the same population unlabelled.
    population = f"{len(selected)} ref(s)"
    line = _closing_line(population, outcome, after.rows, after, of_one_ref=False)
    click.echo(instrument.measured(line))


def _update_reference_doc(
    conn: sqlite3.Connection, project_root: Path, doc_path: str, *, interactive: bool
) -> None:
    """A reference document (BDL-057 Layer 2), addressed by its path: its row, then its claim.

    Re-baselined only when its watched surface moved, and in the interactive mode only after
    the person opened it. Both modes re-baselined it unasked and printed no row, whether or
    not the surface had moved (BDL-UX #395).
    """
    from beadloom.doc_sync.engine import describe_reference_doc, mark_reference_synced

    report = describe_reference_doc(conn, doc_path, project_root)
    if report is None:
        suffix = "." if interactive else "; nothing to re-baseline."
        click.echo(f"No sync pairs found for {doc_path}{suffix}")
        return
    click.echo(_reference_line({**report, "watches": ",".join(report["watches"])}))
    if report["status"] == "ok":
        click.echo(
            f"Nothing to re-baseline for reference doc {doc_path}: its watched surface "
            f"has not moved."
        )
        return
    if interactive:
        if not click.confirm(f"\n  Open {doc_path} in editor?", default=True):
            return
        click.edit(filename=str(project_root / doc_path))
    mark_reference_synced(conn, doc_path, project_root)
    click.echo(f"Re-baselined reference doc {doc_path}.")


def _reference_line(reference: Mapping[str, Any]) -> str:
    """A reference document's row: the one wording ``sync-check`` and ``sync-update`` print.

    ``sync-check`` printed ``[warn] … (surface drift: …)`` and ``--check`` printed
    ``[surface drift] … watches …`` for the same document (BDL-UX #395); ``sync-check``'s
    wording is kept, because its drifted row names the command that clears the drift.
    """
    doc_path, watches = reference["doc_path"], reference["watches"]
    if reference["status"] == STATUS_SURFACE_DRIFT:
        return (
            f"  [warn] {doc_path} (surface drift: watches={watches}; run "
            f"`beadloom sync-update {doc_path}`)"
        )
    return f"  [ok] {doc_path} (watches={watches})"


def _named_pairs(
    conn: sqlite3.Connection,
    *,
    ref_id: str,
    pair_docs: tuple[str, ...],
    pair_codes: tuple[str, ...],
) -> set[tuple[str, str]]:
    """Expand ``--pair`` and ``--code`` into the pairs they name.

    **A pair is named by document, by code file, or by both**, and the third
    form is not decoration. A document is the artifact somebody reads, so the
    document is the usual unit of an attestation. But a document paired with
    several code files of one node is a document several people can be changing
    at once: measured on this branch, `domains/doc-sync/README.md` was stale
    against one agent's `engine.py` and another agent's `surface.py` in the same
    run, and claiming the document as a whole would have recorded a reading of a
    change the operator had not seen. Given together the two options intersect,
    which is the only scope that is true in a shared working tree.
    """
    from beadloom.doc_sync.engine import pairs_of_ref

    owned = pairs_of_ref(conn, ref_id)
    _reject_unknown(ref_id, named=pair_docs, known={doc for doc, _ in owned}, side="doc")
    _reject_unknown(
        ref_id, named=pair_codes, known={code for _, code in owned}, side="code"
    )
    return {
        (doc, code)
        for doc, code in owned
        if (not pair_docs or doc in set(pair_docs))
        and (not pair_codes or code in set(pair_codes))
    }


def _reject_unknown(
    ref_id: str, *, named: tuple[str, ...], known: set[str], side: str
) -> None:
    """Refuse a path this ref does not pair, and say which ones it does.

    A typo that silently selected nothing would attest nothing and report
    "nothing to attest", which reads exactly like a ref that needed no work.
    """
    unknown = sorted(set(named) - known)
    if not unknown:
        return
    raise click.UsageError(
        f"{ref_id} has no {side} pair named {', '.join(unknown)}. "
        f"Its {side} paths are: {', '.join(sorted(known)) or '(none)'}."
    )


def _check_only(conn: sqlite3.Connection, project_root: Path, ref_id: str | None) -> None:
    """``sync-update <ref> --check``: the ref's rows as ``sync-check`` prints them; no attestation.

    The rows come from the run ``sync-check`` takes, section requirements included, and are
    printed through its formatter, so ``--check`` names each pair's own verdict and the ref's
    ``incomplete`` document has its row (BDL-UX #394). The reference rows of the ref's own
    documents follow them, as ``sync-check --ref`` prints them: ``--check`` printed none
    (BDL-UX #447). The closing line counts the pair rows by verdict and names the instrument, as
    ``sync-check``'s does.

    Answered before anything that re-baselines: the reference-doc branch used to be reached
    first, so the flag whose whole contract is "tell me, do not change anything" cleared the
    very drift it was asked to describe (BDL-UX #189).
    """
    from beadloom.doc_sync.engine import describe_reference_doc

    instrument = announce_instrument(project_root)
    run = _read_pairs(conn, project_root)
    rows = [r for r in run.rows if r["ref_id"] == ref_id]
    # No row named the ref. The id may instead be a reference doc (BDL-057 Layer 2),
    # addressed by its doc_path, which is described without being re-baselined.
    report = None if rows else describe_reference_doc(conn, ref_id, project_root)
    if report is not None:
        click.echo(_reference_line({**report, "watches": ",".join(report["watches"])}))
        return
    # A ref no pair names counts its zero rows in the line `sync-check --ref` prints for it, from
    # the same population: it printed words of its own, 'No sync pairs found for <ref>.' (#420).
    for line in _row_lines(rows, run):
        click.echo(line)
    population = CheckPopulation(ref_id=ref_id)
    # The ref's own reference documents, as `sync-check --ref` prints them (BDL-UX #447).
    for reference in _references_spoken_of(conn, project_root, population, rows):
        click.echo(_reference_line(reference))
    line = _population_line(rows, run.reach, lead=population.lead, narrowed=population.narrowed)
    click.echo(instrument.measured(line))


@main.command("sync-update")
@click.argument("ref_id", required=False)
@click.option("--check", "check_only", is_flag=True, help="Only show status, don't open editor.")
@click.option(
    "--yes",
    "-y",
    "assume_yes",
    is_flag=True,
    help="Non-interactive: re-baseline freshness without an editor or prompt.",
)
@click.option(
    "--all",
    "all_refs",
    is_flag=True,
    help="With --yes: every ref holding a row that is not ok (for the fixpoint loop).",
)
@click.option(
    "--pair",
    "pair_docs",
    multiple=True,
    metavar="DOC_PATH",
    help="Attest only this document's pairs of the ref (repeatable). Name the "
    "document you actually read — an attestation is the claim that somebody did.",
)
@click.option(
    "--code",
    "pair_codes",
    multiple=True,
    metavar="CODE_PATH",
    help="Narrow --pair to this code file (repeatable). A document paired with "
    "several files can be attested for the one whose change you looked at.",
)
@click.option(
    "--all-pairs",
    "all_pairs",
    is_flag=True,
    help="Attest EVERY stale or unverified pair the ref owns, including documents this "
    "run has no grounds for. The deliberate whole-ref attestation; without it, a pair "
    "whose own file did not move is not claimed.",
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def sync_update(
    ref_id: str | None,
    *,
    check_only: bool,
    assume_yes: bool,
    all_refs: bool,
    pair_docs: tuple[str, ...],
    pair_codes: tuple[str, ...],
    all_pairs: bool,
    project: Path | None,
) -> None:
    """Show sync status and update docs for a ref_id.

    Use --check to only display status without opening an editor.

    Use --yes (-y) for a non-interactive re-baseline (no editor/prompt): records
    that the doc(s) match the code now. Add --all to reach every ref holding a row
    that is not ok in one call (useful for an automated fixpoint loop).

    Every mode prints the ref's rows as sync-check prints them and attests only
    what an attestation can bring current — a stale or an unverified pair. A
    missing, exempt, doc_changed or incomplete row is named with what clears it
    and left. Name a document you have read with --pair, narrow it to one code
    file with --code, or attest every stale or unverified pair with --all-pairs.

    For automated doc updates, use your AI agent (Claude Code, Cursor, etc.)
    with Beadloom's MCP tools (update_node, mark_synced).
    """
    from beadloom.infrastructure.db import open_db

    if all_refs and not assume_yes:
        raise click.UsageError("--all requires --yes (non-interactive only).")
    if all_refs and ref_id is not None:
        raise click.UsageError("--all and an explicit REF_ID are mutually exclusive.")
    if not all_refs and ref_id is None:
        raise click.UsageError("Provide a REF_ID (or use --all with --yes).")
    if (pair_docs or pair_codes) and all_pairs:
        raise click.UsageError(
            "--pair/--code and --all-pairs are mutually exclusive: one names "
            "what you read, the other says you read all of it."
        )
    if (pair_docs or pair_codes or all_pairs) and all_refs:
        raise click.UsageError(
            "--pair/--code and --all-pairs scope ONE ref; --all crosses every "
            "ref that is not ok."
        )
    if (pair_docs or pair_codes or all_pairs) and not assume_yes:
        raise click.UsageError("--pair, --code and --all-pairs require --yes.")

    project_root = project or Path.cwd()
    db_path = project_root / ".beadloom" / "beadloom.db"

    if not db_path.exists():
        click.echo("Error: database not found. Run `beadloom reindex` first.", err=True)
        sys.exit(1)

    conn = open_db(db_path)
    try:
        if all_refs:
            _update_all(conn, project_root)
        elif check_only and not assume_yes:
            _check_only(conn, project_root, ref_id)
        else:
            assert ref_id is not None  # guaranteed by the validation above
            _update_ref(
                conn,
                project_root,
                ref_id,
                interactive=not assume_yes,
                pair_docs=pair_docs,
                pair_codes=pair_codes,
                all_pairs=all_pairs,
            )
    finally:
        conn.close()
