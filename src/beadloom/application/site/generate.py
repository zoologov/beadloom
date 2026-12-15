# beadloom:domain=application
# beadloom:feature=site-generation
"""The `docs site` use-case: generate a VitePress content tree from the graph.

Reads the indexed graph read-only and emits, under ``--out`` (default ``site/``):
- ``index.md`` — the About home page, rendered from the project ``README.md``
  with its links rebased (see :mod:`beadloom.application.site.about`) so README
  links resolve on the site. Falls back to the architecture overview
  body when no ``README.md`` is present.
- ``ru/index.md`` — the RU About page, rendered from ``README.ru.md`` the same
  way (omitted when that file is absent).
- ``architecture.md`` — architecture overview (domain/service/feature counts,
  the top-level C4/Mermaid diagram, a health summary line); this is the body
  that used to live at ``index.md`` before the About home replaced it.
- per-node pages (``domains/<ref>.md`` / ``services/<ref>.md`` /
  ``features/<ref>.md``) — see :mod:`beadloom.application.site.node_pages`.
- ``dashboard.md`` + ``dashboard.data.json`` — Showcase A, the AaC/DocAsCode
  metrics dashboard (see :mod:`beadloom.application.site.dashboard`); every
  number comes from the same code path as its gate (honest by construction).
- ``landscape.md`` — Showcase B, the 🌟 cross-repo landscape map (see
  :mod:`beadloom.application.site.landscape_map`); a Mermaid diagram generated from
  the ``federate`` hub output (or a degenerate single-repo map), with edges
  labelled by ``ContractVerdict``, a health overlay, and clickable nodes.
- ``docs/…`` — Showcase C, the published validated documentation (see
  :mod:`beadloom.application.site.published_docs`): the REAL ``docs/**`` tree copied
  in (source never mutated) with a per-doc ``doc_sync`` validation badge (same
  source as ``sync-check``).
- ``.vitepress/config.generated.mjs`` — nav/sidebar config consumed by the
  VitePress scaffold (sections: Dashboard / Architecture / Landscape /
  Documentation).
- ``.vitepress/site.generated.mjs`` — the portal's identity (title, description,
  base path, repository link) from the project's ``site:`` block (see
  :mod:`beadloom.application.site.site_config`).
- the scaffold — the theme, the viewer, ``package.json``, the lockfile, the
  VitePress config and the browser tests — written from the installed package,
  then the project's own ``.beadloom/site/``, copied last (see
  :mod:`beadloom.application.site.scaffold`).

Beadloom produces, VitePress renders. Output is deterministic (sorted, stable
frontmatter) and is NEVER written into the source ``docs/`` tree — only under
``--out``. The one wall-clock read is the run's instant (``now_ts``, injected in
tests): it stamps the metrics-history point and ``architecture.data.json``'s
``generated_at``, so a fixed instant regenerates byte-identically.
"""

# beadloom:domain=application

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from beadloom import __version__
from beadloom.application.debt_report import (
    NodeDebt,
    collect_debt_data,
    compute_top_offenders,
    load_debt_weights,
)
from beadloom.application.site.about import portal_links_for
from beadloom.application.site.architecture_card import NodeFinding, NodeVerdicts
from beadloom.application.site.architecture_view import (
    build_architecture_view_data,
    render_architecture_view_md,
    serialize_architecture_view,
)
from beadloom.application.site.dashboard import (
    build_dashboard_data,
    render_dashboard_md,
    serialize_dashboard_data,
)
from beadloom.application.site.favicon import uses_beadloom_favicon, write_beadloom_favicon
from beadloom.application.site.landscape_map import (
    build_landscape_data,
    render_landscape_md,
)
from beadloom.application.site.landscape_view import (
    build_landscape_view_data,
    render_landscape_view_md,
    serialize_landscape_view,
)
from beadloom.application.site.lint_reach import LintReach, lint_reach_of
from beadloom.application.site.mermaid_guard import MermaidIssue, validate_mermaid
from beadloom.application.site.metrics_history import (
    MetricsPoint,
    append_metrics_point,
    backfill_structural_history,
)
from beadloom.application.site.moved_pages import RetiredPages, retire_moved_pages
from beadloom.application.site.nav import human_label, render_nav_config
from beadloom.application.site.node_pages import (
    NodeRow,
    load_nodes,
    node_page_urls,
    render_all_pages,
)
from beadloom.application.site.page_map import page_map_of
from beadloom.application.site.project_text import render_project_text
from beadloom.application.site.published_docs import (
    build_published_docs,
    publish_docs,
    published_files,
)
from beadloom.application.site.repository_link import RepositoryLink, repository_of
from beadloom.application.site.scaffold import ScaffoldReport, write_scaffold
from beadloom.application.site.site_config import render_site_module, site_config_of
from beadloom.application.site.site_logo import copy_logo
from beadloom.graph.c4 import filter_c4_nodes, map_to_c4, render_c4_mermaid
from beadloom.infrastructure.repository import UnfreshCount, count_unfresh_pairs

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

    from beadloom.application.site.markdown_links import PortalLinks
    from beadloom.application.site.source_ref import SourceRef

logger = logging.getLogger(__name__)


class MermaidValidationError(RuntimeError):
    """A generated diagram failed the structural Mermaid guard.

    Raised by :func:`generate_site` so a broken diagram fails ``docs site`` (in
    pytest/CI) instead of silently shipping a page that crashes the browser
    render. Carries the offending page path and the structural issues found.
    """

    def __init__(self, page: str, issues: list[MermaidIssue]) -> None:
        detail = "; ".join(f"[{i.kind}] {i.message}" for i in issues)
        super().__init__(f"Mermaid guard rejected {page}: {detail}")
        self.page = page
        self.issues = issues


@dataclass(frozen=True)
class SiteResult:
    """The outcome of a site generation: every file written, sorted.

    ``scaffold`` is what the scaffold writer did with each shipped file,
    including the ones it kept because they are not beadloom's. ``moved_pages``
    names the node pages removed from a section their node's page has left
    (BDL-081 R2). ``source_ref``
    is the revision the source links name, ``None`` when they name none
    (BDL-080 S4c): ``docs site`` warns when it is not a pushed commit.
    """

    out_dir: Path
    written: tuple[Path, ...]
    scaffold: ScaffoldReport
    source_ref: SourceRef | None = None
    moved_pages: RetiredPages = field(default_factory=RetiredPages)


@dataclass(frozen=True)
class _HealthSummary:
    """Read-only health snapshot (no DB writes, no wall-clock)."""

    nodes: int
    edges: int
    docs: int
    coverage_pct: float
    #: The pairs the index records as not fresh, with the split (Rule A, name 2).
    unfresh: UnfreshCount


def _count_kinds(nodes: list[NodeRow]) -> dict[str, int]:
    """Count nodes by kind."""
    counts: dict[str, int] = {}
    for node in nodes:
        counts[node.kind] = counts.get(node.kind, 0) + 1
    return counts


def _compute_health(conn: sqlite3.Connection) -> _HealthSummary:
    """Compute a health summary read-only (mirrors the metrics `status` shows)."""
    nodes = int(conn.execute("SELECT count(*) FROM nodes").fetchone()[0])
    edges = int(conn.execute("SELECT count(*) FROM edges").fetchone()[0])
    docs = int(conn.execute("SELECT count(*) FROM docs").fetchone()[0])
    covered = int(
        conn.execute(
            "SELECT count(DISTINCT n.ref_id) FROM nodes n "
            "JOIN docs d ON d.ref_id = n.ref_id"
        ).fetchone()[0]
    )
    coverage = (covered / nodes * 100.0) if nodes > 0 else 0.0
    # ``missing`` counts as not-fresh (BDL-UX #174), and the line says how many of
    # each it holds, under the name the owner ruled for it (`beadloom-r9t5`).
    return _HealthSummary(
        nodes=nodes,
        edges=edges,
        docs=docs,
        coverage_pct=coverage,
        unfresh=count_unfresh_pairs(conn),
    )


def _plural(count: int, singular: str) -> str:
    """``1 service`` / ``2 services`` (deterministic, no locale)."""
    return f"{count} {singular}" if count == 1 else f"{count} {singular}s"


def _top_level_diagram(conn: sqlite3.Connection) -> str:
    """The top-level (container) C4/Mermaid diagram for the overview page."""
    nodes, rels = map_to_c4(conn)
    nodes, rels = filter_c4_nodes(nodes, rels, level="container")
    return render_c4_mermaid(nodes, rels)


def _lint_verdicts(
    project_root: Path,
) -> tuple[dict[str, list[NodeFinding]] | None, LintReach | None]:
    """Each node's lint findings — rule, severity, message — and lint's reach.

    Runs the SAME ``beadloom lint`` gate the dashboard/CI use, once, and
    projects its violations two ways: to their source node (``from_ref_id``) for
    each card, and to the project's totals and the findings bound to no node
    (BDL-080 S4a), which a card's "none" is read against. Until BDL-076 A1 this
    kept only the set of nodes, so the view could say THAT a node was found
    against and not by which rule or why. Returns ``(None, None)`` (honest
    degradation — the view OMITS the findings, the lint-clean flag and the
    totals rather than fake a "clean" verdict) when lint cannot run (e.g. no
    project graph in a test root).
    """
    from beadloom.graph.linter import lint

    try:
        result = lint(project_root)
    except (OSError, ValueError):
        return None, None
    findings: dict[str, list[NodeFinding]] = {}
    for violation in result.violations:
        if violation.from_ref_id is None:
            continue
        findings.setdefault(violation.from_ref_id, []).append(
            NodeFinding(
                rule=violation.rule_name,
                severity=violation.severity,
                message=violation.message,
            )
        )
    return findings, lint_reach_of(result)


def _node_debt(conn: sqlite3.Connection, project_root: Path) -> dict[str, NodeDebt]:
    """Every node's debt, as the debt report scores it — read, never re-scored.

    The report ranks the top offenders; asking for as many as it has issues
    for returns every node it scores above zero, and a node it does not return
    has no debt.
    """
    weights = load_debt_weights(project_root)
    data = collect_debt_data(conn, project_root, weights)
    offenders = compute_top_offenders(data, weights, limit=len(data.node_issues))
    return {offender.ref_id: offender for offender in offenders}


def _render_index(conn: sqlite3.Connection, nodes: list[NodeRow]) -> str:
    """The architecture overview page (counts + diagram + health line)."""
    counts = _count_kinds(nodes)
    health = _compute_health(conn)
    diagram = _top_level_diagram(conn)

    summary_parts = [
        _plural(counts.get("domain", 0), "domain"),
        _plural(counts.get("service", 0), "service"),
        _plural(counts.get("feature", 0), "feature"),
    ]
    lines = [
        "---",
        "title: Architecture",
        "---",
        "",
        "# Architecture overview",
        "",
        "Generated by `beadloom docs site` — Beadloom produces, VitePress renders.",
        "",
        "## At a glance",
        "",
        "- " + ", ".join(summary_parts),
        "",
        "## Health",
        "",
        (
            f"- {health.nodes} nodes, {health.edges} edges, {health.docs} docs "
            f"— coverage {health.coverage_pct:.0f}%, {health.unfresh.phrase}"
        ),
        "",
        "## Top-level diagram",
        "",
        "```mermaid",
        diagram.rstrip("\n"),
        "```",
        "",
    ]
    return "\n".join(lines) + "\n"


def _published_doc_slugs(conn: sqlite3.Connection, project_root: Path) -> set[str]:
    """The set of slugs that get a published ``/docs/<slug>`` page.

    Derived from the SAME data the docs tree publishes
    (:func:`build_published_docs`): a slug is the doc's ``docs/``-relative path
    with the ``.md`` suffix stripped (e.g. ``getting-started``,
    ``domains/application``). Used both to rebase README links in the About page
    and to build the grouped docs overview — link-safe by construction.
    """
    slugs: set[str] = set()
    for doc in build_published_docs(conn, project_root=project_root):
        path = doc.doc_path.replace("\\", "/")
        slugs.add(path[: -len(".md")] if path.endswith(".md") else path)
    return slugs


#: Each README of the pair and the site route of its About page. The README's
#: ``[Русский](README.ru.md)`` / ``[English](README.md)`` toggle becomes an
#: in-page cross-link between the EN About (``/``) and the RU About (``/ru/``) —
#: replaces the dropped VitePress locale switcher (BDL-046 BEAD-11).
_ABOUT_PAGES: tuple[tuple[str, str], ...] = (("README.md", "/"), ("README.ru.md", "/ru/"))


def _portal_links(
    project_root: Path, slugs: set[str], repository: RepositoryLink, base: str
) -> PortalLinks:
    """What this portal publishes, for rebasing the links in the project's own text.

    A README of the pair is routed only when the file exists, since its About
    page is written only then: until BDL-076 (``beadloom-ujzb.11``) the toggle
    went to ``/ru/`` on a project with no ``README.ru.md``, a dead link.
    *repository* is the repository the project declares, at the site's commit,
    empty when none is declared; *base* is the path the portal is served under,
    which a raw HTML link needs.
    """
    routes = {name: route for name, route in _ABOUT_PAGES if (project_root / name).is_file()}
    return portal_links_for(
        published_doc_slugs=slugs,
        repository=repository,
        cross_link_routes=routes,
        base=base,
        published_files=published_files(project_root),
    )


def _render_about_page(readme_path: Path, portal: PortalLinks, page_dir: str) -> str | None:
    """The About-page body for *readme_path*, or None when the file is absent.

    *page_dir* is the portal directory the page is written to.
    """
    if not readme_path.is_file():
        return None
    text = readme_path.read_text(encoding="utf-8")
    return render_project_text(text, portal, page_dir=page_dir)


def _render_docs_overview(slugs: set[str]) -> str:
    """A short docs overview: intro + per-section one-line descriptions.

    Replaces the flat link wall ``publish_docs`` emits at ``docs/index.md``. The
    full navigable tree is already the expanded Documentation sidebar, so the
    body is descriptive, NOT a second copy of that tree: an intro paragraph, then
    a ``## <Group>`` heading per top-level docs group (Domains / Services /
    Guides / any other) followed by a single sentence that NAMES that group's
    members as inline, human-labelled TEXT (e.g. "graph, doc-sync, …") — never as
    links. Deterministic (sorted within each group); link-safe (no links at all).
    """
    groups: dict[str, list[str]] = {}
    for slug in slugs:
        head, sep, _ = slug.partition("/")
        section = head if sep else ""
        groups.setdefault(section, []).append(slug)

    lines = [
        "---",
        "title: Documentation",
        "---",
        "",
        "# Documentation",
        "",
        "The project's validated documentation, published as-is with a per-doc "
        "`doc_sync` freshness badge (same source as `sync-check`). Use the "
        "Documentation menu on the left to browse the full tree; the sections "
        "below describe what each area covers.",
        "",
    ]
    ordered = sorted(groups, key=lambda s: (s == "", s))
    for section in ordered:
        heading = human_label(section) if section else "General"
        members = _section_members(section, groups[section])
        lines.append(f"## {heading}")
        lines.append("")
        lines.append(_docs_section_sentence(heading, members))
        lines.append("")
    return "\n".join(lines) + "\n"


def _section_members(section: str, slugs: list[str]) -> list[str]:
    """Human-labelled member names for a docs group, sorted + de-duplicated.

    The meaningful member is the path segment *immediately after* the section
    head (e.g. ``domains/application/README`` -> ``application``), not the last
    segment (which is often a generic ``README`` / ``SPEC``). Un-sectioned docs
    fall back to their own stem.
    """
    names: set[str] = set()
    for slug in slugs:
        parts = slug.split("/")
        member = parts[1] if section and len(parts) > 1 else parts[-1]
        names.add(human_label(member))
    return sorted(names)


def _docs_section_sentence(heading: str, members: list[str]) -> str:
    """One descriptive sentence naming a docs group's members as inline text."""
    named = ", ".join(members)
    return f"{heading} documentation covers {named}." if named else (
        f"{heading} documentation."
    )


def _extract_mermaid_blocks(content: str) -> list[str]:
    """Return the body of every ```` ```mermaid ```` fenced block in *content*."""
    blocks: list[str] = []
    lines = content.splitlines()
    inside = False
    current: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not inside and stripped.startswith("```mermaid"):
            inside = True
            current = []
            continue
        if inside and stripped.startswith("```"):
            inside = False
            blocks.append("\n".join(current))
            continue
        if inside:
            current.append(line)
    return blocks


def _guard_diagrams(path: Path, content: str) -> None:
    """Validate every Mermaid diagram in *content*; raise on any structural issue.

    Closes the F4 "build green != renders ok" gap: a reserved-keyword flowchart
    id or a C4 Rel to an undeclared node fails ``docs site`` here (pytest/CI),
    not in the browser.
    """
    if path.suffix != ".md":
        return
    issues: list[MermaidIssue] = []
    for block in _extract_mermaid_blocks(content):
        issues.extend(validate_mermaid(block))
    if issues:
        raise MermaidValidationError(path.name, issues)


def _write(path: Path, content: str, written: list[Path]) -> None:
    """Write *content* to *path* (creating parents) and record it.

    Every Markdown page is run through the Mermaid structural guard first, so a
    diagram that would crash the VitePress render fails generation instead.
    """
    _guard_diagrams(path, content)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    written.append(path)


def _to_int(value: object) -> int:
    """Coerce an honest numeric dashboard value to int (0 on a non-number)."""
    return int(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else 0


def _to_float(value: object) -> float:
    """Coerce an honest numeric dashboard value to float (0.0 on a non-number)."""
    if isinstance(value, bool):
        return 0.0
    return float(value) if isinstance(value, (int, float)) else 0.0


def _scalar_metrics(
    conn: sqlite3.Connection, project_root: Path, federated: Path | None
) -> dict[str, object]:
    """Build the dashboard data once to source this run's honest scalar metrics."""
    return build_dashboard_data(conn, project_root=project_root, federated=federated)


def _record_metrics_point(
    conn: sqlite3.Connection,
    project_root: Path,
    *,
    federated: Path | None,
    now_ts: str | None,
) -> None:
    """Append this run's honest metrics point (injected/now ts) to the history.

    The scalar metrics are taken from the SAME dashboard data the page emits
    (honest by construction); structural ``edges``/``symbols`` come from the DB.
    The point's ts is the only wall-clock read and lands solely in the
    append-only history store — never in the diffed dashboard fields.
    """
    ts = now_ts or _now()
    data = _scalar_metrics(conn, project_root, federated)
    lint_obj = data["lint"]
    debt_obj = data["debt"]
    docs_obj = data["docs"]
    assert isinstance(lint_obj, dict)
    assert isinstance(debt_obj, dict)
    assert isinstance(docs_obj, dict)
    edges = int(conn.execute("SELECT count(*) FROM edges").fetchone()[0])
    symbols = int(conn.execute("SELECT count(*) FROM code_symbols").fetchone()[0])
    point = MetricsPoint(
        ts=ts,
        lint_violations=_to_int(lint_obj["violations"]),
        debt_score=_to_float(debt_obj["debt_score"]),
        coverage_pct=_to_float(docs_obj["coverage_pct"]),
        sync_pct=_to_float(docs_obj["freshness_pct"]),
        nodes=_to_int(docs_obj["nodes"]),
        edges=edges,
        symbols=symbols,
    )
    append_metrics_point(project_root, point)


def _now() -> str:
    """The current UTC instant, ISO-8601 — the run's one wall-clock read."""
    return datetime.now(timezone.utc).isoformat()


def generate_site(
    conn: sqlite3.Connection,
    out_dir: Path,
    *,
    project_root: Path,
    federated: Path | None = None,
    now_ts: str | None = None,
) -> SiteResult:
    """Generate the VitePress content tree under *out_dir* (deterministic).

    Args:
        conn: An open, read-only connection to the indexed graph DB.
        out_dir: The output directory (``--out``); never the source ``docs/``.
        project_root: The project root (for resolving relative paths; the source
            ``docs/`` is never written).
        federated: Optional federated.json for the landscape map (later beads).
        now_ts: ISO-8601 timestamp for the metrics-history point recorded this
            run. Injected in tests for determinism; defaults to the current UTC
            instant in production (the only wall-clock read, and only into the
            append-only history store — never into the diffed dashboard fields).

    Returns:
        A :class:`SiteResult` listing every written file (sorted).

    Raises:
        SiteConfigError: the project's ``site:`` block holds a value the portal
            cannot use. Raised before any file is written.
    """
    identity = site_config_of(project_root)
    # One repository for every link: the declared one wins over the remote
    # (``beadloom-ujzb.8``). The project's own text links only to a repository
    # the project declared, since nothing from the remote is published except
    # the card's source links (BDL-076 CONTEXT, the owner's ruling).
    repository = repository_of(
        project_root, declared_url=identity.repo_url, forges=identity.forges
    )
    text_repository = repository if identity.repo_url else RepositoryLink()
    nodes = load_nodes(conn)
    written: list[Path] = []
    # Each page by the sidebar section it belongs to, and each About page by its
    # language: the dashboard's page map (BDL-080 S4a).
    sections: dict[str, list[Path]] = {}
    languages: dict[str, Path] = {}
    now_ts = now_ts or _now()

    # About home (EN) from README.md, with the architecture overview moved to
    # its own /architecture page. Falls back to the overview when no README.
    slugs = _published_doc_slugs(conn, project_root)
    portal = _portal_links(project_root, slugs, text_repository, identity.base)
    overview = _render_index(conn, nodes)
    about_en = _render_about_page(project_root / "README.md", portal, "")
    _write(out_dir / "index.md", about_en if about_en is not None else overview, written)
    sections["about"] = [out_dir / "index.md"]
    languages["en"] = out_dir / "index.md"

    # Architecture: the PRIMARY page is now the interactive Cytoscape+ELK
    # compound graph (BDL-060 S4 ext) — a renderer-agnostic
    # `architecture.data.json` (nodes with kind/layer/summary/symbols/doc-status/
    # deps + part_of containment) emitted under `public/` (so VitePress copies it
    # to the dist root for the runtime `withBase("/architecture.data.json")`
    # fetch), and `architecture.md` mounts the client-side <ArchitectureMap>. The
    # original Mermaid overview is demoted to a static fallback at
    # `architecture-diagram.md` (no dead link; readable Mermaid was the problem).
    findings, lint_reach = _lint_verdicts(project_root)
    arch_data = build_architecture_view_data(
        conn,
        pages=node_page_urls(conn),
        published_doc_slugs=slugs,
        verdicts=NodeVerdicts(findings=findings, debt=_node_debt(conn, project_root)),
        generated_at=now_ts,
        repository=repository,
        lint=lint_reach,
    )
    _write(
        out_dir / "public" / "architecture.data.json",
        serialize_architecture_view(arch_data),
        written,
    )
    _write(out_dir / "architecture.md", render_architecture_view_md(arch_data), written)
    _write(out_dir / "architecture-diagram.md", overview, written)
    sections["architecture"] = [out_dir / "architecture.md", out_dir / "architecture-diagram.md"]

    # RU About (locale root) from README.ru.md — skipped if absent (no failure).
    about_ru = _render_about_page(project_root / "README.ru.md", portal, "ru")
    if about_ru is not None:
        _write(out_dir / "ru" / "index.md", about_ru, written)
        sections["about"].append(out_dir / "ru" / "index.md")
        languages["ru"] = out_dir / "ru" / "index.md"

    node_pages = render_all_pages(conn, portal)
    for page in node_pages:
        _write(out_dir / page.rel_path, page.body, written)
        sections.setdefault("nodes", []).append(out_dir / page.rel_path)

    # Showcase A — the metrics dashboard (machine data + human page). Numbers
    # come from the same code paths as the gates (honest by construction).
    # Record this run's honest point first (backfill structural history once so
    # the trend isn't empty on day one), so the emitted series includes "now".
    backfill_structural_history(conn, project_root)
    _record_metrics_point(conn, project_root, federated=federated, now_ts=now_ts)
    dashboard_data = build_dashboard_data(
        conn, project_root=project_root, federated=federated
    )
    _write(out_dir / "dashboard.md", render_dashboard_md(dashboard_data), written)
    sections["dashboard"] = [out_dir / "dashboard.md"]

    # Showcase B — the 🌟 cross-service landscape map. The PRIMARY view is now
    # interactive (Cytoscape + ELK, BDL-060 S4 G2): a renderer-agnostic
    # `landscape.data.json` (nodes/edges/contracts + the GraphQL typed fields and
    # AMQP body surface) emitted under `public/` (so VitePress copies it to the
    # dist root for the runtime `withBase("/landscape.data.json")` fetch), and
    # `landscape.md` mounts the client-side <LandscapeMap>. The original Mermaid
    # diagram stays as a static fallback at `landscape-diagram.md` (no dead link;
    # the federated map still flows through it when `--federated` is given).
    landscape_pages = node_page_urls(conn)
    view_data = build_landscape_view_data(conn, pages=landscape_pages)
    _write(
        out_dir / "public" / "landscape.data.json",
        serialize_landscape_view(view_data),
        written,
    )
    _write(
        out_dir / "landscape.md",
        render_landscape_view_md(view_data),
        written,
    )
    landscape_data = build_landscape_data(conn, federated=federated)
    _write(
        out_dir / "landscape-diagram.md",
        render_landscape_md(landscape_data, pages=landscape_pages),
        written,
    )
    sections["landscape"] = [out_dir / "landscape.md", out_dir / "landscape-diagram.md"]

    # Showcase C — the published validated docs. Copy the REAL docs/ tree into
    # site/docs/ preserving structure (source never mutated) and inject a
    # per-doc validation badge from the doc_sync engine (same source as
    # sync-check). Badges land only in the copy under out_dir.
    published = publish_docs(conn, out_dir, project_root=project_root, portal=portal)
    written.extend(published)
    sections["docs"] = list(published)
    # Replace the flat docs landing publish_docs emits with a grouped overview
    # (Domains / Services / Guides …). The path is already recorded by
    # publish_docs, so overwrite its body in place — exactly one docs/index.md.
    docs_index = out_dir / "docs" / "index.md"
    if docs_index in published:
        overview_md = _render_docs_overview(slugs)
        _guard_diagrams(docs_index, overview_md)
        docs_index.write_text(overview_md, encoding="utf-8")

    # The dashboard's data file is written once every page is, so its page map
    # names them all. NOTE: it goes under `public/` so VitePress copies it
    # verbatim into the built `dist/` root (it does NOT copy arbitrary srcDir
    # files), so the widgets' runtime `withBase("/dashboard.data.json")` fetch
    # resolves in the static build — not just under the dev server (BDL-043).
    dashboard_data["pages"] = page_map_of(out_dir, sections, languages=languages)
    _write(
        out_dir / "public" / "dashboard.data.json",
        serialize_dashboard_data(dashboard_data),
        written,
    )

    _write(
        out_dir / ".vitepress" / "config.generated.mjs",
        render_nav_config(conn, project_root),
        written,
    )
    _write(
        out_dir / ".vitepress" / "site.generated.mjs",
        render_site_module(identity, project_root),
        written,
    )
    # The project's own logo for the nav (BDL-080 S4d), copied as it is; it is
    # the favicon too, unless the portal shows Beadloom's (S4e).
    logo = copy_logo(project_root, identity.logo, out_dir)
    if logo is not None:
        written.append(logo)
    if uses_beadloom_favicon(project_root, identity.logo):
        written.extend(write_beadloom_favicon(out_dir))

    # The scaffold last but one, the project's overrides last of all: a file
    # under .beadloom/site/ replaces whatever this run wrote at its path.
    scaffold = write_scaffold(out_dir, project_root=project_root, version=__version__)
    for rel in (*scaffold.written, *scaffold.updated, *scaffold.overridden):
        written.append(out_dir / rel)
    # A node page an earlier version wrote under a section its node has left.
    moved_pages = retire_moved_pages(
        out_dir, node_pages, keep=set(scaffold.overridden)
    )

    return SiteResult(
        out_dir=out_dir,
        written=tuple(sorted(set(written))),
        scaffold=scaffold,
        source_ref=repository.source,
        moved_pages=moved_pages,
    )
