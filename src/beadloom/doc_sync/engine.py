"""Sync engine: doc-code synchronization state management."""

# beadloom:domain=doc-sync
# beadloom:feature=sync-check

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

from beadloom.doc_sync.declared_docs import find_missing_declared_docs
from beadloom.doc_sync.doc_shape import (
    REASON_MISSING_SECTIONS,
    REASON_SECTION_NOT_IN_USE,
    STATUS_INCOMPLETE,
    check_section_shape,
)
from beadloom.doc_sync.git_baseline import changed_paths
from beadloom.doc_sync.source_reach import SourceRead, read_sources
from beadloom.doc_sync.symbol_surface import (
    annotated_symbols,
    describe_move,
    file_surface,
    read_recorded,
    record,
)
from beadloom.doc_sync.sync_rows import SyncRun
from beadloom.infrastructure.content_digest import content_digest, file_digest
from beadloom.infrastructure.doc_roots import (
    SPACE_WORKING,
    DocSpaces,
    resolve_doc_spaces,
    resolve_docs_dir,
)
from beadloom.infrastructure.file_owner import FileOwnership, decided_owners
from beadloom.infrastructure.repository import (
    covering_prefix,
    get_owned_code_files,
    read_recorded_tests,
)

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Collection, Mapping, Sequence

    from beadloom.infrastructure.repository import RecordedTests


def _compute_symbols_hash(
    conn: sqlite3.Connection, ref_id: str, *, file_path: str | None = None
) -> str:
    """SHA-256 of the sorted ``code_symbols`` for *ref_id*, optionally in one file.

    Without *file_path* this is the NODE's symbol surface. With it, the surface
    of that one file under this node — the granularity at which a doc-code pair
    actually makes its claim, and the fact BDL-UX #182 says the staleness
    verdict must be computed against.

    Returns an empty string when nothing matches. For the node form that means
    an unlinked node; for the file form it means this file contributes no
    annotated symbol to the node (it was paired through the node's declared
    ``source``, not through an annotation), and the caller must NOT read that as
    "unchanged".
    """
    rows = annotated_symbols(conn, ref_id, file_path=file_path)
    if not rows:
        return ""
    data = "|".join(f"{path}:{name}:{kind}" for path, name, kind in rows)
    return hashlib.sha256(data.encode()).hexdigest()


@dataclass
class SyncPair:
    """A doc-code pair linked through a shared ref_id."""

    ref_id: str
    doc_path: str
    code_path: str
    doc_hash: str
    code_hash: str


def _annotated_files_by_ref(conn: sqlite3.Connection) -> dict[str, list[tuple[str, str]]]:
    """Map ``ref_id -> [(file_path, file_hash)]`` from code-symbol annotations.

    One pass over ``code_symbols``; the previous shape re-scanned the whole
    table once per linked doc.
    """
    by_ref: dict[str, list[tuple[str, str]]] = {}
    seen: set[tuple[str, str]] = set()
    for sym in conn.execute("SELECT file_path, file_hash, annotations FROM code_symbols"):
        annotations: dict[str, Any] = json.loads(sym["annotations"])
        file_path = str(sym["file_path"])
        for value in annotations.values():
            if not isinstance(value, str) or (value, file_path) in seen:
                continue
            seen.add((value, file_path))
            by_ref.setdefault(value, []).append((file_path, str(sym["file_hash"])))
    return by_ref


# Excluded filenames — boilerplate, not doc-worthy. Read by the coverage
# backstop, and by the pairing of a node's unannotated files, so a document is
# never newly held to a file the backstop says it need not describe.
_COVERAGE_EXCLUDE = frozenset({"__init__.py", "conftest.py", "__main__.py"})


def _code_files_of(
    conn: sqlite3.Connection,
    ref_id: str,
    annotated_here: list[tuple[str, str]],
    annotated_anywhere: Collection[str],
    claimed: Mapping[str, str | None],
) -> list[tuple[str, str]]:
    """The ``(path, hash)`` files a node's document is held to.

    An annotation claims a file for the node it names. A file that carries no
    annotation belongs to the node whose ``source`` owns it, whatever its
    siblings carry: before ``beadloom-oo4m`` the annotated files REPLACED the
    owned ones, so one ``// beadloom:component=`` line in one ``.vue`` file took
    the site theme's node from 17 pairs to 1 and nothing said so. A node that
    claims nothing by annotation keeps every file it owns, annotated elsewhere
    or not (the #146 fallback), except a file an annotation *claims* for another
    node (*claimed*, the decided claims of :mod:`beadloom.infrastructure.file_owner`):
    one owner per file, so a module annotated to a node whose source does not hold it
    pairs with that node's document and no longer with the directory's as well
    (BDL-UX #342). Boilerplate (``_COVERAGE_EXCLUDE``) joins only through that fallback,
    as before.
    """
    owned = [
        (path, file_hash)
        for path, file_hash in get_owned_code_files(conn, ref_id)
        if claimed.get(path, ref_id) == ref_id
    ]
    if not annotated_here:
        return owned
    held = {path for path, _hash in annotated_here}
    unclaimed = [
        (path, file_hash)
        for path, file_hash in owned
        if path not in held
        and path not in annotated_anywhere
        and Path(path).name not in _COVERAGE_EXCLUDE
    ]
    return [*annotated_here, *unclaimed]


# beadloom:domain=doc-sync
def build_sync_state(conn: sqlite3.Connection) -> list[SyncPair]:
    """Build sync pairs for every node that has a linked doc AND indexed code.

    A node's code files are the ones whose symbols carry its annotation
    (``# beadloom:<kind>=<ref>``) together with the files its declared
    ``source`` OWNS that carry no annotation at all (:func:`_code_files_of`).
    Pairing through ``source`` is the fix for BDL-UX #146: pairing keyed on
    annotations alone meant a node whose annotation sat somewhere tree-sitter
    does not read it as a comment — or which simply declared ``source:``
    without annotating — contributed no pairs at all, and a freshness gate with
    no pairs reports "clean" for files it never opened.

    Nodes that still yield no pair are not silently dropped: see
    :func:`find_unchecked_doc_nodes`, which names them. A file that no pair
    holds is named by :func:`check_source_coverage`.

    A test is the node's test, not its code, and pairs with no document: a test
    beside the code (BDL-UX #349) and a file under a test root declared inside a
    source (BDL-UX #366), which the code scan reads, so ``file_index`` holds it as
    code, and a one-line test edit read ``stale (hash_changed)`` on a document that
    does not describe the test. The test binding still holds it.
    """
    doc_rows = conn.execute(
        "SELECT ref_id, path, hash FROM docs WHERE ref_id IS NOT NULL"
    ).fetchall()
    if not doc_rows:
        return []

    annotated = _annotated_files_by_ref(conn)
    annotated_anywhere = {path for files in annotated.values() for path, _hash in files}
    claimed = decided_owners(conn)
    tests = read_recorded_tests(conn)
    pairs: list[SyncPair] = []

    for doc_row in doc_rows:
        ref_id = str(doc_row["ref_id"])
        code_files = [
            (path, file_hash)
            for path, file_hash in _code_files_of(
                conn, ref_id, annotated.get(ref_id, []), annotated_anywhere, claimed
            )
            if path not in tests
        ]
        pairs.extend(
            SyncPair(
                ref_id=ref_id,
                doc_path=str(doc_row["path"]),
                code_path=code_path,
                doc_hash=str(doc_row["hash"]),
                code_hash=code_hash,
            )
            for code_path, code_hash in code_files
        )

    return pairs


#: The status token of a document :func:`find_unchecked_doc_nodes` names: the one
#: ``sync-check --porcelain`` prints in its first column for the row, and the badge's status.
STATUS_UNCHECKED = "unchecked"

#: The reason :func:`find_unchecked_doc_nodes` gives a node that declares no source: a
#: document tied to no code, which the portal badges as a reference.
REASON_NO_SOURCE = "no_source"

#: Why a node contributes no pair, in the reader's terms, keyed by the reason token of
#: :func:`find_unchecked_doc_nodes`; ``{source}`` is the row's ``details``.
_NOT_CHECKED_WHY = {
    "no_indexed_code": "no indexed code under '{source}'",
    "files_owned_by_nested_nodes": "every file under '{source}' belongs to a nested node",
    "only_test_files": "every file under '{source}' is a test, and a test pairs with no document",
    REASON_NO_SOURCE: "the node declares no source path",
}


def why_not_checked(row: Mapping[str, str]) -> str:
    """The sentence ``sync-check`` prints after ``not checked:`` for a row of
    :func:`find_unchecked_doc_nodes`.

    One function, so the command's ``[warn]`` row and the portal's badge of the same document
    say the same thing (BDL-UX #409, under the owner's #390 ruling).
    """
    return _NOT_CHECKED_WHY[row["reason"]].format(source=row["details"])


def find_unchecked_doc_nodes(conn: sqlite3.Connection) -> list[dict[str, str]]:
    """Nodes that declare a doc but contribute no sync pair.

    A freshness gate must never let "clean" stand for "nothing was looked at"
    (BDL-UX #146). Everything reachable is paired by :func:`build_sync_state`;
    what remains here is the honest residue — a doc whose node has no indexed
    code under it — and it is reported rather than dropped.

    Advisory only: this never changes an exit code, so a project that is green
    today does not turn red on upgrade.
    """
    paired = {str(row["ref_id"]) for row in conn.execute("SELECT DISTINCT ref_id FROM sync_state")}
    tests = read_recorded_tests(conn)
    rows = conn.execute(
        "SELECT DISTINCT d.ref_id AS ref_id, d.path AS doc_path, n.source AS source "
        "FROM docs d JOIN nodes n ON n.ref_id = d.ref_id "
        "WHERE d.ref_id IS NOT NULL ORDER BY d.ref_id, d.path"
    ).fetchall()
    return [
        {
            "ref_id": str(row["ref_id"]),
            "doc_path": str(row["doc_path"]),
            **_unchecked_reason(conn, str(row["source"] or ""), tests=tests),
        }
        for row in rows
        if str(row["ref_id"]) not in paired
    ]


def _unchecked_reason(
    conn: sqlite3.Connection, source: str, tests: RecordedTests | None = None
) -> dict[str, str]:
    """Say WHY a node contributes no pair, distinguishing the three causes.

    "No indexed code under X" would be false for a container whose every file
    belongs to a nested node — the reader would go looking for missing code
    that is in fact indexed, just owned elsewhere. The two cases get different
    words because they call for different action: index the code, or nothing.

    Both questions are asked of ``file_index``, not of ``code_symbols``, since
    BDL-061.50. Keyed on symbols, this branch answered ``no_indexed_code`` for
    ``graph-reads`` — a fully indexed 75-line re-export facade with no top-level
    ``def`` — and sent the reader hunting for missing code (review .7 MAJOR 3).
    It was the ONE place in this repository where the reason was exercised, and
    naming the residue accurately is the whole mechanism by which "clean means
    checked, and where it cannot, it says so" is worth anything.

    A file of *tests* is indexed as code and pairs with no document (BDL-UX
    #349, #366), so a source whose indexed files are all tests is neither empty
    nor owned elsewhere: it reads ``only_test_files``, a reason of its own.
    *tests* is read from *conn* when the caller has not read it once for many
    nodes.
    """
    if not source:
        return {"reason": REASON_NO_SOURCE, "details": ""}
    if tests is None:
        tests = read_recorded_tests(conn)
    prefix = covering_prefix(source)
    if prefix.endswith("/"):
        rows = conn.execute(
            "SELECT path FROM file_index WHERE kind = 'code' AND path LIKE ?",
            (f"{prefix}%",),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT path FROM file_index WHERE kind = 'code' AND path = ?",
            (prefix,),
        ).fetchall()
    indexed = [str(row[0]) for row in rows]
    if any(path not in tests for path in indexed):
        return {"reason": "files_owned_by_nested_nodes", "details": source}
    if indexed:
        return {"reason": "only_test_files", "details": source}
    return {"reason": "no_indexed_code", "details": source}


def _file_hash(path: Path) -> str | None:
    """The file's digest as the index records it, or ``None`` when no file is there.

    The digest of the bytes as stored, from the one function the reindex hashes with
    (:func:`~beadloom.infrastructure.content_digest.file_digest`), so a pair's baseline and
    the file it was taken from compare equal whatever the file's line endings (BDL-UX #370).
    Nothing is decoded, so no codec, error handler or newline rule can stand between the two
    readers, and bytes that are not UTF-8 have a digest like any others.
    """
    if not path.is_file():
        return None
    return file_digest(path)


#: The four verdicts a pair can carry, and the distinction the whole of BDL-UX
#: #174/#175 turns on: ``ok`` and ``stale`` are outcomes of a comparison that
#: HAPPENED, while ``missing`` (the file is gone) and ``unverified`` (there was
#: nothing to compare against) are states in which the checker cannot know.
#: *Unverifiable is not clean*, and the two must not print the same word.
STATUS_OK = "ok"
STATUS_STALE = "stale"
STATUS_MISSING = "missing"
STATUS_UNVERIFIED = "unverified"

#: A pair whose document is in the WORKING space and is exempt from freshness by
#: DECLARATION (BDL-061 S5). Not ``ok`` — nothing was verified — and deliberately
#: absent from :data:`BLOCKING_STATUSES`: an ACTIVE.md records progress within a
#: bead rather than what the code is, so holding it against the code would
#: compare a document to something it never described. The exemption is read from
#: ``doc_roots`` and never inferred from a missing pair, because an absence is
#: evidence of nothing and deleting a pair must not make a check quieter.
STATUS_EXEMPT = "exempt"

#: A pair whose DOCUMENT changed after the index was built, beside code that did not move
#: from the pair's baseline (BDL-UX #392, the owner's rule of 2026-10-24). Not ``stale``:
#: ``stale`` says the code moved after the document was last brought current, and here the
#: document moved after the code, so its writer has just made it current. Not ``ok`` either:
#: the index still holds the document's old hash, and the reindex that records the new one is
#: the remedy the row names. Deliberately absent from :data:`BLOCKING_STATUSES`, because no
#: verdict is lost — the reindex reads the pair ``ok``, by its own rule that a document edit
#: it reads takes the code beside it as the pair's baseline (#361, #373). The engine assigns it
#: only where every other comparison read ``ok``, so it is the ``ok`` a reindex would record
#: and never hides a verdict a reindex would not clear. The status and its reason are one
#: token, as ``ok`` is: there is one way for a pair to be in this state.
STATUS_DOC_CHANGED = "doc_changed"
REASON_DOC_CHANGED = "doc_changed"

#: The details of a ``doc_changed`` row: what happened and what records it, in one sentence,
#: so a surface that prints the details (``sync-check``, the MCP ``sync_check`` rows) names
#: the remedy without a lookup of its own.
DOC_CHANGED_DETAILS = (
    "the document changed after the index was built and its code did not; "
    "`beadloom reindex` records the document's new hash"
)

#: Why an exempt pair was not checked — one reason token, so a caller reads
#: the same field it reads for every other outcome.
REASON_WORKING_SPACE = "working_space"

#: This pair's OWN code file changed its symbol surface. The document describes
#: something that moved, the writer can see what moved, and revising the document
#: is an act with evidence behind it.
REASON_SYMBOLS_CHANGED = "symbols_changed"

#: A DIFFERENT code file of the same node changed its symbol surface; this pair's
#: own file did not. The pair is ``unverified`` rather than ``stale`` because the
#: comparison it can make came out equal, and the one it cannot make — whether
#: the shared document still describes the node — is not a fact about this file.
#:
#: The distinction is the whole of BDL-UX #182. While the follower printed
#: ``stale/symbols_changed``, the only action available for it was re-attestation
#: without evidence (#163), because nothing about its file had changed to revise
#: the document against. Measured on this repository: one new package made 72
#: pairs stale and 10 of them named a modified file.
REASON_SIBLING_SYMBOLS_CHANGED = "sibling_symbols_changed"

#: The pair's own bytes differ from the baseline recorded for it.
REASON_HASH_CHANGED = "hash_changed"
#: The baseline is the tree the index was built from, and git sees the code move.
REASON_HASH_CHANGED_SINCE_HEAD = "hash_changed_since_head"
#: A code file under the node's source is owned by no pair, annotation or marker.
REASON_UNTRACKED_FILES = "untracked_files"
#: The document does not name every module of the node's source directory.
REASON_MISSING_MODULES = "missing_modules"

#: The stale reasons a re-attestation CLEARS, and nothing else. Each is a
#: comparison against a recorded baseline, and attesting rewrites that baseline.
#: Measured through the real reindex + ``attest_ref`` + ``check_sync`` pipeline
#: rather than reasoned from the code (``tests/test_a_remediation_can_be_followed.py``):
#: these three moved, while ``untracked_files`` and ``missing_modules`` did not,
#: because one needs a pair that does not exist yet and the other reads what the
#: document says.
#:
#: An ALLOW-LIST, deliberately. Before BDL-069 every stale reason printed "run
#: ``sync-update``", and ``missing_modules`` inherited an instruction that could
#: not clear it (BDL-UX #282). A reason added later is not clearable until it has
#: been measured to be.
REASONS_ATTESTATION_CLEARS = frozenset(
    {REASON_HASH_CHANGED, REASON_HASH_CHANGED_SINCE_HEAD, REASON_SYMBOLS_CHANGED}
)

#: What clears a reason that re-attesting cannot clear, and why re-attesting
#: cannot. ``{details}`` is the row's own detail, ``{doc_path}`` its document.
_CONTENT_REMEDIES: Mapping[str, str] = {
    REASON_MISSING_MODULES: (
        "name {details} in {doc_path}; re-attesting cannot clear missing_modules, "
        "because the check reads what the document says, not a recorded hash"
    ),
    REASON_UNTRACKED_FILES: (
        "pair {details} with {doc_path}: annotate each file with "
        "`# beadloom:<kind>={ref_id}`, or add `<!-- beadloom:track=<path> -->` to the "
        "document for each; re-attesting cannot clear untracked_files, because no "
        "pair exists for such a file to attest"
    ),
}

#: The ``untracked_files`` remedy when the index has not read a file it names (the row's
#: ``unread``): a reindex is the first outcome, since it pairs a file under the node's
#: source, and the annotation and the marker are for a file it still leaves untracked.
#: Before, the remedy named only those two, and an adopter's new file needed neither
#: (BDL-UX #348).
_UNREAD_UNTRACKED_REMEDY = (
    "pair {details} with {doc_path}: run `beadloom reindex --full` first, because the "
    "index has not read {unread}; for a file still untracked after it, annotate each "
    "file with `# beadloom:<kind>={ref_id}`, or add `<!-- beadloom:track=<path> -->` "
    "to the document for each; re-attesting cannot clear untracked_files, because no "
    "pair exists for such a file to attest"
)

_UNMEASURED_REMEDY = (
    "revise {doc_path} against the code and re-run `beadloom sync-check`; "
    "re-attesting is not known to clear {reason}, because nothing has measured it"
)


def _untracked_details(
    ownership: FileOwnership, ref_id: str, untracked: Collection[str]
) -> str:
    """The ``untracked_files`` details of *ref_id*'s row: each file's name and its owner.

    The owner is the one *ownership* names (:mod:`beadloom.infrastructure.file_owner`),
    *ref_id* or a part of it (BDL-UX #347), so the reader sees which node the check
    counted the file for rather than finding it in the engine. Files are grouped by owner
    in their order, the groups joined by ``; ``:
    ``a.py, b.py (owned by x); c.py (owned by x-part)``.
    """
    groups: dict[str, list[str]] = {}
    for path in untracked:
        owner = ownership.owner_of(path) or ref_id
        groups.setdefault(owner, []).append(Path(path).name)
    return "; ".join(f"{', '.join(names)} (owned by {owner})" for owner, names in groups.items())


def attestation_clears(reason: str) -> bool:
    """Whether re-attesting a stale pair can clear *reason*.

    ``False`` for a reason this module has not measured, so a new reason cannot
    inherit an instruction to re-attest (see :data:`REASONS_ATTESTATION_CLEARS`).
    """
    return reason in REASONS_ATTESTATION_CLEARS


def content_remedy(row: Mapping[str, Any]) -> str:
    """What clears a stale *row* whose reason re-attesting cannot clear.

    The one wording every surface prints — the gate's remediation, the report
    footer, and ``sync-update``'s account of what it left — so the instruction
    and the reason it answers cannot drift apart between them. An
    ``untracked_files`` row whose ``unread`` names files the index has not read
    is told to reindex first (BDL-UX #348), and its files are named from the
    row's ``untracked``, the details without what the check read (BDL-UX #375).
    """
    reason = str(row.get("reason", ""))
    unread = row.get("unread")
    if reason == REASON_UNTRACKED_FILES and unread:
        template = _UNREAD_UNTRACKED_REMEDY
    else:
        template = _CONTENT_REMEDIES.get(reason, _UNMEASURED_REMEDY)
    return template.format(
        details=row.get("untracked") or row.get("details") or "the files the check named",
        doc_path=row.get("doc_path") or "the document",
        ref_id=row.get("ref_id", ""),
        reason=reason,
        unread=unread,
    )


def _exempt_reason(doc_path: str, spaces: DocSpaces) -> str | None:
    """The declared reason *doc_path* is exempt from freshness, or ``None``.

    A skip always says why (this epic's S1 discipline), so the declaration's
    own reason travels with the row. An exemption declared without one is a
    config error reported by ``docs spaces``; it still applies here, because
    making the remedy for a missing sentence a wave of stale documents would
    teach a reader to delete the declaration instead of writing the sentence.
    """
    if not spaces.working.exempt_from_freshness:
        return None
    # ONE spelling. A `sync_state` row names its document relative to the docs
    # directory and every root glob is written relative to the project, so
    # asking with the row's own spelling asked a different question from the one
    # the spaces report asks about the same file (`beadloom-mr2l.75`).
    if spaces.space_of(spaces.project_path(doc_path)) != SPACE_WORKING:
        return None
    return spaces.working.reason or "declared exempt without a stated reason"

#: Which baseline produced a verdict. Reported on every pair so a green result
#: says what it was green against, instead of printing a count that means
#: nothing (BDL-UX #175).
BASELINE_INDEX = "index"
BASELINE_GIT = "git:HEAD"
BASELINE_NONE = "none"

#: Statuses that must fail a gate: the tree does not meet the bar (``stale``) or
#: the thing to check is gone (``missing``). ``unverified`` is deliberately NOT
#: here — it is reported by name and never counted as fresh, but a project that
#: cannot supply a baseline is not thereby broken. Nor is ``doc_changed``: its
#: pair reads ``ok`` after the reindex it names (BDL-UX #392).
BLOCKING_STATUSES = frozenset({STATUS_STALE, STATUS_MISSING})

#: Every verdict a ``sync-check`` row can carry, worst first: the owner's order of 2026-10-24
#: (BDL-UX #390, amended after #392). ``exempt`` is a declaration rather than a finding, so it
#: ranks above ``ok`` alone. ``unchecked`` (BDL-UX #409) stands beside ``incomplete``, the other
#: row ``sync-check`` marks ``[warn]``, and after it: a document lacking a section is a finding on
#: the text itself. The portal's badge names a document's worst row by this order, and the
#: ``--report`` table counts the verdicts in it (BDL-UX #419), so the two cannot rank one row
#: differently.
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

#: The verdicts a check that needs no baseline may overrule with its own stale reason
#: (``untracked_files``, ``missing_modules``): a comparison that found nothing, or could
#: not be made. ``doc_changed`` is one of them, since it is an ``ok`` the index has not
#: recorded yet, and a non-blocking verdict that kept a blocking one off the row would lose
#: it, the way a ``hash_changed`` row keeps ``untracked_files`` off its own.
_OVERRULED_BY_CONTENT = frozenset({STATUS_OK, STATUS_UNVERIFIED, STATUS_DOC_CHANGED})

#: Re-exported so a caller that already imports the status vocabulary from the
#: engine finds the structural one beside the five content ones, rather than
#: having to know which module each verdict was born in.
_SHAPE_VOCABULARY = (
    STATUS_INCOMPLETE,
    REASON_MISSING_SECTIONS,
    REASON_SECTION_NOT_IN_USE,
)

#: Where a pair's stored baseline came from, written by the reindex that built
#: it. ``index_build`` is a baseline copied from the tree at build time and
#: therefore worth nothing on its own; ``carried`` came from an earlier index
#: generation; ``attested`` followed an observed doc edit or an explicit
#: ``sync-update``. The vocabulary lives in the domain that interprets it.
BASELINE_SOURCE_INDEX_BUILD = "index_build"
BASELINE_SOURCE_CARRIED = "carried"
BASELINE_SOURCE_ATTESTED = "attested"

#: Sentinel: the git baseline has not been consulted yet. Distinct from ``None``,
#: which is git's own answer ("I cannot tell you"), so an unavailable git is
#: asked once per run rather than once per pair.
_UNREAD: Any = object()


def _own_file_move(
    conn: sqlite3.Connection,
    ref_id: str,
    code_path: str,
    stored_hash: str,
    stored_surface: str,
) -> tuple[bool | None, str]:
    """Whether *code_path*'s own symbol surface moved since its baseline, and how.

    ``(None, "")`` when the baseline recorded nothing to compare with. The recorded
    surface is read first because it can also say WHICH symbols moved, and because it
    holds an empty surface as ``[]``, which the hash cannot: a file that declares no
    symbol of the node used to store ``''`` and read as a fact nobody recorded
    (BDL-UX #346). A row that recorded only the hash says that the surface moved,
    not how.
    """
    recorded = read_recorded(stored_surface)
    if recorded is not None:
        move = describe_move(recorded, file_surface(conn, ref_id, code_path))
        return bool(move), move
    if stored_hash:
        return _compute_symbols_hash(conn, ref_id, file_path=code_path) != stored_hash, ""
    return None, ""


def _files_whose_symbols_moved(conn: sqlite3.Connection, ref_id: str) -> tuple[str, ...]:
    """The node's own code files whose symbol surface differs from its baseline.

    A follower pair is told which file to look at instead of being handed
    ``sync-update`` for a document nobody has grounds to re-attest. Two
    populations count as moved: a paired file whose recorded surface no longer
    matches, and a file the node has gained since the baseline — the arrival is
    exactly what moved the node hash, so leaving it unnamed would report an
    effect with no cause.
    """
    baselined = {
        str(row["code_path"]): (
            str(row["file_symbols_hash"] or ""),
            str(row["file_symbols"] or ""),
        )
        for row in conn.execute(
            "SELECT code_path, file_symbols_hash, file_symbols FROM sync_state WHERE ref_id = ?",
            (ref_id,),
        )
    }
    moved = {
        code_path
        for code_path, (stored_hash, stored_surface) in baselined.items()
        if _own_file_move(conn, ref_id, code_path, stored_hash, stored_surface)[0]
    }
    moved |= {path for path, _, _ in annotated_symbols(conn, ref_id) if path not in baselined}
    return tuple(sorted(moved))


def _symbol_drift_verdict(
    conn: sqlite3.Connection,
    ref_id: str,
    code_path: str,
    stored: tuple[str, str],
    moved: tuple[str, ...],
) -> tuple[str, str, str]:
    """Verdict for a pair whose NODE's symbol surface moved: did it move here?

    *stored* is the pair's ``(file_symbols_hash, file_symbols)``. A stale pair's
    details name the symbols that moved when the baseline recorded them. A row
    that recorded neither (an index written before BDL-061 S6, or one the reindex
    left unrecorded while its node was in drift) keeps the node-level answer.
    Reading a missing fact as "unchanged" would make an un-rebuilt index quieter
    than a rebuilt one, which is the one failure worse than the noise this replaces.
    """
    moved_here, move = _own_file_move(conn, ref_id, code_path, *stored)
    if moved_here is None or moved_here:
        return STATUS_STALE, REASON_SYMBOLS_CHANGED, move
    others = ", ".join(Path(f).name for f in moved if f != code_path)
    return STATUS_UNVERIFIED, REASON_SIBLING_SYMBOLS_CHANGED, others


def _missing_side(current_doc_hash: str | None, current_code_hash: str | None) -> str | None:
    """Which side of the pair no longer exists on disk, if either.

    A pair whose file is gone used to be skipped by both hash comparisons and
    fall through as ``ok`` — "the gate is defeated by deleting documentation"
    (BDL-UX #174), from the other side.
    """
    if current_doc_hash is None:
        return "doc_missing"
    if current_code_hash is None:
        return "code_missing"
    return None


def _corroborate_with_git(
    doc_path: str, code_path: str, changed: frozenset[str] | None, docs_dir: str
) -> tuple[str, str, str]:
    """Verdict for a pair whose only baseline is the tree the index was built from.

    Such a pair compares equal to its baseline by construction, so the stored
    answer is worthless and git is asked instead: code that differs from ``HEAD``
    while its doc does not is drift the rebuild absorbed. When git cannot answer
    the pair is ``unverified`` — reported, never green by default.
    """
    if changed is None:
        return STATUS_UNVERIFIED, "no_baseline", BASELINE_NONE
    doc_changed = str(Path(docs_dir) / doc_path) in changed
    if code_path in changed and not doc_changed:
        return STATUS_STALE, REASON_HASH_CHANGED_SINCE_HEAD, BASELINE_GIT
    return STATUS_OK, "ok", BASELINE_GIT


def check_sync(
    conn: sqlite3.Connection,
    project_root: Path | None = None,
    *,
    section_requirements: Mapping[str, tuple[str, ...]] | None = None,
) -> list[dict[str, Any]]:
    """The rows of :func:`run_sync_check`, for a caller that states no population."""
    return run_sync_check(
        conn, project_root, section_requirements=section_requirements
    ).rows


def run_sync_check(
    conn: sqlite3.Connection,
    project_root: Path | None = None,
    *,
    section_requirements: Mapping[str, tuple[str, ...]] | None = None,
) -> SyncRun:
    """Check sync_state entries against actual file hashes on disk.

    Reads files directly from disk to detect changes since last sync,
    independent of whether reindex has been run.  Also runs source
    coverage and doc coverage checks to catch untracked files and
    missing module mentions.

    Parameters
    ----------
    conn:
        Open SQLite connection.
    project_root:
        Project root directory. If None, inferred from DB path.
    section_requirements:
        Required document sections keyed by GRAPH node kind, from
        :func:`beadloom.onboarding.doc_templates.required_sections_by_node_kind`.
        ``None`` means structure is NOT checked — the reason is passed in rather
        than read here because the templates live in the ``onboarding`` peer
        domain, which this one must not import.

    Returns the run: its rows, dicts with doc_path, code_path, ref_id, status,
    reason, baseline and optional details, and what the untracked-file check
    read, so a caller that states the population, or runs the check again in
    the same run, reads those files instead of walking the scan paths again
    (``beadloom-j93v``). A surface publishes a row through
    :func:`beadloom.doc_sync.sync_rows.public_row`.
    """
    # An empty sync_state is NOT a clean project: phases 2 and 3 below check
    # doc coverage against files on disk and need no pairs to do it. Returning
    # early here meant a project where nothing paired skipped every check and
    # printed a green "No sync pairs found" (BDL-UX #146).
    sync_rows = conn.execute("SELECT * FROM sync_state").fetchall()

    # Infer project root from database path if not provided.
    if project_root is None:
        db_path = conn.execute("PRAGMA database_list").fetchone()[2]
        project_root = Path(db_path).parent.parent  # .beadloom/beadloom.db → project

    results: list[dict[str, Any]] = []
    # Read at most once per run, and only if some pair actually needs it.
    git_changed: frozenset[str] | None = _UNREAD
    spaces = resolve_doc_spaces(project_root)
    # Which of a node's files moved their symbols, computed at most once per
    # node: every pair of that node asks the same question about the same set.
    moved_by_ref: dict[str, tuple[str, ...]] = {}

    for row in sync_rows:
        doc_path = row["doc_path"]
        code_path = row["code_path"]
        ref_id = row["ref_id"]
        stored_code_hash = row["code_hash_at_sync"]
        stored_doc_hash = row["doc_hash_at_sync"]
        doc_hash_at_last_edit: str = (
            row["doc_hash_at_last_edit"]
            if "doc_hash_at_last_edit" in row.keys()  # noqa: SIM118 - sqlite3.Row `in` checks values, not keys
            else ""
        )
        baseline_source: str = (
            row["baseline_source"]
            if "baseline_source" in row.keys()  # noqa: SIM118 - sqlite3.Row `in` checks values, not keys
            else ""
        )

        exempt_reason = _exempt_reason(doc_path, spaces)

        # Hash actual files on disk, under the documentation directory the
        # project declared — the same one the classification above asked about.
        current_doc_hash = _file_hash(project_root / spaces.docs_dir / doc_path)
        current_code_hash = _file_hash(project_root / code_path)

        # A file that is gone is reported before any exemption is applied. The
        # exemption says a WORKING document was never a description of the code,
        # which is a statement about freshness and none at all about existence;
        # excusing an absent file would make deleting it quieter than leaving it
        # (BDL-UX #174) through the one verdict that never blocks.
        gone = _missing_side(current_doc_hash, current_code_hash)
        if gone is None and exempt_reason is not None:
            results.append(
                {
                    "doc_path": doc_path,
                    "code_path": code_path,
                    "ref_id": ref_id,
                    "status": STATUS_EXEMPT,
                    "reason": REASON_WORKING_SPACE,
                    "baseline": BASELINE_NONE,
                    "details": exempt_reason,
                }
            )
            continue

        if gone is not None:
            conn.execute(
                "UPDATE sync_state SET status = ? WHERE doc_path = ? AND code_path = ?",
                (STATUS_MISSING, doc_path, code_path),
            )
            results.append(
                {
                    "doc_path": doc_path,
                    "code_path": code_path,
                    "ref_id": ref_id,
                    "status": STATUS_MISSING,
                    "reason": gone,
                    "baseline": BASELINE_NONE,
                }
            )
            continue

        status = "ok"
        reason = "ok"
        details = ""
        baseline = BASELINE_INDEX

        # --- Two-phase sync detection ---
        # When doc_hash_at_last_edit is set, use it to detect code drift
        # that survives reindex (which resets code_hash_at_sync).
        doc_edited = (
            bool(current_doc_hash)
            and bool(doc_hash_at_last_edit)
            and current_doc_hash != doc_hash_at_last_edit
        )
        # The two facts the verdict is taken from: the document differs from the hash the
        # index recorded for it, and the code differs from the pair's baseline.
        doc_unrecorded = current_doc_hash != stored_doc_hash
        code_moved = current_code_hash != stored_code_hash

        # Record an observed document edit BEFORE judging, and judge against what was
        # recorded. Judging first compared the code with the baseline this run was about
        # to replace, so the pair read stale once and ok on the next run over the same
        # tree, and the Gate runs sync-check once (BDL-UX #361).
        #
        # An OBSERVED doc edit is evidence, so this baseline stops being the tree's own echo
        # and becomes attested (BDL-UX #175), and its hash becomes the pair's last edit. The
        # code baseline is never moved here (S4R on #361): a reindex that read the edit
        # wrote it beside the code it was observed with, and a code edit made after that
        # reindex is drift the document edit does not excuse.
        #
        # An edit the index has not recorded, observed beside code that moved, records
        # nothing (BDL-UX #392). Recording its hash as the last edit would leave the next
        # run no way to tell that the code moved before it, so the pair would read stale
        # once and doc_changed after; left unrecorded, it reads stale on every run, and the
        # reindex that reads the document takes the code beside it as the baseline, as it
        # does when no check ran between the edits and the reindex.
        observed_beside_moved_code = doc_unrecorded and code_moved
        if doc_edited and current_doc_hash and not observed_beside_moved_code:
            conn.execute(
                "UPDATE sync_state SET baseline_source = ?, doc_hash_at_last_edit = ? "
                "WHERE doc_path = ? AND code_path = ?",
                (BASELINE_SOURCE_ATTESTED, current_doc_hash, doc_path, code_path),
            )
            baseline_source = BASELINE_SOURCE_ATTESTED
        elif not doc_hash_at_last_edit and current_doc_hash and not observed_beside_moved_code:
            # Legacy/first run: initialize doc_hash_at_last_edit.
            conn.execute(
                "UPDATE sync_state "
                "SET doc_hash_at_last_edit = ? "
                "WHERE doc_path = ? AND code_path = ?",
                (current_doc_hash, doc_path, code_path),
            )

        if code_moved:
            status = "stale"
            reason = REASON_HASH_CHANGED

        # Symbol-level drift detection, at the granularity of the file that moved.
        # The node hash answers "did this document's subject move at all"; the
        # file hash answers "did it move HERE". Only the second one can make THIS
        # pair stale (BDL-UX #182).
        stored_symbols_hash = row["symbols_hash"] if "symbols_hash" in row.keys() else ""  # noqa: SIM118 - sqlite3.Row `in` checks values, not keys
        stored_file_symbols = (
            str(row["file_symbols_hash"] or "")
            if "file_symbols_hash" in row.keys()  # noqa: SIM118 - sqlite3.Row `in` checks values, not keys
            else "",
            str(row["file_symbols"] or "")
            if "file_symbols" in row.keys()  # noqa: SIM118 - sqlite3.Row `in` checks values, not keys
            else "",
        )
        if stored_symbols_hash and status == STATUS_OK:
            current_symbols_hash = _compute_symbols_hash(conn, ref_id)
            if current_symbols_hash != stored_symbols_hash:
                if ref_id not in moved_by_ref:
                    moved_by_ref[ref_id] = _files_whose_symbols_moved(conn, ref_id)
                status, reason, details = _symbol_drift_verdict(
                    conn, ref_id, code_path, stored_file_symbols, moved_by_ref[ref_id]
                )

        # A baseline the index invented from the tree it was just built from
        # cannot make a pair fresh: ask git, or say it was not checked.
        if status == "ok" and baseline_source == BASELINE_SOURCE_INDEX_BUILD:
            if git_changed is _UNREAD:
                git_changed = changed_paths(project_root)
            status, reason, baseline = _corroborate_with_git(
                doc_path, code_path, git_changed, spaces.docs_dir
            )

        # Every comparison read ok, and the document is not the one the index recorded: the
        # ok a reindex would record, which the row names until one does (BDL-UX #392).
        if status == STATUS_OK and doc_unrecorded:
            status, reason, details = STATUS_DOC_CHANGED, REASON_DOC_CHANGED, DOC_CHANGED_DETAILS

        # Update status in DB. The column records the pair's freshness, and a doc_changed
        # pair is not behind its code, so it records ok: what the reindex the row names would
        # write, and what `status`, `doctor` and the portal read as not stale.
        conn.execute(
            "UPDATE sync_state SET status = ? WHERE doc_path = ? AND code_path = ?",
            (STATUS_OK if status == STATUS_DOC_CHANGED else status, doc_path, code_path),
        )

        results.append(
            {
                "doc_path": doc_path,
                "code_path": code_path,
                "ref_id": ref_id,
                "status": status,
                "reason": reason,
                "baseline": baseline,
                **({"details": details} if details else {}),
            }
        )

    conn.commit()

    # --- Phase 2: Source coverage checks ---
    source_gaps, source_reads = _source_coverage(conn, project_root)
    # The files the index has read: an untracked file outside them is one a
    # reindex pairs, so its remedy names the reindex first (BDL-UX #348).
    read_by_index = {
        str(row[0]) for row in conn.execute("SELECT path FROM file_index WHERE kind = 'code'")
    }

    # Build a lookup of ref_ids already in results and their indices.
    ref_id_indices: dict[str, list[int]] = {}
    for i, r in enumerate(results):
        ref_id_indices.setdefault(r["ref_id"], []).append(i)

    # Who owns each untracked file: read once, by the first row that names one.
    ownership: FileOwnership | None = None
    for gap in source_gaps:
        gap_ref_id: str = gap["ref_id"]
        gap_doc_path: str = gap["doc_path"]
        untracked: list[str] = gap["untracked_files"]
        if ownership is None:
            ownership = FileOwnership.read(conn)
        files = _untracked_details(ownership, gap_ref_id, untracked)
        # The details state what the check read under the source as well as the files it
        # found untracked (BDL-UX #375); the remedy names the files alone.
        details = f"{files}; {source_reads[gap_ref_id].sentence()}"
        # The files, and those the index has not read, ride the row for the remedy alone:
        # the JSON pairs name their keys, so the output's shape does not move (#348).
        unread_names = ", ".join(Path(f).name for f in untracked if f not in read_by_index)
        unread: dict[str, str] = {"untracked": files}
        if unread_names:
            unread["unread"] = unread_names

        if gap_ref_id in ref_id_indices:
            # Update existing results: if any are "ok", change to "stale"
            for idx in ref_id_indices[gap_ref_id]:
                # ``unverified`` and ``doc_changed`` are included: a pair nothing
                # could be compared against, or one whose document the index has not
                # recorded, is still found stale by a check that needs no baseline.
                if results[idx]["status"] in _OVERRULED_BY_CONTENT:
                    results[idx]["status"] = "stale"
                    results[idx]["reason"] = REASON_UNTRACKED_FILES
                    results[idx]["details"] = details
                    results[idx].update(unread)
                    # Update DB status
                    conn.execute(
                        "UPDATE sync_state SET status = 'stale' "
                        "WHERE doc_path = ? AND code_path = ?",
                        (results[idx]["doc_path"], results[idx]["code_path"]),
                    )
        else:
            # Add new result for ref_id not yet in sync_state
            results.append(
                {
                    "doc_path": gap_doc_path,
                    "code_path": "",
                    "ref_id": gap_ref_id,
                    "status": "stale",
                    "reason": REASON_UNTRACKED_FILES,
                    "details": details,
                    "baseline": BASELINE_INDEX,
                    **unread,
                }
            )

    # --- Phase 3: Doc coverage checks ---
    doc_gaps = check_doc_coverage(conn, project_root)
    # Rebuild index since source coverage may have added entries.
    ref_id_indices = {}
    for i, r in enumerate(results):
        ref_id_indices.setdefault(r["ref_id"], []).append(i)

    for gap in doc_gaps:
        gap_ref_id = gap["ref_id"]
        gap_doc_path = gap["doc_path"]
        missing: list[str] = gap["missing_modules"]
        details = ", ".join(missing)

        if gap_ref_id in ref_id_indices:
            for idx in ref_id_indices[gap_ref_id]:
                # ``unverified`` and ``doc_changed`` are included: a pair nothing
                # could be compared against, or one whose document the index has not
                # recorded, is still found stale by a check that needs no baseline.
                if results[idx]["status"] in _OVERRULED_BY_CONTENT:
                    results[idx]["status"] = "stale"
                    results[idx]["reason"] = REASON_MISSING_MODULES
                    results[idx]["details"] = details
                    conn.execute(
                        "UPDATE sync_state SET status = 'stale' "
                        "WHERE doc_path = ? AND code_path = ?",
                        (results[idx]["doc_path"], results[idx]["code_path"]),
                    )
        else:
            results.append(
                {
                    "doc_path": gap_doc_path,
                    "code_path": "",
                    "ref_id": gap_ref_id,
                    "status": "stale",
                    "reason": REASON_MISSING_MODULES,
                    "details": details,
                    "baseline": BASELINE_INDEX,
                }
            )

    # --- Phase 4: the DECLARED surface, which deleting a file cannot shrink ---
    # A doc the graph declares and the tree does not hold is a failure, not an
    # absence: without this phase the pair simply stopped existing at the next
    # reindex and every count still read fresh (BDL-UX #174).
    results.extend(
        {
            "doc_path": missing["doc_path"],
            "code_path": "",
            "ref_id": missing["ref_id"],
            "status": STATUS_MISSING,
            "reason": "declared_doc_missing",
            "details": missing["doc_path"],
            "baseline": BASELINE_NONE,
        }
        for missing in find_missing_declared_docs(conn, project_root)
    )

    # --- Phase 5: the document's SHAPE, which no content hash can see --------
    # Read-only and never written to ``sync_state``: ``incomplete`` is a warn
    # about structure, and recording it would make the status column mean two
    # different things (BDL-061 S4b).
    if section_requirements is not None:
        results.extend(
            check_section_shape(conn, project_root, section_requirements)
        )

    conn.commit()
    return SyncRun(results, tuple(source_reads.values()))


def _validate_git_ref(project_root: Path, ref: str) -> bool:
    """Check a git ref resolves, mirroring ``graph.diff._validate_git_ref``.

    Uses ``git rev-parse --verify <ref>``. An all-zero SHA (force-push /
    first-push sentinel) never resolves, so it is rejected here too.
    """
    try:
        result = subprocess.run(  # noqa: S603
            ["git", "rev-parse", "--verify", ref],  # noqa: S607
            cwd=project_root,
            capture_output=True,
            check=False,
        )
    except OSError:
        # As wide as this call can raise: with no text mode, nothing is decoded,
        # so ``OSError`` (git missing, not executable, bad cwd) is the whole set
        # -- ``check=False`` rules out ``CalledProcessError`` and no ``timeout``
        # is passed. A ref that cannot be verified does not resolve; the CLI
        # turns that into "Invalid git ref" at exit 1 rather than a traceback.
        return False
    return result.returncode == 0


def _file_content_at_ref(project_root: Path, rel_path: str, ref: str) -> bytes | None:
    """The bytes a checkout of *ref* writes for *rel_path*, or None if absent at *ref*.

    Non-destructive: reads from the object store through ``git cat-file --filters``, never
    touches the working tree or any beadloom DB.

    The bytes are hashed by the same function as the working-tree side
    (:func:`~beadloom.infrastructure.content_digest.content_digest`), and ``--filters``
    applies the conversions a checkout applies (``core.autocrlf``, ``.gitattributes``
    ``eol``), so the two sides are the same kind of content: the file's bytes as the working
    tree stores them. A checkout that writes CRLF over an LF commit reads no drift, which git
    does not see either, and a line-ending conversion git does see reads as drift
    (BDL-UX #370). Nothing is decoded, so the image's locale codec has no say (BDL-061.40).

    ``None`` means *absent at that ref* and nothing else. An unreachable ``git``
    is deliberately not caught into ``None``: that would report drift in a file
    nobody touched, which is the defect this call site exists to have fixed. The
    CLI validates the ref through :func:`_validate_git_ref` first, so the
    reachable case is answered there.
    """
    result = subprocess.run(  # noqa: S603
        ["git", "cat-file", "--filters", f"{ref}:{rel_path}"],  # noqa: S607
        cwd=project_root,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    return result.stdout


#: The verdicts :func:`check_sync_since` gives. It compares each pair's code and document at the
#: ref with the tree now, so a pair moved or did not; it judges no section, no exemption and no
#: baseline, so the report against a ref counts these two and no other (BDL-UX #419).
SINCE_VERDICTS: frozenset[str] = frozenset({STATUS_STALE, STATUS_OK})


def check_sync_since(
    conn: sqlite3.Connection,
    *,
    project_root: Path,
    since: str,
) -> list[dict[str, Any]]:
    """Report doc-code pairs that drifted **relative to a git ref baseline**.

    Unlike :func:`check_sync` (which compares against the stored ``sync_state``
    baseline), this compares the *current* working tree against the code state
    captured at ``since``. A fresh CI checkout re-baselines ``sync_state`` to
    the just-pushed code, masking per-push drift; the ref baseline is immune to
    that because it reads the parent commit straight from git history.

    A tracked pair is **stale-since-ref** iff:

    * its code file changed between ``since`` and the working tree, **and**
    * its linked doc was *not* correspondingly updated since ``since``.

    If the doc *also* changed since ``since`` the dev already touched it, so the
    pair is reported ``ok`` (we never re-flag a doc the dev just updated).

    Pure and deterministic (no wall-clock); reads git + disk only, mutates
    neither ``sync_state`` nor the working tree. The result list mirrors
    :func:`check_sync`'s shape so the JSON/porcelain renderers are shared.
    """
    sync_rows = conn.execute(
        "SELECT doc_path, code_path, ref_id FROM sync_state"
    ).fetchall()
    docs_dir = resolve_docs_dir(project_root)

    results: list[dict[str, Any]] = []
    for row in sync_rows:
        doc_path = row["doc_path"]
        code_path = row["code_path"]
        ref_id = row["ref_id"]
        if not code_path:
            continue

        code_at_ref = _file_content_at_ref(project_root, code_path, since)
        current_code_hash = _file_hash(project_root / code_path)
        ref_code_hash = content_digest(code_at_ref) if code_at_ref is not None else None
        code_drifted = ref_code_hash != current_code_hash

        doc_rel = str(Path(docs_dir) / doc_path)
        doc_at_ref = _file_content_at_ref(project_root, doc_rel, since)
        current_doc_hash = _file_hash(project_root / docs_dir / doc_path)
        ref_doc_hash = content_digest(doc_at_ref) if doc_at_ref is not None else None
        doc_changed = ref_doc_hash != current_doc_hash

        stale = code_drifted and not doc_changed
        results.append(
            {
                "doc_path": doc_path,
                "code_path": code_path,
                "ref_id": ref_id,
                "status": STATUS_STALE if stale else STATUS_OK,
                "reason": REASON_HASH_CHANGED if stale else "ok",
            }
        )

    return results


def mark_synced(
    conn: sqlite3.Connection,
    doc_path: str,
    code_path: str,
    project_root: Path,
) -> None:
    """Recompute hashes for a doc-code pair and mark as synced.

    Also updates ``symbols_hash`` to the current value so that future
    :func:`check_sync` calls use this as the new baseline for symbol drift
    detection, and records the baseline as ATTESTED: somebody looked and said
    the doc is current, which is the one thing a rebuilt index cannot fabricate
    (BDL-UX #175).
    """
    doc_hash = _file_hash(project_root / resolve_docs_dir(project_root) / doc_path)
    code_hash = _file_hash(project_root / code_path)

    # Look up ref_id for this pair to recompute symbols_hash.
    row = conn.execute(
        "SELECT ref_id FROM sync_state WHERE doc_path = ? AND code_path = ?",
        (doc_path, code_path),
    ).fetchone()
    symbols_hash = _compute_symbols_hash(conn, row["ref_id"]) if row else ""
    # The pair's OWN file surface, so a later check can tell "this file moved"
    # from "a sibling moved" (BDL-UX #182). Written by every attestation; a row
    # that carries only the node hash is one this repair has not reached yet.
    file_symbols_hash = (
        _compute_symbols_hash(conn, row["ref_id"], file_path=code_path) if row else ""
    )
    file_symbols = record(file_surface(conn, row["ref_id"], code_path)) if row else ""

    now = datetime.now(tz=timezone.utc).isoformat()
    conn.execute(
        "UPDATE sync_state SET doc_hash_at_sync = ?, code_hash_at_sync = ?, "
        "symbols_hash = ?, file_symbols_hash = ?, file_symbols = ?, synced_at = ?, "
        "status = 'ok', doc_hash_at_last_edit = ?, baseline_source = ? "
        "WHERE doc_path = ? AND code_path = ?",
        (
            doc_hash,
            code_hash,
            symbols_hash,
            file_symbols_hash,
            file_symbols,
            now,
            doc_hash,
            BASELINE_SOURCE_ATTESTED,
            doc_path,
            code_path,
        ),
    )
    conn.commit()


@dataclass(frozen=True)
class Attestation:
    """What one re-baseline CLAIMED, and which pairs it deliberately did not.

    Two populations because the run has grounds for one and not the other, and
    a summary that reported only the first would hide the size of the second —
    which is the whole of BDL-UX #163.
    """

    #: ``(doc_path, code_path)`` pairs recorded as read: ``baseline_source``
    #: becomes ``attested`` and ``synced_at`` moves.
    attested: tuple[tuple[str, str], ...]
    #: Pairs about which nothing was claimed: their baseline stands.
    carried: tuple[tuple[str, str], ...]
    #: The part of :attr:`carried` that was given the node's current ``symbols_hash``
    #: and nothing else, which clears a ``sibling_symbols_changed`` verdict whose mover
    #: has been read. Empty whenever a pair left unclaimed has a symbol move of its own
    #: that nobody read (BDL-UX #372).
    refreshed: tuple[tuple[str, str], ...] = ()


def pairs_of_ref(conn: sqlite3.Connection, ref_id: str) -> list[tuple[str, str]]:
    """Every ``(doc_path, code_path)`` pair the ref owns, in stable order."""
    return [
        (str(row["doc_path"]), str(row["code_path"]))
        for row in conn.execute(
            "SELECT doc_path, code_path FROM sync_state WHERE ref_id = ? "
            "ORDER BY doc_path, code_path",
            (ref_id,),
        )
    ]


def attest_ref(
    conn: sqlite3.Connection,
    ref_id: str,
    project_root: Path,
    *,
    scope: Collection[tuple[str, str]] | None = None,
) -> Attestation:
    """Re-baseline *ref_id*, claiming only the pairs in *scope*.

    **A fact and a claim were one UPDATE, and this splits them.** The node-level
    ``symbols_hash`` is a fact about the index — what the node's symbol surface
    was when this ran — and it is carried forward to the pairs the run does not
    claim, so the ``unverified``/``sibling_symbols_changed`` verdict bead ``.78``
    created clears once the file that caused it has been re-baselined. Leaving
    it behind would leave a verdict that names no mover (its cause is now
    re-baselined) standing on every later run, and a signal that cannot be
    cleared by reading is a signal people clear with ``--all-pairs``.

    **The fact is carried only when it can hide no move nobody read.** The check
    judges symbol drift only where a pair's node hash differs from the node's, so
    carrying it to a pair whose OWN file moved turned that pair ok without anybody
    having read it: one narrowed attestation cleared the document's other pairs
    (BDL-UX #372). See :func:`_carry_the_node_surface`.

    The attestation is a claim about a DOCUMENT somebody read: ``doc_hash_at_sync``,
    ``code_hash_at_sync``, ``file_symbols_hash``, ``file_symbols``, ``synced_at`` and
    ``baseline_source = attested``. It is written only for the pairs in *scope*.
    An un-attested pair keeps whatever baseline it had, which is not cosmetic:
    :func:`check_sync` corroborates an ``index_build`` baseline against git
    instead of trusting it, and a bulk re-attestation used to switch that harder
    check off for documents nobody had opened.

    *scope* ``None`` means every pair — the deliberate whole-ref attestation,
    reached from the CLI by ``sync-update <ref> --yes --all-pairs``.
    """
    pairs = pairs_of_ref(conn, ref_id)
    if not pairs:
        return Attestation(attested=(), carried=())

    claimed = set(pairs) if scope is None else {p for p in pairs if p in set(scope)}
    symbols_hash = _compute_symbols_hash(conn, ref_id)
    now = datetime.now(tz=timezone.utc).isoformat()
    docs_dir = resolve_docs_dir(project_root)

    for doc_path, code_path in pairs:
        if (doc_path, code_path) not in claimed:
            continue
        doc_hash = _file_hash(project_root / docs_dir / doc_path)
        code_hash = _file_hash(project_root / code_path)
        # One node hash for the ref, but each pair gets ITS OWN file hash — the
        # whole point of the distinction is lost if every row stores the same
        # number under a different name.
        file_symbols_hash = _compute_symbols_hash(conn, ref_id, file_path=code_path)
        conn.execute(
            "UPDATE sync_state SET doc_hash_at_sync = ?, code_hash_at_sync = ?, "
            "symbols_hash = ?, file_symbols_hash = ?, file_symbols = ?, synced_at = ?, "
            "status = 'ok', doc_hash_at_last_edit = ?, baseline_source = ? "
            "WHERE doc_path = ? AND code_path = ?",
            (
                doc_hash,
                code_hash,
                symbols_hash,
                file_symbols_hash,
                record(file_surface(conn, ref_id, code_path)),
                now,
                doc_hash,
                BASELINE_SOURCE_ATTESTED,
                doc_path,
                code_path,
            ),
        )

    carried = tuple(p for p in pairs if p not in claimed)
    refreshed = _carry_the_node_surface(conn, ref_id, carried, symbols_hash)
    conn.commit()
    return Attestation(
        attested=tuple(p for p in pairs if p in claimed),
        carried=carried,
        refreshed=refreshed,
    )


def _carry_the_node_surface(
    conn: sqlite3.Connection,
    ref_id: str,
    unclaimed: tuple[tuple[str, str], ...],
    symbols_hash: str,
) -> tuple[tuple[str, str], ...]:
    """Give the *unclaimed* pairs the node's current *symbols_hash*, or none of them.

    Only a pair whose stored node hash is behind the node's can be moved by the carry.
    If any such pair has a symbol move of its own — its recorded file surface differs
    from the tree's, or no file surface was recorded to tell — the move is one nobody
    read, and the carry is withheld from every pair: that pair keeps reading
    ``symbols_changed``, and its siblings keep naming it in ``sibling_symbols_changed``
    until somebody attests it. Returns the pairs the carry moved.
    """
    behind = [
        (row, (str(row["doc_path"]), str(row["code_path"])))
        for row in conn.execute(
            "SELECT doc_path, code_path, symbols_hash, file_symbols_hash, file_symbols "
            "FROM sync_state WHERE ref_id = ?",
            (ref_id,),
        )
        if (str(row["doc_path"]), str(row["code_path"])) in set(unclaimed)
        and str(row["symbols_hash"] or "") != symbols_hash
    ]
    for row, (_, code_path) in behind:
        moved_here, _ = _own_file_move(
            conn,
            ref_id,
            code_path,
            str(row["file_symbols_hash"] or ""),
            str(row["file_symbols"] or ""),
        )
        if moved_here is None or moved_here:
            return ()
    conn.executemany(
        "UPDATE sync_state SET symbols_hash = ? WHERE doc_path = ? AND code_path = ?",
        [(symbols_hash, doc_path, code_path) for _, (doc_path, code_path) in behind],
    )
    return tuple(sorted(pair for _, pair in behind))


def mark_synced_by_ref(
    conn: sqlite3.Connection,
    ref_id: str,
    project_root: Path,
) -> int:
    """Mark all doc-code pairs for *ref_id* as synced; return the rows updated.

    The whole-ref attestation, kept as its own name because that is what every
    caller outside the ``sync-update`` command means. Scoped attestation is
    :func:`attest_ref`.
    """
    return len(attest_ref(conn, ref_id, project_root, scope=None).attested)


# ---------------------------------------------------------------------------
# BDL-057 Layer 2 — reference doc surface-drift (advisory / warning)
#
# Reference / overview docs opt in with an in-doc annotation
# ``<!-- beadloom:watches=cli,graph,flow.yml -->``. Their coarse aggregate hash
# is baselined on reindex (:func:`build_reference_state`), re-checked on
# sync-check (:func:`check_reference_drift`, severity *warning*), and re-baselined
# on sync-update (:func:`mark_reference_synced`). This lives in the separate
# ``reference_state`` table and never touches the symbol-pair ``sync_state``
# logic or its reason-masking / fixpoint invariant.
# ---------------------------------------------------------------------------


def _resolve_reference_docs_dir(project_root: Path) -> Path:
    """The docs directory as an absolute path, from the one reader of the key.

    It mirrored the application-layer resolver here once, and a mirror is two
    readers of one fact: `beadloom-mr2l.75` collapsed them into
    :func:`beadloom.infrastructure.doc_roots.resolve_docs_dir`.
    """
    return project_root / resolve_docs_dir(project_root)


def _discover_reference_docs(project_root: Path) -> list[tuple[str, list[str]]]:
    """Find markdown docs declaring a ``watches:`` annotation.

    Scans the top-level ``*.md`` files (e.g. ``README.md``, ``README.ru.md``)
    and every ``*.md`` under the docs directory. Returns a sorted list of
    ``(project-root-relative doc_path, watched surfaces)`` for docs whose
    annotation names at least one known surface.
    """
    from beadloom.doc_sync.surface import parse_watches

    candidates: list[Path] = sorted(project_root.glob("*.md"))
    docs_dir = _resolve_reference_docs_dir(project_root)
    if docs_dir.is_dir():
        candidates += sorted(docs_dir.rglob("*.md"))

    found: list[tuple[str, list[str]]] = []
    for path in candidates:
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        watches = parse_watches(text)
        if watches:
            rel = path.relative_to(project_root).as_posix()
            found.append((rel, watches))
    return found


def build_reference_state(conn: sqlite3.Connection, project_root: Path) -> int:
    """Baseline the aggregate hash of every ``watches``-annotated reference doc.

    Discovers reference docs and records a ``reference_state`` row for each.

    The stored ``aggregate_hash`` baseline is **preserved across reindex** for
    docs already tracked with the *same* ``watches`` set — otherwise a routine
    reindex after a surface change would silently re-baseline and never warn (the
    same fixpoint concern as the symbol-pair ``sync_state``). A fresh baseline at
    the current hash is computed only for newly-discovered docs, or when the
    declared ``watches`` set itself changed (the old baseline no longer applies).
    Docs whose annotation was removed are dropped. Idempotent. Returns the number
    of reference docs recorded.
    """
    from beadloom.doc_sync.surface import aggregate_hash

    discovered = _discover_reference_docs(project_root)
    keep = {doc_path for doc_path, _ in discovered}

    prior: dict[str, tuple[str, str]] = {
        row["doc_path"]: (row["watches"], row["aggregate_hash"])
        for row in conn.execute(
            "SELECT doc_path, watches, aggregate_hash FROM reference_state"
        ).fetchall()
    }

    # Forget docs that no longer declare a watches annotation.
    for doc_path in prior:
        if doc_path not in keep:
            conn.execute(
                "DELETE FROM reference_state WHERE doc_path = ?", (doc_path,)
            )

    for doc_path, watches in discovered:
        watches_csv = ",".join(watches)
        prior_entry = prior.get(doc_path)
        if prior_entry is not None and prior_entry[0] == watches_csv:
            # Already tracked with the same surfaces — keep the existing baseline
            # so a later sync-check still sees drift accrued since it was set.
            continue
        agg = aggregate_hash(watches, conn, project_root)
        conn.execute(
            "INSERT INTO reference_state (doc_path, watches, aggregate_hash, status) "
            "VALUES (?, ?, ?, 'ok') "
            "ON CONFLICT(doc_path) DO UPDATE SET "
            "watches = excluded.watches, aggregate_hash = excluded.aggregate_hash, "
            "status = 'ok'",
            (doc_path, watches_csv, agg),
        )
    conn.commit()
    return len(discovered)


#: The verdict of a reference document whose watched surface moved after its baseline
#: (BDL-057 Layer 2): a warning, never an exit code.
STATUS_SURFACE_DRIFT = "surface_drift"

#: Every verdict a reference row can carry, worst first: the order the ``--report`` counts them
#: in beside :data:`VERDICTS_WORST_FIRST`, which orders the pair rows (BDL-UX #425).
REFERENCE_VERDICTS_WORST_FIRST: tuple[str, ...] = (STATUS_SURFACE_DRIFT, STATUS_OK)


def check_reference_drift(
    conn: sqlite3.Connection,
    project_root: Path,
) -> list[dict[str, Any]]:
    """Recompute each reference doc's aggregate hash and report drift (warning).

    For every ``reference_state`` row, compares the stored baseline against the
    current aggregate hash of its watched surfaces. A mismatch yields
    ``status='surface_drift'`` with ``reason='surface_drift'`` and
    ``severity='warning'`` (never a hard failure); a match yields ``'ok'``. The
    new status is persisted. Returns one result dict per reference doc.

    Each row also names the node whose document it is, when the graph declares it for one:
    ``declared_by`` is that ref and ``pair_doc_path`` the document as the ref's pair rows spell
    it, both ``None`` for a document no node declares. A node's own document that carries a
    ``watches`` line is a reference document too, and what a narrowed ``sync-check`` says of
    that ref's documentation depends on it (BDL-UX #445).
    """
    from beadloom.doc_sync.surface import aggregate_hash

    rows = conn.execute(
        "SELECT doc_path, watches, aggregate_hash FROM reference_state ORDER BY doc_path"
    ).fetchall()
    if not rows:
        return []
    declared = _declarations_by_path(conn)

    results: list[dict[str, Any]] = []
    for row in rows:
        doc_path = row["doc_path"]
        watches = [s for s in row["watches"].split(",") if s]
        baseline = row["aggregate_hash"]

        current = aggregate_hash(watches, conn, project_root)
        drifted = current != baseline
        status = STATUS_SURFACE_DRIFT if drifted else STATUS_OK

        conn.execute(
            "UPDATE reference_state SET status = ? WHERE doc_path = ?",
            (status, doc_path),
        )
        declared_by, pair_doc_path = declared.get(doc_path, (None, None))
        results.append(
            {
                "doc_path": doc_path,
                "watches": row["watches"],
                "status": status,
                "reason": "surface_drift" if drifted else "ok",
                "severity": "warning",
                "declared_by": declared_by,
                "pair_doc_path": pair_doc_path,
            }
        )

    conn.commit()
    return results


def _declarations_by_path(conn: sqlite3.Connection) -> dict[str, tuple[str, str]]:
    """Each declared document's ref and docs-relative path, keyed by its project-relative path.

    The key is the spelling a reference row carries: both are the document under the docs
    directory, relative to the project root. The cache is written on reindex from the graph's
    ``docs:`` lists, so this is the graph's declaration, not a guess from a file's location.
    """
    return {
        str(row["declared_path"]): (str(row["ref_id"]), str(row["doc_path"]))
        for row in conn.execute("SELECT declared_path, doc_path, ref_id FROM declared_docs")
    }


def describe_reference_doc(
    conn: sqlite3.Connection,
    doc_path: str | None,
    project_root: Path,
) -> dict[str, Any] | None:
    """Read-only report on one reference doc: its watches and its drift status.

    The counterpart :func:`mark_reference_synced` needs so that ``sync-update
    <doc> --check`` can answer without writing. ``--check`` used to reach the
    re-baselining branch before its own guard, so the flag whose contract is
    "tell me, do not change anything" cleared the drift it was asked to describe
    and the next ``sync-check`` read clean for a reason nobody recorded
    (BDL-UX #189, the same defect as #147).

    Returns ``None`` when *doc_path* is not a tracked reference doc — the caller
    distinguishes "not this kind of thing" from "this thing, and here it is".
    Nothing here executes an ``UPDATE``, and the connection is not committed.
    """
    from beadloom.doc_sync.surface import aggregate_hash

    row = conn.execute(
        "SELECT doc_path, watches, aggregate_hash FROM reference_state "
        "WHERE doc_path = ?",
        (doc_path,),
    ).fetchone()
    if row is None:
        return None
    watches = [s for s in row["watches"].split(",") if s]
    current = aggregate_hash(watches, conn, project_root)
    drifted = current != row["aggregate_hash"]
    return {
        "doc_path": row["doc_path"],
        "watches": watches,
        "status": STATUS_SURFACE_DRIFT if drifted else STATUS_OK,
        "baseline_hash": row["aggregate_hash"],
        "current_hash": current,
    }


def mark_reference_synced(
    conn: sqlite3.Connection,
    doc_path: str | None,
    project_root: Path,
    *,
    all_docs: bool = False,
) -> int:
    """Re-baseline a reference doc's aggregate hash, clearing surface drift.

    Recomputes the current aggregate hash for *doc_path* (or every reference doc
    when *all_docs* is set) and stores it with ``status='ok'``. Returns the
    number of rows re-baselined (0 when the doc is not a tracked reference doc).
    """
    from beadloom.doc_sync.surface import aggregate_hash

    if all_docs:
        rows = conn.execute("SELECT doc_path, watches FROM reference_state").fetchall()
    else:
        rows = conn.execute(
            "SELECT doc_path, watches FROM reference_state WHERE doc_path = ?",
            (doc_path,),
        ).fetchall()

    count = 0
    for row in rows:
        watches = [s for s in row["watches"].split(",") if s]
        agg = aggregate_hash(watches, conn, project_root)
        conn.execute(
            "UPDATE reference_state SET aggregate_hash = ?, status = 'ok' "
            "WHERE doc_path = ?",
            (agg, row["doc_path"]),
        )
        count += 1

    conn.commit()
    return count


# File-level beadloom annotation in a source comment, e.g.
#   # beadloom:domain=core   or   # beadloom:feature=docs-audit
# Captures the ref_id value regardless of the key (domain/feature/...).
_FILE_ANNOTATION_RE = re.compile(
    r"beadloom:(?:domain|feature|service|entity)=([\w.\-]+)"
)

# Doc-side binding marker, e.g. <!-- beadloom:track=src/app/constants.py -->
_TRACK_MARKER_RE = re.compile(r"beadloom:track=([^\s>]+)")


def _file_annotation_ref_ids(path: Path) -> set[str]:
    """Return ref_ids declared by file-level beadloom annotations in *path*.

    Scans the head of the file for ``# beadloom:domain=X`` /
    ``# beadloom:feature=X`` style comments.  These declare node ownership
    even when the file contains no extractable top-level symbol (e.g. a pure
    constants module), so the file is still considered *tracked* (#89).
    """
    if not path.is_file():
        return set()
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return set()
    return set(_FILE_ANNOTATION_RE.findall(content))


def _tracked_paths_from_doc(doc_file: Path, project_root: Path) -> set[str]:
    """Return code paths bound to a doc via ``beadloom:track`` markers (#90).

    Parses ``<!-- beadloom:track=<path> -->`` comments in *doc_file* and
    normalizes each path relative to *project_root* so it can be compared
    against the on-disk file set.
    """
    if not doc_file.is_file():
        return set()
    try:
        content = doc_file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return set()

    tracked: set[str] = set()
    for raw in _TRACK_MARKER_RE.findall(content):
        candidate = Path(raw)
        if candidate.is_absolute():
            try:
                tracked.add(candidate.relative_to(project_root).as_posix())
            except ValueError:
                continue
        else:
            tracked.add(candidate.as_posix())
    return tracked


def _doc_paths_by_ref_id(conn: sqlite3.Connection) -> dict[str, str]:
    """Prefetch one ``doc_path`` per ref_id, sync_state taking precedence.

    Replaces the per-node ``sync_state``-then-``docs`` lookup with two
    set-based scans. Mirrors the old ``LIMIT 1`` behavior: a ref_id present in
    ``sync_state`` resolves to its sync_state ``doc_path``; otherwise it falls
    back to the ``docs`` table. Within each source, the *first* row by rowid
    wins — the same row SQLite returned for the old unordered ``LIMIT 1``.
    """
    doc_paths: dict[str, str] = {}
    # docs first, so sync_state can overwrite (sync_state has precedence).
    for row in conn.execute(
        "SELECT ref_id, path AS doc_path FROM docs "
        "WHERE ref_id IS NOT NULL ORDER BY id DESC"
    ):
        doc_paths[row["ref_id"]] = row["doc_path"]
    for row in conn.execute(
        "SELECT ref_id, doc_path FROM sync_state ORDER BY id DESC"
    ):
        doc_paths[row["ref_id"]] = row["doc_path"]
    return doc_paths


def _sync_paths_by_ref_id(conn: sqlite3.Connection) -> dict[str, set[str]]:
    """Prefetch tracked ``code_path`` sets from ``sync_state`` per ref_id."""
    sync_paths: dict[str, set[str]] = {}
    for row in conn.execute("SELECT ref_id, code_path FROM sync_state"):
        sync_paths.setdefault(row["ref_id"], set()).add(row["code_path"])
    return sync_paths


def _symbol_paths_by_ref_id(conn: sqlite3.Connection) -> dict[str, set[str]]:
    """Prefetch ``code_symbols`` file_paths grouped by their annotated ref_id.

    Uses ``json_each`` to fan out the ``annotations`` JSON object and match on
    its keys/values — an indexable, parse-driven lookup that is byte-identical
    to the old per-ref_id ``annotations LIKE '%"ref_id"%'`` substring scan
    (the quoted form only ever matched a JSON key or value), but runs as a
    single set-based query instead of one ``LIKE`` per ref_id.
    """
    symbol_paths: dict[str, set[str]] = {}
    for row in conn.execute(
        "SELECT cs.file_path AS file_path, je.value AS ref_value, je.key AS ref_key "
        "FROM code_symbols cs, json_each(cs.annotations) je"
    ):
        for rid in (row["ref_value"], row["ref_key"]):
            if rid is not None:
                symbol_paths.setdefault(rid, set()).add(row["file_path"])
    return symbol_paths


def check_source_coverage(
    conn: sqlite3.Connection,
    project_root: Path,
    *,
    reads: Sequence[SourceRead] | None = None,
) -> list[dict[str, Any]]:
    """Check if all source files in a node's directory are tracked in sync_state.

    For each node with a ``source`` field ending in ``/`` (a directory) and a
    document, compares its files against code_paths tracked in sync_state for
    that ref_id. Its files are every file the index would read under the
    directory, in every extension the index reads and at any depth
    (:mod:`beadloom.doc_sync.source_reach`), so a file added since the last
    reindex is judged as the reindex will judge it. Before BDL-UX #375 only the
    ``*.py`` directly in the directory was read from the disk, and a ``.ts`` file
    or a module a folder deeper waited for a reindex to be seen.

    *reads* are the reads a run already took (:attr:`SyncRun.reads`), which the
    check judges instead of walking the scan paths again; ``None`` walks them.

    Returns list of dicts with ``ref_id``, ``doc_path``, ``untracked_files``
    for nodes that have gaps.
    """
    return _source_coverage(conn, project_root, reads)[0]


def _source_coverage(
    conn: sqlite3.Connection,
    project_root: Path,
    reads: Sequence[SourceRead] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, SourceRead]]:
    """The gaps of :func:`check_source_coverage`, and what was read for each node judged.

    Returns the gaps, dicts with ``ref_id``, ``doc_path`` and ``untracked_files``,
    and each judged node's :class:`SourceRead` by ``ref_id``, whose sentence the
    rows' details end with.
    """
    docs_dir = resolve_docs_dir(project_root)
    if reads is None:
        reads = read_sources(conn, project_root, _doc_paths_by_ref_id(conn))
    reads_by_ref = {read.ref_id: read for read in reads}
    if not reads:
        return [], reads_by_ref

    # Set-based prefetch of all per-node lookups (#123): replaces the former
    # ~5N per-node queries (doc lookup, sync_state, edges, child sync_state,
    # per-ref_id symbol LIKE) with a small fixed number of scans.
    ownership = FileOwnership.read(conn)
    children_by_parent = ownership.parts
    sync_paths_by_ref = _sync_paths_by_ref_id(conn)
    symbol_paths_by_ref = _symbol_paths_by_ref_id(conn)
    tests = read_recorded_tests(conn)

    results: list[dict[str, Any]] = []

    for read in reads:
        ref_id = read.ref_id
        doc_path = read.doc_path

        # The node's files, excluding boilerplate, the tests, which pair with no
        # document wherever they lie (BDL-UX #349, #366), and every file a node
        # outside it owns, by an annotation's claim (BDL-UX #342) or by a more
        # specific source such as a file that is the source of its own node
        # (BDL-UX #347), which pairs with that node's document instead.
        disk_files = {
            f
            for f in read.files
            if Path(f).name not in _COVERAGE_EXCLUDE
            and f not in tests
            and ownership.owned_within(ref_id, f)
        }

        if not disk_files:
            continue

        # Collect tracked code_paths from sync_state for this ref_id and its
        # part_of children.
        child_ref_ids = children_by_parent.get(ref_id, ())
        all_ref_ids = [ref_id, *child_ref_ids]

        tracked: set[str] = set()
        for rid in all_ref_ids:
            tracked |= sync_paths_by_ref.get(rid, set())
            # Also include files from code_symbols annotated with this ref_id
            # OR any child ref_id.
            tracked |= symbol_paths_by_ref.get(rid, set())

        # (#90) Honor explicit `beadloom:track=path` markers in the doc.
        owned_ref_ids = set(all_ref_ids)
        tracked |= _tracked_paths_from_doc(
            project_root / docs_dir / doc_path, project_root
        )

        # (#89) Honor file-level `# beadloom:domain/feature=` annotations.
        #     Symbol-less files (e.g. pure constants modules) produce no
        #     code_symbols rows, so the annotation is the only ownership
        #     signal — count the file as tracked when it declares this node.
        for disk_file in disk_files:
            if disk_file in tracked:
                continue
            if _file_annotation_ref_ids(project_root / disk_file) & owned_ref_ids:
                tracked.add(disk_file)

        untracked = sorted(disk_files - tracked)
        if untracked:
            results.append(
                {
                    "ref_id": ref_id,
                    "doc_path": doc_path,
                    "untracked_files": untracked,
                }
            )

    return results, reads_by_ref


def check_doc_coverage(
    conn: sqlite3.Connection,
    project_root: Path,
) -> list[dict[str, Any]]:
    """Check if documentation mentions module names from the node's source directory.

    For each node with a directory-based ``source``, lists Python file stems
    (without .py) and checks if the linked doc content contains each name.

    Returns list of dicts with ``ref_id``, ``doc_path``, ``missing_modules``
    for nodes where the doc is missing module mentions.
    """
    docs_dir = resolve_docs_dir(project_root)
    # 1. Query nodes with directory-based source (ending in /)
    node_rows = conn.execute(
        "SELECT ref_id, source FROM nodes WHERE source IS NOT NULL AND source LIKE '%/'"
    ).fetchall()

    if not node_rows:
        return []

    ownership = FileOwnership.read(conn)
    tests = read_recorded_tests(conn)
    results: list[dict[str, Any]] = []

    for node in node_rows:
        ref_id: str = node["ref_id"]
        source: str = node["source"]

        # 2. Resolve source dir on disk
        source_dir = project_root / source
        if not source_dir.is_dir():
            continue

        # 3. Get the doc path from docs table for this ref_id
        doc_row = conn.execute(
            "SELECT path FROM docs WHERE ref_id = ? LIMIT 1",
            (ref_id,),
        ).fetchone()

        if doc_row is None:
            continue

        doc_path: str = doc_row["path"]

        # 4. Read the doc file content from disk
        doc_file = project_root / docs_dir / doc_path
        if not doc_file.is_file():
            continue

        doc_content = doc_file.read_text(encoding="utf-8")

        # 5. List *.py files on disk (non-recursive), excluding boilerplate,
        #    a test, which is no module of the node (BDL-UX #366), and a module
        #    a node outside this one owns, which that node's document names
        #    instead (BDL-UX #347).
        missing_modules: list[str] = []
        for py_file in sorted(source_dir.glob("*.py")):
            module_path = py_file.relative_to(project_root).as_posix()
            if py_file.name in _COVERAGE_EXCLUDE or module_path in tests:
                continue
            if not ownership.owned_within(ref_id, module_path):
                continue

            # 6. Get stem and check if it appears as a word in doc content
            stem = py_file.stem
            pattern = re.compile(rf"\b{re.escape(stem)}\b", re.IGNORECASE)
            if not pattern.search(doc_content):
                missing_modules.append(stem)

        # 7-8. If any missing, add to results
        if missing_modules:
            results.append(
                {
                    "ref_id": ref_id,
                    "doc_path": doc_path,
                    "missing_modules": missing_modules,
                }
            )

    return results
