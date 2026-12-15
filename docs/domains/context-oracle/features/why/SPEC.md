# Why (Impact Analysis)

Bidirectional BFS impact analysis for an architecture graph node -- shows upstream dependencies and downstream dependents with aggregated impact metrics.

Source: `src/beadloom/context_oracle/why.py`

## Specification

### Purpose

Given a `ref_id`, the `why` feature answers: "What does this node depend on, what depends on it, and what is the blast radius of a change?" It builds two trees (upstream and downstream) via BFS traversal of the edges table, then computes impact metrics including documentation coverage and stale-doc count for the downstream subgraph.

### Data Structures

#### NodeInfo (frozen dataclass)

Basic information about the analyzed node.

| Field | Type | Description |
|-------|------|-------------|
| `ref_id` | `str` | Node identifier |
| `kind` | `str` | Node kind (domain, feature, service, entity, adr) |
| `summary` | `str` | Node summary text |

#### TreeNode (frozen dataclass)

Recursive tree structure representing one node in the upstream or downstream tree.

| Field | Type | Description |
|-------|------|-------------|
| `ref_id` | `str` | Node identifier |
| `kind` | `str` | Node kind |
| `summary` | `str` | Node summary |
| `edge_kind` | `str` | Edge type connecting this node to its parent in the tree |
| `children` | `tuple[TreeNode, ...]` | Child nodes (default `()`) |
| `edge_from_tests` | `bool` | Whether the edge connecting this node to its parent comes from tests only (`edges.from_tests`, BDL-UX #338); default `False` |

#### ImpactSummary (frozen dataclass)

Aggregated impact metrics computed from the downstream tree.

| Field | Type | Description |
|-------|------|-------------|
| `downstream_direct` | `int` | Number of direct dependents (depth 0 in `_count_tree_nodes`) |
| `downstream_transitive` | `int` | Number of transitive dependents (depth > 0) |
| `doc_coverage` | `float` | Percentage (0--100) of downstream nodes with at least one document |
| `stale` | `StaleCount` | Stale doc-code PAIRS among the downstream nodes, recorded in the index, with the name for that number (`stale.count`, `stale.noun`, `stale.label`); serialised under the JSON key `stale_count` |

#### WhyResult (frozen dataclass)

Complete result of the impact analysis.

| Field | Type | Description |
|-------|------|-------------|
| `node` | `NodeInfo` | The analyzed node |
| `upstream` | `tuple[TreeNode, ...]` | Upstream dependency tree (top-level children) |
| `downstream` | `tuple[TreeNode, ...]` | Downstream dependent tree (top-level children) |
| `impact` | `ImpactSummary` | Aggregated impact metrics |

### Core Algorithm: `analyze_node`

```python
def analyze_node(
    conn: sqlite3.Connection,
    ref_id: str,
    depth: int = 3,
    max_nodes: int = 50,
) -> WhyResult
```

Steps:

1. **Validate node existence.** Query `nodes` table for `ref_id`. If not found, call `suggest_ref_id(conn, ref_id)` and raise `LookupError` with the message `'"<ref_id>" not found. Did you mean: <suggestions>?'`.
2. **Build upstream tree.** Call `_build_tree(conn, ref_id, "upstream", depth, max_nodes)`. Upstream follows outgoing edges (`src_ref_id = current` in the `edges` table) -- these are the things the node depends on.
3. **Build downstream tree.** Call `_build_tree(conn, ref_id, "downstream", depth, max_nodes)`. Downstream follows incoming edges (`dst_ref_id = current`) -- these are the things that depend on the node.
4. **Count direct vs. transitive.** Apply `_count_tree_nodes(downstream)` to partition dependents by tree depth.
5. **Collect downstream refs.** Apply `_collect_all_refs(downstream)` to get all `ref_id` values in the downstream tree.
6. **Compute doc coverage.** `_compute_doc_coverage(conn, downstream_refs)` returns the percentage of downstream nodes with at least one row in the `docs` table. Returns `100.0` if the set is empty.
7. **Count stale pairs.** `count_stale_pairs(conn, downstream_refs)` (the shared reader in `infrastructure/repository.py`) counts rows in `sync_state` where `status = 'stale'` for any downstream `ref_id`. A row is a doc-code PAIR, so one document over three code files is three of them, and the returned `StaleCount` carries that noun.
8. **Assemble and return** `WhyResult`.

### Tree Construction: `_build_tree`

```python
def _build_tree(
    conn: sqlite3.Connection,
    start_ref_id: str,
    direction: str,       # "upstream" | "downstream"
    depth: int,
    max_nodes: int,
) -> tuple[TreeNode, ...]
```

Algorithm (BFS with parent tracking):

1. Initialize `visited = {start_ref_id}` and `node_count = 0`.
2. Seed the BFS queue with immediate neighbors of `start_ref_id` (via `_get_neighbors`).
3. For each unvisited neighbor within `max_nodes` limit: add to queue at depth 1, record in `children_map[start_ref_id]`, cache node info.
4. Process the queue level by level. For each dequeued node at `current_depth < depth` and `node_count < max_nodes`: expand neighbors, add unvisited ones to queue at `current_depth + 1`, record in `children_map[current_id]`.
5. Build a recursive `TreeNode` structure from `children_map` starting at `start_ref_id`.
6. Return the top-level children (the start node itself is NOT included in the tree).

### Direction Semantics

| Direction | SQL Query | Meaning |
|-----------|-----------|---------|
| `upstream` | `SELECT dst_ref_id AS neighbor, kind, from_tests FROM edges WHERE src_ref_id = ?` | Outgoing edges: what this node depends on |
| `downstream` | `SELECT src_ref_id AS neighbor, kind, from_tests FROM edges WHERE dst_ref_id = ?` | Incoming edges: what depends on this node |

`from_tests` is read through `infrastructure/db.from_tests_column`, which reads `0` on an index
written before the column (BDL-UX #338). The JSON carries `"edge_from_tests": true` on a node
reached through an edge only tests import through and no such key otherwise.

### Test Edges: `tree_test_edges`

```python
def tree_test_edges(result: WhyResult) -> tuple[FromTestsEdge, ...]
```

The edges the two trees reach a node through when only tests import through them
(`beadloom-ba9w.31`). Each is a `FromTestsEdge(src, dst, kind)` named in the direction the edge
points: an upstream node is the edge's target, a downstream node its source. Upstream comes
first, then downstream, in tree order, and an edge both trees reach (a cycle through the node
makes that possible) is named once. Every renderer reads the edges shown apart from here, so the
heading and the count cannot disagree.

### Node Counting: `_count_tree_nodes`

```python
def _count_tree_nodes(trees: tuple[TreeNode, ...], depth: int = 0) -> tuple[int, int]
```

Recursive traversal of the tree. At the initial call (`depth=0`), top-level nodes count as "direct". All deeper nodes count as "transitive". Returns `(direct_count, transitive_count)`.

### Doc Coverage: `_compute_doc_coverage`

```python
def _compute_doc_coverage(conn: sqlite3.Connection, downstream_refs: set[str]) -> float
```

Queries `COUNT(DISTINCT ref_id) FROM docs WHERE ref_id IN (...)`. Returns `covered / total * 100`. Returns `100.0` for an empty set (vacuous truth -- a node with no dependents has no undocumented dependents).

### Stale Pair Count: `count_stale_pairs`

```python
def count_stale_pairs(conn: sqlite3.Connection, ref_ids: Collection[str] | None = None) -> StaleCount
```

Queries `COUNT(*) FROM sync_state WHERE ref_id IN (...) AND status = 'stale'`. An empty set counts `0` rather than everything -- a node with no dependents is not a question about the whole project. `why` holds the result as `ImpactSummary.stale`, so the number cannot reach a renderer without the word for what it counted; the JSON key `stale_count` is unchanged. Before BDL-069 `beadloom-rqma.5` this was a private `_count_stale_docs` here, and both renderers labelled its pairs `Stale docs`.

### Rendering: `render_why`

```python
def render_why(result: WhyResult, console: Console) -> None
```

Rich terminal output consisting of:

1. **Header Panel** (`border_style="blue"`): `ref_id (kind)` and summary.
2. **Upstream Tree** (`Tree` with cyan label `"Upstream (dependencies)"`): Each node rendered as `[bold]ref_id[/] (kind) [dim]--[edge_kind]--[/] summary`; a node reached through a test edge reads `--[depends_on, from tests]--`. If empty, prints `"No upstream dependencies."`.
3. **Downstream Tree** (`Tree` with green label `"Downstream (dependents)"`): Same format. If empty, prints `"No downstream dependents."`.
4. **Test Edges Tree** (`Tree` with magenta label `"Test edges"`): one child per edge of `tree_test_edges`, `src —[kind]→ dst`. Printed only when one exists.
5. **Impact Summary Panel** (`border_style="yellow"`): Direct dependents, transitive dependents, doc coverage percentage, and a `Recorded stale pairs:` row whose name is the count's own label (`beadloom-r9t5`: the number is the one the index holds). The last row, `Test edges:`, counts the edges of `tree_test_edges`, zero included: the population `why` shows apart.

The graph's own text — `ref_id`, kind, summary and the bracketed edge kind — is passed through
`rich.markup.escape` before Rich reads a label as markup. Unescaped, Rich took `[part_of]` for a
style tag and printed `----` on every edge (`beadloom-2mj3.19`).

### JSON Serialization: `result_to_dict`

```python
def result_to_dict(result: WhyResult) -> dict[str, object]
```

Converts a `WhyResult` to a JSON-serializable dict with structure:

```json
{
  "node": { "ref_id": "...", "kind": "...", "summary": "..." },
  "upstream": [
    {
      "ref_id": "...", "kind": "...", "summary": "...",
      "edge_kind": "...",
      "edge_from_tests": true,
      "children": [ ... ]
    }
  ],
  "downstream": [ ... ],
  "impact": {
    "downstream_direct": 5,
    "downstream_transitive": 12,
    "doc_coverage": 80.0,
    "stale_count": 2,
    "test_edges": 1
  }
}
```

`impact.test_edges` is the number of edges `tree_test_edges` returns, present always, zero
included.

The plain tree (`render_why_tree`, `--format tree`) carries the same three things: a test edge's
line reads `[depends_on, from tests]`, a `Test edges:` heading after the downstream tree lists
each as `  - src —[kind]→ dst` only when one exists, and the Impact Summary ends with
`  Test edges:            N`.

### CLI Integration

```
beadloom why REF_ID [--depth N] [--json] [--project DIR]
```

- Default `--depth 3`.
- Without `--json`: calls `render_why` for Rich output.
- With `--json`: calls `result_to_dict` and prints JSON.

### MCP Integration

The `why` MCP tool accepts `ref_id` and optional `depth`, returns the dict from `result_to_dict`.

## API

### Public Functions

```python
def analyze_node(
    conn: sqlite3.Connection,
    ref_id: str,
    depth: int = 3,
    max_nodes: int = 50,
) -> WhyResult
```

Perform bidirectional BFS impact analysis. Raises `LookupError` with Levenshtein suggestions if `ref_id` not found.

```python
def render_why(result: WhyResult, console: Console) -> None
```

Render a `WhyResult` to the terminal using Rich panels and trees.

```python
def result_to_dict(result: WhyResult) -> dict[str, object]
```

Serialize a `WhyResult` to a JSON-compatible dictionary.

```python
def tree_test_edges(result: WhyResult) -> tuple[FromTestsEdge, ...]
```

The edges from tests the trees reach their nodes through, each once.

### Public Classes

```python
@dataclass(frozen=True)
class NodeInfo:
    ref_id: str
    kind: str
    summary: str

@dataclass(frozen=True)
class TreeNode:
    ref_id: str
    kind: str
    summary: str
    edge_kind: str
    children: tuple[TreeNode, ...] = ()
    edge_from_tests: bool = False

@dataclass(frozen=True)
class FromTestsEdge:
    src: str
    dst: str
    kind: str

@dataclass(frozen=True)
class ImpactSummary:
    downstream_direct: int
    downstream_transitive: int
    doc_coverage: float
    stale: StaleCount

@dataclass(frozen=True)
class WhyResult:
    node: NodeInfo
    upstream: tuple[TreeNode, ...]
    downstream: tuple[TreeNode, ...]
    impact: ImpactSummary
```

### Private Functions

```python
def _build_tree(conn, start_ref_id, direction, depth, max_nodes) -> tuple[TreeNode, ...]
def _get_neighbors(conn, ref_id, direction) -> list[tuple[str, str]]
def _cache_node(conn, ref_id, cache) -> None
def _count_tree_nodes(trees, depth=0) -> tuple[int, int]
def _collect_all_refs(trees) -> set[str]
def _compute_doc_coverage(conn, downstream_refs) -> float
def _render_tree(tree_nodes, parent) -> None
def _tree_node_to_dict(tnode) -> dict[str, object]
```

## Invariants

- The start node is never included in the upstream or downstream trees (it is always in the `visited` set from the beginning).
- BFS does not cycle: a `visited` set prevents re-traversal.
- Each ref_id appears at most once across the entire tree for a given direction.
- `max_nodes` is a hard cap per direction, enforced during BFS expansion.
- If `ref_id` does not exist in `nodes`, `LookupError` is raised before any traversal.
- `doc_coverage` is `100.0` when there are no downstream nodes (vacuous truth).
- All dataclasses are frozen (immutable after construction).

## Constraints

- Default depth is 3 and default `max_nodes` is 50 per direction. These are independent limits -- BFS stops when either is reached.
- The upstream and downstream traversals are fully independent: they do not share `visited` sets or node counts.
- `_get_neighbors` issues one SQL query per node per BFS step. For large graphs, this results in O(nodes_visited) queries per direction.
- `_compute_doc_coverage` and the shared `count_stale_pairs` use dynamic SQL with `IN (...)` placeholders. The number of placeholders equals the size of the downstream ref set (up to `max_nodes`).
- Levenshtein suggestions on `LookupError` rely on `suggest_ref_id` from `beadloom.context_oracle.builder`, which loads all ref_ids into memory.

## Testing

Tests are located in `tests/integration/context_oracle/why/test_why.py`. Key scenarios:

- **Basic analysis**: Create a small graph, call `analyze_node`, verify `WhyResult` structure, upstream and downstream trees, and impact counts.
- **Unknown ref_id**: Verify `LookupError` is raised with suggestion text.
- **Depth limit**: Verify that nodes beyond `depth` are not included in the tree.
- **Max nodes limit**: Verify that BFS stops after `max_nodes` per direction.
- **No dependents**: Verify that a leaf node returns empty downstream tree and `doc_coverage = 100.0`.
- **Cycle handling**: Create a graph with cycles, verify BFS completes without infinite loop.
- **Doc coverage calculation**: Set up nodes with and without docs, verify percentage.
- **Stale count**: Insert stale sync_state rows, verify the count AND its noun in the impact summary.
- **`result_to_dict` round-trip**: Verify JSON-serializable output matches expected structure.
- **`render_why` smoke test**: Call with a mock console, verify no exceptions.
- **Edge kinds as written**: The Rich output carries `--[part_of]--` and bracketed ref ids and
  summaries verbatim (`beadloom-2mj3.19`).
