# MCP Server

Beadloom provides an MCP (Model Context Protocol) server with 18 tools for integration with AI agents: 14 read/write tools over the architecture graph, plus four **process-tools** (`task_init` / `bead_context` / `complete_bead` / `checkpoint`, added in BDL-048) that make the deterministic steps of Beadloom's multi-agent dev flow callable from any MCP client. See the [Agentic Dev Flow guide](../guides/agentic-flow.md).

## Specification

### Transport

The server operates via stdio transport. Launch:

```bash
beadloom mcp-serve [--project DIR]
```

Configuration for supported editors/tools:

```bash
# Claude Code (default) — writes .mcp.json
beadloom setup-mcp

# Cursor — writes .cursor/mcp.json
beadloom setup-mcp --tool cursor

# Windsurf — writes ~/.codeium/windsurf/mcp_config.json (global)
beadloom setup-mcp --tool windsurf

# Remove configuration
beadloom setup-mcp --remove
```

Every form writes the server's command as `beadloom`, the name each clone resolves on its
own PATH, and never the absolute path of the machine that ran it: the project files are
committed, and a path from one machine is a server no other clone can start (BDL-UX #356).
When `beadloom` is not on PATH where `setup-mcp` runs, it says so on stderr and writes the
same file.

Claude Code (`.mcp.json`):

```json
{
  "mcpServers": {
    "beadloom": {
      "command": "beadloom",
      "args": ["mcp-serve"]
    }
  }
}
```

Cursor (`.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "beadloom": {
      "command": "beadloom",
      "args": ["mcp-serve"]
    }
  }
}
```

Windsurf (`~/.codeium/windsurf/mcp_config.json`):

```json
{
  "mcpServers": {
    "beadloom": {
      "command": "beadloom",
      "args": ["mcp-serve", "--project", "/path/to/project"]
    }
  }
}
```

Note: Windsurf uses a global config, so the `--project` path is automatically included.

### Features

- **Auto-reindex**: before each tool call, checks if the index is stale by comparing file mtimes with `last_reindex_at`. If stale, runs `incremental_reindex()` transparently.
- **Two-level caching**: L1 in-memory `ContextCache` for `get_context` and `get_graph` (keyed by ref_id + params + file mtimes), L2 `SqliteCache` for persistence across calls. Cache is invalidated on `update_node` calls and after auto-reindex.

### Available Tools

#### get_context

Get a context bundle for a set of ref_id(s).

```json
{
  "name": "get_context",
  "arguments": {
    "ref_id": "context-oracle",
    "depth": 2,
    "max_nodes": 20,
    "max_chunks": 10
  }
}
```

Returns JSON with fields: version, focus, graph (nodes + edges), text_chunks, code_symbols, sync_status, constraints, intent, routes, tests, test_placements, test_unplaced, test_recognition. `test_placements` (BDL-074 C2, additive) counts the project's indexed test files by placement; a non-zero `unplaced` means the counts under `tests` can be short. `test_unplaced` (BDL-074 G2) states that share in one sentence, `null` when no file is unplaced. `test_recognition` (`beadloom-2mj3.15`, additive) states which paths a test file is read under, `null` for an index with no recorded test layout. Supports L1/L2 caching -- returns `{"cached": true, "etag": ..., "hint": ...}` when unchanged.

The `intent` field carries the epics whose planning documents declared the focus node, so an agent asking what a node IS also learns what it is FOR. It is filled when the server knows the project root, and reports `{"status": "not_checked", "reason": "intent_space_not_read"}` when it does not -- a different statement from "no epic declares this node", which is `{"status": "none_declared"}` and carries the number of epics that were read. See `docs/domains/context-oracle/components/node-intent/DOC.md`.

#### get_graph

Get a subgraph from specified nodes or the entire graph.

```json
{
  "name": "get_graph",
  "arguments": {
    "ref_id": "beadloom",
    "depth": 2
  }
}
```

Supports L1/L2 caching with mtime-based invalidation.

#### list_nodes

List all nodes in the architecture graph.

```json
{
  "name": "list_nodes",
  "arguments": {
    "kind": "domain"
  }
}
```

`kind` is optional. When provided, filters by node type: `domain`, `feature`, `service`, `entity`, `adr`.

#### sync_check

Check doc-code synchronization.

```json
{
  "name": "sync_check",
  "arguments": {
    "ref_id": "context-oracle"
  }
}
```

Returns a list of rows. Each row carries exactly the keys `sync-check --json` gives its pair,
through the one key selection the two share (`doc_sync.sync_rows.public_row`): `status`,
`ref_id`, `doc_path`, `code_path`, `reason` and `baseline`, then `details` on a row that has
any. `baseline` names what the verdict was taken against (`index`, `git:HEAD` or `none`).
A row that was judged against no baseline at all, such as an `incomplete` row below, carries
`baseline` too, with the default `index` that `sync-check --json` already gave it. In 9.0.0
the tool returned the engine's rows unchanged, and an `incomplete` row had no `baseline` key,
so a client of the next release reads one key more on such a row (`beadloom-j93v`, found by the
`beadloom-pbi2` re-run).

The engine's rows also carry `untracked` and `unread` on an `untracked_files` row, the files
it hands to the remedy. Until `beadloom-j93v` the tool returned those rows unchanged, so both
internal keys reached the client while the reference named neither. Measured at `a5a81ed8`
over a node with two pairs and an unindexed TypeScript file, the tool's keys were those seven
plus `unread` and `untracked`. Both were added after 9.0.0 (BDL-UX #348, #375) and neither was
released, so their removal changes no released surface.

Since BDL-061 S4b the result also carries `incomplete` rows — a document that is
current and does not carry the shape its kind requires (`missing_sections`,
`section_not_in_use`). They are `warn`: reported, never blocking. The tool
resolves the required sections from the project's composed doc templates, so an
`ref_id`-less call is the honest whole-project view.

Since BDL-UX #396 the tool reads its rows through `read_pairs` in
`application.ref_attestation`, the reader `mark_synced` and `sync-update` read through, so
the three cannot disagree about which verdicts a pair can hold. The handler called
`check_sync` and passed the section requirements only when it was given a project root. The
server always gives it one, so a client of the tool reads no difference. A direct call of the
handler without a root received no `incomplete` row, and the dispatcher now refuses that call,
as it refuses `mark_synced` without a root.

Since BDL-UX #392 a pair whose document changed after the index was built, beside code that
did not move, is a row with `status` and `reason` both `doc_changed`, not
`stale (hash_changed)`. Its `details` say what happened and name `beadloom reindex`, which
records the document's new hash. Such a row is not stale, and `get_status` counts no stale pair for it,
because the check records the pair `ok` in the index. The tool's transport reindexes first
when a graph or document file is newer than the last reindex, so a client that calls it after
editing a document usually reads that pair `ok`; the row appears where no such reindex ran.

#### get_status

Get index statistics.

```json
{
  "name": "get_status",
  "arguments": {}
}
```

Returns: `nodes_count`, `edges_count`, `docs_count`, `chunks_count`, `symbols_count`, `stale_count`, `doc_coverage`, `last_reindex`, `beadloom_version`.

`stale_count` counts doc-code PAIRS — one `sync_state` row per document AND code file, so one README over three code files contributes three. The key is unchanged; the tool's own description said "stale doc count" over that number until BDL-069 `beadloom-rqma.5` and now says pair.

The count is the pairs the index RECORDS as `stale` (`count_stale_pairs`), so it is the verdict the last `sync-check` wrote and not one computed by the call, and a `missing` pair is not in it. Since `beadloom-r9t5` (BDL-UX #362) `status --json` gives the same number as its `stale_count` and the missing pairs apart as `missing_count`; the tool's keys did not move.

#### update_node

Update a graph node's summary or source path in YAML and SQLite.

```json
{
  "name": "update_node",
  "arguments": {
    "ref_id": "context-oracle",
    "summary": "Updated description",
    "source": "src/beadloom/context_oracle/"
  }
}
```

Invalidates L1 and L2 cache for the affected ref_id.

#### mark_synced

Attest a ref_id's documentation after updating it, by the rule `sync-update <ref> --yes`
follows (BDL-UX #395 and #403): only a `stale` or an `unverified` pair is attested, and every
other pair that is not ok is named with what clears it and left as it was.

```json
{
  "name": "mark_synced",
  "arguments": {
    "ref_id": "context-oracle"
  }
}
```

Returns `ref_id`, `pairs_synced`, `attested`, `named`, `unclaimed`, `counts` and `summary`.

- `pairs_synced` is the number of pairs attested, the length of `attested`.
- `attested` lists each attested pair as `{doc_path, code_path}`.
- `named` lists each row left, in the keys a `sync_check` row carries, with `remedy`, the
  sentence `sync-update` names the row with: a `missing` pair (no `sync_state` row is written
  for it), an `exempt` pair, a `doc_changed` pair (the reindex records it) and an
  `incomplete` document (its missing sections).
- `unclaimed` lists the stale or unverified pairs the call did not claim, which is a sibling's
  `unverified` pair whose own file did not move, in the same keys plus `carried_surface`. That
  key is `true` when the attestation of the file that moved gave the pair the node's current
  symbol surface, which clears its verdict.
- `counts` is the ref's rows after the call by verdict, zero included, in the order
  `ok`, `stale`, `missing`, `unverified`, `exempt`, `incomplete`, `doc_changed`.
- `summary` is the closing line `sync-update <ref> --yes` prints, without its
  `; measured by beadloom …` clause. It counts the ref's rows and states the untracked check's
  reach as the project's, `untracked check read across the project: …`, because the check
  reads every source whichever ref the call names (BDL-UX #410).

The tool reads the ref through the reader `sync-update` reads with and attests through the
function `sync-update` attests through, both in `application/ref_attestation.py`. An `ok` pair
gets no baseline. Until BDL-UX #403 the tool attested every pair of the ref: over a pair
whose code file is gone it raised `sqlite3.IntegrityError`, and it recorded exempt and
doc_changed pairs as current, with `pairs_synced` counting every pair written.

#### search

Search nodes and documentation by keyword (FTS5 with LIKE fallback).

```json
{
  "name": "search",
  "arguments": {
    "query": "context",
    "kind": "domain",
    "limit": 10
  }
}
```

#### generate_docs

Generate structured documentation data from the architecture graph for AI-driven enrichment.

```json
{
  "name": "generate_docs",
  "arguments": {
    "ref_id": "context-oracle"
  }
}
```

Returns JSON with: nodes (ref_id, kind, summary, source, symbols, dependencies, existing_doc, symbol_changes), architecture (mermaid diagram), and instructions (AI enrichment prompt). Omit `ref_id` for all nodes.

#### prime

Get compact project context for session start. Call this at the beginning of every session.

```json
{
  "name": "prime",
  "arguments": {}
}
```

Returns JSON with: project name, version, architecture summary (domain/service/feature counts, symbols), health (lint violations, last reindex, and `stale_docs`, one entry per stale doc-code pair carrying `doc_path`, `code_path` and `ref_id`), architecture rules, domain list, and agent instructions.

#### why

Impact analysis: show upstream dependencies and downstream dependents for a node.

```json
{
  "name": "why",
  "arguments": {
    "ref_id": "context-oracle"
  }
}
```

Returns: `ref_id`, flattened `upstream` list, flattened `downstream` list, and `impact_summary`.
A flattened node reached through an edge only tests import through carries
`"edge_from_tests": true` (BDL-UX #338, `beadloom-ba9w.31`), and `impact_summary.test_edges`
counts such edges, zero included, as `why --json` does.

#### diff

Show graph changes since a git ref (commit, branch, tag).

```json
{
  "name": "diff",
  "arguments": {
    "since": "HEAD~1"
  }
}
```

Returns: `since`, `added_nodes`, `removed_nodes`, `changed_nodes` (with old/new summaries), `added_edges`, `removed_edges`.

#### lint

Run architecture lint rules. Returns violations as JSON.

```json
{
  "name": "lint",
  "arguments": {
    "severity": "all"
  }
}
```

`severity` filter: `all` (default), `error`, `warn`. Returns: `violations` list (each with `rule`, `severity`, `rule_type`, `file_path`, `line_number`, `from_ref_id`, `to_ref_id`, `message`) and `summary` (`errors`, `warnings`, `rules_evaluated`).

#### get_debt_report

Get architecture debt report with score, categories, and top offenders.

```json
{
  "name": "get_debt_report",
  "arguments": {
    "trend": true,
    "category": "rule_violations"
  }
}
```

`trend` (boolean, default false): include trend vs last snapshot. `category` (string, optional): filter to specific category -- accepts `rule_violations`, `doc_gaps`, `complexity`, `test_gaps` (or short names: `rules`, `docs`, `tests`). Returns: `debt_score` (0-100), `severity` (clean/low/medium/high/critical), `categories` list (each with `name`, `score`, `details`), `top_offenders` list (each with `ref_id`, `score`, `reasons`), `trend` (null or object with `previous_snapshot`, `previous_score`, `delta`, `category_deltas`), `layer_populations`, and `test_population` (BDL-074 C2): what the untested count was taken over, or `not counted: ...` while test files are unplaced. With `trend` the handler attaches the trend by `dataclasses.replace`, so both population keys survive; the hand-built copy it replaced dropped them.

### Process-tools (BDL-048)

Four tools that expose the deterministic steps of Beadloom's multi-agent dev flow to any MCP client. They are single deterministic operations — they do **NOT** orchestrate or spawn sub-agents (orchestration stays in the harness; see the honest boundary in the [Agentic Dev Flow guide](../guides/agentic-flow.md)). The three bead-touching tools drive the `bd` (beads) CLI through a thin, mockable seam (`services/bd_seam/client.py:run_bd`); if `bd` is absent they return a structured `{"status": "ERROR", ...}`.

#### task_init

Scaffold a work item: create its docs folder + per-type skeletons and a valid 4-role bead DAG.

```json
{
  "name": "task_init",
  "arguments": {
    "type": "feature",
    "key": "ABC-123"
  }
}
```

`type` (one of `epic`, `feature`, `bug`, `task`, `chore`) selects the doc set (PRD/RFC/CONTEXT/PLAN/ACTIVE for `epic`/`feature`; BRIEF/ACTIVE otherwise) and the bead type. `key` names the `.claude/development/docs/features/<key>/` folder. The dev → test → review → tech-writer DAG is created as ONE plan in ONE `bd create --graph … --json` process, and every edge in that plan names a ROLE KEY rather than a bead id — so the tool authors no id and there is none to get wrong (BDL-UX #171), and seven `bd` processes became one (BDL-UX #165). The ids come back in bd's own answer. Returns `{ "status": "OK", "bead_ids": [...], "doc_paths": [...] }` (or `{"status": "ERROR", ...}` with the partial `doc_paths`; an answer that cannot be read is an ERROR rather than a scaffold reporting no beads).

#### bead_context

Return ONE structured payload for a bead: graph context + impact + doc excerpt + active rules.

```json
{
  "name": "bead_context",
  "arguments": {
    "bead": "bd-42"
  }
}
```

Resolves the bead's graph ref from a `ref:`, `refs:` or `area:` token in the bead's design/description via `bd show`, then reuses `context_oracle` (ctx + why) and `graph/rule_engine` (active rules). Read-only and deterministic. Returns `{ "status": "OK", "bead", "ref_id", "context", "impact", "active_rules", "doc_excerpt" }` (a `CONTEXT.md`/`ACTIVE.md` excerpt when locatable, else null). Returns `{"status": "ERROR", ...}` when the ref cannot be resolved or is not in the graph.

#### complete_bead

The **refusing completion gate**: run `beadloom ci` (+ tests) before closing a bead.

```json
{
  "name": "complete_bead",
  "arguments": {
    "bead": "bd-42",
    "run_tests": true
  }
}
```

Runs every step of the `beadloom ci` gate (through `application/gate.run_ci_gate`, whose step order the [application README](../domains/application/README.md#api) lists once; the verdict names every step that ran and its result) and, when `run_tests` is true (the default), the test suite. **On PASS** it closes the bead (`bd close --suggest-next`), **confirms what that suggestion named against `bd ready --limit 0`**, best-effort flips the bead's row in the epic's `ACTIVE.md` bead-status table to `✓ done`, and returns `{ "status": "PASS", "bead", "findings": [], "room": {...}, "not_run": [...], "not_run_reason", "next": [...], "next_candidates": [...], "next_still_blocked": [...], "next_stated": "...", "active_updated": <bool> }`.

The confirmation is BDL-UX #97 answered where it reaches an agent (BDL-068 S5, `beadloom-0mdo.52`). `bd close --suggest-next` names beads for which the closed issue was *a* blocker without checking whether others remain: measured over twenty-three dependency shapes in twenty-three separate rigs on bd 1.0.4 it named a still-blocked bead in sixteen of them, and `bd ready` was correct in all twenty-three. This handler previously returned `close.stdout` verbatim under `next`, so an agent finishing a bead through Beadloom's own tool was handed that list unqualified. Now `next` holds only the candidates `bd ready` confirms, `next_candidates` holds what bd suggested, `next_still_blocked` holds the difference, and `next_stated` is the sentence a client shows instead of a bare list. When `bd ready` cannot be read — a non-zero exit, an unparseable answer, or `bd` gone between the two calls — `next` is empty and `next_stated` says `not compared`: the bead is already closed by then, so a failed confirmation is not an error, it is a confirmation nobody made, and reporting it as an empty ready queue would be a measurement nobody took. `--limit 0` because `bd ready` caps at 100 rows and announces that on stderr only. **On FAIL** it does NOT close the bead and leaves the table untouched — it returns `{ "status": "FAIL", "bead", "findings": [...], "room": {...}, "not_run": [...], "not_run_reason", "owners": {...} }` so the agent must fix the findings first. Both verdicts carry `room` (BDL-068 S3.2): `{ "current", "declared", "entered", "not_entered" }` — the room the verdict was taken in and how much of the project's declared set it covers. It changes no status and adds no finding; it makes the verdict answerable rather than stronger. Both also carry `not_run` (BDL-068 S6, BDL-UX #247): the verifications this project's pipeline declares that no step of the run performed, by name. When `run_tests` is true the handler tells the gate so (`performed_elsewhere=("tests",)`), so one run cannot report the suite as not run while that run ran it; with `run_tests=false` the suite is named there, which is the whole point of the field. Both reports go through the Gate's report boundary (`gate_boundary.derive_bounded`, BDL-083 S1 fix 4, BDL-UX #318's class): a coverage report that raised leaves `not_run` empty and sets `not_run_reason` to `the coverage report raised <class>: <message>`, and `not_run_reason` is `null` whenever the report was derived, so an empty list never reads as "this run skipped nothing" on its own; a room census that raised makes `room` `{ "reason": "the room census raised <class>: <message>" }`, the shape `beadloom ci --format json` gives the same case. The room is the gate's own census, read off the result with its reason (`GateResult.room`, `GateResult.room_reason`), so one call takes one census and the tool's room cannot differ from the room the JSON report gives the same run (BDL-083 S1 fix 5, `beadloom-ba9w.18`). In both cases the status and the findings are the ones the gate and the suite produced. A gate step that raised is an `ERROR` step (BDL-083 S1e, BDL-UX #318): it fails the gate, so the tool returns `FAIL` with that step's one `error` finding among `findings`, its rule the step's name and its `why` naming the function, file and line that raised. **On FAIL it also carries `owners`** (BDL-068 S6; the rule since BDL-083 S1c, BDL-UX #329): the `ownership` payload of `beadloom ci --format json`, one verdict per finding held against the commits of the beads the tracker reports claimed while the run happened — `owned` with the bead ids whose commits (a commit carrying the trailer `Bead: <bead-id>`, BDL-083 D10) changed a file the finding is about and the finding does not hold at the commit `<base>..HEAD` begins at, `present_before` when it holds there too and no bead owns it, `not_compared` when that commit could not be read (BDL-083 S4, BDL-UX #400), `unattributed` when no claimed bead's commits did, the `rule` and the `base` it attributed by, a `comparison` `{revision, compared, reason}` naming that commit, `null` when no finding was on a claimed bead's files, `claims` with one `{bead, commits, introduced, present_before, not_compared, unread_bead_lines}` entry per claimed bead — the three counts the findings on the files its commits changed by verdict, `commits` the count bound by the trailer, `unread_bead_lines` one `{placement, stated, count, commits}` row per place a `Bead: <id>` line stands where git reads no trailer, with the commit hashes newest first and `[]` when there is none (BDL-083 S1 fix 6), so an agent whose harness appended its attribution as a paragraph of its own is told which commits carry the line rather than handed `commits: 0` and nothing else — and a `reason` when the tracker, the index or git could not answer at all. `placement` takes the vocabulary `outside_final` (the line stands outside the message's final paragraph) or `unread_final` (it stands in a final paragraph git does not read as a trailer block). `stated` is the sentence the text report prints for it, so a client matches the token rather than the sentence (S1 fix 7). The agent reading a FAIL holds one of those beads, so the distinction it needs is between a finding its own commits explain and one no claimed bead's do; before this, that sentence had to be written by a coordinator for every gate owner of two waves. It changes neither the verdict nor which findings are returned. Set `run_tests=false` for a fast gate-only check (skips the suite). This gate is **advisory-strong**, not the true enforcement point — `beadloom ci` in CI remains the single source of true enforcement.

#### checkpoint

Record a checkpoint: a `bd comments add` plus ACTIVE.md note + bead-status table row update.

```json
{
  "name": "checkpoint",
  "arguments": {
    "bead": "bd-42",
    "text": "CHECKPOINT: wired the parser",
    "status": "in progress"
  }
}
```

Adds `text` as a bead comment (preserves history) and, best-effort: appends a timestamped progress line to the bead's ACTIVE.md AND flips the bead's row in the ACTIVE.md bead-status table to `status` (default `"in progress"`). Both ACTIVE.md updates are skipped cleanly when the file/table/row cannot be located. Returns `{ "status": "OK", "bead", "comment_added": true, "active_updated": <bool>, "table_updated": <bool> }`.

The bead-status table updater (`_set_active_table_status`) is deterministic and **tolerant**: it matches the bead-id as a whole token in the row's first cell (so `…mukc.1` never collaterally matches `…mukc.10`), replaces the row's last (status) cell, and preserves every other row and the file's formatting; a missing file, no table, or no matching row is a no-op (returns `False`, file unchanged). It never raises and never corrupts the file — so it cannot fail the tool or the close.

## API

MCP server is implemented in `src/beadloom/services/mcp_server.py`:

- `create_server(project_root)` -- creates an MCP Server with registered handlers, auto-reindex, and two-level caching

Beadloom requires **mcp >= 2.0**. The 2.0 low-level API takes its handlers as
constructor arguments (`Server(on_list_tools=..., on_call_tool=...)`) instead of
the `@server.list_tools()` / `@server.call_tool()` decorators of 1.x, and the
handlers exchange protocol result models (`ListToolsResult`, `CallToolResult`)
rather than bare lists. One behavioural consequence is explicit here: 1.x
wrapped an exception raised by a tool handler into an error result, while 2.0
hands it to the runner, so `create_server` classifies a dispatch failure
(unknown tool, missing `ref_id`) itself and returns `CallToolResult(is_error=True)`
— the agent gets a correctable in-band message instead of a protocol error.
- `_dispatch_tool(conn, name, args, project_root?, cache?, l2_cache?)` -- routes calls to handlers with cache management
- `_ensure_fresh_index(project_root, conn)` -- auto-reindex if stale (compares file mtimes with `last_reindex_at`)
- `_is_index_stale(project_root, conn)` -- check staleness by comparing graph/docs mtimes

Handler functions (sync, testable without MCP transport):
- `handle_get_context(conn, *, ref_id, depth=2, max_nodes=20, max_chunks=10, project_root=None)` -- context bundle; `project_root` is what lets the bundle carry recorded intent, and without it the bundle says intent was not checked rather than absent
- `handle_get_graph(conn, *, ref_id, depth=2)` -- subgraph
- `handle_list_nodes(conn, kind=None)` -- list nodes
- `handle_sync_check(conn, project_root, *, ref_id=None)` -- sync status through `application.ref_attestation.read_pairs`, `incomplete` document-shape rows included; the required sections are resolved from `project_root`, so the root is required (BDL-UX #396)
- `handle_get_status(conn)` -- index statistics
- `handle_update_node(conn, project_root, *, ref_id, summary=None, source=None)` -- update node
- `handle_mark_synced(conn, project_root, *, ref_id)` -- attest the ref's stale and unverified pairs through `application.ref_attestation`, name the rest, and count the ref after the call
- `handle_search(conn, *, query, kind=None, limit=10)` -- FTS5 search
- `handle_why(conn, *, ref_id, depth=3)` -- impact analysis with flattened upstream/downstream
- `handle_diff(project_root, *, since="HEAD~1")` -- graph diff
- `handle_lint(project_root, *, severity="all")` -- architecture lint. Its `summary` carries `layer_populations[]` — the same seven keys `lint --format json` states per declared layer rule, `rule`, `edge_kind`, `evaluated`, `total`, `skipped_untagged`, `from_tests` and `excluded_tests` — so an agent reading the counts reads the population they were taken over: `357 of 365 live depends_on edge(s)`, measured on this repository on 2026-09-13, and `365 of 365` produce the same `errors`/`warnings` pair. Additive to the three keys that were there, and deliberately OUTSIDE the `severity` filter, because a population is not a finding and a finding filter must not be able to hide it (BDL-070 A4)
- `handle_get_debt_report(conn, project_root, *, trend=False, category=None)` -- architecture debt report; the trend is attached with `dataclasses.replace`, which keeps `layer_populations` and `test_population`

Process-tool handlers (BDL-048; the three bead-touching ones drive `bd` via the `services/bd_seam/client.py:run_bd` seam):
- `handle_task_init(project_root, *, type_, key)` -- scaffold docs folder + per-type skeletons + the 4-role bead DAG (dev → test → review → tech-writer), created as one `bd_seam.creation` plan in ONE `bd create --graph` process whose edges name role keys; the ids are read from bd's JSON answer with `allocated_ids`, never scraped from `--silent` stdout. The argv is spelled as a literal at the call site rather than composed by a helper, because `bd_seam.invocations` resolves a list handed to `run_bd` and cannot follow a function call — a tidier builder would make this creation site invisible to the derivation that judges it
- `handle_bead_context(project_root, *, bead)` -- one payload: ctx + why + CONTEXT/ACTIVE excerpt + active rules (resolves the bead's graph ref from `bd show`, through the same `application.waves.declared_refs` parser AND the same `application.waves.compose_declaration` composer `beadloom waves` reads a bead's declared scope with, so the tool and the wave planner cannot come to disagree about what a bead said -- the composer matters as much as the parser, because this tool used to join the tracker's fields with a space where both CLI callers joined them with a newline, and a dangling `refs:` header then adopted the next field's first word; the ALPHABETICALLY first declared ref is the one this tool builds a bundle for, since the parser returns them sorted)
- `handle_complete_bead(project_root, *, bead, run_tests=True)` -- the refusing gate: `run_ci_gate` (+ tests); PASS closes the bead (`bd close --suggest-next`), confirms the suggestion against `bd ready --limit 0` through `bd_seam.answers.confirmed_suggestion`, and best-effort flips its ACTIVE.md table row to `✓ done`; FAIL returns findings and does NOT close (table untouched); both verdicts carry the room they were taken in and `not_run`, the verifications the project's pipeline declares that no step of the run performed (`("tests",)` is passed to the gate as `performed_elsewhere` when this handler runs the suite itself, so the two halves of one run cannot contradict each other); a room census or a coverage report that raises is stated by its reason (`room.reason`, `not_run_reason`), both read off the gate's result rather than derived a second time, and the verdict stands; the FAIL verdict also carries `owners`, which claimed bead's commits changed the files of each finding it is refusing to close on (`gate_ownership.ownership_payload`, the JSON report's payload) (`BdWorkTracker` is wired in from this layer, since the `bd` seam lives here and the application layer must not import it); advisory-strong (CI is the true gate)
- The suite runner behind it (`_run_test_suite`) reads pytest's output with a stated `encoding="utf-8"`, `errors="replace"`. It keeps only the summary line, and that line carries a test id, a path or an arrow often enough that inheriting the image's locale turned "the suite failed" into an unrelated decode error on a non-UTF-8 container; `replace` because the string is shown to an agent as prose, so a visible U+FFFD beats an exception (BDL-061.42)
- `handle_checkpoint(project_root, *, bead, text, status="in progress")` -- `bd comments add` + best-effort timestamped ACTIVE.md note + best-effort ACTIVE.md table row → `status`
- `_set_active_table_status(active_path, bead_id, status)` -- deterministic, tolerant markdown-table row updater (whole-token bead-id match in the first cell; replaces the last cell; no-op + `False` on missing file/table/row; never raises)

The `bd` seam lives in `src/beadloom/services/bd_seam/client.py`, re-exported from the package so `from beadloom.services.bd_seam import run_bd` keeps its meaning: `run_bd(args, *, cwd=None)` returns a `BdResult(returncode, stdout, stderr)` (with `.ok`), and raises `BdUnavailableError` when `bd` cannot be run **to completion** — missing from PATH, present but not executable, wedged past the 60 s timeout, or answering in bytes that cannot be decoded. The message always names the underlying class — *bd could not be run to completion (TimeoutExpired: …)* — and `FileNotFoundError` keeps its own wording because installing `bd` is the one remedy a reader can act on. A non-zero *exit* is not this case: that is `bd` answering, and it comes back as a `BdResult`. Output is decoded with an explicit `utf-8` / `surrogateescape` codec rather than the ambient locale, so one non-UTF-8 byte in a bead title cannot turn a tool call into a crash (BDL-061.37). Tests patch this seam so the process-tools run without a real `bd` binary.

Setup and configuration commands are in `src/beadloom/services/commands/setup.py`. Only
`mcp_serve` belongs to this service; the rest carry `# beadloom:domain=onboarding` and are
specified in the [onboarding domain](../domains/onboarding/README.md). They share the module
because they share the `setup-*` option surface, which is why a change to any of them makes
both documents stale:

- `mcp_serve(*, project)` -- launch the MCP server over stdio; exits 1 with `Run `beadloom reindex` first` when the index is absent
- `setup_mcp(*, remove, tool_name, project)` -- create, update or remove the MCP config for a supported editor
- `setup_rules(*, tool_name, project, refresh, dry_run)` -- generate IDE adapter files; `--refresh` re-renders the auto-regions of `.claude/CLAUDE.md` and of the Cursor core rule `.cursor/rules/beadloom-flow.mdc` when present, and `--dry-run` previews without writing
- `setup_ai_techwriter(*, platform, project)` -- scaffold the AI tech-writer harness for `github` or `gitlab`
- `setup_agentic_flow(*, project, force, tools, architecture, stack)` -- compose and write the agentic dev flow; selection is flag over `flow.yml` over default
- `setup_branch_protection(*, repo_slug, branch, contexts, dry_run)` applies branch
  protection via `gh api`. Its default list covers eight hosted checks. The optional
  writer can be included in an explicit full list. `--dry-run` prints the payload locally.
- `config_check(*, fix, project)` -- report agent-config drift. Warnings print `! <file>: <reason>` with a `-> <remediation>` line and **do not block**; the command exits 1 only on error-severity drift, and a clean run says `Agent-config in sync — no blocking drift` with the warning count appended when there is one and, since BDL-UX #374, `; measured by beadloom <version> from <import path>` after it; the drift verdict names the instrument the same way. Refused values of the `site:`, `activity:` and, since BDL-080 S3a, `imports:` blocks of `.beadloom/config.yml` are printed too and exit 1. Whenever the body of `.claude/CLAUDE.md` is compared it prints a `CLAUDE.md:` line naming the compared file, the flow configuration it was composed from and the project name with its source (BDL-083 S2c, BDL-UX #334). Whenever the project declares a duty it also prints which corpus the duty check read — the composition, not the role files on disk — and how many role adapters exist there, `NOTHING TO CHECK` when none do (BDL-068 S4.x, BDL-UX #241)
- `init(*, bootstrap, preset, import_path, init_mode, non_interactive, force, project)` -- project initialization; also appends Beadloom's generated working set to the project's `.gitignore`, once, names the portal's output directory `/site/` there unless a line already decides it or `site/` already holds files (untracked files of the portal `docs site` wrote do not count, `beadloom-ujzb.24`), and says how many `.swift` files it did not read outside every `Package.swift` target (BDL-076). It does not scan a top-level folder holding that portal, and names the code beside a module it scanned (`Also scanned:`) and the code files it could not (`Not read:`). Since BDL-082 S2a it also names, after its `Index:` line, the code files of each language no installed parser reads (`_root._echo_unread_code`), and skips the older missing-parser warning where that line printed. Since BDL-080 S3 `--preset` accepts `fsd`, and `init` names the import aliases it wrote from a text scan of the bundler configs and the `lint:fsd` script it wrote or kept for a Feature-Sliced frontend; when only findings about the code fail the rules it wrote (layer and slice findings), its verdict says the code fails them, not the scaffold, and still exits 1. Four branches write a file under `.beadloom/_graph/` and all four end by running the Gate's `lint_step` over the tree and exit 1 when it does not pass, so no branch reports success over a graph that fails the rules on disk (BDL-067, closing BDL-UX #192; the wizard was added in `.6`, having been missed while the covering tests counted the two bindings of `bootstrap_project` rather than the three branches). The enumeration is over branches that WRITE rather than over branches that bootstrap, since `.17`. Until then `--import` and `--yes --mode import` were carved out — the first because it re-indexed nothing and told the adopter to run `beadloom reindex` next, the second because both of the verdict's headlines opened with *the graph this command just wrote*. Both reasons held only until the next `init` on the same tree: the wizard's re-init does not delete `.beadloom/`, so an `imported.yml` from an earlier run survived into a later bootstrap that wrote `domain-needs-parent` and met its unparented nodes, and the report named a writer that had not run (the review of `.16`, major 2). `--import` now re-indexes what it wrote before judging it. `--yes --mode import` still cannot meet an adopter's rules file, because `--yes` returns `skipped` over an existing `.beadloom/` and `--force` deletes it. One carve-out remains named rather than implied: the wizard's `edit` review answer, where the graph has just been handed to the user to edit by hand and nothing has re-indexed since. The wizard's `cancel` answer looked like a second carve-out and was never declared as one: `bootstrap_project` writes `services.yml` and leaves the adopter's `rules.yml` alone BEFORE the graph review is asked, so `cancel` left both files on disk, exited 0 through `sys.exit` and reported nothing — BDL-UX #192's sixth instance, on the branch a human adopter meets first (the review of `.20`, major 2). Since `.21` a run that wrote a graph file is judged however it ends: `init` contains no `sys.exit`, and the verdict itself declines to lint when nothing under `.beadloom/_graph/` changed during the run, which is what keeps the OTHER cancelled answer — the re-init prompt, asked before any writer runs — correctly unjudged. `--yes --mode both` is judged — its reindex was moved to the end of `non_interactive_init` in `.14`, because from inside the bootstrap block it produced an index that predated the `imported.yml` the same run went on to write, and `init` reported clean over it while the adopter's next `lint --strict` exited 1; since BDL-083 S2e it refuses a project root below the git root with exit 1, before any writer runs (BDL-UX #325)

## Testing

Tests in `tests/integration/services/mcp_server/test_mcp_server.py` and `tests/integration/services/mcp_server/test_mcp_new_tools.py` verify each read/write handler directly (without MCP transport). `TestMcpProtocolHandlers` additionally drives the registered `tools/list` and `tools/call` entries the way the runner does — including the unknown-tool in-band error — so a protocol-layer change cannot pass on `create_server` merely returning an object. The process-tools are tested in `tests/integration/services/mcp_server/test_mcp_process_tools.py` (with the `bd` seam + gate mocked — `complete_bead` is asserted to REFUSE on a red gate and to close on green) and the seam itself in `tests/integration/services/bd_seam/test_bd_seam.py`. The package's other half — the derived population of `bd` call sites the seam is the boundary of — is in `tests/unit/services/bd_seam/test_bd_call_sites.py`, and what each answer that came back actually covers is in `tests/unit/services/bd_seam/test_bd_answers.py`; both are described in [the bd Seam DOC](components/bd-seam/DOC.md). Their pins over this repository's own call sites are self-checks, in `tests/self_check/process/test_bd_call_sites.py` and `tests/self_check/process/test_bd_answers.py`.
