# beadloom:domain=application
# beadloom:feature=ci-gate
"""Unified CI gate orchestrator — the single convergence point (BDL-039 F3).

``run_ci_gate`` composes the existing checkers — reindex, ``lint --strict``,
``sync-check``, ``config-check`` (AgentConfigAsCode), ``doctor`` (graph
integrity), and (when hub exports are given) ``federate --fail-on`` — into ONE
:class:`GateResult` with a single ``ok`` verdict. It is the principle-7 "CI is
the only true enforcement point": identical for Cursor / Claude Code / human
authors.

Two honesty invariants (the Phase-0 lesson):

1. **No silent skip.** Every step records its outcome — ``PASS`` / ``FAIL`` /
   ``SKIP`` — so the report never shows a green that quietly skipped a step.
2. **No short-circuit.** All steps run and ALL findings are collected even after
   an earlier failure, so one run surfaces every problem at once. That includes a
   step that RAISES: each step runs inside the boundary in
   :mod:`beadloom.application.gate_boundary`, so an exception becomes a step that
   reads ``ERROR`` and the steps after it still run (BDL-UX #318).

Findings are projected to the shared agent-actionable shape
(``{kind, rule, severity, locations, why, remediation}``, reused from
:mod:`beadloom.graph.linter`) uniformly across every step, so ``--format json``
/ ``--format github`` are identical regardless of which checker produced them.
This module ORCHESTRATES the existing domain code; it does not reimplement any
checker.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from beadloom.application.gate_base_run import findings_at_base
from beadloom.application.gate_boundary import crashed_clause, derive_bounded, run_bounded
from beadloom.application.gate_coverage import GateCoverage, derive_gate_coverage
from beadloom.application.gate_document_pairs import step_readme_pair
from beadloom.application.gate_issue_log import step_issue_log
from beadloom.application.gate_ownership import (
    BaseFindings,
    GateOwnership,
    derive_gate_ownership,
)
from beadloom.application.gate_step import Finding, GateStep, gate_step_line
from beadloom.application.gate_workflow import workflow_step
from beadloom.application.instrument import Instrument, measure_instrument
from beadloom.application.rooms import RoomCensus, take_census
from beadloom.application.work.policy import workflow_state
from beadloom.doc_sync.declared_docs import count_declared_docs
from beadloom.doc_sync.doc_shape import (
    REASON_MISSING_SECTIONS,
    REASON_SECTION_NOT_IN_USE,
    STATUS_INCOMPLETE,
    SectionConvention,
)
from beadloom.doc_sync.engine import (
    BLOCKING_STATUSES,
    REASON_SIBLING_SYMBOLS_CHANGED,
    STATUS_DOC_CHANGED,
    STATUS_EXEMPT,
    STATUS_MISSING,
    STATUS_OK,
    STATUS_STALE,
    STATUS_UNVERIFIED,
    attestation_clears,
    content_remedy,
)
from beadloom.doc_sync.surface_ledger import SurfaceVerdict, compare_surface, read_ledger
from beadloom.infrastructure.git_activity import activity_history_note
from beadloom.infrastructure.repository import StaleCount
from beadloom.onboarding.flow_config import FLOW_CONFIG_RELPATH, FlowReadError

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Sequence
    from pathlib import Path

    from beadloom.application.doctor import Check
    from beadloom.application.guards.contract import WorkTracker
    from beadloom.application.work.acceptance import GateSource
    from beadloom.doc_sync.audit import AuditFinding, AuditResult
    from beadloom.doc_sync.declarations import Refusal
    from beadloom.doc_sync.doc_quality import QualityFinding
    from beadloom.doc_sync.source_reach import SourceRead


#: Re-exported so the move that lifted the step shape into
#: :mod:`beadloom.application.gate_step` changed no import path. Forty-five
#: modules and test modules name ``beadloom.application.gate`` for these three,
#: and a decomposition that also rewrites its callers is two changes reviewed as
#: one (BDL-069, ``beadloom-rqma.8``).
__all__ = [
    "Finding",
    "GateResult",
    "GateStep",
    "crashed_clause",
    "gate_step_line",
    "run_ci_gate",
]

#: The ``lint`` step's summary when ``rules.yml`` could not be loaded at all.
#: Named rather than spelled twice because that step is the one case where the
#: finding's ``rule`` is this step's own name instead of a rule's, so a reader of
#: the findings has to branch on it (BDL-067 `.6`): ``beadloom init`` prints the
#: loader's complaint here and the rule names everywhere else. Two copies of the
#: string in two modules is exactly how the two would drift apart.
RULES_CONFIG_ERROR = "rules configuration error"

#: The names the three reports derived after the steps are stated under when one of
#: them raises: ``the <name> raised <class>: <message>`` (BDL-083 S1 fix 1).
ROOM_REPORT = "room census"
COVERAGE_REPORT = "coverage report"
OWNERSHIP_REPORT = "ownership report"


def _run_doctor_checks(
    conn: sqlite3.Connection,
    *,
    project_root: Path | None = None,
    source_reads: Sequence[SourceRead] | None = None,
) -> list[Check]:
    """Indirection over :func:`beadloom.application.doctor.run_checks`.

    Defined as a module-level seam so the gate's doctor step reuses the exact
    same integrity checks as ``beadloom doctor`` (no parallel reimplementation),
    while staying patchable in tests.
    """
    from beadloom.application.doctor import run_checks

    return run_checks(conn, project_root=project_root, source_reads=source_reads)


def _run_audit(project_root: Path, conn: sqlite3.Connection) -> AuditResult:
    """Indirection over :func:`beadloom.doc_sync.audit.run_audit`.

    Defined as a module-level seam so the gate's docs-audit step reuses the
    exact same fact-freshness detection as ``beadloom docs audit`` (no parallel
    reimplementation), while staying patchable in tests.
    """
    from beadloom.doc_sync.audit import run_audit

    return run_audit(project_root, conn)


@dataclass
class GateResult:
    """Aggregate of every gate step. ``ok`` only when every step passed."""

    steps: list[GateStep] = field(default_factory=list)
    room: RoomCensus | None = None
    """The room this verdict was taken in, and the declared rooms it did not enter.

    A verdict is true of the room it was taken in. BDL-067 reported "green on
    the tree" nine times from macOS against CI legs that are Ubuntu, and the
    tenth measurement was red on six of them. The census is carried on the
    result rather than printed by one renderer, so all three formats say the
    same thing about one run.

    It is NOT a step, and that is deliberate: a step has a status, and naming
    the room makes no claim that could pass or fail. The verdict is the same
    verdict; it is now answerable. ``None`` means no census was taken, and a
    surface that was not told makes no room claim.
    """

    coverage: GateCoverage | None = None
    """The verifications this project declares that no step of this run performed.

    The room line says which rooms this verdict is true of; this one says which
    verifications it is a verdict about. Neither is a step: naming what was not
    run makes no claim that could pass or fail, and the gate's exit code is
    unchanged by it. ``None`` means nothing derived it, and a surface that was
    not told makes no claim about the suite (BDL-UX #247).
    """

    room_reason: str | None = None
    """Why ``room`` is absent when the census raised, naming the exception.

    Carried beside the census rather than on it: :class:`RoomCensus` is the answer
    ``beadloom rooms`` and the MCP verdict print as well, and a census has no shape for
    "not taken" — its current room is the one field it cannot do without. ``None``
    whenever ``room`` is set, and whenever nothing was asked.
    """

    coverage_reason: str | None = None
    """Why ``coverage`` is absent when its derivation raised, naming the exception.

    Beside the report for the reason ``room_reason`` is: an absent report and a
    present one with nothing in it must not read alike, and "no claim because the
    report raised" is a third answer to "what did this run not do".
    """

    ownership: GateOwnership | None = None
    """Who owns each finding of this run, held against the beads claimed now.

    The third qualification the verdict carries, and not a step either: naming
    the owner of a finding changes no status and no exit code. A finding nobody
    claims is still a finding, and a gate that went green because no bead owned
    a red would be the false green this epic exists to remove.

    ``None`` means no work tracker was supplied to the run, so nothing was
    asked — the same convention ``room`` and ``coverage`` follow, and distinct
    from a report whose ``reason`` says the tracker was asked and did not
    answer. A report that raised is a report with ``reason`` set to the sentence
    naming the exception, because its type already has a reason every surface
    prints.
    """

    instrument: Instrument | None = None
    """The beadloom this run was measured by, and the other copy the project holds.

    BDL-UX #374: the released 9.0.0 on PATH measured this repository's branch for an
    hour and no verdict said so. Carried on the result for the reason ``room`` is, so
    every format names the same instrument; ``None`` means nothing measured it, and a
    surface that was not told makes no claim about it.
    """

    @property
    def ok(self) -> bool:
        """True only if every step passed (honest single verdict)."""
        return all(s.passed for s in self.steps)

    @property
    def findings(self) -> list[Finding]:
        """All findings across every step, in step order."""
        return [f for step in self.steps for f in step.findings]

    @property
    def crashed(self) -> list[GateStep]:
        """The steps that raised instead of reporting, in step order (BDL-UX #318)."""
        return [step for step in self.steps if step.error is not None]


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------


def run_ci_gate(
    project_root: Path,
    *,
    fail_on: set[str] | None,
    hub_exports: list[Path],
    no_reindex: bool,
    performed_elsewhere: tuple[str, ...] = (),
    tracker: WorkTracker | None = None,
    workflow: GateSource | None = None,
) -> GateResult:
    """Run every gate step in order, collecting all findings; never short-circuit.

    Order: (1) reindex unless *no_reindex*; (2) ``lint --strict``;
    (3) ``sync-check``; (4) ``docs-audit`` (fact freshness, blocks on
    ``stale>0``); (5) ``config-check``; (6) ``doctor`` (graph integrity);
    (7) ``federate --fail-on`` when *hub_exports* is non-empty. Returns a
    :class:`GateResult` whose ``ok`` is True only when every step passed.

    *fail_on* is the federate fail-set; ``None`` selects the safe default set
    (``breaking,drift,orphaned_consumer,undeclared_producer``) — the no-false-gate
    verdicts are never included.

    *performed_elsewhere* names verifications the CALLER runs beside the gate,
    in the same vocabulary a step would use. ``complete_bead`` runs the test
    suite itself, and one run must not report the suite as not run while that
    run ran it.

    *workflow* is the host-supplied evidence channel. It forces verification
    even when a proposed change removes the local declaration.

    *tracker* is the read port over the work tracker, supplied by the service
    that runs the gate — the concrete ``bd`` adapter lives in the services layer,
    which this layer must not import. Without it the run makes no ownership claim
    at all, rather than reporting every finding as owned by nobody.
    """
    steps = _gate_steps(
        project_root, fail_on=fail_on, hub_exports=hub_exports, no_reindex=no_reindex
    )
    state = workflow_state(project_root)
    if workflow is not None or state == "required":
        steps.append(
            run_bounded("workflow", lambda: workflow_step(project_root.resolve(), workflow))
        )
    elif state == "migration_required":
        steps.append(
            GateStep(
                name="workflow",
                skipped=True,
                summary="migration_required — local diagnostics only, no workflow acceptance",
            )
        )
    performed = tuple(step.name for step in steps) + performed_elsewhere
    # The three reports below describe the finished run and are derived under the
    # boundary too: one that raises is absent with a reason, and the steps' verdict
    # stands (BDL-083 S1 fix 1).
    room, room_reason = derive_bounded(ROOM_REPORT, lambda: take_census(project_root))
    coverage, coverage_reason = derive_bounded(
        COVERAGE_REPORT, lambda: derive_gate_coverage(project_root, performed=performed)
    )
    result = GateResult(
        steps=steps,
        room=room,
        room_reason=room_reason,
        coverage=coverage,
        coverage_reason=coverage_reason,
        instrument=measure_instrument(project_root),
    )
    if tracker is None:
        return result

    # The same steps over the commit the branch's work starts from, so a finding that
    # held there too is not called the bead's (BDL-UX #400, #457). Federation stays out:
    # its findings name no file and no node, so none is ever attributed.
    def at_base(base: str) -> BaseFindings:
        return findings_at_base(
            project_root,
            base,
            run_steps=lambda root: _gate_steps(
                root, fail_on=fail_on, hub_exports=[], no_reindex=False
            ),
        )

    # Built from the finished result rather than beside the steps: the report is
    # about the findings the run produced, and reading them back off the result
    # is what makes it impossible for it to describe a different set.
    ownership, ownership_reason = derive_bounded(
        OWNERSHIP_REPORT,
        lambda: derive_gate_ownership(
            project_root, findings=result.findings, tracker=tracker, findings_at=at_base
        ),
    )
    result.ownership = GateOwnership(reason=ownership_reason) if ownership is None else ownership
    return result


def _gate_steps(
    project_root: Path,
    *,
    fail_on: set[str] | None,
    hub_exports: list[Path],
    no_reindex: bool,
) -> list[GateStep]:
    """Every step of one run over *project_root*, in order, each under the boundary."""
    # Built in execution order rather than as one literal: `sync-check` needs the
    # index `reindex` writes, and the doc-spaces step needs the excused-pair count
    # `sync-check` measured. Order is behaviour here, not layout. Every step runs
    # through the boundary, which reports a step that raised as ERROR and lets the
    # rest run; the lambdas look each step function up when it is called, which is
    # also what lets a test break one step at a time.
    steps: list[GateStep] = [
        run_bounded("reindex", lambda: _step_reindex(project_root, no_reindex=no_reindex)),
        run_bounded("lint", lambda: lint_step(project_root)),
    ]
    sync = run_bounded("sync-check", lambda: _step_sync_check(project_root))
    steps.append(sync)
    steps.append(run_bounded("docs-audit", lambda: _step_docs_audit(project_root)))
    steps.append(run_bounded("docs-quality", lambda: _step_docs_quality(project_root)))
    steps.append(run_bounded("issue-log", lambda: _step_issue_numbers(project_root)))
    steps.append(run_bounded("readme-pair", lambda: step_readme_pair(project_root)))
    # The excused-pair count travels from the step that produced it, so the two
    # lines of one run cannot say different numbers about one word. A sync-check
    # that crashed measured nothing, and its count is `None`.
    steps.append(
        run_bounded(
            "doc-spaces",
            lambda: _step_doc_spaces(project_root, pairs_excused=sync.pairs_excused),
        )
    )
    steps.append(run_bounded("scope-check", lambda: _step_scope_check(project_root)))
    steps.append(run_bounded("config-check", lambda: _step_config_check(project_root)))
    # The doctor step judges the files the sync-check step read: the index and the tree
    # are the ones that step read, so a second walk would read the same files again.
    steps.append(
        run_bounded(
            "doctor", lambda: _step_doctor(project_root, source_reads=sync.source_reads)
        )
    )
    if hub_exports:
        steps.append(
            run_bounded(
                "federate", lambda: _step_federate(project_root, hub_exports, fail_on)
            )
        )
    return steps


def _step_reindex(project_root: Path, *, no_reindex: bool) -> GateStep:
    """Incremental reindex so the gate runs against current code."""
    if no_reindex:
        return GateStep("reindex", skipped=True, summary="skipped (--no-reindex)")

    from beadloom.application.reindex import incremental_reindex

    result = incremental_reindex(project_root)
    if result.errors:
        findings = [_simple_finding("reindex", "error", e, None) for e in result.errors]
        return GateStep(
            "reindex",
            passed=False,
            findings=findings,
            summary=f"{len(result.errors)} reindex error(s)",
        )
    summary = "up to date" if result.nothing_changed else "reindexed"
    # A shallow clone is named on the step (BDL-078 ``beadloom-btkd.9``); one that
    # does not reach back over the activity window recorded no activity, and a
    # step that could not measure part of what it reports on says WARN.
    history = result.activity_history
    note = activity_history_note(history)
    if note:
        summary = f"{summary}; activity {note}"
    unmeasured = history is not None and not history.measurable
    return GateStep("reindex", summary=summary, not_verified=unmeasured)


def lint_step(project_root: Path) -> GateStep:
    """``lint --strict`` — boundary rules at error severity.

    Public, unlike its sibling steps, because ``beadloom init`` calls it to check
    the graph it has just written before it reports success (BDL-067 `.2`). The
    alternative — restating ``passed = not result.has_errors`` at the init site —
    is a second copy of the Gate's verdict, and the defect this closes
    (BDL-UX #192) is precisely two halves of one command disagreeing about
    whether a tree is green. Sharing the function makes that disagreement
    unrepresentable rather than merely unlikely.
    """
    from beadloom.graph.linter import (
        LintError,
        _finding,
        _population_note,
        _suppressed_note,
    )
    from beadloom.graph.linter import lint as run_lint

    try:
        # reindex already ran (or was intentionally skipped); do not redo it.
        result = run_lint(project_root)
    except LintError as exc:
        return GateStep(
            "lint",
            passed=False,
            findings=[_simple_finding("lint", "error", str(exc), None)],
            summary=RULES_CONFIG_ERROR,
        )
    from beadloom.graph.rules import INFO_SEVERITY

    findings = [_finding(v) for v in result.violations]
    passed = not result.has_errors
    statements = sum(1 for v in result.violations if v.severity == INFO_SEVERITY)
    # The suppressed-crossing and population clauses come from the linter's own
    # formatter rather than being restated here, so the Gate line cannot drift
    # from the command it summarises. The first is absent when nothing was
    # excused, so the everyday green line keeps its shape; the second is present
    # at full reach as well, because a population is the denominator of the
    # counts beside it and `16 of 362` and `362 of 362` read alike when neither
    # is printed (BDL-070 A4). The OTHER counter needs no clause: an inert rule
    # always emits a finding, so `rules_inert > 0` already flips this summary to
    # the "0 error(s), N warning(s)" branch (BDL-061.48/.49). A statement at info
    # is neither an error nor a warning and is still a finding, so it is counted
    # when there is one; otherwise a lint of statements alone read
    # "0 error(s), 0 warning(s)" above the findings it printed (S1R Minor 5).
    info_note = f", {statements} statement(s) at info" if statements else ""
    summary = (
        (
            f"{result.error_count} error(s), {result.warning_count} warning(s){info_note}"
            if result.violations
            else f"{result.rules_evaluated} rules, 0 violations"
        )
        + _suppressed_note(result)
        + _population_note(result)
    )
    return GateStep("lint", passed=passed, findings=findings, summary=summary)


def _step_sync_check(project_root: Path) -> GateStep:
    """``sync-check`` — doc<->code freshness; stale pairs fail the gate."""
    from beadloom.application.doc_shape import section_requirements
    from beadloom.doc_sync.engine import run_sync_check
    from beadloom.infrastructure.db import connection

    db_path = project_root / ".beadloom" / "beadloom.db"
    if not db_path.exists():
        return GateStep(
            "sync-check",
            passed=False,
            findings=[
                _simple_finding(
                    "sync-check",
                    "error",
                    "database not found",
                    "run `beadloom reindex` first",
                )
            ],
            summary="database missing",
        )
    with connection(db_path) as conn:
        run = run_sync_check(
            conn,
            project_root=project_root,
            section_requirements=section_requirements(project_root),
        )
        declared_docs = count_declared_docs(conn)
    results = run.rows

    pairs = [r for r in results if r.get("code_path")]
    blocking = [r for r in results if r.get("status") in BLOCKING_STATUSES]
    unverified = [r for r in results if r.get("status") == STATUS_UNVERIFIED]
    incomplete = [r for r in results if r.get("status") == STATUS_INCOMPLETE]
    surface = compare_surface(
        read_ledger(project_root),
        declared_pairs=len(pairs),
        declared_docs=declared_docs,
        pairs=[(str(r["doc_path"]), str(r["code_path"])) for r in pairs],
    )

    findings = [_sync_finding(r) for r in blocking]
    findings.extend(_sync_unverified_finding(r) for r in unverified)
    findings.extend(_sync_shape_finding(r) for r in incomplete)
    if surface.shrank:
        findings.append(_surface_finding(surface.message))

    return GateStep(
        "sync-check",
        passed=not blocking,
        not_verified=bool(unverified) or surface.shrank,
        findings=findings,
        summary=_sync_summary(results, unverified, surface),
        pairs_excused=sum(1 for r in results if r.get("status") == STATUS_EXEMPT),
        source_reads=run.reads,
    )


def _sync_shape_finding(row: dict[str, object]) -> Finding:
    """A document that lost its shape — reported, and never blocking.

    Two reasons read differently and must not be collapsed: a document missing
    sections its PEERS carry is an outlier the author can fix, while a required
    section no document of its kind uses is a statement about the project's
    convention and is fixed in the template, not in seventy files.
    """
    doc_path = str(row.get("doc_path", ""))
    ref_id = str(row.get("ref_id", ""))
    details = str(row.get("details", ""))
    locations: list[Finding] = [{"file": doc_path}] if doc_path else []
    if str(row.get("reason")) == REASON_SECTION_NOT_IN_USE:
        return {
            "kind": "sync-check",
            "rule": REASON_SECTION_NOT_IN_USE,
            "severity": "warning",
            "node": ref_id,
            "locations": [],
            "why": (
                f"required section(s) {details} — not carried by a majority of "
                f"{ref_id}, so this is a statement about the convention and no "
                f"document is reported for them"
            ),
            "remediation": (
                "drop the section from the doc template, or add it to the "
                "project layer in .beadloom/flow/docs/ if it belongs there"
            ),
        }
    return {
        "kind": "sync-check",
        "rule": REASON_MISSING_SECTIONS,
        "severity": "warning",
        "node": ref_id,
        "locations": locations,
        "why": (f"{ref_id}: the document is missing section(s) its peers carry — {details}"),
        "remediation": f"add the section(s) to {doc_path or 'the document'}",
    }


def _sync_summary(
    results: list[dict[str, object]],
    unverified: list[dict[str, object]],
    surface: SurfaceVerdict,
) -> str:
    """The sync-check line, which must never print a count that means nothing.

    It says how many pairs were CHECKED and found fresh, how many could not be
    checked at all, how many were EXCUSED and on what declaration, and — when
    the recorded declared surface moved — that it moved. A bare ``N pair(s)
    fresh`` was true of a run in which six pairs had just been deleted (BDL-UX
    #174) and of a run that could not detect staleness at all (BDL-UX #175); the
    ``exempt`` verdict, added after this docstring was written, reintroduced
    exactly that shape until `beadloom-mr2l.76` (measured: 326 of 330 pair(s)
    fresh became "326 pair(s) fresh" when a declaration excused four).
    """
    missing = [r for r in results if r.get("status") == STATUS_MISSING]
    stale = [r for r in results if r.get("status") == STATUS_STALE]
    suffix = (
        _excused_clause(results)
        + _doc_changed_clause(results)
        + (f"; {surface.headline}" if surface.headline else "")
    )
    if missing or stale:
        parts = []
        if missing:
            parts.append(f"{len(missing)} missing doc(s)/code file(s)")
        if stale:
            # Pairs, not documents: two code files of one package give two stale
            # pairs over ONE document, and "2 stale doc(s)" named a population
            # that did not exist (BDL-069 Q3). The sentence is built by the count
            # itself, so this surface cannot drift from the others.
            parts.append(StaleCount.of_pairs(len(stale), recorded=False).phrase)
        # The surface headline rides along HERE too: a run that deleted a doc is
        # precisely the run whose count fell, and suppressing the number in
        # favour of the failure would discard the signal again.
        return ", ".join(parts) + suffix
    fresh = [r for r in results if r.get("status") == STATUS_OK]
    summary = f"{len(fresh)} pair(s) fresh"
    if unverified:
        summary += f", {len(unverified)} NOT VERIFIED (no baseline — index rebuilt)"
    return summary + suffix


def _doc_changed_clause(results: list[dict[str, object]]) -> str:
    """How many pairs read ``doc_changed``, and what records them (BDL-UX #392).

    Neither fresh nor stale, so neither count above holds them, and a line that left them
    out would state a population short of the one the check judged. Empty when there is
    none, which is every Gate run that reindexed first.
    """
    changed = sum(1 for r in results if r.get("status") == STATUS_DOC_CHANGED)
    if not changed:
        return ""
    return (
        f", {changed} pair(s) whose document changed after the index "
        f"(`beadloom reindex` records it)"
    )


def _excused_clause(results: list[dict[str, object]]) -> str:
    """How many pairs a declaration excused, and what it was declared with.

    Empty when nothing was excused, so a project that declares no exemption
    keeps the line it had. A skip is a first-class outcome and always says why,
    so the declared reason the row carries travels into the line rather than
    being left in ``--json`` for somebody to look up.
    """
    excused = [r for r in results if r.get("status") == STATUS_EXEMPT]
    if not excused:
        return ""
    reasons = {str(r.get("details", "")).strip() for r in excused}
    reasons.discard("")
    stated = f" — {sorted(reasons)[0]}" if len(reasons) == 1 else ""
    return f", {len(excused)} exempt{stated}"


def _step_docs_audit(project_root: Path) -> GateStep:
    """``docs audit`` — numeric/version fact freshness; blocks on ``stale>0``.

    Reuses :func:`beadloom.doc_sync.audit.run_audit` (the exact path
    ``beadloom docs audit`` calls — no reimplementation) and fails the step when
    any documentation mention disagrees with a ground-truth fact. The audit's
    false-positive masking + per-fact tolerances already keep this honest.
    """
    from beadloom.infrastructure.db import connection

    db_path = project_root / ".beadloom" / "beadloom.db"
    if not db_path.exists():
        return GateStep(
            "docs-audit",
            passed=False,
            findings=[
                _simple_finding(
                    "docs-audit",
                    "error",
                    "database not found",
                    "run `beadloom reindex` first",
                )
            ],
            summary="database missing",
        )
    with connection(db_path) as conn:
        result = _run_audit(project_root, conn)

    stale = [f for f in result.findings if f.status == "stale"]
    findings = [_audit_finding(f) for f in stale]
    return GateStep(
        "docs-audit",
        passed=not stale,
        findings=findings,
        summary=_audit_summary(result, stale),
    )


def _audit_summary(result: AuditResult, stale: list[AuditFinding]) -> str:
    """The docs-audit line, which must say what it COVERED, not only what it found.

    ``13 mention(s) fresh`` was measured to be thirteen restatements of one of
    NINE declared facts: the line reported the checker's activity and read as a
    verdict on the docs (BDL-UX #173). It now carries the declared surface, so a
    reader can see that a green audit checked two facts of nine.

    Coverage does not fail or WARN the step, deliberately. Silence in the docs
    about a fact is not a defect in the code, and a WARN every project would
    carry on every run would spend the channel ``sync-check`` needs for a real
    missing baseline. The number is on the line everybody reads, and
    ``docs audit --fail-if unverified>N`` is there for a project that wants it
    enforced.
    """
    declared = len(result.facts)
    unverified = result.unverified_facts
    head = f"{len(stale)} stale fact(s)" if stale else f"{len(result.findings)} mention(s) fresh"
    coverage = f"{declared - len(unverified)}/{declared} declared fact(s) verified"
    if unverified:
        coverage += f", NOT VERIFIED: {', '.join(unverified)}"
    if result.not_applicable:
        # A fact the registry declined leaves the denominator, and a denominator
        # that shrinks in silence is the defect this line exists to prevent:
        # measured in-process on this repository, an unregistered CLI surface
        # turned 3/9 into 3/8 with nothing naming the fact that left.
        names = ", ".join(sorted(result.not_applicable))
        coverage += (
            f", NOT APPLICABLE to this project: {names} (`beadloom docs audit` states the reason)"
        )
    if result.unjudged:
        # A token whose subject the environment could not confirm here is
        # exempt for a reason that belongs to the DIRECTORY, not to the rule:
        # in a clean room `git 2.49.0` was judged against this project and
        # reddened every Gate run taken there (BDL-UX #266). Naming it on this
        # line is what stops the repair from being a silencer.
        subjects = ", ".join(sorted({str(mention.subject) for mention in result.unjudged}))
        coverage += (
            f", COULD NOT JUDGE {len(result.unjudged)} version token(s)"
            f" naming {subjects} — unconfirmed here"
            " (`beadloom docs audit` states the reason)"
        )
    return f"{head}; {coverage}"


def _step_docs_quality(project_root: Path) -> GateStep:
    """``docs quality`` — every planning-document check; reports, never blocks.

    ``passed=True`` unconditionally and deliberately: every check here ships as
    ``warn``, so a project whose documents predate them does not go red on
    upgrade. ``not_verified`` carries the honest half — a check that found no
    document with anything to read, a whole document KIND no check enters, or a
    document nobody could decode has verified nothing and must not be counted as
    a pass (BDL-UX #173).

    The kind clause is the one the check count cannot supply.
    ``checks_that_read_nothing`` is a global OR over the corpus and goes silent
    the moment one document carries one row, so on this repository it was ``()``
    while 56 of 243 documents were in a kind no content check enters (review
    BDL-061.15 M2).
    """
    from beadloom.application.doc_shape import (
        planning_document_globs,
        planning_documents,
    )
    from beadloom.application.planning_report import CHECK_NAMES, planning_report

    documents = planning_documents(project_root)
    if not documents:
        globs = ", ".join(planning_document_globs(project_root))
        return GateStep(
            "docs-quality",
            skipped=True,
            summary=f"skipped — no planning document matches {globs}",
        )
    report = planning_report(documents, project_root=project_root)
    all_findings = report.findings
    findings = [_doc_quality_finding(f) for f in all_findings]
    findings.extend(_convention_finding(c) for c in report.structure.conventions)
    blind = report.checks_that_read_nothing
    # A whole document kind no check enters is a population never ENTERED, which
    # the global OR above structurally cannot see.
    unread_kinds = report.quality.kinds_that_read_nothing
    counts = ", ".join(
        f"{name} {sum(1 for f in all_findings if f.check == name)}"
        for name in CHECK_NAMES
        if any(f.check == name for f in all_findings)
    )
    summary = f"{report.documents} document(s) read"
    if counts:
        summary += f"; {counts}"
    if blind:
        summary += f"; NOT CHECKED: {', '.join(blind)}"
    if unread_kinds:
        summary += f"; NO CHECK READS: {', '.join(unread_kinds)}"
    if report.quality.unclassified:
        # A table `decision-reason` could not place is a population it did NOT
        # enter, and the finding count cannot show it (BDL-UX #213). It sets
        # `not_verified` for the reason the three states above do — the rows
        # were read and judged by nothing, and *unverifiable is not clean* —
        # and it cannot redden anyone: this step is `passed` unconditionally.
        rows = sum(t.rows for t in report.quality.unclassified)
        summary += f"; NOT CLASSIFIED: {len(report.quality.unclassified)} table(s), {rows} row(s)"
    if report.quality.unreadable:
        summary += f"; UNREADABLE: {len(report.quality.unreadable)}"
    return GateStep(
        "docs-quality",
        passed=True,
        not_verified=bool(
            blind or unread_kinds or report.quality.unclassified or report.quality.unreadable
        ),
        findings=findings,
        summary=summary,
    )


def _convention_finding(convention: SectionConvention) -> Finding:
    """A required section below the majority: one statement about the KIND.

    Located at no file on purpose. It is a fact about the project's convention
    and is fixed in the document template, not in the documents — reporting it
    against each of them would invert the finding, which is the shape
    ``section_not_in_use`` already reports for generated documentation.
    """
    return {
        "kind": "docs-quality",
        "rule": "section-not-in-use",
        "severity": "warning",
        "locations": [],
        "why": (
            f"required section {convention.section!r} "
            f"is carried by {convention.ratio} "
            f"{convention.kind} document(s), so this is a statement about the "
            "convention and no document is reported for it"
        ),
        "remediation": (
            "add the section to the documents of this kind as they are revised, "
            "or drop it from the document template if it does not belong there"
        ),
    }


def _step_issue_numbers(project_root: Path) -> GateStep:
    """``issue-number check`` — the leg is :mod:`beadloom.application.gate_issue_log`.

    The step reads the report here and hands it to the function the
    ``issue-number check`` command also takes its exit code from, so the two
    surfaces give one verdict about one log (BDL-UX #331).
    """
    from beadloom.doc_sync.issue_numbers import check_issue_numbers

    return step_issue_log(check_issue_numbers(project_root))


def _step_doc_spaces(project_root: Path, *, pairs_excused: int | None = None) -> GateStep:
    """``docs spaces`` — the TO-BE -> AS-IS relation; reports, never blocks.

    ``passed=True`` unconditionally and deliberately, like its sibling above: the
    check ships as ``warn`` so a project whose planning documents predate it does
    not go red on upgrade.

    ``not_verified`` carries the honest half, and here it has three causes rather
    than one. No tracker readable means no epic could be shown to have closed
    beads; no epic declaring a node means the relation had nothing to relate; and
    epics that declare nothing are a denominator that left without saying so.
    Each is a way for this step to print no findings while having checked
    nothing, which is the vacuity `.48` and `.68` exist to make visible.

    The tracker is read from the committed ``.beads/issues.jsonl`` export rather
    than from a ``bd`` subprocess: the gate must give the same answer in a fresh
    CI checkout with no tracker installed, and a check whose result depends on
    what is on the runner is not a gate.
    """
    from beadloom.application.doc_spaces import (
        describe_unresolved,
        read_tracker_export,
        spaces_report,
    )
    from beadloom.infrastructure.db import open_db

    db_path = project_root / ".beadloom" / "beadloom.db"
    if not db_path.is_file():
        return GateStep(
            "doc-spaces",
            skipped=True,
            summary="skipped — no index at .beadloom/beadloom.db",
        )
    tracker = read_tracker_export(project_root)
    beads = tracker.statuses
    conn = open_db(db_path)
    report = spaces_report(
        conn,
        project_root,
        beads=beads,
        tracker_source=tracker.source,
        pairs_excused=pairs_excused,
    )
    if not report.populations.get("to_be"):
        # A named SKIP, never a silent pass: a project with no TO-BE document has
        # no intent recorded anywhere, so there is nothing this step could hold
        # against reality and saying "PASS" would claim otherwise.
        from beadloom.infrastructure.doc_roots import SPACE_TO_BE, resolve_doc_spaces

        roots = ", ".join(resolve_doc_spaces(project_root).roots.get(SPACE_TO_BE, ()))
        return GateStep(
            "doc-spaces",
            skipped=True,
            summary=f"skipped — no TO-BE document matches {roots or '(no root declared)'}",
        )
    findings = [_doc_space_finding(f) for f in report.findings]
    populations = ", ".join(
        f"{space} {report.populations.get(space, 0)}" for space in ("to_be", "as_is", "working")
    )
    summary = (
        f"{populations}; {report.refs_checked} node declaration(s) from "
        f"{report.epics_with_closed_beads} of {report.epics} epic(s) with closed "
        f"beads held against the AS-IS space"
    )
    not_verified = False
    if beads is None:
        summary += "; NOT CHECKED: no tracker export was readable"
        not_verified = True
    else:
        summary += f"; tracker read from {tracker.source}"
        if not report.relation_checked:
            summary += "; NOT CHECKED: no epic with closed beads declared a node"
            not_verified = True
    if report.epics_declaring_nothing:
        summary += (
            f"; NOT CHECKED: {report.epics_declaring_nothing} epic(s) declare no node"
            + describe_unresolved(report.unresolved_reasons)
        )
        not_verified = True
    if report.epics_unknown_to_tracker:
        # Its own channel, and not `not_verified` alone: that boolean was
        # already True here for an unrelated reason, so a saturated signal
        # carried no information about an epic the export had lost (`.74`).
        summary += (
            f"; NOT CHECKED: {len(report.epics_unknown_to_tracker)} epic(s) the "
            f"tracker does not name ({_named(report.epics_unknown_to_tracker)})"
        )
        not_verified = True
    if report.working_exempt:
        # Two populations, two names. "N WORKING document(s) exempt" beside a
        # sync-check line whose own excused count was 0 was one word standing
        # for both, and a reader took the number that was not the pairs.
        summary += f"; {report.working_documents} WORKING document(s) in the exempt space"
        if report.pairs_excused is not None:
            summary += f", {report.pairs_excused} sync pair(s) excused"
        if report.working_reach:
            summary += "; the declaration reaches " + ", ".join(
                f"{label} ({n})" for label, n in report.working_reach.items()
            )
    if report.documents_outside_declared_root:
        summary += (
            f"; {len(report.documents_outside_declared_root)} document(s) placed "
            f"by kind outside their space's declared roots"
        )
    return GateStep(
        "doc-spaces",
        passed=True,
        not_verified=not_verified,
        findings=findings,
        summary=summary,
    )


def _named(keys: tuple[str, ...], limit: int = 5) -> str:
    """Up to *limit* keys by name, then how many more there were.

    A count alone cannot be acted on and a list of sixty cannot be read; the
    full list is in the report and in ``docs spaces --json``.
    """
    if len(keys) <= limit:
        return ", ".join(keys)
    return f"{', '.join(keys[:limit])} and {len(keys) - limit} more"


def _doc_space_finding(finding: object) -> Finding:
    """Project a :class:`SpaceFinding` onto the shared finding shape."""
    return {
        "kind": "doc-spaces",
        "rule": finding.rule,  # type: ignore[attr-defined]
        "severity": "warning",
        "locations": [
            {
                "file": finding.path,  # type: ignore[attr-defined]
                "line": finding.line,  # type: ignore[attr-defined]
            }
        ],
        "why": finding.why,  # type: ignore[attr-defined]
        "remediation": finding.remediation,  # type: ignore[attr-defined]
    }


def _doc_quality_finding(finding: object) -> Finding:
    """Project a :class:`QualityFinding` onto the shared finding shape."""
    return {
        "kind": "docs-quality",
        "rule": finding.check,  # type: ignore[attr-defined]
        "severity": "warning",
        "locations": [
            {
                "file": finding.path,  # type: ignore[attr-defined]
                "line": finding.line,  # type: ignore[attr-defined]
            }
        ],
        "why": f"{finding.why}: {finding.excerpt}",  # type: ignore[attr-defined]
        "remediation": finding.remediation,  # type: ignore[attr-defined]
    }


def _step_scope_check(project_root: Path) -> GateStep:
    """``scope-check`` — did this branch leave the axes its work item declared?

    Branch-scoped rather than tree-scoped, and that is the whole point: the tree
    is shared by several agents, so judging it would fail one agent's push on a
    neighbour's edit, while ``<base>...HEAD`` is exactly what the pull request
    contains and what the approval was spent on. The pre-commit hook asks the
    same question of one commit; this asks it of the branch, so a commit made
    through a hook nobody re-installed is still caught before the push. The base
    is :func:`~beadloom.application.scope_base.scope_base`'s — the merge-base with
    the branch this one was cut from, else the trunk — and the summary names it
    with the count of files it attributed to the parent branch (BDL-UX #330).

    ``passed=True`` unconditionally, like its two siblings above: the check ships
    as ``warn`` so a project whose work items predate ``## Axes`` does not go red
    on upgrade. A run that found no branch, no work item, no index or no section
    is reported as SKIPPED with its reason — never as a pass.

    Measured on this repository before it was wired: silent over the 36 owned
    paths of ``features/BDL-068`` against ``origin/main``, and red on
    ``a4738b7c`` — another work item's landed commit — for
    ``src/beadloom/graph/linter.py``.
    """
    from beadloom.application.declared_scope import scope_check
    from beadloom.application.scope_base import scope_base

    run = scope_check(project_root, base=scope_base(project_root))
    if not run.checked:
        return GateStep("scope-check", skipped=True, summary=f"skipped — {run.reason}")
    findings = [_scope_finding(finding) for finding in run.verdict.findings]
    summary = (
        f"{len(findings)} path(s) outside the axes {run.work_item} declares "
        f"({run.document}); {run.verdict.judged} judged, "
        f"{run.verdict.unowned} owned by no node"
    )
    if run.verdict.undecided:
        summary += f", {run.verdict.undecided} declared row(s) nobody decided"
    # What the paths were judged AGAINST, zero included (BDL-UX #316): a summary that
    # names only the paths reads the same over an approval of 486 rows and of none.
    summary += f"; axes read: {run.verdict.axes_read()}"
    if run.base is not None:
        summary += f"; against {run.base.describe()}"
    if not run.verdict.judged:
        # Nothing this branch changed belongs to a node, so the comparison ran
        # over an empty population. PASS would claim it checked something.
        return GateStep(
            "scope-check",
            skipped=True,
            summary=f"skipped — {summary}, so nothing was compared",
        )
    return GateStep(
        "scope-check",
        passed=True,
        findings=findings,
        summary=summary,
    )


def _scope_finding(finding: QualityFinding) -> Finding:
    """One ``scope-check`` finding in the shared shape.

    Typed rather than projected through ``object``: this step's findings have
    one origin, and the ``# type: ignore`` its neighbours carry buys nothing
    where the type is already importable.
    """
    return {
        "kind": "scope-check",
        "rule": finding.check,
        "severity": "warning",
        "locations": [{"file": finding.path, "line": finding.line}],
        "why": f"{finding.why}: {finding.excerpt}",
        "remediation": finding.remediation,
    }


def _step_config_check(project_root: Path) -> GateStep:
    """``config-check`` (AgentConfigAsCode) — generated agent-config freshness."""
    from beadloom.application.mutation_scope import check_mutation_scope
    from beadloom.infrastructure.db import connection
    from beadloom.onboarding import check_config_drift, claude_md_comparison

    # The declared mutation SCOPE rides with config-check because it is the same
    # subject — a flow declaration checked against the project it describes —
    # and because Beadloom owns no mutation runner to hang a step on (Q5). It is
    # computed BEFORE the database guard: a declaration is checkable against the
    # tree whether or not the index was built, and dropping it on a missing
    # database would make the finding disappear exactly when it is least likely
    # to be noticed.
    try:
        scope_findings = check_mutation_scope(project_root)
    except FlowReadError as exc:
        file = FLOW_CONFIG_RELPATH.as_posix()
        return GateStep(
            "config-check",
            passed=False,
            findings=[_config_finding(file, exc.reason, line=exc.line)],
            summary=f"Cannot read {file}",
        )
    scope = [_mutation_scope_finding(f) for f in scope_findings]

    db_path = project_root / ".beadloom" / "beadloom.db"
    if not db_path.exists():
        # Guard mirrored from the sibling steps. Without it ``connection``
        # CREATES an empty database, so a later step that only checks for the
        # file's existence found one with no tables and crashed — a gate step
        # manufacturing the state the next step reads (BDL-UX #147's shape).
        return GateStep(
            "config-check",
            passed=False,
            findings=[
                _simple_finding(
                    "config-check",
                    "error",
                    "database not found",
                    "run `beadloom reindex` first",
                ),
                *scope,
            ],
            summary="database missing",
        )
    with connection(db_path) as conn:
        drifts = check_config_drift(project_root, conn)

    findings = [_config_finding(d.file, d.reason, d.severity, d.remediation) for d in drifts]
    findings.extend(scope)
    # The portal's `site:` block (BDL-076 B1) rides here for the reason the
    # mutation scope does: a declaration checked against the project, with no
    # step of its own. It blocks, because a value `docs site` cannot use stops
    # `docs site`, and no project declared the block before it existed.
    site = _site_config_findings(project_root)
    findings.extend(site)
    # The `activity:` block (BDL-078 `beadloom-btkd.1`) blocks for the same
    # reason: a mistyped key counts every generated line as work without a word.
    activity = _activity_setting_findings(project_root)
    findings.extend(activity)
    # The `imports:` block (BDL-080 `beadloom-cwzc`) blocks for the same reason: a
    # mistyped folder leaves every import under the alias unresolved without a word.
    imports = _import_alias_findings(project_root)
    findings.extend(imports)
    blocking = [d for d in drifts if d.severity == "error"]
    warned = len(drifts) - len(blocking) + len(scope)
    passed = not blocking and not site and not activity and not imports
    # Three states, three summaries. `agent-config in sync` printed over a
    # reported-but-non-blocking finding is the shape BDL-061 S2b spent itself on.
    if site or activity or imports:
        unusable = [
            f"{len(found)} unusable `{block}:` value(s)"
            for block, found in (("site", site), ("activity", activity), ("imports", imports))
            if found
        ]
        summary = " + ".join(unusable)
        if blocking:
            summary += f" + {len(blocking)} drifted artifact(s)"
        if warned:
            summary += f" + {warned} warning(s)"
    elif blocking:
        summary = f"{len(blocking)} drifted artifact(s)"
        if warned:
            summary += f" + {warned} warning(s)"
    elif warned:
        summary = f"no blocking drift; {warned} artifact(s) reported (warn)"
    else:
        summary = "agent-config in sync"
    # What the `CLAUDE.md` body was compared against, named in the verdict line on
    # every run: a room, a worktree and the checkout of the same files give one
    # verdict, and a reader can see that they compared one thing (BDL-UX #334).
    comparison = claude_md_comparison(project_root)
    if comparison is not None:
        summary += f"; {comparison.describe()}"
    return GateStep("config-check", passed=passed, findings=findings, summary=summary)


def _step_doctor(
    project_root: Path, *, source_reads: Sequence[SourceRead] | None = None
) -> GateStep:
    """``doctor`` — graph/data integrity. Only ERROR-severity checks fail the gate.

    *source_reads* are what this run's sync-check step read, which the source-coverage
    check judges instead of walking the scan paths again; ``None`` walks them.

    Reuses :func:`beadloom.application.doctor.run_checks` (the exact path
    ``beadloom doctor`` calls — no reimplementation). WARNING/INFO/OK checks are
    advisory and never block the build (no false gate): the clean Beadloom repo
    carries non-error advisories and MUST still exit 0.
    """
    from beadloom.application.doctor import Severity, doctor_summary
    from beadloom.infrastructure.db import connection

    db_path = project_root / ".beadloom" / "beadloom.db"
    if not db_path.exists():
        return GateStep(
            "doctor",
            passed=False,
            findings=[
                _simple_finding(
                    "doctor", "error", "database not found", "run `beadloom reindex` first"
                )
            ],
            summary="database missing",
        )
    with connection(db_path) as conn:
        checks = _run_doctor_checks(
            conn, project_root=project_root, source_reads=source_reads
        )

    errors = [c for c in checks if c.severity is Severity.ERROR]
    findings = [_doctor_finding(c) for c in errors]
    return GateStep(
        "doctor", passed=not errors, findings=findings, summary=doctor_summary(checks)
    )


def _step_federate(
    project_root: Path, hub_exports: list[Path], fail_on: set[str] | None
) -> GateStep:
    """``federate --fail-on`` — the cross-service landscape gate (optional)."""
    import json

    from beadloom.graph.federation import (
        SAFE_DEFAULT_FAIL_ON,
        aggregate_exports,
        gate_failure_remediation,
        gate_failures,
        serialize_federation,
    )

    fail_set = set(SAFE_DEFAULT_FAIL_ON) if fail_on is None else fail_on

    artifacts: list[dict[str, object]] = []
    for path in hub_exports:
        try:
            parsed = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return GateStep(
                "federate",
                passed=False,
                findings=[
                    _simple_finding("federate", "error", f"cannot read {path}: {exc}", None)
                ],
                summary="export read error",
            )
        if not isinstance(parsed, dict):
            return GateStep(
                "federate",
                passed=False,
                findings=[
                    _simple_finding("federate", "error", f"{path} is not a JSON object", None)
                ],
                summary="malformed export",
            )
        artifacts.append(parsed)

    fed = aggregate_exports(artifacts, now=datetime.now(tz=timezone.utc).isoformat())
    # Always write the federated artifact first (CI must be able to upload it).
    out_dir = project_root / ".beadloom"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "federated.json").write_text(serialize_federation(fed) + "\n", encoding="utf-8")

    failures = gate_failures(fed, fail_set)
    findings = [_gate_failure_finding(f, gate_failure_remediation(f)) for f in failures]
    passed = not failures
    summary = f"{len(failures)} verdict(s) in fail-set" if failures else "landscape clean"
    return GateStep("federate", passed=passed, findings=findings, summary=summary)


# ---------------------------------------------------------------------------
# Finding constructors (shared agent-actionable shape)
# ---------------------------------------------------------------------------


def _simple_finding(kind: str, severity: str, why: str, remediation: str | None) -> Finding:
    """A finding with no file location (step-level error)."""
    return {
        "kind": kind,
        "rule": kind,
        "severity": severity,
        "locations": [],
        "why": why,
        "remediation": remediation,
    }


def _sync_finding(row: dict[str, object]) -> Finding:
    """Project a BLOCKING sync pair onto the shared finding shape.

    *Missing* and *stale* are different facts and read differently: a stale doc
    is behind the code, a missing one is not there to be behind it, and telling
    an agent to re-attest a file that does not exist is not a remediation.

    A stale pair's remediation is chosen by whether re-attesting can clear its
    reason, and never assumed. Every stale reason used to print "run
    ``sync-update``", including ``missing_modules``, where following it exited 0
    and left the verdict where it was (BDL-UX #282).
    """
    doc_path = str(row.get("doc_path", ""))
    code_path = str(row.get("code_path", ""))
    reason = str(row.get("reason", "stale"))
    ref_id = str(row.get("ref_id", ""))
    # The code file is the pair's second location, after the document: a pair is
    # stale because one of its two files moved, and the ownership report needs both
    # to find the bead whose commits moved it (BDL-UX #329). Surfaces that print one
    # location read the first, which stays the document.
    locations: list[Finding] = [{"file": path} for path in (doc_path, code_path) if path]
    if str(row.get("status")) == STATUS_MISSING:
        gone = code_path if reason == "code_missing" else doc_path
        return {
            "kind": "sync-check",
            "rule": "doc-missing",
            "severity": "error",
            "node": ref_id,
            "locations": locations,
            "why": (f"{ref_id}: {_MISSING_WHY.get(reason, reason)} — '{gone}' does not exist"),
            "remediation": (
                "restore the file, or remove the declaration from the graph "
                "if the doc is genuinely gone — the gate is not satisfied by "
                "having less to check"
            ),
        }
    details = str(row.get("details") or "")
    found = f"{reason}: {details}" if details else reason
    remediation = (
        f"run `beadloom sync-update {ref_id}` to review and re-attest"
        if attestation_clears(reason)
        else content_remedy(row)
    )
    return {
        "kind": "sync-check",
        "rule": "doc-stale",
        "severity": "error",
        "node": ref_id,
        "locations": locations,
        "why": f"{ref_id}: doc out of sync with code ({found}){_pair_clause(doc_path, code_path)}",
        "remediation": remediation,
    }


def _pair_clause(doc_path: str, code_path: str) -> str:
    """Which pair a finding is about, or nothing for a row with no code file.

    A pair is a document AND a code file, so two files of one package give two
    pairs over one document. Without the code file two different pairs printed as
    two identical findings (BDL-069 Q3).
    """
    return f" — pair {doc_path} <-> {code_path}" if code_path else ""


#: What each ``missing`` reason means to a reader, in the reader's terms.
_MISSING_WHY = {
    "doc_missing": "the linked doc file is gone",
    "code_missing": "the paired code file is gone",
    "declared_doc_missing": "the graph declares a doc that is not on disk",
}


def _sync_unverified_finding(row: dict[str, object]) -> Finding:
    """A pair that could not be checked at all — a warning, and never silent.

    The two reasons read differently because different things clear them. A pair
    with no baseline is attested by NAMING it: the bare ``sync-update <ref>
    --yes`` claims only stale pairs and attests nothing here, which is what the
    earlier "attest the pair with ``sync-update``" left the reader to discover. A
    pair whose SIBLING moved is not told to re-attest at all (bead ``.78``):
    nothing about its own file changed, so the document is revised against the
    file that did.
    """
    doc_path = str(row.get("doc_path", ""))
    code_path = str(row.get("code_path", ""))
    ref_id = str(row.get("ref_id", ""))
    pair = _pair_clause(doc_path, code_path)
    locations: list[Finding] = [{"file": doc_path}] if doc_path else []
    if str(row.get("reason")) == REASON_SIBLING_SYMBOLS_CHANGED:
        mover = str(row.get("details") or "") or "another file of this node"
        return {
            "kind": "sync-check",
            "rule": "doc-not-verified",
            "severity": "warning",
            "locations": locations,
            "why": (
                f"{ref_id}: NOT verified — this file's symbols did not move; {mover} did{pair}"
            ),
            "remediation": (
                f"revise {doc_path} against {mover}; this pair clears when that "
                f"file's stale pair is attested"
            ),
        }
    return {
        "kind": "sync-check",
        "rule": "doc-not-verified",
        "severity": "warning",
        "locations": locations,
        "why": (
            f"{ref_id}: NOT checked — the index was rebuilt, so its baseline is "
            f"the current tree, and git could not supply one either{pair}"
        ),
        "remediation": (
            "reindex incrementally on the existing index, run inside a git "
            f"work tree, or attest the pair with "
            f"`beadloom sync-update {ref_id} --yes --pair {doc_path}`"
        ),
    }


def _surface_finding(message: str) -> Finding:
    """The declared surface shrank since it was recorded."""
    return {
        "kind": "sync-check",
        "rule": "declared-surface-shrank",
        "severity": "warning",
        "locations": [],
        "why": message,
        "remediation": (
            "restore what was removed, or re-record deliberately with "
            "`beadloom sync-check --record-surface`"
        ),
    }


def _audit_finding(finding: object) -> Finding:
    """Project a stale :class:`~beadloom.doc_sync.audit.AuditFinding` onto the shape.

    Uses ``getattr`` so the gate has no hard structural dependency on the audit
    dataclass internals beyond the documented ``mention`` / ``fact`` / ``status``
    surface.
    """
    mention = getattr(finding, "mention", None)
    fact = getattr(finding, "fact", None)
    fact_name = getattr(fact, "name", "")
    expected = getattr(fact, "value", "")
    found = getattr(mention, "value", "")
    file_path = str(getattr(mention, "file", ""))
    line = getattr(mention, "line", None)
    location: Finding = {}
    if file_path:
        location["file"] = file_path
    if isinstance(line, int):
        location["line"] = line
    locations: list[Finding] = [location] if location else []
    return {
        "kind": "docs-audit",
        "rule": "doc-fact-stale",
        "severity": "error",
        "locations": locations,
        "why": (f"{fact_name}: doc says {found!r} but project state is {expected!r}"),
        "remediation": (
            "update the doc to the current value, or add a tolerance / extra "
            "fact under `docs_audit` in `.beadloom/config.yml`"
        ),
    }


def _config_finding(
    file: str,
    reason: str,
    severity: str = "error",
    remediation: str | None = None,
    *,
    line: int | None = None,
) -> Finding:
    """Project an AgentConfigAsCode drift onto the shared finding shape.

    ``severity`` is carried through from the drift rather than hardcoded: a
    hand-edited composed artifact is a real finding that must be reported and
    must NOT block, and collapsing the two onto one severity is what would make
    an adopter switch the whole check off.
    """
    locations: list[Finding] = [{"file": file}] if file else []
    if locations and line is not None:
        locations[0]["line"] = line
    return {
        "kind": "config-check",
        "rule": "config-drift",
        "severity": severity,
        "locations": locations,
        "why": reason,
        "remediation": remediation
        or (
            "Correct the reported setting manually, then run "
            "`beadloom config-check` from the project root."
        ),
    }


def _site_config_findings(project_root: Path) -> list[Finding]:
    """Every value of the ``site:`` block ``docs site`` could not use, as blocking findings."""
    from beadloom.application.site.site_config import read_site_config

    _, refusals = read_site_config(project_root)
    return _config_block_findings("site-config", refusals)


def _activity_setting_findings(project_root: Path) -> list[Finding]:
    """Every entry of the ``activity:`` block activity could not use, as blocking findings."""
    from beadloom.application.activity_settings import read_activity_exclusions

    _, refusals = read_activity_exclusions(project_root)
    return _config_block_findings("activity-settings", refusals)


def _import_alias_findings(project_root: Path) -> list[Finding]:
    """Every entry of the ``imports:`` block the resolver could not use, as blocking findings."""
    from beadloom.application.import_aliases import read_import_aliases

    _, refusals = read_import_aliases(project_root)
    return _config_block_findings("import-aliases", refusals)


def _config_block_findings(rule: str, refusals: Sequence[Refusal]) -> list[Finding]:
    """One blocking finding per refusal of a block of ``.beadloom/config.yml``."""
    return [
        {
            "kind": "config-check",
            "rule": rule,
            "severity": "error",
            "locations": [{"file": ".beadloom/config.yml"}],
            "why": f"{refusal.where}: {refusal.why}",
            "remediation": refusal.remediation,
        }
        for refusal in refusals
    ]


def _mutation_scope_finding(finding: object) -> Finding:
    """Project a mutation-scope finding onto the shared finding shape.

    It keeps its OWN rule name rather than borrowing ``config-drift``: the
    remedy is a different one (edit the declared scope, not re-run ``--fix``),
    and a reader filtering the gate's JSON on ``rule`` must be able to find it.
    """
    return {
        "kind": "config-check",
        "rule": finding.check,  # type: ignore[attr-defined]
        "severity": "warning",
        "locations": [{"file": str(FLOW_CONFIG_RELPATH)}],
        "why": finding.why,  # type: ignore[attr-defined]
        "remediation": finding.remediation,  # type: ignore[attr-defined]
    }


def _doctor_finding(check: Check) -> Finding:
    """Project a doctor :class:`Check` (ERROR severity) onto the shared shape."""
    return {
        "kind": "doctor",
        "rule": check.name,
        "severity": "error",
        "locations": [],
        "why": check.description,
        "remediation": "run `beadloom doctor` and fix the reported integrity error",
    }


def _gate_failure_finding(failure: object, remediation: str | None) -> Finding:
    """Project a federate :class:`GateFailure` onto the shared finding shape."""
    kind = getattr(failure, "kind", "")
    identity = getattr(failure, "identity", "")
    verdict = getattr(failure, "verdict", "")
    missing = getattr(failure, "missing", ())
    why = f"[{kind}] {identity}: {str(verdict).upper()}"
    if missing:
        why += f" — missing: {', '.join(missing)}"
    return {
        "kind": "federate",
        "rule": str(verdict),
        "severity": "error",
        "locations": [],
        "why": why,
        "remediation": remediation,
    }
