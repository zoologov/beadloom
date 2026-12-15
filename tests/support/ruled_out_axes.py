"""Work-item documents whose ``## Axes`` tables rule one node out (BDL-UX #369).

The shape that repeated the axis names on BDL-083's RFC at ``33a7a183``: two tables, each
ruling ``axes-section`` out by a ``callers`` and a ``branches`` row. Shared by the scope-check
scenario and its unit tests, so both read the same document.
"""

from __future__ import annotations

_HEADER = "| Axis | Node | Sites | Owns unread | In scope | Why |\n|---|---|---|---|---|---|\n"

#: The node every document below rules out, the path it owns, and its bounded context.
RULED_OUT = "axes-section"
RULED_OUT_PATH = "src/beadloom/doc_sync/axes_section.py"
CONTEXT = "doc-sync"


def _block(target: str) -> str:
    return (
        f"### `{target}`\n\n"
        f"> **Derived by:** `beadloom impact {target}` over `src/pkg`\n"
        "> **Seed:** `none`, under rule `reaches-an-effect-sink`\n"
        "> **Unresolved:** none\n\n"
    )


def _ruling_rows() -> str:
    return (
        "| callers | sync-check | 1 — `src/pkg/one.py:3` | none | yes | the work site |\n"
        f"| callers | {RULED_OUT} | 1 — `{RULED_OUT_PATH}:247` | none | no | a caller only |\n"
        f"| branches | {RULED_OUT} | `_row`: 1 branch(es) | none | no | an unchanged seat |\n"
    )


def ruled_out_by_two_tables() -> str:
    """Two subsections, one table each, each ruling the node out by `callers` and `branches`."""
    return (
        "# RFC: KEY-1 — a work item\n\n"
        "## Axes\n\n"
        + _block("src/pkg/one.py")
        + _HEADER
        + _ruling_rows()
        + "\n"
        + _block("src/pkg/two.py")
        + _HEADER
        + _ruling_rows()
    )


def ruled_out_by_one_row() -> str:
    """A flat section of one table, ruling the node out by one ``co-writers`` row."""
    return (
        "# RFC: KEY-1 — a work item\n\n"
        "## Axes\n\n"
        "> **Derived by:** `beadloom impact src/pkg/one.py` over `src/pkg`\n"
        "> **Seed:** `none`, under rule `reaches-an-effect-sink`\n"
        "> **Unresolved:** none\n\n"
        + _HEADER
        + "| callers | sync-check | 1 — `src/pkg/one.py:3` | none | yes | the work site |\n"
        + f"| co-writers | {RULED_OUT} | 2 — `{RULED_OUT_PATH}:40` | none | no | read only |\n"
    )
