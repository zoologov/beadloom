"""Application read facade over the infrastructure the presentation layer reads.

# beadloom:domain=application
# beadloom:feature=graph-reads

One responsibility: **expose the infrastructure reads the presentation layer
needs without leaking the infrastructure import**. The ``tui-no-direct-infra``
boundary forbids ``tui`` from importing :mod:`beadloom.infrastructure`, so the
TUI cannot call :mod:`beadloom.infrastructure.repository` directly. This thin
application-layer facade re-exports the repository's typed rows and delegates
each read, giving the TUI a layer-correct seam (service -> application ->
infrastructure) while keeping behavior identical.

Two read sources sit behind it, both of them things the dashboard displays: the
graph index (:mod:`~beadloom.infrastructure.repository`) and per-node git
activity (:mod:`~beadloom.infrastructure.git_activity`, added in BDL-UX #150,
when repairing the dead ``to:`` glob made the boundary rule fire on the TUI's
direct ``analyze_git_activity`` import).

One predicate travels with them: :func:`~beadloom.infrastructure.db.is_missing_table_error`,
the one definition of the database error a reader may answer with an empty population. The
TUI's sync provider asks it whether a failed check met an index older than the sync table or
a database it could not read (``beadloom-8rc9``), and may not import the module that holds it.

It is a pure pass-through (no orchestration, no business rules); every function
forwards to the matching infrastructure call.
"""

from __future__ import annotations

from beadloom.infrastructure.db import is_missing_table_error
from beadloom.infrastructure.git_activity import (
    NO_CHANGE_WORDS,
    GitActivity,
    analyze_git_activity,
    count_in_words,
)
from beadloom.infrastructure.repository import (
    EdgeRow,
    NodeRow,
    StaleCount,
    SymbolRow,
    count_docs,
    count_docs_for_ref,
    count_edges_touching,
    count_stale_pairs,
    get_all_edges,
    get_all_nodes,
    get_doc_ref_ids,
    get_docs_for_ref,
    get_incoming_edges,
    get_node,
    get_node_sources,
    get_node_with_source,
    get_nodes_by_kind,
    get_outgoing_edges,
    get_part_of_children,
    get_part_of_containers,
    get_source_paths,
    get_stale_pairs_for_ref,
    get_symbols_for_source,
    search_nodes_like,
    stale_node_refs,
)

__all__ = [
    "NO_CHANGE_WORDS",
    "EdgeRow",
    "GitActivity",
    "NodeRow",
    "StaleCount",
    "SymbolRow",
    "analyze_git_activity",
    "count_docs",
    "count_docs_for_ref",
    "count_edges_touching",
    "count_in_words",
    "count_stale_pairs",
    "get_all_edges",
    "get_all_nodes",
    "get_doc_ref_ids",
    "get_docs_for_ref",
    "get_incoming_edges",
    "get_node",
    "get_node_sources",
    "get_node_with_source",
    "get_nodes_by_kind",
    "get_outgoing_edges",
    "get_part_of_children",
    "get_part_of_containers",
    "get_source_paths",
    "get_stale_pairs_for_ref",
    "get_symbols_for_source",
    "is_missing_table_error",
    "search_nodes_like",
    "stale_node_refs",
]
