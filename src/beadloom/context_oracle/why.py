"""Impact analysis: bidirectional BFS from a target node."""

# beadloom:domain=context-oracle
# beadloom:feature=why

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.context_oracle.builder import suggest_ref_id
from beadloom.infrastructure.db import from_tests_column
from beadloom.infrastructure.repository import StaleCount, count_stale_pairs

if TYPE_CHECKING:
    import sqlite3

    from rich.console import Console
    from rich.tree import Tree


#: The edge a tree node is reached through: its kind, and whether only tests import
#: through it (BDL-UX #338).
_Edge = tuple[str, bool]


@dataclass(frozen=True)
class NodeInfo:
    """Basic node information."""

    ref_id: str
    kind: str
    summary: str


@dataclass(frozen=True)
class TreeNode:
    """Recursive tree node for upstream/downstream display."""

    ref_id: str
    kind: str
    summary: str
    edge_kind: str
    children: tuple[TreeNode, ...] = ()
    #: Whether the edge this node is reached through comes from tests only
    #: (BDL-UX #338), read from ``edges.from_tests``.
    edge_from_tests: bool = False


@dataclass(frozen=True)
class ImpactSummary:
    """Aggregated impact metrics."""

    downstream_direct: int
    downstream_transitive: int
    doc_coverage: float  # percentage 0-100
    #: Stale doc-code PAIRS among the dependents, carrying the noun for that
    #: number: one document over three code files is three of them, and this
    #: figure travelled to two renderers as "Stale docs" before BDL-069
    #: `beadloom-rqma.5` (its JSON key ``stale_count`` is unchanged).
    stale: StaleCount


@dataclass(frozen=True)
class WhyResult:
    """Complete result of impact analysis."""

    node: NodeInfo
    upstream: tuple[TreeNode, ...]
    downstream: tuple[TreeNode, ...]
    impact: ImpactSummary


@dataclass(frozen=True)
class FromTestsEdge:
    """An edge a ``why`` tree reaches a node through, when only tests import through it.

    Named in the direction the edge points, whichever tree reached it: an upstream node
    is the edge's target, a downstream node its source (BDL-UX #338,
    ``beadloom-ba9w.31``).
    """

    src: str
    dst: str
    kind: str


#: What a tree line adds to its edge's kind when only tests import through the edge.
FROM_TESTS_MARK = ", from tests"

#: The heading the test edges of the trees are listed under, and the summary's label.
TEST_EDGES_HEADING = "Test edges"


def _collect_test_edges(
    parent: str,
    trees: tuple[TreeNode, ...],
    *,
    upstream: bool,
    found: dict[FromTestsEdge, None],
) -> None:
    for tnode in trees:
        if tnode.edge_from_tests:
            src, dst = (parent, tnode.ref_id) if upstream else (tnode.ref_id, parent)
            found.setdefault(FromTestsEdge(src=src, dst=dst, kind=tnode.edge_kind), None)
        _collect_test_edges(tnode.ref_id, tnode.children, upstream=upstream, found=found)


def tree_test_edges(result: WhyResult) -> tuple[FromTestsEdge, ...]:
    """The edges from tests the trees of *result* reach their nodes through, each once.

    Upstream first, then downstream, in tree order. An edge both trees reach, which a
    cycle through the node makes possible, is one edge and is named once.
    """
    found: dict[FromTestsEdge, None] = {}
    root = result.node.ref_id
    _collect_test_edges(root, result.upstream, upstream=True, found=found)
    _collect_test_edges(root, result.downstream, upstream=False, found=found)
    return tuple(found)


def _edge_label(tnode: TreeNode) -> str:
    """The edge a tree line names: its kind, marked when only tests import through it."""
    return f"{tnode.edge_kind}{FROM_TESTS_MARK}" if tnode.edge_from_tests else tnode.edge_kind


def _describe_edge(edge: FromTestsEdge) -> str:
    return f"{edge.src} —[{edge.kind}]→ {edge.dst}"


def _build_tree(
    conn: sqlite3.Connection,
    start_ref_id: str,
    direction: str,
    depth: int,
    max_nodes: int,
) -> tuple[TreeNode, ...]:
    """Build a recursive tree via BFS in the given direction.

    Parameters
    ----------
    conn:
        Open SQLite connection.
    start_ref_id:
        The node to start traversal from (NOT included in the tree).
    direction:
        "upstream" — follow outgoing edges (src_ref_id = current).
        "downstream" — follow incoming edges (dst_ref_id = current).
    depth:
        Maximum traversal depth.
    max_nodes:
        Maximum total nodes to include.

    Returns a tuple of top-level TreeNode entries.
    """
    if depth <= 0:
        return ()

    visited: set[str] = {start_ref_id}
    node_count = 0

    # BFS queue: (current_ref_id, current_depth)
    queue: deque[tuple[str, int]] = deque()

    # Children map: parent_ref_id -> list of (child_ref_id, the edge reaching it)
    children_map: dict[str, list[tuple[str, _Edge]]] = {}
    # Node info cache
    node_cache: dict[str, tuple[str, str]] = {}  # ref_id -> (kind, summary)

    # Seed the queue with immediate neighbors
    neighbors = _get_neighbors(conn, start_ref_id, direction)
    for neighbor_id, edge in neighbors:
        if neighbor_id not in visited and node_count < max_nodes:
            visited.add(neighbor_id)
            node_count += 1
            queue.append((neighbor_id, 1))
            children_map.setdefault(start_ref_id, []).append((neighbor_id, edge))
            _cache_node(conn, neighbor_id, node_cache)

    # BFS expansion
    while queue:
        current_id, current_depth = queue.popleft()
        if current_depth >= depth:
            continue
        if node_count >= max_nodes:
            break

        next_neighbors = _get_neighbors(conn, current_id, direction)
        for neighbor_id, edge in next_neighbors:
            if neighbor_id in visited:
                continue
            if node_count >= max_nodes:
                break
            visited.add(neighbor_id)
            node_count += 1
            queue.append((neighbor_id, current_depth + 1))
            children_map.setdefault(current_id, []).append((neighbor_id, edge))
            _cache_node(conn, neighbor_id, node_cache)

    # Build tree recursively from children_map
    def _build(parent_id: str) -> tuple[TreeNode, ...]:
        child_list = children_map.get(parent_id, [])
        result: list[TreeNode] = []
        for child_id, (edge_kind, edge_from_tests) in child_list:
            kind, summary = node_cache.get(child_id, ("", ""))
            result.append(
                TreeNode(
                    ref_id=child_id,
                    kind=kind,
                    summary=summary,
                    edge_kind=edge_kind,
                    children=_build(child_id),
                    edge_from_tests=edge_from_tests,
                )
            )
        return tuple(result)

    return _build(start_ref_id)


def _get_neighbors(
    conn: sqlite3.Connection,
    ref_id: str,
    direction: str,
) -> list[tuple[str, _Edge]]:
    """Get neighbors in the given direction.

    Returns list of (neighbor_ref_id, (edge_kind, edge_from_tests)).
    """
    from_tests = from_tests_column(conn)
    # Outgoing edges upstream (this node depends on / uses something), incoming
    # edges downstream (something depends on this node).
    upstream = direction == "upstream"
    near, far = ("src_ref_id", "dst_ref_id") if upstream else ("dst_ref_id", "src_ref_id")
    rows = conn.execute(
        f"SELECT {far} AS neighbor, kind, {from_tests} AS from_tests "  # noqa: S608
        f"FROM edges WHERE {near} = ?",
        (ref_id,),
    ).fetchall()
    return [(row["neighbor"], (row["kind"], bool(row["from_tests"]))) for row in rows]


def _cache_node(
    conn: sqlite3.Connection,
    ref_id: str,
    cache: dict[str, tuple[str, str]],
) -> None:
    """Fetch and cache node kind/summary."""
    if ref_id in cache:
        return
    row = conn.execute(
        "SELECT kind, summary FROM nodes WHERE ref_id = ?",
        (ref_id,),
    ).fetchone()
    if row is not None:
        cache[ref_id] = (row["kind"], row["summary"])
    else:
        cache[ref_id] = ("", "")


def _count_tree_nodes(trees: tuple[TreeNode, ...], depth: int = 0) -> tuple[int, int]:
    """Count direct (depth 1) and transitive (depth > 1) nodes.

    Returns (direct_count, transitive_count).
    """
    direct = 0
    transitive = 0
    for node in trees:
        if depth == 0:
            direct += 1
        else:
            transitive += 1
        child_d, child_t = _count_tree_nodes(node.children, depth + 1)
        direct += child_d
        transitive += child_t
    return direct, transitive


def _collect_all_refs(trees: tuple[TreeNode, ...]) -> set[str]:
    """Recursively collect all ref_ids from a tree tuple."""
    refs: set[str] = set()
    for node in trees:
        refs.add(node.ref_id)
        refs.update(_collect_all_refs(node.children))
    return refs


def _compute_doc_coverage(
    conn: sqlite3.Connection,
    downstream_refs: set[str],
) -> float:
    """Compute % of downstream nodes that have at least one doc."""
    if not downstream_refs:
        return 100.0

    placeholders = ",".join("?" for _ in downstream_refs)
    row = conn.execute(
        f"SELECT COUNT(DISTINCT ref_id) FROM docs "  # noqa: S608
        f"WHERE ref_id IN ({placeholders})",
        tuple(downstream_refs),
    ).fetchone()
    covered = int(row[0])
    return covered / len(downstream_refs) * 100


def analyze_node(
    conn: sqlite3.Connection,
    ref_id: str,
    depth: int = 3,
    max_nodes: int = 50,
    *,
    reverse: bool = False,
) -> WhyResult:
    """Perform impact analysis on a node.

    Parameters
    ----------
    conn:
        Open SQLite connection with beadloom schema.
    ref_id:
        The node to analyze.
    depth:
        Maximum BFS traversal depth (default 3).
    max_nodes:
        Maximum nodes per direction to prevent explosion (default 50).
    reverse:
        When True, emphasize upstream (what this node depends on) with
        deeper traversal. Upstream gets ``depth`` and downstream gets
        ``max(depth // 2, 1)``. Default behaviour shows both directions
        with equal depth.

    Returns
    -------
    WhyResult
        Complete impact analysis result.

    Raises
    ------
    LookupError
        If ref_id does not exist (with suggestions).
    """
    # Validate node exists
    row = conn.execute(
        "SELECT ref_id, kind, summary FROM nodes WHERE ref_id = ?",
        (ref_id,),
    ).fetchone()
    if row is None:
        suggestions = suggest_ref_id(conn, ref_id)
        msg = f'"{ref_id}" not found.'
        if suggestions:
            msg += f" Did you mean: {', '.join(suggestions)}?"
        raise LookupError(msg)

    node = NodeInfo(ref_id=row["ref_id"], kind=row["kind"], summary=row["summary"])

    # Compute asymmetric depths when reverse mode is active.
    upstream_depth = depth
    downstream_depth = max(depth // 2, 1) if reverse else depth

    # Build upstream tree (outgoing edges: what this node depends on)
    upstream = _build_tree(conn, ref_id, "upstream", upstream_depth, max_nodes)

    # Build downstream tree (incoming edges: what depends on this node)
    downstream = _build_tree(conn, ref_id, "downstream", downstream_depth, max_nodes)

    # Compute impact summary
    direct, transitive = _count_tree_nodes(downstream)
    downstream_refs = _collect_all_refs(downstream)
    doc_coverage = _compute_doc_coverage(conn, downstream_refs)
    stale = count_stale_pairs(conn, downstream_refs)

    impact = ImpactSummary(
        downstream_direct=direct,
        downstream_transitive=transitive,
        doc_coverage=doc_coverage,
        stale=stale,
    )

    return WhyResult(
        node=node,
        upstream=upstream,
        downstream=downstream,
        impact=impact,
    )


def _render_tree(
    tree_nodes: tuple[TreeNode, ...],
    parent: Tree,
) -> None:
    """Recursively add TreeNode entries to a Rich Tree.

    The graph's own text is escaped before Rich reads the label as markup: the
    edge kind in ``--[part_of]--`` is bracketed, and Rich took it for a style tag
    and printed ``----`` on every edge (``beadloom-2mj3.19``).
    """
    from rich.markup import escape

    for tnode in tree_nodes:
        edge = escape(f"--[{_edge_label(tnode)}]--")
        label = f"[bold]{escape(tnode.ref_id)}[/] ({escape(tnode.kind)}) [dim]{edge}[/]"
        if tnode.summary:
            label += f" {escape(tnode.summary)}"
        child = parent.add(label)
        _render_tree(tnode.children, child)


def render_why(result: WhyResult, console: Console) -> None:
    """Render a WhyResult using Rich panels and trees.

    Parameters
    ----------
    result:
        The impact analysis result.
    console:
        Rich Console instance for output.
    """
    from rich.markup import escape
    from rich.panel import Panel
    from rich.tree import Tree

    # Header panel
    node = result.node
    header = f"[bold]{escape(node.ref_id)}[/] ({escape(node.kind)})\n{escape(node.summary)}"
    console.print(Panel(header, title="Impact Analysis", border_style="blue"))

    # Upstream tree
    if result.upstream:
        up_tree = Tree("[bold cyan]Upstream (dependencies)[/]")
        _render_tree(result.upstream, up_tree)
        console.print(up_tree)
    else:
        console.print("[dim]No upstream dependencies.[/]")

    console.print()

    # Downstream tree
    if result.downstream:
        down_tree = Tree("[bold green]Downstream (dependents)[/]")
        _render_tree(result.downstream, down_tree)
        console.print(down_tree)
    else:
        console.print("[dim]No downstream dependents.[/]")

    console.print()

    # The edges from tests, under a heading of their own, only when one exists.
    test_edges = tree_test_edges(result)
    if test_edges:
        test_tree = Tree(f"[bold magenta]{TEST_EDGES_HEADING}[/]")
        for test_edge in test_edges:
            test_tree.add(escape(_describe_edge(test_edge)))
        console.print(test_tree)
        console.print()

    # Impact summary panel. The stale row's name is the count's own label, so the
    # number and the word for it cannot drift apart; the
    # column is padded rather than spaced by hand for the same reason.
    stale_label = f"{result.impact.stale.label.capitalize()}:"
    impact_lines = [
        f"Direct dependents:     {result.impact.downstream_direct}",
        f"Transitive dependents: {result.impact.downstream_transitive}",
        f"Doc coverage:          {result.impact.doc_coverage:.0f}%",
        f"{stale_label:<23}{result.impact.stale.count}",
        f"{TEST_EDGES_HEADING + ':':<23}{len(test_edges)}",
    ]
    console.print(
        Panel(
            "\n".join(impact_lines),
            title="Impact Summary",
            border_style="yellow",
        )
    )


def _render_plain_tree(
    tree_nodes: tuple[TreeNode, ...],
    prefix: str = "",
    is_last_group: bool = True,
) -> list[str]:
    """Recursively render TreeNode entries as plain-text tree lines.

    Uses box-drawing characters for indentation.
    """
    lines: list[str] = []
    for i, tnode in enumerate(tree_nodes):
        is_last = i == len(tree_nodes) - 1
        connector = "\u2514\u2500\u2500 " if is_last else "\u251c\u2500\u2500 "
        label = f"{tnode.ref_id} ({tnode.kind}) [{_edge_label(tnode)}]"
        if tnode.summary:
            label += f" {tnode.summary}"
        lines.append(f"{prefix}{connector}{label}")
        child_prefix = prefix + ("    " if is_last else "\u2502   ")
        lines.extend(_render_plain_tree(tnode.children, child_prefix))
    return lines


def render_why_tree(result: WhyResult) -> str:
    """Render a WhyResult as a plain-text dependency tree.

    This format is suitable for CI/piping — no Rich markup, no panels,
    just simple indented text with box-drawing characters.

    Parameters
    ----------
    result:
        The impact analysis result.

    Returns
    -------
    str
        Plain-text tree representation.
    """
    lines: list[str] = []
    lines.append(f"{result.node.ref_id} ({result.node.kind})")
    if result.node.summary:
        lines.append(f"  {result.node.summary}")
    lines.append("")

    if result.upstream:
        lines.append("Upstream (dependencies):")
        lines.extend(_render_plain_tree(result.upstream))
    else:
        lines.append("No upstream dependencies.")
    lines.append("")

    if result.downstream:
        lines.append("Downstream (dependents):")
        lines.extend(_render_plain_tree(result.downstream))
    else:
        lines.append("No downstream dependents.")
    lines.append("")

    test_edges = tree_test_edges(result)
    if test_edges:
        lines.append(f"{TEST_EDGES_HEADING}:")
        lines.extend(f"  - {_describe_edge(test_edge)}" for test_edge in test_edges)
        lines.append("")

    lines.append("Impact Summary:")
    lines.append(f"  Direct dependents:     {result.impact.downstream_direct}")
    lines.append(f"  Transitive dependents: {result.impact.downstream_transitive}")
    lines.append(f"  Doc coverage:          {result.impact.doc_coverage:.0f}%")
    stale_label = f"{result.impact.stale.label.capitalize()}:"
    lines.append(f"  {stale_label:<23}{result.impact.stale.count}")
    lines.append(f"  {TEST_EDGES_HEADING + ':':<23}{len(test_edges)}")

    return "\n".join(lines)


def _tree_node_to_dict(tnode: TreeNode) -> dict[str, object]:
    """Convert a TreeNode to a JSON-compatible dict."""
    return {
        "ref_id": tnode.ref_id,
        "kind": tnode.kind,
        "summary": tnode.summary,
        "edge_kind": tnode.edge_kind,
        **({"edge_from_tests": True} if tnode.edge_from_tests else {}),
        "children": [_tree_node_to_dict(child) for child in tnode.children],
    }


def result_to_dict(result: WhyResult) -> dict[str, object]:
    """Serialize a WhyResult to a JSON-compatible dict.

    Parameters
    ----------
    result:
        The impact analysis result.

    Returns
    -------
    dict
        JSON-serializable dictionary.
    """
    return {
        "node": {
            "ref_id": result.node.ref_id,
            "kind": result.node.kind,
            "summary": result.node.summary,
        },
        "upstream": [_tree_node_to_dict(t) for t in result.upstream],
        "downstream": [_tree_node_to_dict(t) for t in result.downstream],
        "impact": {
            "downstream_direct": result.impact.downstream_direct,
            "downstream_transitive": result.impact.downstream_transitive,
            "doc_coverage": result.impact.doc_coverage,
            "stale_count": result.impact.stale.count,
            # The edges from tests the trees reach through, zero included: the
            # population the text prints under its Impact Summary.
            "test_edges": len(tree_test_edges(result)),
        },
    }
