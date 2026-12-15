# beadloom:domain=application
# beadloom:component=ref-attestation
"""Attest one ref by the #395 rule: the one reader, the pairs it claims, the words it closes in.

BDL-UX #395 gave ``sync-update`` its rule (the owner's ruling of 2026-10-24): every mode reads
the ref's pairs through ``sync-check``'s run with the section requirements, attests only what
an attestation can bring current — a ``stale`` or an ``unverified`` pair — and names every
other row with what clears it and leaves it, writing no ``sync_state`` row for it. BDL-UX #403
found the MCP ``mark_synced`` tool outside that rule: it attested every pair of the ref through
``mark_synced_by_ref``, raised ``sqlite3.IntegrityError`` over a pair whose code file is gone,
and recorded exempt and doc_changed pairs as current.

The rule is one reader and one attesting function for every surface, and the two surfaces are
peer services, which the layer rule forbids to import each other. So the reader, the claim and
the sentences that report them live here, and ``sync-update`` and the MCP tool both call them:

- :func:`read_pairs` is the reader;
- :func:`attest_ref_rows` decides which of the ref's pairs a run claims and attests exactly
  those through :func:`~beadloom.doc_sync.engine.attest_ref`;
- :func:`why_named` is the sentence a row left is named with, and :func:`closing_line` is the
  line a run closes with, over :func:`population_line`, ``sync-check``'s count by verdict;
  :class:`CheckPopulation` names the rows such a line counts (BDL-UX #412).

Printing stays with each surface: the CLI echoes, the tool returns JSON.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from beadloom.application.doc_shape import section_requirements
from beadloom.doc_sync.doc_shape import REASON_MISSING_SECTIONS, REASON_SECTION_NOT_IN_USE
from beadloom.doc_sync.engine import (
    REASON_SIBLING_SYMBOLS_CHANGED,
    STATUS_DOC_CHANGED,
    STATUS_EXEMPT,
    STATUS_MISSING,
    STATUS_STALE,
    STATUS_UNVERIFIED,
    attest_ref,
    content_remedy,
    run_sync_check,
)

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Collection, Mapping, Sequence
    from pathlib import Path

    from beadloom.doc_sync.engine import Attestation
    from beadloom.doc_sync.source_reach import UntrackedReach
    from beadloom.doc_sync.sync_rows import SyncRun

#: A ``(doc_path, code_path)`` pair.
Pair = tuple[str, str]

#: The verdicts an attestation can bring current (BDL-UX #395, the owner's rule of 2026-10-24):
#: ``stale``, whose document the person read against the moved code, and ``unverified``, whose
#: baseline the person records. Every other row is named, with what clears it, and left: an
#: attestation writes hashes, and no hash brings back a gone file, adds a section, lifts an
#: exemption or records a document edit the reindex records.
ATTESTABLE = frozenset({STATUS_STALE, STATUS_UNVERIFIED})

#: What clears a ``missing`` row, by reason. The pairs come from the files the index read, so a
#: reindex retires the pair of a code file the tree no longer holds; the graph declares the
#: documents, so a gone document is retired there.
MISSING_REMEDY = {
    "code_missing": (
        "{code_path} is gone, so there is no code to attest against: restore it, or run "
        "`beadloom reindex`, which retires the pair of a code file the tree no longer holds"
    ),
    "doc_missing": (
        "{doc_path} is gone, so there is no document to attest: restore it, or remove it "
        "from the node's `docs:` in the graph and run `beadloom reindex`"
    ),
    "declared_doc_missing": (
        "{doc_path} is declared in the graph and is not on disk: restore it, or remove it "
        "from the node's `docs:`"
    ),
}

#: The verdicts the closing line counts, in the order ``sync-check --json``'s summary names
#: them.
POPULATION_STATUSES = (
    "ok",
    "stale",
    "missing",
    "unverified",
    "exempt",
    "incomplete",
    STATUS_DOC_CHANGED,
)


def read_pairs(conn: sqlite3.Connection, project_root: Path) -> SyncRun:
    """The one reader every attesting surface reads a ref through: ``sync-check``'s run.

    With the section requirements ``sync-check`` passes, so no surface sees fewer verdicts than
    the check does: the attesting modes passed none, and a document the check reads
    ``incomplete`` had no row in them (BDL-UX #395).
    """
    return run_sync_check(
        conn, project_root=project_root, section_requirements=section_requirements(project_root)
    )


def pair_of(row: dict[str, Any]) -> Pair:
    """The ``(doc_path, code_path)`` pair a row is about."""
    return (str(row["doc_path"]), str(row["code_path"]))


def is_attestable(row: dict[str, Any]) -> bool:
    """Whether *row* is a pair an attestation can bring current.

    A row with no code file is no pair: the coverage phases add such a row for a node the
    index holds no pair of, and there is nothing to record a baseline for.
    """
    return row["status"] in ATTESTABLE and bool(row.get("code_path"))


def claimed_by_default(row: dict[str, Any]) -> bool:
    """Whether a run that names no pair claims the attestable *row*.

    Every one but a sibling's ``unverified``: that pair's own file did not move, its row
    names the file that did, and attesting that file carries the node's surface to it. A
    default run that claimed it would record a reading of a document nobody opened, the
    defect BDL-UX #163 measured at 27 attestations against 1 revision. ``--pair``,
    ``--code`` and ``--all-pairs`` claim it, because they say somebody read it.
    """
    return row.get("reason") != REASON_SIBLING_SYMBOLS_CHANGED


def is_named(row: dict[str, Any]) -> bool:
    """Whether *row* is one a run names and leaves: not ok, and no attestation clears it."""
    return row["status"] != "ok" and not is_attestable(row)


def why_named(row: dict[str, Any]) -> str:
    """What clears a row an attestation cannot bring current, in one sentence."""
    status = row["status"]
    reason = str(row.get("reason", ""))
    if status == STATUS_MISSING and reason in MISSING_REMEDY:
        return MISSING_REMEDY[reason].format(**row)
    if status == STATUS_EXEMPT:
        return "exempt from freshness by declaration, so there is nothing to attest"
    if status == STATUS_DOC_CHANGED:
        return (
            "the document changed after the index was built and its code did not; "
            "`beadloom reindex` records it, not an attestation"
        )
    if reason == REASON_MISSING_SECTIONS:
        return (
            f"add the section(s) {row.get('details', '')} to {row['doc_path']}; an "
            f"attestation records hashes and cannot add a section"
        )
    if reason == REASON_SECTION_NOT_IN_USE:
        return "no document is held to these sections, so there is nothing to attest"
    if status == STATUS_STALE:
        return content_remedy(row)
    return f"an attestation cannot bring a {status} row current"


@dataclass(frozen=True)
class RefAttestation:
    """What one attesting run over one ref read, claimed, wrote and left."""

    #: The ref's rows as the reader read them before the run.
    rows: tuple[dict[str, Any], ...]
    #: The pairs the run claimed: attestable, and in the run's scope.
    scope: frozenset[Pair]
    #: What :func:`~beadloom.doc_sync.engine.attest_ref` recorded for the claim.
    attestation: Attestation
    #: The ref's attestable pairs the run did not claim; their baseline stands.
    unclaimed: frozenset[Pair]

    @property
    def named(self) -> tuple[dict[str, Any], ...]:
        """The rows the run names and leaves, in the reader's order."""
        return tuple(row for row in self.rows if is_named(row))

    @property
    def wrote(self) -> bool:
        """Whether the run wrote to ``sync_state``, so a re-read can differ from the read."""
        return bool(self.attestation.attested or self.attestation.refreshed)


def attest_ref_rows(
    conn: sqlite3.Connection,
    project_root: Path,
    run: SyncRun,
    ref_id: str,
    *,
    named_pairs: Collection[Pair] | None = None,
    all_pairs: bool = False,
) -> RefAttestation:
    """Attest the pairs of *ref_id* a run claims, and only those.

    The pairs claimed are the attestable ones in the scope: the ones *named_pairs* holds
    when the run names pairs (``--pair``, ``--code``), every one under *all_pairs*, or by
    default the ones whose own file stands behind the verdict. Only those are written, so a
    ``missing`` pair writes no row and cannot fail the ``NOT NULL`` the index holds a code
    hash to (BDL-UX #399, ``beadloom-y1ew``; on the MCP tool BDL-UX #403).
    """
    rows = tuple(r for r in run.rows if r["ref_id"] == ref_id)
    attestable = [r for r in rows if is_attestable(r)]
    if named_pairs is not None:
        named = set(named_pairs)
        scope = frozenset(pair_of(r) for r in attestable if pair_of(r) in named)
    else:
        scope = frozenset(pair_of(r) for r in attestable if all_pairs or claimed_by_default(r))
    attestation = attest_ref(conn, ref_id, project_root, scope=scope)
    return RefAttestation(
        rows=rows,
        scope=scope,
        attestation=attestation,
        unclaimed=frozenset(pair_of(r) for r in attestable) - scope,
    )


#: The words the closing line states the untracked check's reach under, over the project's rows.
REACH_CLAUSE = "untracked check read"

#: The same words on a line that counts fewer rows than the project's: one ref's, or the pairs a
#: commit stages. The check reads every source of the project in one run, whichever rows the
#: line counts, so the clause names its population, or a reader takes the project's reach as the
#: ref's (BDL-UX #410 and #412, the wording rule of #181/#187).
PROJECT_REACH_CLAUSE = "untracked check read across the project"

#: The lead of a closing line over the project's rows.
CHECK_LEAD = "Sync check"


@dataclass(frozen=True)
class CheckPopulation:
    """The rows a ``sync-check`` line counts: the project's, one ref's, a commit's, or both.

    BDL-UX #412. ``--ref`` and ``--staged`` narrow the rows the closing line counts and not the
    reach the untracked check read, so a narrowed line names its rows in its lead and the reach
    as the project's, and ``--json`` names them under ``summary.scope``. One object answers the
    lead and the token, so the words and the field cannot name two populations.
    *staged* is a narrowing that happened: a ``--staged`` run git could not answer kept every
    row, and its population is the project's (or the ref's).
    """

    ref_id: str | None = None
    staged: bool = False

    @property
    def narrowed(self) -> bool:
        """True when the rows are fewer than the project's, so the reach is labelled.

        A narrowed run over no row prints its lead over zero rows as well: the bare sentence
        ``No sync pairs found`` is the project's alone (BDL-UX #420).
        """
        return self.ref_id is not None or self.staged

    @property
    def of_clause(self) -> str:
        """What names a narrowed population after a title: ``of <ref>``, or the staged pairs.

        Empty for the project's rows. The lead carries it after ``Sync check``, and the
        ``sync-check --report`` heading after the report's title (BDL-UX #419), so the line and
        the report name one population in one set of words.
        """
        if self.staged:
            of_ref = f" of {self.ref_id}" if self.ref_id is not None else ""
            return f" of the staged pairs{of_ref}"
        if self.ref_id is not None:
            return f" of {self.ref_id}"
        return ""

    @property
    def lead(self) -> str:
        """The lead of the line: ``Sync check``, ``Sync check of <ref>``, or the staged pairs."""
        return f"{CHECK_LEAD}{self.of_clause}"

    @property
    def scope(self) -> str:
        """The ``--json`` token: ``project``, ``ref:<id>``, ``staged`` or ``ref:<id>+staged``."""
        tokens = [f"ref:{self.ref_id}"] if self.ref_id is not None else []
        if self.staged:
            tokens.append("staged")
        return "+".join(tokens) or "project"

    def references_of(
        self, rows: Collection[Mapping[str, Any]], references: Sequence[Mapping[str, Any]]
    ) -> list[Mapping[str, Any]]:
        """The reference rows of *references* this population's words speak of.

        The project's rows speak of every reference document the project holds. Narrowed rows
        speak of one only when it is the document of one of their own pair rows — the ref that
        declares it and the document as its pairs spell it, which ``check_reference_drift``
        names under ``declared_by`` and ``pair_doc_path``. A ref's own declared document that
        watches a surface belongs to that ref and to a commit that stages its pair (BDL-UX
        #445); a document no row of *rows* holds is the project's alone (#442).
        """
        if not self.narrowed:
            return list(references)
        documents = {(r.get("ref_id"), r.get("doc_path")) for r in rows}
        return [
            r
            for r in references
            if r.get("declared_by") is not None
            and (r.get("declared_by"), r.get("pair_doc_path")) in documents
        ]


def population_line(
    results: list[dict[str, Any]],
    reach: UntrackedReach | None,
    *,
    lead: str = CHECK_LEAD,
    narrowed: bool = False,
) -> str:
    """The closing line: every row the check judged, by verdict, zero included.

    BDL-UX #374. The human output listed rows and stated no verdict of its own, so it had
    no line to name its instrument in; this is the ``--json`` summary in words. *reach* is
    what the untracked-file check read (BDL-UX #375), ``None`` where it did not run. *lead*
    names the population: ``sync-update <ref> --check`` counts one ref's rows (BDL-UX #394),
    and :attr:`CheckPopulation.lead` names a narrowed ``sync-check``'s (BDL-UX #412).
    *narrowed* says *results* are fewer than the project's rows — one ref's, or the pairs a
    commit stages — so the reach, which is the project's, is named as the project's
    (BDL-UX #410, #412).
    """
    counts = count_by_verdict(results)
    by_status = ", ".join(f"{count} {status}" for status, count in counts.items())
    line = f"{lead}: {len(results)} row(s): {by_status}"
    if reach is None:
        return line
    clause = PROJECT_REACH_CLAUSE if narrowed else REACH_CLAUSE
    return f"{line}; {clause}: {reach.sentence()}"


def count_by_verdict(results: Collection[dict[str, Any]]) -> dict[str, int]:
    """Every row of *results* counted under its verdict, in :data:`POPULATION_STATUSES` order."""
    counts = Counter(str(r["status"]) for r in results)
    return {status: counts[status] for status in POPULATION_STATUSES}


def closing_line(
    population: str,
    *,
    attested: int,
    named: int,
    unclaimed: int,
    rows: list[dict[str, Any]],
    reach: UntrackedReach | None,
    of_one_ref: bool,
) -> str:
    """The line an attesting run closes with: what it attested, named and left, then every row.

    *rows* are the ones the re-check read after the run, counted as ``sync-check``'s closing
    line counts them, so 'no pair is still stale' cannot stand beside a pair that blocks the
    Gate (BDL-UX #395). *population* names what the run covered: a ref, or ``N ref(s)``.
    *of_one_ref* says *rows* are one ref's, not the project's, and is asked of every caller
    because the reach clause names its population by it (BDL-UX #410).
    """
    lead = (
        f"Sync update of {population}: {attested} pair(s) attested, "
        f"{named} row(s) named and left, {unclaimed} attestable pair(s) "
        f"left unclaimed; after the run"
    )
    return population_line(rows, reach, lead=lead, narrowed=of_one_ref)
