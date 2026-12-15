# beadloom:domain=doc-sync
# beadloom:feature=axes-section
"""The ``## Axes`` section of a work item's document: one grammar, read both ways.

BDL-068 S1.3 measured, at ``af26750d``, that the same derivations list **2**
writers and **4** branches seeded from the commit point and **0** writers and
**3** branches seeded from the function the bead was changing — one tree, one
day, one derivation. The axes are therefore a property of the SEED. A section
that states axes without naming the seed they came from is a clean, confident
number with no way to tell which of those two runs produced it, so naming the
seed is the one thing this module refuses to let a document leave out.

**One home, three renderings.** CONTEXT Q1 decides that the axes are DERIVED by
``beadloom impact``, that the document records the derivation's output and the
human's scope decision, and that the bead's ``refs:`` is GENERATED from the
document. The grammar therefore lives here, in the domain whose subject is
documents: :mod:`beadloom.application.impact.section` renders a section using
these names, and :func:`read_axes_section` reads one back. A round-trip test
holds the two together, which is what stops the writer and the reader becoming
two things that can disagree — the class this epic exists to remove.

**The section is its heading and every heading nested under it (BDL-UX #316).** A work
item with several derivation targets writes one ``###`` subsection per target, each with its
own ``Derived by`` block and table — BDL-082's RFC and BDL-083's are that shape. The reader
used to end the section at the first subsection, so both read as zero rows and every reader of
the section judged against an empty scope without a word. Each heading is now read as its own
:class:`DerivationBlock`, and a section that still reads as zero rows is an ``empty-section``
finding rather than a silence.

**An absent seed is not an empty axis.** ``beadloom impact`` reports a target it
finds no seed for as ``none``, with every axis below it unresolved rather than
empty, and this section must not flatten that: :data:`NO_SEED` is a stated seed
and satisfies the check, while a missing ``Seed`` field does not.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.doc_sync.doc_quality import QualityFinding
from beadloom.doc_sync.doc_shape import EMPTY_SECTION, read_sections
from beadloom.doc_sync.tables import table_blocks

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from beadloom.doc_sync.doc_shape import Section

#: The section's heading, and the name the templates carry.
AXES_HEADING = "Axes"

#: The blockquote fields the derivation writes above the table. ``Seed`` is the
#: one a check reads; the other two are the run's provenance, and a reader who
#: wants to re-run the derivation needs the target it was run on.
DERIVED_BY_FIELD = "Derived by"
SEED_FIELD = "Seed"
UNRESOLVED_FIELD = "Unresolved"

#: What a resolved absence is spelled as — the word ``impact`` itself reports
#: when the seed rule finds no sink. Stating it IS naming the seed.
NO_SEED = "none"

#: The column naming the files a row's node owns that the derivation could not
#: read (BDL-UX #284). A node surfaces under an axis by its relation to the seed,
#: and that relation says nothing about whether the change must reach files the
#: node owns: one epic ruled a ``callers`` row out as blast radius while the fix
#: lived in that node's ``.md.txt`` templates, which no Python derivation reads.
#: The fact is written on the row, where the person rules it.
OWNS_UNREAD_COLUMN = "Owns unread"

#: What the ``Owns unread`` cell says when the node was measured and owns no file
#: the derivation could not read. A measured absence is written, so it cannot
#: read as a cell nobody filled in.
OWNS_NOTHING_UNREAD = "none"

#: The table's columns, in order. The first four are the derivation's output;
#: the last two are the person's scope decision, and the split is deliberate —
#: a section carrying only the first four records a run nobody has ruled on.
#: Every column is read BY NAME, so a table written before ``Owns unread``
#: existed reads exactly as it did, with that one fact read as not stated.
COLUMNS: tuple[str, ...] = ("Axis", "Node", "Sites", OWNS_UNREAD_COLUMN, "In scope", "Why")

#: The section states axes and does not name the seed they were derived from.
AXES_WITHOUT_A_SEED = "axes-without-a-seed"

#: A row carrying the derivation's half and no decision in the ``In scope``
#: cell. The empty ``Why`` cell is deliberately NOT reported here: the
#: ``decision-reason`` check already reports a table row whose reason cell is
#: empty, and a second reporter of one fault is a second thing to keep in step.
AXIS_WITHOUT_A_SCOPE_DECISION = "axis-without-a-scope-decision"

#: Every check this module runs, in report order.
CHECK_NAMES: tuple[str, ...] = (AXES_WITHOUT_A_SEED, AXIS_WITHOUT_A_SCOPE_DECISION)

_FIELD_RE = re.compile(r"^>\s*\*\*(?P<name>[A-Za-z ]+):\*\*\s*(?P<value>.*)$")
#: Backticked spans of the ``Derived by`` field. The targets are named inside
#: them, and only inside them: the field is prose, and a word outside a code
#: span is a sentence rather than a path.
_CODE_SPAN_RE = re.compile(r"`([^`]+)`")
_QUOTE_RE = re.compile(r"^>\s?(.*)$")
#: The count an ``Owns unread`` cell leads with: ``3 — `path` `` reads as 3.
_LEADING_COUNT_RE = re.compile(r"^(\d+)\b")

#: Cells that decide the scope, exactly. Matched whole so the shipped skeleton's
#: ``yes / no`` — which offers both and chooses neither — is undecided rather
#: than read as a "yes" because the word occurs in it.
_IN_SCOPE = frozenset({"yes", "y", "in", "in scope"})
_OUT_OF_SCOPE = frozenset({"no", "n", "out", "out of scope"})

#: A node cell that names nothing: the em dash a derivation writes for an
#: unresolved axis, and the token the skeleton leaves for the author.
_NAMES_NO_NODE = frozenset(
    {"", "-", "\u2014", "\u2013", "[ref-id]", "n/a"}
)

#: The column a subsection's table must name to be read as axes, and the two of which it
#: must name at least one more. A subsection may hold a table of another kind — BDL-075's
#: ``Supplement B`` lists changes as ``Change | Sites | Node | Label | Reason`` — and its rows
#: are no axes: read as such, each would be an undecided axis. The section's OWN body is read
#: table by table as it always was, so a flat section reads exactly as before.
_AXES_NODE_COLUMN = "node"
_AXES_ROW_COLUMNS = frozenset({"axis", "in scope"})


@dataclass(frozen=True)
class Axis:
    """One row: what the derivation found, and what a person decided about it."""

    axis: str
    node: str
    sites: str
    #: ``None`` when the cell decides nothing — the state a rendered section is
    #: born in, and the one the check exists to report.
    in_scope: bool | None
    why: str
    line: int
    #: The ``Owns unread`` cell as written, or ``None`` when the row's table has
    #: no such column. ``None`` is "not stated" — every table written before the
    #: column existed — and never "owns nothing unread", which is a stated ``none``.
    owns_unread: str | None = None
    #: The table the row was read from, numbered from 1 over the whole section, so a reader
    #: can tell two rows of one table from two tables (BDL-UX #369). ``0`` for a row nobody
    #: read from a document.
    table: int = 0

    @property
    def unread_count(self) -> int | None:
        """How many files the row's node owns that the derivation could not read.

        ``0`` for a stated ``none``; ``None`` when the cell states no count — the
        column is absent, the row names no node, or a person wrote words there.
        A cell that is not a count is kept as written and not guessed at.
        """
        if self.owns_unread is None:
            return None
        cell = self.owns_unread.strip().strip("*_` ")
        if cell.lower() == OWNS_NOTHING_UNREAD:
            return 0
        count = _LEADING_COUNT_RE.match(cell)
        return int(count.group(1)) if count is not None else None


@dataclass(frozen=True)
class DerivationBlock:
    """One heading of the section — its own or a nested one — and what it states.

    A subsection keeps its own ``Derived by``, ``Seed`` and ``Unresolved`` fields: each names
    the run its own table came from, and mixing them into one block would leave a reader
    unable to tell which run produced which rows.
    """

    heading: str
    line: int
    seed: str = ""
    derived_by: str = ""
    unresolved: str = ""
    axes: tuple[Axis, ...] = ()
    #: The tables read as axes under this heading, header-only ones included.
    tables: int = 0


@dataclass(frozen=True)
class AxesSection:
    """A document's ``## Axes`` section, as read.

    ``seed``, ``derived_by``, ``unresolved`` and ``axes`` are the UNION of the blocks, in
    document order: the section is the union of its derivations, which is what every check
    and the commit gate judge against.
    """

    line: int
    seed: str = ""
    derived_by: str = ""
    unresolved: str = ""
    axes: tuple[Axis, ...] = ()
    #: The section's own body first, then every heading nested under it.
    blocks: tuple[DerivationBlock, ...] = ()
    #: The tables read as axes over every block.
    tables: int = 0

    @property
    def names_a_seed(self) -> bool:
        """Whether the section says what the axes below it were derived from."""
        return bool(self.seed.strip())

    @property
    def kept(self) -> tuple[Axis, ...]:
        """The rows a person decided are inside this work item's scope."""
        return tuple(axis for axis in self.axes if axis.in_scope)


def _scope_of(cell: str) -> bool | None:
    lowered = cell.strip().strip("*_` ").lower()
    if lowered in _IN_SCOPE:
        return True
    if lowered in _OUT_OF_SCOPE:
        return False
    return None


def _named(cell: str) -> str:
    """A node cell reduced to the ref-id it names, or ``""`` when it names none."""
    text = cell.strip().strip("*_` ")
    return "" if text.lower() in _NAMES_NO_NODE else text


def read_axes_section(text: str) -> AxesSection | None:
    """The document's ``## Axes`` section, or ``None`` when it carries none.

    ``None`` and an empty section are different answers and are kept apart: a
    document with no section at all is ``missing-section``'s finding, and one
    with a heading and nothing under it is ``empty-section``'s.

    The section is the heading and every heading nested deeper under it, up to
    the next heading of its own depth or shallower (BDL-UX #316).
    """
    sections = read_sections(text)
    for index, section in enumerate(sections):
        if section.title.strip() != AXES_HEADING:
            continue
        nested: list[Section] = []
        for follower in sections[index + 1 :]:
            if follower.depth <= section.depth:
                break
            nested.append(follower)
        return _read_section(section, nested)
    return None


def _read_section(section: Section, nested: Sequence[Section]) -> AxesSection:
    """The section as the union of its own block and one block per nested heading."""
    blocks = [_read_body(section.title, section.lineno, section.body, every_table=True)]
    for heading in nested:
        blocks.append(
            _read_body(
                heading.title,
                heading.lineno,
                heading.body,
                every_table=False,
                tables_before=sum(block.tables for block in blocks),
            )
        )

    return AxesSection(
        line=section.lineno,
        seed=_union(block.seed for block in blocks),
        derived_by=_union(block.derived_by for block in blocks),
        unresolved=_union(block.unresolved for block in blocks),
        axes=tuple(axis for block in blocks for axis in block.axes),
        blocks=tuple(blocks),
        tables=sum(block.tables for block in blocks),
    )


def _union(values: Iterable[str]) -> str:
    """One field over every block that states it, in document order."""
    return " ".join(value for value in values if value)


def _is_axes_table(header: Sequence[str]) -> bool:
    """Whether a nested heading's table states axes: a ``Node`` and an axis or a decision."""
    names = {cell.strip("*_ ").lower() for cell in header}
    return _AXES_NODE_COLUMN in names and bool(names & _AXES_ROW_COLUMNS)


def _read_body(
    heading: str,
    lineno: int,
    body: Sequence[str],
    *,
    every_table: bool,
    tables_before: int = 0,
) -> DerivationBlock:
    """One heading's blockquote fields and every row of every axes table under it.

    **Two readings of one body, because a section states two different things.**
    The blockquote fields are prose the derivation wrote; the tables are its
    output. Reading them in one pass is what made the table boundary depend on
    where a field happened to stop, and BDL-UX #244 is what that cost: a second
    table's header row became an approved node named ``Node``.

    A slice appends its rows under its OWN ``Derived by`` line — the RFC's rule
    for this section, and the reason a real section holds five tables and not
    one — so each table leads with its own header and its rows are judged
    against that header and no other.

    *tables_before* is how many axes tables the blocks above this one read, so a row's table
    number runs over the whole section rather than restarting under each heading.
    """
    fields = _fields(body)
    tables = [
        table
        for table in table_blocks(enumerate(body, start=1))
        if every_table or _is_axes_table(table[0][1])
    ]
    axes = [
        _row(
            cells,
            [cell.strip("*_ ").lower() for cell in table[0][1]],
            lineno + offset,
            table=tables_before + number,
        )
        for number, table in enumerate(tables, start=1)
        for offset, cells in table[1:]
    ]
    return DerivationBlock(
        heading=heading,
        line=lineno,
        seed=" ".join(fields.get(SEED_FIELD, ())).strip(),
        derived_by=" ".join(fields.get(DERIVED_BY_FIELD, ())).strip(),
        unresolved=" ".join(fields.get(UNRESOLVED_FIELD, ())).strip(),
        axes=tuple(axes),
        tables=len(tables),
    )


def _fields(body: Sequence[str]) -> dict[str, list[str]]:
    """The blockquote fields above the tables, each with its wrapped lines.

    A section carrying several derivation blocks states the same field several
    times, and every statement of it is kept: the fields describe the union of
    the runs, which is what the section is.
    """
    fields: dict[str, list[str]] = {}
    current: str | None = None
    for line in body:
        field = _FIELD_RE.match(line)
        if field is not None:
            current = field.group("name").strip()
            fields.setdefault(current, []).append(field.group("value").strip())
            continue
        quoted = _QUOTE_RE.match(line)
        if quoted is not None and current is not None:
            # A field wrapped over several blockquote lines is one value: the
            # shipped skeleton wraps at 95 columns like every other document.
            fields[current].append(quoted.group(1).strip())
            continue
        current = None
    return fields


def _row(cells: Sequence[str], header: Sequence[str], line: int, *, table: int) -> Axis:
    def column(name: str) -> str:
        wanted = name.lower()
        index = header.index(wanted) if wanted in header else -1
        return cells[index] if 0 <= index < len(cells) else ""

    stated = OWNS_UNREAD_COLUMN.lower() in header
    return Axis(
        axis=column("axis"),
        node=_named(column("node")),
        sites=column("sites"),
        in_scope=_scope_of(column("in scope")),
        why=column("why"),
        line=line,
        owns_unread=column(OWNS_UNREAD_COLUMN).strip() if stated else None,
        table=table,
    )


def derived_targets(section: AxesSection) -> tuple[str, ...]:
    """The paths the derivation was run over, as the ``Derived by`` field names them.

    A SHAPE, not a spelling: any whitespace-separated word inside a code span of
    the field that carries a path separator. That reads the rendered form, where
    the target and the sweep root share one span, and a hand-written field
    naming three files in three spans, without either being a case. A target
    given as a SYMBOL carries no separator and is not returned, because a symbol
    names no path and the caller has nothing to resolve; that gap is stated
    rather than guessed at.

    Deduplicated in the field's own order. Whether a returned word is a file, a
    directory or neither is the caller's question: this domain has no filesystem
    and no index to ask.
    """
    found: list[str] = []
    for span in _CODE_SPAN_RE.findall(section.derived_by):
        for word in span.split():
            token = word.strip("`,;()[]")
            if "/" in token and token not in found:
                found.append(token)
    return tuple(found)


def refs_line(section: AxesSection) -> str:
    """The bead's ``refs:`` line, generated from the rows kept in scope.

    Deduplicated in the table's own order: one node named by two axes is one
    ref, and the order a reader sees in the document is the order the bead
    carries, so the two can be compared by eye as well as by a check.
    """
    seen: list[str] = []
    for axis in section.kept:
        if axis.node and axis.node not in seen:
            seen.append(axis.node)
    return "refs: " + ", ".join(seen)


def check_axes_section(path: str, text: str) -> tuple[QualityFinding, ...]:
    """Report an ``## Axes`` section that answers less than it appears to."""
    section = read_axes_section(text)
    if section is None:
        return ()
    if not section.axes:
        return (_reads_no_rows(path, section),)
    findings: list[QualityFinding] = []
    if not section.names_a_seed:
        findings.append(
            QualityFinding(
                check=AXES_WITHOUT_A_SEED,
                path=path,
                line=section.line,
                excerpt=f"{len(section.axes)} axis row(s) and no {SEED_FIELD} field",
                why=(
                    "the section states axes without naming the seed they were "
                    "derived from — the same derivation reports two writers under "
                    "one seed and none under another, so the axes cannot be "
                    "checked against the run that produced them"
                ),
                remediation=(
                    f"add the `> **{SEED_FIELD}:**` field with the seed "
                    f"`beadloom impact` named, or `{NO_SEED}` when the rule found "
                    f"none — in which case every axis below it is unresolved"
                ),
            )
        )
    findings.extend(
        QualityFinding(
            check=AXIS_WITHOUT_A_SCOPE_DECISION,
            path=path,
            line=axis.line,
            excerpt=f"{axis.axis} | {axis.node or '—'}",
            why=(
                "the axis carries the derivation's output and no scope decision "
                "— the section records what a change ranges over and how much of "
                "it this work item takes, and this row states only the first"
            ),
            remediation=(
                "decide the row: `yes` if this work item takes the axis, `no` "
                "with the reason if it does not"
            ),
        )
        for axis in section.axes
        if axis.in_scope is None
    )
    return tuple(findings)


def _reads_no_rows(path: str, section: AxesSection) -> QualityFinding:
    """The section is there and states no axis: every reader of it judges an empty scope.

    Reported under ``empty-section`` because that is the fault: a heading that answers no
    question. A heading with nothing under it at all is the structural check's finding as
    well, and :mod:`beadloom.application.planning_report` reports the pair once.
    """
    return QualityFinding(
        check=EMPTY_SECTION,
        path=path,
        line=section.line,
        excerpt=(
            f"## {AXES_HEADING}: {section.tables} table(s), 0 row(s) read over "
            f"{len(section.blocks)} heading(s)"
        ),
        why=(
            f"the `## {AXES_HEADING}` section reads as zero axis rows — no table under it "
            "or under its subsections states an axis — so the commit gate and the wave "
            "plan that read it have no declared scope to judge against"
        ),
        remediation=(
            "record the derivation's rows (`beadloom impact <target> --section`) and rule "
            "each one, under the heading or under one subsection per target, or remove "
            "the heading"
        ),
    )
