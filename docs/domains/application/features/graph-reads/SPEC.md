# Graph Reads

The application read facade over the infrastructure graph-index repository.

**Source:** `src/beadloom/application/graph_reads.py`

---

## Specification

### Purpose

Expose the graph-index reads the presentation layer needs **without leaking the
infrastructure import**. The `tui-no-direct-infra` architecture boundary forbids
`tui` from importing `beadloom.infrastructure`, so the TUI cannot call
`beadloom.infrastructure.repository` directly. This thin application-layer facade
re-exports the repository's typed rows and delegates each read, giving the TUI a
layer-correct seam (`service -> application -> infrastructure`) while keeping
behavior identical.

### Surface

`graph_reads` re-exports the repository's typed rows (`NodeRow`, `EdgeRow`,
`SymbolRow`) and the read functions the TUI uses:

- Nodes: `get_all_nodes`, `get_node`, `get_node_with_source`,
  `get_nodes_by_kind`, `get_source_paths`, `get_node_sources`.
- Edges: `get_all_edges`, `get_part_of_children`, `get_part_of_containers`,
  `get_outgoing_edges`, `get_incoming_edges`, `count_edges_touching`.
  `get_part_of_containers` (BDL-078) lets the TUI roll a box's activity up as the reindex does.
  The rows of `get_all_edges` carry `from_tests` (BDL-UX #371), so the TUI shows an edge only
  tests import through apart from a code edge, as every other reader does.
- Docs: `get_doc_ref_ids`, `count_docs`, `count_docs_for_ref`,
  `get_docs_for_ref`.
- Sync: `get_stale_pairs_for_ref`, `count_stale_pairs`, `stale_node_refs`, and
  the `StaleCount` value the last two return. The TUI status bar and the
  sync-check notification build their sentence from `StaleCount.of_pairs(n)`
  through this facade, so the word they print is the word the Gate and the site
  dashboard print (BDL-069 `beadloom-rqma.5`).
- Database errors: `is_missing_table_error`, from `infrastructure/db.py` (`beadloom-8rc9`).
  The TUI's sync provider asks it whether a failed sync check met an index older than the
  sync table, the one error it reads as no pair, or an error it shows instead of a count.
- Symbols: `get_symbols_for_source`.
- Search fallback: `search_nodes_like`.
- Activity: `analyze_git_activity`, `GitActivity` (since BDL-UX #172), and since BDL-078
  `beadloom-btkd.18` `NO_CHANGE_WORDS` and `count_in_words`, from
  `infrastructure/git_activity.py`, so the TUI words a level (`no change in 30 days`, `1 line`)
  as `ctx` and the node card do.

### Behavior

A pure pass-through: no orchestration and no business rules. Every function
forwards to the matching infrastructure call (`repository`, `git_activity`, `db`) with the
same arguments and return type.

> Feature doc (BDL-059 S2 / #122). Surface verified against `graph_reads.py`.
