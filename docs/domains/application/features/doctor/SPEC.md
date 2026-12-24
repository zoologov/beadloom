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

The check joins each node to its indexed documents and reads `docs_absent`
from `nodes.extra`. Keeping documented nodes in the result lets it warn
when a node still declares a reason for having no docs despite having one.

```sql
SELECT n.ref_id, n.extra, d.path FROM nodes n
LEFT JOIN docs d ON d.ref_id = n.ref_id
ORDER BY n.ref_id, d.path
```

An external URL added with [`beadloom link`](../../../../services/cli.md#beadloom-link)
does not satisfy this check or assign a `ref_id` to an unlinked document.
To document the node, list the local file under its `docs:` field, run
`beadloom reindex` and check the result with `beadloom doctor`.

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

Validates existing `.claude/CLAUDE.md` and `.beadloom/AGENTS.md` files for factual
drift. Doctor reads the files it finds and never creates or refreshes them.
References below to `setup-rules --refresh` describe historical measurements.
That command was retired. For a project with an earlier workflow, preserve
the files for the [conversion inventory](../../../../guides/workflow-upgrade.md#preview-an-isolated-copy).

The check accepts a `pathlib.Path` project root and extracts factual claims
via regex. Four of the claims describe the
project, and each is compared with what the project declares about itself, read through
`beadloom.onboarding.scanner.project_facts` and the project's `.beadloom/flow.yml`: its
version, its packages under `src/`, its stack and its test framework. The other two read
Beadloom's own surface, the CLI commands and the MCP tools. Until BDL-UX #183 (BDL-061 S3b,
`66592379`) the four project claims were compared with Beadloom's own state: the version
with `beadloom.__version__`, the packages with a scan of `src/beadloom/`, the stack with the
keywords `python` and `sqlite`, and the test framework with the string `pytest`.

The linter and type-checking lines of the project-info region are no claim this check reads.
Since BDL-UX #488 (`beadloom-b0jl`) their qualifiers, `(lint + format)` and `--strict`, are
read from the project's configuration of ruff and mypy (the agent-prime SPEC says how), and
doctor's rows and closing line over a refreshed region are the same before and after that
change, measured on 2026-10-27 at `0b30d7f9` over the monorepo fixture and this repository.

This check runs **only when `project_root` is provided** to `run_checks`. It returns no row
when neither file holds any text (absent, unreadable or empty). Otherwise it performs up to
six sub-checks, each returning one row or none:

1. **Version claim** (`agent_instructions_version`, `_check_version_claim`): Extracts the
   claim from `**Current version:** <version>` in CLAUDE.md, the token after the label that
   begins with a digit or a `v` and a digit, a trailing `.`, `,`, `;`, `:` or `)` left out,
   and compares it with
   `detect_project_version(project_root)`, the version the project declares in
   `pyproject.toml` (`[project]`, `[tool.poetry]`, or a `dynamic` version through
   `[tool.hatch.version]` or `[tool.setuptools.dynamic]`), `package.json` or `Cargo.toml`,
   read in that order. The first of them that declares a version gives it, unless a file
   ahead of it is present and was not read: that file may declare the version that wins, so
   the version is unknown. A version read from `pyproject.toml`, static or `dynamic`, is its
   PEP 440 normal form (`version_normal_form`, through `packaging.version.Version`), the
   version the build names the distribution with; a `package.json` or `Cargo.toml` version
   follows no PEP 440 and is taken as written. No row when CLAUDE.md claims no version.
   - `OK` when the claim names the version: the claim is the declared text, or the declared
     version is a PEP 440 normal form and the claim is a spelling of it (`1.0.0-rc1`,
     `1.0.0RC1` or `1.0.0.rc1` of `1.0.0rc1`, `v1.0.0` of `1.0.0`):
     `Version claim matches: <version>`.
   - `WARNING` when they differ:
     `Version drift: CLAUDE.md claims <claim>, this project declares <version>`.
   - `INFO` when every file present was read and none declares a version:
     `CLAUDE.md claims version <claim>; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`
   - `INFO` when the version is unknown because a file present was not read, naming each
     file not read and why, joined by `; ` (`unread_version_manifests(project_root)`):
     `CLAUDE.md claims version <claim>; Beadloom could not read <file> (<reason>) — not verified.`
     The reasons are the test-framework sub-check's below, and `version is not a string`
     for a `version` whose value is a number, a table or `null`, and
     `` the version `<text>` in [project] is not a PEP 440 version `` (or `[tool.poetry]`) for
     a static `pyproject.toml` version PEP 440 does not accept, which hatchling, setuptools
     and poetry-core refuse to build. A `Cargo.toml` version
     inherited from the workspace is no such value: it reads the row below. An empty string
     declares no version. The file is the
     manifest, or the module a `dynamic` version points to when that module is not UTF-8 or
     cannot be opened.
   - `INFO` when `[project]` of `pyproject.toml` lists `version` in its `dynamic` array and
     Beadloom did not follow it (`unfollowed_dynamic_version(project_root)`). The manifest
     declares the version, so the reading order stops there and no later manifest's version
     stands for it:
     `CLAUDE.md claims version <claim>; pyproject.toml declares a dynamic version Beadloom did not follow (<reason>) — not verified.`
     The reason names where Beadloom looked: `<path> does not exist` for a
     `[tool.hatch.version]` `path`, `neither <path>.py nor <path>/__init__.py exists` for a
     `[tool.setuptools.dynamic]` `attr`, the two files setuptools tries for its module,
     `<path> is outside the project`, and what it found there. A hatch `path` is read as hatch's default pattern reads it, hatchling
     1.32.4's `DEFAULT_PATTERN` searched line by line:
     `(?i)^(__version__|VERSION) *= *(['"])v?(?P<version>.+?)\2`. The first line in file
     order that assigns `__version__` or `VERSION`, in any case, at the start of the line and
     without an annotation, gives the quoted string after it, at least one character long,
     with a leading `v` stripped. The module is decoded as UTF-8 with a byte-order mark kept, as
     hatch decodes it. A module the pattern matches nowhere reads
     `no line of <path> matches hatch's default version pattern`: an annotated, indented or
     chained assignment, a number, a call, an f-string and an empty string among them. A table
     that sets a `pattern` other than the empty string reads
     `[tool.hatch.version] sets its own pattern, and Beadloom reads a hatch path only by hatch's default pattern`.
     Only hatch's `regex` source, its default when the table names none, is read by the
     pattern. Under `source = "code"` hatch executes the module and evaluates its
     `expression`, `__version__` by default, and Beadloom executes no project code, so a
     module present reads
     `[tool.hatch.version] sets source "code", which executes the module for its version, and Beadloom does not execute project code`,
     and a missing one `<path> does not exist` first, as hatch checks the file first. An
     empty `source`, which hatchling 1.32.4 refuses, reads
     `[tool.hatch.version] sets an empty source, which hatch refuses`, and any other source
     (`env`, `vcs`, a plugin) reads
     `[tool.hatch.version] sets source "<source>", and Beadloom follows only hatch's regex source`,
     with or without a `path`. For a `[tool.setuptools.dynamic]` `attr` the
     reasons are `<path> assigns no <attribute>`, `<attribute> in <path> is not a string literal`
     (a number, a call or an f-string) and `<attribute> in <path> is an empty string`. The
     attribute is the attr's last dotted component, as setuptools splits it: `VERSION` for
     `attr = "app.VERSION"`. The module is looked for as setuptools' `read_attr` looks for it
     (`scanner/setuptools_attr.py`): a bare `attr` names the module `__init__`, and the module's
     path is the most specific `[tool.setuptools]` `package-dir` mapping of the module or a
     package above it, else the `""` mapping, else the single directory a `packages.find`
     `where` names, else `src` when `src/` is a directory and no `packages`, `py-modules` or
     named mapping is declared, else the project root. `<path>.py` is tried before
     `<path>/__init__.py`, and only the first that exists is read, so a module that does not
     assign the attribute is named and no later file stands in. The first assignment of that attribute in the module decides, and
     an annotation is allowed (`__version__: str = "1.0.0"`). Under a setuptools `attr` a
     chained assignment assigns each of its targets, so `__version__ = VERSION = "1.0.0"`
     gives `1.0.0` for either name. A text a hatch `path` or a setuptools `attr` gives that
     PEP 440 does not accept reads
     `` the version `<text>` read from <path> is not a PEP 440 version ``: the text hatch's
     pattern read, its `v` stripped, or the literal setuptools reads. The module was found
     and read, so no other module or pointer is read in its place.
     With neither pointer the reason names the build backend
     of `[build-system]`, or `no build backend named` when it names none:
     `build backend <backend>, and Beadloom follows only a [tool.hatch.version] path or a [tool.setuptools.dynamic] attr`
     (setuptools-scm, flit, pdm, a setuptools `file`). A pointer in a
     `pyproject.toml` whose `[project]` declares no dynamic version, and gives no version,
     still declares none.
   - A `Cargo.toml` whose `[package]` inherits its version from the workspace, by
     `version.workspace = true` or `version = { workspace = true }`, gives the
     `[workspace.package]` version of the same file, compared as any other version. The
     package Beadloom reads is the project root's own `Cargo.toml`, so every directory above
     it is above the project root: the project root bounds the search, and no `Cargo.toml`
     above it is read. When the inheritance is not followed the row is `INFO`
     (`unfollowed_workspace_version(project_root)`), and no file is named as not read:
     `CLAUDE.md claims version <claim>; Cargo.toml inherits its version from the workspace, <reason> — not verified.`
     The reason is
     `which Beadloom did not find (no [workspace.package] table in Cargo.toml, and Beadloom reads no Cargo.toml above the project root)`,
     `whose [workspace.package] table in Cargo.toml declares no version` (an empty string
     among them) or
     `whose [workspace.package] version in Cargo.toml is not a string`. A `[package]` version
     that is a number or a table other than the workspace one keeps the reason
     `version is not a string`.

   Until BDL-UX #479 (`beadloom-k33s`) a file not read counted as one declaring no version.
   Measured on 2026-10-27 at `b0236144` over the monorepo fixture with a root `package.json`
   whose first line inside the object is `// the web client` and which declares `1.0.0`,
   and a claim of `1.0.0`, the row read
   `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`
   With the change applied on `b0236144` it reads
   `[info] CLAUDE.md claims version 1.0.0; Beadloom could not read package.json (not JSON: Expecting property name enclosed in double quotes at line 2, column 3) — not verified.`
   A version a later manifest declared stood for the project's as well: beside the same
   `package.json` a `Cargo.toml` declaring `2.0.0` read
   `Version drift: CLAUDE.md claims 1.0.0, this project declares 2.0.0`, and it now reads the
   row that names `package.json`.

   Until BDL-UX #495 (`beadloom-eeje`) a `dynamic` version Beadloom did not follow counted as
   no version. Measured on 2026-10-27 at `38d1abcf` (its `src` identical to `177ef466`) over
   a `pyproject.toml` declaring `dynamic = ["version"]` and a `[tool.hatch.version]` `path`
   naming `src/app/__init__.py`, the file absent, and a claim of `1.0.0`, the row read
   `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`
   With the change applied on `38d1abcf` it reads
   `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (src/app/__init__.py does not exist) — not verified.`
   Over the module holding `__version__ = 1` the reason is
   `__version__ in src/app/__init__.py is not a string literal`. Beside a `package.json`
   declaring `2.0.0` the first fixture read
   `Version drift: CLAUDE.md claims 1.0.0, this project declares 2.0.0`, and it now reads the
   row that names the dynamic version. `__version__ = version("app")` read
   `Version drift: CLAUDE.md claims 1.0.0, this project declares app`, and an annotated
   `__version__: str = "1.0.0"` read as declaring none. The first now reads the row that
   names the dynamic version, the second `Version claim matches: 1.0.0`.

   Until BDL-UX #497 (`beadloom-acev`) the module was read for `__version__` whatever
   attribute a setuptools `attr` named. Measured on 2026-10-27 on `75b6d3cd`'s `src` over a
   `pyproject.toml` declaring `dynamic = ["version"]` and, under `[tool.setuptools.dynamic]`,
   `version = { attr = "app.VERSION" }`, with `src/app/__init__.py` holding
   `__version__ = "9.9.9"` and `VERSION = "1.0.0"`, a claim of `1.0.0` read
   `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 9.9.9`, and a claim
   of `9.9.9` read `[ok] Version claim matches: 9.9.9`. Both compared the claim with a number
   the manifest never named. With the change applied they read
   `[ok] Version claim matches: 1.0.0` and
   `[warn] Version drift: CLAUDE.md claims 9.9.9, this project declares 1.0.0`. A module
   holding only `__version__ = "9.9.9"` read the same drift, and it now reads the row that
   names the dynamic version, with the reason `src/app/__init__.py assigns no VERSION`.
   `VERSION = __version__` beside `__version__ = "1.0.0"` read
   `Version claim matches: 1.0.0` by reading the other attribute, and it now reads that row
   with the reason `VERSION in src/app/__init__.py is not a string literal`.

   Until BDL-UX #500 (`beadloom-9uia`) a hatch `path` was read by the attribute rule, for its
   first `__version__` assignment, while hatch builds the version its default pattern reads.
   Measured on 2026-10-27 on `fe5868d4`'s `src` over a `pyproject.toml` declaring
   `dynamic = ["version"]` and a `[tool.hatch.version]` `path` naming `src/app/__init__.py`,
   a module holding `VERSION = "1.0.0"` and then `__version__ = "9.9.9"` and a claim of
   `1.0.0` read
   `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 9.9.9`, where
   hatchling 1.32.4 builds `1.0.0`. `__version__ = "v1.0.0"` read
   `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares v1.0.0`, and
   `__version__: str = "1.0.0"` read `[ok] Version claim matches: 1.0.0` for a module hatch
   cannot build a version from. With the change applied the first two read
   `[ok] Version claim matches: 1.0.0` and the third
   `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (no line of src/app/__init__.py matches hatch's default version pattern) — not verified.`
   The reasons #495 named under a hatch `path` (`__version__ in <path> is not a string literal`,
   `<path> assigns no __version__`, `__version__ in <path> is an empty string`) give way to
   it: a module they described is read when another line matches the pattern, and is named
   for the pattern when no line does.

   Until BDL-UX #502 (`beadloom-58j7`) a hatch `source` other than `regex` with a `path` kept
   the attribute rule's reading, the module's first `__version__` string literal, while
   hatch's `code` source executes the module and the others never read it. Measured on
   2026-10-27 on `65c1230c`'s `src` over a `pyproject.toml` declaring `dynamic = ["version"]`
   and a `[tool.hatch.version]` with `source = "code"` and a `path` naming
   `src/app/__init__.py`, a module holding `__version__ = "1.0.0"` and then
   `__version__ = "2.0.0"` and a claim of `1.0.0` read `[ok] Version claim matches: 1.0.0`,
   and a claim of `2.0.0` read
   `[warn] Version drift: CLAUDE.md claims 2.0.0, this project declares 1.0.0`, where
   hatchling 1.32.4 executes the module and builds `2.0.0`. A computed
   `__version__ = ".".join(["1", "0", str(1 + 1)])` read
   `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares .` where hatch
   builds `1.0.2`, and `source = "env"`, `"vcs"` or a plugin name with a `path` read the
   module's `1.0.0` where hatch builds the variable's or the tag's version or fails on an
   unknown source. `source = ""` read the attribute rule's `9.9.9` over a table hatch
   refuses. With the change applied each reads `INFO` naming the source. Without a `path`
   these sources read the no-pointer reason naming the build backend, and they now read the
   same source reasons.

   Until BDL-UX #496 (`beadloom-ihbb`) a version inherited from the workspace was a version
   that is not a string. Measured on 2026-10-28 at `195706d6` over a `Cargo.toml` whose
   `[package]` declares `version.workspace = true` and whose `[workspace.package]` declares
   `1.0.0`, and a claim of `1.0.0`, the row read
   `[info] CLAUDE.md claims version 1.0.0; Beadloom could not read Cargo.toml (version is not a string) — not verified.`
   over a file Beadloom had read, and the CLAUDE.md renderer wrote no version line. With the
   change applied on `195706d6` it read `[ok] Version claim matches: 1.0.0`, and
   `setup-rules --refresh` wrote `- **Current version:** 1.0.0`. Doctor exited 0 over every
   shape below, before and after.

   | Shape (`[package]` inherits; claim `1.0.0`) | Row before | Row after |
   |---|---|---|
   | `[workspace.package]` `version = "1.0.0"` in the same file, dotted key or inline table | `INFO` could not read Cargo.toml (version is not a string) | `OK` Version claim matches: 1.0.0 |
   | the same, the table after `[package]` | `INFO` could not read | `OK` |
   | the same, `version = "2.0.0"` | `INFO` could not read | `WARNING` Version drift: CLAUDE.md claims 1.0.0, this project declares 2.0.0 |
   | no `[workspace.package]` table, dotted key or inline table | `INFO` could not read | `INFO` inherits …, which Beadloom did not find (…) |
   | the workspace root one directory above the project root, which is the package's directory | `INFO` could not read | `INFO` inherits …, which Beadloom did not find (…) |
   | `[workspace.package]` declaring no version | `INFO` could not read | `INFO` inherits …, whose [workspace.package] table in Cargo.toml declares no version |
   | `[workspace.package]` `version = 1` or `version = { a = 1 }` | `INFO` could not read | `INFO` inherits …, whose [workspace.package] version in Cargo.toml is not a string |
   | a virtual workspace at the project root, its member in `app/` | `INFO` this project declares none | unchanged: no member is read |
   | `[package]` `version = 1`, `1.0`, `{ path = "x" }` or `version.workspace = false` | `INFO` could not read Cargo.toml (version is not a string) | unchanged |

   Until BDL-UX #503 (`beadloom-uhbd`) a version read from `pyproject.toml` was the text as
   written, and the claim was read only as far as its `X.Y.Z`. Measured on 2026-10-28 at
   `e4f26e35` over a `[tool.hatch.version]` `path` naming `src/app/__init__.py`: over
   `__version__ = "1.0.0-rc1"` and a claim of `1.0.0rc1`, the name hatchling 1.32.4 gives the
   wheel, the row read
   `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 1.0.0-rc1`, and
   `setup-rules --refresh` wrote `- **Current version:** 1.0.0-rc1`. Over a triple-quoted
   `__version__` holding `1.0.0`, from which hatch's default pattern reads `"` and the build
   fails, the row read
   `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares "`, and the refresh
   wrote `- **Current version:** "`. With the change applied on `e4f26e35` the first reads
   `[ok] Version claim matches: 1.0.0rc1` and the refresh writes
   `- **Current version:** 1.0.0rc1`; the second reads
   `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (the version `"` read from src/app/__init__.py is not a PEP 440 version) — not verified.`
   and the refresh writes no version line. Hatchling 1.32.4 names its files and its
   `.dist-info` directory with the normal form and validates the version by it, while the
   `Version` field of its `METADATA` keeps the text as written, surrounding whitespace removed
   (`original_version`); the normal form is the one every backend measured agrees on, and a
   claim in the `METADATA` spelling matches it. Doctor exits 0 over every shape below, before
   and after. The same spelling was measured under a static `[project] version`, a hatch
   `path`, a setuptools `attr` and a `[tool.poetry] version`, each backend running its own
   PEP 517 metadata hook; the claim is the normal form the build names, or `1.0.0` where every
   backend refuses the text. 52 of the 59 measured cases changed.

   | Spelling | hatchling 1.32.4 (files; `METADATA` where it differs) | setuptools 84.2.1 | poetry-core 2.5.0 | Row before | Row after |
   |---|---|---|---|---|---|
   | `1.0.0` | `1.0.0` | `1.0.0` | `1.0.0` | `OK` | unchanged |
   | `1.0.0-rc1` | `1.0.0rc1` (`1.0.0-rc1`) | `1.0.0rc1` | `1.0.0rc1` | `WARNING` claims 1.0.0, declares 1.0.0-rc1 | `OK` matches: 1.0.0rc1 |
   | `1.0.0rc1` | `1.0.0rc1` | `1.0.0rc1` | `1.0.0rc1` | `WARNING` claims 1.0.0 | `OK` matches: 1.0.0rc1 |
   | `1.0.0.rc1` | `1.0.0rc1` (`1.0.0.rc1`) | `1.0.0rc1` | `1.0.0rc1` | `WARNING` claims 1.0.0, declares 1.0.0.rc1 | `OK` matches: 1.0.0rc1 |
   | `1.0rc1` | `1.0rc1` | `1.0rc1` | `1.0rc1` | no row: the claim had no `X.Y.Z` | `OK` matches: 1.0rc1 |
   | `1.0.0.post1`, `1.0.0.dev1`, `1.0.0+local` | as written | as written | as written | `WARNING` claims 1.0.0 | `OK` matches the version |
   | `v1.0.0` | `1.0.0` (`v1.0.0` static; a hatch `path` strips the `v`) | `1.0.0` | `1.0.0` | `WARNING` declares v1.0.0; `OK` under a hatch `path` | `OK` matches: 1.0.0 |
   | ` 1.0.0 ` | `1.0.0` | build fails: `Invalid version: '.1.0.0.'` | `1.0.0` | `WARNING` declares ` 1.0.0 ` | `OK` matches: 1.0.0 |
   | `1!1.0.0` | `1!1.0.0` | `1!1.0.0` | `1!1.0.0` | no row: the claim had no `X.Y.Z` at its start | `OK` matches: 1!1.0.0 |
   | `1.0.0RC1` | `1.0.0rc1` (`1.0.0RC1`) | `1.0.0rc1` | `1.0.0rc1` | `WARNING` claims 1.0.0, declares 1.0.0RC1 | `OK` matches: 1.0.0rc1 |
   | `1.0.0-`, `not-a-version` | build fails: invalid version | build fails | build fails | `WARNING` declares the text | `INFO` the text is not a PEP 440 version, no version line |
   | triple-quoted `1.0.0` under a hatch `path` | build fails: invalid version `"` | — | — | `WARNING` declares `"` | `INFO` the version `"` … is not a PEP 440 version |
   | triple-quoted `1.0.0` under a setuptools `attr` | — | `1.0.0` | — | `OK` | unchanged |
   | `version = """1.0.0"""` in `[project]` | `1.0.0` | `1.0.0` | — | `INFO` declares none | unchanged: Beadloom's TOML reading has no multi-line string |

   Until BDL-UX #501 (`beadloom-ycv8`) the module a setuptools `attr` names was the whole
   dotted path before the attribute, looked for as `src/<module>/__init__.py` and then
   `<module>/__init__.py`. Measured on 2026-10-28 at `5d55efbc` over a `pyproject.toml`
   declaring `dynamic = ["version"]` and `version = { attr = "VERSION" }`, a root
   `__init__.py` holding `VERSION = "1.0.0"` and a claim of `1.0.0`, the row read
   `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (neither src/VERSION/__init__.py nor VERSION/__init__.py exists) — not verified.`
   With the change applied it reads `[ok] Version claim matches: 1.0.0`. Over
   `attr = "app.about.VERSION"` and an existing `app/about.py` the reason named
   `src/app/about/__init__.py` and `app/about/__init__.py`, and the row now matches. The
   population was 37 layouts with a claim of `1.0.0`. Beside each row stands what
   setuptools 84.2.1's `read_attr` returned or raised over the same files, under the
   `package_dir` its configuration and discovery computed; its PEP 517 metadata hook built the
   same version or failed. Before the change Beadloom gave setuptools' number, or none where
   setuptools fails, in 12 of the 37 layouts, and after it in 36. The one left is a
   `package-dir` outside the project, which Beadloom names and never reads. 32 rows or
   CLAUDE.md lines changed. Doctor exits 0 over every layout, before and after. Layouts that
   read alike share a row below.

   | Layout (`attr`; files) | setuptools 84.2.1 | Row before | Row after |
   |---|---|---|---|
   | `VERSION`; `__init__.py` | `1.0.0` from `__init__.py` | `INFO` neither src/VERSION/__init__.py nor VERSION/__init__.py exists | `OK` matches: 1.0.0 |
   | `VERSION`; `src/__init__.py`, with or without `package-dir = {"" = "src"}` | `1.0.0` from `src/__init__.py` | `INFO` neither src/VERSION/… | `OK` |
   | `VERSION`; `__init__/__init__.py` | `1.0.0` from `__init__/__init__.py` | `INFO` neither src/VERSION/… | `OK` |
   | `VERSION`; no module, or no module and a `src/` directory | `ModuleNotFoundError: __init__` | `INFO` neither src/VERSION/… | `INFO` neither __init__.py nor __init__/__init__.py exists (`src/` prefixed when `src/` is a directory) |
   | `VERSION`; `__init__.py` assigning no `VERSION` | `AttributeError` | `INFO` neither src/VERSION/… | `INFO` __init__.py assigns no VERSION |
   | `app.VERSION`; `app/__init__.py` or `src/app/__init__.py` | `1.0.0` | `OK` | unchanged |
   | `app.VERSION`; `app.py` or `src/app.py` | `1.0.0` from the `.py` file | `INFO` neither src/app/__init__.py nor app/__init__.py exists | `OK` |
   | `app.VERSION`; `app.py` with `2.0.0`, `app/__init__.py` with `1.0.0` | `2.0.0` from `app.py` | `OK` matches: 1.0.0 | `WARNING` claims 1.0.0, declares 2.0.0 |
   | `app.VERSION`; `app.py` assigning no `VERSION`, `app/__init__.py` with `1.0.0` | `AttributeError` | `OK` | `INFO` app.py assigns no VERSION |
   | `app.VERSION`; `app/__init__.py` beside a `src/` directory | `ModuleNotFoundError: app` | `OK` | `INFO` neither src/app.py nor src/app/__init__.py exists |
   | `app.VERSION`; `src/app/__init__.py` assigning no `VERSION`, `app/__init__.py` with `1.0.0` | `AttributeError` | `OK` | `INFO` src/app/__init__.py assigns no VERSION |
   | `app.VERSION`; no module | `ModuleNotFoundError: app` | `INFO` neither src/app/__init__.py nor app/__init__.py exists | `INFO` neither app.py nor app/__init__.py exists |
   | `app.about.VERSION`; `app/about.py` or `src/app/about.py` | `1.0.0` from `about.py` | `INFO` neither src/app/about/__init__.py nor app/about/__init__.py exists | `OK` |
   | `app.about.VERSION`; `app/about.py` with `2.0.0`, `app/about/__init__.py` with `1.0.0` | `2.0.0` from `about.py` | `OK` matches: 1.0.0 | `WARNING` claims 1.0.0, declares 2.0.0 |
   | `app.about.VERSION`; `app/__init__.py` only | `ModuleNotFoundError` | `INFO` neither src/app/about/… | `INFO` neither app/about.py nor app/about/__init__.py exists |
   | `app.VERSION`; `package-dir = {"" = "lib"}`, as an inline table or its own table | `1.0.0` from `lib/app/__init__.py` | `INFO` neither src/app/… | `OK` |
   | `app.VERSION`; `package-dir = {"app" = "lib/app"}` beside `src/app/__init__.py` with `9.9.9` | `1.0.0` from `lib/app/__init__.py` | `WARNING` claims 1.0.0, declares 9.9.9 | `OK` matches: 1.0.0 |
   | `app.VERSION`; `package-dir = {"app" = "lib/app"}`, no module | `ModuleNotFoundError: app` | `INFO` neither src/app/… | `INFO` neither lib/app.py nor lib/app/__init__.py exists |
   | `app.VERSION`; `packages = { find = { where = ["lib"] } }`, inline or as a table | `1.0.0` from `lib/app/__init__.py` | `INFO` neither src/app/… | `OK` |
   | `app.VERSION`; `packages = { find = {} }` beside `src/app/__init__.py` | `ModuleNotFoundError: app` | `OK` | `INFO` neither app.py nor app/__init__.py exists |
   | `app.VERSION`; `py-modules = ["app"]`, `app.py`, a `src/` directory | `1.0.0` from `app.py` | `INFO` neither src/app/… | `OK` |
   | `app.VERSION`; `package-dir = {"" = "../outside"}` | `1.0.0` from `../outside/app/__init__.py` | `INFO` neither src/app/… | `INFO` ../outside/app.py is outside the project |
2. **Package claims** (`agent_instructions_packages`): Extracts backtick-wrapped directory
   names (e.g., `` `infrastructure/` ``) from the CLAUDE.md lines that contain
   `Architecture` or `DDD`, or `packages` in any case, and compares them with
   `detect_source_packages(project_root)`: every subdirectory with an `__init__.py` inside a
   directory under `<project_root>/src/` that has one itself. No row when CLAUDE.md claims no
   package.
   - `OK` when the two sets are equal: `All <n> packages documented correctly.`
   - `WARNING` when a claimed package is missing or a package is not claimed:
     `Package drift: claimed but missing: <names>; undocumented: <names>`, each part only
     when it names a package.
3. **CLI command count** (`agent_instructions_cli_commands`): Reads no claim. Reports the
   number of commands of the CLI group the services layer registers through
   `beadloom.infrastructure.surface_registry` (`get_cli_group()`), so the application layer
   does not import `services.cli` (BDL-UX #159). One row whenever either instruction file
   holds text.
   - `OK` when a CLI group is registered: `CLI has <n> commands registered.`
   - `INFO` when none is registered in the process:
     `CLI surface not available in this process — command count not verified.`
4. **MCP tool count** (`agent_instructions_mcp_tools`): Extracts the distinct tool names from
   backtick-wrapped table cells in AGENTS.md (pattern: `` | `tool_name` | ``) and compares
   their number with `len(MCP_TOOL_CATALOG)` from `beadloom.infrastructure.mcp_tools`. No row
   when AGENTS.md is absent or empty.
   - `OK` when the counts are equal: `MCP tool count matches: <n> tools.`, or when AGENTS.md
     holds no such cell: `MCP server has <n> tools (no table in AGENTS.md to verify).`
   - `WARNING` when they differ:
     `MCP tool drift: AGENTS.md documents <k> tools, actual is <n>`.
5. **Stack claim** (`agent_instructions_stack`, `_check_stack_claim`): Extracts
   `**Stack:** <text>` from CLAUDE.md and checks that it names every overlay of the
   `stack:` list in `.beadloom/flow.yml` (`_declared_stack`, through `load_flow_config`).
   A declared name is named when it occurs in the claim as a whole word, compared
   case-insensitively (`_names_in`): a letter, a digit, an underscore or a hyphen on either
   side, or a dot joining it to more of a word, makes it part of another word, so `pythonic`
   does not name `python`. Until BDL-UX #473 (`beadloom-geso`) the names were compared as
   substrings of the claim. The check reads names, not grammar: `Rust, not python` names
   `python` and reads `OK`. No row when CLAUDE.md has no `**Stack:**` line.
   - `OK` when every declared name occurs in the claim:
     `Stack claim covers the declared stack: <names>.`
   - `WARNING` when one does not, naming the declared names missing and the claim:
     `Stack claim does not mention the declared stack: <names> (the claim: <claim>)`.
   - `INFO` when there is no `flow.yml`, or `load_flow_config` refuses it (a `flow.yml` that
     declares no stack among the reasons):
     ``Stack claim present; this project declares no `stack:` in .beadloom/flow.yml — not verified.``
6. **Test framework** (`agent_instructions_test_framework`, `_check_test_framework_claim`):
   Extracts `**Tests:** <text>` from CLAUDE.md and looks in it for every dependency name the
   project declares, read by `declared_dependency_names(project_root)` from the project's
   `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `Gemfile`, `build.gradle` and
   `pom.xml`, whichever exist: a dependency in any group of each, and nothing else a
   manifest holds, neither a table header nor the project's own name. A name is matched as in
   the stack sub-check, by `_names_in`. A declared name the claim holds is a test framework
   when it is on the list of test tools Beadloom knows, read by `known_test_tool(name)` from
   `beadloom.onboarding.scanner.known_test_tools`. The CLAUDE.md renderer writes its
   `**Tests:**` line from the same list, and the agent-prime SPEC enumerates it. No row when
   CLAUDE.md has no `**Tests:**` line.
   - `OK` when the claim names a declared dependency on that list, naming the declared names
     on the list it holds: `Test framework claim is declared by this project: <names>`.
   - `INFO` when the claim names declared dependencies and none of them is on the list,
     naming them, with `as test frameworks` when there are two or more:
     `Test framework claim '<claim>' names <names>, which this project declares and Beadloom does not know as a test framework — not verified.`
   - `WARNING` when it names none and every manifest present was read, naming the claim and
     what the project declares:
     `Test framework claim names nothing this project declares: <claim> (declared: <names>)`,
     or `(declared: no dependency)` when the manifests declare none.
   - `INFO` when the project has none of the seven manifests:
     `Test framework claim '<claim>'; this project has no dependency manifest Beadloom can read — not verified.`
   - `INFO` when a manifest is present that Beadloom could not read, and no manifest it read
     declares a name the claim holds, naming each manifest not read and why, joined by `; `
     (`unread_manifests(project_root)`):
     `Test framework claim '<claim>'; Beadloom could not read <file> (<reason>) — not verified.`
     The reason is `not UTF-8 text`, `cannot be opened: <error>`, `not a JSON object`, or
     `not JSON: <message> at line <n>, column <n>` for a `package.json` that does not parse,
     where the message is the one Python's `json` module gives. Its words are the
     interpreter's: a trailing comma reads `Expecting property name enclosed in double quotes`
     at column 37 on 3.10 to 3.12 and `Illegal trailing comma before end of object` at column
     36 on 3.13 and 3.14 (measured on 2026-10-26), while a comment and an empty file read
     the same on all five.

   Until BDL-UX #473 each word of the claim longer than two characters was looked for as a
   substring of the concatenated manifests (`manifest_text`), and one word was enough:
   `**Tests:** jest for this project` read `OK` over a `pyproject.toml` that declares only
   `pytest`, because `project` occurs in `[project]` (measured at `401bb164`). Measured at
   `ca25d340` over the same fixture, with `**Stack:** Rust, not python`, the two rows and the
   closing line read:

   ```
     [ok] Stack claim covers the declared stack: python.
     [warn] Test framework claim names nothing this project declares: jest for this project (declared: pytest)
   Doctor: 14 check(s): 0 error(s), 1 warning(s), 0 info; measured by beadloom 9.0.0 from <import path>
   ```

   Until BDL-UX #475 (`beadloom-8xcv`) a quoted word inside a comment of a manifest was a
   declared name. Measured on 2026-10-26 at `676f8c9f` over the monorepo fixture with a
   `pyproject.toml` whose dependency array reads `"click",  # replaces 'nose'`, with
   `**Stack:** Python` and `**Tests:** nose` in CLAUDE.md, the row read
   `[ok] Test framework claim is declared by this project: nose`, and the closing line read
   `Doctor: 14 check(s) clean; measured by beadloom 9.0.0 from <import path>`. Each manifest
   is now read with its comments removed in its own syntax, by
   `beadloom.onboarding.scanner.manifest_comments`: a `#` comment in `pyproject.toml` and
   `Cargo.toml`, a `//` or `/* */` comment in `build.gradle`, a `<!-- -->` comment in
   `pom.xml` and a `=begin` block in a `Gemfile`; npm's `"//"` comment key in `package.json`
   is no dependency. Measured on 2026-10-26 with that change applied on `676f8c9f`, over the
   same fixture, the row and the closing line read:

   ```
     [warn] Test framework claim names nothing this project declares: nose (declared: click)
   Doctor: 14 check(s): 0 error(s), 1 warning(s), 0 info; measured by beadloom 9.0.0 from <import path>
   ```

   Until BDL-UX #478 (`beadloom-atvb`) a manifest Beadloom could not read was reported as one
   that declares nothing, or as no manifest at all: a `package.json` that does not parse
   returned no name, and a manifest that was not UTF-8 counted as absent. Measured on 2026-10-26 at `83790382`
   over the monorepo fixture with a root `package.json` whose first line inside the object
   is `// the web client`, declaring `jest` under `devDependencies`, with `stack: [typescript]`
   in `flow.yml` and `**Tests:** jest` in CLAUDE.md, the row and the closing line read:

   ```
     [warn] Test framework claim names nothing this project declares: jest (declared: no dependency)
   Doctor: 14 check(s): 0 error(s), 1 warning(s), 0 info; measured by beadloom 9.0.0 from <import path>
   ```

   Measured on 2026-10-26 with the change applied on `83790382`, over the same fixture:

   ```
     [info] Test framework claim 'jest'; Beadloom could not read package.json (not JSON: Expecting property name enclosed in double quotes at line 2, column 3) — not verified.
   Doctor: 14 check(s): 0 error(s), 0 warning(s), 1 info; measured by beadloom 9.0.0 from <import path>
   ```

   A UTF-8 byte-order mark made a `package.json` fail to parse in the same way and hid the
   first table of a `pyproject.toml` or a `Cargo.toml`. Every manifest is now decoded with
   the mark dropped, so such a file declares its names.

   Until BDL-UX #480 (`beadloom-jdin`) a TOML table header written after indentation was no
   table to the reader, though TOML ignores the whitespace before a header, so a valid
   manifest read as declaring none of the table's names. Measured on 2026-10-27 at
   `9823dd97` over the monorepo fixture with a `Cargo.toml` whose dev-dependencies header is
   written `  [dev-dependencies]` above `  proptest = "1"`, with `stack: [rust]` in
   `flow.yml` and `**Tests:** proptest` in CLAUDE.md, the row and the closing line read:

   ```
     [warn] Test framework claim names nothing this project declares: proptest (declared: no dependency)
   Doctor: 14 check(s): 0 error(s), 1 warning(s), 1 info; measured by beadloom 9.0.0 from <import path>
   ```

   Measured on 2026-10-27 with the change applied on `9823dd97`, over the same fixture:

   ```
     [ok] Test framework claim is declared by this project: proptest
   Doctor: 14 check(s): 0 error(s), 0 warning(s), 1 info; measured by beadloom 9.0.0 from <import path>
   ```

   A `pyproject.toml` whose group header is written `  [project.optional-dependencies]`
   above `  test = ["pytest", "pytest-cov"]`, with `**Tests:** pytest`, moved the same way,
   from the `[warn]` row `(declared: no dependency)` and `1 warning(s), 0 info` to
   `[ok] Test framework claim is declared by this project: pytest` and
   `Doctor: 14 check(s) clean`. A header is now found after spaces and tabs, outside every
   string and every array, and an array of tables ends the table before it, so its keys are
   no dependencies (the agent-prime SPEC states the reader).

   Until BDL-UX #484 (`beadloom-fn16`) a module line inside an `exclude (` or a `replace (`
   block of `go.mod` was a declared name, as the lines of a `require (` block are. Measured on
   2026-10-27 at `e8afb6bf` over the monorepo fixture with a root `go.mod` that requires
   `example.com/real`, excludes `example.com/excluded` in an `exclude (` block and replaces
   `example.com/old` in a `replace (` block, with `stack: [typescript]` in `flow.yml` and
   `**Tests:** excluded` in CLAUDE.md, the row and the closing line read:

   ```
     [ok] Test framework claim is declared by this project: excluded
   Doctor: 14 check(s) clean; measured by beadloom 9.0.0 from <import path>
   ```

   Measured on 2026-10-27 with the change applied on `e8afb6bf`, over the same fixture:

   ```
     [warn] Test framework claim names nothing this project declares: excluded (declared: real)
   Doctor: 14 check(s): 0 error(s), 1 warning(s), 0 info; measured by beadloom 9.0.0 from <import path>
   ```

   A `**Tests:** old` claim moved the same way, from `[ok]` to the `[warn]` row
   `old (declared: real)`, and `**Tests:** real` reads `[ok]` before and after. Every other
   row of the run is byte-identical. Only a `require` directive declares a module: an
   excluded module is one the project refuses, and a replaced one is a redirection of a
   module a `require` declares or does not (the agent-prime SPEC states the reader).

   The project-info renderer and this check have used the same declared names
   since BDL-UX #476 (`beadloom-cjwe`). Until then the renderer wrote `- **Tests:** pytest`
   whenever `pytest` occurred in the manifests' text. Measured on 2026-10-27 at `91843ae1`
   over the monorepo fixture with a root `go.mod` that requires `example.com/real` and
   excludes `example.com/pytest-shim` in an `exclude (` block, with `stack: [typescript]` in
   `flow.yml`, doctor over the refreshed CLAUDE.md read:

   ```
     [warn] Test framework claim names nothing this project declares: pytest (declared: real)
   Doctor: 15 check(s): 0 error(s), 1 warning(s), 0 info; measured by beadloom 9.0.0 from <import path>
   ```

   With the change applied on `91843ae1` the refresh writes no `**Tests:**` line over that
   `go.mod`, the sub-check returns no row, and the run closes on
   `Doctor: 14 check(s) clean; measured by beadloom 9.0.0 from <import path>`. A
   `pyproject.toml` whose only `pytest` is in a comment moved the same way, from the row
   `(declared: click)` to no row. Over a `pyproject.toml` declaring `pytest>=8` the refresh
   writes the same line before and after, and the row reads
   `[ok] Test framework claim is declared by this project: pytest` before and after.

   Until BDL-UX #506 (`beadloom-7dsh`) any declared dependency was a test framework to this
   sub-check, while the renderer knew one, `pytest`. Measured on 2026-10-28 at `2f5ee3cd`
   over the monorepo fixture with a root `pyproject.toml` declaring `click` and, in an
   optional group, `pytest`, with `stack: [python]` in `flow.yml` and `**Tests:** click` in
   CLAUDE.md, the row and the closing line read:

   ```
     [ok] Test framework claim is declared by this project: click
   Doctor: 14 check(s) clean; measured by beadloom 9.0.0 from <import path>
   ```

   Measured on 2026-10-28 with the change applied on `2f5ee3cd`, over the same fixture:

   ```
     [info] Test framework claim 'click' names click, which this project declares and Beadloom does not know as a test framework — not verified.
   Doctor: 14 check(s): 0 error(s), 0 warning(s), 1 info; measured by beadloom 9.0.0 from <import path>
   ```

   The same claim moved the same way over each of the other six manifests, each declaring a
   known test tool and a dependency that is none: `express` beside `jest` in `package.json`,
   `serde` beside `rstest` in `Cargo.toml`, `cobra` beside `testify` in `go.mod`, `rails`
   beside `rspec` in a `Gemfile`, and `guava` beside `junit-jupiter` in `build.gradle` and in
   `pom.xml`. Over the seven, a claim naming the known tool read `[ok]`, a claim naming a
   tool the manifest does not declare read the `[warn]` row, and a CLAUDE.md with no
   `**Tests:**` line gave no row, each before and after. A claim naming a known tool beside
   another declared name, `pytest + click` over `click` and `pytest`, read
   `[ok] Test framework claim is declared by this project: click, pytest` and reads the same
   row naming `pytest` alone. Over this repository the row reads
   `[ok] Test framework claim is declared by this project: pytest, pytest-cov` before and
   after.

No sub-check returns `ERROR` or `NOT_RUN`. An `INFO` row says `not verified`: a fact the
project does not declare is not read as drift. Neither `INFO` nor `WARNING` changes the exit
code.

Measured at `ca25d340` with `beadloom doctor` over the monorepo fixture with the two
instruction files added, a `pyproject.toml` declaring version `1.2.3` and a dependency on
`pytest`, and `stack: [python]` in `flow.yml`. CLAUDE.md claims version `9.9.9`, the stack
`Rust`, the test framework `jest` and the package `nosuch/`, and AGENTS.md lists two tools in
a table. The agent-instructions rows and the closing line read:

```
  [warn] Version drift: CLAUDE.md claims 9.9.9, this project declares 1.2.3
  [warn] Package drift: claimed but missing: nosuch
  [ok] CLI has 45 commands registered.
  [warn] MCP tool drift: AGENTS.md documents 2 tools, actual is 18
  [warn] Stack claim does not mention the declared stack: python (the claim: Rust)
  [warn] Test framework claim names nothing this project declares: jest (declared: pytest)
Doctor: 17 check(s): 0 error(s), 5 warning(s), 0 info; measured by beadloom 9.0.0 from <import path>
```

Over the same fixture with no root manifest, no `flow.yml` and no AGENTS.md, and a CLAUDE.md
claiming version `1.2.3`, the stack `Python` and the test framework `pytest`, the same run
reads `CLAUDE.md claims version 1.2.3; this project declares none …`,
`Stack claim present; …` and `Test framework claim 'pytest'; …` as `[info]`, the CLI row as
`[ok]`, and closes on
`15 check(s): 0 error(s), 0 warning(s), 3 info; measured by beadloom 9.0.0 from <import path>`.
At `401bb164`, before BDL-UX #473, the two `WARNING` rows above ended at `python` and at
`jest`; every other row of both runs reads the same at `ca25d340`.

### Agent Instructions Freshness Helpers

Helper functions supporting `_check_agent_instructions`:

| Function | Visibility | Purpose |
|----------|------------|---------|
| `_extract_version_claim(text)` | private | The claim after `**Current version:**`, read whole: the token beginning with a digit or a `v` and a digit, trailing `.`, `,`, `;`, `:` or `)` left out (BDL-UX #503) |
| `_claim_matches(claim, version)` | private | Whether the claim names the declared version: the same text, or a spelling of a declared PEP 440 normal form (BDL-UX #503) |
| `_check_version_claim(claude_text, project_root)` | private | The version sub-check (BDL-UX #479) |
| `_unknown_version_source(project_root)` | private | Why the version is unknown, as the version row says it: a file not read, a `dynamic` version not followed (BDL-UX #495), a version a `Cargo.toml` inherits from a workspace Beadloom did not follow (BDL-UX #496), or a project that declares none |
| `_not_read(unread)` | private | Each file not read and why, `<file> (<reason>)` joined by `; `: the wording of the version and test-framework rows that name a file not read |
| `_extract_package_claims(text)` | private | Extract backtick-wrapped package names from the lines containing `Architecture`, `DDD` or `packages` |
| `_get_actual_cli_commands()` | private | The command names of the CLI group registered through `surface_registry.get_cli_group()`, or `None` when none is registered |
| `_get_actual_mcp_tool_count()` | private | `len(MCP_TOOL_CATALOG)` from `beadloom.infrastructure.mcp_tools` |
| `_check_stack_claim(claude_text, project_root)` | private | The stack sub-check |
| `_check_test_framework_claim(claude_text, project_root)` | private | The test-framework sub-check |
| `_not_a_known_test_tool(claim, named)` | private | The `INFO` row for a claim naming declared dependencies none of which is a known test tool (BDL-UX #506) |
| `_declared_stack(project_root)` | private | The `stack:` of `.beadloom/flow.yml`, or `()` when the file is absent or `load_flow_config` refuses it |
| `_names_in(claim, names)` | private | The declared names that occur in the claim as whole words, case-insensitively, sorted: the one matching rule of the stack and test-framework sub-checks (BDL-UX #473) |
| `get_actual_version()` | **public** | Read `beadloom.__version__` (in-tree), fallback to `importlib.metadata`. The check does not call it |

Three of the four project facts come from `beadloom.onboarding.scanner.project_facts`:
`detect_project_version(project_root)`, `detect_source_packages(project_root)` and
`declared_dependency_names(project_root)`, each `None` or empty when the project declares
nothing Beadloom can read; a comment in a manifest declares no name, since each manifest is
read with its comments removed (BDL-UX #475), and a TOML table header written after
indentation is a table (BDL-UX #480). `unread_manifests(project_root)` names each
manifest present that Beadloom could not read, so the test-framework sub-check tells it apart
from a manifest that declares nothing (BDL-UX #478). `unread_version_manifests(project_root)`
names each file present that the version reader could not read, so the version sub-check
tells it apart from a project that declares no version (BDL-UX #479).
`unfollowed_dynamic_version(project_root)` names a `dynamic` version `pyproject.toml`
declares and the version reader did not follow, as `UnfollowedVersion(manifest, reason)`
(BDL-UX #495). `unfollowed_workspace_version(project_root)` names a version a `Cargo.toml`
inherits from its workspace and the version reader did not follow, as
`InheritedVersion(manifest, reason)` (BDL-UX #496). `version_normal_form(text)` gives the PEP
440 normal form a claim is compared by, the one the version reader returns for a
`pyproject.toml` version (BDL-UX #503).

A Gemfile heredoc body and POM CDATA are data and declare no dependency (BDL-UX #531,
`beadloom-7kn9`). Doctor therefore cannot confirm a test-framework claim they alone support.
It reads the same `declared_dependency_names` result as the CLAUDE.md renderer; the dated
before/after table over both measured fixtures is in the agent-prime SPEC. A real declaration
beside the literal text still confirms its own claim.

This includes quoted Gemfile delimiters such as `<<~"RUBY-1"` (BDL-UX #536,
`beadloom-dni5`). On 2026-12-15 the refresh at `a2f7a5ec` included rspec from the
body and doctor confirmed it. The same fixture now yields no Tests line and no
test-framework row. The agent-prime SPEC records the quoted-label population.

Two more Gemfiles produced the same false confirmation at `d48fbe3f` (BDL-UX #537,
`beadloom-ba9w.32`). A form feed preceded the label in the middle of a body line
in one. The other opened the heredoc in string interpolation. On 2026-12-15
refresh and doctor both ignored the literal rspec declaration after the repair.

The fourth, the stack, comes from
`beadloom.onboarding.flow_config`.
`_get_actual_packages(project_root)`, which scanned `src/beadloom/` inside whatever project it
was given, was removed by BDL-UX #183 and replaced by `detect_source_packages`.

`get_actual_version()` is the public resolution of Beadloom's own version. Tests depend on
this name (not a private symbol), so version resolution is assertable through a stable public
API. The in-tree `beadloom.__version__` is the source of truth. Installed package metadata
(`importlib.metadata`) is deliberately *not* consulted first, because editable installs
frequently carry stale metadata (BDL-UX #92). Since BDL-UX #183 the version sub-check does
not call it: it is right about Beadloom's version and about no other project's.

Regex patterns used for extraction:

| Pattern | Regex | Source |
|---------|-------|--------|
| `_VERSION_RE` | `\*\*Current version:\*\*\s*(\d+\.\d+\.\d+)` | CLAUDE.md |
| `_PACKAGE_RE` | `` `(\w+)/` `` | CLAUDE.md (Architecture/DDD/packages lines) |
| `_MCP_TOOL_RE` | `\|\s*`(\w+)`\s*\|` | AGENTS.md |
| `_STACK_RE` | `\*\*Stack:\*\*\s*(.+)` | CLAUDE.md |
| `_TESTS_RE` | `\*\*Tests:\*\*\s*(.+)` | CLAUDE.md |
| `_NAME_BEFORE`, `_NAME_AFTER` | `(?<![\w.-])`, `(?![\w-])(?!\.\w)` | around each declared name looked for in a claim; `_WORD_RE`, which split the claim into words, was removed by BDL-UX #473 |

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

- `run_checks` calls the connection checks (1 to 10) on every run, in the order the Execution
  Order section lists, and has no parameter that skips one of them. A check that raises ends
  the run: the exception leaves `run_checks`, no later check is called, and the rows of the
  checks before it are not returned. Measured at `c311f6ca` on 2026-10-27, `run_checks` over
  an index another connection held under `BEGIN EXCLUSIVE` (the `tests/support/locked_index`
  shape, each `_check_*` function wrapped to record its call) raised
  `OperationalError: database is locked`, and the only check called was
  `_check_empty_summaries`.
- `_check_git_root` and `_check_agent_instructions` run only when `project_root` is provided to `run_checks`.
- Each check returns its own result list, and `run_checks` returns the lists joined in call
  order. An exception a check does not catch stops the checks after it, as the first invariant
  states. Four checks catch `sqlite3.OperationalError` and answer it with a `NOT_RUN` row
  instead, and the invariant on `_check_symbol_drift` below names them.
- When one of checks 1 to 11 runs to its end and finds nothing, it returns exactly one `Check`
  with `Severity.OK`. `_check_agent_instructions` returns one row for each of its sub-checks
  that applies, up to six, each under the sub-check's own name. A run in which no sub-check
  finds drift or leaves its claim unverified returns one `OK` row per sub-check, and a run
  over a project with neither instruction file returns no row at all. Measured at `c311f6ca`
  on 2026-10-27 over the monorepo fixture (`tests.support.shipped_monorepo`) with a
  `pyproject.toml` declaring version `1.2.3` and `pytest`, a `CLAUDE.md` claiming both and
  the Python stack, an `AGENTS.md` without a tool table and a `flow.yml` declaring `python`,
  it returned five `OK` rows, `agent_instructions_version`, `agent_instructions_cli_commands`,
  `agent_instructions_mcp_tools`, `agent_instructions_stack` and
  `agent_instructions_test_framework`, and `beadloom doctor` closed on `16 check(s) clean`.
- When one of checks 1 to 6 and 9 to 11 finds N things to report, it returns exactly N `Check`
  objects, one per node, document, pair, `docs:` entry or file it names (`_check_git_root`:
  one for the project root it refuses). Three checks return rows beside their findings.
  `_check_stale_sync` adds one `INFO` row after its warnings, naming `beadloom sync-check` as
  the command that computes the current verdict: over an index recording two stale pairs it
  returned three rows. `_check_index_separator` returns one row per table holding a backslash
  path, and beside a table it could not read the `OK` and `NOT_RUN` rows described below.
  `_check_agent_instructions` returns a row for every sub-check that applies, whatever the
  others found: over the fixture above with `CLAUDE.md` claiming version `9.9.9` it returned
  one `WARNING` row, `Version drift: CLAUDE.md claims 9.9.9, this project declares 1.2.3`, and
  four `OK` rows. Both measured at `c311f6ca` on 2026-10-27.
- `run_checks` never modifies the database. Every statement it issues is a `SELECT`, except
  the `PRAGMA database_list` from which `_check_source_coverage` takes the index's file, and
  the `check_source_coverage` call it makes is read-only as well.
- `_check_agent_instructions` never modifies any files. It reads `.claude/CLAUDE.md`,
  `.beadloom/AGENTS.md`, the project's dependency manifests, `.beadloom/flow.yml`, the
  directories under `src/` and, for a `pyproject.toml` whose version is `dynamic`, the file
  that `[tool.hatch.version]`'s `path` names or the module file setuptools reads for the
  `attr` of `[tool.setuptools.dynamic]` (BDL-UX #501), inside the project root. Measured at `c311f6ca`
  on 2026-10-27, `path = "about/version.py"`, a file outside `src/`, gave the version row
  `Version claim matches: 4.5.6`. Until BDL-UX #183 it read only the two instruction files.
- `_check_symbol_drift`, `_check_stale_sync`, `_check_index_separator` and `_check_source_coverage` read a table the index does not hold as the empty index, and every other `sqlite3.OperationalError`, a locked index or a missing column among them, as a `NOT_RUN` row naming the error (`beadloom-mgux`, `beadloom-vvxy`). None of them answers an unread index with `OK`. A check that read part of what it judges states that part in a row of its own beside the `NOT_RUN` row, so its rows make it partly run: the separator check names the tables it read clean (`beadloom-2w8u`). The other three answer `NOT_RUN` only from a read made before they judge anything, so that row is the whole of their outcome: `_check_stale_sync` issues one query, `_check_symbol_drift`'s row comes from its `sync_state` query, and `_check_source_coverage` reads every table it needs before it judges any node. Six checks guard no read beyond the missing table: `_check_empty_summaries`, `_check_unlinked_docs`, `_check_nodes_without_docs`, `_check_docs_inside_docs_dir`, `_check_isolated_nodes` and `_check_file_owner`. The two that read `declared_docs` or `refused_docs` answer an index without those tables as holding none (BDL-UX #449). `run_checks` over a locked index raises out of the first of them, and over an index whose `code_symbols` lacks its `annotations` column out of `_check_file_owner`. `beadloom doctor` exits 1 over both and prints no row: over the index without the column its traceback ends in `_check_file_owner`, and over the locked index it ends earlier, in `open_db`'s `PRAGMA journal_mode=WAL`, before `run_checks` is called (both measured at `c311f6ca` on 2026-10-27, the lock held under `BEGIN EXCLUSIVE` over a rollback journal). The read of `code_symbols` that `_check_symbol_drift` makes for each pair, after its guarded `sync_state` query, is guarded by no handler either.
- `_check_source_coverage` reads an index held in no file as a `NOT_RUN` row, since no project root holds the sources it judges.
- `_check_agent_instructions` returns an empty list (not an OK check) when neither instruction file exists.

## Constraints

- `run_checks` reads the index `beadloom reindex` writes, and `beadloom doctor` refuses to run
  without one. Over a directory with no `.beadloom/beadloom.db` it prints
  ``Error: database not found. Run `beadloom reindex` first.`` to stderr and exits 1 before
  any check runs. An index whose tables hold no row reads as an index with nothing wrong:
  over the schema `create_schema` writes, with no row in it, every row reads `OK` and
  `beadloom doctor` closes on `11 check(s) clean`, exit 0. A database file without the
  tables raises out of the first check, `no such table: nodes`, exit 1. All three measured
  at `c311f6ca` on 2026-10-27.
- No auto-fix capability. `run_checks` writes nothing, but `beadloom doctor` opens the index
  through `open_db`, which sets `PRAGMA journal_mode=WAL`, so it rewrites an index kept in
  another journal mode. Measured at `c311f6ca` on 2026-10-27 over the schema `create_schema`
  writes, kept with a rollback journal, `beadloom doctor` closed on `11 check(s) clean`, the
  file's sha256 moved from `d896e63d` to `82345c8c` and its journal mode from `delete` to
  `wal`. An index `beadloom reindex` wrote is in WAL mode already, since the reindex opens it
  through `open_db` too, and over the reindexed monorepo fixture of the Invariants section
  the file's sha256 was the same before and after `beadloom doctor`.
- No check prioritization or filtering. The caller receives all results and must decide how to present or act on them.
- `ERROR` is emitted by two built-in checks: `_check_git_root`, for a project root below the git root (BDL-083 S2e), and `_check_docs_inside_docs_dir`, for a `docs:` entry outside the docs directory (BDL-UX #449).
- `_check_symbol_drift` depends on `doc_sync.engine._compute_symbols_hash` being available; it imports the function at call time.
- `_check_source_coverage` depends on `doc_sync.engine.check_source_coverage` and derives `project_root` from the database path via `PRAGMA database_list`; it does not read the `project_root` handed to `run_checks`.
- `_check_agent_instructions` depends on `beadloom.onboarding.scanner.project_facts` and
  `beadloom.onboarding.flow_config` for the four project claims, on
  `beadloom.onboarding.scanner.known_test_tools` for the test tools Beadloom knows, on
  `beadloom.infrastructure.mcp_tools.MCP_TOOL_CATALOG` for the MCP tool count, and on a CLI
  group registered through `beadloom.infrastructure.surface_registry` for the command count.
  Without a registered group its CLI row is `INFO`. It depended on `beadloom.__version__`
  until BDL-UX #183, and on `beadloom.services.cli.main` until BDL-UX #159.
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
  `OK` row, and `_check_agent_instructions` one row per sub-check that has something to
  judge, `OK` when the claim matches what it is compared with, up to six, or none when
  neither file exists: eleven rows over a project without instruction files, up to
  seventeen with both files, measured at `266f552e`.
- **Empty summaries**: Insert nodes with `NULL` and `""` summaries; verify `WARNING` checks are returned with correct `ref_id` in the description.
- **Unlinked docs**: Insert docs with `ref_id IS NULL`; verify `WARNING` checks with correct `path`.
- **Nodes without docs**: Insert nodes with no corresponding `docs` rows; verify `WARNING` checks.
- **A docs: entry outside the docs directory**: A node declaring `../NOTES.md` and `README.md` reads one `ERROR` row carrying the reindex's sentence, and its `nodes_without_docs` row names both entries instead of `no doc linked`; an index without `refused_docs` reads `OK` (`tests/integration/application/doctor/test_doctor_refuses_a_docs_entry_outside_the_docs_directory.py`, BDL-UX #449).
- **Isolated nodes**: Insert nodes with no edges; verify `INFO` checks.
- **Symbol drift**: Modify code symbols after establishing a baseline `symbols_hash`; verify `WARNING` checks are returned for drifted nodes.
- **Symbol drift graceful degradation**: Verify that an index whose `sync_state` lacks the `symbols_hash` column returns one `NOT_RUN` row naming the error and that the closing line names the check not run (`tests/integration/application/doctor/test_a_locked_index_is_a_check_not_run.py`, `beadloom-mgux`). Measured at `b0b21c6e` on 2026-10-26 over the monorepo fixture with a CLAUDE.md and an AGENTS.md, reindexed and then altered by `ALTER TABLE sync_state DROP COLUMN symbols_hash`, `beadloom doctor` reads `[not run] Symbol drift check not run: the index could not be read (no such column: symbols_hash).` and closes on `Doctor: 15 check(s) clean; 1 check(s) not run (symbol_drift)`, exit 0. Until `beadloom-mgux` it read `OK` with the skip message `symbols_hash column not present — skipping drift check.`
- **Recorded stale or missing pairs**: Insert `sync_state` rows with `status = 'stale'` or `'missing'`; verify one `WARNING` per pair saying `recorded`, then the `INFO` line naming `beadloom sync-check`.
- **Source coverage gaps**: Create nodes with source directories containing untracked files; verify `WARNING` checks.
- **Source coverage not run**: Verify that an index held in no file, which names no project root, and a database error other than a missing table each return one `NOT_RUN` row (`beadloom-vvxy`).
- **Agent instructions version drift**: Create a `pyproject.toml` declaring one version and a
  CLAUDE.md claiming another; verify `WARNING` for `agent_instructions_version`. The same
  claim in a project that declares no version reads `INFO` (`tests/test_adopter_projects.py`).
- **Agent instructions package drift**: Create a CLAUDE.md listing a package the project's
  `src/` does not hold; verify `WARNING` for `agent_instructions_packages`.
- **Agent instructions MCP tool drift**: Create an AGENTS.md with a tool table row count that does not match `MCP_TOOL_CATALOG`; verify `WARNING` for `agent_instructions_mcp_tools`.
- **Agent instructions stack and test framework**: With `stack: [typescript]` in `flow.yml`,
  a CLAUDE.md stack claim naming TypeScript and a test framework the manifest declares read
  `OK`, and a claim contradicting both reads `WARNING` for `agent_instructions_stack` and
  `agent_instructions_test_framework` (`tests/test_adopter_projects.py`).
- **A claim is matched by the name the project declares**: `jest for this project` over a
  `pyproject.toml` declaring only `pytest` reads `WARNING` naming both; `pythonic` does not
  name `python`; `Rust, not python` names `python`; the rows of a claim naming `Python` and
  `pytest` are unchanged
  (`tests/integration/application/doctor/test_a_claim_is_matched_by_the_name_the_project_declares.py`,
  `tests/acceptance/application/doctor/a_project_claim_is_matched_by_the_name_it_declares.feature`,
  BDL-UX #473).
- **A test framework claim is verified by a known test tool**: over each of the seven
  manifests, a claim naming a declared known test tool reads `OK`, a claim naming a declared
  dependency that is no known test tool reads `INFO`, a claim naming an undeclared tool
  reads `WARNING`, and no claim gives no row; `**Tests:** click` over a `pyproject.toml`
  declaring only `click` reads `INFO`; the `OK` row names the known tools only
  (`tests/integration/application/doctor/test_a_test_framework_claim_is_verified_by_a_known_test_tool.py`,
  `tests/acceptance/application/doctor/a_test_framework_claim_is_verified_by_a_known_test_tool.feature`,
  BDL-UX #506).
- **A manifest doctor cannot read leaves a claim not verified**: a `package.json` holding a
  `//` comment reads `INFO` naming the file and the `json` message; beside a
  `pyproject.toml` declaring `pytest`, a `pytest` claim still reads `OK` and a `jest` claim
  `INFO`; every manifest not read is named; no manifest and a manifest that declares nothing
  keep their rows; a `package.json` led by a byte-order mark declares its names
  (`tests/integration/application/doctor/test_a_manifest_doctor_cannot_read_leaves_a_claim_not_verified.py`,
  `tests/acceptance/application/doctor/a_manifest_beadloom_cannot_read_is_not_verified.feature`,
  BDL-UX #478).
- **A version manifest doctor cannot read leaves the claim not verified**: a `package.json`
  holding a `//` comment and declaring `1.0.0` reads `INFO` naming the file and the `json`
  message; every file not read is named; a `version` that is not a string is named; beside
  it a `Cargo.toml` declaring another version is no drift; a manifest that parses and
  declares no version keeps the row saying the project declares none
  (`tests/integration/application/doctor/test_a_version_manifest_doctor_cannot_read_leaves_the_claim_not_verified.py`,
  `tests/unit/onboarding/scanner/test_a_version_manifest_beadloom_cannot_read_is_named.py`,
  `tests/acceptance/application/doctor/a_version_manifest_beadloom_cannot_read_is_not_verified.feature`,
  BDL-UX #479).
- **A dynamic version doctor does not follow leaves the claim not verified**: a hatch
  `path` naming a missing file, a module holding `__version__ = 1` or no `__version__` and a
  `dynamic` version with no pointer Beadloom reads each read `INFO` naming the declaration
  and the reason; beside a `package.json` declaring another version the row is no drift; a
  string-literal `__version__`, annotated or not, keeps `OK` and `WARNING`; a module that is
  not UTF-8 keeps the row that names it not read; a `pyproject.toml` declaring no dynamic
  version keeps the row saying the project declares none
  (`tests/integration/application/doctor/test_a_dynamic_version_doctor_does_not_follow_leaves_the_claim_not_verified.py`,
  `tests/unit/onboarding/scanner/test_a_dynamic_version_beadloom_does_not_follow_is_named.py`,
  `tests/acceptance/application/doctor/a_dynamic_version_beadloom_does_not_follow_is_not_verified.feature`,
  BDL-UX #495).
- **A setuptools attr version is compared through the attribute it names**: under
  `attr = "app.VERSION"` a module holding `__version__ = "9.9.9"` and `VERSION = "1.0.0"`, in
  either order, reads `OK` for a claim of `1.0.0` and `WARNING` for `9.9.9`; a module that
  does not assign `VERSION` reads `INFO` naming it; a hatch `path` compares the first name
  in file order (BDL-UX #500)
  (`tests/integration/application/doctor/test_a_setuptools_attr_doctor_compares_the_attribute_it_names.py`,
  `tests/unit/onboarding/scanner/test_a_setuptools_attr_reads_the_attribute_it_names.py`,
  `tests/acceptance/application/doctor/a_setuptools_attr_version_is_read_for_the_attribute_it_names.feature`,
  BDL-UX #497).
- **A hatch path version is compared through hatch's default pattern**: a module holding
  `VERSION = "1.0.0"` and then `__version__ = "9.9.9"` reads `OK` for a claim of `1.0.0` and
  `WARNING` for `9.9.9`; `__version__ = "v1.0.0"` reads `OK` for `1.0.0`; an annotated or
  indented `__version__` reads `INFO` naming the pattern; a table with its own `pattern`
  reads `INFO` naming it
  (`tests/integration/application/doctor/test_a_hatch_path_doctor_compares_the_version_hatch_builds.py`,
  `tests/unit/onboarding/scanner/test_a_hatch_path_is_read_by_hatchs_default_pattern.py`,
  `tests/acceptance/application/doctor/a_hatch_path_version_is_read_by_hatchs_default_pattern.feature`,
  BDL-UX #500).
- **A hatch source Beadloom does not execute is named, never compared**: under
  `source = "code"` a module holding `__version__ = "1.0.0"` and then `__version__ = "2.0.0"`
  reads `INFO` naming the code source for a claim of `1.0.0`; `source = "vcs"` with a `path`
  and an empty `source` read `INFO` naming them; hatch's `regex` source, named or absent,
  keeps comparing the version its default pattern reads
  (`tests/integration/application/doctor/test_a_hatch_code_source_doctor_leaves_the_claim_not_verified.py`,
  `tests/unit/onboarding/scanner/test_a_hatch_source_beadloom_does_not_execute_is_named.py`,
  `tests/acceptance/application/doctor/a_hatch_code_source_is_named_not_read.feature`,
  BDL-UX #502).
- **A Cargo version inherited from the workspace is followed, or named as not followed**:
  `[workspace.package]` declaring the claimed version in the same file reads `OK` and another
  version `WARNING`. The project-info renderer includes the resolved version. No
  `[workspace.package]` table, a workspace root above the project root, a table declaring no
  version and a version that is not a string each read `INFO` naming the inheritance, with no
  version line; a `[package]` version that is a number keeps `version is not a string`
  (`tests/integration/application/doctor/test_a_workspace_inherited_cargo_version_doctor_follows.py`,
  `tests/unit/onboarding/scanner/test_a_workspace_inherited_cargo_version_is_followed.py`,
  `tests/acceptance/application/doctor/a_cargo_version_inherited_from_the_workspace_is_followed.feature`,
  BDL-UX #496).
- **A version is compared in its PEP 440 normal form**: under a static version, a hatch
  `path`, a setuptools `attr` and `[tool.poetry]`, each pre-release, post, dev, local, epoch,
  `v` and upper-case spelling reads the normal form; `1.0.0-`, `not-a-version` and the `"` a
  triple-quoted hatch literal gives read `INFO` naming the text, with no version line; a claim
  in any spelling of a declared normal form reads `OK`, and a `package.json` pre-release is
  matched as written (`tests/integration/application/doctor/test_a_version_claim_doctor_compares_in_pep_440_normal_form.py`,
  `tests/unit/onboarding/scanner/test_a_version_is_read_in_its_pep_440_normal_form.py`,
  `tests/acceptance/application/doctor/a_version_is_compared_in_its_pep_440_normal_form.feature`,
  BDL-UX #503).
- **A setuptools attr module is looked for where setuptools looks for it**: a bare
  `attr = "VERSION"` over a root `__init__.py` and `attr = "app.about.VERSION"` over
  `app/about.py` read `OK`; `app.py` is compared before `app/__init__.py`; `package-dir`, a
  `packages.find` `where` and a `src/` directory decide the module's path; an absent module
  reads `INFO` naming the two files setuptools tries
  (`tests/integration/application/doctor/test_a_setuptools_attr_doctor_reads_the_module_setuptools_reads.py`,
  `tests/unit/onboarding/scanner/test_a_setuptools_attr_module_is_found_where_setuptools_looks.py`,
  `tests/unit/onboarding/scanner/test_the_setuptools_attr_lookup_follows_setuptools.py`,
  `tests/acceptance/application/doctor/a_setuptools_attr_module_is_looked_for_where_setuptools_looks.feature`,
  BDL-UX #501).
- **An indented table header declares its names**: a `Cargo.toml` whose `[dev-dependencies]`
  header is indented and a `pyproject.toml` whose `[project.optional-dependencies]` header is
  indented each read `OK` for the claim they declare, and an indented `[project]` table
  reaches the project-info line with its dependencies and version
  (`tests/acceptance/onboarding/agent-prime/an_indented_table_header_in_a_manifest_is_read.feature`,
  `tests/unit/onboarding/scanner/test_an_indented_table_header_is_read.py`, BDL-UX #480).
- **A tool line names what the project declares.** The project-info renderer
  omits the `**Tests:**` line for a `go.mod` excluding `example.com/pytest-shim`
  and for a `pyproject.toml` naming `pytest` only in a comment.
  Doctor returns no test-framework row in either case, while a
  `pyproject.toml` declaring `pytest` keeps its line and its `OK` row
  (`tests/acceptance/onboarding/agent-prime/a_tool_line_names_only_what_the_manifest_declares.feature`,
  `tests/unit/onboarding/scanner/test_a_tool_line_names_what_the_project_declares.py`,
  BDL-UX #476).
- **Agent instructions missing files**: Verify that when neither CLAUDE.md nor AGENTS.md exists, `_check_agent_instructions` returns an empty list.
- **Mixed results**: Combine multiple issues and verify the full result list contains the expected number and types of checks.
- **Not run and partly run**: A check whose every row is `NOT_RUN` is named by `checks_not_run` and left out of the count; a check with a finding beside a `NOT_RUN` row is named by `checks_partly_run`, counted among the checks that ran, and the closing line ends `; K check(s) not run (…); J check(s) partly run (…)` (`tests/integration/application/doctor/test_a_check_partly_run_is_counted_among_the_checks_that_ran.py`, BDL-UX #387).
- **A check states what it read**: Beside a table it could not read, the separator check names the tables it read clean in an `OK` row and is partly run; a check that read no table has `NOT_RUN` rows only and stays not run; a table the schema does not hold is not named (`tests/integration/application/doctor/test_the_separator_check_states_the_tables_it_read.py`, BDL-UX #393).
- **Empty database**: Verify behavior on a schema with no rows (all checks should return OK since there are no entities to flag).
