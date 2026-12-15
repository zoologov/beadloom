# beadloom:domain=application
# beadloom:component=gate-ownership
"""Who owns what a gate run found: the bead whose commits changed the finding's files.

**The defect this closes, twice.** BDL-068 S6 added the report because a red that
nobody owns trains its reader to discount the next one: every gate owner of two
waves had to be told by the coordinator, by hand, that the red on the branch was
not theirs. The report it added attributed a finding to every claimed bead whose
``refs:`` declared the node that covers the finding's path — and the first outside
adopter measured what that says (BDL-UX #329): in a wave of two beads each was told
it owned the same nine findings, all of them the first bead's work, and a second
work item's bead was told it owned 36 findings on files it never touched, because
its ``refs:`` named the node that covers the frontend's source whole. A node that
covers a directory says what a bead may touch, never what it touched.

**So ownership is read from the commits (RFC D3).** A finding is owned by a bead
claimed now whose commits on the branch changed a file the finding is about. The
commits are the ones ``HEAD`` holds against the base the scope check compares
against, so a commit already on the trunk is nobody's work in flight.

**A commit is a bead's by its trailer, and by nothing else (RFC D10).** It belongs to
a bead when its message carries the git trailer ``Bead: <bead-id>``, read as git
reads trailers: the message's final paragraph only, the key in any case. Until the
owner's ruling of 2026-10-19 any mention of the id bound the commit, and on
BDL-083's own branch at 996781dd that bound 17 (bead, commit) pairs where 4 were declared: a
landing-lock note ("released from beadloom-7pd6") and a test bead naming what it
measured each made their files another bead's. A commit with no trailer is
nobody's, which is the honest reading of a branch written before the rule.

**A `Bead:` line git reads no trailer from is named, never denied (D10 as clarified on
2026-10-19).** A harness that appends its attribution as a paragraph of its own, after
the documented format, leaves ``Bead: <id>`` one paragraph short of the end, and git
then reads no trailer from it (measured on git 2.49: ``-m subj -m body -m "Bead: bd-1"
-m "Co-Authored-By: X"`` binds nothing). The report used to answer "no commit carries
`Bead: bd-1`" about a commit that visibly carries the line. When a claimed bead has no
bound commit, the commits holding a whole ``Bead: <id>`` line are counted by where the
line stands — outside the final paragraph, or inside a final paragraph git does not
read as a trailer block — so the reader gets the one fix rather than a denial. They
still bind nothing: the binding stays git's reading. That reading needs git 2.22 or
later (``%(trailers:key=...,valueonly)``). The JSON report and the MCP ``owners`` payload
carry the same fact on each ``claims`` entry, as ``unread_bead_lines``: one row per
placement, with the count and the commit hashes (the owner's ruling of 2026-10-19, S1
fix 6), so a machine reader does not get ``commits: 0`` and nothing else where the text
names the misplaced line. The placement is a token, ``outside_final`` or ``unread_final``,
with the text's sentence beside it as ``stated`` (S1 fix 7): a returned value's vocabulary
is public, and the sentence was reworded twice in the slice that introduced it.

**The files a finding is about.** The files its locations name, with a document
named in the documentation root's frame re-rooted onto the project's; a stale or
missing pair locates its code file as well as its document. A finding that locates
no file and names a node is about the files that node owns — by most-specific
ownership, so a node never answers for a nested node's files. The bead's ``refs:``
do not attribute anything: the declaration grammar reads node ids and no file
path, and a node is the directory-sized claim the defect was made of.

**Two verdicts, and the reason is on every one.** ``owned`` names the beads.
``unattributed`` says no claimed bead's commits changed the files the finding is
about, or that the finding is about no file at all — the honest answer, and never
"owned by the neighbour whose node covers the directory". A tracker that cannot
answer, a project with no index and a git that cannot list the branch's commits
are a :attr:`GateOwnership.reason` on the whole report rather than a page of
``unattributed``: telling every gate owner "not yours" when nobody was asked would
be the false green this epic exists to remove.

**A finding that held before the commits is nobody's (BDL-083 S4, BDL-UX #400 and #457;
the owner's rule of 2026-10-25, given again on 2026-10-27).** Twice a bead was named the
owner of a finding it did not introduce: a lint warning that stood on a node whose SPEC the
commit edited, and a missing heading on a README the commit added two lines to. Both held at
the base as well. So the findings on a claimed bead's files are held against the findings the
same steps produce over the commit ``<base>..HEAD`` starts from — the caller supplies that run
as *findings_at*, because the steps are the Gate's and this module is beneath it. A finding
that holds there too, by :func:`finding_key`, is ``present_before``; a bead owns the rest. A
base that cannot be read is named on the report and those findings are ``not_compared``:
calling them owned would be the guess this closes.

It is not a step: it has no status, and the exit code is the one the steps produced.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.doc_sync.git_baseline import changed_paths, commits_since
from beadloom.infrastructure.db import open_db_readonly
from beadloom.infrastructure.doc_roots import resolve_docs_dir
from beadloom.infrastructure.repository import get_owned_code_files

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Callable, Sequence
    from pathlib import Path

    from beadloom.application.guards.contract import ClaimedBead, WorkTracker
    from beadloom.doc_sync.git_baseline import BranchCommit

#: A finding in the gate's shared shape. Spelled here rather than imported from
#: :mod:`beadloom.application.gate`, which imports this module.
Finding = dict[str, object]

#: A claimed bead's commits changed a file the finding is about, and it does not hold at the base.
OWNED = "owned"

#: A claimed bead's commits changed a file the finding is about, and it holds at the base too.
PRESENT_BEFORE = "present_before"

#: A claimed bead's commits changed a file the finding is about, and the base was not read.
NOT_COMPARED = "not_compared"

#: No claimed bead's commits changed a file the finding is about, or it is about none.
UNATTRIBUTED = "unattributed"

#: The git trailer that binds a commit to a bead (RFC D10): ``Bead: <bead-id>``.
BEAD_TRAILER = "Bead"

#: The rule every surface prints beside the owners, so a reader can tell what an
#: attribution is a claim about.
ATTRIBUTION_RULE = f"by the files the commits carrying `{BEAD_TRAILER}: <id>` changed"

#: The clause beside each owner, RFC D3's wording.
OWNED_CLAUSE = "by the files its commits changed"

#: The tracker did not answer, so no claim was read at all.
NO_TRACKER = (
    "the work tracker could not be reached, so no finding of this run was held against a claim"
)

#: There is no index, so no finding could be resolved to the files it is about.
NO_INDEX = (
    "the project has no index, so no finding could be resolved to the files it is "
    "about — run `beadloom reindex`"
)

#: Git could not list the branch's commits; formatted with the base it was asked about.
NO_HISTORY = (
    "git could not list the commits this branch holds against {base}, so no finding "
    "could be held against a bead's commits"
)

#: Why a finding that locates no file and names no node cannot be attributed.
_NO_FILE = "it locates no file and names no node"

#: Why nothing was compared when the caller supplied no run over the base.
NO_BASE_RUN = "nothing ran the gate's steps over the base"

#: The words a finding that holds at the base is named by, on every line that counts one.
PRESENT_BEFORE_WORDS = "present before this commit"

#: The clause beside a bead whose findings were not held against the base.
_NOT_COMPARED_CLAUSE = "not compared against the base"

#: What the comparison matches a finding by, stated where the comparison is.
_MATCHED_BY = "by its kind, rule, severity, node, files and message"

#: A run of digits in a finding's message, read as one number when two findings are matched.
_NUMBER = re.compile(r"\d+")

#: The ``placement`` token of a ``Bead:`` line outside the message's final paragraph.
PLACEMENT_OUTSIDE_FINAL = "outside_final"

#: The ``placement`` token of a ``Bead:`` line in a final paragraph git reads no trailer from.
PLACEMENT_UNREAD_FINAL = "unread_final"

#: A ``Bead:`` line that stands outside the message's final paragraph.
_OUTSIDE_FINAL = "outside the message's final paragraph"

#: A ``Bead:`` line inside a final paragraph that git does not read as a trailer block.
_UNREAD_FINAL = "in a final paragraph git does not read as a trailer block"

#: Each placement token, and the words the text surface states it in.
_STATED = {PLACEMENT_OUTSIDE_FINAL: _OUTSIDE_FINAL, PLACEMENT_UNREAD_FINAL: _UNREAD_FINAL}

#: One or more blank lines: what separates two paragraphs of a commit message for git.
_PARAGRAPH_BREAK = re.compile(r"\n(?:[ \t]*\n)+")

#: How many beads a line spells out before it counts the rest.
_NAMED_LIMIT = 5


@dataclass(frozen=True)
class FindingOwner:
    """One finding, the beads whose commits changed its files, and why."""

    rule: str
    verdict: str
    node: str | None = None
    beads: tuple[str, ...] = ()
    where: str = ""
    """The file that decided the verdict, or why no file could."""

    files: tuple[str, ...] = ()
    """The project-relative files the finding was held against; empty when it is about none."""

    uncommitted: bool = False
    """Unattributed, and the working tree changes a file it is about that no commit holds."""


@dataclass(frozen=True)
class BeadCommits:
    """A claimed bead, how many commits on the branch carry it, and the paths they changed."""

    bead_id: str
    commits: int
    paths: frozenset[str]
    outside_final: tuple[str, ...] = ()
    """Hashes of unbound commits holding a ``Bead: <id>`` line outside the final paragraph."""

    unread_final: tuple[str, ...] = ()
    """Hashes of unbound commits holding it in a final paragraph git does not read as trailers.

    Both are in the branch's commit order, newest first.
    """

    def unread_lines(self) -> tuple[tuple[str, tuple[str, ...]], ...]:
        """Each placement where a ``Bead: <id>`` line was read as no trailer, with its commits.

        By its token; a placement no commit has is left out.
        """
        placed = (
            (PLACEMENT_OUTSIDE_FINAL, self.outside_final),
            (PLACEMENT_UNREAD_FINAL, self.unread_final),
        )
        return tuple((where, hashes) for where, hashes in placed if hashes)


@dataclass(frozen=True)
class BaseFindings:
    """The findings the gate's steps produce over the commit a branch's work starts from.

    Supplied by the caller that owns the steps (:mod:`beadloom.application.gate_base_run`),
    and defined here because this module is the one that reads it.
    """

    revision: str | None = None
    """The commit the steps ran over, short; ``None`` when none could be named."""

    findings: tuple[Finding, ...] = ()
    """The findings there, in the project's frame; empty whenever ``reason`` is set."""

    reason: str | None = None
    """Why the base could not be read; ``None`` when ``findings`` is what it holds."""


@dataclass(frozen=True)
class BaseComparison:
    """The commit the findings on claimed beads' files were held against, or why none."""

    revision: str | None = None
    reason: str | None = None
    """Why nothing was compared; ``None`` when the findings were held against ``revision``."""

    @property
    def compared(self) -> bool:
        """True when the findings were held against the base."""
        return self.reason is None


@dataclass(frozen=True)
class GateOwnership:
    """What a gate run found, held against the commits of the beads claimed while it ran."""

    owners: tuple[FindingOwner, ...] = ()
    """One entry per finding, in the run's finding order."""

    claimed: tuple[str, ...] = ()
    """The bead ids the tracker reported claimed, in sorted order."""

    claims: tuple[BeadCommits, ...] = ()
    """Each claimed bead's commits on the branch, in sorted bead order."""

    base: str | None = None
    """The ref the branch's commits were listed against."""

    reason: str | None = None
    """Present exactly when nothing was attributed, and never with owners."""

    comparison: BaseComparison | None = None
    """What the findings on claimed beads' files were held against.

    ``None`` when no finding was on such a file, so nothing needed comparing.
    """

    @property
    def owned(self) -> tuple[FindingOwner, ...]:
        """Findings a claimed bead's commits explain."""
        return tuple(o for o in self.owners if o.verdict == OWNED)

    @property
    def unattributed(self) -> tuple[FindingOwner, ...]:
        """Findings no claimed bead's commits explain."""
        return tuple(o for o in self.owners if o.verdict == UNATTRIBUTED)

    @property
    def none_owned(self) -> bool:
        """True when findings were attributed and not one of them is owned.

        False when there was nothing to attribute, nobody was asked, or a finding on a
        claimed bead's files was not held against the base, because none of those is the
        sentence "none of this red is a running bead's".
        """
        compared = all(o.verdict != NOT_COMPARED for o in self.owners)
        return bool(self.owners) and not self.owned and compared

    def counts_of(self, bead_id: str) -> tuple[int, int, int]:
        """How many findings on *bead_id*'s files it introduced, found there, did not compare."""
        verdicts = Counter(o.verdict for o in self.owners if bead_id in o.beads)
        return (verdicts[OWNED], verdicts[PRESENT_BEFORE], verdicts[NOT_COMPARED])

    def by_bead(self) -> tuple[tuple[str, int], ...]:
        """Each owning bead and how many findings it owns, most first."""
        counts: dict[str, int] = {}
        for owner in self.owned:
            for bead in owner.beads:
                counts[bead] = counts.get(bead, 0) + 1
        return tuple(sorted(counts.items(), key=lambda item: (-item[1], item[0])))

    def owning_nothing(self) -> tuple[BeadCommits, ...]:
        """The claimed beads that own no finding of this run."""
        owning = {bead for bead, _count in self.by_bead()}
        return tuple(claim for claim in self.claims if claim.bead_id not in owning)


def derive_gate_ownership(
    project_root: Path,
    *,
    findings: Sequence[Finding],
    tracker: WorkTracker,
    base: str | None = None,
    findings_at: Callable[[str], BaseFindings] | None = None,
) -> GateOwnership:
    """Attribute every finding of a run to the claimed beads whose commits introduced it.

    *base* is the ref the branch's commits are listed against; ``None`` takes the
    one the scope check compares against (``scope_base``), so the older commits
    of a parent branch not yet merged are nobody's work in flight. The tracker is
    asked only when there is something to attribute: a report that shells out to
    ``bd`` on every push to say nothing is a cost with no reader.

    *findings_at* runs the gate's steps over the commit ``<base>..HEAD`` starts from,
    and is called once, only when a finding is on a file a claimed bead's commits
    changed. ``None`` compares nothing, and those findings are ``not_compared``.
    """
    if not findings:
        return GateOwnership()
    beads = tracker.claimed_beads()
    if beads is None:
        return GateOwnership(reason=NO_TRACKER)
    claimed = tuple(sorted(bead.id for bead in beads))
    if base is None:
        from beadloom.application.scope_base import scope_base

        base = scope_base(project_root).ref
    database = project_root / ".beadloom" / "beadloom.db"
    try:
        connection = open_db_readonly(database)
    except FileNotFoundError:
        return GateOwnership(claimed=claimed, base=base, reason=NO_INDEX)
    try:
        commits = commits_since(project_root, base, trailer=BEAD_TRAILER)
        if commits is None:
            return GateOwnership(claimed=claimed, base=base, reason=NO_HISTORY.format(base=base))
        claims = tuple(_commits_of(bead, commits) for bead in sorted(beads, key=_id))
        files = _FindingFiles(project_root, connection)
        tree = changed_paths(project_root) or frozenset()
        owners = tuple(_owner_of(f, files=files, claims=claims, tree=tree) for f in findings)
    finally:
        connection.close()
    owners, comparison = _held_against_the_base(owners, findings, base, findings_at)
    return GateOwnership(
        owners=owners, claimed=claimed, claims=claims, base=base, comparison=comparison
    )


def finding_key(finding: Finding) -> tuple[object, ...]:
    """What makes a finding at ``HEAD`` the same finding as one at the base.

    Its kind, rule, severity and node, the files its locations name without their
    lines, and its message with every run of digits read as one number: a line that
    moved or a count that grew is the same finding, a different list of missing
    sections is not.
    """
    locations = finding.get("locations")
    located = tuple(
        str(location.get("file"))
        for location in (locations if isinstance(locations, list) else ())
        if isinstance(location, dict) and location.get("file")
    )
    message = _NUMBER.sub("#", str(finding.get("why", "")))
    fields = ("kind", "rule", "severity", "node")
    return (*(str(finding.get(field) or "") for field in fields), located, message)


def _held_against_the_base(
    owners: tuple[FindingOwner, ...],
    findings: Sequence[Finding],
    base: str,
    findings_at: Callable[[str], BaseFindings] | None,
) -> tuple[tuple[FindingOwner, ...], BaseComparison | None]:
    """*owners* with each owned finding that holds at the base too named ``present_before``.

    Matched one for one: two alike findings at ``HEAD`` against one at the base are one
    of each. A base that could not be read leaves every owned finding ``not_compared``.
    """
    if not any(owner.verdict == OWNED for owner in owners):
        return owners, None
    found = BaseFindings(reason=NO_BASE_RUN) if findings_at is None else findings_at(base)
    comparison = BaseComparison(revision=found.revision, reason=found.reason)
    at_base = Counter(finding_key(finding) for finding in found.findings)
    held: list[FindingOwner] = []
    for owner, finding in zip(owners, findings, strict=True):
        if owner.verdict != OWNED:
            held.append(owner)
        elif not comparison.compared:
            held.append(_reworded(owner, NOT_COMPARED, _NOT_COMPARED_CLAUSE))
        elif at_base[finding_key(finding)] > 0:
            at_base[finding_key(finding)] -= 1
            held.append(_reworded(owner, PRESENT_BEFORE, f"present at {found.revision} too"))
        else:
            held.append(owner)
    return tuple(held), comparison


def _reworded(owner: FindingOwner, verdict: str, clause: str) -> FindingOwner:
    """*owner* under *verdict*, its decisive file kept and *clause* beside it."""
    return FindingOwner(
        rule=owner.rule,
        verdict=verdict,
        node=owner.node,
        beads=owner.beads,
        where=f"{owner.where}; {clause}",
        files=owner.files,
        uncommitted=owner.uncommitted,
    )


def _id(bead: ClaimedBead) -> str:
    return bead.id


def _commits_of(bead: ClaimedBead, commits: Sequence[BranchCommit]) -> BeadCommits:
    """The commits whose ``Bead:`` trailer names *bead*, the paths they changed, and the strays.

    A stray is an unbound commit whose message holds a whole ``Bead: <id>`` line git read
    no trailer from, counted by where the line stands.
    """
    own = [commit for commit in commits if bead.id in commit.trailer_values]
    paths = frozenset(path for commit in own for path in commit.paths)
    line = re.compile(rf"^(?i:{BEAD_TRAILER}):[ \t]*{re.escape(bead.id)}[ \t]*$", re.MULTILINE)
    placements = [
        (commit.sha, _placement(commit.message, line))
        for commit in commits
        if bead.id not in commit.trailer_values
    ]
    return BeadCommits(
        bead_id=bead.id,
        commits=len(own),
        paths=paths,
        outside_final=tuple(sha for sha, where in placements if where == PLACEMENT_OUTSIDE_FINAL),
        unread_final=tuple(sha for sha, where in placements if where == PLACEMENT_UNREAD_FINAL),
    )


def _placement(message: str, line: re.Pattern[str]) -> str | None:
    """Where *line* stands in *message*, as a placement token, or ``None`` when it does not."""
    paragraphs = _PARAGRAPH_BREAK.split(message.strip())
    if line.search(paragraphs[-1]):
        return PLACEMENT_UNREAD_FINAL
    if any(line.search(paragraph) for paragraph in paragraphs[:-1]):
        return PLACEMENT_OUTSIDE_FINAL
    return None


class _FindingFiles:
    """The project-relative files a finding is about, read once per run from the index."""

    def __init__(self, project_root: Path, connection: sqlite3.Connection) -> None:
        self._connection = connection
        self._prefix = resolve_docs_dir(project_root).strip("/")
        rows = connection.execute(
            "SELECT path, ref_id FROM docs WHERE ref_id IS NOT NULL"
        ).fetchall()
        self._docs: dict[str, str] = {str(row["path"]): str(row["ref_id"]) for row in rows}
        self._node_files: dict[str, tuple[str, ...]] = {}

    def located(self, finding: Finding) -> tuple[str, ...]:
        """Every file the finding's locations name, in the project's frame."""
        locations = finding.get("locations")
        if not isinstance(locations, list):
            return ()
        files: list[str] = []
        for location in locations:
            file = location.get("file") if isinstance(location, dict) else None
            if isinstance(file, str) and file:
                path = self._project_path(file)
                if path not in files:
                    files.append(path)
        return tuple(files)

    def of_node(self, ref_id: str) -> tuple[str, ...]:
        """The code files *ref_id* owns and the documents declared for it."""
        if ref_id not in self._node_files:
            code = [path for path, _hash in get_owned_code_files(self._connection, ref_id)]
            docs = [self._docs_path(doc) for doc, ref in self._docs.items() if ref == ref_id]
            self._node_files[ref_id] = tuple(code + sorted(docs))
        return self._node_files[ref_id]

    def _project_path(self, file: str) -> str:
        """*file* re-rooted when it is a document named in the documentation root's frame.

        The sync steps locate a document as the ``docs`` table stores it, relative
        to the documentation root, while a commit names it relative to the project.
        """
        return self._docs_path(file) if file in self._docs else file

    def _docs_path(self, doc: str) -> str:
        return f"{self._prefix}/{doc}" if self._prefix else doc


def _owner_of(
    finding: Finding,
    *,
    files: _FindingFiles,
    claims: Sequence[BeadCommits],
    tree: frozenset[str],
) -> FindingOwner:
    """One finding, held against the paths each claimed bead's commits changed."""
    rule = str(finding.get("rule", ""))
    named = finding.get("node")
    node = named if isinstance(named, str) and named else None
    about = files.located(finding)
    subject = "the files it locates"
    if not about and node is not None:
        about = files.of_node(node)
        subject = f"the files {node} owns"
    if not about:
        why = _NO_FILE if node is None else f"{node} names no file a commit could have changed"
        return FindingOwner(rule=rule, verdict=UNATTRIBUTED, node=node, where=why)
    beads: list[str] = []
    decided = ""
    for claim in claims:
        touched = [path for path in about if path in claim.paths]
        if touched:
            beads.append(claim.bead_id)
            decided = decided or f"{touched[0]}, changed by its commits"
    if beads:
        return FindingOwner(
            rule=rule,
            verdict=OWNED,
            node=node,
            beads=tuple(beads),
            where=decided,
            files=about,
        )
    return FindingOwner(
        rule=rule,
        verdict=UNATTRIBUTED,
        node=node,
        where=f"no claimed bead's commits changed {subject}",
        files=about,
        uncommitted=any(path in tree for path in about),
    )


def ownership_sentences(ownership: GateOwnership) -> list[str]:
    """The ownership block's sentences, once, for every surface that prints it.

    Beside the model rather than in a renderer, for the reason
    :func:`beadloom.application.gate_coverage.gate_coverage_lines` is: three formats
    and one MCP tool quote it, and a second wording is how two surfaces of one run
    come to disagree.
    """
    if ownership.reason is not None:
        return [ownership.reason]
    if not ownership.owners:
        return []
    sentences = [f"attributed {ATTRIBUTION_RULE}, over {ownership.base}..HEAD"]
    if ownership.comparison is not None:
        sentences.append(_comparison_sentence(ownership.comparison, ownership))
    sentences.extend(
        f"owned by {bead}: {_counts_clause(ownership, bead)}"
        for bead, _count in ownership.by_bead()
    )
    sentences.extend(_owning_nothing(claim, ownership) for claim in ownership.owning_nothing())
    if ownership.unattributed:
        sentences.append(_unattributed_sentence(ownership.unattributed, ownership))
    if ownership.none_owned:
        sentences.append(
            f"no finding of this run is owned by a bead claimed now ({_claimed_clause(ownership)})"
        )
    return sentences


def gate_ownership_lines(ownership: GateOwnership) -> list[str]:
    """The human report's block: who owns what this run found, and by which rule."""
    sentences = ownership_sentences(ownership)
    if not sentences:
        return []
    return ["Findings by owner:", *(f"  {sentence}" for sentence in sentences)]


def ownership_payload(ownership: GateOwnership) -> dict[str, object]:
    """The block as structured data, for the JSON report and the MCP tool alike."""
    return {
        "reason": ownership.reason,
        "rule": ATTRIBUTION_RULE,
        "base": ownership.base,
        "claimed": list(ownership.claimed),
        "none_owned": ownership.none_owned,
        "comparison": _comparison_payload(ownership.comparison),
        "claims": [_claim_payload(claim, ownership) for claim in ownership.claims],
        "findings": [
            {
                "rule": owner.rule,
                "verdict": owner.verdict,
                "node": owner.node,
                "beads": list(owner.beads),
                "where": owner.where,
                "files": list(owner.files),
                "uncommitted": owner.uncommitted,
            }
            for owner in ownership.owners
        ],
    }


def _comparison_payload(comparison: BaseComparison | None) -> dict[str, object] | None:
    """The commit the findings were held against, whether they were, and why not."""
    if comparison is None:
        return None
    return {
        "revision": comparison.revision,
        "compared": comparison.compared,
        "reason": comparison.reason,
    }


def _claim_payload(claim: BeadCommits, ownership: GateOwnership) -> dict[str, object]:
    """One claimed bead: its bound commits, and the commits whose line git read no trailer from.

    ``commits`` stays the bound count. ``unread_bead_lines`` is the fact the text
    names beside it, one row per placement with its count and hashes, and ``[]``
    when every ``Bead: <id>`` line was read as a trailer. ``placement`` is the token a
    script matches; ``stated`` is the text surface's sentence, for a reader.
    ``introduced``, ``present_before`` and ``not_compared`` count the findings on the
    files its commits changed by their verdict, the counts its line states.
    """
    introduced, present_before, not_compared = ownership.counts_of(claim.bead_id)
    return {
        "bead": claim.bead_id,
        "commits": claim.commits,
        "introduced": introduced,
        "present_before": present_before,
        "not_compared": not_compared,
        "unread_bead_lines": [
            {
                "placement": where,
                "stated": _STATED[where],
                "count": len(hashes),
                "commits": list(hashes),
            }
            for where, hashes in claim.unread_lines()
        ],
    }


def _comparison_sentence(comparison: BaseComparison, ownership: GateOwnership) -> str:
    """The commit the findings on claimed beads' files were held against, or why none."""
    if not comparison.compared:
        return (
            f"{_NOT_COMPARED_CLAUSE}: {comparison.reason}; a finding on a claimed bead's "
            f"files may be {PRESENT_BEFORE_WORDS}"
        )
    return (
        f"compared against {comparison.revision}, where {ownership.base}..HEAD begins: a "
        f"finding that holds there too, {_MATCHED_BY}, is {PRESENT_BEFORE_WORDS} and owned "
        "by no bead"
    )


def _counts_clause(ownership: GateOwnership, bead_id: str) -> str:
    """The findings on *bead_id*'s files, introduced and present before, and by which rule."""
    introduced, present_before, _not_compared = ownership.counts_of(bead_id)
    return (
        f"{introduced} finding(s) introduced, {present_before} {PRESENT_BEFORE_WORDS}, "
        f"{OWNED_CLAUSE}"
    )


def _owning_nothing(claim: BeadCommits, ownership: GateOwnership) -> str:
    """Why a claimed bead owns nothing: no commit carries it, or its commits introduced none."""
    _introduced, present_before, not_compared = ownership.counts_of(claim.bead_id)
    if not_compared:
        return (
            f"{claim.bead_id}: {not_compared} finding(s) on the files its commits changed, "
            f"{_NOT_COMPARED_CLAUSE}"
        )
    if present_before:
        return (
            f"{claim.bead_id} owns no finding: 0 introduced, {present_before} "
            f"{PRESENT_BEFORE_WORDS}, {OWNED_CLAUSE}"
        )
    if claim.commits == 0 and (claim.outside_final or claim.unread_final):
        return f"{claim.bead_id} owns no finding: {_stray_clause(claim, ownership)}"
    if claim.commits == 0:
        return (
            f"{claim.bead_id} owns no finding: no commit on {ownership.base}..HEAD carries "
            f"`{BEAD_TRAILER}: {claim.bead_id}`"
        )
    return (
        f"{claim.bead_id} owns no finding: its {claim.commits} commit(s) changed none "
        "of the files these findings are about"
    )


def _stray_clause(claim: BeadCommits, ownership: GateOwnership) -> str:
    """The commits holding a ``Bead:`` line git read no trailer from, by where it stands."""
    outside, unread = len(claim.outside_final), len(claim.unread_final)
    carry = (
        f"{outside + unread} commit(s) on {ownership.base}..HEAD carry "
        f"`{BEAD_TRAILER}: {claim.bead_id}`"
    )
    if not unread:
        return f"{carry} {_OUTSIDE_FINAL}, where git reads no trailer"
    if not outside:
        return f"{carry} {_UNREAD_FINAL}"
    return (
        f"{carry} where git reads no trailer: {outside} {_OUTSIDE_FINAL}, {unread} {_UNREAD_FINAL}"
    )


def _unattributed_sentence(unattributed: Sequence[FindingOwner], ownership: GateOwnership) -> str:
    """The unattributed count, with the two qualifications a reader acts on."""
    uncommitted = sum(1 for owner in unattributed if owner.uncommitted)
    fileless = sum(1 for owner in unattributed if not owner.files)
    clauses = []
    if uncommitted:
        clauses.append(f"{uncommitted} on files the working tree changes and no commit holds yet")
    if fileless:
        clauses.append(f"{fileless} about no file a commit could have changed")
    qualified = f" ({'; '.join(clauses)})" if clauses else ""
    return (
        f"{UNATTRIBUTED}: {len(unattributed)} finding(s) no claimed bead's commits on "
        f"{ownership.base}..HEAD explain{qualified}"
    )


def _claimed_clause(ownership: GateOwnership) -> str:
    """Which claims the report was actually held against."""
    if not ownership.claimed:
        return "no bead is claimed"
    named = ", ".join(ownership.claimed[:_NAMED_LIMIT])
    if len(ownership.claimed) > _NAMED_LIMIT:
        named += f" and {len(ownership.claimed) - _NAMED_LIMIT} more"
    return f"claimed: {named}"
