"""Context builder: BFS subgraph traversal + context bundle assembly."""

# beadloom:domain=context-oracle
# beadloom:component=context-builder

from __future__ import annotations

import json
from collections import deque
from typing import TYPE_CHECKING, Any

from beadloom.context_oracle.intent import select_intent
from beadloom.context_oracle.test_binding import describe_test_file_recognition, describe_unplaced
from beadloom.infrastructure.db import from_tests_column, get_meta
from beadloom.infrastructure.repository import count_test_files_by_placement, read_test_layout

if TYPE_CHECKING:
    import sqlite3

    from beadloom.context_oracle.intent import IntentReading


def estimate_tokens(text: str) -> int:
    """Estimate token count from text using a rough chars/4 heuristic.

    This is a simple approximation: most LLM tokenizers average ~4 characters
    per token for English prose.  Useful for ballpark context budget estimates.
    """
    return len(text) // 4


# Edge kinds ordered by traversal priority (lower = higher priority).
_EDGE_PRIORITY: dict[str, int] = {
    "part_of": 1,
    "touches_entity": 2,
    "uses": 3,
    "implements": 3,
    "depends_on": 4,
    "touches_code": 5,
}

# Default parameters.
DEFAULT_DEPTH = 2
DEFAULT_MAX_NODES = 20
DEFAULT_MAX_CHUNKS = 10

# Max Levenshtein suggestions to return.
_MAX_SUGGESTIONS = 5


def _levenshtein(s: str, t: str) -> int:
    """Compute the Levenshtein distance between two strings."""
    if len(s) < len(t):
        return _levenshtein(t, s)
    if len(t) == 0:
        return len(s)

    prev_row = list(range(len(t) + 1))
    for i, c_s in enumerate(s):
        curr_row = [i + 1]
        for j, c_t in enumerate(t):
            cost = 0 if c_s == c_t else 1
            curr_row.append(
                min(
                    curr_row[j] + 1,  # insert
                    prev_row[j + 1] + 1,  # delete
                    prev_row[j] + cost,  # replace
                )
            )
        prev_row = curr_row

    return prev_row[-1]


def suggest_ref_id(conn: sqlite3.Connection, ref_id: str) -> list[str]:
    """Suggest existing ref_ids similar to a missing one.

    Uses prefix matching (case-insensitive) as primary strategy,
    supplemented by Levenshtein distance for typo correction.
    Returns up to 5 suggestions sorted by relevance.
    """
    row = conn.execute("SELECT ref_id FROM nodes WHERE ref_id = ?", (ref_id,)).fetchone()
    if row is not None:
        return []

    all_ids = [r[0] for r in conn.execute("SELECT ref_id FROM nodes").fetchall()]
    if not all_ids:
        return []

    ref_lower = ref_id.lower()

    # Strategy 1: Prefix matches (case-insensitive).
    prefix_matches = [
        rid
        for rid in all_ids
        if rid.lower().startswith(ref_lower) or ref_lower.startswith(rid.lower())
    ]

    # Strategy 2: Levenshtein distance within threshold.
    scored = [(rid, _levenshtein(ref_id, rid)) for rid in all_ids]
    scored.sort(key=lambda x: x[1])
    max_dist = max(len(ref_id) // 2, 3)
    lev_matches = [rid for rid, dist in scored if dist <= max_dist]

    # Combine: prefix first, then Levenshtein, deduplicated.
    seen: set[str] = set()
    combined: list[str] = []
    for rid in prefix_matches + lev_matches:
        if rid not in seen:
            seen.add(rid)
            combined.append(rid)

    return combined[:_MAX_SUGGESTIONS]


def _edge_dict(row: sqlite3.Row) -> dict[str, Any]:
    """One edge as a bundle carries it: ``src``, ``dst``, ``kind``, and its origin.

    ``from_tests: True`` on an edge only tests import through (BDL-UX #338), and no
    such key on an edge from code, as the federation export writes it: a reader that
    shows test edges apart reads the attribute here instead of deriving it again.
    """
    edge: dict[str, Any] = {
        "src": row["src_ref_id"],
        "dst": row["dst_ref_id"],
        "kind": row["kind"],
    }
    if row["from_tests"]:
        edge["from_tests"] = True
    return edge


def read_all_edges(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Every edge of the index, each as :func:`_edge_dict` carries it."""
    from_tests = from_tests_column(conn)
    return [
        _edge_dict(row)
        for row in conn.execute(
            f"SELECT src_ref_id, dst_ref_id, kind, {from_tests} AS from_tests FROM edges"  # noqa: S608
        ).fetchall()
    ]


# beadloom:domain=context-oracle
def bfs_subgraph(
    conn: sqlite3.Connection,
    focus_ref_ids: list[str],
    depth: int = DEFAULT_DEPTH,
    max_nodes: int = DEFAULT_MAX_NODES,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """BFS traversal from focus nodes, expanding by edge priority.

    Returns (nodes, edges) where nodes are dicts with ref_id/kind/summary
    and edges are dicts with src/dst/kind, and ``from_tests: True`` on an edge
    only tests import through (:func:`_edge_dict`).
    """
    visited: set[str] = set()
    collected_nodes: list[dict[str, Any]] = []
    collected_edges: list[dict[str, Any]] = []
    from_tests = from_tests_column(conn, table_alias="e")

    # Seed with focus nodes.
    queue: deque[tuple[str, int]] = deque()
    for rid in focus_ref_ids:
        if rid not in visited and len(visited) < max_nodes:
            visited.add(rid)
            row = conn.execute(
                "SELECT ref_id, kind, summary FROM nodes WHERE ref_id = ?",
                (rid,),
            ).fetchone()
            if row is not None:
                collected_nodes.append(
                    {
                        "ref_id": row["ref_id"],
                        "kind": row["kind"],
                        "summary": row["summary"],
                    }
                )
                queue.append((rid, 0))

    while queue:
        current_id, current_depth = queue.popleft()
        if current_depth >= depth:
            continue

        # Gather neighbors from both outgoing and incoming edges:
        # (neighbor_id, the edge as the bundle carries it).
        neighbors: list[tuple[str, dict[str, Any]]] = []

        # Outgoing edges.
        for erow in conn.execute(
            f"SELECT e.src_ref_id, e.dst_ref_id, e.kind, {from_tests} AS from_tests "  # noqa: S608
            "FROM edges e WHERE e.src_ref_id = ?",
            (current_id,),
        ).fetchall():
            neighbors.append((erow["dst_ref_id"], _edge_dict(erow)))

        # Incoming edges.
        for erow in conn.execute(
            f"SELECT e.src_ref_id, e.dst_ref_id, e.kind, {from_tests} AS from_tests "  # noqa: S608
            "FROM edges e WHERE e.dst_ref_id = ?",
            (current_id,),
        ).fetchall():
            neighbors.append((erow["src_ref_id"], _edge_dict(erow)))

        # Sort by edge priority.
        neighbors.sort(key=lambda x: _EDGE_PRIORITY.get(str(x[1]["kind"]), 99))

        for neighbor_id, edge_dict in neighbors:
            # Record edge regardless of visit status.
            if edge_dict not in collected_edges:
                collected_edges.append(edge_dict)

            if neighbor_id in visited:
                continue
            if len(visited) >= max_nodes:
                break

            visited.add(neighbor_id)
            nrow = conn.execute(
                "SELECT ref_id, kind, summary FROM nodes WHERE ref_id = ?",
                (neighbor_id,),
            ).fetchone()
            if nrow is not None:
                collected_nodes.append(
                    {
                        "ref_id": nrow["ref_id"],
                        "kind": nrow["kind"],
                        "summary": nrow["summary"],
                    }
                )
                queue.append((neighbor_id, current_depth + 1))

    return collected_nodes, collected_edges


def collect_chunks(
    conn: sqlite3.Connection,
    ref_ids: set[str],
    max_chunks: int = DEFAULT_MAX_CHUNKS,
) -> list[dict[str, str]]:
    """Collect text chunks for nodes in the subgraph, ordered by section priority.

    Returns list of dicts with doc_path, section, heading, content.
    """
    if not ref_ids:
        return []

    placeholders = ",".join("?" for _ in ref_ids)
    rows = conn.execute(
        f"SELECT d.path AS doc_path, c.section, c.heading, c.content "  # noqa: S608
        f"FROM chunks c "
        f"JOIN docs d ON c.doc_id = d.id "
        f"WHERE d.ref_id IN ({placeholders}) "
        "ORDER BY "
        "  CASE c.section "
        "    WHEN 'spec' THEN 1 "
        "    WHEN 'invariants' THEN 2 "
        "    WHEN 'constraints' THEN 3 "
        "    WHEN 'api' THEN 4 "
        "    WHEN 'tests' THEN 5 "
        "    ELSE 6 "
        "  END, "
        "  c.chunk_index "
        f"LIMIT ?",
        (*ref_ids, max_chunks),
    ).fetchall()

    return [
        {
            "doc_path": r["doc_path"],
            "section": r["section"],
            "heading": r["heading"],
            "content": r["content"],
        }
        for r in rows
    ]


def _collect_code_symbols(
    conn: sqlite3.Connection,
    ref_ids: set[str],
) -> list[dict[str, Any]]:
    """Collect code symbols linked to subgraph nodes via annotations."""
    if not ref_ids:
        return []

    all_symbols: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    for row in conn.execute("SELECT * FROM code_symbols").fetchall():
        annotations: dict[str, str] = json.loads(row["annotations"])
        for _key, val in annotations.items():
            if val in ref_ids:
                key = (row["file_path"], row["symbol_name"])
                if key not in seen:
                    seen.add(key)
                    all_symbols.append(
                        {
                            "file_path": row["file_path"],
                            "symbol_name": row["symbol_name"],
                            "kind": row["kind"],
                            "line_start": row["line_start"],
                            "line_end": row["line_end"],
                        }
                    )
                break

    return all_symbols


def _matcher_applies(
    matcher_data: dict[str, str],
    ref_ids: set[str],
    conn: sqlite3.Connection,
) -> bool:
    """Check if a matcher could match any node in the given ref_ids."""
    matcher_ref_id = matcher_data.get("ref_id")
    matcher_kind = matcher_data.get("kind")

    for ref_id in ref_ids:
        row = conn.execute("SELECT kind FROM nodes WHERE ref_id = ?", (ref_id,)).fetchone()
        if row is None:
            continue
        node_kind: str = row[0]

        # AND logic: all specified fields must match.
        if matcher_ref_id is not None and matcher_ref_id != ref_id:
            continue
        if matcher_kind is not None and matcher_kind != node_kind:
            continue
        return True
    return False


def _collect_constraints(
    conn: sqlite3.Connection,
    ref_ids: set[str],
) -> list[dict[str, Any]]:
    """Collect architecture rules that apply to nodes in the subgraph.

    Loads rules from the ``rules`` table and filters to those relevant
    to the given set of ref_ids (i.e., rule matchers that could match
    any node in the subgraph).
    """
    rows = conn.execute(
        "SELECT name, description, rule_type, rule_json FROM rules WHERE enabled = 1"
    ).fetchall()

    constraints: list[dict[str, Any]] = []
    for row in rows:
        rule_name: str = row["name"]
        rule_desc: str = row["description"]
        rule_type: str = row["rule_type"]
        rule_json: dict[str, Any] = json.loads(row["rule_json"])

        relevant = False
        if rule_type == "deny":
            from_matcher: dict[str, str] = rule_json.get("from", {})
            to_matcher: dict[str, str] = rule_json.get("to", {})
            if _matcher_applies(from_matcher, ref_ids, conn) or _matcher_applies(
                to_matcher, ref_ids, conn
            ):
                relevant = True
        elif rule_type == "require":
            for_matcher: dict[str, str] = rule_json.get("for", {})
            if _matcher_applies(for_matcher, ref_ids, conn):
                relevant = True

        if relevant:
            constraints.append(
                {
                    "rule": rule_name,
                    "description": rule_desc,
                    "type": rule_type,
                    "definition": rule_json,
                }
            )

    return constraints


def _check_sync_status(
    conn: sqlite3.Connection,
    ref_ids: set[str],
) -> list[dict[str, str]]:
    """Check sync_state for stale doc↔code pairs within the subgraph."""
    if not ref_ids:
        return []

    placeholders = ",".join("?" for _ in ref_ids)
    rows = conn.execute(
        f"SELECT doc_path, code_path, status FROM sync_state "  # noqa: S608
        f"WHERE ref_id IN ({placeholders}) AND status = 'stale'",
        tuple(ref_ids),
    ).fetchall()

    return [{"doc_path": r["doc_path"], "code_path": r["code_path"]} for r in rows]


def build_context(
    conn: sqlite3.Connection,
    ref_ids: list[str],
    *,
    depth: int = DEFAULT_DEPTH,
    max_nodes: int = DEFAULT_MAX_NODES,
    max_chunks: int = DEFAULT_MAX_CHUNKS,
    intent: IntentReading | None = None,
) -> dict[str, Any]:
    """Build a full context bundle for the given focus ref_ids.

    Parameters
    ----------
    conn:
        Open SQLite connection.
    ref_ids:
        One or more focus ref_ids.
    depth:
        BFS traversal depth (default 2).
    max_nodes:
        Maximum nodes in subgraph (default 20).
    max_chunks:
        Maximum text chunks in bundle (default 10).
    intent:
        A read of the project's TO-BE space, or ``None`` when the caller did not
        read it.  ``None`` is reported as *not checked* rather than as an
        absence of intent — this builder takes no filesystem and no project
        root, so it cannot read the space itself and must not pretend the
        question was asked.

    Returns
    -------
    dict
        Context bundle in the format specified by RFC section 4.5.

    Raises
    ------
    LookupError
        If any focus ref_id is not found (with Levenshtein suggestions).
    """
    # Step 1: Validate focus nodes exist.
    for rid in ref_ids:
        row = conn.execute("SELECT ref_id FROM nodes WHERE ref_id = ?", (rid,)).fetchone()
        if row is None:
            suggestions = suggest_ref_id(conn, rid)
            msg = f'"{rid}" not found.'
            if suggestions:
                msg += f" Did you mean: {', '.join(suggestions)}?"
            raise LookupError(msg)

    # Step 2: BFS subgraph expansion.
    nodes, edges = bfs_subgraph(conn, ref_ids, depth=depth, max_nodes=max_nodes)
    subgraph_ref_ids = {n["ref_id"] for n in nodes}

    # Step 3: Collect chunks.
    text_chunks = collect_chunks(conn, subgraph_ref_ids, max_chunks=max_chunks)

    # Step 4: Collect code symbols.
    code_symbols = _collect_code_symbols(conn, subgraph_ref_ids)

    # Step 5: Build focus info (first ref_id).
    focus_node = conn.execute(
        "SELECT ref_id, kind, summary, extra FROM nodes WHERE ref_id = ?",
        (ref_ids[0],),
    ).fetchone()

    # Step 6: Check sync status.
    stale_docs = _check_sync_status(conn, subgraph_ref_ids)

    # Step 7: Extract links from focus node's extra field.
    focus_extra_raw: str = str(focus_node["extra"]) if focus_node["extra"] else "{}"
    focus_extra: dict[str, Any] = json.loads(focus_extra_raw) if focus_extra_raw else {}
    focus_links: list[dict[str, str]] = focus_extra.get("links", [])

    # Step 8: Collect architecture constraints.
    constraints = _collect_constraints(conn, subgraph_ref_ids)

    # Step 9: Check stale index warning.
    last_reindex = get_meta(conn, "last_reindex_at")
    warning: str | None = None
    # Warning is set externally when file mtimes are newer than last_reindex_at.
    # This module only checks meta; CLI layer handles mtime comparison.
    _ = last_reindex  # Used by CLI layer for mtime comparison.

    # Step 10: The focus node's tests, from the binding the reindex wrote into its
    # extra, and how the project's test files were placed: "0 tests" reads
    # differently when most of the suite is not laid out yet (BDL-074 C2).
    # The unplaced sentence names the folders of the layout the reindex recorded
    # (BDL-074 G2), so it is stated here, where the index is open.
    # Which files count as tests is stated every time (``beadloom-2mj3.15``): a
    # count of bound files is a count of the files the patterns matched.
    tests_info: dict[str, Any] | None = focus_extra.get("tests")
    test_placements = count_test_files_by_placement(conn)
    test_layout = read_test_layout(conn)
    test_unplaced = describe_unplaced(test_placements, test_layout)
    test_recognition = (
        describe_test_file_recognition(test_layout) if test_layout is not None else None
    )

    # Step 11: Extract git activity from focus node's extra.
    activity_info: dict[str, Any] | None = focus_extra.get("activity")

    # Step 12: Extract API routes from focus node's extra.
    routes_info: list[dict[str, Any]] = focus_extra.get("routes", [])

    focus_dict: dict[str, Any] = {
        "ref_id": focus_node["ref_id"],
        "kind": focus_node["kind"],
        "summary": focus_node["summary"],
    }
    if focus_links:
        focus_dict["links"] = focus_links
    if activity_info:
        focus_dict["activity"] = activity_info

    # Step 13: The recorded intent for the FOCUS nodes only.  The version stays
    # 2: the key is additive and no existing key changes meaning, and a consumer
    # asking whether a bundle carries intent reads `intent.status`, which
    # answers more precisely than a version bump would.
    return {
        "version": 2,
        "focus": focus_dict,
        "graph": {
            "nodes": nodes,
            "edges": edges,
        },
        "text_chunks": text_chunks,
        "code_symbols": code_symbols,
        "sync_status": {
            "stale_docs": stale_docs,
            "last_reindex": last_reindex,
        },
        "constraints": constraints,
        "intent": select_intent(intent, ref_ids),
        "routes": routes_info,
        "tests": tests_info,
        "test_placements": test_placements,
        "test_unplaced": test_unplaced,
        "test_recognition": test_recognition,
        "warning": warning,
    }
