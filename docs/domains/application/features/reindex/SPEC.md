# Reindex

Full and incremental reindex pipeline for rebuilding the architecture graph database.

Source: `src/beadloom/application/reindex/` (package; decomposed by cohesion in BDL-059 S4 into `models`, `rules_loader`, `indexing`, `enrichment`, `sync_state`, `change_detection`, `full`, `incremental`; BDL-074 C1 added `test_index` and BDL-082 S2a `unread_code`; with the package `__init__` re-exporting the stable public + back-compat surface)

## Specification

### Purpose

The reindex module orchestrates the complete data pipeline that transforms YAML graph definitions, Markdown documentation, and source code into a queryable SQLite database. It provides two modes: a full reindex that drops all tables and rebuilds from scratch, and an incremental reindex that checks files and the rules for selecting planning documents. The incremental path uses SHA-256 file hashes stored in a `file_index` table to detect changes, and falls back to full reindex when graph YAML files change or no prior file index exists. Every path the index stores — `file_index`, `code_symbols`, `code_imports`, `docs`, `declared_docs` and the pairs derived from them — is written as `relative_to(root).as_posix()`, with forward slashes on every platform (BDL-083 S2f, RFC D11): until then a Windows checkout stored backslashes, which no `source:` matched. An index an older version built on Windows is rebuilt by `reindex --full`, and `doctor` names it.

### Data Structures

#### ReindexResult (dataclass)

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `nodes_loaded` | `int` | `0` | Number of graph nodes loaded from YAML (full reindex) or live-DB total (incremental) |
| `edges_loaded` | `int` | `0` | Number of graph edges loaded from YAML (full reindex) or live-DB total (incremental) |
| `docs_indexed` | `int` | `0` | Number of Markdown documents indexed |
| `chunks_indexed` | `int` | `0` | Number of document chunks created |
| `symbols_indexed` | `int` | `0` | Number of code symbols extracted (full reindex) or live-DB total (incremental) |
| `imports_indexed` | `int` | `0` | Number of code imports resolved |
| `rules_loaded` | `int` | `0` | Number of architecture rules loaded from `rules.yml` |
| `test_files_indexed` | `int` | `0` | Test files recorded in `test_files` (BDL-074 C1) |
| `test_files_unplaced` | `int` | `0` | Of those, the files not under a kind folder, which bind to no node |
| `nothing_changed` | `bool` | `False` | `True` when the incremental checks find no change, including the planning document selection rules |
| `errors` | `list[str]` | `[]` | Errors encountered during reindex: a graph declaration the load cannot honour, and since BDL-UX #449 each `docs:` entry refused for resolving outside the docs directory. The CLI prints each as an `[ERR]` line and still exits 0 |
| `warnings` | `list[str]` | `[]` | Non-fatal warnings (e.g., duplicate doc references) |
| `infos` | `list[str]` | `[]` | What the graph load read differently from how a file wrote it, with nothing to fix: a kind read through its alias (BDL-080 S1a, from `GraphLoadResult.infos`; filled by the full path, which is the one that loads the graph) |
| `activity_history` | `GitHistory \| None` | `None` | The history a full reindex measured activity on (BDL-078 `beadloom-btkd.9`); `None` on an incremental run, outside git, or when no node has a source |

### Constants

#### `_TABLES_TO_DROP`

Ordered list of tables dropped during full reindex. Order matters for foreign key constraints:

```python
_TABLES_TO_DROP = [
    "search_index", "test_imports", "test_files", "test_overrides",
    "sync_state", "code_imports", "rules", "code_symbols", "chunks",
    "docs", "refused_docs", "declared_docs", "edges", "nodes", "meta",
]
```

#### `_CODE_EXTENSIONS`

Frozen set of file extensions scanned for code symbols. Since BDL-UX #375 it is
`infrastructure.scan_paths.CODE_EXTENSIONS`, re-exported here under its old name, so that
`sync-check`'s untracked-file check, a domain, reads the same set:

```python
_CODE_EXTENSIONS = frozenset({
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".go", ".rs",
    ".kt", ".kts", ".java", ".swift", ".m", ".mm", ".c", ".h", ".cpp", ".hpp",
})
```

`.mjs` and `.cjs` joined in BDL-080 S3a (closing `beadloom-zd4m`). Since BDL-UX #376 every
other reader of "is this file code" reads this set too: the onboarding scanner (less the `.swift`
`init` reads through `Package.swift`), `beadloom watch` and the TUI's file watcher (beside the
graph's YAML and the documents). A test reads the source tree and fails when any other module
writes a set of extensions spanning two language families. The reindex and the change
detector both read this one set, so a `.mjs` file is indexed, hashed and re-read like a `.js`
one. Measured on this repository: the four `.mjs` files under `site_scaffold` became indexed
and paired with `docs/services/vitepress-site.md`.

#### `_EXT_TO_LANG`

Mapping of file extensions to language labels for route extraction:

```python
_EXT_TO_LANG: dict[str, str] = {
    ".py": "python", ".ts": "typescript", ".tsx": "typescript",
    ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript", ".cjs": "javascript",
    ".go": "go",
    ".java": "java", ".kt": "kotlin", ".kts": "kotlin",
    ".graphql": "graphql", ".gql": "graphql", ".proto": "protobuf",
}
```

#### `_DEFAULT_SCAN_DIRS`

Default source directories when `config.yml` has no `scan_paths`:

```python
_DEFAULT_SCAN_DIRS = ("src", "lib", "app")
```

### Full Reindex Pipeline

`reindex(project_root, *, docs_dir=None)` executes the following steps in order:

| Step | Action | Module |
|------|--------|--------|
| Before opening the database | Check project configuration and resolve both document sources | `document_sources` |
| 0 | Snapshot sync baselines (`symbols_hash`, `file_symbols_hash`, `file_symbols`, two-phase hashes and baseline PROVENANCE from `sync_state`) | `_snapshot_sync_baselines` |
| 1 | Drop all tables (`_TABLES_TO_DROP`) | `_drop_all_tables` |
| 2 | Create schema | `infrastructure.db.create_schema` |
| 3 | Load YAML graph from `.beadloom/_graph/*.yml` | `graph.loader.load_graph` |
| 3a | Copy each node's `tests:` declaration into `test_overrides`; a declaration that is not a list of path strings becomes a warning and binds nothing | `test_index.record_declared_test_overrides` |
| 3b | Store deep config in root node's `extra` | `onboarding.config_reader.read_deep_config` |
| 4 | Record graph declarations in `declared_docs` even if the directory is absent. Record refusals in `refused_docs` and `errors`. | `record_declared_docs` |
| 4b | Index the Markdown files if the reference directory exists | `doc_sync.doc_indexer.index_docs` |
| 4c | Index the TO-BE space in place, from the configured `doc_roots` | `index_to_be_space` → `doc_sync.doc_indexer.index_space_documents` |
| 5 | Extract and index code symbols from source files | `context_oracle.code_indexer.extract_symbols` |
| 5b | Extract code imports and create `depends_on` edges, then the Expo bridge `uses` edges; the `imports.aliases:` pairs are read here (`application.import_aliases.import_aliases`) and passed as `aliases=` | `graph.import_resolver.index_imports` |
| 5c | Load architecture rules from `.beadloom/_graph/rules.yml` | `graph.rule_engine.load_rules` |
| 5e | Analyze git activity (changed lines, roll-up into boxes, relative levels, the project's `activity.exclude` patterns) and store in `nodes.extra` | `_store_git_activity` |
| 5f | Extract API routes and store in `nodes.extra` | `_extract_and_store_routes` |
| 5g | Populate `file_index` — BEFORE anything derives ownership from it | `_populate_file_index` |
| 5h | Index test files into `test_files` / `test_imports` and rebuild every node's `extra["tests"]` from the binding | `test_index.index_test_files` |
| 5i | Record on every derived `depends_on` edge whether only tests import through it (`edges.from_tests`, BDL-UX #338). After 5h, because the test index says which files are tests and the edges were derived before `test_files` existed | `graph.import_resolver.mark_test_edges` |
| 6 | Build `sync_state` with preserved symbol hashes for drift detection | `_build_initial_sync_state` |
| 7 | Populate FTS5 search index | `context_oracle.search.populate_search_index` |
| 8 | Clear `bundle_cache`, set meta, take health snapshot | Multiple internal functions |
| 9 | Store parser fingerprint | `_store_parser_fingerprint` |

A full build and an incremental refresh both run step 4c. An unchanged run skips it.
Both paths replace the entire TO-BE space. Planning files have no separate entries
in `file_index` (BDL-UX #142, #146).

Step **5g** moved ahead of step 6 in BDL-061.50, and the ordering is now load
bearing rather than incidental. A node's owned files are read from `file_index`
(so a module with no top-level symbol is still paired with its doc), and a full
reindex drops every table first — so populating `file_index` at the END left the
very first build of a fresh index with an empty table, and those pairs appeared
only on the SECOND reindex. A checker whose input arrives after it runs reports
clean because there was nothing there.

`load_graph` (step 3) also STATs each node's declared `source`: a directory
written without a trailing slash is normalised to carry one, and a `source` that
names no path on disk becomes a `ReindexResult` warning naming the `ref_id` —
see the [graph-loader component doc](../../../graph/components/graph-loader/DOC.md).

### Test Index

`test_index.py` (BDL-074 C1) reads the project's test layout from the `tests:` block of
`.beadloom/config.yml` (`context_oracle.test_layout.load_test_layout`, BDL-074 G2) and records
every file whose project-relative PATH matches one of its patterns (default `pytest`,
`go_test`, `jest`, `junit`, `xctest`; a pattern with a `/` matches the end of the path, so
`__tests__/**` reads a whole folder, `beadloom-2mj3.15`) in three places: under each declared
root (default `tests/`, `test/`, `spec/` and a top-level `__tests__/`, each where it
exists), under each
build tool's test tree the project has (default `src/test/java/`, `src/test/kotlin/`,
SwiftPM's `Tests/`), and — when the layout has `beside_code: true`, the default — among the
code scan's files outside all of those. A test beside the code is taken from the code scan
rather than a second walk. A root or test tree is read only when a folder of exactly that
spelling exists, so a case-insensitive disk does not read `Tests/` for `tests` or `Spec/` for
`spec`. A file anywhere else is not read, whatever its path: binding it would take a guess at
its node, so `ctx` and the debt report say where a test file is read instead.
`__pycache__/`, `__snapshots__/` and `node_modules/` are skipped. A walked folder is never a
scan path, so a mutmut copy under `mutants/` is never indexed unless a scan path covers it.
Files under a root never enter `code_symbols`, `code_imports` or `file_index`: they must not
become code. A test beside the code was already indexed as code by the code scan, and this
step does not change that. Each file is bound by
`context_oracle.test_binding.bind_test_file` (see the
[Test Mapping SPEC](../../../context-oracle/features/test-mapping/SPEC.md)) and stored as:

- `test_files(path, kind, ref_id, placement, test_count, file_hash)`;
- `test_imports(file_path, line_number, import_path, resolved_ref_id)`, each import resolved by
  `graph.import_resolver.resolve_import_to_node`, memoised per import path. Whether an imported
  module exists is read from the code files this run indexed (`source_files`), not from a table
  an earlier run filled (BDL-078 `beadloom-nh7h`). Imports are read from Python files only; a
  file in another language is counted by suffix and records none.

A flat Python test, directly in a root with no kind folder (`tests/test_invoice.py`), binds only
when the layout declares `flat_tests` (BDL-078 `beadloom-76mk`; `init` writes
`tests: {flat_tests: true}` for a Python project): to the one node owning the module its name
names (placement `named`), else to the one node its resolved imports reach (`imported`), else to
nothing. The resolved imports are handed to `bind_test_file` as `imported_refs`.

It runs after `file_index` is populated (step 5g), because a test's imports resolve through the
same ownership as the code's: one `FileOwnership` table (`infrastructure/file_owner`), read once
for the step and passed to every resolution, as the code's import index does (`beadloom-swov`).
A file whose hash matches the recorded one is not parsed again.
It then rebuilds `nodes.extra["tests"]` for every node with a `source` or a `tests:`
declaration, in the four-key shape (`framework`, `test_files`, `test_count`,
`coverage_estimate`). A parent's files are the union of its descendants' along `part_of`.
`framework` is named from the pattern groups the node's bound files matched; a node with no
bound file states the project's. The `tests:` declaration is read from the graph only at a
full reindex (step 3a), because the rebuild overwrites the `extra["tests"]` it arrived in.

The layout is recorded in the index as `meta.test_layout` (`TestLayout.recorded()`, stored by
`RecordedTestLayout.encode()`, each group's patterns included since `beadloom-2mj3.15`), so
`ctx`, the debt report and the rule engine can state their counts against it without importing
`context_oracle`. Since `beadloom-2mj3.17` the record holds the roots that exist as `roots` and
the roots in force that do not as `absent_roots`, both read from disk by
`_recorded_layout()`, so a reader names only the roots a project has. `is_test_index_current()`
compares the same record, so a root folder created or removed forces one test re-index. `IndexedTestFiles.warnings` carries a
sentence for each unusable part of the `tests:` config block, one for each node's `tests:`
prefix that covers no indexed test file and, since `beadloom-5xrz` (BDL-UX #339), one for
each test file whose mirror several code roots resolved without the module file singling one
out (`describe_mirror_ambiguity`), and both reindex paths add them to
`ReindexResult.warnings`:

```
Node 'billing': `tests:` prefix 'tests/e2e' covers no indexed test file, so it binds nothing (a folder is declared with a trailing '/')
Test file 'backend/tests/unit/digest/test_sections.py' mirrors 2 code paths, one under each of 2 roots: backend/src/application/digest/sections.py and backend/src/digest/sections.py. A mirror binds only where exactly one root holds the module file, so it binds to no node; list it in one node's `tests:` to bind it
```

`beadloom reindex` prints the placement counts after the other totals, on both the changed and
the `nothing_changed` branch. On this repository, measured at `067df32a` on 2026-09-29:

```
Tests:   623 files (278 bound to a node, 167 unplaced, 75 acceptance step, 103 self-check)
```

The bound and unplaced counts are always printed. The bound count covers the `mirror`,
`override`, `beside_code`, `named` and `imported` placements, and names the last three in
parentheses when non-zero (`N bound to a node (B beside the code, K flat, by the module named
or imported)`, BDL-074 G2 and BDL-078). `W unowned` appears only when non-zero. The
`other_kind` files are named by their recorded kind, one entry per kind with its count
(`A acceptance step`, `S self-check`; a kind without a label is named as recorded), because
the two bind differently and one phrase over both was true of neither (BDL-074 F1). An index
without the test tables prints no `Tests:` line. The line above is this repository's, measured
by `beadloom reindex` on 2026-09-28.

On a shallow clone a full reindex prints one more line after `Tests:`, from
`git_activity.activity_history_note` (BDL-078 `beadloom-btkd.9`); a full history prints none:

```
Activity: not measured on history: shallow (1 commit), which does not reach back 90 days; check out the full history (actions/checkout fetch-depth: 0)
```

`test_index.unbound_test_files(conn)` lists every test file bound to no node, by path, with its
placement; `beadloom init` prints them under its own `Tests:` line.

### Incremental Reindex Pipeline

`incremental_reindex(project_root, *, docs_dir=None)` follows this decision tree:

1. Check project configuration and resolve both document sources before opening the database. Scan current project files and compute SHA-256 hashes.
2. Read stored file hashes from `file_index` table.
3. **Fallback to full reindex** if:
   - `file_index` has no recorded files and either the scan found files or the parser fingerprint is missing.
   - The effective reference directory changed or the index predates `meta.docs_dir`.
   - A surviving reference no longer has an indexed row or a selected plan covering
     its key. This also repairs an incomplete index from a previous refresh.
   - Parser fingerprint changed (new tree-sitter grammar installed).
   - The index predates derived-edge provenance (`meta.import_edge_provenance` absent or older). One rebuild is required because a derived `depends_on` edge is otherwise indistinguishable from a graph-declared one, so refreshing the first would delete the second.
   - The index predates the test tables (`meta.test_index_version` absent or not `1`, `needs_full_test_reindex`). Only a full rebuild reads the `tests:` declarations.
   - Any graph YAML file changed, detected via `_graph_yaml_changed()` which directly compares hashes for files with `kind == "graph"` (belt-and-suspenders check that catches changes even when `file_index` is stale).
4. **Early return** if all four checks pass. Set `nothing_changed=True`, update the timestamp and take a health snapshot.
   - No file in the project scan changed.
   - `graph.import_manifests.manifests_changed` finds no change to the `meta.import_manifests` fingerprint. Inputs include `go.mod`, `go.work`, `Package.swift`, tsconfig/jsconfig, `imports.aliases:` and `expo-module.config.json`. Both this check and `reindex_file_imports` use the aliases read at the start of the run.
   - The [planning document selection](#planning-document-selection) matches `meta.to_be_selection` and the selected paths and file hashes still match the TO-BE rows.
   - `is_test_index_current` matches the files on disk and the layout in `meta.test_layout`. It hashes the files under test roots and test trees separately because they are outside `file_index`.
5. **True incremental path**:
   - Snapshot `symbols_hash` from `sync_state` before modifications for drift preservation.
   - Delete old documents and symbols for changed or deleted files. Remove sync pairs for deleted files. For changed files retain the previous pairs through individual commits until the rebuild replaces active and displaced pairs together. An interrupted refresh must preserve the previous attestation.
   - Re-index changed and added files individually.
   - **Re-extract imports** for the code files touched, forget those deleted, **re-resolve every stored import of the files not touched** (a file added or removed changes what an untouched importer resolves to; BDL-078 `beadloom-nh7h`), then rebuild the derived `depends_on` edge set and the Expo bridge `uses` edges (`reindex_file_imports`). A manifest change alone re-resolves every stored import without re-reading a file (`_refresh_imports(..., manifests_moved=True)`), since what a file imports does not depend on a manifest. An incremental index and a fresh reindex of the same tree resolve every import identically. Without this step `code_imports` — and therefore every `forbid_import`, cycle and layer rule — described the tree as it was at the last FULL rebuild, so the documented `reindex && lint` loop reported a clean boundary over a real violation (BDL-UX #142).
   - Re-extract API routes and update `nodes.extra`.
   - Update `file_index` incrementally, BEFORE anything derives ownership from it, as the full path's step 5g does. A node's files are read from `file_index`, so while the pairs were rebuilt first, a file added under a node's source got no pair and read `untracked_files` until `reindex --full`, and a deleted one kept its pair (BDL-UX #348, `beadloom-js85`).
   - Rebuild the test index and `extra["tests"]` wholesale (`index_test_files`): a code file added or removed can change what a mirror names. After `file_index`, because a test's imports resolve through it, and before `sync_state`, because a test beside the code pairs with no document and `test_files` is where the pairing learns which files those are (BDL-UX #349).
   - Record which derived edges only tests import through (`mark_test_edges`, BDL-UX #338), after the test index for the reason the full path gives: the edges were refreshed before a new spec file was recorded as a test.
   - Replace the TO-BE documents and their chunks using the current planning document selection.
   - Rebuild `sync_state` from scratch (full table delete + rebuild) with preserved `symbols_hash`. An incremental index holds the pairs a fresh index of the same tree holds.
   - Rebuild FTS5 search index.
   - Clear `bundle_cache` (conservative invalidation).
   - Update meta timestamps and take health snapshot.
   - **Backfill result counts**: Populate `nodes_loaded`, `edges_loaded`, and `symbols_indexed` with live-DB totals (not per-run deltas), matching the behavior of the `nothing_changed` path.

### Planning document selection

Both modes check whether the project configuration can be read before opening the
database. For example, invalid YAML or invalid UTF-8 in `.beadloom/config.yml`
stops the command with exit code 1. Its diagnostic on stderr names the file and
omits the contents. Search still reflects the previous index. Repair the file and
run `reindex` before using those results. A missing configuration file is valid.

The full build records the effective project-relative reference directory in
`meta.docs_dir`. An explicit `--docs-dir` overrides `docs_dir` in the configuration.
Switching between a directory and one of its subdirectories can change every
reference key even if all the scanned paths stay the same. A change to this
directory requires a full rebuild. A relative `docs_dir` can name a sibling
such as `../manual`. The scanner keeps that spelling in `meta.docs_dir` and
`file_index` while the reference keys remain relative to the selected directory.
The restrictions on `work.root` still apply to planning documents.

The full build commits `meta.docs_dir` in the same transaction as `sync_state`
and any `displaced_sync_pairs` hidden by plans. If reference processing or
search indexing fails after this commit, retrying in the same directory
preserves each surviving pair's attestation. A missing or different directory
record prevents reuse. The build records `last_reindex_at` and `to_be_selection`
only after search indexing succeeds and the bundle cache is cleared.

Both builds record the graph's `docs:` entries and refusals even if the directory
does not exist. A missing declared guide still makes `sync-check` exit 2 after
a planning change, an unchanged run or an explicit full rebuild.

Both modes use `resolve_doc_spaces` to select the TO-BE documents. A change to
`work.root` in `.beadloom/config.yml` or `.beadloom/flow.yml` can change search results
even when every Markdown file is unchanged. An unreadable flow file removes implicit
planning roots. Explicit `doc_roots.to_be.roots` still apply, including an empty list.
Removing the binding restores the standalone defaults unless a declaration overrides them.

The index stores a digest of the resolved roots and kinds of all three spaces in
`meta.to_be_selection`. A working kind can exclude a planning document. Checking
this digest detects changes in the rules alone. Both builds use
`DocSpaces.documents_in` to discover plans. The incremental build compares
the readable paths and their hashes with the TO-BE rows in `docs` before
returning `nothing_changed`. Matching inputs skip document writes and search
rebuilding. A refresh uses the same selection even when source files changed.
After reading the documents, the incremental build checks the actual TO-BE paths
and hashes against that selection. If a selected plan vanished during the read,
it runs one full build before recording the selection as current. This recovers
the manual even if the two sets of plans would be empty on the next run.

An older index missing the digest refreshes once. Before replacing TO-BE rows,
the incremental path removes the previous digest. Both modes record the selection
only after rebuilding search and
clearing the bundle cache. If search fails, retry `reindex` even if the configuration
has been restored. Indexing grants no workflow permissions.

The `docs.path` key is unique. A readable UTF-8 plan, even an empty one, takes
precedence when its project-relative path matches a reference key. If the plan
disappears, becomes unreadable or leaves the selection, a full rebuild restores
the reference in chapter order, including its search text and sync pairs. A
plan absent from a directory listing leaves the selection even if reading its
previous path directly would succeed.
An unchanged unreadable plan does not force another rebuild. Once the plan
is readable again, the next refresh indexes it in place of the reference.

### Configuration

Configuration is read from `.beadloom/config.yml`:

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `docs_dir` | `str` | `"docs"` | Relative path to documentation directory from project root |
| `scan_paths` | `list[str]` | `["src", "lib", "app"]` | Directories to scan for source code |
| `tests` | mapping | see the [Test Mapping SPEC](../../../context-oracle/features/test-mapping/SPEC.md#configuration-the-test-layout) | The test layout (BDL-074 G2): `roots`, `kinds`, `patterns`, `mirrors`, `beside_code` |

### File Hashing

Files are classified into three kinds in the `file_index`:

| Kind | Source | Extensions |
|------|--------|------------|
| `"graph"` | `.beadloom/_graph/*.yml` | `.yml` |
| `"doc"` | `<docs_dir>/**/*.md` | `.md` |
| `"code"` | `<scan_paths>/**/*` | `.py`, `.ts`, `.tsx`, `.js`, `.jsx`, `.vue`, `.go`, `.rs`, `.kt`, `.kts`, `.java`, `.swift`, `.m`, `.mm`, `.c`, `.h`, `.cpp`, `.hpp` |

Hashes are the digest of each file's bytes as stored, from
`infrastructure/content_digest.file_digest` (`hashlib.sha256(file_bytes).hexdigest()`). The same
function gives the `file_hash` of `code_symbols` and the `hash` of `docs`, on the full and the
incremental path, and `sync-check` compares a pair's baselines with it. Until BDL-083 S4 those
two tables held the digest of the text `read_text()` returns after newline translation, so a
CRLF file had two hashes in one index and a freshly indexed tree read it `stale (hash_changed)`
on every run (BDL-UX #370). A line-ending conversion is a change of content, as it is for git:
the incremental path re-reads the file, and its pairs keep their code baseline and read stale
until they are re-attested.

### Doc-to-Node Reference Map

`_build_doc_ref_map` scans YAML graph files for nodes with `docs` lists and builds a `{relative_doc_path: ref_id}` mapping. When a doc path is referenced by multiple nodes, the first reference wins and a warning is emitted.

### CLI Interface

```
beadloom reindex [--project DIR] [--docs-dir DIR] [--full]
```

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--project` | `Path` | `.` | Path to the project root |
| `--docs-dir` | `Path` | from config | Documentation directory |
| `--full` | flag | `False` | Force full rebuild (drop all tables and re-create) |

The default incremental run also checks the [planning document selection](#planning-document-selection). Use `--full` to force a complete rebuild. When `nothing_changed` is detected, displays current DB totals instead of reindex counts.

After adding or removing a tracker URL with [`beadloom link`](../../../../services/cli.md#beadloom-link),
run `beadloom reindex` before reading the node through `ctx`. The link
command edits graph YAML directly. The incremental path detects the changed
graph file and delegates to a full rebuild, so no explicit `--full` is
needed. The loader stores the node's `links` in `nodes.extra`. Removing the
last URL also removes the optional `focus.links` field from the refreshed
[context bundle](../../../context-oracle/README.md).

Since BDL-082 S2a, after the counts and whether or not anything changed, it prints one line
per language whose code files the index holds and no installed parser reads, most files first
(`unread_code`, below):

```
8 TypeScript files, no parser installed — install with: uv tool install "beadloom[languages]"
```

The line moves no exit code. A run that indexed 0 symbols and changed something also warns
about missing language parsers (`⚠ No parser available for <extensions> files.`), unless the
line above was printed (`beadloom-us5r.2`), so `reindex --full` names a missing parser once.

## API

### Public Functions

```python
def reindex(project_root: Path, *, docs_dir: Path | None = None) -> ReindexResult
```

Full reindex: drop all tables, recreate schema, and reload everything from disk. Returns a `ReindexResult` with counts and diagnostics.

```python
def incremental_reindex(project_root: Path, *, docs_dir: Path | None = None) -> ReindexResult
```

`incremental_reindex` checks the [incremental inputs](#incremental-reindex-pipeline) and can refresh planning documents after a configuration change alone. An incremental refresh reports live totals for `nodes_loaded`, `edges_loaded` and `symbols_indexed`. On an early return, `nothing_changed` is true and the CLI reads the totals from the database.

```python
def resolve_scan_paths(project_root: Path) -> list[str]
```

Resolve source scan directories from `.beadloom/config.yml`. Returns `["src", "lib", "app"]` when config is absent or has no `scan_paths` key.

```python
def unread_code(conn: sqlite3.Connection) -> tuple[UnreadCode, ...]
def read_unread_code(project_root: Path) -> tuple[UnreadCode, ...]
```

Module `unread_code` (BDL-082 S2a). `unread_code` counts the `kind = 'code'` rows of
`file_index` whose extension no installed tree-sitter grammar reads
(`context_oracle.code_indexer.check_parser_availability`), grouped by language through
`LANGUAGE_OF` (`.ts`/`.tsx` → `TypeScript`, `.vue` → `Vue`, an unknown extension under its own
suffix), most files first and then by name. `LANGUAGE_OF` is the index's one mapping from a code
extension to its language, kept beside `CODE_EXTENSIONS` in `infrastructure/scan_paths.py` since
BDL-UX #377 so that the docs audit's `language_count` fact, a domain, reads it too. The module
reads it under the same name. Sentinel rows are skipped through
`is_sentinel_path`. `read_unread_code` opens `.beadloom/beadloom.db` read-only and returns `()`
when the index does not exist or predates `file_index`. `beadloom reindex` and `beadloom init`
print the result through `services.commands._root._echo_unread_code`.

### Internal Functions

```python
def _snapshot_sync_baselines(
    conn: sqlite3.Connection,
    *,
    docs_dir: PurePath | None = None,
) -> tuple[dict[str, str], dict[tuple[str, str], _SyncPairSnapshot]]
```

Snapshot `sync_state` before the table drop. Returns `({ref_id: symbols_hash} for entries with a non-empty hash, {(doc_path, code_path): _SyncPairSnapshot})`, or two empty dicts if the table does not exist yet (first run). The first run is told apart by `infrastructure.db.is_missing_table_error` (since `beadloom-evgb`; read through a `models` alias until `beadloom-mgux`): only SQLite's `no such table` reads as the first run, and a locked or corrupt index raises. The same definition is the one `repository.read_recorded_tests` reads through. **Every pair is snapshotted**, not only those carrying two-phase data: the snapshot also carries `baseline_source`, and a baseline that comes back without its provenance is indistinguishable from one that was earned (BDL-UX #175). It also carries `file_symbols_hash`, the pair's own file surface. `_build_initial_sync_state` carries it rather than recomputing it, and where there is none to carry it computes one only when the pair's carried node hash still matches the tree — a file fact invented against a node ALREADY in drift would contradict it and silently win, and recomputing a carried one would re-baseline against the tree just indexed, which is how integrating a parallel wave erased the drift it brought in (BDL-UX #133 / #175). Since BDL-UX #346 it carries `file_symbols` beside the hash, the same surface recorded as a `[name, kind]` list, and `_file_facts` decides both together: carried when the earlier generation recorded either, so a recorded empty surface (`[]`, no hash) stays recorded across a rebuild and a file that declares no symbol of the node keeps reading `sibling_symbols_changed` rather than `stale` when another file moves; left unrecorded while the node is in drift; computed from the tree otherwise. Since BDL-UX #372 the snapshot also carries the pair's own node-level `symbols_hash`: the pairs of one node can hold two values after a narrowed attestation withheld the carry, and the rebuild used to give every pair of the node the last row's value, which cleared a symbol move nobody had read on the next `reindex`. `_carried_symbols_hash` takes the pair's own hash, else the node's for a pair the earlier generation did not have, and the node is in drift for a pair when that hash differs from the tree's. Both reindex paths call this one function, so they cannot disagree about what survives a rebuild.

```python
def _drop_all_tables(conn: sqlite3.Connection) -> None
```

Drop all application tables to allow a clean re-create. Iterates `_TABLES_TO_DROP` in order.

```python
def _resolve_docs_dir(project_root: Path) -> Path
```

Resolve docs directory from `.beadloom/config.yml` key `docs_dir`, defaulting to `<project_root>/docs`. Delegates to `infrastructure.doc_roots.resolve_docs_dir`, the single reader of the key: it was read in three places before, so a project keeping its documentation elsewhere had one reader looking where the others had not (`beadloom-mr2l.75`).

```python
def _build_doc_ref_map(
    graph_dir: Path,
    project_root: Path,
    docs_dir: Path,
) -> tuple[dict[str, str], list[str]]
```

Build a mapping of `{relative_doc_path: ref_id}` from YAML graph nodes. Returns `(ref_map, warnings)`. Built on `read_declared_docs`, so the doc→ref map and the declared surface are parsed once, from one place.

```python
def read_declared_docs(
    graph_dir: Path,
    project_root: Path,
    docs_dir: Path,
) -> list[tuple[str, str, str]]

def read_doc_declarations(
    graph_dir: Path,
    project_root: Path,
    docs_dir: Path,
) -> DocDeclarations  # accepted: the triples above; refused: list[RefusedDoc]

def record_declared_docs(
    conn: sqlite3.Connection,
    graph_dir: Path,
    project_root: Path,
    docs_dir: Path,
) -> list[str]

def store_declared_docs(
    conn: sqlite3.Connection,
    declared: list[tuple[str, str, str]],
) -> None
```

Read every doc a node DECLARES in its `docs:` list as `(declared_path, doc_path, ref_id)` — *declared_path* resolved project-relative (both spellings, `docs/domains/x/README.md` and `domains/x/README.md`, land on the same file) and *doc_path* docs-dir-relative, the key of the `docs` table — and cache them in `declared_docs`. The `docs` table only holds files found on disk, so without this a deleted doc simply stopped being indexed and the gate had nothing to miss (BDL-UX #174). Both reindex paths write it; a graph-YAML change already forces a full reindex. The graph directory is read through `onboarding.graph_files.each_graph_file`, which is where the skip policy is stated: BDL-069 measured that this body reads the directory for NODES, and it was the frame BDL-UX #220 measured `init` tracebacking in, twice — a hand-edited graph file that does not parse raised `yaml.parser.ParserError` here, and one holding a top-level list raised `AttributeError` on `data.get`, which no `except yaml.YAMLError` catches.

Each entry is judged by `infrastructure.declared_doc_path.docs_relative`, the one rule a
`docs:` entry is read by (BDL-UX #449, the owner's ruling of 2026-10-25). An entry that begins
with the docs directory is project-relative, any other entry is docs-relative, so `README.md` is
`docs/README.md` and not the project's root README. The reading is normalised lexically, which
applies `..` and drops `./` without following a link. Inside the docs directory the entry is the
docs-relative key above. Outside it, `../NOTES.md`, `docs/../NOTES.md` or an absolute path
elsewhere, the entry is refused: `read_doc_declarations` returns it in `refused`, never in the
triples. `record_declared_docs`, which both reindex paths call, stores the documents in
`declared_docs` and the refusals in `refused_docs`, and returns one sentence per refusal for
`ReindexResult.errors`:

```
Node 'added' declares docs: ../NOTES.md, which resolves outside docs/ (docs_dir); refused: move the document under docs/ and declare it there.
```

`doctor` and `lint` read `refused_docs` and print the same sentence, so the reindex owns the
rule and the other two read its record. Before the ruling the entry became `docs/../NOTES.md`,
matched no indexed document and left no row and no word, and `./README.md` stayed
`./README.md`, a key no indexed document has.

```python
def _index_code_files(
    project_root: Path,
    conn: sqlite3.Connection,
    seen_ref_ids: set[str],
) -> tuple[int, list[str]]
```

Extract the symbols of every file `infrastructure.scan_paths.scan_code_files` names, insert them into SQLite, and create `touches_code` edges for annotated symbols. Returns `(symbols_indexed, warnings)`.

The files are the walk `file_index` is filled from, since BDL-UX #376 (`beadloom-gzla`, from the review `beadloom-pbi2`). Before, this function walked each scan path itself with `rglob` over the same list, so the two agreed only while nothing told them apart: two scan paths that overlap (`src` and `src/app`) had each file below both read twice and each of its symbols recorded twice in `code_symbols`, while `file_index` held the file once. On this repository, whose only scan path is `src`, the symbol count is the same before and after.

```python
def _build_initial_sync_state(
    conn: sqlite3.Connection,
    *,
    preserved_symbols: dict[str, str] | None = None,
    preserved_pairs: dict[tuple[str, str], _SyncPairSnapshot] | None = None,
) -> None
```

Populate `sync_state` table from docs and code_symbols with shared ref_ids. When `preserved_symbols` is provided, keeps old `symbols_hash` for drift detection — the pair's own from `preserved_pairs` where it recorded one, the node's otherwise (BDL-UX #372); otherwise computes a fresh baseline. `preserved_pairs` carries the two-phase hashes and, through `_baseline_provenance`, each pair's `baseline_source`:

- no snapshot -> `index_build` — this pair had no baseline before the build, so the hashes just written ARE the current tree and prove nothing on their own;
- a snapshot -> its own value, verbatim. `index_build` that survives a reindex is still `index_build`: a fabricated baseline does not become earned by being copied. A pre-provenance row (`''`) reads as `carried`, since it genuinely came from an earlier generation.

`check_sync` corroborates an `index_build` pair against git rather than reporting it fresh.

Before dropping the old index, compare its recorded `docs_dir` with the
effective documentation directory. A missing or different directory record
requires fresh baselines. This also applies when a plan first hides a manual
during the switch. An attestation for `docs/guide.md` cannot certify
`manual/guide.md` through the same relative key.

A selected plan can temporarily take a manual's index key. Both reindex
modes keep the surviving manual's pair snapshots in the index metadata
under `displaced_sync_pairs`. The hidden manual has no live `sync_state`
rows. When the plan disappears, the same documentation root, path, source
file and node recover the pair's provenance and hashes. A code edit while
the manual is hidden can therefore still produce a stale verdict. Deleting
either file during a refresh discards the saved pair.

The pair's code baseline survives the rebuild when its document has not moved since the baseline was recorded (`_keeps_the_code_baseline`). The document's recorded hash is its `doc_hash_at_last_edit` where a check wrote one, and otherwise the `doc_hash_at_sync` the baseline was built with, which the snapshot carries for this reason. Until BDL-083 S4 the rebuild read the last edit alone, and only `check_sync` writes it, so on a tree indexed and never checked a code edit made since the build became the pair's new baseline: the first `sync-check` after `reindex` read a committed edit `ok` where a second run read `stale (hash_changed)` (BDL-UX #373). A document edited since the baseline still takes the code on disk with it, as an observed edit does.

```python
def _load_rules_into_db(
    rules_path: Path,
    conn: sqlite3.Connection,
    result: ReindexResult,
) -> None
```

Load architecture rules from `rules.yml` into the `rules` table. `_serialize_rule` covers **every** rule type the loader produces — deny, require, cycle, import-boundary, forbid-edge, layer, cardinality, unregistered-feature-candidate, module-coverage, scenario-coverage, doc-area-coherence, summary-facts, since BDL-074 C3 the three suite rules, and since BDL-080 S3c the two slice rules — and raises `TypeError` on a type it does not know, so a rule type added to the loader without a serializer fails loudly instead of vanishing from the `rules` table. Each rule is stored WHOLE: a `forbid_import` exemption, a `scenario_coverage.non_behavioural` declaration and a `doc_area_coherence` threshold are all part of what the rule currently means, and a reader of the table must not see a stricter rule than the one that runs. `summary_facts` stores an empty definition because it has no configuration to store. A layer rule's `exempt:` entries are stored for the same reason, and since BDL-070 B4 there is a reader that needs them: the architecture view reads its layer rule from this table and asks that rule which edges to draw red, so an index without the entries would make the site flag crossings the Gate excuses. The key is written only when the rule declares entries, so the row of a project that excuses none is unchanged. Since BDL-080 a layer rule's `scope` (S1b) and `title` (S1e) are stored the same way, each only when declared, and since BDL-UX #338 its `test_edges`, only when it is `exclude`: the architecture view reads both from this table, the scope to judge inside it and the title to show the rule by, and an index without them shows the wider verdict and the rule's name until the next reindex. The suite rules are stored whole by `_serialize_suite_rule`, with their exemptions for the same reason: `test_binding` as `{files?, for?, exempt?}`, where each `exempt` entry carries `files` or `nodes` with its `reason` and `until`; `test_import_boundary` as `{from_glob, to_glob, of?, exempt?}`, with `forbid_import`'s `{from, to, reason, until}` entries; and `scenario_binding` as `{features, exempt?}`. A key marked `?` is written only when the rule declares it. The two slice rules are stored as `slice_public_api` `{tags}` and `slice_shape` `{tags, segments, discouraged}`, the segments and, since BDL-082 S1b, the discouraged names written even when defaulted, so a reader of the table sees the shape that runs without knowing the default (69 names when `discouraged:` is omitted). Every node matcher a rule carries is stored by `_serialize_node_matcher` as the fields it sets, among `ref_id`, `kind`, `tag`, `tag_prefix` and `exclude`; `tag_prefix` is written since BDL-080 S2b and only when the matcher sets it, so the row of a rule that selects by `tag` alone is unchanged.

### Activity Settings

Module `src/beadloom/application/activity_settings.py` (BDL-078 `beadloom-btkd.1`, annotated
`feature=reindex`) reads the `activity:` block of `.beadloom/config.yml`:

- `ACTIVITY_KEY` -- `"activity"`.
- `read_activity_exclusions(project_root) -> tuple[tuple[str, ...], tuple[Refusal, ...]]` --
  the usable `exclude:` patterns and a `Refusal` for each key the block does not read
  (`activity.<key>`), an `exclude:` that is not a list (`activity.exclude`) and an entry that is
  not a non-empty string (`activity.exclude[i]`). A refused entry is dropped; the usable ones
  are kept.
- `activity_exclusions(project_root) -> tuple[str, ...]` -- the usable patterns only, as the
  reindex, the debt report and the TUI apply them.

A pattern without `/` matches a file name in any folder; a pattern with `/` matches the whole
path from the project root, and `*` crosses directories (unlike `.gitignore`, where it stops at
`/`). `beadloom config-check` and the Gate's `config-check` step block on the refusals.

### Import Aliases

Module `src/beadloom/application/import_aliases.py` (BDL-080 S3a `beadloom-cwzc`, annotated
`feature=reindex`) reads the `imports:` block of `.beadloom/config.yml`:

- `IMPORTS_KEY` -- `"imports"`.
- `read_import_aliases(project_root) -> tuple[tuple[tuple[str, str], ...], tuple[Refusal, ...]]`
  -- the usable `(alias, folder)` pairs of `imports.aliases` and a `Refusal` for each key the
  block does not read, an `aliases:` that is not a mapping, an alias that is empty, a pattern
  (`*`) or a relative or absolute path, and a value that is not a path to something in the
  project. A trailing `/` on an alias is dropped; a value of `.` is the project root (`""`).
- `import_aliases(project_root) -> tuple[tuple[str, str], ...]` -- the usable pairs only, as
  the full and the incremental reindex pass them to the import resolver.

The block belongs to the reindex rather than to the graph domain: the resolver takes the pairs
as a parameter, because `graph` importing the `doc_sync.declarations` reader would be a
peer-domain crossing the `architecture-layers` rule flags. `beadloom config-check` and the
Gate's `config-check` step (rule `import-aliases`) block on the refusals.

### Test Index Functions

Module `src/beadloom/application/reindex/test_index.py`:

- `record_declared_test_overrides(conn) -> list[str]` -- copy each node's `tests:` list into
  `test_overrides`; returns one warning per declaration that is not a non-empty list of path
  strings.
- `discover_test_files(project_root, layout=None, *, code_files=()) -> dict[str, str]` --
  every test file the layout reads, by project-relative path, with its text: the files under
  the roots and the present test trees whose paths match a pattern and, when the layout reads
  tests beside the code, each of *code_files* outside those whose path matches one. A file
  anywhere else is not read. *layout* defaults to the one the project declares.
- `present_mirror_roots(project_root, layout) -> tuple[str, ...]` -- the build tools' test
  trees of the layout that exist, spelled exactly as declared (BDL-074 G2b).
- `index_test_files(project_root, conn, *, code_files) -> IndexedTestFiles` -- rebuild
  `test_files` / `test_imports` and every node's `extra["tests"]`; sets
  `meta.test_index_version` and `meta.test_layout`. `IndexedTestFiles.by_placement` counts
  files per placement, with `total` and `unplaced` properties, and `warnings` holds the layout
  problems, the `tests:` prefixes that bind nothing and the test files several mirror roots
  resolved and none was bound for.
- `is_test_index_current(project_root, conn) -> bool` -- whether the recorded layout is the
  one the config declares and `test_files` holds exactly the files under the roots and test
  trees on disk, by hash. It is asked only when no code file changed, so a test beside the
  code is unchanged by construction.
- `needs_full_test_reindex(conn) -> bool` -- whether the index predates the test tables.
- `placement_counts(conn) -> dict[str, int]` -- files per placement, read from `test_files`.
  Since BDL-074 C2 it delegates to `infrastructure.repository.count_test_files_by_placement`,
  because `ctx` and the debt report state the same counts and neither may import the reindex.
- `kind_counts(conn) -> dict[str, int]` -- `other_kind` files per recorded kind (BDL-074 F1),
  delegating to `infrastructure.repository.count_other_kind_test_files`.
- `describe_placements(counts, kinds) -> str` -- the text after `Tests:` on the reindex output;
  *kinds* is `kind_counts`, each named through `infrastructure.repository.label_test_kind`.
- `unbound_test_files(conn) -> list[tuple[str, str]]` -- each test file bound to no node, by
  path, with its placement, the `other_kind` files left out (BDL-078 `beadloom-76mk`; read by
  `init`). Delegates to `infrastructure.repository.read_unbound_test_files`.

`change_detection.code_paths(files) -> frozenset[str]` gives the code paths of a
`_scan_project_files` result, as POSIX paths, which the mirror resolves against.

`_store_test_mappings` was removed in BDL-074 C1, together with its entry in the package
`__all__`: the heuristic mapper no longer writes `extra["tests"]`.

```python
def _update_node_extra(conn: sqlite3.Connection, ref_id: str, key: str, value: object) -> None
```

Merge a key/value into a node's `extra` JSON column. Does nothing if `ref_id` does not exist.

```python
def _drop_node_extra_key(conn: sqlite3.Connection, ref_id: str, key: str) -> None
```

Remove a key from a node's `extra` JSON column. Writes nothing if the node does not exist or does not carry the key.

```python
def _scan_routes(project_root: Path) -> list[dict[str, object]]
```

Every API route under the scan directories, each with `method`, `path`, `handler`, the project-relative `file`, `line` and `framework`.

```python
def _extract_and_store_routes(project_root: Path, conn: sqlite3.Connection) -> None
```

Scan source files for API routes using `_EXT_TO_LANG` for language detection and store aggregated results in `nodes.extra["routes"]`. A route is stored on every node whose source its file lies under, by path component, as `infrastructure.node_source.NodeSource.holds` answers: the file is the source, or continues it past a `/`. A node whose source is `''` or absent is given no route. Until BDL-069 `beadloom-rqma.4` the match was a string prefix, so `src/ledger/` took the routes of `src/ledger_archive/` and a root with `source: ''` took every route. The store is the whole answer, not a merge: a node that holds no route now loses its `routes` key, so a route deleted from the code, or attributed under the old rule, is withdrawn by the next reindex that runs. Before, a node was only ever written when it had routes, and measured on a foreign repository an incremental reindex after a code change left the prefix-attributed route in place. An incremental reindex that finds no changed file returns before this step, so an index built under the old rule keeps those routes until a file changes or `reindex --full` runs.

```python
def _store_git_activity(conn: sqlite3.Connection, project_root: Path) -> GitHistory | None
```

Analyze git activity via `analyze_git_activity()` and store results in `nodes.extra["activity"]` (level, commits_30d, commits_90d, lines_30d, lines_90d, last_commit, top_contributors). It passes the `part_of` containers (`get_part_of_containers`), so a box rolls up its parts, and the project's `activity.exclude` patterns (`application.activity_settings.activity_exclusions`). Since BDL-078 `beadloom-btkd.18` it reads the clone's history once (`read_git_history`) at the instant it measures and hands both to the analysis. It returns that `GitHistory`, which the full reindex stores as `ReindexResult.activity_history`; `None` when no node has a source or git cannot say. On a shallow clone that does not reach back 90 days no activity is stored.

```python
def _compute_file_hash(path: Path) -> str
```

The file's digest as `file_index` records it: `content_digest.file_digest`, the SHA-256 hex
digest of its bytes as stored.

```python
def _scan_project_files(
    project_root: Path,
    docs_dir: Path,
) -> dict[str, tuple[str, str]]
```

Scan all project files and return `{relative_path: (sha256_hex, kind)}`. The code files are
`infrastructure.scan_paths.scan_code_files`, the walk `sync-check`'s untracked-file check
reads under each node's source too (BDL-UX #375).

```python
def _get_stored_file_index(conn: sqlite3.Connection) -> dict[str, tuple[str, str]]
```

Read file_index from DB. Returns `{path: (hash, kind)}`. Filters out sentinel rows through `is_sentinel_path`: a path starting with `SENTINEL_PREFIX` (`__`), such as the parser fingerprint's row. `unread_code` skips them through the same predicate.

```python
def _diff_files(
    current: dict[str, tuple[str, str]],
    stored: dict[str, tuple[str, str]],
) -> tuple[set[str], set[str], set[str]]
```

Compare current vs stored file index. Returns `(changed, added, deleted)` sets of relative paths.

```python
def _graph_yaml_changed(
    current_files: dict[str, tuple[str, str]],
    stored_files: dict[str, tuple[str, str]],
) -> bool
```

Check whether any graph YAML file was added, removed, or modified by directly comparing hashes for files with `kind == "graph"`. This belt-and-suspenders check catches changes even when `file_index` is stale.

```python
def _populate_file_index(conn: sqlite3.Connection, current_files: dict[str, tuple[str, str]]) -> None
```

Replace the entire `file_index` with current files (used after full reindex).

```python
def _update_file_index(
    conn: sqlite3.Connection,
    current_files: dict[str, tuple[str, str]],
    changed: set[str],
    added: set[str],
    deleted: set[str],
) -> None
```

Incrementally update `file_index` for affected paths (used after incremental reindex).

```python
def _index_single_doc(conn, md_path, docs_dir, ref_map) -> tuple[int, int]
```

Index one doc file. Returns `(docs_count, chunks_count)`.

```python
def _index_single_code_file(conn, file_path, project_root, seen_ref_ids) -> int
```

Index one code file. Returns symbol count.

### Public Classes

```python
@dataclass
class ReindexResult:
    nodes_loaded: int = 0
    edges_loaded: int = 0
    docs_indexed: int = 0
    chunks_indexed: int = 0
    symbols_indexed: int = 0
    imports_indexed: int = 0
    rules_loaded: int = 0
    test_files_indexed: int = 0
    test_files_unplaced: int = 0
    nothing_changed: bool = False
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    infos: list[str] = field(default_factory=list)
    activity_history: GitHistory | None = None
```

```python
@dataclass(frozen=True)
class UnreadCode:
    language: str
    files: int
```

`files` code files in `language` that the reindex read no symbol from (BDL-082 S2a).

`beadloom reindex` prints `infos` as an `[info]` block after the `[ERR]` and `[warn]` blocks,
one line each. A graph node declared `kind: site` reads:

```
  [info] Node 'vitepress-site' declares kind 'site', read as 'service' (an accepted alias)
```

## Invariants

- Full reindex always snapshots `symbols_hash` baselines via `_snapshot_sync_baselines()` before dropping tables, preserving drift detection state. The incremental path takes the SAME snapshot (it used to re-derive one inline, which silently dropped baseline provenance).
- A baseline's provenance is never promoted by a reindex: only an attestation (`sync-update`) or an observed doc edit upgrades it.
- Full reindex always drops ALL tables before recreating them (clean slate guarantee).
- WAL mode is enabled on every database connection opened by `open_db`.
- Foreign keys are enabled per-connection via `open_db`.
- File hashes are SHA-256 hex digests of the bytes as stored, in `file_index`, `code_symbols` and `docs` alike, from one function (`infrastructure/content_digest`, BDL-UX #370).
- When an incremental run refreshes the index, it rebuilds `sync_state` with the preserved symbol hashes and clears `bundle_cache`. An early return leaves both intact.
- Incremental reindex re-extracts API routes after code changes.
- A route, a symbol handed to `docs polish` and a commit counted as activity are attributed to a node by one rule, `NodeSource.holds`. None of those three readers compares a file path with a source by itself, and a test asserts it of each. Ownership, which node a file BELONGS to, is a different rule and lives in `repository.source_covers`.
- Incremental reindex re-extracts imports for changed/added code files and deletes those of removed files, then rebuilds the derived `depends_on` edges, so the incremental import graph is identical to the one a full rebuild produces. Measured on Beadloom's own tree (67 nodes, 1255 symbols, 1322 imports): +29 ms for one changed file, +42 ms for five, against 755 ms for a full rebuild.
- Only `depends_on` edges carrying `extra.derived = "imports"` are deleted by that refresh; an edge declared in the graph YAML is never touched.
- Incremental reindex backfills `nodes_loaded`, `edges_loaded`, and `symbols_indexed` with live-DB totals (not per-run deltas), ensuring accurate reporting even when the incremental path does not touch the graph or code symbols.
- `file_index` is fully replaced after full reindex and incrementally updated after incremental reindex.
- Meta key `last_reindex_at` is updated on every successful reindex (including no-change incremental runs).
- Test files are never written to `code_symbols`, `code_imports` or `file_index`, and only `tests/` is walked for them.
- Both reindex paths rebuild `extra["tests"]` from the binding, so every node with a `source` or a `tests:` declaration carries the four-key shape.
- `_graph_yaml_changed()` performs a direct hash comparison on graph files by kind, independent of `_diff_files()`, to catch changes even when `file_index` is stale.

## Constraints

- Full reindex is not atomic: it drops all tables then recreates them. A crash mid-reindex leaves the database in an incomplete state. Re-running reindex resolves this.
- Incremental reindex conservatively invalidates `sync_state` and `bundle_cache` entirely, even when only a single file changed.
- Any graph YAML change (`.beadloom/_graph/*.yml`) forces a full reindex. There is no incremental graph update path.
- A planning-only project with a recorded parser fingerprint can have no ordinary
  entries in `file_index`. The same planning file checks apply there.
- `_build_doc_ref_map` resolves doc path conflicts by keeping the first reference. Subsequent references to the same doc from different nodes emit warnings but do not overwrite.
- Code symbol indexing depends on `tree-sitter` being available for the target language. Missing parsers result in zero symbols for that file (not an error).

## Testing

Test files bound to `reindex` (110 tests in 12 files, measured by `beadloom reindex` on
2026-09-28): `tests/integration/application/reindex/` (`test_reindex.py`,
`test_reindex_config.py`, `test_reindex_tests.py`,
`test_reindex_indexes_test_files_in_their_own_tables.py`, `test_reindex_activity.py`,
`test_reindex_routes.py`, `test_an_incremental_reindex_refreshes_the_imports.py`,
`test_the_sync_baseline_is_rebuilt_with_one_provenance.py`,
`test_tests_are_found_beside_the_code_and_under_declared_roots.py` and
`test_a_build_tools_test_tree_is_indexed_by_its_mirror.py`, BDL-074 G2) and
`tests/unit/application/reindex/`
(`test_a_graph_change_is_detected_by_its_hashes.py`,
`test_the_reindex_hub_keeps_its_exports.py`, and since BDL-080 S2b
`test_a_matchers_tag_prefix_is_written_to_the_index.py`, which holds `tag_prefix` in the `rules`
table). BDL-080 S3a added
`tests/integration/application/reindex/test_a_tsconfig_and_the_aliases_are_inputs_of_the_imports.py`
(an edit to a tsconfig or to `imports.aliases:` alone re-resolves on an incremental reindex),
`tests/integration/application/reindex/test_the_six_fixtures_index_as_before_aliases_were_read.py`
(the six adopter fixtures of that time keep identical import rows and edges) and
`tests/unit/application/test_import_aliases.py` (the block's readings and refusals). BDL-082
S2a added `tests/unit/application/reindex/test_the_index_counts_the_code_it_could_not_read.py`
and `tests/acceptance/application/reindex/the_index_names_the_code_it_could_not_read.feature`
(the unread-code count and its line). The CLI
surface is tested in
`tests/test_cli_reindex.py`, which binds to no node yet (placement `unplaced`). The `Tests:`
line's kinds are tested in
`tests/integration/services/commands/index_ops/test_the_tests_line_names_each_kind.py`, bound
to `cli-commands`.

Tests should cover the following scenarios:

- **Full reindex end-to-end**: Verify that a project with YAML graph, docs, and source code produces a populated database with correct counts in `ReindexResult`.
- **Sync baseline preservation**: Verify `_snapshot_sync_baselines()` captures `symbols_hash` before drop and that `_build_initial_sync_state()` restores them.
- **Incremental no-change**: Verify `nothing_changed=True` when no files have been modified since the last reindex.
- **Incremental doc change**: Modify a Markdown file, run incremental reindex, verify the doc is re-indexed and chunks updated. Verify `nodes_loaded`, `edges_loaded`, and `symbols_indexed` are populated with live-DB totals.
- **Incremental code change**: Modify a source file, run incremental reindex, verify symbols are re-indexed. Verify `symbols_indexed` reflects the live-DB total.
- **Incremental file addition**: Add a new file, verify it appears in results.
- **Incremental file deletion**: Delete a file, verify its data is removed from the database.
- **Graph YAML change triggers full reindex**: Modify a `.beadloom/_graph/*.yml` file, verify incremental falls back to full reindex via `_graph_yaml_changed()`.
- **Parser fingerprint change triggers full reindex**: Verify that a changed parser fingerprint causes incremental to fall back to full.
- **Empty file_index triggers full reindex**: On a fresh database, verify incremental falls back to full reindex.
- **Config resolution**: Verify `resolve_scan_paths` and `_resolve_docs_dir` correctly read from `config.yml` and fall back to defaults.
- **Doc ref map conflicts**: Create YAML nodes referencing the same doc path, verify warnings are emitted and the first reference is kept.
- **`_diff_files`**: Unit test with known current/stored dicts to verify correct changed/added/deleted sets.
- **Test index**: Verify `index_test_files()` records test files in `test_files` / `test_imports`, never in `code_symbols` or `file_index`, skips `mutants/`, rebuilds `nodes.extra["tests"]` in the four-key shape, and that a test-only change is picked up by an incremental reindex.
- **Git activity**: Verify `_store_git_activity()` populates `nodes.extra["activity"]`.
- **Route extraction**: Verify `_extract_and_store_routes()` populates `nodes.extra["routes"]`.
- **Route attribution**:
  `tests/integration/infrastructure/node_source/test_a_file_lies_under_a_source_by_one_rule.py` runs
  one table of source shapes against the route store, `docs polish` and git activity, and withdraws
  a stale route through a real incremental reindex.
  `tests/acceptance/features/routes_under_source.feature` runs `init`, `reindex` and `docs polish`
  end to end.
