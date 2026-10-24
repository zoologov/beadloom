# beadloom:domain=application
# beadloom:feature=site-generation
"""Showcase C — published validated documentation + per-doc badges (BDL-040 BEAD-04).

The REAL root ``docs/`` tree is published as a first-class site section: every
``docs/**`` file is copied into ``site/docs/…`` preserving structure (the docs
are the source of truth, rendered as-is). Into the COPY only, a per-doc
**validation badge** is injected at the top.

Honest by construction
-----------------------
The badge is derived from the ``doc_sync`` engine via
:func:`beadloom.doc_sync.engine.check_sync`, called with the section requirements
``beadloom sync-check`` passes (:func:`beadloom.application.doc_shape.section_requirements`),
so the badge and the command read one code path and a document the command reports reads the
same on the site (BDL-UX #390, the owner's rule of 2026-10-24). The documents the command
reports as not checked — a node that declares a source with no indexed code under it — are read
from :func:`beadloom.doc_sync.engine.find_unchecked_doc_nodes`, the function the command reads
them from (BDL-UX #409). A document's badge names its WORST row, in the order ``missing`` >
``stale`` > ``incomplete`` > ``unchecked`` > ``unverified`` > ``doc_changed`` > ``exempt`` >
``ok``, so the order of the rows decides nothing. Per published doc the badge shows:

- the verdict's mark and word. The word is the one ``sync-check`` marks the row with —
  ``⚠️ stale``, ``❌ missing``, ``❔ not verified``, ``⏸️ exempt``, ``📝 doc changed`` — except
  ``✅ fresh``, the portal's word for ``ok``, and the two rows ``sync-check`` marks ``[warn]``,
  which names a severity rather than a verdict: ``⚠️ incomplete`` and ``⚠️ not checked``, the
  words its row prints;
- after the word, the reason token of the rows of that verdict, sorted and without the
  details ``sync-check`` prints beside it. A stale row carries one of five:
  ``hash_changed``, ``hash_changed_since_head``, ``symbols_changed``, ``untracked_files`` or
  ``missing_modules``. A ``doc changed`` badge carries instead the sentence ``sync-check``'s
  row prints (:data:`beadloom.doc_sync.engine.DOC_CHANGED_DETAILS`), which names the reindex,
  and a ``not checked`` badge the sentence ``sync-check`` prints after ``not checked:``
  (:func:`beadloom.doc_sync.engine.why_not_checked`), such as
  ``no indexed code under 'src/gone/'``;
- ``last synced <ts>`` — the stored ``sync_state.synced_at`` (a persisted value,
  NOT wall-clock, so the diffed output stays deterministic);
- the owning node's doc-coverage % (tracked source files / total, read-only), except on a
  ``not checked`` badge, where no code is indexed for the figure to count;
- a doc no row of the check names — one tied to no code, an overview, a guide, or the document
  of a node that declares no source — is badged neutrally as a ``reference``, with no
  coverage % (that figure is the node's source coverage, unrelated to the prose, so it would
  mislead). A doc that has a pair, or whose node declares a source, is never badged
  ``reference``, whatever its verdict.

Never mutate the source
-----------------------
Badges are injected ONLY into the copied file under ``site/docs/…``; the source
``docs/`` prose is never rewritten (no AI authoring — that is the deferred
F4.1). The badge is a stable, marker-delimited prefix between
:data:`BADGE_START` / :data:`BADGE_END`, so regeneration overwrites ONLY the
badge region and leaves the authored prose intact.

One change reaches the prose of the copy: a link that leaves ``docs/``. The copy
mirrors ``docs/``, so a link to another file under it resolves as written and is
left alone; a link to ``../README.md`` or ``../src/app.js`` would resolve beside
the copy, where the portal publishes nothing, and fail ``vitepress build``. Such
a link is rebased by :func:`beadloom.application.site.markdown_links.rebase_links`,
the rule the About page and the node pages follow (BDL-076, ``beadloom-ujzb.11``).
A link inside ``docs/`` to a file the portal does not publish becomes its text,
since the build cannot resolve it (``beadloom-ujzb.12``).

The other change is to how the prose is read, not to what it says. VitePress
compiles a page as a Vue template, so an interpolation such as a Helm value or
a tag Vue cannot compile is marked to be shown as written
(:func:`beadloom.application.site.project_text.render_project_text`).
"""

# beadloom:domain=application

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from beadloom.application.site.markdown_links import PortalLinks
from beadloom.application.site.project_text import render_project_text
from beadloom.application.site.vitepress_markdown import (
    front_matter_is_read,
    front_matter_length,
)
from beadloom.doc_sync.doc_shape import STATUS_INCOMPLETE
from beadloom.doc_sync.engine import (
    DOC_CHANGED_DETAILS,
    STATUS_DOC_CHANGED,
    STATUS_EXEMPT,
    STATUS_MISSING,
    STATUS_OK,
    STATUS_STALE,
    STATUS_UNCHECKED,
    STATUS_UNVERIFIED,
)

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

logger = logging.getLogger(__name__)

#: Stable markers delimiting the injected badge region (so regeneration
#: overwrites only the badge, never the authored prose).
BADGE_START = "<!-- beadloom:badge-start -->"
BADGE_END = "<!-- beadloom:badge-end -->"

#: Boilerplate files excluded from per-node source-coverage counting (mirrors
#: the doc_sync engine's exclusions).
_COVERAGE_EXCLUDE = frozenset({"__init__.py", "__main__.py", "conftest.py"})

#: The project directory the documentation is published from, as a path inside it.
_DOCS_DIR = PurePosixPath("docs")

#: The badge status of a document no row of the check names: one tied to no code.
STATUS_REFERENCE = "reference"

#: The verdicts a document's badge can name, worst first: the owner's order of 2026-10-24
#: (BDL-UX #390, amended after #392). ``exempt`` is a declaration rather than a finding, so it
#: ranks above ``ok`` alone: any finding on the same document names the badge. ``unchecked``
#: (BDL-UX #409) stands beside ``incomplete``, the other row ``sync-check`` marks ``[warn]``,
#: and after it: a document lacking a section is a finding on the text the badge sits on.
VERDICTS_WORST_FIRST: tuple[str, ...] = (
    STATUS_MISSING,
    STATUS_STALE,
    STATUS_INCOMPLETE,
    STATUS_UNCHECKED,
    STATUS_UNVERIFIED,
    STATUS_DOC_CHANGED,
    STATUS_EXEMPT,
    STATUS_OK,
)

#: The mark and the word each verdict's badge opens with. The word is the one ``sync-check``
#: marks the row with, except ``ok``, which the portal has always called ``fresh``, and the two
#: rows ``sync-check`` marks ``[warn]``, a severity, not a verdict: ``incomplete``, and
#: ``not checked``, the words that row prints before its reason.
_VERDICT_HEADS: dict[str, tuple[str, str]] = {
    STATUS_MISSING: ("❌", "missing"),
    STATUS_STALE: ("⚠️", "stale"),
    STATUS_INCOMPLETE: ("⚠️", "incomplete"),
    STATUS_UNCHECKED: ("⚠️", "not checked"),
    STATUS_UNVERIFIED: ("❔", "not verified"),
    STATUS_DOC_CHANGED: ("📝", "doc changed"),
    STATUS_EXEMPT: ("⏸️", "exempt"),
    STATUS_OK: ("✅", "fresh"),
}

#: The head of a badge on a document tied to no code.
_REFERENCE_HEAD = "📘 **reference** — overview/guide, not tied to a code symbol"

#: The badges that print no coverage %, because the figure has nothing to say about them.
_WITHOUT_COVERAGE = frozenset({STATUS_REFERENCE, STATUS_UNCHECKED})


@dataclass(frozen=True)
class PublishedDoc:
    """A doc copied into ``site/docs/`` plus its validation badge inputs.

    ``status`` is the worst status of ``doc_path``'s rows (one of
    :data:`VERDICTS_WORST_FIRST`): a ``check_sync`` row, or ``unchecked`` when
    ``find_unchecked_doc_nodes`` names the document; it is :data:`STATUS_REFERENCE` when no
    row names it. ``reason`` is the reason tokens of the rows of that status, sorted and joined
    by ``", "`` — for ``unchecked`` the sentence ``sync-check`` prints after ``not checked:`` —
    and empty for a reference. All fields are deterministic (``synced_at`` is a stored value).
    """

    doc_path: str
    status: str
    reason: str
    synced_at: str
    ref_id: str
    coverage_pct: float


def inject_badge(prose: str, badge_body: str) -> str:
    """Return *prose* with *badge_body* injected as a marker-delimited block at its top.

    The badge is wrapped between :data:`BADGE_START` / :data:`BADGE_END`. If a
    previous badge region is present it is replaced in place; the authored prose
    after the region is preserved byte-for-byte. The top is below the document's
    front matter, which VitePress reads only at the very start of a page
    (BDL-076, ``beadloom-ujzb.21``, R2 F3-i), when gray-matter can read it: a
    block it cannot parse fails the build at the top of a page, so the badge then
    goes first and the block below it is Markdown (``beadloom-ujzb.23``, m1).
    """
    block = f"{BADGE_START}\n{badge_body}\n{BADGE_END}\n\n"
    if BADGE_START in prose and BADGE_END in prose:
        before, _, rest = prose.partition(BADGE_START)
        _, _, after = rest.partition(BADGE_END)
        # Drop the single separating blank line we add after a badge, so
        # re-injection is byte-stable (no accumulating blank lines).
        after = after[2:] if after.startswith("\n\n") else after.lstrip("\n")
        return f"{before}{block}{after}"
    head = _page_front_matter_length(prose)
    return f"{prose[:head]}{block}{prose[head:]}"


def _page_front_matter_length(text: str) -> int:
    """The front matter that stays first on the page: closed, and read by gray-matter."""
    return front_matter_length(text, closed_only=True) if front_matter_is_read(text) else 0


def _node_coverage_pct(
    conn: sqlite3.Connection, ref_id: str, project_root: Path
) -> float:
    """The owning node's doc-coverage %: tracked source files / total (read-only).

    Mirrors the doc_sync engine's source-coverage notion without mutating
    anything. Returns 100.0 when the node has no directory source (nothing to
    track) and it is documented; 0.0 for an untracked / unknown node.
    """
    if not ref_id:
        return 0.0
    row = conn.execute(
        "SELECT source FROM nodes WHERE ref_id = ?", (ref_id,)
    ).fetchone()
    source = row["source"] if row is not None else None
    if not source or not source.endswith("/"):
        # File-level or no source: documented nodes count as fully covered.
        return 100.0
    source_dir = project_root / source
    if not source_dir.is_dir():
        return 100.0
    disk_files = {
        str(p.relative_to(project_root))
        for p in sorted(source_dir.glob("*.py"))
        if p.name not in _COVERAGE_EXCLUDE
    }
    if not disk_files:
        return 100.0
    tracked: set[str] = set()
    for tbl_row in conn.execute(
        "SELECT code_path FROM sync_state WHERE ref_id = ?", (ref_id,)
    ).fetchall():
        tracked.add(tbl_row["code_path"])
    for sym_row in conn.execute(
        "SELECT file_path FROM code_symbols WHERE annotations LIKE ?",
        (f'%"{ref_id}"%',),
    ).fetchall():
        tracked.add(sym_row["file_path"])
    covered = len(disk_files & tracked)
    return round(covered / len(disk_files) * 100.0, 1)


def _synced_at_for(conn: sqlite3.Connection, doc_path: str) -> str:
    """The stored ``sync_state.synced_at`` for *doc_path* (empty if none)."""
    row = conn.execute(
        "SELECT synced_at FROM sync_state WHERE doc_path = ? "
        "ORDER BY synced_at LIMIT 1",
        (doc_path,),
    ).fetchone()
    return str(row["synced_at"]) if row is not None else ""


#: One row of the check, reduced to what a badge reads: ``(status, reason, ref_id)``.
_Row = tuple[str, str, str]


def _rank(status: str) -> int:
    """Where *status* stands in :data:`VERDICTS_WORST_FIRST`; a verdict it lacks ranks worst."""
    return VERDICTS_WORST_FIRST.index(status) if status in VERDICTS_WORST_FIRST else -1


def _document_verdict(rows: list[_Row]) -> _Row:
    """The ``(status, reason, ref_id)`` a document's badge names, from its rows of the check.

    The status is the worst of the rows; the reason is the distinct reasons of the rows in
    that status, sorted, and the ref id the least of theirs, so the order of *rows* decides
    nothing (BDL-UX #390). *rows* is not empty.
    """
    worst = min((status for status, _, _ in rows), key=_rank)
    held = [row for row in rows if row[0] == worst]
    reason = ", ".join(sorted({reason for _, reason, _ in held}))
    return worst, reason, min(ref_id for _, _, ref_id in held)


def _rows_by_doc(conn: sqlite3.Connection, project_root: Path) -> dict[str, list[_Row]]:
    """Every row of the check, by document, from the run ``sync-check`` takes.

    The section requirements are the ones the command passes, so a document lacking a
    required section reads ``incomplete`` here as it does there. After the check, as the
    command does, the documents it reports as not checked are read from the same function,
    each carrying the sentence the command prints; a node that declares no source is tied to
    no code, so its document gains no row and stays a reference (BDL-UX #409). The engine's
    result dicts are ``Any``-typed; the primitives a badge reads are taken out of them here.
    """
    from beadloom.application.doc_shape import section_requirements
    from beadloom.doc_sync.engine import (
        REASON_NO_SOURCE,
        check_sync,
        find_unchecked_doc_nodes,
        why_not_checked,
    )

    results = check_sync(
        conn,
        project_root=project_root,
        section_requirements=section_requirements(project_root),
    )
    by_doc: dict[str, list[_Row]] = {}
    for res in results:
        row = (str(res["status"]), str(res.get("reason", "")), str(res["ref_id"]))
        by_doc.setdefault(str(res["doc_path"]), []).append(row)
    for unchecked in find_unchecked_doc_nodes(conn):
        if unchecked["reason"] == REASON_NO_SOURCE:
            continue
        row = (STATUS_UNCHECKED, why_not_checked(unchecked), unchecked["ref_id"])
        by_doc.setdefault(unchecked["doc_path"], []).append(row)
    return by_doc


def build_published_docs(
    conn: sqlite3.Connection, *, project_root: Path
) -> list[PublishedDoc]:
    """Build the per-doc validation inputs for every doc on disk under ``docs/``.

    Status comes from :func:`check_sync` (the sync-check code path, with its section
    requirements) and :func:`find_unchecked_doc_nodes` as the worst of the doc's rows; a doc
    no row names is a :data:`STATUS_REFERENCE`. Sorted by ``doc_path`` (deterministic).
    """
    docs_dir = project_root / "docs"
    if not docs_dir.is_dir():
        return []

    rows_by_doc = _rows_by_doc(conn, project_root)

    # ref_id lookup from the docs table for docs no row names.
    ref_by_doc: dict[str, str] = {}
    for row in conn.execute(
        "SELECT path, ref_id FROM docs WHERE ref_id IS NOT NULL"
    ).fetchall():
        ref_by_doc[str(row["path"])] = str(row["ref_id"])

    published: list[PublishedDoc] = []
    for md in sorted(docs_dir.rglob("*.md")):
        rel_path = md.relative_to(docs_dir)
        if any(part.startswith(".") for part in rel_path.parts):
            continue  # skip hidden docs (consistent with publish_docs)
        rel = str(rel_path)
        rows = rows_by_doc.get(rel)
        if rows:
            status, reason, ref_id = _document_verdict(rows)
            synced_at = _synced_at_for(conn, rel)
            coverage = _node_coverage_pct(conn, ref_id, project_root)
        else:
            status, reason, synced_at = STATUS_REFERENCE, "", ""
            ref_id = ref_by_doc.get(rel, "")
            coverage = _node_coverage_pct(conn, ref_id, project_root) if ref_id else 0.0
        published.append(
            PublishedDoc(
                doc_path=rel,
                status=status,
                reason=reason,
                synced_at=synced_at,
                ref_id=ref_id,
                coverage_pct=coverage,
            )
        )
    return published


def _badge_head(doc: PublishedDoc) -> str:
    """The badge's first line: the verdict's mark and word, then what the rows say."""
    if doc.status == STATUS_REFERENCE:
        # A guide/overview tied to no code is not a defect, so the wording is neutral.
        return _REFERENCE_HEAD
    mark, word = _VERDICT_HEADS.get(doc.status, ("❔", doc.status))
    if doc.status == STATUS_DOC_CHANGED:
        # The sentence sync-check's row prints, which names the reindex (BDL-UX #392).
        return f"{mark} **{word}** — {DOC_CHANGED_DETAILS}"
    if doc.status == STATUS_OK or not doc.reason:
        return f"{mark} **{word}**"
    return f"{mark} **{word}** — {doc.reason}"


def _badge_body(doc: PublishedDoc) -> str:
    """The human-readable badge body for a published doc (deterministic)."""
    parts = [f"> {_badge_head(doc)}"]
    meta: list[str] = []
    if doc.synced_at:
        meta.append(f"last synced {doc.synced_at}")
    # No coverage % on a reference: the node's source coverage is unrelated to this prose
    # and reads as a contradiction beside it. None on a document not checked either: no code
    # is indexed under its node's source, so the figure has nothing to count.
    if doc.ref_id and doc.status not in _WITHOUT_COVERAGE:
        meta.append(f"coverage {doc.coverage_pct:.0f}% (`{doc.ref_id}`)")
    if meta:
        parts.append("> ")
        parts.append("> " + " · ".join(meta))
    parts.append(
        "> "
    )
    parts.append(
        "> _Validation by Beadloom `doc_sync` — same source as `sync-check`._"
    )
    return "\n".join(parts)


def render_published_doc(doc: PublishedDoc, prose: str) -> str:
    """Return the published Markdown: badge prefix + the authored prose as-is."""
    return inject_badge(prose, _badge_body(doc))


def _render_docs_index(published: list[str]) -> str:
    """A deterministic landing page for the published-docs section.

    Lists every published doc as a relative link (``.md`` kept — VitePress
    rewrites to a clean URL). Emitted at ``site/docs/index.md`` so the
    Documentation nav target ``/docs/`` resolves (it would 404 otherwise — the
    source ``docs/`` has no root index).
    """
    lines = [
        "---",
        "title: Documentation",
        "---",
        "",
        "# Documentation",
        "",
        "The project's validated documentation, published as-is with a per-doc "
        "`doc_sync` freshness badge (same source as `sync-check`).",
        "",
    ]
    lines.extend(f"- [{path}](./{path})" for path in published)
    lines.append("")
    return "\n".join(lines) + "\n"


def _published_sources(docs_dir: Path) -> list[Path]:
    """Every file under *docs_dir* that is published, sorted.

    Hidden and OS-junk files (``.DS_Store``) are skipped: they are
    non-deterministic per machine and would pollute the published site.
    """
    return [
        src
        for src in sorted(docs_dir.rglob("*"))
        if src.is_file()
        and not any(part.startswith(".") for part in src.relative_to(docs_dir).parts)
    ]


def published_files(project_root: Path) -> frozenset[str]:
    """The project paths (``docs/…``) of every file :func:`publish_docs` copies."""
    docs_dir = project_root / "docs"
    if not docs_dir.is_dir():
        return frozenset()
    return frozenset(
        (_DOCS_DIR / src.relative_to(docs_dir).as_posix()).as_posix()
        for src in _published_sources(docs_dir)
    )


def publish_docs(
    conn: sqlite3.Connection,
    out_dir: Path,
    *,
    project_root: Path,
    portal: PortalLinks | None = None,
) -> list[Path]:
    """Copy ``docs/**`` into ``out_dir/docs/…`` with badges; return written paths.

    NEVER mutates the source ``docs/`` — badges are injected only into the copy.
    A link in a copy that leaves ``docs/`` is rebased onto *portal*, what the
    portal publishes; with none, such a link keeps only its text.
    Non-Markdown files are copied verbatim (no badge). A generated
    ``docs/index.md`` landing page is emitted so the ``/docs/`` nav target
    resolves. Deterministic.
    """
    docs_dir = project_root / "docs"
    if not docs_dir.is_dir():
        return []

    badges = {d.doc_path: d for d in build_published_docs(conn, project_root=project_root)}
    written: list[Path] = []
    out_docs = out_dir / "docs"
    published_md: list[str] = []
    links = portal or PortalLinks()

    for src in _published_sources(docs_dir):
        rel = src.relative_to(docs_dir)
        dst = out_docs / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix == ".md":
            source_dir = (_DOCS_DIR / rel.as_posix()).parent.as_posix()
            text = src.read_text(encoding="utf-8")
            prose = render_project_text(
                text,
                links,
                source_dir=source_dir,
                mirrored_dir=_DOCS_DIR.as_posix(),
                page_dir=source_dir,
                # A closed front matter gray-matter reads stays first on the page; the
                # badge goes below it. Any other goes below the badge, as Markdown.
                opens_page=_page_front_matter_length(text) > 0,
            )
            doc = badges.get(str(rel))
            content = render_published_doc(doc, prose) if doc is not None else prose
            dst.write_text(content, encoding="utf-8")
            published_md.append(rel.as_posix())
        else:
            dst.write_bytes(src.read_bytes())
        written.append(dst)

    # Landing page so the `/docs/` nav target resolves (the source docs/ tree
    # has no root index). Written last; deterministic (sorted links).
    index = out_docs / "index.md"
    index.parent.mkdir(parents=True, exist_ok=True)
    index.write_text(_render_docs_index(sorted(published_md)), encoding="utf-8")
    written.append(index)

    return written
