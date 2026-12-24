# Beadloom Architecture

<!-- beadloom:watches=graph,cli -->

> 📘 **reference** — overview/deep-dive, not tied to a single code symbol. It aligns with (does not replace) the generated [`/architecture` C4 overview](services/cli.md#beadloom-docs-site) on the published portal.

Beadloom turns Architecture as Code into Architectural Intelligence — structured, queryable knowledge about your system that humans and AI agents consume.

## System Design

The system is organized into six DDD domain packages, an application (use-case orchestration) layer, and two interface layers:

**Domains:**
1. **Context Oracle** (`context_oracle/`) — BFS graph traversal, context bundle assembly, code indexing, two-tier caching, FTS5 search, `why` impact analysis
2. **Doc Sync** (`doc_sync/`) — doc↔code synchronization tracking, stale detection, symbol-level hashing, docs audit, document shape and writing-standard quality checks
3. **Graph** (`graph/`) — YAML graph loader, diff engine, rule engine, import resolver (eleven languages, `_EXTENSION_LOADERS`), architecture linter, C4 diagram emitter, federation
4. **Onboarding** (`onboarding/`) bootstraps the graph, generates project guidance and documentation, and reports configuration drift. It preserves user-owned client settings. The previous composition and manifest readers support inventory of installations awaiting conversion.
5. **Infrastructure** (`infrastructure/`) — domain-agnostic SQLite database layer, health metrics, git-activity tracking, the configuration readers for where source (`scan_paths`) and documentation (`docs_dir`, `doc_roots`) live, the Python projects a monorepo holds (`python_projects.py`), where the git root stands against the project root (`git_root.py`, BDL-083 S2e), which node owns a file (`file_owner.py`, BDL-UX #342), the digest a file's freshness is judged by (`content_digest.py`, BDL-UX #370) and the path patterns a test is recognised by (`path_patterns.py`, BDL-UX #375)
6. **AI Agents** (`ai_agents/`) — governed AI-agent harnesses that ship inside the wheel; hosts the deterministic, seam-isolated **AI tech-writer** (`ai_agents/ai_techwriter/`, run via `python -m beadloom.ai_agents.ai_techwriter`). A **leaf consumer**: it may read `application`/`context_oracle`/`graph`/`doc_sync` APIs but must never be imported by the core domains or services (enforced by the `core-no-import-ai-agents` / `application-no-import-ai-agents` `forbid_import` rules).

**Application (use-case orchestration)** (`application/`) — composes the domains into end-to-end use cases. It owns:
- `reindex/` — the full + incremental reindex pipeline (drop → recreate → reload graph/docs/code/sync; SHA-256 `file_index` for incremental runs), a cohesion-split package
- `doctor.py` — graph + data integrity checks
- `status.py` — the read-side of `beadloom status` (index/coverage/health/trend counts + context-bundle metrics)
- `debt_report/` — architecture-debt aggregation, scoring, trend tracking, CI gating, a cohesion-split package
- `watcher.py` — file watcher for auto-reindex on change
- `gate.py` — the unified `beadloom ci` gate (reindex → lint → sync-check → docs audit → docs-quality → issue-log → readme-pair → doc-spaces → scope-check → config-check → doctor → optional federate), with its per-step exception boundary in `gate_boundary.py` and the `issue-log` leg in `gate_issue_log.py` (BDL-083 S1)
- `scope_base.py` — the base a branch is judged against: `--base` when named, else the merge-base with the branch this one was cut from, else the trunk. It is shared by `scope-check`, the Gate's ownership report and `review-brief` (BDL-083 S1d)
- `landing_slot.py` — the reading of the landing lock's slot from the export a push lands, behind `beadloom landing-check` and the `landing-order` precondition of `beadloom waves` (BDL-083 S2g, RFC D12)
- `pipeline_sources.py` and `gitlab_pipeline.py` — which pipeline files the room census reads (`config.yml` `rooms.pipelines`) and the jobs of a `.gitlab-ci.yml` (BDL-083 S2a, S2F1)
- [`work/`](domains/application/components/work-flow/DOC.md) owns the shared workflow policy, planning and approval records, transfers, role checks and evidence for the Gate. The [work host](domains/infrastructure/components/work-host/DOC.md) supplies the journal, isolation and protected-target interfaces.
- `guards/` evaluates named guards for `beadloom guard` and records results for `--liveness`. A reported guard result cannot by itself authorise a managed transition.
- `waves/` — the wave decision behind `beadloom waves` (BDL-061 S6): resolve each bead's declared node scope, decide from the graph which beads may run at once with one named reason per serialised pair, and check the plan-time precondition of each of the seven media every wave shares whatever its width, and hold each bead's declaration against the `## Axes` section its work item recorded, and build the clean room each bead measures in — derived from that bead and created rather than entered — a cohesion-split package
- `review_brief/` — the reviewer's input behind `beadloom review-brief` (BDL-061 S6): assemble the assignment, the declared scope, the specification documents, the bound scenarios and the changed files, and withhold the bead's own comments until a verdict is recorded
- `site/` — the portal package behind `beadloom docs site`, owned by the `site-generation` feature since BDL-076 K1 moved it out of `application/`'s own modules: `generate.py` (orchestrator), `architecture_view.py` and `architecture_card.py` (`architecture.data.json`), `landscape_view.py`, `landscape_map.py`, `node_pages.py`, `nav.py`, `about.py`, `published_docs.py`, `node_coverage.py` (the badge's coverage figure, BDL-UX #413), `mermaid_guard.py`, `metrics_history.py`, `dashboard/` (a cohesion-split package), and since BDL-076 slice 2 `site_config.py` (the `site:` block), `forge_routes.py`, `repository_link.py`, `scaffold.py` (writes the scaffold shipped under `src/beadloom/site_scaffold/`), `pages_workflow.py`, `pages_base.py`, and the project-text path `markdown_links.py`, `project_text.py`, `vitepress_markdown.py`, `markdown_positions.py`, `markdown_source.py`, `markdown_attrs.py`, `raw_html.py`; since BDL-080 `layer_rules_view.py` (every layer rule in the data file), `lint_reach.py`, `page_map.py`, `site_logo.py`, `repository_icon.py`, `favicon.py` and `source_ref.py`; and since BDL-081 R2 `moved_pages.py` (a node page removed from a section the node's page has left)

**Interface layers:**
- **Services** (`services/`) expose Click commands and a stdio MCP server. The full catalog contains 16 tools. Fourteen operate on the graph. The isolated worker catalog is limited to `work_inspect` and `work_apply`. Both transports call the workflow service in the application layer.
- **TUI** (`tui/`) — interactive terminal architecture workstation (Textual): dashboard, explorer, doc-status screens.

A `layers` rule in `.beadloom/_graph/rules.yml` enforces the direction `services / tui → application → domains` (the interface layers depend inward; domains never depend on the application or service layers).

### Node Kinds

The graph distinguishes the kinds of node it tracks:

| Kind | Doc | Annotation | Description |
|------|-----|------------|-------------|
| `service` | `services/<name>.md` | `# beadloom:service=<id>` | An interface/process boundary (CLI, MCP server, TUI) |
| `domain` | `domains/<name>/README.md` | `# beadloom:domain=<id>` | A DDD domain package |
| `feature` | `features/<name>/SPEC.md` | `# beadloom:feature=<id>` | A user-facing capability inside a domain |
| `component` | `<name>/DOC.md` | `# beadloom:component=<id>` | An internal/infra building block — the mirror of a `feature` for code that is not user-facing |
| `entity` / `adr` | — | — | Domain entities and architecture decisions |

These six are the kinds a rule's `kind:` matcher accepts (`graph.rules.types.VALID_NODE_KINDS`). The
graph loader accepts any other kind string. One spelling is an alias: a node declared `kind: site`
is stored and read as `service` (`graph.loader.KIND_ALIASES`, BDL-080), so the rules, the portal
and `docs generate` treat a portal as the service it is. This repository's `vitepress-site` node,
the portal scaffold, is declared `kind: service`.

The **`component` kind** (BDL-051) and the **`module-coverage` lint** (promoted to `severity: error`) together close the no-shadow-code gap: every `src` module with at least one symbol must be a tracked node (`feature` or `component`, or covered by a node's `source` — including a **directory** source like `tui/`) or named on a small, visible `exempt:` list in `rules.yml`. A new untracked module therefore fails `beadloom lint --strict` / `beadloom ci`.

---

## Specification

### Data Flow

The `application/reindex/` orchestrator drives the indexing pipeline, calling
each domain in order; the resulting SQLite index is then read back by Context
Oracle for context bundles.

```
YAML Graph Files (.beadloom/_graph/*.yml)
       ↓
   application/reindex/  (orchestrates the pipeline below)
       │
       ├─ graph/loader.py            → SQLite (nodes, edges, rules)
       ├─ graph/import_resolver.py   → SQLite (code_imports)
       ├─ doc_sync/doc_indexer.py    → SQLite (docs, chunks, search_index)
       ├─ context_oracle/code_indexer.py → SQLite (code_symbols)
       └─ (writes file_index, health_snapshots)
       ↓
   context_oracle/builder.py ← BFS traversal → context bundle (JSON)
       ↓                                       ↕ L1 memory / L2 SQLite cache
   services/cli.py / services/mcp_server.py / tui/ → user / AI agent
```

### SQLite Schema

The database is stored in `.beadloom/beadloom.db` and uses WAL mode for concurrent access.

**Core tables (9):**

| Table | Key columns | Description |
|-------|-------------|-------------|
| `nodes` | ref_id (PK), kind, summary, source, extra, lifecycle | Graph nodes (domain, feature, component, service, entity, adr, or any other kind the graph declares). `lifecycle` is `active`, `planned`, `deprecated`, `dead` or `external` |
| `edges` | src_ref_id, dst_ref_id, kind, contract_key (composite PK), extra, lifecycle, from_tests | Graph edges (part_of, depends_on, uses, implements, touches_entity, touches_code, and the contract edges produces / consumes, which carry a `contract_key`). `from_tests` is 1 on an edge whose importers are all recorded test files (BDL-UX #338), which a `layers` rule's `test_edges: exclude` leaves out |
| `docs` | id (PK), path (UNIQUE), kind, ref_id (FK→nodes), hash, metadata | Document index |
| `chunks` | id (PK), doc_id (FK→docs), chunk_index, heading, section, content, node_ref_id | Document chunks (max 2000 chars) |
| `code_symbols` | id (PK), file_path, symbol_name, kind, line_start, line_end, annotations, file_hash | Code symbols (function, class, type, route, component) |
| `sync_state` | id (PK), doc_path, code_path, ref_id (FK→nodes), code_hash_at_sync, doc_hash_at_sync, doc_hash_at_last_edit, synced_at, status, symbols_hash, file_symbols_hash, file_symbols, baseline_source | Doc↔code sync state. Four verdicts (`ok`, `stale`, `missing`, `unverified`); `baseline_source` records where the row's baseline came from — `index_build`, `carried` or `attested` — and is carried verbatim across a reindex, never promoted. `symbols_hash` is the whole NODE's symbol surface, `file_symbols_hash` this pair's OWN code file: only the second makes a pair stale, and a pair whose sibling moved is `unverified/sibling_symbols_changed` rather than a `stale` verdict nobody can discharge (BDL-UX #182). `file_symbols` is that file's surface as a list of `[name, kind]`, so a `symbols_changed` row can name what moved (BDL-UX #346; `''` never recorded, `'[]'` recorded empty) |
| `declared_docs` | declared_path (PK), doc_path, ref_id (FK→nodes) | Every doc path a node DECLARES in its `docs:` list, whether or not the file is on disk. A cache of the committed graph YAML, refreshed on reindex, so a declaration outlives the file it names |
| `reference_state` | doc_path (PK), watches, aggregate_hash, status | Surface-drift baseline for reference docs that opt in with `<!-- beadloom:watches=... -->`. Kept apart from `sync_state` so the symbol-pair logic is untouched |
| `meta` | key (PK), value | Index metadata (key-value) |

**Infrastructure tables (8):**

| Table | Key columns | Description |
|-------|-------------|-------------|
| `health_snapshots` | id (PK), taken_at, nodes_count, edges_count, docs_count, coverage_pct, stale_count, isolated_count, extra | Trend tracking across reindexes |
| `file_index` | path (PK), hash (SHA-256), kind (graph/doc/code), indexed_at | Incremental reindex support |
| `bundle_cache` | cache_key (PK), bundle_json, etag, graph_mtime, docs_mtime, created_at | L2 persistent context cache |
| `search_index` | ref_id, kind, summary, content | FTS5 virtual table for full-text search |
| `code_imports` | id (PK), file_path, line_number, import_path, resolved_ref_id, file_hash | Import relationships between files |
| `rules` | id (PK), name (UNIQUE), description, rule_type (free-form `TEXT`; the loader owns the vocabulary — BDL-061 S4 dropped the CHECK that restated it and broke every existing DB on a new rule type), rule_json, enabled | Architecture rules from rules.yml |
| `graph_snapshots` | id (PK), label, created_at, nodes_json, edges_json | Point-in-time architecture graph captures for drift detection |
| `foreign_edges` | src_ref_id, dst_ref_id, kind, extra, lifecycle, contract_key | Declared cross-repository edges. Separate from `edges` because a foreign endpoint cannot satisfy the FK to local nodes; `beadloom export` unions them into the federation artifact |

**Test tables (3, BDL-074 C1):** test files are indexed apart from code, so they never become
code symbols, module coverage or code ownership.

| Table | Key columns | Description |
|-------|-------------|-------------|
| `test_files` | path (PK), kind, ref_id, placement, test_count, file_hash | Every test file the recorded layout reads, the node it binds to and how: `placement` is `mirror`, `override`, `beside_code`, `named` or `imported` (a flat Python test, when the layout declares `flat_tests`, BDL-078) when bound, and `unowned`, `unplaced` or `other_kind` when not |
| `test_imports` | id (PK), file_path, line_number, import_path, resolved_ref_id | A test file's imports, in the shape of `code_imports`, read by `test_import_boundary` |
| `test_overrides` | ref_id, prefix (composite PK) | The `tests:` path prefixes a node declares in its graph YAML |

### BFS Algorithm

Context Oracle uses BFS with edge prioritization:

| Priority | Edge type | Description |
|----------|-----------|-------------|
| 1 | part_of | Component is part of |
| 2 | touches_entity | Touches entity |
| 3 | uses / implements | Uses / implements |
| 4 | depends_on | Depends on |
| 5 | touches_code | Touches code |

BFS traverses the graph bidirectionally (outgoing + incoming edges), sorting neighbors by priority.

Default parameters:
- `depth` = 2 — graph traversal depth
- `max_nodes` = 20 — node limit per bundle
- `max_chunks` = 10 — text chunk limit per bundle

### Rules Engine

Architecture rules are defined in `.beadloom/_graph/rules.yml` (schema version 3) and enforce boundaries between graph nodes. The YAML key on each rule selects its type.

**Rule types** — the 17 authoring keys `load_rules` dispatches, parsed and evaluated by the `graph/rules/` package and orchestrated by `graph/linter.py`. A rule declares exactly one of them; this repository configures 28 rules across them:

| YAML key | Semantics | Example |
|----------|-----------|---------|
| `deny` | Forbid `depends_on`/import relationships between matched nodes | `domain:* → service:*` — domains must not depend on services |
| `require` | Require edges from matched nodes to targets | Every `domain:*` must have a `part_of` edge to the `beadloom` service |
| `forbid` | Forbid specific edge patterns between tagged node groups | Nodes tagged `ui-layer` must not have `uses` edges to `native-layer` |
| `layers` | Enforce layered architecture direction | Top-down: services → domains → infrastructure |
| `forbid_cycles` | Detect circular dependencies in the graph | No cycles on `uses`/`depends_on` edges |
| `forbid_import` | Control file-level import boundaries | Files in `src/beadloom/tui/**` must not import `beadloom/infrastructure/**` — note the two vocabularies: `from` matches the **file path**, `to` the **dotted import path with dots → slashes** (no source root). A `src/`-prefixed `to` matches nothing (BDL-UX #172) |
| `check` | Enforce complexity / coverage limits per node | `max_symbols: 180` per domain — counting the symbols a node OWNS, nested nodes excluded (Beadloom's `domain-size-limit`; see the recalibration note below) |
| `unregistered_feature_candidate` | Report a source directory with enough symbols to deserve a node and no node declaring it (BDL-051) | default severity `warn` |
| `module_coverage` | Report a source module under `source_root` that no node tracks (BDL-051) | default severity `warn`; `exempt` entries carry a reason |
| `scenario_coverage` | Bind behaviour-bearing nodes to executable Gherkin scenarios, both ways (BDL-061 S4) | default severity `warn`; `for` / `features` / `references` / `non_behavioural` — see the [BDD guide](guides/bdd-scenarios.md) |
| `doc_area_coherence` | Hold a graph to the source-to-docs placement convention derived from the graph itself (BDL-062) | default severity `warn`, raised to `error` here; `threshold` / `min_support` — no layout literal appears in the rule |
| `summary_facts` | Check a number stated in a node `summary` against the fact the project computes (BDL-062) | default severity `warn`, raised to `error` here; a fact the project cannot compute is reported `unverifiable`, never clean |
| `test_binding` | Report a test file bound to no node (`files` leg) and a node with no bound test file, its own or a `part_of` descendant's (`for` leg) (BDL-074) | default severity `warn`; this repository declares the file leg at `error` and the node leg at `warn`, as two rules |
| `test_import_boundary` | `forbid_import` over the imports of test files, narrowed by `of` to tests of a matching node (BDL-074) | default severity `error`; `tests/unit/**` of a `layer-domain` node must not import `beadloom/infrastructure/**` |
| `scenario_binding` | A scenario's `@node:` tag names the node folder its feature file sits in (BDL-074) | default severity `warn`, raised to `error` here; whether the scenario's steps EXECUTE that node is not judged |
| `slice_public_api` | An import into a Feature-Sliced slice from outside it lands on a public API entry: the slice's `index`, or an `@x/<B>` API the slice opens to slice B alone; with `fsd-shared` / `fsd-app` in its tags, a segment of `shared` or `app` is entered through its `index` or, in `shared/ui` and `shared/lib`, a per-component index. Judged over the imports the reindex resolved (BDL-080, BDL-082) | default severity `error`; this repository's `site-fsd-public-api` over the site's `fsd-pages`, `fsd-widgets`, `fsd-features` and `fsd-entities` slices |
| `slice_shape` | A slice's top holds no folder named in `discouraged:` (Steiger's 69 names by default) and not in `segments:` (`ui model lib api config` by default), and no code file but its `index`; a slice group's top holds no code (BDL-080, BDL-082) | default severity `error`, lowered to `warn` here (`site-fsd-slice-shape`) |

**The Feature-Sliced rules, by the specification** (BDL-082). The FSD rules read
feature-sliced.design 2.1. An entity B may import a sibling entity A through `entities/A/@x/B`, the
cross-import API A opens to B alone: the reindex records `via: "@x"` on the derived edge when every
import behind it goes through that API, and a `layers` rule accepts the edge only on the layer its
`layers:` list names `entities`, as the specification says ("only use this notation on the Entities
layer"). Steiger accepts `@x` on every layer, so `features/a/@x/b` is a finding here and clean
there. A slice group (`features/auth/{login,register}`) shares no code at its top. `init` 9.0.0
read a group as one slice; since BDL-082 S2 it writes a node per slice in it,
`<layer>-<group>-<slice>`. A folder of a sliced layer holding neither a standard segment nor an
`index` is a group when it has no code file at its top and a slice below it, at any depth, or
when it has code at its top and a folder in it holds a standard segment, and one slice
otherwise. Custom segments are fine when named by purpose (`analytics/`), and the names the
specification and Steiger discourage (`components/`, `hooks/`, `types/`) are findings. `shared`
and `app` are made of segments with a public API each, judged when the public-API rule carries
their tags, as the rule `init` writes does since BDL-082 S2, and neither layer nor its segments is
judged for shape, so `app/store` is clean here where Steiger reports it. The full rules, findings and differences are in
the [rule-engine SPEC](domains/graph/features/rule-engine/SPEC.md).

> Internally each parsed rule carries a `rule_type` string (`deny` / `require` / `forbid` / `layer` / `forbid_import` / `cardinality` / `scenario_coverage` / `doc_area_coherence` / `summary_facts` / `test_binding` / `test_import_boundary` / `scenario_binding` / `slice_public_api` / `slice_shape` / …) used by the evaluators; the **authoring key** in `rules.yml` is the column above.
>
> The two counts above differ because they count different things: 17 is how many keys the loader accepts, 28 is how many rules this repository declares. Only the second is checked by `docs audit` — the fact it is checked against is named `rule_type_count` and computes `SELECT COUNT(*) FROM rules`, which is the instance count, not the type count (BDL-UX #179).

**Evaluation:**
- `deny` rules are checked against the `code_imports` table: resolved import ref_ids are matched against rule patterns
- `require` rules are checked against the `edges` table: nodes matching the `for`/`from` pattern must have the specified edge kind to the target
- Node matchers support an optional `exclude` field (list of ref_ids) to exempt specific nodes from rule matching, and an optional `tag_prefix` that selects a node carrying any tag beginning with it (BDL-080: `fsd-` selects a slice of every Feature-Sliced layer)
- `unless_edge` exemptions allow otherwise-forbidden imports when a specific edge kind exists between the nodes
- `forbid` rules check edge patterns between nodes matching tag selectors
- `layers` rules verify dependency direction across ordered architectural layers
- `forbid_cycles` uses an iterative WHITE/GREY/BLACK colored DFS (in `graph/rules/cycles.py`) to find circular dependency paths, reporting each unique cycle once
- `forbid_import` rules query the `code_imports` table for forbidden cross-boundary imports; a rule whose glob matches **zero** candidates anywhere in the index is itself reported (`rule_type: rule_liveness`, `warn`) rather than counted clean, and `exempt:` entries — which baseline a pre-existing crossing and must carry `reason` + `until` — are reported the same way once they suppress nothing, or once an `until:` that leads with an ISO date passes while they still suppress something. What the remaining entries excused is counted on every run (`violations_suppressed`), so `0 violations` cannot mean `0 violations we counted` (BDL-061.49)
- `check` rules count symbols/files per node (cardinality) and verify module coverage; `module-coverage` is `severity: error`
- **Every** rule type reports its own inertness, not only `forbid_import`: a matcher selecting no node, an edge kind the graph does not have, a `check` with no threshold, a `source_root` with no module. A rule that cannot match is otherwise indistinguishable from one that passed, and both read as `N rules evaluated, 0 violations`. Severity depends on how much the rule stood down. A **partial** inertness — one dead glob beside nine live ones, an exemption that excuses nothing, a matcher selecting no node while the rule's other legs still fire — is `warn` whatever the rule declares: it describes the *configuration*, not the code, and `error` would turn an adopter's green pipeline red on upgrade. A **total** stand-down, where the rule could check NONE of its population, carries the severity the project declared. At that point "found nothing wrong" and "never ran" are the same output, and a project that deliberately escalated the rule has had its escalation evaporate exactly when it mattered (BDL-062 `.9`, BDL-UX #195). What that costs an adopter depends on the severity the rule ships: `doc-area-coherence` ships `warn` and still reports `warn`, so nothing changes for anyone, while `graph-summary-facts` ships `error` and will block a project whose summaries state no checkable number — measured on a graph `beadloom init --mode bootstrap` produced, 0 of 3 summaries state one, so that run is reachable rather than exotic. `severity: warn` on the rule is the one-key opt-out (BDL-062 `.14`). `module_coverage`, `scenario_coverage` and `unregistered_feature_candidate` still report a total stand-down at `warn`; all three ship `warn`, so only a project that escalated them is affected (BDL-UX #197). `lint`'s summary carries `rules_inert` so the advertised rule count cannot over-claim (BDL-UX #172)

**Output formats:**
- **Rich** — human-readable with Unicode indicators (✓, ✗, ▲, ▼)
- **JSON** — structured violations array + summary
- **Porcelain** — machine-readable, one TAB-separated line per violation
- **GitHub** — GitHub Actions `::error` annotations

**CLI:** `beadloom lint [--strict] [--fail-on-warn] [--format rich|json|porcelain|github] [--no-reindex] [--staged]`

The `--strict` flag exits with code 1 on `error`-severity violations (for CI/CD), and
`--fail-on-warn` exits 1 on any finding a rule decided, warnings included. Rules support `error`
and `warn` severity levels. A third level, `info`, is a statement and not a verdict: a
`forbid_import` or `test_import_boundary` rule whose `to:` glob can match an import path and
matches none today reports `nothing_to_ban` at `info`, which neither `--strict` nor
`--fail-on-warn` exits on (BDL-083 S1b). `--staged` keeps the findings of the nodes that own a
path the commit stages, for the pre-commit hook (`graph/lint_scope.py`, BDL-083 S1a).

> **`domain-size-limit`: 200 → 280 (BDL-059 S3) → 290 (BDL-060 S4) → 180 (BDL-UX #144).** The first two moves were threshold recalibrations under the OLD metric, where `max_symbols` counted every file under a node's path prefix — so an in-domain split changed nothing and the honest option was to raise the bar for legitimately large bounded contexts.
>
> The last move is different in kind: the **metric changed meaning**. `max_symbols` now counts the symbols a node OWNS — files under its source minus files owned by a more specific node — which is what makes the rule's own remedy work: carving a subpackage into its own node genuinely relieves the parent. Under the new metric this repo's largest owner is `application` at 150 (it was 284 under prefix counting), so 290 could never fire again; 180 restores the signal with ~20% headroom.
>
> One consequence is stated openly: this measures a node's OWN code, not its bounded context's total size. A domain carved into many features owns little and will not trip the rule however large its subtree grows. That is a genuinely different signal, tracked as BDL-UX #158 rather than smuggled into this threshold. The limit stays a `warn` signal for re-scoping, never a target.

### Node Tags

Nodes can be assigned tags for use in rule matching:

```yaml
# In services.yml
nodes:
  - ref_id: my-feature
    kind: feature
    tags: [ui-layer, presentation]
```

Tags are arbitrary strings. Rules reference them via `{ tag: <tag-name> }` node selectors, which
the `forbid` and `layers` rules use (their internal `rule_type` is `forbid` and `layer`).

### Cache Architecture

Context bundles use a two-tier cache. No response time is measured for it, so this document
states none (BDL-UX #322):

**L1 — In-memory (ContextCache):**
- Key: `(ref_id, depth, max_nodes, max_chunks)`
- Invalidation: mtime comparison against `.beadloom/_graph/` and docs directories
- Cleared on reindex

**L2 — SQLite (SqliteCache):**
- Table: `bundle_cache`
- Key: `"<ref_id>:<depth>:<max_nodes>:<max_chunks>"`
- Survives MCP server restarts
- Invalidation: mtime-based, same as L1

**ETag validation:**
- Format: `"sha256:<first-16-hex-chars>"` of sorted bundle JSON
- Returned on cache hit with `cached: true` and `unchanged_since` timestamp
- Clients skip re-fetching if ETag is unchanged

### Incremental Reindex

The `file_index` table tracks SHA-256 hashes of all indexed files (graph YAML, docs, source code).

**Process:**
1. Scan relevant files across graph, docs, and source directories
2. Compute SHA-256 hash per file
3. Compare with stored `file_index.hash`
4. Only re-parse files with changed hashes; skip unchanged
5. Update `file_index` with new hash and timestamp
6. Return `ReindexResult` with `nothing_changed` flag

When nothing changed, the CLI displays current DB counts instead of "0 indexed".

### Health Snapshots

Each reindex captures a health snapshot:

| Metric | Description |
|--------|-------------|
| `nodes_count` | Total graph nodes |
| `edges_count` | Total graph edges |
| `docs_count` | Total indexed documents |
| `coverage_pct` | % of nodes with linked docs |
| `stale_count` | Stale sync_state records |
| `isolated_count` | Nodes with zero edges |

**Trends:** compared against the previous snapshot, displayed as `▲ +8%`, `▼ +2`, etc. Arrows are inverted for "bad increase" metrics (stale, isolated). Snapshots persist across reindexes.

### Architecture Snapshots

`beadloom snapshot` manages point-in-time captures of the architecture graph for historical comparison.

**Commands:**
- `beadloom snapshot save [--label LABEL]` — save current graph state
- `beadloom snapshot list` — list saved snapshots
- `beadloom snapshot compare OLD_ID NEW_ID [--json]` — compare two saved snapshots

Snapshots are stored in SQLite and enable architecture drift detection across releases.

### Agent Prime

`beadloom prime` outputs a compact project context (target: ≤2000 tokens) for AI agent session initialization.

**Sections:**
1. Project metadata (name, version)
2. Architecture summary (node counts by kind, symbol count)
3. Health metrics (stale docs, lint violations, last reindex)
4. Architecture rules (from rules.yml)
5. Domain list (all domain nodes with summaries)
6. Stale docs (doc/code path pairs)
7. Lint violations (evaluated without reindex)
8. Key CLI commands (reference table)
9. Agent instructions (workflow guidance)

**Output formats:** Markdown (default), JSON.

**Graceful degradation:** works without DB (static-only mode with warning).

### CI Gate

`application/gate.py` combines project checks in `beadloom ci`. The report lists
the checks that ran and the reason for each skip. It covers the index,
architecture, document freshness, facts, quality, project records, scope,
configuration, graph health and any requested federation checks. Output
formats are `rich`, `json` and `github`. The same command runs in the local
pre-push hook and CI. The pre-push hook refuses a push if it cannot invoke
Beadloom or obtain a verdict from the saved report.

`ERROR` is a step that raised (BDL-083 S1e). Each step runs through
`application/gate_boundary.run_bounded`, so an exception becomes that step's `ERROR`
with the exception's class and message, the gate fails, and the steps after it still run.
The verdict reads `FAIL — N step(s) crashed: <steps> — gate blocked`. The room census, the
coverage report and the ownership report are derived after the steps through
`derive_bounded`. One that raises is absent with its reason, and the steps' verdict stands.

`WARN` is a fourth outcome, not a softer pass: a step sets `not_verified` when it ran,
found nothing wrong, and could not establish that there was nothing to find. It does not
change the exit code, so no adopter's green project turns red on upgrade, and it does not
print the word that would claim more than the run knows.

### Freshness rests on git, not on the database

`.beadloom/beadloom.db` is a derived cache: git-ignored, per-machine, rebuilt by any
`reindex --full`, and absent on every fresh CI checkout. A baseline kept only there is
destroyed by the act that most needs it — a rebuilt index adopted the current tree as its
own baseline, so `sync-check` reported every pair fresh by construction (BDL-UX #175). Two
baselines therefore live outside it, both committed:

1. **Freshness — git.** Each `sync_state` row records its `baseline_source`. One fabricated
   at index-build time that would otherwise read `ok` is corroborated against `HEAD` through
   a single `git status --porcelain -z -uall`; where git cannot answer, the pair reads
   `unverified` rather than fresh. A `carried` baseline is copied verbatim across a reindex
   and never promoted, so a fabricated one does not become earned by being copied.
2. **Surface size — `.beadloom/sync-surface.json`.** Committed, and written only by the
   deliberate `sync-check --record-surface`. A later run whose declared surface fell says so
   with both numbers. A ratchet only works if lowering it is a deliberate act left in the
   history, so no ordinary run rewrites the ledger — a check that silently re-records the
   number it is checking against re-attests without evidence (BDL-UX #163).

Two consequences for anyone scripting around the index. Deleting the database and rebuilding
is no longer a way to reach a green `sync-check`, and the retired instruction to verify on a
clean database — right for `lint`, vacuous for `sync-check` — must not come back. What a green
still does not prove is stated rather than left to be found: the git leg compares the working
tree against `HEAD`, so it cannot judge whether a long-committed document still describes its
code. `--since <ref>` answers that, and an incremental reindex keeps the stronger accumulated
index baseline where one exists.

### Managed workflow

The 10.0.0 candidate exposes the same workflow definition through the
CLI and MCP. The installed package contains the runtime. Operators run
the [offline conversion kit](guides/workflow-upgrade.md#preview-an-isolated-copy)
from the matching source archive. A first read of
`beadloom flow` lists the commands and the state of each control. A scoped
read such as `beadloom flow --task shop-93c --json` resolves what the current
role may see. The worker does not need the previous session's conversation.

```text
CLI flow commands                         MCP work_inspect / work_apply
         \                                      /
          +-------- verified host session -----+
                             |
                WorkHost and effective policy
                             |
           planning -> activation -> role transitions
                             |
          private journal, tracker, project documents
                             |
          detached proof -> workflow Gate -> protected checks
```

| Boundary | Responsibility |
|---|---|
| Project | Keep guidance in `.beadloom/flow/project.md` and additions in `roles/`, `commands/` and `templates/` beside it. The policy digest covers applicable content and mandatory duties. |
| Host | Authenticate the principal, bind the project and revision, check transition authority, protected integration and isolation together. A checkout file cannot issue credentials. |
| Read | Return role-specific instructions, scope, known blockers, evidence and allowed actions. An eligible scoped read can issue a short-lived context receipt. A reviewer does not receive the author's conclusions before the verdict. |
| Write | Validate the request and its receipt against current state. Journal effects and verify their destinations. The writer reconciles the tracker, ACTIVE, ROADMAP and Issues. |
| Transfer | Retire the old workspace before accepting another writer. Preserve the checkpoint author and the original task ID. Recovery verifies the recorded operation before completing missing effects. |
| Acceptance | Verify the candidate against the independently pinned assignment, measurement and review obligations. Final completion also needs the protected results for that exact head. It neither merges nor releases a branch. |

The ordinary CLI can inspect a local preview without a host. Managed
actions require a trusted launcher. A legacy project awaiting conversion
reports `workflow SKIP` with `migration_required` in the local Gate. This
is a diagnostic result only. When the workflow is required, unavailable
verification is an error. The operator must supply the trusted policy and
evidence channel outside the submitted tree.

The [operator guide](guides/workflow-upgrade.md) describes the single
conversion, backup and recovery. The offline conversion kit is distributed
with the release source, outside the installed wheel. The [user guide](guides/agentic-flow.md)
describes the four entry points and mandatory records. The optional
[AI tech-writer](guides/ai-techwriter.md) can propose documentation updates
in CI. A project can fulfil its documentation role without that service.

---

## Invariants

- All `ref_id` values are unique within the graph
- Edges reference only existing nodes (FK with ON DELETE CASCADE)
- A document is linked to at most one node via `ref_id`
- On full reindex all tables except `health_snapshots` are recreated (drop + create)
- WAL mode is enabled on every connection open
- Foreign keys are enabled per-connection

## Constraints

- **Code indexer** parses every extension in `_EXTENSION_LOADERS` via tree-sitter: `.py`, `.ts`, `.tsx`, `.js`, `.jsx`, `.go`, `.rs`, `.kt`, `.kts`, `.java`, `.swift`, `.m`, `.mm`, `.c`, `.h`, `.cpp`, `.hpp`. A `.vue` single-file component (`_SFC_SCRIPT_EXTENSIONS`) is read through its `<script>` blocks with the JavaScript grammar, and its template and style are not read. Reindex change detection reads the same set
- **Import analysis** covers Python, TypeScript, JavaScript, Go, Rust, Kotlin, Java, Swift, Objective-C, C and C++ over 17 file extensions — the keys of `context_oracle.code_indexer._EXTENSION_LOADERS`. `.vue` files are read for imports as well, through their script blocks. `supported_extensions()` narrows the loaders and `.vue` to the grammars actually installed, so a missing optional tree-sitter package removes an extension rather than failing the walk. The count of parsed languages is deliberately not written as a digit here: `language_count` in the audit's fact vocabulary means the languages this project is WRITTEN in (1), so a digit beside the word `languages` is read as a claim about that and reported stale
- Documentation root is configurable via `docs_dir` in `.beadloom/config.yml` (default: `docs/`)
- Documentation SPACES (TO-BE / AS-IS / WORKING) — their roots, kinds, intent documents and the
  WORKING freshness exemption — are configurable via `doc_roots` in `.beadloom/config.yml`
- Source scan paths are configurable via `scan_paths` in `.beadloom/config.yml` (default: `src`, `lib`, `app`)
- Graph is read only from `.beadloom/_graph/*.yml`
- Rules are read from `.beadloom/_graph/rules.yml`
- The 17 authoring keys `load_rules` dispatches: `deny`, `require`, `forbid`, `layers`, `forbid_cycles`, `forbid_import`, `check`, `unregistered_feature_candidate`, `module_coverage`, `scenario_coverage`, `doc_area_coherence`, `summary_facts`, `test_binding`, `test_import_boundary`, `scenario_binding`, `slice_public_api`, `slice_shape`. A rule declares exactly one of them, and `graph.rules.loader.AUTHORING_KEYS` is the single definition of the set
- `ai_agents` is a leaf consumer — never imported by core domains/services (`forbid_import` enforced)
- Maximum chunk size: 2000 characters
- Levenshtein suggestions: maximum 5, distance threshold = max(len/2, 3)

## Configuration

`.beadloom/config.yml`:

| Key | Default | Description |
|-----|---------|-------------|
| `languages` | all supported | File extensions to parse (e.g. `[".py", ".ts"]`) |
| `scan_paths` | `["src", "lib", "app"]` | Source directories to scan |
| `docs_dir` | `docs/` | Documentation root directory |
| `doc_roots` | see the [Document Kinds guide](guides/document-kinds.md) | Per-space roots, kinds, intent documents and the WORKING freshness exemption |
| `tests` | see [Getting Started](getting-started.md#configuration) | The test layout: roots (default `tests`, `test`, `spec`, `__tests__`, each where it exists, and only those that exist are named), kind folders, patterns by framework (a file name, or the end of a path such as `__tests__/**`), build-tool test trees, `beside_code` |
| `sync.hook_mode` | `warn` | Pre-commit hook mode: `warn` or `block` |
| `site` | the directory name, base `/`, no repository | The portal's identity: `title`, `description`, `base`, `repo_url`, `forges`; see the [`site:` reference](guides/vitepress-site.md#configuration-reference-site) |
| `activity` | no block | `exclude:`, the project's own machine-written files, left out of node activity; see [Getting Started](getting-started.md#configuration) |
