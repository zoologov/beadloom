"""Work-item documents whose ``## Axes`` tables sit under ``###`` subsections (BDL-UX #316).

The shape BDL-083's and BDL-082's RFCs take: one derivation target per subsection, each with
its own ``Derived by`` / ``Seed`` block and its own table. Shared by the axes-section,
scope-check and doc-quality scenarios and their unit tests, so every one of them reads the same
document.
"""

from __future__ import annotations

_HEADER = "| Axis | Node | Sites | Owns unread | In scope | Why |\n|---|---|---|---|---|---|\n"

#: The seeds the two subsections name, in document order.
FIRST_SEED = "`write_one` (effect `writes`), under rule `reaches-an-effect-sink`"
SECOND_SEED = "`none`, under rule `reaches-an-effect-sink`"

#: The nodes the subsections keep in scope, and the one they rule out.
KEPT = ("sync-check", "rule-engine")
RULED_OUT = "scanner"

_DECISIONS = (
    "## Decisions\n\n"
    "| Decision | Why |\n|---|---|\n"
    "| read the subsections | the section's tables live there |\n"
)


def _block(target: str, seed: str, unresolved: str) -> str:
    return (
        f"### `{target}`\n\n"
        f"> **Derived by:** `beadloom impact {target}` over `src/pkg`\n"
        f"> **Seed:** {seed}\n"
        f"> **Unresolved:** {unresolved}\n\n"
    )


#: The line of the ruled-out row in :func:`subsection_axes`, the row *unreasoned* empties.
RULED_OUT_LINE = 16


def subsection_axes(*, changes_table: bool = False, unreasoned: bool = False) -> str:
    """Two subsections, two axes tables, three rows: two kept, one ruled out.

    *changes_table* adds, under the first subsection, a table that lists changes rather than
    axes — the shape of BDL-075's ``Supplement B`` — which carries a ``Node`` column and no
    scope decision. *unreasoned* leaves the ruled-out row's ``Why`` cell empty, the cell
    ``decision-reason`` reports (BDL-UX #367).
    """
    why = "" if unreasoned else "read, not written"
    changes = (
        "\n| Change | Sites | Node | Label | Reason |\n|---|---|---|---|---|\n"
        "| a flag renamed | `src/pkg/one.py:3` | sync-check | MAJOR | adopters call it |\n"
        "| a field added | `src/pkg/two.py:4` | scanner | MINOR | additive |\n"
        if changes_table
        else ""
    )
    return (
        "# RFC: KEY-1 — a work item\n\n"
        "## Axes\n\n"
        "Two targets, one table each, every row ruled.\n\n"
        + _block("src/pkg/one.py", FIRST_SEED, "none")
        + _HEADER
        + "| callers | sync-check | 1 — `src/pkg/one.py:3` | none | yes | the work site |\n"
        + f"| co-writers | scanner | 2 — `src/pkg/two.py:4` | none | no | {why} |\n"
        + changes
        + "\n"
        + _block("src/pkg/three.py", SECOND_SEED, "1 unresolved-terminator-name")
        + _HEADER
        + "| callers | rule-engine | 1 — `src/pkg/three.py:9` | none | yes | the second site |\n"
        + "\n"
        + _DECISIONS
    )


def flat_axes() -> str:
    """One derivation block and one table straight under the heading: the rendered shape."""
    return (
        "# RFC: KEY-1 — a work item\n\n"
        "## Axes\n\n"
        "> **Derived by:** `beadloom impact src/pkg/one.py` over `src/pkg`\n"
        f"> **Seed:** {FIRST_SEED}\n"
        "> **Unresolved:** none\n\n"
        + _HEADER
        + "| callers | sync-check | 1 — `src/pkg/one.py:3` | none | yes | the work site |\n"
        + "| co-writers | scanner | 2 — `src/pkg/two.py:4` | none | no | read, not written |\n"
        + "\n"
        + _DECISIONS
    )


def axes_without_rows() -> str:
    """An ``## Axes`` heading with prose under it and under its subsection, and no table."""
    return (
        "# RFC: KEY-1 — a work item\n\n"
        "## Axes\n\n"
        "The targets are derived when the slice starts.\n\n"
        "### S2 — appended when the slice starts\n\n"
        "Nothing derived yet.\n\n" + _DECISIONS
    )


def subsection_of_notes() -> str:
    """A reason table under a ``###`` subsection of a heading no template declares (#367).

    The enclosing heading places a table only when it IS a declared section, so this table
    stays ``not classified`` under its own subsection, as it did before the rule.
    """
    return (
        "# RFC: KEY-1 — a work item\n\n"
        "## Notes\n\n"
        "### Deviations\n\n"
        "| Item | Planned | Actual | Reason |\n|---|---|---|---|\n"
        "| the fixture | one file | two files | |\n"
    )
