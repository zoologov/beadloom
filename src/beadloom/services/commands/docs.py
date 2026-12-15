"""The ``docs`` command group: generate, polish, site, audit."""
# beadloom:component=cli-commands

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

import click

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from beadloom.application.doc_spaces import SpacesReport, TrackerRead
    from beadloom.application.site.moved_pages import RetiredPages
    from beadloom.application.site.scaffold import ScaffoldReport
    from beadloom.application.site.source_ref import SourceRef

from beadloom.services.commands._root import announce_instrument, main


# beadloom:domain=onboarding
@main.group()
def docs() -> None:
    """Documentation generation and management."""


@docs.command("generate")
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def docs_generate(*, project: Path | None) -> None:
    """Generate doc skeletons from the architecture graph."""
    from beadloom.onboarding.doc_generator import generate_skeletons

    project_root = project or Path.cwd()
    result = generate_skeletons(project_root)
    click.echo(
        f"Created {result['files_created']} files, skipped {result['files_skipped']} existing"
    )


@docs.command("polish")
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
@click.option(
    "--ref-id",
    default=None,
    help="Polish specific node docs only.",
)
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["text", "json"]),
    default="text",
    help="Output format (default: text).",
)
def docs_polish(
    *,
    project: Path | None,
    ref_id: str | None,
    fmt: str,
) -> None:
    """Output structured data for AI agent to enrich documentation."""
    from beadloom.onboarding.doc_generator import format_polish_text, generate_polish_data

    project_root = project or Path.cwd()
    data = generate_polish_data(project_root, ref_id=ref_id)
    if fmt == "json":
        click.echo(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        click.echo(format_polish_text(data))


@docs.command("site")
@click.option(
    "--out",
    "out_dir",
    type=click.Path(file_okay=False, path_type=Path),
    default=None,
    help="Output directory for the generated site tree (default: site/).",
)
@click.option(
    "--federated",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="A federated.json for the landscape map (consumed by a later showcase).",
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
@click.option(
    "--pages-workflow",
    is_flag=True,
    default=False,
    help="Also write .github/workflows/beadloom-portal.yml, which publishes the portal "
    "to GitHub Pages; a workflow beadloom did not write, or one edited by hand, is kept.",
)
def docs_site(
    *,
    out_dir: Path | None,
    federated: Path | None,
    project: Path | None,
    pages_workflow: bool,
) -> None:
    """Generate the project's portal: a VitePress site built from the architecture graph.

    Reads the indexed graph read-only and emits an architecture overview,
    one page per node, the dashboard, the landscape and the VitePress nav —
    under --out (default site/) — with the identity declared under `site:` in
    .beadloom/config.yml. Writes the portal scaffold (theme, viewer,
    package.json, lockfile, VitePress config, browser tests) from the installed
    package, never over a file it did not write, then copies .beadloom/site/
    last. Never writes into the source docs/ tree.

    With --pages-workflow, also writes the GitHub Pages workflow that
    regenerates, builds and deploys the portal under the declared base.
    """
    from beadloom.application.site import generate_site
    from beadloom.application.site.pages_workflow import PagesWorkflowError, site_dir_of
    from beadloom.application.site.site_config import SiteConfigError
    from beadloom.infrastructure.db import connection
    from beadloom.onboarding.ignore_block import PORTAL_DIR

    project_root = project or Path.cwd()
    db_path = project_root / ".beadloom" / "beadloom.db"
    if not db_path.exists():
        click.echo("Error: database not found. Run `beadloom reindex` first.", err=True)
        sys.exit(1)

    # The default is the directory `init` names in .gitignore, read from one place.
    out = out_dir if out_dir is not None else project_root / PORTAL_DIR
    if pages_workflow:
        try:
            site_dir_of(project_root, out)
        except PagesWorkflowError as exc:
            click.echo(f"Error: {exc}", err=True)
            sys.exit(1)
    try:
        with connection(db_path) as conn:
            result = generate_site(conn, out, project_root=project_root, federated=federated)
    except SiteConfigError as exc:
        click.echo("Error: the `site:` block of .beadloom/config.yml cannot be used:", err=True)
        for refusal in exc.refusals:
            click.echo(f"  - {refusal.where}: {refusal.why}", err=True)
            click.echo(f"    -> {refusal.remediation}", err=True)
        sys.exit(1)
    click.echo(f"Generated {len(result.written)} files under {out}")
    _echo_scaffold_report(result.scaffold, out, result.moved_pages)
    _warn_about_the_base(project_root)
    _warn_about_an_unpublished_commit(result.source_ref)
    if pages_workflow:
        _write_pages_workflow(project_root, out)


def _warn_about_the_base(project_root: Path) -> None:
    """Warn on stderr when the base cannot match the project's GitHub Pages path.

    The origin remote is read for this and for nothing else; the exit code is
    the generation's own.
    """
    from beadloom.application.site.pages_base import base_warning
    from beadloom.application.site.repository_link import origin_remote
    from beadloom.application.site.site_config import site_config_of

    warning = base_warning(site_config_of(project_root).base, origin_remote(project_root))
    if warning is not None:
        click.echo(warning, err=True)


def _warn_about_an_unpublished_commit(source_ref: SourceRef | None) -> None:
    """Warn on stderr when the portal was built from a commit no remote branch holds.

    Its source links then name a branch standing in for it, or the commit
    itself when none can (BDL-080 S4c); the exit code is the generation's own.
    """
    from beadloom.application.site.source_ref import unpublished_warning

    warning = unpublished_warning(source_ref)
    if warning is not None:
        click.echo(warning, err=True)


def _write_pages_workflow(project_root: Path, out: Path) -> None:
    """Write the Pages workflow for the portal at *out*, and say what became of it."""
    from beadloom import __version__
    from beadloom.application.site.pages_workflow import (
        PagesWorkflowError,
        write_pages_workflow,
    )
    from beadloom.application.site.site_config import site_config_of

    try:
        report = write_pages_workflow(
            project_root,
            out_dir=out,
            base=site_config_of(project_root).base,
            version=__version__,
        )
    except PagesWorkflowError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)
    branch = f"branch {report.branch}" if report.branch else "no branch"
    click.echo(
        f"Pages workflow: {report.path} {report.outcome} (base {report.base}, "
        f"Node {report.node_major}, portal {report.site_dir}/, {branch})"
    )
    if not report.branch and report.outcome != "kept":
        click.echo(
            f"{report.path} names no branch: git records no default branch for `origin` "
            "(origin/HEAD), so every push starts a run that deploys only from the "
            "default branch. To name it, run `git remote set-head origin --auto` and "
            "`beadloom docs site --pages-workflow` again.",
            err=True,
        )
    if report.outcome == "kept":
        click.echo(f"Kept {report.path}: it {report.reason}", err=True)
        click.echo(f"  -> {report.remediation}", err=True)


def _echo_scaffold_report(
    report: ScaffoldReport, out: Path, moved: RetiredPages | None = None
) -> None:
    """Say what happened to each scaffold file, and name every one that was kept.

    *moved* is the node pages removed from a section their node's page has left
    (BDL-081 R2): counted on the same line, and a section they leave empty is
    counted with the empty folders.
    """
    moved_pages = moved.pages if moved is not None else ()
    moved_folders = moved.folders if moved is not None else ()
    folders = len(report.retired_folders) + len(moved_folders)
    click.echo(
        f"Scaffold (beadloom {report.version}): {len(report.written)} written, "
        f"{len(report.updated)} updated, {len(report.unchanged)} unchanged, "
        f"{len(report.retired)} retired, {folders} empty folders retired, "
        f"{len(moved_pages)} moved pages retired, "
        f"{len(report.overridden)} copied from .beadloom/site/"
    )
    if not report.kept:
        return
    click.echo(
        f"Kept {len(report.kept)} file(s) under {out} that beadloom did not write "
        "or that were edited by hand; the shipped version was not written over them:",
        err=True,
    )
    for kept in report.kept:
        click.echo(f"  - {kept.path}: {kept.reason}", err=True)
        click.echo(f"    -> {kept.remediation}", err=True)


@docs.command("audit")
@click.option("--json", "output_json", is_flag=True, help="Output as JSON.")
@click.option("--stale-only", is_flag=True, help="Show only stale mentions.")
@click.option("--verbose", "verbose_flag", is_flag=True, help="Show fresh and unmatched too.")
@click.option(
    "--path",
    "scan_paths",
    multiple=True,
    help="Custom scan paths (glob patterns).",
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
@click.option(
    "--fail-if",
    "fail_if_expr",
    type=str,
    default=None,
    help="Exit non-zero when condition met (e.g., stale>0, stale>5).",
)
def docs_audit(
    *,
    output_json: bool,
    stale_only: bool,
    verbose_flag: bool,
    scan_paths: tuple[str, ...],
    project: Path | None,
    fail_if_expr: str | None,
) -> None:
    """Detect stale facts in project documentation."""
    from beadloom.doc_sync.audit import (
        fail_condition_triggered,
        metric_value,
        parse_fail_condition,
        run_audit,
    )
    from beadloom.infrastructure.db import connection

    # Validate --fail-if early (before doing any work)
    fail_condition: tuple[str, str, int] | None = None
    if fail_if_expr is not None:
        fail_condition = parse_fail_condition(fail_if_expr)

    project_root = project or Path.cwd()
    db_path = project_root / ".beadloom" / "beadloom.db"

    if not db_path.exists():
        click.echo("Error: database not found. Run `beadloom reindex` first.", err=True)
        sys.exit(1)

    with connection(db_path) as conn:
        result = run_audit(
            project_root,
            conn,
            scan_paths=list(scan_paths) if scan_paths else None,
        )

    stale = [f for f in result.findings if f.status == "stale"]
    fresh = [f for f in result.findings if f.status == "fresh"]

    if output_json:
        _docs_audit_json(
            result,
            stale,
            fresh,
            fail_condition=fail_condition,
            project_root=project_root,
        )
    else:
        _docs_audit_rich(
            result,
            stale,
            fresh,
            stale_only=stale_only,
            verbose=verbose_flag,
            project_root=project_root,
        )

    # CI gate check (after output so user sees results)
    if fail_condition is not None:
        metric, op, threshold = fail_condition
        counts = {
            "stale_count": len(stale),
            "unverified_count": len(result.unverified_facts),
        }
        if fail_condition_triggered(fail_condition, **counts):
            unit = "unverified fact(s)" if metric == "unverified" else "stale mention(s)"
            click.echo(
                f"CI gate triggered: {metric_value(metric, **counts)} {unit} "
                f"(threshold: {metric}{op}{threshold})",
                err=True,
            )
            sys.exit(1)


def _scan_surface_json(
    surface: object, project_root: Path | None
) -> dict[str, object]:
    """Project the scan surface: which docs were read, which were not, and why.

    A count of findings over an unstated surface is the defect BDL-UX #173
    recorded; the audit therefore publishes the surface it ran over, not only
    what it found on it.
    """
    from beadloom.doc_sync.scanner import ScanSurface

    if not isinstance(surface, ScanSurface):
        return {}

    root = (project_root or Path.cwd()).resolve()

    def _rel(path: Path) -> str:
        try:
            return str(path.resolve().relative_to(root))
        except ValueError:
            return str(path)

    return {
        "files_scanned": len(surface.scanned),
        "files_excluded": len(surface.excluded),
        "files_count_suppressed": len(surface.count_suppressed),
        "excluded": [
            {"path": _rel(entry.path), "reason": entry.reason}
            for entry in surface.excluded
        ],
        "count_suppressed": [_rel(path) for path in surface.count_suppressed],
    }


def _docs_audit_json(
    result: object,
    stale: Sequence[object],
    fresh: Sequence[object],
    *,
    fail_condition: tuple[str, str, int] | None = None,
    project_root: Path | None = None,
) -> None:
    """Emit docs audit results as JSON."""
    from beadloom.doc_sync.audit import AuditFinding, AuditResult

    assert isinstance(result, AuditResult)

    facts_out: dict[str, dict[str, str | int]] = {}
    for name, fact in result.facts.items():
        facts_out[name] = {"value": fact.value, "source": fact.source}

    stale_out: list[dict[str, str | int]] = []
    for finding in stale:
        assert isinstance(finding, AuditFinding)
        stale_out.append(
            {
                "file": str(finding.mention.file.name),
                "line": finding.mention.line,
                "fact": finding.mention.fact_name,
                "mentioned": str(finding.mention.value),
                "actual": str(finding.fact.value),
            }
        )

    fresh_out: list[dict[str, str | int | float]] = []
    for finding in fresh:
        assert isinstance(finding, AuditFinding)
        fresh_out.append(
            {
                "file": str(finding.mention.file.name),
                "line": finding.mention.line,
                "fact": finding.mention.fact_name,
                "mentioned": str(finding.mention.value),
                "tolerance": finding.tolerance,
            }
        )

    unmatched_out: list[dict[str, str | int]] = []
    for mention in result.unmatched:
        unmatched_out.append(
            {
                "file": str(mention.file.name),
                "line": mention.line,
                "value": str(mention.value),
                "context": mention.context,
            }
        )

    # Version tokens this run gave to another product -- ``bd 1.0.4``,
    # ``CPython 3.13.7``. Reported rather than dropped, with the vocabulary that
    # decided them, so the exemption is visible to a consumer too (BDL-UX #253).
    attributed_out: list[dict[str, str | int]] = [
        {
            "file": str(mention.file.name),
            "line": mention.line,
            "value": str(mention.value),
            "subject": str(mention.subject),
        }
        for mention in result.attributed
    ]
    subjects_out: list[dict[str, str]] = [
        {"name": name, "origin": origin} for name, origin in result.subjects.origins
    ]
    # Version tokens naming a subject the environment could not confirm HERE --
    # ``git 2.49.0`` in a directory with no ``.git``. Neither this project's
    # claim nor a confirmed foreign release, so the audit declines to judge
    # them and reports both the tokens and the reason (BDL-UX #266).
    unjudged_out: list[dict[str, str | int]] = [
        {
            "file": str(mention.file.name),
            "line": mention.line,
            "value": str(mention.value),
            "subject": str(mention.subject),
        }
        for mention in result.unjudged
    ]
    unresolved_out: list[dict[str, str]] = [
        {"name": name, "reason": reason}
        for name, reason in result.subjects.unresolved_origins
    ]

    coverage_out: dict[str, dict[str, object]] = {
        name: {
            "status": cov.status,
            "mentions": cov.mentions,
            "reason": cov.reason,
        }
        for name, cov in sorted(result.coverage.items())
    }
    unverified = result.unverified_facts
    # The three populations, each named rather than left to be derived: what was
    # checked, what this project declares no value for, and what it declares and
    # nobody stated. Added in 3.0.1 beside the existing keys, never instead of
    # them — anything parsing the 3.0.0 payload keeps working.
    not_applicable_out: dict[str, dict[str, str]] = {
        name: {"reason": reason}
        for name, reason in sorted(result.not_applicable.items())
    }

    data: dict[str, object] = {
        "facts": facts_out,
        "stale": stale_out,
        "fresh": fresh_out,
        "unmatched": unmatched_out,
        "coverage": coverage_out,
        "verified_facts": result.verified_facts,
        "unverified_facts": unverified,
        "not_applicable": not_applicable_out,
        "attributed_versions": attributed_out,
        "unjudged_versions": unjudged_out,
        "version_subjects": subjects_out,
        "unresolved_version_subjects": unresolved_out,
        "scan_surface": _scan_surface_json(result.surface, project_root),
        "summary": {
            "stale_count": len(stale_out),
            "fresh_count": len(fresh_out),
            "unmatched_count": len(unmatched_out),
            "declared_fact_count": len(result.facts),
            "verified_fact_count": len(result.facts) - len(unverified),
            "unverified_count": len(unverified),
            "unreadable_count": sum(
                1 for cov in result.coverage.values() if cov.status == "unreadable"
            ),
            "not_applicable_count": len(not_applicable_out),
            "attributed_version_count": len(attributed_out),
            "unjudged_version_count": len(unjudged_out),
        },
    }

    if fail_condition is not None:
        from beadloom.doc_sync.audit import fail_condition_triggered, metric_value

        metric, op, threshold = fail_condition
        counts = {"stale_count": len(stale_out), "unverified_count": len(unverified)}
        data["ci_gate"] = {
            "expression": f"{metric}{op}{threshold}",
            "stale_count": len(stale_out),
            "metric_value": metric_value(metric, **counts),
            "threshold": threshold,
            "triggered": fail_condition_triggered(fail_condition, **counts),
        }

    click.echo(json.dumps(data, indent=2, ensure_ascii=False))


def _format_tolerance(tolerance: float) -> str:
    """Format tolerance for CLI display.

    Returns ``"OK"`` for exact match (0.0) or ``"OK (tolerance: +/-N%)"``
    for non-zero tolerance.
    """
    if tolerance <= 0.0:
        return "OK"
    pct = int(tolerance * 100)
    return f"OK (tolerance: \u00b1{pct}%)"



def _coverage_note(coverage: object) -> str:
    """Rich markup stating what the run checked for one fact."""
    from beadloom.doc_sync.audit_coverage import (
        COVERAGE_NOT_COVERED,
        COVERAGE_UNREADABLE,
        FactCoverage,
    )

    if not isinstance(coverage, FactCoverage):
        return ""
    if coverage.status == COVERAGE_NOT_COVERED:
        return "[yellow]-- NOT VERIFIED: no document states it[/yellow]"
    if coverage.status == COVERAGE_UNREADABLE:
        return f"[yellow]-- NOT VERIFIED: {coverage.reason}[/yellow]"
    return f"[green]-- {coverage.mentions} mention(s) checked[/green]"


def _print_coverage_summary(console: object, result: object) -> None:
    """Print how much of the declared surface this run actually covered.

    ``N mention(s) fresh`` is a count of what the audit FOUND; it is silent
    about the facts nothing was found for and about the documents that were
    never opened.  Both are printed here, because a number whose coverage is
    unstated reads as a clean bill of health (BDL-UX #173).

    The third population is printed only when it is non-empty.  A project all of
    whose declared facts apply — this repository is one — reads exactly as it
    did before 3.0.1, and a project that lost a fact is told which one and why.
    """
    from rich.console import Console

    from beadloom.doc_sync.audit import AuditResult

    assert isinstance(console, Console)
    assert isinstance(result, AuditResult)

    declared = len(result.facts)
    unverified = result.unverified_facts
    verified = declared - len(unverified)
    style = "green" if not unverified else "yellow"
    console.print(
        f"[{style}]{verified} of {declared} declared fact(s) verified"
        + (f"; NOT VERIFIED: {', '.join(unverified)}" if unverified else "")
        + f"[/{style}]"
    )

    for name, reason in sorted(result.not_applicable.items()):
        console.print(f"[yellow]-- NOT APPLICABLE to this project: {name} — {reason}[/yellow]")

    surface = result.surface
    if surface is not None:
        line = f"[dim]{len(surface.scanned)} document(s) scanned"
        if surface.excluded:
            line += f", {len(surface.excluded)} not read"
        if surface.count_suppressed:
            line += (
                f", {len(surface.count_suppressed)} scanned for versions only"
                " (file-type heuristic)"
            )
        console.print(line + " -- `--verbose` names them[/dim]")

    _print_attributed_versions(console, result)
    _print_unjudged_versions(console, result)
    console.print()


def _print_attributed_versions(console: object, result: object) -> None:
    """Name the version tokens this run gave to another product.

    A rule about which sentences the audit checks is only honest while a reader
    can see it applied. These tokens were read as another product's release --
    ``bd 1.0.4``, ``CPython 3.13.7`` -- so they were never compared against this
    project's version, and printing the count with the subjects is what keeps
    that from being an invisible exemption (BDL-UX #253).
    """
    from rich.console import Console

    from beadloom.doc_sync.audit import AuditResult

    assert isinstance(console, Console)
    assert isinstance(result, AuditResult)

    if not result.attributed:
        return

    per_subject = Counter(
        str(mention.subject) for mention in result.attributed
    )
    named = ", ".join(
        f"{subject} x{count}" for subject, count in sorted(per_subject.items())
    )
    console.print(
        f"[dim]{len(result.attributed)} version token(s) attributed to another"
        f" subject and not compared: {named}[/dim]"
    )


def _print_unjudged_versions(console: object, result: object) -> None:
    """Name the version tokens this run declined to judge, and why.

    A subject confirmed by the environment rather than by a file the project
    ships -- ``git`` -- cannot be confirmed in a directory built by
    ``git archive``, and the absent marker is not a denial. The token is
    exempt for a reason that belongs to the DIRECTORY, so it is reported apart
    from the attributed ones, with the reason the vocabulary recorded
    (BDL-UX #266).
    """
    from rich.console import Console

    from beadloom.doc_sync.audit import AuditResult

    assert isinstance(console, Console)
    assert isinstance(result, AuditResult)

    if not result.unjudged:
        return

    reasons = dict(result.subjects.unresolved_origins)
    per_subject = Counter(str(mention.subject) for mention in result.unjudged)
    named = ", ".join(
        f"{subject} x{count}"
        f" ({reasons.get(subject.casefold().replace('_', '-'), 'unconfirmed')})"
        for subject, count in sorted(per_subject.items())
    )
    console.print(
        f"[dim]{len(result.unjudged)} version token(s) the audit could not"
        f" judge here: {named}[/dim]"
    )


def _docs_audit_rich(
    result: object,
    stale: Sequence[object],
    fresh: Sequence[object],
    *,
    stale_only: bool,
    verbose: bool,
    project_root: Path | None = None,
) -> None:
    """Emit docs audit results with Rich formatting.

    A document's path and what was read from it are escaped before Rich reads a
    line as markup: a path such as ``docs/app/[slug]/`` printed as ``docs/app//``
    (``beadloom-2mj3.19``).
    """
    from rich.console import Console
    from rich.markup import escape

    from beadloom.doc_sync.audit import AuditFinding, AuditResult

    assert isinstance(result, AuditResult)

    _root = (project_root or Path.cwd()).resolve()

    def _rel_path(file_path: Path) -> str:
        """Return path relative to project root, falling back to name, escaped for Rich.

        Resolved first: the scanner hands back paths as they were globbed
        (relative when the project root is relative), and comparing those to an
        absolute root printed every document as a bare file name — thirty-three
        identical ``SPEC.md`` lines that named nothing.
        """
        try:
            return escape(str(file_path.resolve().relative_to(_root)))
        except ValueError:
            return escape(str(file_path.name))

    console = Console()

    # Title
    console.print()
    console.print("Documentation Audit", style="bold")
    console.print("[bold]" + "=" * 50 + "[/bold]")
    console.print()

    # Fact labels that need disambiguation suffixes
    _fact_suffixes: dict[str, str] = {
        "test_count": " (symbols)",
    }

    # Ground Truth — every declared fact carries what the run CHECKED for it.
    # The block used to list nine facts next to a count of thirteen
    # verifications that were all of ONE of them (BDL-UX #173); the coverage
    # note sits on the fact so the two can no longer be read as each other.
    console.print("[bold]Ground Truth[/bold] (from project state)")
    for name, fact in sorted(result.facts.items()):
        label = name.replace("_", " ") + _fact_suffixes.get(name, "")
        console.print(
            f"  {label}: [cyan]{escape(str(fact.value))}[/cyan]"
            f"  {_coverage_note(result.coverage.get(name))}"
        )
    console.print()
    _print_coverage_summary(console, result)

    # Stale Mentions
    if stale:
        console.print("[bold red]Stale Mentions[/bold red]")
        console.print("[dim]" + "-" * 50 + "[/dim]")
        stale_files: set[str] = set()
        for finding in stale:
            assert isinstance(finding, AuditFinding)
            fname = _rel_path(finding.mention.file)
            stale_files.add(fname)
            console.print(
                f"  {fname}:{finding.mention.line:<12}"
                f" {finding.mention.fact_name:<16}"
                f' [red]"{escape(str(finding.mention.value))}"[/red]'
                f" -> {escape(str(finding.fact.value))}"
            )
        console.print()
        console.print(
            f"  [bold red]{len(stale)} stale mention(s) across"
            f" {len(stale_files)} file(s)[/bold red]"
        )
        console.print()
    else:
        console.print("[green]No stale mentions found.[/green]")
        console.print()

    # Fresh (verified)
    if not stale_only and fresh:
        console.print("[bold green]Fresh (verified)[/bold green]")
        console.print("[dim]" + "-" * 50 + "[/dim]")
        for finding in fresh:
            assert isinstance(finding, AuditFinding)
            fname = _rel_path(finding.mention.file)
            tol_label = _format_tolerance(finding.tolerance)
            console.print(
                f"  {fname}:{finding.mention.line:<12}"
                f" {finding.mention.fact_name:<16}"
                f' [green]"{escape(str(finding.mention.value))}"[/green]'
                f" [green]{tol_label}[/green]"
            )
        console.print()
        console.print(f"  [green]{len(fresh)} verified mention(s)[/green]")
        console.print()

    # The documents the run never read (only in verbose mode)
    if verbose and result.surface is not None:
        surface = result.surface
        if surface.excluded:
            console.print("[dim]Documents Not Read[/dim]")
            console.print("[dim]" + "-" * 50 + "[/dim]")
            for entry in surface.excluded:
                console.print(
                    f"  [dim]{_rel_path(entry.path)} -- {escape(entry.reason)}[/dim]"
                )
            console.print()
        if surface.count_suppressed:
            console.print("[dim]Counts Suppressed (versions still checked)[/dim]")
            console.print("[dim]" + "-" * 50 + "[/dim]")
            for path in surface.count_suppressed:
                console.print(
                    f"  [dim]{_rel_path(path)} -- file type carries too many "
                    f"example numbers to read counts from[/dim]"
                )
            console.print()

    # Unmatched (only in verbose mode)
    if verbose and result.unmatched:
        console.print("[dim]Unmatched Numbers (ignored)[/dim]")
        console.print("[dim]" + "-" * 50 + "[/dim]")
        for mention in result.unmatched:
            fname = _rel_path(mention.file)
            console.print(
                f"  [dim]{fname}:{mention.line:<12}"
                f' "{escape(str(mention.value))}" -- no keyword match (skipped)[/dim]'
            )
        console.print()


def _echo_per_kind(report: object) -> None:
    """Say what each document KIND contributed, and what nobody could read.

    The global ``NOT CHECKED`` line above is an OR over the corpus: it goes
    silent the moment one document carries one row, so it can see a check that is
    blind everywhere and not one that is blind on a whole document kind (review
    BDL-061.15 M2 — all eleven ``BRIEF.md`` here contribute zero to all four
    content checks, and that line was green throughout).

    Both trailing lines are silent when they have nothing to say. A per-kind
    block that prints "all read" for every kind on every run is how the one line
    that matters goes unread.
    """
    for cov in report.by_kind:  # type: ignore[attr-defined]
        if cov.is_unread:
            click.echo(
                f"  NO CHECK READS: {cov.kind} — {cov.documents} document(s), "
                f"and no goal, decision, risk or open question in any of them"
            )
    for path, reason in report.unreadable:  # type: ignore[attr-defined]
        click.echo(f"  UNREADABLE: {path} — {reason}; judged by nothing")


@docs.command("quality")
@click.option("--json", "output_json", is_flag=True, help="Output as JSON.")
@click.option(
    "--check",
    "only_checks",
    multiple=True,
    help="Report only these checks (repeatable).",
)
@click.option(
    "--strict",
    is_flag=True,
    help="Exit 1 when any finding is reported (default: warn, exit 0).",
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def docs_quality(
    *,
    output_json: bool,
    only_checks: tuple[str, ...],
    strict: bool,
    project: Path | None,
) -> None:
    """Check planning documents against the shipped writing standard.

    Five properties, each a ``warn``: a goal with a measurable clause, a
    decision carrying a reason, a risk carrying a mitigation, no ``Pending``
    question inside an ``Approved`` document, and no unfilled template
    placeholder. Exits 0 with findings unless ``--strict`` is given, so no
    adopter's green project turns red on upgrade.
    """
    from beadloom.application.doc_shape import (
        planning_document_globs,
        planning_documents,
    )
    from beadloom.application.planning_report import CHECK_NAMES, planning_report

    project_root = project or Path.cwd()
    instrument = announce_instrument(project_root)
    unknown = [c for c in only_checks if c not in CHECK_NAMES]
    if unknown:
        click.echo(
            f"Error: unknown check(s) {', '.join(unknown)} — "
            f"allowed: {', '.join(CHECK_NAMES)}",
            err=True,
        )
        sys.exit(1)

    documents = planning_documents(project_root)
    report = planning_report(documents, project_root=project_root)
    all_findings = report.findings
    findings = [
        f for f in all_findings if not only_checks or f.check in only_checks
    ]

    if output_json:
        click.echo(
            json.dumps(
                {
                    "documents": report.documents,
                    "globs": list(planning_document_globs(project_root)),
                    "checks": {
                        name: {
                            "findings": sum(
                                1 for f in all_findings if f.check == name
                            ),
                            "read": report.applicable.get(name, 0),
                        }
                        for name in CHECK_NAMES
                    },
                    "conventions": [
                        {
                            "kind": convention.kind,
                            "section": convention.section,
                            "carried": convention.carried,
                            "total": convention.total,
                        }
                        for convention in report.structure.conventions
                    ],
                    "kinds_judged": list(report.structure.kinds_judged),
                    "read_nothing": list(report.checks_that_read_nothing),
                    # Per KIND, because the list above is an OR over the whole
                    # corpus and cannot see a check blind on one document kind.
                    "kinds": {
                        cov.kind: {
                            "documents": cov.documents,
                            "unreadable": cov.unreadable,
                            "read": dict(cov.applicable),
                            "read_nothing": list(cov.checks_that_read_nothing),
                        }
                        for cov in report.quality.by_kind
                    },
                    "kinds_read_by_nothing": list(
                        report.quality.kinds_that_read_nothing
                    ),
                    # The table population `decision-reason` was offered, both halves,
                    # zero included (BDL-UX #367).
                    "decision_tables": {
                        "judged": report.quality.decision_tables,
                        "enclosed": report.quality.enclosed_tables,
                        "not_classified": len(report.quality.unclassified),
                    },
                    "unclassified": [
                        {
                            "path": table.path,
                            "line": table.line,
                            "section": table.section,
                            "header": table.header,
                            "rows": table.rows,
                        }
                        for table in report.quality.unclassified
                    ],
                    "unreadable": [
                        {"path": path, "reason": reason}
                        for path, reason in report.quality.unreadable
                    ],
                    "findings": [
                        {
                            "check": f.check,
                            "path": f.path,
                            "line": f.line,
                            "excerpt": f.excerpt,
                            "why": f.why,
                            "remediation": f.remediation,
                        }
                        for f in findings
                    ],
                    "instrument": instrument.payload(),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    elif not documents:
        # A skip always says why (S1's discipline): "no findings" over no
        # documents is not a clean bill of health.
        click.echo(
            instrument.measured(
                "No planning documents found under "
                f"{', '.join(planning_document_globs(project_root))} — nothing checked. "
                "Set `doc_quality.paths` in .beadloom/config.yml to point at yours."
            )
        )
    else:
        for f in findings:
            click.echo(f"  [warn] {f.path}:{f.line} ({f.check}) {f.why}")
            click.echo(f"         {f.excerpt}")
        click.echo("")
        quality = report.quality
        for table in quality.unclassified:
            # A verdict, not a finding: the table states reasons and the check
            # cannot see whether its rows are decisions, so it names the table
            # instead of judging it (BDL-UX #213).
            click.echo(
                f"  NOT CLASSIFIED: {table.path}:{table.line} "
                f"({table.rows} row(s)) under '{table.section}' — "
                f"{table.header}; judged by nothing"
            )
        if quality.unclassified:
            click.echo("")
        # Printed on every run, zero included: a population line that printed only
        # above zero could not show the subsection tables of an `## Axes` section
        # leaving the list above for the judged population (BDL-UX #367).
        click.echo(
            f"  decision-reason tables: {quality.decision_tables} judged "
            f"({quality.enclosed_tables} placed by the declared section enclosing their "
            f"heading), {len(quality.unclassified)} not classified "
            f"({sum(table.rows for table in quality.unclassified)} row(s))"
        )
        for name in CHECK_NAMES:
            count = sum(1 for f in all_findings if f.check == name)
            read = report.applicable.get(name, 0)
            click.echo(f"  {name}: {count} finding(s) over {read} read")
        for convention in report.structure.conventions:
            # A statement about the project's CONVENTION, not about a document:
            # below a majority, no document is reported for the section.
            click.echo(
                f"  CONVENTION: {convention.kind} documents do not carry "
                f"{convention.section} ({convention.ratio}) — no document is "
                f"reported for it"
            )
        blind = report.checks_that_read_nothing
        if blind:
            # Unverifiable is not clean — the same statement `docs audit` makes
            # about a fact no document states (BDL-UX #173).
            click.echo(
                f"  NOT CHECKED: {', '.join(blind)} — no document carried "
                f"anything for these to read"
            )
        _echo_per_kind(report.quality)
        click.echo(f"  {instrument.measured(f'{report.documents} document(s) read')}")

    if strict and findings:
        sys.exit(1)


# beadloom:component=cli-commands
def epic_bead_statuses(project_root: Path) -> TrackerRead:
    """Bead statuses grouped by epic key, and which tracker answered.

    Two independent sources, tried in order, because a single one makes the
    check quieter the moment it disappears: ``bd list --all --json`` when the
    binary is installed, and the tracked ``.beads/issues.jsonl`` export when it
    is not. ``statuses`` is ``None`` when neither answered — reported as such,
    never as an epic with no closed beads. A skip says why, and so does a read:
    the gate reads the export alone, so the two entry points can differ on one
    tree and the source is printed rather than assumed (`beadloom-mr2l.74`).

    ``--all`` is load-bearing: ``bd list`` omits closed beads by default, and the
    relation this feeds asks specifically about epics whose beads ARE closed.
    """
    from beadloom.application.doc_spaces import (
        TRACKER_BD,
        TrackerRead,
        beads_by_epic,
        read_tracker_export,
    )

    records: list[Mapping[str, object]] | None = _bd_records(project_root)
    if records is None:
        return read_tracker_export(project_root)
    return TrackerRead(beads_by_epic(records), TRACKER_BD)


# beadloom:component=cli-commands
def _bd_records(project_root: Path) -> list[Mapping[str, object]] | None:
    """Every tracker record ``bd`` knows about, or ``None`` when it cannot say."""
    from beadloom.services.bd_seam import BdUnavailableError, run_bd

    try:
        result = run_bd(["list", "--all", "--json"], cwd=str(project_root))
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
    return [r for r in payload if isinstance(r, dict)]


@docs.command("spaces")
@click.option("--json", "output_json", is_flag=True, help="Output as JSON.")
@click.option(
    "--strict",
    is_flag=True,
    help="Exit 1 when any finding is reported (default: warn, exit 0).",
)
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def docs_spaces(*, output_json: bool, strict: bool, project: Path | None) -> None:
    """Report the three documentation spaces and where intent did not reach reality.

    TO-BE records intent, AS-IS records reality and is what ``sync-check`` holds
    against the code, and WORKING is ephemeral and exempt from freshness by
    declaration. An epic with closed beads that declared a node with no AS-IS
    document is reported. Exits 0 with findings unless ``--strict`` is given, so
    no adopter's green project turns red on upgrade.
    """
    from beadloom.application.doc_spaces import spaces_report
    from beadloom.infrastructure.db import open_db

    project_root = project or Path.cwd()
    tracker = epic_bead_statuses(project_root)
    conn = open_db(project_root / ".beadloom" / "beadloom.db")
    report = spaces_report(
        conn, project_root, beads=tracker.statuses, tracker_source=tracker.source
    )

    if output_json:
        click.echo(json.dumps(_spaces_json(report, tracker), indent=2))
    else:
        _spaces_rich(report, tracker=tracker)

    if strict and report.findings:
        sys.exit(1)


# beadloom:component=cli-commands
def _spaces_json(report: SpacesReport, tracker: TrackerRead) -> dict[str, object]:
    """The report as data, so a caller reads exit codes and JSON, never lines."""
    return {
        "populations": dict(report.populations),
        "epics": report.epics,
        "epics_with_closed_beads": report.epics_with_closed_beads,
        "epics_declaring_nodes": report.epics_declaring_nodes,
        "epics_declaring_nothing": report.epics_declaring_nothing,
        "unresolved_epics": list(report.unresolved_epics),
        "unresolved_reasons": dict(report.unresolved_reasons),
        "refs_checked": report.refs_checked,
        "relation_checked": report.relation_checked,
        "tracker_read": tracker.statuses is not None,
        "tracker_source": tracker.source,
        "epics_unknown_to_tracker": list(report.epics_unknown_to_tracker),
        "documents_outside_declared_root": list(report.documents_outside_declared_root),
        "working": {
            "documents": report.working_documents,
            "exempt_from_freshness": report.working_exempt,
            "reason": report.working_reason,
            "reach": dict(report.working_reach),
            # Null rather than absent, and never a second computation of the
            # count: this command runs no freshness check, so it does not know
            # how many PAIRS the exemption excused. `beadloom ci` does, because
            # its sync-check step measured it in the same run.
            "pairs_excused": report.pairs_excused,
        },
        "findings": [
            {
                "rule": f.rule,
                "path": f.path,
                "line": f.line,
                "why": f.why,
                "remediation": f.remediation,
            }
            for f in report.findings
        ],
    }


# beadloom:component=cli-commands
def _spaces_rich(report: SpacesReport, *, tracker: TrackerRead) -> None:
    """The human rendering: every denominator visible beside every count."""
    from beadloom.application.doc_spaces import describe_unresolved

    populations = dict(report.populations)
    for space in ("to_be", "as_is", "working"):
        click.echo(f"  {space}: {populations.get(space, 0)} document(s)")
    if report.working_exempt:
        # "N WORKING document(s) exempt" was read as a count of excused sync
        # pairs, which was 0 on the tree where this line said 55. The space is
        # named, so the number cannot stand in for the other population.
        click.echo(
            f"  {report.working_documents} WORKING document(s) in the exempt "
            f"space — {report.working_reason}"
        )
        for label, reached in report.working_reach.items():
            click.echo(f"    {label}: {reached} document(s) excused")
    if report.documents_outside_declared_root:
        click.echo(
            f"  {len(report.documents_outside_declared_root)} document(s) placed by "
            f"kind outside their space's declared roots"
        )
    click.echo("")
    for finding in report.findings:
        click.echo(f"  [warn] {finding.path}:{finding.line} ({finding.rule}) {finding.why}")
        click.echo(f"         {finding.remediation}")
    click.echo("")
    click.echo(
        f"  {report.epics_with_closed_beads} of {report.epics} epic(s) have closed "
        f"beads; {report.epics_declaring_nodes} declare a node; "
        f"{report.refs_checked} node declaration(s) held against the AS-IS space"
    )
    if report.epics_declaring_nothing:
        # The denominator that moved, said out loud. A count that gets smaller
        # without saying why is BDL-UX #174's equation.
        click.echo(
            f"  NOT CHECKED: {report.epics_declaring_nothing} epic(s) declare no "
            f"node, so nothing of theirs could be related to the AS-IS space"
            + describe_unresolved(report.unresolved_reasons)
        )
    unknown = report.epics_unknown_to_tracker
    if unknown:
        click.echo(
            f"  NOT CHECKED: {len(unknown)} epic(s) the tracker does not name "
            f"({', '.join(unknown)}), so whether their work finished is unknown"
        )
    if tracker.statuses is None:
        click.echo(
            "  NOT CHECKED: no tracker was readable (`bd` and "
            "`.beads/issues.jsonl` both silent), so no epic could be shown to "
            "have closed beads"
        )
        return
    click.echo(f"  tracker read from {tracker.source}")
    if not report.relation_checked:
        click.echo(
            "  NOT CHECKED: no epic with closed beads declared a node, so the "
            "TO-BE -> AS-IS relation had nothing to relate"
        )
