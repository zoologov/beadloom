"""Tests for Showcase C — published validated docs + per-doc badges (BDL-040 BEAD-04).

The generator publishes the REAL ``docs/`` tree into ``site/docs/…`` preserving
structure (the source is the truth, rendered as-is) and injects a per-doc
**validation badge** derived from the ``doc_sync`` engine (the SAME source as
``beadloom sync-check``):

- a fresh doc badges ``fresh``;
- a stale doc badges ``stale`` with ``check_sync``'s reason token (one of five,
  ``hash_changed`` among them);
- a doc tracked by no pair badges ``reference``, neutrally;
- the badge status EQUALS the ``check_sync`` status for the same doc (every verdict and the
  row order are held in
  ``tests/integration/application/site/test_the_badge_names_the_documents_own_verdict.py``);
- the source ``docs/`` files are byte-unchanged after generation;
- regeneration overwrites ONLY the marker-delimited badge region, never prose;
- output is deterministic (no wall-clock; ``last synced`` from ``sync_state``).
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

import pytest

from beadloom.application.site.generate import generate_site
from beadloom.application.site.published_docs import (
    BADGE_END,
    BADGE_START,
    _badge_body,
    build_published_docs,
    inject_badge,
)
from beadloom.infrastructure.db import create_schema

if TYPE_CHECKING:
    from pathlib import Path


# ---------------------------------------------------------------------------
# Fixtures: a project tree with real docs + a seeded graph + sync_state.
# ---------------------------------------------------------------------------


def _seed_graph(conn: sqlite3.Connection) -> None:
    nodes = [
        ("beadloom", "service", "Beadloom CLI service.", None),
        ("application", "domain", "Use-case orchestration.", "src/beadloom/application"),
        ("graph", "domain", "YAML graph format.", "src/beadloom/graph"),
    ]
    for ref_id, kind, summary, source in nodes:
        conn.execute(
            "INSERT INTO nodes (ref_id, kind, summary, source) VALUES (?, ?, ?, ?)",
            (ref_id, kind, summary, source),
        )
    conn.execute(
        "INSERT INTO edges (src_ref_id, dst_ref_id, kind) VALUES (?, ?, ?)",
        ("application", "beadloom", "part_of"),
    )
    conn.commit()


def _seed_docs_table(conn: sqlite3.Connection) -> None:
    rows = [
        ("getting-started.md", "other", "beadloom", "h1"),
        ("domains/application/README.md", "domain", "application", "h2"),
        ("orphan.md", "other", None, "h3"),  # tracked by no node -> untracked
    ]
    for path, kind, ref_id, doc_hash in rows:
        conn.execute(
            "INSERT INTO docs (path, kind, ref_id, hash) VALUES (?, ?, ?, ?)",
            (path, kind, ref_id, doc_hash),
        )
    conn.commit()


def _seed_sync_pair(
    conn: sqlite3.Connection,
    *,
    doc_path: str,
    code_path: str,
    ref_id: str,
    status: str,
    synced_at: str,
    doc_hash: str,
    code_hash: str,
    symbols_hash: str = "",
) -> None:
    conn.execute(
        "INSERT INTO sync_state "
        "(doc_path, code_path, ref_id, code_hash_at_sync, doc_hash_at_sync, "
        " synced_at, status, symbols_hash, doc_hash_at_last_edit) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            doc_path,
            code_path,
            ref_id,
            code_hash,
            doc_hash,
            synced_at,
            status,
            symbols_hash,
            doc_hash,
        ),
    )
    conn.commit()


def _hash(text: str) -> str:
    import hashlib

    return hashlib.sha256(text.encode()).hexdigest()


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    """A project root with a real docs/ tree on disk."""
    docs = tmp_path / "docs"
    (docs / "domains" / "application").mkdir(parents=True)
    (docs / "getting-started.md").write_text(
        "# Getting started\n\nWelcome.\n", encoding="utf-8"
    )
    (docs / "domains" / "application" / "README.md").write_text(
        "# Application\n\nUse-case orchestration.\n", encoding="utf-8"
    )
    (docs / "orphan.md").write_text("# Orphan\n\nNobody tracks me.\n", encoding="utf-8")
    return tmp_path


@pytest.fixture()
def conn(project: Path) -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    create_schema(db)
    _seed_graph(db)
    _seed_docs_table(db)
    # A code file the application doc is paired with (fresh).
    code = project / "src" / "beadloom" / "application"
    code.mkdir(parents=True)
    code_file = code / "x.py"
    code_file.write_text("def f():\n    return 1\n", encoding="utf-8")
    doc_text = (project / "docs" / "domains" / "application" / "README.md").read_text(
        encoding="utf-8"
    )
    _seed_sync_pair(
        db,
        doc_path="domains/application/README.md",
        code_path="src/beadloom/application/x.py",
        ref_id="application",
        status="ok",
        synced_at="2026-06-01T00:00:00+00:00",
        doc_hash=_hash(doc_text),
        code_hash=_hash(code_file.read_text(encoding="utf-8")),
    )
    return db


# ---------------------------------------------------------------------------
# Publishing: the docs/ tree is copied under site/docs/ preserving structure.
# ---------------------------------------------------------------------------


def test_publishes_docs_tree_preserving_structure(
    conn: sqlite3.Connection, project: Path
) -> None:
    out = project / "site"
    generate_site(conn, out, project_root=project)
    assert (out / "docs" / "getting-started.md").exists()
    assert (out / "docs" / "domains" / "application" / "README.md").exists()
    assert (out / "docs" / "orphan.md").exists()


def test_published_doc_contains_original_prose(
    conn: sqlite3.Connection, project: Path
) -> None:
    out = project / "site"
    generate_site(conn, out, project_root=project)
    text = (out / "docs" / "getting-started.md").read_text(encoding="utf-8")
    assert "Welcome." in text  # authored prose preserved


# ---------------------------------------------------------------------------
# Badges: fresh / stale(reason) / untracked — equal to sync-check.
# ---------------------------------------------------------------------------


def test_fresh_doc_badges_fresh(conn: sqlite3.Connection, project: Path) -> None:
    out = project / "site"
    generate_site(conn, out, project_root=project)
    text = (out / "docs" / "domains" / "application" / "README.md").read_text(
        encoding="utf-8"
    )
    assert BADGE_START in text
    assert BADGE_END in text
    assert "fresh" in text.lower()
    assert "last synced" in text.lower()
    assert "2026-06-01" in text  # synced_at, a stored value


def test_stale_doc_badges_stale_with_reason(
    conn: sqlite3.Connection, project: Path
) -> None:
    # Mutate the code file on disk so check_sync reports hash_changed.
    code_file = project / "src" / "beadloom" / "application" / "x.py"
    code_file.write_text("def f():\n    return 999\n", encoding="utf-8")
    out = project / "site"
    generate_site(conn, out, project_root=project)
    text = (out / "docs" / "domains" / "application" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "stale" in text.lower()
    assert "hash_changed" in text


def test_untracked_doc_badges_neutral_reference(
    conn: sqlite3.Connection, project: Path
) -> None:
    """An untracked doc gets NEUTRAL 'reference' wording (not a defect) and
    must NOT print a misleading 'coverage X%' line (BEAD-14)."""
    out = project / "site"
    generate_site(conn, out, project_root=project)
    text = (out / "docs" / "orphan.md").read_text(encoding="utf-8")
    # Neutral wording: an overview/guide, not tied to a code symbol.
    assert "reference" in text.lower()
    assert "not tied to a code symbol" in text.lower()
    # The old confusing wording is gone.
    assert "untracked" not in text.lower()
    # No misleading coverage line for an untracked doc.
    assert "coverage" not in text.lower()
    # The validation footer is still present.
    assert "doc_sync" in text


def test_untracked_doc_badge_no_coverage_even_with_ref(project: Path) -> None:
    """A doc linked to a node but with NO sync pair is a reference and must
    not print the node's source-coverage % (it is unrelated to this doc)."""
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    create_schema(db)
    _seed_graph(db)
    # getting-started.md is linked to the 'beadloom' node but has no sync pair.
    db.execute(
        "INSERT INTO docs (path, kind, ref_id, hash) VALUES (?, ?, ?, ?)",
        ("getting-started.md", "other", "beadloom", "h1"),
    )
    db.commit()
    docs = build_published_docs(db, project_root=project)
    by_path = {d.doc_path: d for d in docs}
    gs = by_path["getting-started.md"]
    assert gs.status == "reference"
    body = _badge_body(gs)
    assert "coverage" not in body.lower()
    assert "reference" in body.lower()


def test_badge_status_equals_sync_check(
    conn: sqlite3.Connection, project: Path
) -> None:
    """The badge status for a doc EQUALS check_sync's status for the same doc."""
    from beadloom.doc_sync.engine import check_sync

    # Make the application doc stale via code drift.
    code_file = project / "src" / "beadloom" / "application" / "x.py"
    code_file.write_text("def f():\n    return 2\n", encoding="utf-8")

    docs = build_published_docs(conn, project_root=project)
    by_path = {d.doc_path: d for d in docs}

    # check_sync is the literal sync-check code path.
    results = check_sync(conn, project_root=project)
    sync_status = {r["doc_path"]: r["status"] for r in results}

    badge = by_path["domains/application/README.md"]
    assert badge.status == sync_status["domains/application/README.md"]
    assert badge.status == "stale"


def test_node_coverage_in_badge(conn: sqlite3.Connection, project: Path) -> None:
    """The figure counts the files the index holds for the node, and says so (BDL-UX #413).

    The index reads a source without a trailing ``/`` as a file, so the node is given the
    directory spelling its pair implies.
    """
    conn.execute(
        "UPDATE nodes SET source = 'src/beadloom/application/' WHERE ref_id = 'application'"
    )
    conn.execute(
        "INSERT INTO file_index (path, hash, kind, indexed_at) VALUES (?, 'h', 'code', ?)",
        ("src/beadloom/application/x.py", "2026-06-01T00:00:00+00:00"),
    )
    conn.commit()
    out = project / "site"
    generate_site(conn, out, project_root=project)
    text = (out / "docs" / "domains" / "application" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "coverage 100% — 1 of 1 indexed files documented (`application`)" in text, text


# ---------------------------------------------------------------------------
# Source docs/ NEVER mutated.
# ---------------------------------------------------------------------------


def test_os_junk_files_not_published(
    conn: sqlite3.Connection, project: Path
) -> None:
    """OS-junk / hidden files (e.g. .DS_Store) in source docs/ are NOT copied.

    They are non-deterministic per machine and would pollute the published
    site; the publisher must skip dotfiles so regeneration stays byte-stable.
    """
    junk = project / "docs" / ".DS_Store"
    junk.write_bytes(b"\x00\x01macos junk")
    (project / "docs" / "domains" / ".DS_Store").write_bytes(b"\x00nested junk")
    out = project / "site"
    generate_site(conn, out, project_root=project)
    copied = {p.name for p in (out / "docs").rglob("*") if p.is_file()}
    assert ".DS_Store" not in copied
    # Real docs are still published.
    assert (out / "docs" / "getting-started.md").exists()


def test_source_docs_byte_unchanged(conn: sqlite3.Connection, project: Path) -> None:
    docs = project / "docs"
    before = {
        p.relative_to(docs): p.read_bytes()
        for p in sorted(docs.rglob("*"))
        if p.is_file()
    }
    out = project / "site"
    generate_site(conn, out, project_root=project)
    after = {
        p.relative_to(docs): p.read_bytes()
        for p in sorted(docs.rglob("*"))
        if p.is_file()
    }
    assert before == after


# ---------------------------------------------------------------------------
# Badge injection is a stable marker-delimited prefix.
# ---------------------------------------------------------------------------


def test_inject_badge_overwrites_only_badge_region() -> None:
    prose = "# Title\n\nAuthored prose stays.\n"
    once = inject_badge(prose, "OLD BADGE")
    assert "Authored prose stays." in once
    assert "OLD BADGE" in once
    # Re-injecting a new badge replaces only the badge region.
    twice = inject_badge(once, "NEW BADGE")
    assert "NEW BADGE" in twice
    assert "OLD BADGE" not in twice
    assert "Authored prose stays." in twice
    # Exactly one badge block remains.
    assert twice.count(BADGE_START) == 1
    assert twice.count(BADGE_END) == 1


def test_inject_badge_goes_after_front_matter_so_vitepress_still_reads_it() -> None:
    """R2 F3-i (``beadloom-ujzb.21``): above the front matter, the badge made it Markdown.

    VitePress reads front matter only at the very top of a page. With the badge
    first, ``---`` became a rule and ``title: …`` a heading, so a ``{{ }}`` in it
    reached Vue while the project text pass still took the block for front matter.
    """
    head = "---\ntitle: x {{ .Values.a }}\n---\n"
    injected = inject_badge(f"{head}\n# Head\n", "BADGE")
    assert injected == f"{head}{BADGE_START}\nBADGE\n{BADGE_END}\n\n\n# Head\n"
    assert inject_badge(injected, "BADGE") == injected


def test_inject_badge_goes_first_when_the_front_matter_never_closes() -> None:
    """An unclosed block is not front matter the badge can follow: gray-matter would take all."""
    prose = "---\ntitle: x\n"
    assert inject_badge(prose, "BADGE").startswith(BADGE_START)


def test_inject_badge_preserves_prose_byte_for_byte() -> None:
    prose = "# Title\n\nLine one.\nLine two.\n"
    injected = inject_badge(prose, "BADGE")
    # The original prose appears verbatim after the badge region.
    tail = injected.split(BADGE_END, 1)[1]
    assert tail.endswith(prose)


# ---------------------------------------------------------------------------
# Determinism: regenerate -> byte-identical (incl. the published docs).
# ---------------------------------------------------------------------------


def test_regenerate_published_docs_byte_identical(
    conn: sqlite3.Connection, project: Path
) -> None:
    out = project / "site"
    generate_site(conn, out, project_root=project)
    first = {
        p.relative_to(out): p.read_bytes()
        for p in sorted((out / "docs").rglob("*"))
        if p.is_file()
    }
    generate_site(conn, out, project_root=project)
    second = {
        p.relative_to(out): p.read_bytes()
        for p in sorted((out / "docs").rglob("*"))
        if p.is_file()
    }
    assert first == second


def test_inject_badge_goes_first_when_gray_matter_cannot_read_the_front_matter() -> None:
    """Re-review m1 (``beadloom-ujzb.23``): below the badge is where it compiled before.

    With the badge under a front matter js-yaml refuses, VitePress parsed the block
    and the build failed; above it, the block is Markdown and the page builds.
    """
    prose = "---\ntitle: Setup: the first step\n---\n# Setup\n"
    injected = inject_badge(prose, "BADGE")
    assert injected == f"{BADGE_START}\nBADGE\n{BADGE_END}\n\n{prose}"


def test_a_doc_whose_front_matter_is_not_yaml_is_published_below_its_badge_as_markdown(
    conn: sqlite3.Connection, project: Path
) -> None:
    doc = project / "docs" / "orphan.md"
    doc.write_text("---\ntitle: Setup: the first step {{ x }}\n---\n# Setup\n", encoding="utf-8")
    out = project / "site"
    generate_site(conn, out, project_root=project)
    text = (out / "docs" / "orphan.md").read_text(encoding="utf-8")
    assert text.startswith(BADGE_START)
    # Read as Markdown, so the brace pair in what is now a heading is broken for Vue.
    shown = "---\ntitle: Setup: the first step {<!---->{ x }}\n---\n# Setup\n"
    assert text.endswith(f"{BADGE_END}\n\n{shown}")


def test_the_module_names_every_reason_a_stale_badge_can_carry() -> None:
    """The badge prints ``check_sync``'s reason token, and the module lists all five (``3tnn``).

    A stale row of ``check_sync`` carries one of five reasons; before S4 the docstring
    named three. The token is printed without the details ``sync-check`` prints beside it.
    """
    import beadloom.application.site.published_docs as module
    from beadloom.doc_sync.engine import (
        REASON_HASH_CHANGED,
        REASON_HASH_CHANGED_SINCE_HEAD,
        REASON_MISSING_MODULES,
        REASON_SYMBOLS_CHANGED,
        REASON_UNTRACKED_FILES,
    )

    text = module.__doc__ or ""
    for reason in (
        REASON_HASH_CHANGED,
        REASON_HASH_CHANGED_SINCE_HEAD,
        REASON_SYMBOLS_CHANGED,
        REASON_UNTRACKED_FILES,
        REASON_MISSING_MODULES,
    ):
        assert f"``{reason}``" in text, reason
    assert "exactly matching" not in text
