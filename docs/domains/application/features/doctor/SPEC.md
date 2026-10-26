# Doctor

Graph validation checks for data integrity and completeness.

Source: `src/beadloom/application/doctor.py`

## Specification

### Purpose

The doctor module runs a suite of read-only validation checks against the populated SQLite architecture graph. It identifies structural issues such as missing summaries, orphaned documents, undocumented nodes, isolated nodes, symbol drift, stale sync entries, source coverage gaps, and agent instruction file drift. Each check returns one or more `Check` results with an associated severity level, enabling operators and CI pipelines to assess graph health without modifying any data.

### Severity Enum

Enumeration of check result severity levels.

| Value | String | Meaning |
|-------|--------|---------|
| `OK` | `"ok"` | No issues found for this check |
| `INFO` | `"info"` | Informational finding, no action required |
| `WARNING` | `"warning"` | Potential data quality issue, should be addressed |
| `ERROR` | `"error"` | Critical integrity violation |
| `NOT_RUN` | `"not_run"` | The check could not read what it judges: a database error other than a table the index does not hold, or, for source coverage, an index held in no file. No finding, so it fails nothing; never a clean result, so `doctor_summary` names it (`beadloom-mgux`, `beadloom-vvxy`): a check whose every row is `NOT_RUN` as not run, a check with a finding row beside it as partly run (BDL-UX #387, `beadloom-2hd2`) |

Backed by `enum.Enum` with string values.

### Data Structures

#### Check (dataclass)

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Machine-readable check identifier (e.g., `"empty_summaries"`, `"isolated_nodes"`) |
| `severity` | `Severity` | Severity level of the finding |
| `description` | `str` | Human-readable description of the specific finding |

### Validation Checks

Checks 1 to 10 below are private functions that accept a `sqlite3.Connection` and return
`list[Check]`: the connection checks (`_check_source_coverage` also takes the reads of a
sync-check of the same run). Checks 11 and 12, `_check_git_root` and
`_check_agent_instructions`, accept a `pathlib.Path` project root and return `list[Check]`.
They run only when `run_checks` is given one.

#### 1. `_check_empty_summaries`

Detects nodes where the `summary` column is empty string or `NULL`.

- **Query**: `SELECT ref_id FROM nodes WHERE summary = '' OR summary IS NULL`
- **On no issues**: Returns `[Check("empty_summaries", Severity.OK, "All nodes have summaries.")]`
- **On issues**: Returns one `Check` per affected node with `Severity.WARNING` and message `"Node '<ref_id>' has empty summary."`

#### 2. `_check_unlinked_docs`

Detects documents in the `docs` table that have no `ref_id` linking them to a graph node.

- **Query**: `SELECT path FROM docs WHERE ref_id IS NULL`
- **On no issues**: Returns `[Check("unlinked_docs", Severity.OK, "All docs are linked to nodes.")]`
- **On issues**: Returns one `Check` per affected document with `Severity.WARNING` and message `"Doc '<path>' has no ref_id — unlinked from graph."`

#### 3. `_check_nodes_without_docs`

Detects graph nodes that have no associated documentation via a `LEFT JOIN` on the `docs` table.

- **Query**: `SELECT n.ref_id FROM nodes n LEFT JOIN docs d ON d.ref_id = n.ref_id WHERE d.id IS NULL`
- **Declarations**: a node's `docs:` entries are read from `declared_docs` (the documents inside the docs directory) and `refused_docs` (the entries refused), which the reindex writes.
- **On no issues**: Returns `[Check("nodes_without_docs", Severity.OK, "All nodes have documentation.")]`
- **On issues**: Returns one `Check` per affected node with `Severity.WARNING`. A node that
  declares no document reads `"Node '<ref_id>' has no doc linked."`; that word is said of no
  other node (BDL-UX #449). A node whose `docs:` entries the index holds no document of reads
  `"Node '<ref_id>' declares <N> doc(s) and none of them is indexed: <entries>."`, where each
  document is its project-relative path (`docs/README.md`) and each refused entry is written
  as the graph wrote it, with `(refused: outside <docs_dir>/)` after it. A node with a
  `docs_absent` reason and no indexed document reads `INFO`, as before.

#### 4. `_check_docs_inside_docs_dir`

Names every `docs:` entry the reindex refused because it resolves outside the docs directory
(`docs_dir`, default `docs/`), the owner's rule of 2026-10-25 (BDL-UX #449). The rule lives in
`beadloom.infrastructure.declared_doc_path`, the reindex applies it and records each refusal
in the `refused_docs` table, and this check reads that table, so its row is the sentence the
reindex printed.

- **Query**: `SELECT ref_id, entry, docs_dir, graph_file FROM refused_docs ORDER BY ref_id, entry`
- **On no issues**: Returns `[Check("docs_inside_docs_dir", Severity.OK, "Every docs: entry resolves inside the docs directory.")]`
- **On issues**: Returns one `Check` per refused entry with `Severity.ERROR` and message
  `"Node '<ref_id>' declares docs: <entry>, which resolves outside <docs_dir>/ (docs_dir); refused: move the document under <docs_dir>/ and declare it there."`
- An index written before the table reads as no refusal (`read_refused_docs` asks
  `is_missing_table_error`); any other database error raises out of the check, as it does out
  of the three checks before it.

#### 5. `_check_isolated_nodes`

Detects nodes with no incoming or outgoing edges (completely disconnected from the graph).

- **Query**: `SELECT n.ref_id FROM nodes n LEFT JOIN edges e1 ON e1.src_ref_id = n.ref_id LEFT JOIN edges e2 ON e2.dst_ref_id = n.ref_id WHERE e1.src_ref_id IS NULL AND e2.dst_ref_id IS NULL`
- **On no issues**: Returns `[Check("isolated_nodes", Severity.OK, "No isolated nodes.")]`
- **On issues**: Returns one `Check` per affected node with `Severity.INFO` and message `"Node '<ref_id>' has no edges (isolated)."`

#### 6. `_check_symbol_drift`

Detects nodes where code symbols have changed since the last documentation sync. Uses the `symbols_hash` column in `sync_state` (added in BEAD-08) to compare the stored hash against the current computed hash via `_compute_symbols_hash()`.

- **Query**: `SELECT ref_id, doc_path, symbols_hash FROM sync_state WHERE symbols_hash != '' AND status = 'ok'`
- **On missing table**: The index holds no pair, and the check returns the no-entries row below.
- **On any other `sqlite3.OperationalError`** (a locked index, a pair table older than its `symbols_hash` column): Returns `[Check("symbol_drift", Severity.NOT_RUN, "Symbol drift check not run: the index could not be read (<error>).")]`. Until `beadloom-mgux` the handler caught every exception and both read as `OK`, `"symbols_hash column not present — skipping drift check."`, a row about pairs nobody read.
- **On no entries**: Returns `[Check("symbol_drift", Severity.OK, "No sync entries with symbols_hash to check.")]`
- **On no drift**: Returns `[Check("symbol_drift", Severity.OK, "No symbol drift detected.")]`
- **On drift**: Returns one `Check` per drifted node with `Severity.WARNING` and message `"Node '<ref_id>' has code changes since last doc update (<doc_path>)"`

#### 7. `_check_stale_sync`

Reports the pairs the index RECORDS as not fresh, stale or missing. The status is the one the
last `sync-check` wrote into `sync_state`, and a full reindex resets it, so `doctor` does not
see a reason only the computation knows (`untracked_files`, `missing_modules`) until a check
has recorded it. On one state of the monorepo fixture `doctor` printed `No stale sync
entries.` while `sync-check` reported two stale pairs (BDL-UX #362). By the owner's ruling
of 2026-10-20 (`beadloom-r9t5`, Rule B), `doctor` does not run the computation: every line
says `recorded`, and the check names the command that computes the current verdict.

- **Query**: `SELECT ref_id, doc_path, code_path, status FROM sync_state WHERE status IN ('stale', 'missing')`
- **On missing table**: The index records no pair, and the check returns the no-recorded-pair row below.
- **On any other `sqlite3.OperationalError`** (a locked index among them): Returns `[Check("stale_sync", Severity.NOT_RUN, "Recorded sync verdict check not run: the index could not be read (<error>); `beadloom sync-check` computes the current verdict.")]`. Until `beadloom-mgux` it read as `OK`, `"sync_state not available — skipping."`.
- **On no recorded pair**: Returns one `OK` check, `"No pair is recorded stale or missing in the index; `beadloom sync-check` computes the current verdict."`
- **On recorded pairs**: Returns one `WARNING` per pair, `"Pair recorded <status> for '<ref_id>': doc=<doc_path>, code=<code_path>"`, then one `INFO` check, `"These are the verdicts the index holds; `beadloom sync-check` computes the current verdict."` The `INFO` line does not change the exit code.

#### 8. `_check_index_separator`

Names an index whose paths carry a backslash as one to rebuild (BDL-083 S2f, RFC D11, BDL-UX
#353). The index is written with forward slashes on every platform; an index an older version
built on a Windows checkout holds backslashes, which no `source:` matches, so every directory
node reads "no indexed code" and the declared surface shrinks with nothing that says why.

- **Query**: `SELECT COUNT(*) FROM <table> WHERE instr(<column>, '\') > 0` over `file_index.path`, `code_symbols.file_path`, `code_imports.file_path` and `docs.path`; a table the schema does not hold is skipped
- **On any other `sqlite3.OperationalError`** (a locked index, a table older than its path column): the table is not read, and the check goes on to the next one. Each distinct error is one `Check("index_separator", Severity.NOT_RUN, "Index separator check of table '<table>' not run: the index could not be read (<error>).")`, which names every table that met it (`tables 'file_index', 'code_symbols', 'code_imports', 'docs'` over a locked index). It is not an index whose paths are POSIX (S4R Minor 6, `beadloom-vc0c`). `vc0c` raised the error, and `beadloom doctor` then exited 1 with no row. BDL-UX #380 (`beadloom-vvxy`) gave the check the row the two sync-state checks answer the same error with, returned alone at the first table not read. Since BDL-UX #384 (`beadloom-zw6d`) the findings of the tables read stay beside it, because a table that cannot be read says nothing about the paths of the others
- **On no backslash path and every table read**: Returns `[Check("index_separator", Severity.OK, "Every indexed path is POSIX.")]`
- **On backslash paths**: Returns one `Check` per table with `Severity.WARNING`, the count, and the command that rebuilds the index: `beadloom reindex --full`. The `OK` row of the tables read clean and the `NOT_RUN` rows of the tables not read follow them. Over an index whose `file_index` holds a backslash path and whose `code_imports` is older than its path column, the monorepo fixture's closing line reads `11 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) partly run (index_separator)`, measured at `ee8407e8` (`10 check(s)` before `beadloom-3x0f` added the eleventh check, `docs_inside_docs_dir`): the check found something, so it is one of the checks that ran (BDL-UX #387, `beadloom-2hd2`). Before `beadloom-2hd2` it read `9 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) not run (index_separator)`, and before `beadloom-zw6d` `9 check(s) clean; 1 check(s) not run (index_separator)`
- **Beside a table not read**: the tables read clean are named in one row before the `NOT_RUN` rows, `Check("index_separator", Severity.OK, "Index separator check read tables '<table>', …: every indexed path in them is POSIX.")` (`table '<table>'` and `in it` for one), so the rows say what the check read (BDL-UX #393, `beadloom-2w8u`, the rule derived from the owner's #387 ruling: a check that read something states what it read). Over the monorepo fixture with `code_imports` older than its path column the rows are `[ok] Index separator check read tables 'file_index', 'code_symbols', 'docs': every indexed path in them is POSIX.` and the `NOT_RUN` row of `code_imports`, and the closing line reads `11 check(s) clean; 1 check(s) partly run (index_separator)`, measured at `ee8407e8` (`10 check(s)` before `beadloom-3x0f`). Before `beadloom-2w8u` a table read clean left no row, so the check answered with the `NOT_RUN` row alone and the line read `9 check(s) clean; 1 check(s) not run (index_separator)` for a check that had read three of its four tables. A table the schema does not hold was not read and is not named. A check that read no table, a locked index among them, answers with `NOT_RUN` rows only and is named not run

#### 9. `_check_file_owner`

Names each file two nodes claim (BDL-083 S4, BDL-UX #342, `beadloom-kela`). A module
annotated to one node inside another node's source directory belongs to the annotated node,
for its document pair and its edges alike, by the rule of
`beadloom.infrastructure.file_owner`. Before that rule the file paired with both nodes'
documents, its import edges went to the directory's node, and no check said so. The two
declarations still disagree after it, and only their author can say which one is wrong, so
the row is advisory and names what to change.

A claim by a part of the node whose source holds the file is no disagreement and is no row
(`beadloom-swov`, the S4R verdict's Minor 4). The part owns the file, and its container's
checks still read it, by the rule of #347. On this repository that is the four docs-audit
helpers inside doc-sync's source: docs-audit is `part_of` doc-sync, and doctor printed four
warnings about them, with no remedy, on `60f5408d`.

- **Reads**: `FileOwnership.read(conn)` — every indexed file whose annotation names a node whose source does not hold it and no node whose source does, every node's source, and the direct `part_of` children of each node
- **On no row**: Returns `[Check("file_owner", Severity.OK, "No file is claimed by two nodes: an annotation claims <n> file(s)<…>.")]`. The population names how many of the claims were a part's (`, <k> of them for a part of the node whose source holds it, which owns it`) and how many fall under no source (`, <m> of them where no source holds the file`); a clause whose count is 0 is left out. This repository reads `an annotation claims 4 file(s), 4 of them for a part of the node whose source holds it, which owns it.`
- **On one claimant that is not a part of the node whose source holds the file**: One `Check` with `Severity.WARNING`: `"File '<path>' is claimed by two nodes: its annotation names '<claimant>', and the source of '<owner>' holds it — the annotation decides: '<claimant>' owns it. To keep it so, declare '<claimant>' part_of '<owner>'; to leave it with '<owner>', remove the annotation."`
- **On two or more claimants**: One `Check` with `Severity.WARNING` naming every claimant and ending `no one annotation decides: '<owner>', whose source holds it, keeps it. Name one node in the annotation.`, or `no node owns it. Name one node in the annotation.` when no source holds the file. Several claimants decide nothing even when each of them is a part of the owner
- A file only its annotation places, with no source holding it, is not named: one node claims it
- A part is a direct `part_of` child, the relation #347's scope reads; a grandchild's claim is still a row

#### 10. `_check_source_coverage`

Checks for nodes with untracked source files. Uses `check_source_coverage()` from `doc_sync.engine` to detect files under a node's source directory that are not tracked in `sync_state` or `code_symbols`: every file the index would read there, in every extension it reads and at any depth (BDL-UX #375). Handed the reads of a sync-check of the same run, it judges those and walks nothing (`beadloom-j93v`). Derives `project_root` from the database file path via `PRAGMA database_list`: the directory above the index's `.beadloom/`.

Until BDL-UX #380 (`beadloom-vvxy`) two `except Exception` handlers answered `OK`: `"Could not determine project root — skipping source coverage check."` and `"Source coverage check failed — skipping."`, the second reached over a locked `sync_state`. One `sqlite3.OperationalError` handler now covers both reads, under the rule of the two sync-state checks; an error that is not the database's is not caught.

- **On an index held in no file** (an in-memory database, whose file path is empty): Returns `[Check("source_coverage", Severity.NOT_RUN, "Source coverage check not run: the index is held in no file, so no project root holds the sources it judges.")]`. The empty path used to resolve to the working directory, which the check walked as if it were the project
- **On missing table**: The index is the empty index, and the check returns the no-gaps row below
- **On any other `sqlite3.OperationalError`** (a locked index, a pair table older than its `code_path` column): Returns `[Check("source_coverage", Severity.NOT_RUN, "Source coverage check not run: the index could not be read (<error>).")]`
- **On no gaps**: Returns `[Check("source_coverage", Severity.OK, "All source files are tracked.")]`
- **On gaps**: Returns one `Check` per node with untracked files, `Severity.WARNING` and message `"Node '<ref_id>' has untracked source files: <file_names>"`

#### 11. `_check_git_root`

Names a git root above the project root as an error (BDL-083 S2e, BDL-UX #325, the owner's
ruling of 2026-10-12). Git answers in paths relative to its own root and Beadloom asks in the
project root's, so below the git root `sync-check --since` compares two empty sides and every
pair reads fresh. The layout is refused by name rather than supported. Reads
`beadloom.infrastructure.git_root.nested_root`; runs only when `project_root` is provided.

- **On a project root at the git root, or in no repository, or when git cannot answer**: Returns `[Check("git_root", Severity.OK, "No git root above the project root.")]`
- **On a project root below the git root**: Returns `[Check("git_root", Severity.ERROR, "Project root refused: the git root is above the project root: ...")]`, naming both roots and the rule that the project root must be the git root

This check and `_check_docs_inside_docs_dir` (BDL-UX #449) are the two built-in checks that
emit `Severity.ERROR`. An `ERROR` row fails the Gate's
`doctor` step and makes `beadloom doctor` exit 1.

#### 12. `_check_agent_instructions`

Validates agent instruction files (`.claude/CLAUDE.md` and `.beadloom/AGENTS.md`) for factual drift against actual runtime state. Accepts a `pathlib.Path` project root (not a database connection). Reads both instruction files, extracts factual claims via regex, and compares them with live introspection of the codebase.

This check runs **only when `project_root` is provided** to `run_checks`. It performs up to six sub-checks:

1. **Version claim** (`agent_instructions_version`): Extracts `**Current version:** X.Y.Z` from CLAUDE.md and compares against `beadloom.__version__` (in-tree source of truth, with `importlib.metadata` fallback).
2. **Package claims** (`agent_instructions_packages`): Extracts backtick-wrapped directory names (e.g., `` `infrastructure/` ``) from lines mentioning "Architecture", "DDD", or "packages" in CLAUDE.md, and compares against actual `src/beadloom/` subdirectories containing `__init__.py`.
3. **CLI command count** (`agent_instructions_cli_commands`): Reports the actual number of registered Click commands via `main.commands` introspection. Always returns `Severity.OK` (informational).
4. **MCP tool count** (`agent_instructions_mcp_tools`): Extracts tool names from backtick-wrapped table rows in AGENTS.md (pattern: `` | `tool_name` | ``) and compares the count against `len(_TOOLS)` from `mcp_server`.
5. **Stack keywords** (`agent_instructions_stack`): Extracts `**Stack:** <text>` from CLAUDE.md and verifies it contains expected keywords (`python`, `sqlite`).
6. **Test framework** (`agent_instructions_test_framework`): Extracts `**Tests:** <text>` from CLAUDE.md and verifies it mentions `pytest`.

- **On neither file existing**: Returns an empty list (no checks emitted).
- **On each sub-check match**: Returns `Check("<name>", Severity.OK, ...)`.
- **On each sub-check mismatch**: Returns `Check("<name>", Severity.WARNING, ...)`.

### Agent Instructions Freshness Helpers

Helper functions supporting `_check_agent_instructions`:

| Function | Visibility | Purpose |
|----------|------------|---------|
| `_extract_version_claim(text)` | private | Extract version from `**Current version:** X.Y.Z` pattern |
| `_extract_package_claims(text)` | private | Extract backtick-wrapped package names from Architecture/DDD lines |
| `get_actual_version()` | **public** | Read `beadloom.__version__` (in-tree), fallback to `importlib.metadata` |
| `_get_actual_cli_commands()` | private | Introspect Click `main.commands` for registered command names |
| `_get_actual_mcp_tool_count()` | private | Count tools from `mcp_server._TOOLS` list |
| `_get_actual_packages(project_root)` | private | Scan `src/beadloom/` for directories with `__init__.py` |

`get_actual_version()` is the public version-resolution entry point. Callers and tests depend on this name (not a private symbol), so version resolution is assertable through a stable public API. The in-tree `beadloom.__version__` is the source of truth; installed package metadata (`importlib.metadata`) is deliberately *not* consulted first because editable installs frequently carry stale metadata.

Regex patterns used for extraction:

| Pattern | Regex | Source |
|---------|-------|--------|
| `_VERSION_RE` | `\*\*Current version:\*\*\s*(\d+\.\d+\.\d+)` | CLAUDE.md |
| `_PACKAGE_RE` | `` `(\w+)/` `` | CLAUDE.md (Architecture/DDD lines) |
| `_MCP_TOOL_RE` | `\|\s*`(\w+)`\s*\|` | AGENTS.md |
| `_STACK_RE` | `\*\*Stack:\*\*\s*(.+)` | CLAUDE.md |
| `_TESTS_RE` | `\*\*Tests:\*\*\s*(.+)` | CLAUDE.md |

### Execution Order

`run_checks` executes the connection checks in a fixed order, then, when `project_root` is
provided, the two checks over the project root:

1. `_check_empty_summaries`
2. `_check_unlinked_docs`
3. `_check_nodes_without_docs`
4. `_check_docs_inside_docs_dir`
5. `_check_isolated_nodes`
6. `_check_symbol_drift`
7. `_check_stale_sync`
8. `_check_index_separator`
9. `_check_file_owner`
10. `_check_source_coverage`
11. `_check_git_root` (only when `project_root is not None`)
12. `_check_agent_instructions` (only when `project_root is not None`)

The closing line counts distinct check names, not the entries of this list (`doctor_summary`,
below). Measured at `266f552e`, over the monorepo fixture, whose project holds neither
instruction file, `beadloom doctor` reads `11 check(s) clean`: the ten connection checks and
`git_root`, because `_check_agent_instructions` returns no row there. On this repository it
reads `17 check(s)`: the same eleven and the six names `_check_agent_instructions` gives its
sub-checks, `agent_instructions_version`, `agent_instructions_packages`,
`agent_instructions_cli_commands`, `agent_instructions_mcp_tools`, `agent_instructions_stack`
and `agent_instructions_test_framework`.

### CLI Interface

```
beadloom doctor [--project DIR]
```

- **Command source**: `src/beadloom/services/commands/index_ops.py` (registered on the shared `main` Click group from `beadloom.services.commands._root`; BDL-059 S4 split from the former monolithic `services/cli.py`).
- `--project DIR`: Path to the project root (defaults to current directory).
- The CLI opens the database via `open_db` from `beadloom.infrastructure.db` and passes `project_root` to `run_checks`, enabling the git-root check (check 11) and the agent instructions check (check 12).
- Output: Formatted list of checks with severity markers (`[ok]`, `[info]`, `[warn]`, `[ERR]`, `[not run]`) via `click.echo`, then one closing line, `Doctor: <doctor_summary(checks)>; measured by beadloom <version> from <import path>` (BDL-UX #374): the sentence the Gate's `doctor` step prints, naming the beadloom that measured it. When the project's `.venv/bin/beadloom` imports another copy, one `Instrument mismatch: …` line goes to stderr first; the exit code is unchanged by it.
- Exits with error if the database file is not found at `<project>/.beadloom/beadloom.db`.
- Exit codes: 0 when no check reads `ERROR`; 1 when one does (since BDL-083 S2e the git root above the project root, `_check_git_root`, and since BDL-UX #449 a `docs:` entry outside the docs directory, `_check_docs_inside_docs_dir`) or when the database is missing. A `NOT_RUN` row does not change it: the closing line names it. The rule is the one the Gate's `doctor` step applies to the same rows.

## API

### Public Functions

```python
def run_checks(
    conn: sqlite3.Connection,
    *,
    project_root: Path | None = None,
    source_reads: Sequence[SourceRead] | None = None,
) -> list[Check]
```

Run all validation checks against the database and return the combined list of `Check` results. The connection must point to a populated beadloom database (i.e., after `beadloom reindex` has been run). When `project_root` is provided, the git-root check and the agent instructions freshness check (checks 11 and 12) are also executed. `source_reads` are what a sync-check of the same run read (`doc_sync.sync_rows.SyncRun.reads`), which `_check_source_coverage` judges instead of walking the scan paths again; the Gate's doctor step passes its sync-check step's, and `beadloom doctor` passes none and walks once (`beadloom-j93v`).

```python
def doctor_summary(checks: list[Check]) -> str
```

The one-line count over a `run_checks` result: `N check(s) clean`, `N check(s): 0 error(s), W warning(s), I info`, or `E integrity error(s) across N check(s)`. It counts distinct check names, never findings, and never calls a warning clean (BDL-UX #174). A check whose every row is `NOT_RUN` is not among the `N` that ran; it is named in a closing clause, `; K check(s) not run (<names in name order>)`, so a run with one never reads as only clean (`beadloom-mgux`). A check with a `NOT_RUN` row and a finding row beside it, the separator check over a table it could not read, ran in part: it is among the `N`, its findings are counted with the others, and it is named in a second clause after the first, `; J check(s) partly run (<names in name order>)`, so a warning always belongs to a check that ran (BDL-UX #387, `beadloom-2hd2`, the owner's rule of 2026-10-24). With both, the line ends `; K check(s) not run (…); J check(s) partly run (…)`. The names come from `checks_not_run(checks)` and `checks_partly_run(checks)`, and the clauses from `not_run_clauses`, all three read by the portal's Doctor card too (`beadloom-zw6d`, `beadloom-2hd2`). Until `beadloom-2hd2` any `NOT_RUN` row named its check not run and left it out of `N` while its warnings stayed in the counts: the separator check alone over two backslash paths and one unreadable table read `0 check(s): 0 error(s), 2 warning(s), 0 info; 1 check(s) not run (index_separator)`, and reads `1 check(s): 0 error(s), 2 warning(s), 0 info; 1 check(s) partly run (index_separator)`. Over an index whose `sync_state` reads meet a lock, the line reads `7 check(s): 0 error(s), 1 warning(s), 1 info; 3 check(s) not run (source_coverage, stale_sync, symbol_drift)`, measured at `266f552e` (`6 check(s)` before `beadloom-3x0f` added `docs_inside_docs_dir`). It read `9 check(s): 0 error(s), 1 warning(s), 1 info` before `beadloom-mgux`, and `7 check(s): …; 2 check(s) not run (stale_sync, symbol_drift)` before `beadloom-vvxy`, which brought the source-coverage check under the rule. Both are one lower than the same run reads at `266f552e`, for the check `beadloom-3x0f` added. Moved here from the Gate in BDL-UX #374, because `beadloom doctor` now ends on the same line and one sentence about one run has one home.

```python
def checks_not_run(checks: Sequence[Check]) -> list[str]
```

The names of the checks whose every row is `NOT_RUN`, sorted and each named once. It is the one reading of "a check not run" for every surface of a run: `doctor_summary`'s closing clause and the dashboard's `doctor.not_run_checks` (BDL-UX #384, `beadloom-zw6d`). Until BDL-UX #387 (`beadloom-2hd2`) it named every check with a `NOT_RUN` row.

```python
def checks_partly_run(checks: Sequence[Check]) -> list[str]
```

The names of the checks with a `NOT_RUN` row and a row of any other severity, `OK` among them, sorted and each named once: the one reading of "a check partly run", for `doctor_summary`'s second clause and the dashboard's `doctor.partly_run_checks` (BDL-UX #387, `beadloom-2hd2`). No name is in both lists.

```python
def not_run_clauses(not_run: Sequence[str], partly_run: Sequence[str]) -> str
```

The clauses that follow the counts, `; K check(s) not run (<names>)` and then `; J check(s) partly run (<names>)`, each only when it names a check, and the empty string when neither does. `doctor_summary` ends on it, and the portal's Doctor card writes its detail with it from the dashboard's figures, so the two texts cannot drift apart (`beadloom-2hd2`).

```python
def get_actual_version() -> str
```

Public version-resolution entry point. Returns the in-tree `beadloom.__version__`, falling back to `importlib.metadata.version("beadloom")` only if the source version is unavailable.

### Public Classes

```python
class Severity(enum.Enum):
    OK = "ok"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    NOT_RUN = "not_run"

@dataclass
class Check:
    name: str
    severity: Severity
    description: str
```

## Invariants

- The connection checks (1 to 10) always execute. There is no mechanism to skip an individual
  check.
- `_check_git_root` and `_check_agent_instructions` run only when `project_root` is provided to `run_checks`.
- Each check independently returns its own result list. A failure in one check does not affect others.
- When a check finds no issues, it returns exactly one `Check` with `Severity.OK`.
- When a check finds N issues, it returns exactly N `Check` objects (one per affected entity).
- `run_checks` never modifies the database. All operations are `SELECT` queries (plus the `check_source_coverage` call which is also read-only).
- `_check_agent_instructions` never modifies any files. It only reads `.claude/CLAUDE.md` and `.beadloom/AGENTS.md`.
- `_check_symbol_drift`, `_check_stale_sync`, `_check_index_separator` and `_check_source_coverage` read a table the index does not hold as the empty index, and every other `sqlite3.OperationalError`, a locked index or a missing column among them, as a `NOT_RUN` row naming the error (`beadloom-mgux`, `beadloom-vvxy`). None of them answers an unread index with `OK`. A check that read part of what it judges states that part in a row of its own beside the `NOT_RUN` row, so its rows make it partly run: the separator check names the tables it read clean (`beadloom-2w8u`). The other three answer `NOT_RUN` only from a read made before they judge anything, so that row is the whole of their outcome: `_check_stale_sync` issues one query, `_check_symbol_drift`'s row comes from its `sync_state` query, and `_check_source_coverage` reads every table it needs before it judges any node. Six checks guard no read beyond the missing table: `_check_empty_summaries`, `_check_unlinked_docs`, `_check_nodes_without_docs`, `_check_docs_inside_docs_dir`, `_check_isolated_nodes` and `_check_file_owner`. The two that read `declared_docs` or `refused_docs` answer an index without those tables as holding none (BDL-UX #449). A locked index raises out of the first of them, and an index whose `code_symbols` lacks its `annotations` column raises out of `_check_file_owner`, so `beadloom doctor` exits 1. The read of `code_symbols` that `_check_symbol_drift` makes for each pair, after its guarded `sync_state` query, is guarded by no handler either.
- `_check_source_coverage` reads an index held in no file as a `NOT_RUN` row, since no project root holds the sources it judges.
- `_check_agent_instructions` returns an empty list (not an OK check) when neither instruction file exists.

## Constraints

- Requires a populated SQLite database. Running doctor before `beadloom reindex` will produce misleading results (e.g., all checks return OK on empty tables).
- No auto-fix capability. Doctor is strictly read-only and diagnostic.
- No check prioritization or filtering. The caller receives all results and must decide how to present or act on them.
- `ERROR` is emitted by two built-in checks: `_check_git_root`, for a project root below the git root (BDL-083 S2e), and `_check_docs_inside_docs_dir`, for a `docs:` entry outside the docs directory (BDL-UX #449).
- `_check_symbol_drift` depends on `doc_sync.engine._compute_symbols_hash` being available; it imports the function at call time.
- `_check_source_coverage` depends on `doc_sync.engine.check_source_coverage` and derives `project_root` from the database path via `PRAGMA database_list`; it does not read the `project_root` handed to `run_checks`.
- `_check_agent_instructions` depends on `beadloom.__version__` being defined in the package `__init__.py`, and on `beadloom.services.cli.main` being a Click group with a `.commands` dict.
- `get_actual_version` prefers the in-tree `beadloom.__version__` over `importlib.metadata` to avoid false drift from stale editable-install metadata.

## Testing

Test files: `tests/integration/application/doctor/test_doctor.py`,
`tests/integration/application/doctor/test_doctor_drift.py`,
`tests/integration/application/doctor/test_doctor_instructions.py`, and since BDL-080
`tests/integration/application/doctor/test_doctor_reads_a_site_node_as_a_documented_service.py`:
a node declared `kind: site` is read as `service` by the loader, so `docs generate` writes its
page under `docs/services/` and doctor finds it documented, with 0 errors.

Tests should cover the following scenarios:

- **All-clear**: Verify that a well-formed graph (nodes with summaries, linked docs, edges)
  produces one `Severity.OK` result per connection check and no other row: ten, measured at
  `266f552e` over an empty schema. With `project_root` provided, `_check_git_root` adds one
  `OK` row, and `_check_agent_instructions` one `OK` row per sub-check whose claim the
  instruction files carry, up to six, or none when neither file exists: eleven rows over a
  project without instruction files, up to seventeen with both files, measured at `266f552e`.
- **Empty summaries**: Insert nodes with `NULL` and `""` summaries; verify `WARNING` checks are returned with correct `ref_id` in the description.
- **Unlinked docs**: Insert docs with `ref_id IS NULL`; verify `WARNING` checks with correct `path`.
- **Nodes without docs**: Insert nodes with no corresponding `docs` rows; verify `WARNING` checks.
- **A docs: entry outside the docs directory**: A node declaring `../NOTES.md` and `README.md` reads one `ERROR` row carrying the reindex's sentence, and its `nodes_without_docs` row names both entries instead of `no doc linked`; an index without `refused_docs` reads `OK` (`tests/integration/application/doctor/test_doctor_refuses_a_docs_entry_outside_the_docs_directory.py`, BDL-UX #449).
- **Isolated nodes**: Insert nodes with no edges; verify `INFO` checks.
- **Symbol drift**: Modify code symbols after establishing a baseline `symbols_hash`; verify `WARNING` checks are returned for drifted nodes.
- **Symbol drift graceful degradation**: Verify that missing `symbols_hash` column returns OK with skip message.
- **Recorded stale or missing pairs**: Insert `sync_state` rows with `status = 'stale'` or `'missing'`; verify one `WARNING` per pair saying `recorded`, then the `INFO` line naming `beadloom sync-check`.
- **Source coverage gaps**: Create nodes with source directories containing untracked files; verify `WARNING` checks.
- **Source coverage not run**: Verify that an index held in no file, which names no project root, and a database error other than a missing table each return one `NOT_RUN` row (`beadloom-vvxy`).
- **Agent instructions version drift**: Create a CLAUDE.md with a mismatched version claim; verify `WARNING` for `agent_instructions_version`.
- **Agent instructions package drift**: Create a CLAUDE.md listing a package that does not exist under `src/beadloom/`; verify `WARNING` for `agent_instructions_packages`.
- **Agent instructions MCP tool drift**: Create an AGENTS.md with a tool table row count that does not match `_TOOLS`; verify `WARNING` for `agent_instructions_mcp_tools`.
- **Agent instructions missing files**: Verify that when neither CLAUDE.md nor AGENTS.md exists, `_check_agent_instructions` returns an empty list.
- **Mixed results**: Combine multiple issues and verify the full result list contains the expected number and types of checks.
- **Not run and partly run**: A check whose every row is `NOT_RUN` is named by `checks_not_run` and left out of the count; a check with a finding beside a `NOT_RUN` row is named by `checks_partly_run`, counted among the checks that ran, and the closing line ends `; K check(s) not run (…); J check(s) partly run (…)` (`tests/integration/application/doctor/test_a_check_partly_run_is_counted_among_the_checks_that_ran.py`, BDL-UX #387).
- **A check states what it read**: Beside a table it could not read, the separator check names the tables it read clean in an `OK` row and is partly run; a check that read no table has `NOT_RUN` rows only and stays not run; a table the schema does not hold is not named (`tests/integration/application/doctor/test_the_separator_check_states_the_tables_it_read.py`, BDL-UX #393).
- **Empty database**: Verify behavior on a schema with no rows (all checks should return OK since there are no entities to flag).
