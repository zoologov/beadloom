"""Federation + gate commands: export, federate, lint, ci (+ gate formatters)."""
# beadloom:component=cli-commands

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import click

if TYPE_CHECKING:
    from beadloom.application.gate import GateResult
    from beadloom.application.instrument import Instrument
    from beadloom.graph.federation import GateFailure
    from beadloom.graph.lint_scope import CommitLintScope
    from beadloom.graph.linter import LintResult

from beadloom import __version__
from beadloom.application.instrument import MEASURED_BY
from beadloom.services.commands._root import announce_instrument, main


# beadloom:domain=graph
@main.command()
@click.option(
    "--out",
    "out",
    type=click.Path(dir_okay=False, path_type=Path),
    default=None,
    help="Write the export to FILE instead of stdout.",
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def export(*, out: Path | None, project: Path | None) -> None:
    """Export the indexed graph as a deterministic federation artifact (JSON)."""
    from datetime import datetime, timezone

    from beadloom.graph.federation import (
        build_export,
        current_commit_sha,
        resolve_landscape,
        resolve_repo_name,
        serialize_export,
    )
    from beadloom.infrastructure.db import open_db

    project_root = project or Path.cwd()
    db_path = project_root / ".beadloom" / "beadloom.db"

    if not db_path.exists():
        click.echo("Error: database not found. Run `beadloom reindex` first.", err=True)
        sys.exit(1)

    repo = resolve_repo_name(project_root)
    landscape = resolve_landscape(project_root)
    conn = open_db(db_path)
    artifact = build_export(
        conn,
        repo=repo,
        # Emit landscape only when explicitly configured (≠ the repo default),
        # so an undeclared-landscape export keeps the F1 wire shape (U5).
        landscape=landscape if landscape != repo else None,
        commit_sha=current_commit_sha(project_root),
        exported_at=datetime.now(tz=timezone.utc).isoformat(),
        generator=f"beadloom {__version__}",
    )
    conn.close()

    rendered = serialize_export(artifact)
    if out is not None:
        out.write_text(rendered + "\n", encoding="utf-8")
        click.echo(f"Wrote export to {out}")
    else:
        click.echo(rendered)


# beadloom:domain=graph
@main.command()
@click.argument(
    "exports",
    nargs=-1,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Hub project root (default: current directory).",
)
@click.option(
    "--fail-on",
    "fail_on",
    is_flag=False,
    flag_value="default",
    default=None,
    help=(
        "Exit 1 if any edge/contract verdict is in this comma-separated set "
        "(case-insensitive). A bare --fail-on or 'default' uses the safe set "
        "breaking,drift,orphaned_consumer,undeclared_producer. Safe verdicts "
        "(external/expected/dead/unmapped/confirmed/ok/cleanup_candidate) are "
        "rejected. The artifact is always written first."
    ),
)
def federate(*, exports: tuple[Path, ...], project: Path | None, fail_on: str | None) -> None:
    """Aggregate >=2 satellite export artifacts into one federated graph.

    Composes the namespaced node/edge union, resolves ``@repo:node`` foreign
    refs, computes three-valued intent-vs-reality verdicts, reconciles AMQP
    contracts (both-sides vs one-sided), and reports per-satellite staleness.
    Writes ``.beadloom/federated.json`` + ``.beadloom/federated.txt`` in the hub.

    With ``--fail-on`` the run also acts as a landscape gate: it still writes the
    artifact and prints the report, THEN exits 1 if any edge/contract carries a
    verdict in the fail-set (so CI always has the artifact to upload).
    """
    from datetime import datetime, timezone

    from beadloom.graph.federation import (
        aggregate_exports,
        gate_failures,
        render_federation_report,
        serialize_federation,
    )

    minimum_satellites = 2  # a hub needs >=2 satellites to federate
    if len(exports) < minimum_satellites:
        click.echo("Error: federate needs at least two export artifacts.", err=True)
        sys.exit(1)

    fail_set = _parse_fail_on(fail_on) if fail_on is not None else None

    artifacts = _load_export_artifacts(exports)
    if artifacts is None:
        sys.exit(1)

    fed = aggregate_exports(artifacts, now=datetime.now(tz=timezone.utc).isoformat())

    project_root = project or Path.cwd()
    out_dir = project_root / ".beadloom"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "federated.json"
    report_path = out_dir / "federated.txt"
    report = render_federation_report(fed)
    json_path.write_text(serialize_federation(fed) + "\n", encoding="utf-8")
    report_path.write_text(report, encoding="utf-8")

    # Print the report + artifact location FIRST, so the artifact is always
    # available even when the gate then fails the build.
    click.echo(report, nl=False)
    click.echo(f"Wrote federated graph to {json_path}")

    if fail_set is not None:
        failures = gate_failures(fed, fail_set)
        if failures:
            _report_gate_failures(failures)
            sys.exit(1)


def _parse_fail_on(raw: str) -> set[str]:
    """Parse the ``--fail-on`` CSV into a fail-set, rejecting safe verdicts.

    ``default`` (or a bare ``--fail-on``) expands to the safe-default set. Any
    explicit token in :data:`NEVER_FAIL_VERDICTS` is refused with a clear,
    non-zero error (principle 3 — a user cannot arm a false gate). Matching is
    case-insensitive; whitespace/empty tokens are ignored.
    """
    from beadloom.graph.federation import NEVER_FAIL_VERDICTS, SAFE_DEFAULT_FAIL_ON

    tokens = {t.strip().lower() for t in raw.split(",") if t.strip()}
    if not tokens or tokens == {"default"}:
        return set(SAFE_DEFAULT_FAIL_ON)
    rejected = sorted(tokens & NEVER_FAIL_VERDICTS)
    if rejected:
        click.echo(
            "Error: --fail-on rejects no-false-gate verdicts "
            f"({', '.join(rejected)}); these are intentional/healthy states, "
            "never a gate failure.",
            err=True,
        )
        sys.exit(2)
    tokens.discard("default")
    return tokens


def _report_gate_failures(
    failures: list[GateFailure],
) -> None:
    """Print each gate failure (identity + verdict + BREAKING names + hint) to stderr."""
    from beadloom.graph.federation import gate_failure_remediation

    click.echo(
        f"Landscape gate FAILED: {len(failures)} verdict(s) in the fail-set.",
        err=True,
    )
    for failure in failures:
        line = f"  [{failure.kind}] {failure.identity}: {failure.verdict.upper()}"
        if failure.missing:
            line += f" — missing: {', '.join(failure.missing)}"
        click.echo(line, err=True)
        hint = gate_failure_remediation(failure)
        if hint:
            click.echo(f"    fix: {hint}", err=True)


def _load_export_artifacts(
    paths: tuple[Path, ...],
) -> list[dict[str, object]] | None:
    """Load + minimally validate satellite export JSON files.

    Returns ``None`` (after printing an error) if any file is not a JSON object,
    so the caller can exit non-zero rather than silently aggregate garbage.
    """
    artifacts: list[dict[str, object]] = []
    for path in paths:
        try:
            parsed = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            click.echo(f"Error: cannot read export {path}: {exc}", err=True)
            return None
        if not isinstance(parsed, dict):
            click.echo(f"Error: export {path} is not a JSON object.", err=True)
            return None
        artifacts.append(parsed)
    return artifacts


#: The `lint` formats whose clean output states no verdict of its own. `rich`
#: prints "No violations found" and `json` carries a `summary` object; these two
#: are line-per-violation streams, so a clean run leaves a reader nothing to
#: read unless the command says so itself.
_FORMATS_SILENT_WHEN_CLEAN = frozenset({"porcelain", "github"})


# beadloom:domain=context-oracle
@main.command()
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["rich", "json", "porcelain", "github"]),
    default=None,
    help="Output format (default: rich if TTY, porcelain if piped). "
    "'github' emits GitHub Actions ::error annotations.",
)
@click.option(
    "--strict",
    is_flag=True,
    default=False,
    help="Exit 1 if error-level violations found (warnings OK).",
)
@click.option(
    "--fail-on-warn",
    is_flag=True,
    default=False,
    help=(
        "Exit 1 on any violation a rule decided, including warnings. A layer "
        "rule's population and declaration statements are advisory and do not "
        "exit 1 at warn severity. An advisory emitted at error severity exits 1 "
        "under --fail-on-warn as it does under --strict."
    ),
)
@click.option(
    "--no-reindex",
    is_flag=True,
    default=False,
    help=(
        "Read the index as-is. This is the READ-ONLY form: the default "
        "reindexes first and therefore WRITES .beadloom/beadloom.db."
    ),
)
@click.option(
    "--staged",
    is_flag=True,
    default=False,
    help=(
        "Judge only the nodes that own a path this commit stages, and the findings "
        "located in a staged file; say how many findings were left to the push gate. "
        "For a pre-commit hook in a shared working tree (#118, #326)."
    ),
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def lint(
    *,
    fmt: str | None,
    strict: bool,
    fail_on_warn: bool,
    no_reindex: bool,
    staged: bool,
    project: Path | None,
) -> None:
    """Run architecture lint rules against the project.

    Checks cross-boundary imports against rules defined in rules.yml.

    By DEFAULT this command reindexes first and so WRITES the index; pass
    --no-reindex for the read-only form, which leaves .beadloom/beadloom.db
    byte-identical and refuses to run when there is no index to read.

    Exit codes: 0 = clean or violations below threshold,
    1 = violations with --strict (errors only) or --fail-on-warn (any finding a
    rule decided; the layer population and declaration statements are advisory
    and exit 0 at warn severity), 2 = configuration error or missing index. An
    advisory emitted at error severity exits 1 under --fail-on-warn as it does
    under --strict.
    """
    from beadloom.application.reindex import incremental_reindex
    from beadloom.graph.linter import (
        LintError,
        _population_note,
        _suppressed_note,
        _unattributed_note,
    )
    from beadloom.graph.linter import format_github as _format_github
    from beadloom.graph.linter import format_json as _format_json
    from beadloom.graph.linter import format_porcelain as _format_porcelain
    from beadloom.graph.linter import format_rich as _format_rich
    from beadloom.graph.linter import lint as run_lint

    project_root = project or Path.cwd()
    instrument = announce_instrument(project_root)

    # Resolve output format: explicit flag > TTY detection.
    if fmt is None:
        fmt = "rich" if sys.stdout.isatty() else "porcelain"

    # The reindex-before-lint is a services-layer orchestration concern: the CLI
    # injects the application reindex so the graph-layer linter stays pure.
    reindex_cb = None if no_reindex else incremental_reindex

    try:
        result = run_lint(project_root, reindex=reindex_cb)
    except LintError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(2)

    commit_scope = _lint_commit_scope(project_root, result) if staged else None
    if commit_scope is not None:
        result = commit_scope.result

    formatters = {
        "rich": _format_rich,
        "json": _format_json,
        "porcelain": _format_porcelain,
        "github": _format_github,
    }
    output = _with_instrument(formatters[fmt](result), fmt, instrument)
    if commit_scope is not None:
        output = _with_commit_scope(output, commit_scope, fmt, instrument)
    if output:
        click.echo(output)
    if not result.violations and fmt in _FORMATS_SILENT_WHEN_CLEAN:
        # The line the reviewer measured as a false green: it read
        # "0 violations, 12 rules evaluated" while six crossings sat behind
        # exemptions. What was excused is now part of the same sentence
        # (BDL-061.49), and so is the population the rules judged (BDL-070 A3).
        #
        # The condition is the FORMAT rather than "the formatter printed
        # nothing", which is what it used to be. Those were the same test until
        # a clean porcelain or github run started carrying a population line:
        # keyed on emptiness, this sentence would have vanished from exactly the
        # two formats it exists for, and the population would have read as the
        # verdict it only qualifies.
        click.echo(
            instrument.measured(
                f"0 violations, {result.rules_evaluated} rules evaluated"
                f"{_suppressed_note(result)}{_unattributed_note(result)}"
                f"{_population_note(result)}"
            )
        )

    if fail_on_warn and result.fails_on_warn:
        # Not `result.violations`: BDL-070's two advisories state how far a layer
        # rule reached and decide nothing, so a graph nobody changed would exit 1
        # on upgrade for a message that cannot be acted on in the run it reddened
        # (A8 review, Major 1). `fails_on_warn` names the excluded set and why.
        sys.exit(1)
    if strict and result.has_errors:
        sys.exit(1)
    if result.has_errors:
        # Without --strict the exit code stays 0 even though error-severity
        # violations were printed, so a caller that checks only the exit code
        # reads a real boundary break as clean (BDL-UX #147). The exit code is
        # deliberately NOT changed — that would turn an adopter's green
        # pipeline red on upgrade — but the omission is named.
        click.echo(
            f"warning: {result.error_count} error-severity violation(s) found, "
            "but the exit code stays 0 without --strict.",
            err=True,
        )


def _lint_commit_scope(project_root: Path, result: LintResult) -> CommitLintScope:
    """*result* narrowed to the nodes that own a staged path, by the index's ownership rule.

    Composed here because the two inputs live in two domains the graph layer must not
    reach: the staged paths are git's answer (``doc_sync``), the owner is the index's
    most-specific-source rule (``infrastructure``).
    """
    from beadloom.doc_sync.git_baseline import staged_paths
    from beadloom.graph.lint_scope import scope_lint_to_commit
    from beadloom.infrastructure.db import readonly_connection
    from beadloom.infrastructure.repository import get_owning_ref_id

    staged = staged_paths(project_root)
    db_path = project_root / ".beadloom" / "beadloom.db"
    if staged is None or not db_path.is_file():
        # A git that did not answer narrows nothing, and no index means no node owns a
        # path: `lint` returns before it opens one when the project declares no rules.
        return scope_lint_to_commit(result, staged, lambda _path: None)
    with readonly_connection(db_path) as conn:
        return scope_lint_to_commit(
            result, staged, lambda path: get_owning_ref_id(conn, path)
        )


def _with_instrument(output: str, fmt: str, instrument: Instrument) -> str:
    """*output* naming the beadloom that produced it, in the idiom of each format.

    BDL-UX #374. The rich report ends on its summary line, which names it; json carries
    it as an object. Porcelain and github print records rather than a verdict, and their
    one verdict line, the clean sentence, names it where it is printed.
    """
    if fmt == "json":
        payload = json.loads(output)
        payload["instrument"] = instrument.payload()
        return json.dumps(payload, indent=2)
    if fmt != "rich" or not output:
        return output
    head, newline, summary = output.rpartition("\n")
    return f"{head}{newline}{instrument.measured(summary)}"


def _with_commit_scope(
    output: str, scope: CommitLintScope, fmt: str, instrument: Instrument
) -> str:
    """*output* led by the commit-scope sentence, in the idiom of each format.

    Porcelain marks it as a statement rather than a violation record, github as a
    notice, and json carries it as an object beside the findings. The sentence is the
    verdict the pre-commit hook prints, so it names the instrument (BDL-UX #374).
    """
    from beadloom.graph.linter import POPULATION_MARKER

    if fmt == "json":
        payload = json.loads(output)
        payload["commit_scope"] = {
            "staged": scope.staged,
            "owned": scope.owned,
            "nodes": list(scope.nodes),
            "left_out": scope.left_out,
        }
        return json.dumps(payload, indent=2)
    lead = {"porcelain": POPULATION_MARKER, "github": "::notice::"}.get(fmt, "")
    sentence = instrument.measured(scope.sentence)
    return "\n".join(line for line in (f"{lead}{sentence}", output) if line)


# beadloom:domain=application
@main.command()
@click.option(
    "--hub",
    "hub",
    multiple=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Satellite export artifact(s); when given, run the federate landscape gate.",
)
@click.option(
    "--fail-on",
    "fail_on",
    is_flag=False,
    flag_value="default",
    default=None,
    help=(
        "Federate fail-set (comma-separated, case-insensitive). A bare --fail-on "
        "or 'default' uses breaking,drift,orphaned_consumer,undeclared_producer; "
        "no-false-gate verdicts are rejected. Only used with --hub."
    ),
)
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["rich", "json", "github"]),
    default=None,
    help="Output format (default: rich if TTY, github otherwise).",
)
@click.option(
    "--no-reindex",
    is_flag=True,
    default=False,
    help="Skip the reindex step (caller reindexes separately).",
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
@click.option(
    "--tee",
    "tee",
    type=click.Path(dir_okay=False, path_type=Path),
    default=None,
    help=(
        "Also write the report to FILE. The pre-push hook reads the verdict from it, "
        "so the report reaches the terminal once, written by the Gate itself."
    ),
)
def ci(
    *,
    hub: tuple[Path, ...],
    fail_on: str | None,
    fmt: str | None,
    no_reindex: bool,
    project: Path | None,
    tee: Path | None,
) -> None:
    """Run the unified CI gate: every check this project declares, in one verdict.

    Composes the existing checkers into one verdict with a single exit code:
    0 when every step passed, 1 when any step failed or crashed. The steps are not
    listed here, because a copy of the list is the one that goes stale: the verdict
    names every step that ran and its honest result (PASS/WARN/FAIL/SKIP/ERROR) — never
    a green that silently skipped a step, and never a traceback in place of a verdict:
    a step that raises reads ERROR and the steps after it still run. ``--format``
    applies uniformly across all steps (findings share the agent-actionable {kind,
    rule, severity, locations, why, remediation} shape). With ``--hub`` the
    cross-service landscape gate runs.
    """
    from beadloom.application.gate import run_ci_gate

    project_root = project or Path.cwd()
    fail_set = _parse_fail_on(fail_on) if fail_on is not None else None

    if fmt is None:
        fmt = "rich" if sys.stdout.isatty() else "github"

    # The tracker adapter is wired in HERE and not inside the gate: the `bd` seam
    # lives in this layer, and the application layer must not import it
    # (`architecture-layers`, severity error). Same reason `guard_probes` binds
    # the flow guards at the CLI boundary.
    from beadloom.services.guard_probes import BdWorkTracker

    ctx = click.get_current_context(silent=True)
    host = ctx.find_root().obj if ctx else None
    workflow = host.get("work_gate") if isinstance(host, dict) else None
    result = run_ci_gate(
        project_root,
        fail_on=fail_set,
        hub_exports=list(hub),
        no_reindex=no_reindex,
        tracker=BdWorkTracker(project_root),
        **({"workflow": workflow} if workflow is not None else {}),
    )

    # Before the report, so the line naming another copy precedes the verdict it
    # qualifies; on stderr, so neither the JSON nor the copy the hook reads changes shape.
    if result.instrument is not None and result.instrument.mismatch_line is not None:
        click.echo(result.instrument.mismatch_line, err=True)
    output = _format_gate(result, fmt)
    if tee is not None:
        # Before the terminal, so a reader that closed early cannot take the copy the
        # hook decides on with it.
        tee.write_text(f"{output}\n" if output else "", encoding="utf-8")
    if output:
        _write_report(output)

    if not result.ok:
        sys.exit(1)


def _write_report(output: str) -> None:
    """*output* on stdout whole, on a pipe that will not wait as well (BDL-UX #226).

    Through click's stdout, so the codec is the one ``click.echo`` would have used, and
    through :func:`write_whole`, so a non-blocking pipe whose reader is slow is waited
    for instead of raising ``BlockingIOError`` part-way through the report.
    """
    from beadloom.infrastructure.console_streams import write_whole

    write_whole(output, click.get_text_stream("stdout"))


def _format_gate(result: GateResult, fmt: str) -> str:
    """Render a :class:`GateResult` in the requested uniform format."""
    if fmt == "json":
        return _format_gate_json(result)
    if fmt == "github":
        return _format_gate_github(result)
    return _format_gate_rich(result)


def _format_gate_rich(result: GateResult) -> str:
    """Human report: one honest line per step, then findings, then the verdict."""
    from beadloom.application.gate import gate_step_line

    lines: list[str] = ["Beadloom CI gate", ""]
    for step in result.steps:
        lines.append(f"  {gate_step_line(step)}")
    findings = result.findings
    if findings:
        lines.append("")
        for f in findings:
            loc = _finding_location(f)
            prefix = f"{loc}: " if loc else ""
            lines.append(f"  - {prefix}{f.get('why', '')}")
            remediation = f.get("remediation")
            if remediation:
                lines.append(f"      fix: {remediation}")
    lines.append("")
    lines.append(_gate_verdict_line(result))
    lines.extend(_gate_crashed_lines(result))
    lines.extend(_gate_room_lines(result))
    lines.extend(_gate_coverage_lines(result))
    lines.extend(_gate_ownership_lines(result))
    return "\n".join(lines)


def _gate_verdict_line(result: GateResult) -> str:
    """``PASS``/``FAIL`` and, when a step raised, how many did and which (BDL-UX #318).

    The clause sits INSIDE the line, before ``gate blocked``: the pre-push hook finds
    the verdict by ``GATE_VERDICT_PATTERN``, which ends on those words, and a verdict
    it cannot find is reported as a Gate that did not run. The instrument that took the
    verdict is named there too (BDL-UX #374).
    """
    from beadloom.application.gate import crashed_clause

    clauses = [] if result.ok else [crashed_clause(result.steps)]
    if result.instrument is not None:
        # Inside the line as well, for the same reason: an installed hook from before
        # BDL-UX #374 greps this line and must still find its end.
        clauses.append(f"{MEASURED_BY}{result.instrument.line}")
    middle = "".join(f"{clause} — " for clause in clauses if clause)
    return f"PASS — {middle}gate clean" if result.ok else f"FAIL — {middle}gate blocked"


def _gate_crashed_lines(result: GateResult) -> list[str]:
    """The crashed steps under a heading of their own, each with what it raised.

    Under the verdict rather than among the findings, because a crashed step is not
    a finding about the project: it is a check that did not happen in this run.
    """
    crashed = result.crashed
    if not crashed:
        return []
    lines = ["Crashed (the step raised; what it checks was not checked):"]
    lines.extend(f"  - {step.name}: {step.error}" for step in crashed)
    return lines


def _gate_room_lines(result: GateResult) -> list[str]:
    """The room the verdict was taken in, and the declared rooms it did not enter.

    Printed under the verdict rather than beside it, because it does not change
    the verdict: the same result, now answerable about which rooms it covers.
    """
    from beadloom.application.rooms import NOT_DERIVED_PREFIX, room_line

    census = result.room
    if census is None:
        return _absent_report_lines("Room: not stated", result.room_reason)
    lines = [f"Room: {room_line(census.current)}"]
    if census.not_derived is not None:
        lines.append(f"  {NOT_DERIVED_PREFIX}{census.not_derived}")
        return lines
    if not census.comparisons:
        lines.append(
            "  this project declares no room a verdict could be held against "
            "(no CI workflow declares a leg)"
        )
        return lines
    missed = census.not_entered
    if not missed:
        lines.append(f"  every declared room entered ({len(census.comparisons)})")
        return lines
    named = ", ".join(c.room.label for c in missed[:3])
    more = " ..." if len(missed) > 3 else ""
    lines.append(
        f"  {len(missed)} of {len(census.comparisons)} declared room(s) "
        f"not entered by this run: {named}{more}"
    )
    return lines


def _gate_coverage_lines(result: GateResult) -> list[str]:
    """What the project verifies that no step of this run performed.

    Under the verdict, beside the room, and for the same reason: it changes no
    status and no exit code. A green gate is a verdict about the steps that ran,
    and the pre-push hook it backs is described as "the full `beadloom ci`"
    (BDL-UX #247).
    """
    from beadloom.application.gate_coverage import gate_coverage_lines

    if result.coverage is None:
        return _absent_report_lines("Not run by this gate:", result.coverage_reason)
    return gate_coverage_lines(result.coverage)


def _absent_report_lines(heading: str, reason: str | None) -> list[str]:
    """A report that raised, under its own heading, saying why it makes no claim.

    Nothing at all when there is no reason, because then nothing was asked and a
    surface that was not told makes no claim (BDL-083 S1 fix 1).
    """
    if reason is None:
        return []
    return [heading, f"  {reason}, so this run makes no claim here"]


def _gate_ownership_lines(result: GateResult) -> list[str]:
    """Who owns what this run found, held against the beads claimed now.

    Under the verdict with the room and the coverage, and for the same reason:
    it changes no status and no exit code. What it removes is the message a
    coordinator had to write by hand for every gate owner of two waves — that
    the red on the branch was not theirs (BDL-068 S6).
    """
    from beadloom.application.gate_ownership import gate_ownership_lines

    if result.ownership is None:
        return []
    return gate_ownership_lines(result.ownership)


def _format_gate_json(result: GateResult) -> str:
    """Structured JSON: ``ok`` + per-step status + shared-shape findings."""
    steps = [
        {
            "name": step.name,
            "status": step.status,
            "passed": step.passed,
            "skipped": step.skipped,
            "summary": step.summary,
            "error": step.error,
            "findings": step.findings,
        }
        for step in result.steps
    ]
    payload: dict[str, object] = {
        "ok": result.ok,
        "steps": steps,
        "crashed": [step.name for step in result.crashed],
    }
    coverage = result.coverage
    if coverage is not None:
        payload["not_run"] = {
            "performed": list(coverage.performed),
            "not_performed": [
                {"duty": v.duty, "command": v.command, "source": v.source}
                for v in coverage.not_performed
            ],
            "unresolved": [
                {"source": u.source, "why": u.why} for u in coverage.unresolved
            ],
            "inspected": coverage.inspected,
        }
    elif result.coverage_reason is not None:
        payload["not_run"] = {"reason": result.coverage_reason}
    ownership = result.ownership
    if ownership is not None:
        from beadloom.application.gate_ownership import ownership_payload

        payload["ownership"] = ownership_payload(ownership)
    if result.instrument is not None:
        payload["instrument"] = result.instrument.payload()
    census = result.room
    if census is not None:
        payload["room"] = {
            "current": dict(census.current.dimensions),
            "not_derived": census.not_derived,
            "entered": [c.room.label for c in census.entered],
            "not_entered": [
                {"room": c.room.label, "source": c.room.source, "why": c.why}
                for c in census.not_entered
            ],
            "unresolved": [
                {"source": u.source, "why": u.why} for u in census.unresolved
            ],
        }
    elif result.room_reason is not None:
        payload["room"] = {"reason": result.room_reason}
    return json.dumps(payload, indent=2)


def _format_gate_github(result: GateResult) -> str:
    """GitHub Actions annotations — one ::error per finding + a step summary.

    Emits the valid workflow-command shape ``::error file=<path>,line=<n>::<msg>``
    (matching ``beadloom lint --format github`` / ``linter.format_github``). The
    ``file``/``line`` parameters are comma-separated key=value pairs, NOT a
    ``file=<path:line>`` colon-joined string (which GitHub does not parse).
    """
    from beadloom.application.gate import crashed_clause
    from beadloom.application.rooms import NOT_DERIVED_PREFIX, room_line

    lines: list[str] = []
    if result.instrument is not None:
        lines.append(f"::notice::{MEASURED_BY}{result.instrument.line}")
    if result.room is not None and result.room.not_derived is not None:
        lines.append(
            f"::notice::room {room_line(result.room.current)} — "
            f"{NOT_DERIVED_PREFIX}{result.room.not_derived}"
        )
    elif result.room is not None:
        entered = len(result.room.entered)
        declared = len(result.room.comparisons)
        lines.append(
            f"::notice::room {room_line(result.room.current)} — "
            f"{entered} of {declared} declared room(s) entered by this run"
        )
    elif result.room_reason is not None:
        lines.append(f"::notice::room not stated: {result.room_reason}")
    for step in result.steps:
        lines.append(f"::notice::{step.name} {step.status}: {step.summary}")
    clause = crashed_clause(result.steps)
    if clause:
        lines.append(f"::notice::{clause}")
    if result.coverage is not None and result.coverage.not_performed:
        named = ", ".join(
            f"{v.duty} (`{v.command}`)" for v in result.coverage.not_performed
        )
        lines.append(f"::notice::not run by this gate: {named}")
    elif result.coverage_reason is not None:
        lines.append(f"::notice::not run by this gate: no claim — {result.coverage_reason}")
    lines.extend(_gate_ownership_notices(result))
    for f in result.findings:
        level = "error" if f.get("severity") == "error" else "warning"
        param = _finding_github_params(f)
        msg = f"{f.get('rule', '')}: {f.get('why', '')}"
        remediation = f.get("remediation")
        if remediation:
            msg += f" — {remediation}"
        msg = msg.replace("\r\n", "%0A").replace("\n", "%0A").replace("\r", "%0A")
        lines.append(f"::{level}{param}::{msg}")
    return "\n".join(lines)


def _gate_ownership_notices(result: GateResult) -> list[str]:
    """The ownership block as GitHub notices — the same sentences, one notice each.

    The rule the attribution was made by is the first of them, so a reader of the
    annotations sees what "owned by" is a claim about (BDL-UX #329).
    """
    from beadloom.application.gate_ownership import ownership_sentences

    if result.ownership is None:
        return []
    sentences = ownership_sentences(result.ownership)
    if result.ownership.reason is not None:
        return [f"::notice::findings by owner: {sentence}" for sentence in sentences]
    return [f"::notice::{sentence}" for sentence in sentences]


def _finding_github_params(finding: dict[str, object]) -> str:
    """GitHub annotation parameter string: `` file=<path>,line=<n>`` or ``''``.

    Reads the finding's first location ``{file, line}`` and renders the
    workflow-command parameter shape (leading space, comma-separated). Returns
    an empty string for graph-level findings with no file location.
    """
    locations = finding.get("locations")
    if not isinstance(locations, list) or not locations:
        return ""
    first = locations[0]
    if not isinstance(first, dict):
        return ""
    file = first.get("file")
    if not isinstance(file, str) or not file:
        return ""
    params = [f"file={file}"]
    line = first.get("line")
    if isinstance(line, int):
        params.append(f"line={line}")
    return " " + ",".join(params)


def _finding_location(finding: dict[str, object]) -> str:
    """Extract ``file[:line]`` from a finding's first location, or empty string.

    Used by the human-readable (rich) gate report only; GitHub annotations use
    :func:`_finding_github_params` for the correct ``file=,line=`` shape.
    """
    locations = finding.get("locations")
    if not isinstance(locations, list) or not locations:
        return ""
    first = locations[0]
    if not isinstance(first, dict):
        return ""
    file = first.get("file")
    if not isinstance(file, str):
        return ""
    line = first.get("line")
    return f"{file}:{line}" if isinstance(line, int) else file
