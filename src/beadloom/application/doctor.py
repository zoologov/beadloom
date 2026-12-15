"""Doctor: validation checks for graph and data integrity."""

# beadloom:domain=application

from __future__ import annotations

import enum
import importlib.metadata
import json
import logging
import re
import sqlite3
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence
    from pathlib import Path

    from beadloom.doc_sync.source_reach import SourceRead
    from beadloom.onboarding.scanner.project_facts import UnreadManifest

from beadloom.infrastructure.db import is_missing_table_error
from beadloom.infrastructure.declared_doc_path import read_refused_docs
from beadloom.infrastructure.file_owner import FileClaim, FileOwnership
from beadloom.infrastructure.git_root import nested_root
from beadloom.infrastructure.mcp_tools import MCP_TOOL_CATALOG
from beadloom.infrastructure.surface_registry import get_cli_group
from beadloom.onboarding.scanner.known_test_tools import known_test_tool
from beadloom.onboarding.scanner.project_facts import (
    declared_dependency_names,
    detect_project_version,
    detect_source_packages,
    unfollowed_dynamic_version,
    unfollowed_workspace_version,
    unread_manifests,
    unread_version_manifests,
    version_normal_form,
)

logger = logging.getLogger(__name__)


class Severity(enum.Enum):
    """Severity level for a check result.

    ``NOT_RUN`` is the outcome of a check that could not read what it judges: the index
    answered with a database error other than a table it does not hold, or, for the
    source-coverage check, an index held in no file named no project root to read the
    sources under. It is no finding about the graph, so it fails nothing, and it is no
    clean result either, so :func:`doctor_summary` names it apart from the checks that ran
    (``beadloom-mgux``, ``beadloom-vvxy``).
    """

    OK = "ok"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    NOT_RUN = "not_run"


@dataclass
class Check:
    """Result of a single validation check."""

    name: str
    severity: Severity
    description: str


def _not_run(name: str, what: str, exc: sqlite3.OperationalError, tail: str = "") -> Check:
    """The row of check *name*, which could not read the index: *what* and the error, in words."""
    return Check(
        name, Severity.NOT_RUN, f"{what} not run: the index could not be read ({exc}){tail}."
    )


def _check_empty_summaries(conn: sqlite3.Connection) -> list[Check]:
    """Nodes with empty summary."""
    rows = conn.execute(
        "SELECT ref_id FROM nodes WHERE summary = '' OR summary IS NULL"
    ).fetchall()
    if not rows:
        return [Check("empty_summaries", Severity.OK, "All nodes have summaries.")]
    return [
        Check(
            "empty_summaries",
            Severity.WARNING,
            f"Node '{r['ref_id']}' has empty summary.",
        )
        for r in rows
    ]


def _check_unlinked_docs(conn: sqlite3.Connection) -> list[Check]:
    """Docs without a ref_id link to a graph node."""
    rows = conn.execute("SELECT path FROM docs WHERE ref_id IS NULL").fetchall()
    if not rows:
        return [Check("unlinked_docs", Severity.OK, "All docs are linked to nodes.")]
    return [
        Check(
            "unlinked_docs",
            Severity.WARNING,
            f"Doc '{r['path']}' has no ref_id — unlinked from graph.",
        )
        for r in rows
    ]


#: Node key recording WHY a node carries no document. Any key the loader does
#: not map to a column is stored in ``nodes.extra``, so declaring it in the
#: graph YAML needs no schema change.
DOCS_ABSENT_KEY = "docs_absent"


def _docs_absent_reason(raw_extra: object) -> str | None:
    """The reason this node declares for having no document, if it declares one.

    A blank reason is not a reason: an excusal with nothing written in it excuses
    nothing, and returning it would let an empty string buy the silence a
    sentence has to earn.
    """
    if not isinstance(raw_extra, str) or not raw_extra:
        return None
    try:
        extra = json.loads(raw_extra)
    except json.JSONDecodeError:
        return None
    if not isinstance(extra, dict):
        return None
    reason = extra.get(DOCS_ABSENT_KEY)
    if not isinstance(reason, str) or not reason.strip():
        return None
    return reason.strip()


def _check_nodes_without_docs(conn: sqlite3.Connection) -> list[Check]:
    """Nodes with no document, kept apart from nodes that decided they need none.

    Three outcomes, not two. An undocumented node nobody has ruled on is a gap
    (``WARNING``). A node that records ``docs_absent`` with a reason is a
    decision, and is reported at ``INFO`` WITH that reason — reported, never
    hidden, because a reader has to be able to disagree with it. A node that
    records a reason and HAS a document is an inert declaration and goes back to
    ``WARNING``: a suppression that suppresses nothing reads as coverage it does
    not have (BDL-062 `.4`).
    """
    rows = conn.execute(
        "SELECT n.ref_id, n.extra, d.path FROM nodes n "
        "LEFT JOIN docs d ON d.ref_id = n.ref_id "
        "ORDER BY n.ref_id, d.path"
    ).fetchall()

    documented: dict[str, str] = {}
    reasons: dict[str, str | None] = {}
    for row in rows:
        ref_id = str(row["ref_id"])
        reasons.setdefault(ref_id, _docs_absent_reason(row["extra"]))
        if row["path"] is not None and ref_id not in documented:
            documented[ref_id] = str(row["path"])

    declared = _declarations_by_node(conn)
    checks: list[Check] = []
    for ref_id, reason in reasons.items():
        doc_path = documented.get(ref_id)
        if doc_path is not None:
            if reason is not None:
                checks.append(
                    Check(
                        "nodes_without_docs",
                        Severity.WARNING,
                        f"Node '{ref_id}' declares {DOCS_ABSENT_KEY} but has a doc "
                        f"linked ({doc_path}); the declaration is inert -- remove it.",
                    )
                )
            continue
        if reason is not None:
            checks.append(
                Check(
                    "nodes_without_docs",
                    Severity.INFO,
                    f"Node '{ref_id}' has no doc by decision: {reason}",
                )
            )
        elif ref_id in declared:
            # A node that declares documents has a doc LINKED by its graph; what it lacks is
            # one the index holds. Saying "no doc linked" of it was false of the graph (BDL-UX
            # #449): the sentence names what it declares instead.
            entries = declared[ref_id]
            checks.append(
                Check(
                    "nodes_without_docs",
                    Severity.WARNING,
                    f"Node '{ref_id}' declares {len(entries)} doc(s) and none of them is "
                    f"indexed: {', '.join(entries)}.",
                )
            )
        else:
            checks.append(
                Check(
                    "nodes_without_docs",
                    Severity.WARNING,
                    f"Node '{ref_id}' has no doc linked.",
                )
            )

    if not checks:
        return [Check("nodes_without_docs", Severity.OK, "All nodes have documentation.")]
    return checks


def _declarations_by_node(conn: sqlite3.Connection) -> dict[str, list[str]]:
    """Each node's ``docs:`` entries as the index recorded them, documents then refusals.

    A document reads as its project-relative path; a refused entry as the graph wrote it,
    with its refusal in brackets. An index written before either table holds none.
    """
    by_node: dict[str, list[str]] = {}
    try:
        rows = conn.execute(
            "SELECT ref_id, declared_path FROM declared_docs ORDER BY ref_id, declared_path"
        ).fetchall()
    except sqlite3.OperationalError as exc:
        if not is_missing_table_error(exc):
            raise
        rows = []
    for row in rows:
        by_node.setdefault(str(row[0]), []).append(str(row[1]))
    for refusal in read_refused_docs(conn):
        by_node.setdefault(refusal.ref_id, []).append(refusal.bracket())
    return by_node


def _check_docs_inside_docs_dir(conn: sqlite3.Connection) -> list[Check]:
    """Every ``docs:`` entry the reindex refused, one ERROR row each (BDL-UX #449).

    The rule is :mod:`beadloom.infrastructure.declared_doc_path`'s and the reindex applies
    it; this check reads what the reindex recorded, so its row is the sentence the reindex
    printed. :func:`read_refused_docs` answers an index without the table with no refusal and
    raises every other database error, as the checks before this one do.
    """
    refused = read_refused_docs(conn)
    if not refused:
        return [
            Check(
                "docs_inside_docs_dir",
                Severity.OK,
                "Every docs: entry resolves inside the docs directory.",
            )
        ]
    return [
        Check("docs_inside_docs_dir", Severity.ERROR, refusal.sentence()) for refusal in refused
    ]


def _check_isolated_nodes(conn: sqlite3.Connection) -> list[Check]:
    """Nodes with no incoming or outgoing edges."""
    rows = conn.execute(
        "SELECT n.ref_id FROM nodes n "
        "LEFT JOIN edges e1 ON e1.src_ref_id = n.ref_id "
        "LEFT JOIN edges e2 ON e2.dst_ref_id = n.ref_id "
        "WHERE e1.src_ref_id IS NULL AND e2.dst_ref_id IS NULL"
    ).fetchall()
    if not rows:
        return [Check("isolated_nodes", Severity.OK, "No isolated nodes.")]
    return [
        Check(
            "isolated_nodes",
            Severity.INFO,
            f"Node '{r['ref_id']}' has no edges (isolated).",
        )
        for r in rows
    ]


def _check_symbol_drift(conn: sqlite3.Connection) -> list[Check]:
    """Check for nodes with code symbol changes since last doc sync.

    Uses symbols_hash stored in sync_state (from BEAD-08) to detect
    when code symbols have changed but documentation hasn't been updated.

    An index without the ``sync_state`` table is the empty index it is. Every other
    database error, a locked index or a pair table older than its ``symbols_hash``
    column among them, is a check not run: until ``beadloom-mgux`` both read as an
    ``OK`` row about pairs nobody read.
    """
    from beadloom.doc_sync.engine import _compute_symbols_hash

    try:
        rows = conn.execute(
            "SELECT ref_id, doc_path, symbols_hash FROM sync_state "
            "WHERE symbols_hash != '' AND status = 'ok'"
        ).fetchall()
    except sqlite3.OperationalError as exc:
        if not is_missing_table_error(exc):
            return [_not_run("symbol_drift", "Symbol drift check", exc)]
        rows = []

    if not rows:
        return [
            Check(
                "symbol_drift",
                Severity.OK,
                "No sync entries with symbols_hash to check.",
            )
        ]

    drifted: list[Check] = []
    for row in rows:
        ref_id: str = row["ref_id"]
        doc_path: str = row["doc_path"]
        stored_hash: str = row["symbols_hash"]
        current_hash = _compute_symbols_hash(conn, ref_id)
        if current_hash and current_hash != stored_hash:
            drifted.append(
                Check(
                    "symbol_drift",
                    Severity.WARNING,
                    f"Node '{ref_id}' has code changes since last doc update ({doc_path})",
                )
            )

    if not drifted:
        return [Check("symbol_drift", Severity.OK, "No symbol drift detected.")]
    return drifted


#: What ``sync-check`` adds that ``doctor`` cannot: the reasons only the computation
#: knows (``untracked_files``, ``missing_modules``) until a check records them.
_SYNC_CHECK_COMPUTES = "`beadloom sync-check` computes the current verdict"


def _check_stale_sync(conn: sqlite3.Connection) -> list[Check]:
    """Report the pairs the index RECORDS as not fresh — stale OR missing.

    ``missing`` is included because a pair whose doc file is gone is not a pair
    with nothing to report: a clean line over a deleted document is the same false
    green the verdict was introduced to end (BDL-UX #174).

    The status is the one the last ``sync-check`` wrote into ``sync_state``, and a
    full reindex resets it. ``doctor`` printed ``No stale sync entries`` on a tree
    where ``sync-check`` reported two stale pairs (BDL-UX #362). By the owner's
    ruling of 2026-10-20 (``beadloom-r9t5``, Rule B), ``doctor`` does not run the
    computation: every line says ``recorded``, and the check names the command that
    computes the current verdict.

    An index without the ``sync_state`` table records no pair and reads as the empty
    index. Every other database error, a locked index among them, is a check not run,
    which ``beadloom-mgux`` separated from the ``OK`` row it read as before.
    """
    try:
        rows = conn.execute(
            "SELECT ref_id, doc_path, code_path, status FROM sync_state "
            "WHERE status IN ('stale', 'missing')"
        ).fetchall()
    except sqlite3.OperationalError as exc:
        if not is_missing_table_error(exc):
            tail = f"; {_SYNC_CHECK_COMPUTES}"
            return [_not_run("stale_sync", "Recorded sync verdict check", exc, tail)]
        rows = []

    if not rows:
        return [
            Check(
                "stale_sync",
                Severity.OK,
                f"No pair is recorded stale or missing in the index; {_SYNC_CHECK_COMPUTES}.",
            )
        ]

    return [
        *(
            Check(
                "stale_sync",
                Severity.WARNING,
                f"Pair recorded {r['status']} for '{r['ref_id']}': "
                f"doc={r['doc_path']}, code={r['code_path']}",
            )
            for r in rows
        ),
        Check(
            "stale_sync",
            Severity.INFO,
            f"These are the verdicts the index holds; {_SYNC_CHECK_COMPUTES}.",
        ),
    ]


#: The index's path columns a ``source:`` match reads, by table (RFC D11 of BDL-083).
_INDEX_PATH_COLUMNS = (
    ("file_index", "path"),
    ("code_symbols", "file_path"),
    ("code_imports", "file_path"),
    ("docs", "path"),
)


def _check_index_separator(conn: sqlite3.Connection) -> list[Check]:
    """Name an index whose paths carry a backslash as one to rebuild.

    The index is written with forward slashes on every platform since BDL-083 S2f. An index
    an older version built on a Windows checkout holds backslashes, which no ``source:``
    matches: every directory node reads "no indexed code" and the declared surface shrinks,
    with nothing on the screen that says why (BDL-UX #353). One line per table, with the
    count and the command that rebuilds the index. A table an older index does not hold is
    skipped. Every other database error, a locked database among them, is a check not run
    rather than an index whose paths are POSIX (S4R Minor 6, ``beadloom-vc0c``): ``vc0c``
    raised it, and BDL-UX #380 (``beadloom-vvxy``) gave it the row the sync-state checks
    answer a lock with, so the checks that guard an index read answer it one way.

    Every table is read, whatever the one before it answered: a table that cannot be read
    says nothing about the paths of the others, so the findings of the tables read stay and
    each table not read is named in a ``NOT_RUN`` row, one row per database error (BDL-UX
    #384, ``beadloom-zw6d``). Until then the first such table returned its row alone, and the
    backslash findings already counted were dropped.

    Beside a table not read, the tables read clean are named in an ``OK`` row, so the rows say
    what the check read and a check that read part of the index is partly run rather than not
    run (BDL-UX #393, ``beadloom-2w8u``, the rule derived from the owner's #387 ruling). Until
    then a clean table left no row, and a check that read three tables clean and could not read
    the fourth answered with the ``NOT_RUN`` row alone. A table the index does not hold was not
    read, so the ``OK`` row does not name it, and a check that read no table stays not run.
    """
    findings: list[Check] = []
    clean: list[str] = []
    unread: dict[str, tuple[sqlite3.OperationalError, list[str]]] = {}
    for table, column in _INDEX_PATH_COLUMNS:
        try:
            row = conn.execute(
                f"SELECT COUNT(*) FROM {table} WHERE instr({column}, ?) > 0",  # noqa: S608
                ("\\",),
            ).fetchone()
        except sqlite3.OperationalError as exc:  # a table an older schema does not hold
            if not is_missing_table_error(exc):
                unread.setdefault(str(exc), (exc, []))[1].append(table)
            continue
        count = int(row[0]) if row is not None else 0
        if not count:
            clean.append(table)
            continue
        findings.append(
            Check(
                "index_separator",
                Severity.WARNING,
                f"Index table '{table}' holds {count} path(s) written with a backslash, "
                "which no source: matches — rebuild it with `beadloom reindex --full`.",
            )
        )
    if not unread:
        return findings or [Check("index_separator", Severity.OK, "Every indexed path is POSIX.")]
    if clean:
        findings.append(_tables_read_clean(clean))
    findings.extend(
        _not_run("index_separator", f"Index separator check of {_tables_named(tables)}", exc)
        for exc, tables in unread.values()
    )
    return findings


def _tables_read_clean(tables: Sequence[str]) -> Check:
    """The ``OK`` row naming the *tables* the separator check read and found POSIX."""
    them = "it" if len(tables) == 1 else "them"
    return Check(
        "index_separator",
        Severity.OK,
        f"Index separator check read {_tables_named(tables)}: every indexed path in {them} "
        "is POSIX.",
    )


def _tables_named(tables: Sequence[str]) -> str:
    """``table 'a'`` or ``tables 'a', 'b'``: the index tables a row speaks of, by name."""
    noun = "table" if len(tables) == 1 else "tables"
    return f"{noun} " + ", ".join(f"'{table}'" for table in tables)


def _check_git_root(project_root: Path) -> list[Check]:
    """Name a git root above the project root as an error (BDL-083 S2e, BDL-UX #325).

    Git answers in paths relative to its own root and Beadloom asks in the project root's, so
    below the git root ``sync-check --since`` compares two empty sides and every pair reads
    fresh. The owner ruled a refusal rather than support (2026-10-12): the row is an ERROR,
    which fails the Gate's ``doctor`` step and makes ``beadloom doctor`` exit 1.
    """
    found = nested_root(project_root)
    if found is None:
        return [Check("git_root", Severity.OK, "No git root above the project root.")]
    return [Check("git_root", Severity.ERROR, f"Project root refused: {found.sentence()}")]


def _check_file_owner(conn: sqlite3.Connection) -> list[Check]:
    """Name each file two nodes claim, the one that owns it, and the remedy (BDL-UX #342).

    A module annotated to one node inside another node's source directory belongs to the
    annotated node, for its document pair and its edges alike
    (:mod:`beadloom.infrastructure.file_owner`). The two declarations still disagree, and
    only their author can say which is wrong, so each such file is a WARNING row naming both
    nodes and what to change: before ``beadloom-kela`` the file paired with both documents,
    its edges went to the directory's node, and nothing on the screen said so. A file whose
    annotation names several nodes none of whose source holds it is named too, since no one
    of them decides.

    A claim by a part of the node whose source holds the file is no disagreement: the part
    owns the file and its container's checks still read it (the rule of #347), so it is no
    row (``beadloom-swov``). The ``OK`` row says how many claims were judged and how many
    of them were a part's, so a silent check is readable as a measurement.
    """
    ownership = FileOwnership.read(conn)
    claims = list(ownership.claims.values())
    findings = [
        Check("file_owner", Severity.WARNING, sentence)
        for claim in claims
        if not ownership.refines(claim) and (sentence := _claim_sentence(claim)) is not None
    ]
    if findings:
        return findings
    return [Check("file_owner", Severity.OK, _claims_judged(ownership, claims))]


def _claims_judged(ownership: FileOwnership, claims: Sequence[FileClaim]) -> str:
    """The ``OK`` row: how many files an annotation claims, and what decided each one."""
    by_parts = sum(1 for claim in claims if ownership.refines(claim))
    unheld = sum(1 for claim in claims if claim.decided and claim.source_owner is None)
    sentence = f"No file is claimed by two nodes: an annotation claims {len(claims)} file(s)"
    if by_parts:
        sentence += (
            f", {by_parts} of them for a part of the node whose source holds it, which owns it"
        )
    if unheld:
        sentence += f", {unheld} of them where no source holds the file"
    return f"{sentence}."


def _claim_sentence(claim: FileClaim) -> str | None:
    """The row for a file two nodes claim, or ``None`` when only its annotation names it."""
    named = ", ".join(f"'{ref_id}'" for ref_id in claim.claimants)
    holder = f"the source of '{claim.source_owner}' holds it"
    if claim.decided:
        if claim.source_owner is None:
            return None
        return (
            f"File '{claim.path}' is claimed by two nodes: its annotation names {named}, "
            f"and {holder} — the annotation decides: '{claim.owner}' owns it. "
            f"To keep it so, declare '{claim.owner}' part_of '{claim.source_owner}'; "
            f"to leave it with '{claim.source_owner}', remove the annotation."
        )
    kept = (
        f"'{claim.source_owner}', whose source holds it, keeps it"
        if claim.source_owner is not None
        else "no node owns it"
    )
    return (
        f"File '{claim.path}' is claimed by {len(claim.claimants)} nodes: its annotation "
        f"names {named}, none of whose source holds it — no one annotation decides: {kept}. "
        "Name one node in the annotation."
    )


#: The source-coverage row over an index held in no file (an in-memory database).
_NO_PROJECT_ROOT = (
    "Source coverage check not run: the index is held in no file, so no project root "
    "holds the sources it judges."
)


def _check_source_coverage(
    conn: sqlite3.Connection, reads: Sequence[SourceRead] | None = None
) -> list[Check]:
    """Check for nodes with untracked source files.

    Uses :func:`beadloom.doc_sync.engine.check_source_coverage` to detect
    files under a node's source directory, every file the index would read
    there, that are not tracked in sync_state or code_symbols. *reads* are the
    files a sync-check of the same run already read (``beadloom-j93v``).

    The project root is the directory above the index's ``.beadloom/``. An index held in
    no file names none, and the check says it did not run rather than walking the working
    directory. An index without a table the check reads is the empty index; every other
    database error, a locked index among them, is a check not run. Until BDL-UX #380
    (``beadloom-vvxy``) both handlers caught every exception and answered ``OK``.
    """
    from pathlib import Path

    from beadloom.doc_sync.engine import check_source_coverage

    try:
        db_file: str = conn.execute("PRAGMA database_list").fetchone()[2]
        if not db_file:
            return [Check("source_coverage", Severity.NOT_RUN, _NO_PROJECT_ROOT)]
        gaps = check_source_coverage(conn, Path(db_file).parent.parent, reads=reads)
    except sqlite3.OperationalError as exc:
        if not is_missing_table_error(exc):
            return [_not_run("source_coverage", "Source coverage check", exc)]
        gaps = []

    if not gaps:
        return [Check("source_coverage", Severity.OK, "All source files are tracked.")]

    results: list[Check] = []
    for gap in gaps:
        ref_id: str = gap["ref_id"]
        untracked: list[str] = gap["untracked_files"]
        file_names = ", ".join(Path(f).name for f in untracked)
        results.append(
            Check(
                "source_coverage",
                Severity.WARNING,
                f"Node '{ref_id}' has untracked source files: {file_names}",
            )
        )
    return results


# ---------------------------------------------------------------------------
# Agent instructions freshness helpers
# ---------------------------------------------------------------------------

# Pattern: **Current version:** <version> (optional trailing text). The claim is the token the
# line gives, read whole: until BDL-UX #503 only its ``X.Y.Z`` was read, so ``1.0.0rc1``, the
# line the renderer writes for a pre-release, was compared as ``1.0.0``.
_VERSION_RE = re.compile(r"\*\*Current version:\*\*[ \t]*([vV]?\d\S*)")

#: Sentence punctuation that may follow the claim and ends no version.
_CLAIM_TRAILING = ".,;:)"

# Pattern: backtick-wrapped directory names like `infrastructure/`
_PACKAGE_RE = re.compile(r"`(\w+)/`")

# Pattern: MCP tool table rows like | `tool_name` |
_MCP_TOOL_RE = re.compile(r"\|\s*`(\w+)`\s*\|")

# Pattern: **Stack:** <text>
_STACK_RE = re.compile(r"\*\*Stack:\*\*\s*(.+)")

# Pattern: **Tests:** <text>
_TESTS_RE = re.compile(r"\*\*Tests:\*\*\s*(.+)")

#: What may not touch a declared name for the claim to name it: a word character or a hyphen
#: on either side, or a dot joining it to more of a word (``pytest`` is not named by
#: ``pytest-cov``, ``pythonic`` or ``py.test.x``; it is named by ``pytest.`` closing a sentence).
_NAME_BEFORE = r"(?<![\w.-])"
_NAME_AFTER = r"(?![\w-])(?!\.\w)"


def _names_in(claim: str, names: Iterable[str]) -> list[str]:
    """The declared *names* that occur in *claim* as whole words, case-insensitively, sorted.

    The one matching rule of the stack and test-framework sub-checks: a claim is matched
    by a name the project DECLARES occurring in it, never by a word of the claim occurring
    somewhere in a manifest. Until BDL-UX #473 (``beadloom-geso``) the test-framework claim's
    words were looked for as substrings of the concatenated manifests, so
    ``jest for this project`` read ``OK`` because ``project`` occurs in ``[project]``, and the
    stack's names were looked for as substrings of the claim, so ``pythonic`` named
    ``python``. The rule reads names, not grammar: ``Rust, not python`` names ``python``.
    """
    return sorted(
        name
        for name in set(names)
        if re.search(_NAME_BEFORE + re.escape(name) + _NAME_AFTER, claim, re.IGNORECASE)
    )


def _extract_version_claim(text: str) -> str | None:
    """Extract the version CLAUDE.md claims (pattern: ``**Current version:** <version>``).

    The token after the label, beginning with a digit or a ``v`` and a digit, a trailing ``.``,
    ``,``, ``;``, ``:`` or ``)`` left out.
    """
    match = _VERSION_RE.search(text)
    return match.group(1).rstrip(_CLAIM_TRAILING) if match else None


def _claim_matches(claim: str, version: str) -> bool:
    """Whether the claim names the declared version.

    It does when it is the declared text, or when the declared version is a PEP 440 normal form
    and the claim is a spelling of it (``1.0.0-rc1`` of ``1.0.0rc1``, BDL-UX #503). A
    ``package.json`` or ``Cargo.toml`` version follows no PEP 440 and is matched as written.
    """
    if claim == version:
        return True
    return version_normal_form(version) == version and version_normal_form(claim) == version


def _extract_package_claims(text: str) -> set[str]:
    """Extract architecture package names from CLAUDE.md.

    Looks for backtick-wrapped directory names like ``infrastructure/``.
    Only matches lines containing "Architecture" or "DDD" to avoid false positives.
    """
    packages: set[str] = set()
    for line in text.splitlines():
        if "Architecture" in line or "DDD" in line or "packages" in line.lower():
            packages.update(_PACKAGE_RE.findall(line))
    return packages


def get_actual_version() -> str:
    """Get actual beadloom version from the in-tree ``__version__``.

    Public version-resolution entry point — callers and tests depend on this
    name (not a private symbol), so version resolution is assertable through a
    stable public API.

    The in-tree ``beadloom.__version__`` is the source of truth. Installed
    package metadata (``importlib.metadata``) is deliberately *not* consulted
    first: editable installs frequently carry stale metadata, which produced
    false "version drift" diagnoses (BDL-UX-Issues #92). Falls back to package
    metadata only if the source version is somehow unavailable.
    """
    try:
        from beadloom import __version__

        return __version__
    except ImportError:  # pragma: no cover - defensive fallback
        return importlib.metadata.version("beadloom")


def _get_actual_cli_commands() -> set[str] | None:
    """Registered CLI command names, or ``None`` when the surface is unknown.

    Read through the ``surface_registry`` port rather than importing
    ``services.cli``: this is the application layer, and reaching up into
    services inverted the dependency direction (BDL-UX #159). ``None`` means
    nobody provided the surface — the caller reports that as unverified, never
    as "no commands".
    """
    group = get_cli_group()
    if group is None:
        return None
    commands: dict[str, object] = getattr(group, "commands", {})
    return set(commands.keys())


def _get_actual_mcp_tool_count() -> int:
    """Number of MCP tools, from the canonical lower-layer catalog.

    Reads ``infrastructure/mcp_tools.MCP_TOOL_CATALOG`` rather than importing
    the server: the catalog is pinned equal to the server's live registry by a
    test, and unlike the CLI group it is available in every process — so this
    count is never "unknown" (BDL-UX #159).
    """
    return len(MCP_TOOL_CATALOG)


def _check_agent_instructions(project_root: Path) -> list[Check]:
    """Check agent instruction files for factual drift.

    Reads ``.claude/CLAUDE.md`` and ``.beadloom/AGENTS.md`` from *project_root*,
    extracts factual claims via regex, compares with actual runtime state,
    and returns ``list[Check]`` with ``Severity.WARNING`` for drift and
    ``Severity.OK`` for match.

    Checks at least 6 fact types: version, packages, CLI count, MCP count,
    stack keywords, and test framework.
    """
    results: list[Check] = []

    # Collect text from both instruction files.
    claude_md_path = project_root / ".claude" / "CLAUDE.md"
    agents_md_path = project_root / ".beadloom" / "AGENTS.md"

    claude_text = ""
    agents_text = ""

    if claude_md_path.is_file():
        try:
            claude_text = claude_md_path.read_text(encoding="utf-8")
        except OSError:
            logger.debug("Could not read %s", claude_md_path)

    if agents_md_path.is_file():
        try:
            agents_text = agents_md_path.read_text(encoding="utf-8")
        except OSError:
            logger.debug("Could not read %s", agents_md_path)

    # Nothing to check if neither file exists.
    if not claude_text and not agents_text:
        return results

    # --- 1. Version check (from CLAUDE.md) ---
    results.extend(_check_version_claim(claude_text, project_root))

    # --- 2. Packages check (from CLAUDE.md) ---
    claimed_packages = _extract_package_claims(claude_text)
    if claimed_packages:
        actual_packages = detect_source_packages(project_root)
        missing = claimed_packages - actual_packages
        extra = actual_packages - claimed_packages
        if missing or extra:
            parts: list[str] = []
            if missing:
                parts.append(f"claimed but missing: {', '.join(sorted(missing))}")
            if extra:
                parts.append(f"undocumented: {', '.join(sorted(extra))}")
            results.append(
                Check(
                    "agent_instructions_packages",
                    Severity.WARNING,
                    f"Package drift: {'; '.join(parts)}",
                )
            )
        else:
            results.append(
                Check(
                    "agent_instructions_packages",
                    Severity.OK,
                    f"All {len(actual_packages)} packages documented correctly.",
                )
            )

    # --- 3. CLI command count check ---
    # An unknown surface is reported as unknown: claiming "0 commands" because
    # nobody provided the CLI would be a check announcing a result it never
    # looked at.
    actual_cli_commands = _get_actual_cli_commands()
    if actual_cli_commands is None:
        results.append(
            Check(
                "agent_instructions_cli_commands",
                Severity.INFO,
                "CLI surface not available in this process — command count not verified.",
            )
        )
    else:
        results.append(
            Check(
                "agent_instructions_cli_commands",
                Severity.OK,
                f"CLI has {len(actual_cli_commands)} commands registered.",
            )
        )

    # --- 4. MCP tool count check (from AGENTS.md) ---
    actual_mcp_count = _get_actual_mcp_tool_count()
    claimed_mcp_tools = set(_MCP_TOOL_RE.findall(agents_text))
    if claimed_mcp_tools:
        # Compare documented tool names against actual tool count
        if len(claimed_mcp_tools) == actual_mcp_count:
            results.append(
                Check(
                    "agent_instructions_mcp_tools",
                    Severity.OK,
                    f"MCP tool count matches: {actual_mcp_count} tools.",
                )
            )
        else:
            results.append(
                Check(
                    "agent_instructions_mcp_tools",
                    Severity.WARNING,
                    f"MCP tool drift: AGENTS.md documents {len(claimed_mcp_tools)} tools, "
                    f"actual is {actual_mcp_count}",
                )
            )
    elif agents_text:
        # AGENTS.md exists but has no tool table — just report count
        results.append(
            Check(
                "agent_instructions_mcp_tools",
                Severity.OK,
                f"MCP server has {actual_mcp_count} tools (no table in AGENTS.md to verify).",
            )
        )

    # --- 5. Stack check (from CLAUDE.md) ---
    results.extend(_check_stack_claim(claude_text, project_root))

    # --- 6. Test framework check (from CLAUDE.md) ---
    results.extend(_check_test_framework_claim(claude_text, project_root))

    return results


def _check_stack_claim(claude_text: str, project_root: Path) -> list[Check]:
    """Audit the ``**Stack:**`` bullet against the stack THIS project declares.

    The expected keyword set used to be the literal ``{"python", "sqlite"}`` —
    Beadloom's own stack, applied to everybody's file. A TypeScript adopter was
    told their correct stack line was "missing expected keywords".
    """
    stack_match = _STACK_RE.search(claude_text)
    if not stack_match:
        return []
    declared = _declared_stack(project_root)
    if not declared:
        return [
            Check(
                "agent_instructions_stack",
                Severity.INFO,
                "Stack claim present; this project declares no `stack:` in "
                ".beadloom/flow.yml — not verified.",
            )
        ]
    claim = stack_match.group(1).strip()
    missing = sorted(set(declared) - set(_names_in(claim, declared)))
    if not missing:
        return [
            Check(
                "agent_instructions_stack",
                Severity.OK,
                f"Stack claim covers the declared stack: {', '.join(sorted(declared))}.",
            )
        ]
    return [
        Check(
            "agent_instructions_stack",
            Severity.WARNING,
            f"Stack claim does not mention the declared stack: {', '.join(missing)} "
            f"(the claim: {claim})",
        )
    ]


def _not_read(unread: tuple[UnreadManifest, ...]) -> str:
    """Each file not read and why, as a row names them: ``<file> (<reason>)``, joined by ``; ``."""
    return "; ".join(f"{manifest.file} ({manifest.reason})" for manifest in unread)


def _unknown_version_source(project_root: Path) -> str:
    """Why the project's version is unknown, as the version row says it.

    A file present and not read (BDL-UX #479), a ``dynamic`` version not followed (BDL-UX
    #495), a version a ``Cargo.toml`` inherits from a workspace Beadloom did not follow (BDL-UX
    #496), or a project whose manifests declare none.
    """
    unread = unread_version_manifests(project_root)
    if unread:
        return f"Beadloom could not read {_not_read(unread)}"
    unfollowed = unfollowed_dynamic_version(project_root)
    if unfollowed is not None:
        return (
            f"{unfollowed.manifest} declares a dynamic version Beadloom did not follow "
            f"({unfollowed.reason})"
        )
    inherited = unfollowed_workspace_version(project_root)
    if inherited is not None:
        return f"{inherited.manifest} inherits its version from the workspace, {inherited.reason}"
    return "this project declares none in pyproject.toml, package.json or Cargo.toml"


def _check_version_claim(claude_text: str, project_root: Path) -> list[Check]:
    """Audit the ``**Current version:**`` bullet against the version the project declares.

    Against the version THIS project declares — not :func:`get_actual_version`, which returns
    Beadloom's own ``__version__`` and is right about Beadloom (BDL-UX #92) and about nobody
    else (BDL-UX #183). A version that is unknown because a file was present and not read
    (:func:`unread_version_manifests`), a ``dynamic`` version was not followed
    (:func:`unfollowed_dynamic_version`) or a version inherited from a Cargo workspace was not
    followed (:func:`unfollowed_workspace_version`) is not verified, and the row names the file
    and why. Until BDL-UX #479 (``beadloom-k33s``) and #495 (``beadloom-eeje``) the row said
    the project declares none; until #496 (``beadloom-ihbb``) it said Beadloom could not read a
    ``Cargo.toml`` whose version it had not followed to the workspace. The declared version
    from ``pyproject.toml`` is its PEP 440 normal form, and the claim matches it in any spelling
    of it (:func:`_claim_matches`, BDL-UX #503).
    """
    claimed_version = _extract_version_claim(claude_text)
    if claimed_version is None:
        return []
    actual_version = detect_project_version(project_root)
    if actual_version is None:
        source = _unknown_version_source(project_root)
        return [
            Check(
                "agent_instructions_version",
                Severity.INFO,
                f"CLAUDE.md claims version {claimed_version}; {source} — not verified.",
            )
        ]
    if _claim_matches(claimed_version, actual_version):
        return [
            Check(
                "agent_instructions_version",
                Severity.OK,
                f"Version claim matches: {actual_version}",
            )
        ]
    return [
        Check(
            "agent_instructions_version",
            Severity.WARNING,
            f"Version drift: CLAUDE.md claims {claimed_version}, "
            f"this project declares {actual_version}",
        )
    ]


def _check_test_framework_claim(claude_text: str, project_root: Path) -> list[Check]:
    """Audit the ``**Tests:**`` bullet against the project's own manifests.

    The old check asserted the literal string ``pytest``, so every non-Python
    adopter's correct claim was a warning. A framework is now verified the only
    way that generalises: the claim must name a dependency the project declares
    (:func:`declared_dependency_names`), matched by :func:`_names_in`, that is a test tool
    Beadloom knows (:func:`known_test_tool`, the list the CLAUDE.md renderer writes its
    ``**Tests:**`` line from). A declared name Beadloom does not know as a test tool is not
    verified: until BDL-UX #506 (``beadloom-7dsh``) any declared dependency was a test
    framework, so ``**Tests:** click`` over a manifest declaring click read ``OK``.

    A claim no manifest read declares is not verified while a manifest is present and
    unread (:func:`unread_manifests`): the row names the file and why, since that file may
    declare it. Until BDL-UX #478 (``beadloom-atvb``) a ``package.json`` that did not parse
    read as declaring nothing, and the row was a warning saying so.
    """
    tests_match = _TESTS_RE.search(claude_text)
    if not tests_match:
        return []
    claim = tests_match.group(1)
    declared = declared_dependency_names(project_root)
    unread = unread_manifests(project_root)
    if declared is None and not unread:
        return [
            Check(
                "agent_instructions_test_framework",
                Severity.INFO,
                f"Test framework claim {claim!r}; this project has no dependency "
                "manifest Beadloom can read — not verified.",
            )
        ]
    named = _names_in(claim, declared or ())
    known = [name for name in named if known_test_tool(name) is not None]
    if known:
        return [
            Check(
                "agent_instructions_test_framework",
                Severity.OK,
                f"Test framework claim is declared by this project: {', '.join(known)}",
            )
        ]
    if named:
        return [_not_a_known_test_tool(claim, named)]
    if unread:
        return [
            Check(
                "agent_instructions_test_framework",
                Severity.INFO,
                f"Test framework claim {claim!r}; Beadloom could not read {_not_read(unread)} "
                "— not verified.",
            )
        ]
    return [
        Check(
            "agent_instructions_test_framework",
            Severity.WARNING,
            f"Test framework claim names nothing this project declares: {claim.strip()} "
            f"(declared: {', '.join(declared or ()) or 'no dependency'})",
        )
    ]


def _not_a_known_test_tool(claim: str, named: list[str]) -> Check:
    """The row for a claim naming declared dependencies none of which is a known test tool."""
    frameworks = "a test framework" if len(named) == 1 else "test frameworks"
    return Check(
        "agent_instructions_test_framework",
        Severity.INFO,
        f"Test framework claim {claim!r} names {', '.join(named)}, which this project declares "
        f"and Beadloom does not know as {frameworks} — not verified.",
    )


def _declared_stack(project_root: Path) -> tuple[str, ...]:
    """The ``stack:`` overlays declared in this project's ``flow.yml``."""
    from beadloom.onboarding.flow_config import load_flow_config

    try:
        return load_flow_config(project_root).stack
    except (FileNotFoundError, ValueError):
        return ()


def doctor_summary(checks: list[Check]) -> str:
    """Count the CHECKS, and never call a warning clean.

    ``run_checks`` returns one entry per FINDING, so ``len(checks)`` counted
    problems, not checks: deleting a declared doc added a ``nodes_without_docs``
    warning and the gate reported ``21 check(s) clean`` where it had reported 20
    — the count rose while the tree shrank (BDL-UX #174). The distinct check
    names are the number of checks; the severities say what they found.

    Moved here from the gate in BDL-UX #374 (``beadloom-ub74``), because ``beadloom
    doctor`` now ends on the same line and one sentence about one run has one home.

    A check whose every row says it could not read the index (``Severity.NOT_RUN``) is
    counted apart and named, so a run with one is never only "clean" (``beadloom-mgux``). A
    check with both a ``NOT_RUN`` row and a finding ran in part: it is counted among the
    checks that ran, whose findings it holds, and named in a ``partly run`` clause after the
    checks not run, so a warning always belongs to a check that ran (BDL-UX #387,
    ``beadloom-2hd2``; the owner's rule of 2026-10-24). Until then any ``NOT_RUN`` row named
    its check not run and left it out of the count while its warnings stayed in it.
    """
    not_run = checks_not_run(checks)
    ran = len({c.name for c in checks} - set(not_run))
    return _ran_clause(checks, ran) + not_run_clauses(not_run, checks_partly_run(checks))


def checks_not_run(checks: Sequence[Check]) -> list[str]:
    """The names of the checks whose every row is ``NOT_RUN``, sorted, each named once.

    The one reading of "a check not run" for every surface of a run: the closing line above,
    and the portal's Doctor card (``beadloom-zw6d``), which must not count it differently.
    A check with a finding beside its ``NOT_RUN`` row is :func:`checks_partly_run`'s.
    """
    return sorted(_names_not_run(checks) - _names_with_a_finding(checks))


def checks_partly_run(checks: Sequence[Check]) -> list[str]:
    """The names of the checks with a ``NOT_RUN`` row and a finding row, sorted, each once.

    Such a check read part of what it judges and found something there, so it is one of the
    checks that ran and is named apart from them, on the closing line and on the portal's
    Doctor card alike (BDL-UX #387, ``beadloom-2hd2``). A finding is any other row, ``OK``
    among them.
    """
    return sorted(_names_not_run(checks) & _names_with_a_finding(checks))


def _names_not_run(checks: Sequence[Check]) -> set[str]:
    """The names of the checks with at least one ``NOT_RUN`` row."""
    return {c.name for c in checks if c.severity is Severity.NOT_RUN}


def _names_with_a_finding(checks: Sequence[Check]) -> set[str]:
    """The names of the checks with at least one row that is not ``NOT_RUN``."""
    return {c.name for c in checks if c.severity is not Severity.NOT_RUN}


def not_run_clauses(not_run: Sequence[str], partly_run: Sequence[str]) -> str:
    """The clauses naming the checks not run, then the checks partly run; nothing for neither.

    One text for every reader: the closing line of ``beadloom doctor`` and the Gate, and the
    portal's Doctor card, which writes it from the dashboard's figures (``beadloom-2hd2``).
    """
    clauses = [
        f"; {len(names)} check(s) {words} ({', '.join(names)})"
        for words, names in (("not run", not_run), ("partly run", partly_run))
        if names
    ]
    return "".join(clauses)


def _ran_clause(checks: list[Check], ran: int) -> str:
    """What the *ran* checks that read the index found, by severity."""
    errors = sum(1 for c in checks if c.severity is Severity.ERROR)
    if errors:
        return f"{errors} integrity error(s) across {ran} check(s)"
    warnings = sum(1 for c in checks if c.severity is Severity.WARNING)
    infos = sum(1 for c in checks if c.severity is Severity.INFO)
    if not warnings and not infos:
        return f"{ran} check(s) clean"
    return f"{ran} check(s): 0 error(s), {warnings} warning(s), {infos} info"


def run_checks(
    conn: sqlite3.Connection,
    *,
    project_root: Path | None = None,
    source_reads: Sequence[SourceRead] | None = None,
) -> list[Check]:
    """Run all validation checks and return results.

    *source_reads* are what a sync-check of the same run read, which the source-coverage
    check judges instead of walking the scan paths again; ``None`` walks them.
    """
    results: list[Check] = []
    results.extend(_check_empty_summaries(conn))
    results.extend(_check_unlinked_docs(conn))
    results.extend(_check_nodes_without_docs(conn))
    results.extend(_check_docs_inside_docs_dir(conn))
    results.extend(_check_isolated_nodes(conn))
    results.extend(_check_symbol_drift(conn))
    results.extend(_check_stale_sync(conn))
    results.extend(_check_index_separator(conn))
    results.extend(_check_file_owner(conn))
    results.extend(_check_source_coverage(conn, source_reads))
    if project_root is not None:
        results.extend(_check_git_root(project_root))
        results.extend(_check_agent_instructions(project_root))
    return results
