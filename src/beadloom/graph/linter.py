# beadloom:domain=graph
# beadloom:feature=rule-engine
"""Linter orchestrator: load rules, ensure index is fresh, evaluate, format results."""

from __future__ import annotations

import json
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from beadloom.graph.rule_engine import (
    ImportBoundaryRule,
    LayerRule,
    Violation,
    count_unattributed_import_files,
    evaluate_all,
    inert_rule_names,
    is_advisory,
    layer_rule_reaches,
    load_rules,
    population_phrase,
    stated_populations,
    suppressed_crossings,
)
from beadloom.infrastructure.db import (
    connection,
    create_schema,
    is_missing_table_error,
    readonly_connection,
)
from beadloom.infrastructure.declared_doc_path import read_refused_docs

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

    from beadloom.graph.rules import LayerReach, Rule, SuppressedCrossing


#: What marks a line of porcelain output that is not a violation record. The
#: same two characters ``scope-check`` marks its verdict with
#: (``application.declared_scope.VERDICT_MARKER``), spelled again here rather
#: than imported: the graph layer must not depend on the application layer, and
#: the shape is a property of the two line forms — a rule name cannot begin with
#: ``"# "`` — rather than a convention either end invented.
POPULATION_MARKER = "# "

#: How the text rendering marks a finding of each severity. ``info`` is the severity of a
#: statement that decides nothing (BDL-083 D2): marking it ``[WARN]`` would say again, in
#: the rendering, what the finding itself stopped saying.
_TEXT_MARKERS = {
    "error": "\u26d4 [ERROR]",
    "warn": "\u26a0\ufe0f  [WARN]",
    "info": "\u2139\ufe0f  [INFO]",
}

#: The workflow-command level of each severity: ``info`` is a ``notice``, which does not
#: colour a pull request, as a layer population's statement does not.
_GITHUB_LEVELS = {"error": "error", "warn": "warning", "info": "notice"}

#: The name a refused ``docs:`` entry is reported under. No rule in ``rules.yml`` declares it:
#: a document inside ``docs_dir`` is the graph's contract (BDL-UX #449), so lint states it on
#: every project, rules or none, as reindex and doctor do.
DOCS_DIR_RULE_NAME = "docs-inside-docs-dir"
DOCS_DIR_RULE_TYPE = "declared_doc_outside_docs_dir"


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------


class LintError(Exception):
    """Raised when lint encounters a configuration error."""


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class LintResult:
    """Result of a lint run."""

    violations: list[Violation] = field(default_factory=list)
    rules_evaluated: int = 0
    #: How many of ``rules_evaluated`` could not fire at all — an empty matcher,
    #: an absent edge kind, a threshold nobody set, a source root with no module.
    #: Reported next to the rule count because the two together are the honest
    #: statement: "13 rules evaluated" alone reads the same whether the rules
    #: passed or never looked (BDL-UX #172 / BDL-061.48). Rules whose only
    #: liveness finding is a dead *exemption* are NOT counted here: the rule
    #: itself fires, and that finding belongs to `beadloom-mr2l.49`.
    rules_inert: int = 0
    #: Every crossing a ``forbid_import`` exemption excused on this run. Carried
    #: as the crossings themselves, not merely a number, so the count can be
    #: audited rather than trusted: "3 crossings suppressed" invites the question
    #: "which three", and a result that cannot answer it is another green count
    #: nobody checked (review .7 MAJOR 2 / BDL-061.49).
    suppressed: list[SuppressedCrossing] = field(default_factory=list)
    files_scanned: int = 0
    #: How many of ``files_scanned`` belong to no node at all — no annotation
    #: naming one, and under no node's ``source``. Every ``deny`` rule is blind
    #: to them, so a clean deny result covers ``files_scanned`` MINUS this
    #: number. Measured on this repository before BDL-061.50 the equivalent was
    #: 22 of 128 (annotation-only attribution); the count is printed so the
    #: coverage of a green result is stated rather than assumed.
    files_unattributed: int = 0
    imports_resolved: int = 0
    #: How much of its edge set each layer rule judged — one entry per declared
    #: layer rule, empty for a project that declares none. Carried as the
    #: counts themselves rather than a sentence, so each rendering states them
    #: in its own idiom and none has to parse another's prose. Measured on this
    #: repository at `aa4bfad4`, `architecture-layers` judged 16 of 362 live
    #: `depends_on` edges while the summary line said `16 rules evaluated` —
    #: the same words it would say for 362 of 362 (BDL-070 A3). The DENOMINATOR
    #: is lineage-dependent: an index carried forward and an index built fresh
    #: over one tree resolve `beadloom.application.graph_reads` differently, so
    #: the two differ by one edge (BDL-UX #290). Hold the lineage constant
    #: across any before/after comparison of this number.
    layer_populations: list[LayerReach] = field(default_factory=list)
    elapsed_ms: float = 0.0

    @property
    def violations_suppressed(self) -> int:
        """How many real crossings an exemption kept out of ``violations``."""
        return len(self.suppressed)

    @property
    def error_count(self) -> int:
        """Count of violations with severity 'error'."""
        return sum(1 for v in self.violations if v.severity == "error")

    @property
    def warning_count(self) -> int:
        """Count of violations with severity 'warn'."""
        return sum(1 for v in self.violations if v.severity == "warn")

    @property
    def has_errors(self) -> bool:
        """Return True if any violation has severity 'error'."""
        return any(v.severity == "error" for v in self.violations)

    @property
    def fails_on_warn(self) -> bool:
        """The key ``--fail-on-warn`` decides on, as ``has_errors`` is ``--strict``'s.

        Every finding except the two advisories
        (:data:`~beadloom.graph.rules.advisories.ADVISORY_RULE_TYPES`), which
        report how far a rule reached rather than anything it decided. The
        reason the exclusion exists, and the condition under which it should be
        revisited, are written at the set itself. It is a property here rather
        than a filter in the CLI because the debt report and the MCP tool read
        this result too, and a second place deciding what "any violation" means
        is how one flag comes to mean two things.

        **The exclusion stops at ``error``**, so this stays a superset of
        ``has_errors``: an advisory that ever shipped at the rule's declared
        severity would otherwise exit 1 under ``--strict`` and 0 under the
        flag that is meant to be harsher, on the same run. Both advisory
        constructors hardcode ``warn`` today and neither is obliged to, so the
        property is bounded here rather than left to a test on them.
        """
        return any(v.severity == "error" or not is_advisory(v) for v in self.violations)


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


def lint(
    project_root: Path,
    *,
    rules_path: Path | None = None,
    reindex: Callable[[Path], object] | None = None,
) -> LintResult:
    """Run the lint process: (optionally) reindex, load rules, evaluate, return.

    Parameters
    ----------
    project_root:
        Root of the project (where ``.beadloom/`` lives).
    rules_path:
        Optional explicit path to ``rules.yml``.  When *None* the default
        location ``<project_root>/.beadloom/_graph/rules.yml`` is used.
    reindex:
        Optional reindex callback invoked with ``project_root`` before rules are
        evaluated, to ensure the database is fresh.  Injected by the caller so
        that this (domain-layer) module does not depend on the application-layer
        reindex orchestrator — the dependency points DOWN/IN, never UP.  When
        *None* (the default) no reindex is performed and the existing index is
        used as-is.

    Returns
    -------
    LintResult
        Summary with violations, counts, and timing.

    Raises
    ------
    LintError
        When the rules file is present but contains invalid configuration.
    """
    start = time.monotonic()

    # Step a: Refresh the index, if the caller injected a reindex callback.
    if reindex is not None:
        reindex(project_root)

    # Step b: Resolve rules and return early when there are none. This happens
    # BEFORE the database is touched: "no rules" is a truthful empty result
    # whatever the index looks like, and it must not require an index to exist.
    if rules_path is None:
        rules_path = project_root / ".beadloom" / "_graph" / "rules.yml"
    if not rules_path.is_file():
        return LintResult(
            violations=_refusals_of_an_index(project_root / ".beadloom" / "beadloom.db"),
            elapsed_ms=(time.monotonic() - start) * 1000,
        )

    try:
        rules = load_rules(rules_path)
    except ValueError as exc:
        msg = f"Invalid rules configuration: {exc}"
        raise LintError(msg) from exc

    # Step c: Open the index. Without a reindex callback this is a pure read,
    # so the index is opened read-only and an ABSENT one is an error rather
    # than an empty-but-clean result: linting a database that does not exist
    # reported "0 violations" while creating it (BDL-UX #147).
    db_path = project_root / ".beadloom" / "beadloom.db"
    if reindex is None:
        with _read_only_index(db_path) as conn:
            return _evaluate(conn, rules, project_root=project_root, start=start)

    db_path.parent.mkdir(parents=True, exist_ok=True)
    with connection(db_path) as conn:
        create_schema(conn)
        return _evaluate(conn, rules, project_root=project_root, start=start)


@contextmanager
def _reading_the_index() -> Iterator[None]:
    """Turn a database error raised while the index is read into a :class:`LintError`.

    Only a missing table is an index that predates the schema; a locked or corrupt database
    blamed on the schema sends the reader to rebuild an index that is current (S4R Minor 6,
    ``beadloom-vc0c``).
    """
    try:
        yield
    except sqlite3.OperationalError as exc:
        msg = f"index cannot be read ({exc})"
        if is_missing_table_error(exc):
            msg += " — it predates the current schema. Run `beadloom reindex` to rebuild it."
        raise LintError(msg) from exc


@contextmanager
def _read_only_index(db_path: Path) -> Iterator[sqlite3.Connection]:
    """Open the index read-only, translating a missing file into a LintError."""
    try:
        with readonly_connection(db_path) as conn:
            yield conn
    except FileNotFoundError as exc:
        msg = (
            f"index not found at {db_path} — nothing to lint against. "
            "Run `beadloom reindex` first, or drop --no-reindex."
        )
        raise LintError(msg) from exc


def _evaluate(
    conn: sqlite3.Connection,
    rules: list[Rule],
    *,
    project_root: Path,
    start: float,
) -> LintResult:
    """Evaluate *rules* against an open index connection and time the run."""
    with _reading_the_index():
        # Which rules cannot fire at all. `evaluate_all` reports each one as a
        # `rule_liveness` finding; the count is carried separately so the
        # summary line can qualify "N rules evaluated" instead of leaving the
        # reader to infer it from the findings (BDL-UX #172 / BDL-061.48).
        inert = inert_rule_names(conn, rules, project_root=project_root)

        # What the boundaries DID catch and excused. Reported on every run, not
        # only when something is wrong: an exemption that suppresses a crossing
        # silently is how "0 violations" comes to mean "0 violations we counted".
        excused = suppressed_crossings(
            conn, [rule for rule in rules if isinstance(rule, ImportBoundaryRule)]
        )

        # How much of its edge set each layer rule can judge. Counted here for
        # the same reason `inert_rule_names` and `suppressed_crossings` are:
        # `evaluate_all` returns findings, and a finding carries the numbers as
        # prose. Both counts come from `scoped_reach` over this one connection, so
        # they cannot differ in logic — what would differ is a renderer parsing
        # a sentence back into integers.
        #
        # A lint run therefore reads the containment map and the tag map TWICE:
        # once here, and once inside `evaluate_layer_rules` below. That is two
        # extra queries per run — one over `edges` where kind = 'part_of', one
        # over `nodes` — and it is the price of `evaluate_all` being a function
        # of a connection alone, which is what lets the TUI panel and the debt
        # report call it without assembling a linter's state (A8 review, Minor 6).
        # Both readings go through the same two functions, so they cannot
        # disagree; if this run ever needs to be faster, the maps get passed in
        # rather than the second reading being made to differ.
        populations = layer_rule_reaches(
            conn, [rule for rule in rules if isinstance(rule, LayerRule)]
        )

        # files_scanned: distinct file_path in code_imports.
        row = conn.execute("SELECT COUNT(DISTINCT file_path) FROM code_imports").fetchone()
        files_scanned: int = int(row[0]) if row is not None else 0

        # How many of those files no rule can attribute to a node (BDL-061.50).
        files_unattributed: int = count_unattributed_import_files(conn)

        # imports_resolved: where resolved_ref_id IS NOT NULL.
        row = conn.execute(
            "SELECT COUNT(*) FROM code_imports WHERE resolved_ref_id IS NOT NULL"
        ).fetchone()
        imports_resolved: int = int(row[0]) if row is not None else 0

        # ``project_root`` roots the on-disk module enumeration used by the
        # module-coverage rule (closes the zero-symbol false-negative —
        # BDL-051 S3a / BEAD-17).
        violations = evaluate_all(conn, rules, project_root=project_root)
        violations = sorted(
            violations + docs_dir_findings(conn), key=lambda v: (v.rule_name, v.file_path or "")
        )

    return LintResult(
        violations=violations,
        rules_evaluated=len(rules),
        rules_inert=len(inert),
        suppressed=excused,
        files_scanned=files_scanned,
        files_unattributed=files_unattributed,
        imports_resolved=imports_resolved,
        layer_populations=populations,
        elapsed_ms=(time.monotonic() - start) * 1000,
    )


def docs_dir_findings(conn: sqlite3.Connection) -> list[Violation]:
    """One ``error`` finding per ``docs:`` entry the reindex refused (BDL-UX #449).

    The rule is :mod:`beadloom.infrastructure.declared_doc_path`'s and the reindex applies it;
    the finding carries the sentence the reindex printed, located at the graph file that
    declares the node.
    """
    return [
        Violation(
            rule_name=DOCS_DIR_RULE_NAME,
            rule_description="A node's docs: entries resolve inside the docs directory",
            rule_type=DOCS_DIR_RULE_TYPE,
            severity="error",
            file_path=refusal.graph_file,
            line_number=None,
            from_ref_id=refusal.ref_id,
            to_ref_id=None,
            message=refusal.sentence(),
            remediation=refusal.remedy,
        )
        for refusal in read_refused_docs(conn)
    ]


def _refusals_of_an_index(db_path: Path) -> list[Violation]:
    """The refusals an index holds, for a project that declares no rules.

    "No rules" still needs no index: a project without one has nothing recorded to refuse.
    """
    if not db_path.is_file():
        return []
    with _reading_the_index(), readonly_connection(db_path) as conn:
        return docs_dir_findings(conn)


# ---------------------------------------------------------------------------
# Formatters
# ---------------------------------------------------------------------------


def _inert_note(result: LintResult) -> str:
    """The clause that stops the rule count from over-claiming, or "" when it does not.

    Absent when every rule can fire, so the common line keeps its shape; present
    the moment a rule is counted as evaluated while checking nothing.
    """
    if not result.rules_inert:
        return ""
    return f", {result.rules_inert} of them unable to check anything"


def _suppressed_note(result: LintResult) -> str:
    """The clause that stops "no violations" from over-claiming, or "" when it does not.

    Same treatment as :func:`_inert_note` and for the same reason: a count is
    honest only next to what it did not count. Absent when nothing was excused,
    so the common line keeps its shape; present the moment a real crossing was
    kept out of the violation list by an exemption (BDL-061.49).
    """
    excused = result.violations_suppressed
    if not excused:
        return ""
    crossings = "crossing" if excused == 1 else "crossings"
    return f", {excused} {crossings} suppressed by an exemption"


def _unattributed_note(result: LintResult) -> str:
    """The clause that stops the scanned count from over-claiming, or "".

    Same treatment as :func:`_inert_note` and :func:`_suppressed_note`: absent
    when every scanned file has an owner, so the common line keeps its shape;
    present the moment a file no deny rule can see is counted as scanned
    (BDL-061.50).
    """
    if not result.files_unattributed:
        return ""
    return f", {result.files_unattributed} attributable to no node"


def _stated_populations(result: LintResult) -> list[LayerReach]:
    """The layer populations there is anything to say about.

    A rule handed no edge of its kind has no denominator: liveness already
    reports that it could not fire, and saying it a second way is the
    affirm-it-twice shape this project has filed before. The filter itself is
    :func:`~beadloom.graph.rules.layer_reach.stated_populations`, shared with
    the five surfaces that never see a :class:`LintResult` (BDL-070 A4), so
    "nothing to state" cannot mean one thing here and another on the Gate line.
    """
    return stated_populations(result.layer_populations)


def _population_note(result: LintResult) -> str:
    """The clause that stops the rule count from standing in for the population.

    Unlike :func:`_inert_note`, :func:`_suppressed_note` and
    :func:`_unattributed_note`, this clause is present at FULL reach as well.
    Those three name an anomaly, so their absence means "nothing to qualify". A
    population is the denominator of the verdict beside it, and the defect this
    epic was opened on is precisely that `16 of 362` and `362 of 362` read
    alike when neither is printed. The finding the evaluator emits stays silent
    at full reach for its own reason — a finding is an item somebody has to
    triage, in every project, on every run — and that split is deliberate.
    """
    return "".join(
        f", {population_phrase(reach)}" for reach in _stated_populations(result)
    )


def format_rich(result: LintResult) -> str:
    """Format a LintResult as human-readable Rich-style text (plain text, no Rich dependency).

    Example output with violations::

        Rules: 3 loaded
        Files: 25 scanned, 142 imports resolved

        x billing-auth-boundary
          Billing must not import from auth directly
          src/billing/invoice.py:12 -> imports auth (auth.tokens)

        2 violations found (3 rules evaluated, 0.8s)

    Example output without violations::

        Rules: 3 loaded
        Files: 25 scanned, 142 imports resolved

        No violations found (3 rules evaluated, 0.8s)
    """
    lines: list[str] = []

    # Header
    lines.append(f"Rules: {result.rules_evaluated} loaded")
    lines.append(
        f"Files: {result.files_scanned} scanned, {result.imports_resolved} imports resolved"
        f"{_unattributed_note(result)}"
    )
    lines.append("")

    elapsed_s = result.elapsed_ms / 1000
    elapsed_str = f"{elapsed_s:.1f}s"

    if result.violations:
        for v in result.violations:
            marker = _TEXT_MARKERS.get(v.severity, _TEXT_MARKERS["warn"])
            lines.append(f"{marker} {v.rule_name}")
            lines.append(f"  {v.rule_description}")
            if v.file_path is not None:
                loc = v.file_path
                if v.line_number is not None:
                    loc += f":{v.line_number}"
                lines.append(f"  {loc} \u2192 {v.message}")
            else:
                lines.append(f"  {v.message}")
            lines.append("")

        lines.append(
            f"Errors: {result.error_count}, Warnings: {result.warning_count} "
            f"({result.rules_evaluated} rules evaluated{_inert_note(result)}"
            f"{_suppressed_note(result)}{_population_note(result)}, {elapsed_str})"
        )
    else:
        lines.append(
            f"\u2713 No violations found ({result.rules_evaluated} rules evaluated"
            f"{_inert_note(result)}{_suppressed_note(result)}{_population_note(result)}"
            f", {elapsed_str})"
        )

    return "\n".join(lines)


def _finding(v: Violation) -> dict[str, object]:
    """Project a :class:`Violation` to the stable, agent-actionable finding shape.

    Shape (BDL-039 F3 BEAD-02): ``{kind, rule, severity, locations, why,
    remediation}`` — reusable across ``--format json`` and ``--format github``.
    ``locations`` is a list of ``{file, line}`` (omitting ``line`` when absent),
    so the same finding maps cleanly to GitHub annotations. Deterministic by
    construction; ordering is the caller's responsibility (violations are
    pre-sorted by :func:`~beadloom.graph.rule_engine.evaluate_all`).

    ``node`` is the violating node's ref_id, or ``None`` for a finding that is
    about no single node. It was added by BDL-067 `.14`: the node was named in
    ``why`` as prose and nowhere else, so a reader that needed it — ``init``,
    telling an adopter which graph file to open — had to parse an English
    sentence to get it. A require rule fires on one node and a location the
    reader can act on is the point of this shape.
    """
    locations: list[dict[str, object]] = []
    if v.file_path is not None:
        loc: dict[str, object] = {"file": v.file_path}
        if v.line_number is not None:
            loc["line"] = v.line_number
        locations.append(loc)
    return {
        "kind": v.rule_type,
        "rule": v.rule_name,
        "severity": v.severity,
        "node": v.from_ref_id,
        "locations": locations,
        "why": v.message,
        "remediation": v.remediation,
    }


def format_json(result: LintResult) -> str:
    """Format a LintResult as structured JSON.

    Returns a JSON string with a ``violations`` array (backward-compatible
    keys, plus an additive ``remediation``), a stable agent-actionable
    ``findings`` array (``{kind, rule, severity, locations, why, remediation}``),
    a ``suppressed`` array naming every crossing an exemption excused, and a
    ``summary`` object. The pre-sorted violation order makes the output
    deterministic.
    """
    violations_list: list[dict[str, object]] = []
    for v in result.violations:
        violations_list.append(
            {
                "rule_name": v.rule_name,
                "rule_type": v.rule_type,
                "severity": v.severity,
                "file_path": v.file_path if v.file_path is not None else None,
                "line_number": v.line_number if v.line_number is not None else None,
                "from_ref_id": v.from_ref_id if v.from_ref_id is not None else None,
                "to_ref_id": v.to_ref_id if v.to_ref_id is not None else None,
                "message": v.message,
                "remediation": v.remediation,
            }
        )

    output: dict[str, object] = {
        "violations": violations_list,
        "findings": [_finding(v) for v in result.violations],
        # What an exemption kept OUT of `violations`, so a machine reader can
        # audit the suppressed count instead of taking it on trust.
        "suppressed": [crossing.to_dict() for crossing in result.suppressed],
        "summary": {
            "rules_evaluated": result.rules_evaluated,
            "rules_inert": result.rules_inert,
            "violations_suppressed": result.violations_suppressed,
            "violations_count": len(result.violations),
            "error_count": result.error_count,
            "warning_count": result.warning_count,
            "files_scanned": result.files_scanned,
            "files_unattributed": result.files_unattributed,
            "imports_resolved": result.imports_resolved,
            # How much of its edge set each layer rule judged. Additive: every
            # key above keeps its name and its meaning, so a consumer reading
            # `rules_evaluated` reads the same number it read before — and can
            # now find out what that number covers. Empty for a project that
            # declares no layer rule.
            "layer_populations": [reach.to_dict() for reach in result.layer_populations],
            "elapsed_ms": result.elapsed_ms,
        },
    }

    return json.dumps(output, indent=2)


def format_github(result: LintResult) -> str:
    """Format a LintResult as GitHub Actions workflow commands (BDL-039 F3 G2).

    Emits one ``::error`` / ``::warning`` command per violation so they appear
    as inline PR annotations::

        ::error file=src/billing/invoice.py,line=12::deny billing-no-auth: <why> — <remediation>

    The ``file``/``line`` parameters are included only when the violation has a
    location (graph-level violations omit them). Newlines inside a message are
    escaped to ``%0A`` per the workflow-command spec so the annotation stays on
    one logical line. Output is deterministic (violations are pre-sorted).
    Each layer rule's population leads the stream as a ``::notice``, including
    on a clean run. ``notice`` rather than ``warning`` because the fraction is
    not a finding against anyone's code and must not colour a pull request; it
    leads rather than trails because the reach of a check is what the
    annotations under it are true of. Returns an empty string only when there
    is neither a violation nor a population to state.
    """
    lines: list[str] = [
        f"::notice::{population_phrase(reach)}" for reach in _stated_populations(result)
    ]
    for v in result.violations:
        level = _GITHUB_LEVELS.get(v.severity, "warning")
        params: list[str] = []
        if v.file_path is not None:
            params.append(f"file={v.file_path}")
            if v.line_number is not None:
                params.append(f"line={v.line_number}")
        param_str = (" " + ",".join(params)) if params else ""
        msg = f"{v.rule_type} {v.rule_name}: {v.message}"
        if v.remediation:
            msg += f" — {v.remediation}"
        msg = msg.replace("\r\n", "%0A").replace("\n", "%0A").replace("\r", "%0A")
        lines.append(f"::{level}{param_str}::{msg}")

    return "\n".join(lines)


def format_porcelain(result: LintResult) -> str:
    """Format a LintResult as machine-readable one-line-per-violation output.

    Format: ``rule_name:rule_type:severity:file_path:line:from_ref:to_ref``

    Empty file_path/line_number/ref_ids are represented as empty strings.

    Each layer rule's population leads the output on its own line, marked with
    :data:`POPULATION_MARKER` and shaped
    ``# layer_population:rule:edge_kind:evaluated:total:skipped:from_tests:excluded_tests``
    (the last two since BDL-UX #338: the edges only tests import through that the rule
    was handed, and the ones its ``test_edges: exclude`` left out). The
    marker is what keeps the two forms apart — a rule name cannot begin with
    ``"# "`` — so a consumer that reads violation records drops the marked
    lines and reads exactly the seven-field records it read before. Returns an
    empty string only when there is neither a violation nor a population.
    """
    lines: list[str] = [
        f"{POPULATION_MARKER}layer_population:{reach.rule_name}:{reach.edge_kind}"
        f":{reach.population.evaluated}:{reach.population.total}"
        f":{reach.population.skipped_untagged}:{reach.from_tests}:{reach.excluded_tests}"
        for reach in _stated_populations(result)
    ]
    for v in result.violations:
        file_path = v.file_path if v.file_path is not None else ""
        line_number = str(v.line_number) if v.line_number is not None else ""
        from_ref = v.from_ref_id if v.from_ref_id is not None else ""
        to_ref = v.to_ref_id if v.to_ref_id is not None else ""
        lines.append(
            f"{v.rule_name}:{v.rule_type}:{v.severity}:{file_path}:{line_number}:{from_ref}:{to_ref}"
        )

    return "\n".join(lines)
