# MCP Server

Beadloom's MCP server uses stdio. Its catalog includes fourteen architecture
tools and two workflow operations. A scoped executor receives only the
workflow pair. A project without an active binding can inspect its current
capabilities. A transition requires a verified host. Review the
[API changes](../guides/public-api.md#workflow-changes) and
[upgrade procedure](../guides/workflow-upgrade.md) before switching a project.

## Managed workflow

If the host cannot read `.beadloom/flow.yml`, diagnose the file with
[`beadloom config-check`](cli.md#beadloom-config-check) in the project
root. An invalid declaration keeps the earlier task writers disabled.
A tagged value can fail during YAML construction even when its syntax
parses. An oversized declaration also keeps earlier writers disabled.
A protective refusal cannot establish a valid work binding. Repair the input manually. The CLI's `--fix` option cannot
restore that value. Verify the binding before retrying a transition.

| Tool | Purpose |
|---|---|
| `work_inspect` | Discover the workflow, preview templates, or read a planning key or task ID without claiming work. |
| `work_apply` | Submit a versioned action through the same authority as [the CLI](cli.md#managed-transitions). |

Read the input schemas from `tools/list`. Pass the object directly as the
`arguments` of a `tools/call` request. For example, inspect a task by ID.

```json
{
  "name": "work_inspect",
  "arguments": {"task": "shop-93c"}
}
```

The [inspection schema](../../src/beadloom/application/work/work-inspect.v1.schema.json)
defaults `contract_version` to 1. Start with `{"entry":"start"}`. Supply a bare
`key` or `task` to inspect work, or use one of the four named entries with the
[same selectors as the CLI](cli.md#beadloom-flow). For instance,
`{"entry":"templates","document":"ISSUE"}` reads a template without creating a file.

A managed read returns project guidance, the relevant role and command
instructions and their sources. A retained assignment with open predecessors
has no write receipt. For `work_apply`, complete an offered template from `requests`.
The [transition schema](../../src/beadloom/application/work/work-apply.v1.schema.json)
requires `contract_version` 1, `project`, `authority_epoch`, `context_receipt`,
`request_id`, `expected_version`, `action` and `input`. Include `task` and
`expected_claim_version` for task actions only. The server derives the command from
`action`. Preserve the issued fields, keep the receipt private and use one request
ID per intent. A verified retry of the same creation intent with a new
ID returns the original assignment graph and receipt. The `dependencies`
map uses allocated task IDs. A task inspection provides the permitted
`document_paths` and distinguishes the original checkpoint author from
the current owner. Checkpoint replay preserves the verified versions in
`record_digests`. See [the CLI response fields](cli.md#managed-transitions)
for role-specific issue, review and protected-check data.

Parse the JSON in `content[0].text` and inspect `outcome`, even when the MCP call
succeeded. The protocol returns `ok`, `refused`, `conflict`, `partial`, `invalid` or
`unavailable`. A blocked action may include `guard` with `rule`, `coverage` and
`enforcement_point`. A partial write names verified and pending destinations in
`effects`. After a partial result or lost reply, inspect the task or key again and
match `pending_request` before resuming the same request ID with fresh context.
See the [workflow guide](../guides/agentic-flow.md) for the action sequence.

The server lists the generic pair in place of `task_init`,
`bead_context`, `complete_bead` and `checkpoint`. Calls to those names return
`outcome=refused` and `reason=outside_workflow` in every project. A scoped
session returns that refusal for every tool outside the pair. Workflow requests are
routed before opening the graph cache. The architecture tools still require
an index. A client cannot supply a different project root in a tool request.

The host launcher may hand a CLI or stdio process a preconnected Unix
socket pair. `BEADLOOM_WORK_FD` identifies an inherited descriptor. The
launcher authenticates the principal, supplies the workspace and runs
`application.work.protocol.serve` on its own endpoint. It keeps writer credentials out of the
client process. No endpoint, executable or secret is loaded from a
checkout. Without a trusted channel the commands cannot mutate work.

## Specification

### Transport

Start `beadloom mcp-serve [--project DIR]` over stdio. A graph database
is required for architecture requests. Discovery can start before indexing.
Without an index an architecture call returns an in-band error asking for
`beadloom reindex`. Configure the client separately. The server never edits a
client's server list or settings.

### Features

- **Auto-reindex** checks file modification times against `last_reindex_at` before
  architecture calls and runs `incremental_reindex()` when stale. Workflow requests
  bypass this path.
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

### Workflow calls

When the revision changes, use `work_inspect` to check the measured paths
and results before taking another assignment. Reviewers receive these facts
without the previous author's notes. If `allowed_actions` is empty, inspection
does not grant a claim. See [Managed workflow](#managed-workflow) for request
fields, refusal reasons and recovery.

## API

MCP server is implemented in `src/beadloom/services/mcp_server.py`:

- `create_server(project_root, *, work_host=None)` creates the server. An injected
  host or inherited workflow channel limits registration to the workflow pair.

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

The `bd` seam lives in `src/beadloom/services/bd_seam/client.py`, re-exported from the package so `from beadloom.services.bd_seam import run_bd` keeps its meaning: `run_bd(args, *, cwd=None)` returns a `BdResult(returncode, stdout, stderr)` (with `.ok`), and raises `BdUnavailableError` when `bd` cannot be run **to completion** — missing from PATH, present but not executable, wedged past the 60 s timeout, or answering in bytes that cannot be decoded. The message always names the underlying class — *bd could not be run to completion (TimeoutExpired: …)* — and `FileNotFoundError` keeps its own wording because installing `bd` is the one remedy a reader can act on. A non-zero *exit* is not this case: that is `bd` answering, and it comes back as a `BdResult`. Output is decoded with an explicit `utf-8` / `surrogateescape` codec rather than the ambient locale, so one non-UTF-8 byte in a bead title cannot turn a tool call into a crash (BDL-061.37). Tests patch this seam so the process-tools run without a real `bd` binary.

The CLI starts the server through `mcp_serve(*, project)` in
`src/beadloom/services/commands/setup.py`. The same module contains the following
[onboarding commands](../domains/onboarding/README.md). Their options belong to
the [CLI reference](cli.md).

- `setup_ai_techwriter(*, platform, project)` scaffolds an optional CI writer for
  GitHub or GitLab.
- `setup_branch_protection(*, repo_slug, branch, contexts, dry_run)` applies branch
  protection via `gh api`. Its default list covers eight hosted checks. The optional
  writer can be included in an explicit full list. `--dry-run` prints the payload locally.
- `config_check(*, fix, project)` reports configuration drift. It exits 1 on
  blocking drift or refused site, activity or import settings. Legacy adapters can
  be inspected for conversion. Repair can create missing project guidance and
  leaves client files alone.
- `init(*, bootstrap, preset, import_path, init_mode, non_interactive, force, project)` -- project initialization; also appends Beadloom's generated working set to the project's `.gitignore`, once, names the portal's output directory `/site/` there unless a line already decides it or `site/` already holds files (untracked files of the portal `docs site` wrote do not count, `beadloom-ujzb.24`), and says how many `.swift` files it did not read outside every `Package.swift` target (BDL-076). It does not scan a top-level folder holding that portal, and names the code beside a module it scanned (`Also scanned:`) and the code files it could not (`Not read:`). Since BDL-082 S2a it also names, after its `Index:` line, the code files of each language no installed parser reads (`_root._echo_unread_code`), and skips the older missing-parser warning where that line printed. Since BDL-080 S3 `--preset` accepts `fsd`, and `init` names the import aliases it wrote from a text scan of the bundler configs and the `lint:fsd` script it wrote or kept for a Feature-Sliced frontend; when only findings about the code fail the rules it wrote (layer and slice findings), its verdict says the code fails them, not the scaffold, and still exits 1. Four branches write a file under `.beadloom/_graph/` and all four end by running the Gate's `lint_step` over the tree and exit 1 when it does not pass, so no branch reports success over a graph that fails the rules on disk (BDL-067, closing BDL-UX #192; the wizard was added in `.6`, having been missed while the covering tests counted the two bindings of `bootstrap_project` rather than the three branches). The enumeration is over branches that WRITE rather than over branches that bootstrap, since `.17`. Until then `--import` and `--yes --mode import` were carved out — the first because it re-indexed nothing and told the adopter to run `beadloom reindex` next, the second because both of the verdict's headlines opened with *the graph this command just wrote*. Both reasons held only until the next `init` on the same tree: the wizard's re-init does not delete `.beadloom/`, so an `imported.yml` from an earlier run survived into a later bootstrap that wrote `domain-needs-parent` and met its unparented nodes, and the report named a writer that had not run (the review of `.16`, major 2). `--import` now re-indexes what it wrote before judging it. `--yes --mode import` still cannot meet an adopter's rules file, because `--yes` returns `skipped` over an existing `.beadloom/` and `--force` deletes it. One carve-out remains named rather than implied: the wizard's `edit` review answer, where the graph has just been handed to the user to edit by hand and nothing has re-indexed since. The wizard's `cancel` answer looked like a second carve-out and was never declared as one: `bootstrap_project` writes `services.yml` and leaves the adopter's `rules.yml` alone BEFORE the graph review is asked, so `cancel` left both files on disk, exited 0 through `sys.exit` and reported nothing — BDL-UX #192's sixth instance, on the branch a human adopter meets first (the review of `.20`, major 2). Since `.21` a run that wrote a graph file is judged however it ends: `init` contains no `sys.exit`, and the verdict itself declines to lint when nothing under `.beadloom/_graph/` changed during the run, which is what keeps the OTHER cancelled answer — the re-init prompt, asked before any writer runs — correctly unjudged. `--yes --mode both` is judged — its reindex was moved to the end of `non_interactive_init` in `.14`, because from inside the bootstrap block it produced an index that predated the `imported.yml` the same run went on to write, and `init` reported clean over it while the adopter's next `lint --strict` exited 1; since BDL-083 S2e it refuses a project root below the git root with exit 1, before any writer runs (BDL-UX #325)

## Testing

The tests under `tests/integration/services/mcp_server/` exercise architecture
handlers, protocol errors and refusal of retired operations. Some historical tests
call internal Python helpers directly. The registered workflow surface is covered
in `tests/integration/services/commands/`.

- `test_work_protocol.py` compares schemas and unbound reads with CLI responses.
- `test_work_refusals.py` checks scoped access, malformed requests, revocation
  and recovery after a lost reply.
- `test_work_processes.py` drives separate CLI and stdio MCP sessions.

See the [bd seam](components/bd-seam/DOC.md) for tracker transport tests and
coverage of tracker call sites.
