# Doc Sync Engine

Mechanism for tracking synchronization between documentation and code.

## Specification

### How It Works

Doc Sync Engine compares document and code hashes to detect desynchronization through a multi-phase pipeline:

1. **build_sync_state** -- finds doc-code pairs that share the same ref_id. A node's code files are the files whose symbols carry its annotation together with the files its declared `source` OWNS that no annotation claims -- read from `file_index`, so a module with no top-level `def`/`class` (a pure re-export facade) is paired rather than reported as absent code (BDL-061.50). A node with no annotation of its own keeps every file it owns, except a file an annotation claims for another node (`infrastructure.file_owner`, BDL-083 S4, BDL-UX #342): one owner per file, so a module annotated to a node whose source does not hold it pairs with that node's document alone, and `check_source_coverage` does not count it as an untracked file of the directory's node. Until `beadloom-oo4m` (BDL-076 K2) the annotated files REPLACED the owned ones, so one `// beadloom:component=` line in one `.vue` file cut the pairs of the site theme from seventeen to one; measured by K2, the site's pairs went from 45 to 64 and the Python pairs from 523 to 526
2. **check_sync** -- compares current file hashes and symbol signatures against stored baselines, then runs source coverage and doc coverage checks

The sync check pipeline operates in four phases:

- **Phase 1: Hash and symbol drift detection.** For each sync_state entry, compares on-disk file hashes against stored hashes. Symbols are compared at two granularities: the stored `symbols_hash` is the whole NODE's surface and says the document's subject moved; the stored `file_symbols_hash` is this pair's OWN code file and says whether it moved here. Only the second makes a pair `stale/symbols_changed` — a pair whose sibling moved is `unverified/sibling_symbols_changed` and names the file that did, because nothing about its own file changed to revise the document against (BDL-UX #182). A row that recorded no file-level fact keeps the node-level answer, so a node already in drift when the column was added reports exactly what it reported before, until its next attestation. Since BDL-UX #346 the baseline also records the file's surface as a list (`file_symbols`), so a file that declares no symbol of the node records `[]` and reads `sibling_symbols_changed` rather than `stale` when another file moves, and a `symbols_changed` row names the symbols that moved in `details` (`added under`); the plain line adds that a document edit does not clear the reason and names the `sync-update` that does. A pair whose doc or code file is GONE is `missing`, not `ok`; a pair whose only baseline was fabricated by a rebuild is corroborated against git, or reported `unverified`. A doc edit the run observes is recorded before the pair is judged, so two runs over one tree give one answer (BDL-UX #361). The check never moves the code baseline: a code edit made after the reindex that read the doc edit reads `stale` on every run (S4R on BDL-UX #361). A pair whose doc differs from the hash the index recorded while its code is the code the baseline holds reads `doc_changed`, after every other comparison read `ok`, and names the reindex that records the doc; an edit the index has not recorded, observed beside code that moved, is not recorded by the check, so that pair reads `stale (hash_changed)` on every run until the reindex that reads the doc takes the code beside it as the baseline (BDL-UX #392).
- **Phase 2: Source coverage checks** (`check_source_coverage`). For each graph node with a directory-based `source` (ending in `/`), verifies that the node's files are tracked in sync_state or code_symbols: every file the index would read under the directory, in every extension the index reads and at any depth, read from the disk through the walk that fills `file_index` (`source_reach.py`, BDL-UX #375, `beadloom-m9b6`), so a file added since the last reindex is judged as the reindex will judge it. Until then the disk half read the `*.py` directly in the directory, and a committed `.ts` file or a module a folder deeper read rc 0 in no row until a reindex. A source outside every scan path reads nothing, as the index reads nothing there. Boilerplate (`__init__.py`, `conftest.py`, `__main__.py`) is excluded, and so is a test. A test is a file the test index recorded, or any file under a recorded test root, wherever the root lies (`repository.read_recorded_tests`): it is the node's test, and `build_sync_state` gives it no pair either, because a one-line edit of a spec file beside the code had made the node's document `stale (hash_changed)` (BDL-UX #349, `beadloom-fvi6`), and so had an edit of a browser spec under the test root this repository declares inside the site's source (BDL-UX #366, `beadloom-ba9w.30`). A file a node outside this one owns is excluded as well, by an annotation's claim (BDL-UX #342) or by a more specific source, such as a file that is the `source:` of its own node: it is that node's to cover, while a node `part_of` this one keeps its files this node's (BDL-UX #347, `beadloom-su66`). A test the index has not read yet is left out by the same rule, through the recorded layout's patterns where the layout reads tests beside the code. Reports `untracked_files` when gaps are found, its details naming each file's owner and then what the check read under the source: `stray.py (owned by file-history); read 3 file(s) under backend/src/file_history/, 20 extension(s), depth unlimited`. The run states the whole population on `sync-check`'s closing line and in its `--json` summary (`untracked_check`).
- **Phase 3: Doc coverage checks** (`check_doc_coverage`). For each graph node with a directory-based `source`, verifies that the linked documentation mentions all Python module names (file stems). A module a node outside this one owns is not this document's to name (BDL-UX #347), and neither is a test, such as a Python test beside the code (BDL-UX #366). Reports `missing_modules` when the doc does not reference a module.
- **Phase 4: The declared surface** (`find_missing_declared_docs`). Every doc a graph node names in its `docs:` list is checked for existence. The declaration lives in the committed graph YAML, so deleting the file cannot remove it — which is what stops the gate being satisfied by having less to check (BDL-UX #174). Only an entry inside the docs directory is a document here: one that resolves outside it is refused by name at reindex, doctor and lint (BDL-UX #449) and is counted in `declared_docs`, never checked for existence or paired.
- **Phase 5: The document's SHAPE** (`check_section_shape`, BDL-061 S4b). The four phases above all compare CONTENT; this one compares structure, and it is the only phase that can see a document edited down to a title. It runs only when the caller supplies `section_requirements` — the required sections are derived from the composed doc templates in the `onboarding` PEER domain, so they are passed in rather than read here. Nothing is written to `sync_state`. See [`doc-shape`](features/doc-shape/SPEC.md).

### Where the baseline lives

Not in `.beadloom/beadloom.db`. That file is a derived cache — git-ignored,
per-machine, dropped by every rebuild and absent on every fresh CI checkout — so
a baseline kept only there is destroyed by the rebuild that most needs it: the
rebuild records the tree it is indexing AS the baseline, and nothing can be stale
against a baseline created a second ago (BDL-UX #175).

- **Freshness lives in git.** Each pair records where its baseline came from
  (`baseline_source`: `index_build` / `carried` / `attested`). A pair whose
  baseline was fabricated at index-build time and would otherwise read `ok` is
  corroborated against `HEAD` (`git_baseline.changed_paths`); when git cannot
  answer, the verdict is `unverified`, never fresh.
- **The size of the surface lives in `.beadloom/sync-surface.json`**, committed,
  written only by `sync-check --record-surface`. A run whose declared-pair count
  FELL since it was recorded says so instead of printing the smaller number.

### Sync Pair

```python
@dataclass
class SyncPair:
    ref_id: str
    doc_path: str
    code_path: str
    doc_hash: str
    code_hash: str
```

### Statuses

| Status | Description | Exit |
|--------|----------|----|
| `ok` | Compared against a baseline and unchanged | 0 |
| `stale` | Compared and drifted -- update needed | 2 |
| `missing` | The doc or code file is gone, or the graph declares a doc that is not on disk | 2 |
| `unverified` | There was nothing to compare against (rebuilt index, no git baseline). Reported by name; never counted as fresh | 0 |
| `incomplete` | The document is current and does not carry the shape its kind requires. A `warn`: reported, never blocking | 0 |
| `doc_changed` | The document changed after the index was built, beside code that did not move from the pair's baseline (BDL-UX #392, the owner's rule of 2026-10-24). The status and the reason are one token; the row's `details` say what happened and that `beadloom reindex` records the document's new hash; it prints as `[doc changed]` and is counted in a bucket of its own on the closing line and in the `--json` summary. Assigned only where every other comparison read `ok`, so `untracked_files` and `missing_modules` overrule it as they overrule `ok`. `sync_state.status` records `ok` for it, so `status`, `doctor` and the debt report count no stale pair for it. Never blocking: the reindex reads the pair `ok` | 0 |
| `exempt` | The document is in the WORKING space and is exempt from freshness by DECLARATION (`doc_roots.working` in `.beadloom/config.yml`). The row carries the declared reason in `details`, prints as `[exempt]` with that reason, and is counted in the `--json` summary and in the gate line. Not `ok` — nothing was verified — and never blocking. The classification asks `DocSpaces.project_path(doc_path)`, so the declaration reaches freshness and `beadloom docs spaces` in one spelling; the exemption covers freshness alone, and a pair whose document or code file is gone is `missing` before any exemption applies. `sync-check --report` counts it as a row it did not judge and never calls it up to date (BDL-UX #450) | 0 |

Every result also carries `baseline` -- `index`, `git:HEAD` or `none` -- so a
green result says what it was green against.

### Stale Reasons

| Reason | Description |
|--------|----------|
| `ok` | No drift detected |
| `hash_changed` | File hash on disk differs from stored hash |
| `symbols_changed` | THIS pair's own code file changed its symbols (function/class signatures) while the doc hash remained the same. `details` names the symbols that moved when the baseline recorded them (`added under; removed onTarget`) |
| `sibling_symbols_changed` | A different code file of the same node changed its symbols; this pair's own file did not. Reported as `unverified` with the moved file named in `details` -- **not checked**, and `sync-update` is not offered for it |
| `untracked_files` | Code files the node owns (every file the index would read under its source directory, in any extension the index reads and at any depth) are not tracked in sync_state or code_symbols |
| `missing_modules` | The linked documentation does not mention one or more module names from the source directory |
| `hash_changed_since_head` | The code differs from `HEAD` while its doc does not -- drift the rebuilt index had absorbed into its own baseline |
| `doc_missing` / `code_missing` | One side of the pair no longer exists on disk |
| `declared_doc_missing` | The graph declares this doc and the tree does not hold it |
| `no_baseline` | The index was rebuilt (its baseline is the tree it indexed) and git could not supply one -- **not checked** |
| `missing_sections` | The document lacks sections a MAJORITY of its peers of the same kind carry |
| `section_not_in_use` | A required section no majority of a kind's documents carries — reported once against the KIND, with its ratio, because the fix is in the template and not in every document |
| `surface_drift` | **Advisory warning** (severity `warning`, never a hard failure / exit 2). A reference / overview doc that declared `<!-- beadloom:watches=... -->` has had a watched surface (`cli` / `graph` / `flow.yml`) change since its baseline. Stored in the separate `reference_state` table; cleared with `beadloom sync-update <doc> --yes`. |

Re-attesting clears `hash_changed`, `hash_changed_since_head` and `symbols_changed`, and nothing
else: `untracked_files` needs a pair that does not exist yet, and `missing_modules` reads what the
document says. That was measured one reason at a time through the real pipeline (BDL-069), and
`REASONS_ATTESTATION_CLEARS` holds the result as an allow-list, so a reason added later is not
told to re-attest until somebody measures that it can be. Every surface that prints an
instruction for a stale pair chooses it from that flag — see
[Sync Check](features/sync-check/SPEC.md#what-re-attesting-can-clear-and-what-it-cannot).

### Modules

- **engine.py** -- Core sync engine: sync state building, multi-phase sync checking, hash computation, coverage analysis, and reference-doc surface-drift state (build/check/clear)
- **source_reach.py** -- What the untracked-file check reads: every node with a directory source on disk and a document, with the files the index would read under that source (`read_sources`, one `scan_code_files` walk), and the population a run states (`UntrackedReach`, `N file(s) under M source(s), K extension(s), depth unlimited`) (BDL-UX #375)
- **symbol_surface.py** -- A code file's annotated symbol surface under one node: read from `code_symbols`, recorded into `sync_state.file_symbols` as a `[name, kind]` list in which an empty surface is `[]` and never-recorded is `''`, and a move between two surfaces put into words (`added under`) (BDL-UX #346)
- **git_baseline.py** -- The baseline that cannot be lost: what git says about this working copy. Which paths differ from `HEAD`, which paths this commit stages, which paths a branch changes against a ref (`ref...HEAD`, three dots), which branch is checked out, since BDL-083 S1c which commits a branch holds against a ref with the paths each changed (`commits_since`, for the Gate's ownership report), and since BDL-083 S1d where a branch left the branch it was cut from (`merge_base`, `branch_start_point` and their peers, for the scope check's base), and since BDL-083 S2g the commits any revision list selects and the text of a path at a commit (`commits_in`, `text_at`, for the landing check over a push). BDL-068 S1.6 widened it from the first two to the last two rather than opening a second subprocess call to `git` elsewhere in the product: two readers of one tool are two things that can disagree about what a path is relative to. Answers `None` for *git could not tell*, never for *nothing changed*
- **declared_docs.py** -- The declared documentation surface checked against disk: which declarations the tree no longer satisfies, and which ones no `sync-check` row can show (BDL-UX #455)
- **commit_scope.py** -- Which sync pairs a commit is about, and how many it therefore left unjudged (BDL-061 S6, BDL-UX #118). The commit gate judges the commit; the push gate judges the tree. `scope_to_commit(pairs, staged, docs_dir)` keeps the pairs either side of which this commit stages -- either side, because the commit that FIXES a stale pair stages the doc -- and carries the number it left out so the caller can print it. A `staged` of `None` means git did not answer: nothing is narrowed and the reason says so, since narrowing on an absent answer would be inventing the scope
- **surface_ledger.py** -- The committed record (`.beadloom/sync-surface.json`) of how much there was to check last time, so a shrinking surface is reported rather than silently smaller
- **surface.py** -- Layer 2 reference surface-drift: parses the in-doc `<!-- beadloom:watches=cli,graph,flow.yml -->` annotation and computes coarse, deterministic per-surface signatures (`cli` command+flag tree, `graph` node+edge identity set, normalized `flow.yml`) plus the order-sensitive aggregate hash
- **doc_indexer.py** -- Markdown scanning, chunking by H2 headings, section classification, and SQLite population
- **doc_shape.py** -- Whether a document still carries the sections its kind requires; peer-relative by majority, so a convention is reported once and an outlier per document. Re-exports `table_cells` from `tables.py`, where the row grammar moved ([SPEC](features/doc-shape/SPEC.md))
- **axes_section.py** -- The `## Axes` section's grammar, read in both directions: the seed it names, the scope decision it records, and the bead `refs:` generated from it. A slice appends its rows under its own `Derived by` line, so a real section holds one table per slice and each is judged against its own header. Every column is read by name, so the `Owns unread` column (BDL-UX #284) is read into `Axis.unread_count` where a table carries it, and a table written before it reads exactly as it did. Since BDL-UX #316 the section is its heading and every heading nested under it: each `###` subsection is one `DerivationBlock` with its own `Derived by` / `Seed` / `Unresolved` fields, a subsection's table is read when its header names `Node` and `Axis` or `In scope`, and the section's own body reads as it did. Every row carries `Axis.table`, the table it was read from, numbered over the whole section (BDL-UX #369). Two checks -- `axes-without-a-seed` and `axis-without-a-scope-decision` -- and a section read as zero rows is an `empty-section` finding ([SPEC](features/axes-section/SPEC.md))
- **doc_quality.py** -- The five writing-standard checks over planning documents: a measurable goal, a decision with a reason, a risk with a mitigation, no `Pending` question in an `Approved` document, no unfilled template placeholder ([SPEC](features/doc-quality/SPEC.md))
- **audit.py** -- Documentation audit: fact registry, comparator, and audit facade for detecting stale numeric facts. `FactRegistry.collect_set()` returns a `FactSet` -- the facts computed for the project AND, for each fact no value was declared for, the reason -- so a collector that cannot answer no longer drops the fact and shrinks the denominator in silence
- **work_item_type.py** -- The route a work item took, checked against the axes it was decided from (BDL-068 S1.5). Two checks over the work-item FOLDER: `routed-without-axes`, for an item on the route that passes no scope approval and carries no `## Axes` section, and `route-not-supported-by-the-axes`, for one whose kept axes name more graph nodes than that route holds. Measured at `2a5c0d1`, `## Axes` was required by the template and reported by nothing: `missing-section` is peer-relative and the corpus carried it in 0 of 12 BRIEFs, so the absence produced one kind-level statement and no document-level finding. This check is absolute, and the simplified route's `Axes` requirement is withdrawn from the peer-relative half alone, so a present-and-empty section is still `empty-section`'s finding ([SPEC](features/work-item-type/SPEC.md))
- **scope_check.py** -- the paths a commit stages, judged against the axes its work item declared (BDL-068 S1.6). One check, `outside-the-declared-axes`, over the WORK ITEM's axes and never the claimed bead's: the work item's axes are what a human approved and a bead may narrow freely inside them, so a commit that LEAVES them means the approval no longer covers the change. The rule was measured before it was chosen, because an always-red check is an ignored check: judging a path's owning NODE against the nodes the kept rows name is red on all three of BDL-068's own code commits, and judging at the bounded context those axes reach is silent on all three and outside for 115 of the 155 commits before the branch that touch an owned path. A node an axis rules OUT of scope is reported by that axis's name, each axis once in the order first met and beside the number of tables that ruled it out (BDL-UX #369); a path no node owns is counted and stated, never reported. Every verdict states what it was judged against -- `axes read: N table(s), M row(s), K approved node(s)`, zero included -- and a section read as zero rows is `reads_no_axes`'s reason, `0 axes read:`, rather than a finding on every path (BDL-UX #316) ([SPEC](features/scope-check/SPEC.md))
- **audit_self_surface.py** -- Whether Beadloom's own surfaces describe the project under audit. `mcp_tool_count` and `cli_command_count` are read out of the RUNNING package, so they are declared only when the audited project IS that distribution, decided from the name the project declares for itself with no directory-name fallback. Both used to be collected unconditionally, so every adopter was told Beadloom's numbers about their own documentation (measured on `invoice-svc`: it was told the MCP-tool and CLI-command counts of the Beadloom release under test as though they were its own — and those counts move with every release, which is exactly why an adopter must never be told them, and why they are not restated here). The release that changed it is named in the CHANGELOG, which is where a version belongs -- a domain README stating a version that does not exist yet is a claim nothing can hold it to
- **issue_numbers.py** -- The issue log's numbers: the two populations a numbered log states, the next number ALLOCATED by an exclusive create of one claim file per number, and three legs over the population one filesystem cannot span -- `duplicate-number`, `unwritten-claim` and `unclaimed-number`. A number read off the end of a shared markdown file collided five times on this repository (BDL-UX #187, #211, #253 and two within one hour on 2026-09-09), and the coordinator's manual duplicate check ran on the morning of the fifth without preventing it, which is why the number is allocated rather than checked for afterwards. The report states the population each leg REACHED and not only what it found: `entries_below_floor` is the entries `unclaimed-number` skips because they predate the ledger's floor -- 68 of 113 on this repository, measured 2026-10-07 after the log was cut to open entries -- and the unaccounted numbers are named rather than counted, because a count is not something a reader can go and look for (BDL-UX #267). The three surfaces of one declaration tell the same three states apart since `beadloom-rqma.9`: `declared_log` raises with the refusal's own `why` and `remediation`, so `beadloom issue-number allocate` and `beadloom issue-number check` name the key a project misspelled instead of telling it that it declared nothing (BDL-UX #270, closed on the Gate leg one bead earlier and on the commands by `beadloom-rqma.8`), and a config none of them could read is reported as an unknown rather than as an opt-out. `refusal_sentence` is public for that reason -- two copies of the rule for rendering one refusal are two things that can disagree, and two surfaces disagreeing about one declaration is what #270 was. The resolver that returned the usable log and dropped the reason is gone rather than left for the next caller ([SPEC](features/issue-numbers/SPEC.md))
- **scanner.py** -- Document scanner: which markdown files are in scope (and which are skipped, with the reason), and keyword-proximity extraction of numeric fact mentions from them
- **version_subjects.py** -- Which named products a version token in this project's prose may belong to, derived from what the project already declares (every distribution in `pyproject.toml` / `package.json` / `Cargo.toml`, the interpreter families implied by `requires-python` / `engines.node` / `rust-version`, `git` when the project is a git repository) and configured per NAME in `docs_audit.subjects` for what no manifest carries. It replaced a suppression per document: ten `docs_audit.ignore` triples stood on this repository for one sentence shape -- "measured on bd 1.0.4" -- and eight went inert when a version stopped being read as a claim about this project whatever it was actually about (BDL-UX #253). A subject the environment confirms rather than the project declares is UNRESOLVED where its marker is absent, never denied: a `git archive HEAD` room carries no `.git`, so reading that absence as "this project has nothing to do with git" compared `git 2.49.0` against this project's version and made every clean-room Gate run on this repository rc 1 for one line of one document (BDL-UX #266). An unresolved name still wins the attribution walk, and `audit.py` reports the token under `unjudged` with the reason rather than judging it
- **audit_coverage.py** -- Per-fact coverage of an audit run: whether anything was checked for each declared fact (`verified` / `not_covered` / `unreadable`), so a count of findings can no longer read as a verdict on facts nobody stated
- **docsync.py** (in `services/commands/`) -- CLI commands: `beadloom sync-check`, `beadloom sync-update`, `beadloom install-hooks`, and `beadloom active-sync` (the ACTIVE-table reconcile command; annotated as `component=active-table` but housed in this module after the BDL-059 split of `services/cli.py` into `services/commands/`). The text of the hooks `install-hooks` writes is in `hook_templates.py` beside it since BDL-083 S1a, and since S1 fix 3 the names `docsync.py` imports from it (`HOOK_ENCODING`, `HOOK_TEMPLATE_PRE_PUSH`, `REATTEST_INSTRUCTION`, `pre_commit_hook_body`) are public there and nothing is re-exported
- **declarations.py** -- What a project declared under one `.beadloom/config.yml` key, and what about that declaration was unusable. One module because two opt-in Gate legs were answering the question separately and both reached the same wrong answer: `issue-log` and `readme-pair` refused anything they could not use to `logging`, which the Gate does not render, so a project that had written the block and mistyped one key was told it had written no block at all and the leg it switched on never ran (BDL-UX #270; measured at HEAD on a foreign two-package project, four ways of misdeclaring `document_pairs:` produced a verdict byte-identical to the opt-out's and `beadloom ci` exited 0 on all four). A declaration is in one of four states -- absent, empty, present, unreadable -- and a refusal names the ENTRY (`document_pairs[1]`) with the keys it does carry, which is what makes a one-letter typo visible. Nothing here decides a verdict: the refusals travel to the caller's report and the caller's Gate step renders them ([DOC](components/config-declarations/DOC.md))
- **document_pairs.py** -- A declared pair of documents compared by SHAPE and never by text: the sequence of blocks each file is built from (heading, paragraph, code, list, table), the heading levels, and the row counts of the lists and the tables. This repository ships two READMEs and nothing held them against each other; on 2026-09-10 the English one was missing a paragraph the Russian one had, and the only number that differed between the files was a line count -- 362 against 360 -- which nothing reads and which a translator wrapping differently moves by the same amount. The files are in two languages, so a TEXT comparison would be a check somebody has to switch off, which is the defect class BDL-069 is about. The pair is declared in `.beadloom/config.yml` under `document_pairs:`, modelled on `issue_log:`, and a project that declares none is not judged. The table reading is `tables.py`'s, so this is a caller of the one table reader rather than a fifth reader of markdown ([SPEC](features/document-pairs/SPEC.md))

### Features

- **[Sync Check](features/sync-check/SPEC.md)** -- The doc-code synchronization engine (`beadloom sync-check` / `sync-update`).
- **[Docs Audit](features/docs-audit/SPEC.md)** -- Zero-config meta-doc staleness detection via keyword-proximity matching. CLI: `beadloom docs audit`.
- **[Document Pairs](features/document-pairs/SPEC.md)** -- A declared pair of documents compared by shape: the block sequence, the heading levels and the row counts of the lists and the tables. Declared under `document_pairs:`; a project that declares none is not judged.
- **[Version Surface](features/version-surface/SPEC.md)** -- Every place a project states its own version, attributed to the instrument whose population holds it. The instruments are named and every place is DERIVED: the list of nine this project cut a release against was written by hand and was wrong by two (BDL-UX #281).

### Components

- **[Doc Indexer](components/doc-indexer/DOC.md)** -- Markdown scan + chunk + `docs`/`chunks` population; the doc half of every sync-check pair.
- **[Markdown Tables](components/markdown-tables/DOC.md)** -- What a table row is, and where one table ends and the next begins. Lifted out of `doc_quality.py` when `axes_section.py` needed the same answer: two readers of a table boundary is how one section holding two tables was read as one, twice in one slice (BDL-UX #213, #244).
- **[Config Declarations](components/config-declarations/DOC.md)** -- What a project declared under one `.beadloom/config.yml` key, and what about it was unusable. Shared by `issue_log:` and `document_pairs:` so that one rule about what a misdeclaration costs lives in one place: declaring none and declaring badly are two verdicts, and what tells them apart is a count of unusable entries rather than an adverb.

### Git Hook Integration

Beadloom installs **two** git hooks by default: a pre-commit hook (lighter check) and a pre-push hook (the authoritative blocking Beadloom Gate). Use `--pre-commit` or `--pre-push` to select one.

```bash
# Install both hooks in warning mode (default)
beadloom install-hooks --mode warn

# Install both hooks in blocking mode
beadloom install-hooks --mode block

# Install only the pre-commit hook
beadloom install-hooks --pre-commit

# Install only the pre-push Gate hook
beadloom install-hooks --pre-push

# Remove the installed hook(s)
beadloom install-hooks --remove
```

**Pre-commit hook** judges THE COMMIT rather than the working tree (BDL-UX #118), and runs:
- Ruff lint check over the Python files the commit stages, wherever they live
- Mypy type check over the subset of those inside the surface `pyproject` declares typed
  (`beadloom typed-surface --filter`), whose verdict the hook prints whatever it says
- `beadloom lint --staged --strict` (the architecture rules, narrowed to the nodes that own a
  staged path; BDL-083 S1a, BDL-UX #326 — until then no architecture lint ran at commit time)
- `beadloom sync-check --staged --porcelain` (stale doc detection, narrowed to the pairs this commit stages)
- `beadloom active-sync --stage` (ACTIVE/table coherence; guarded no-op when `bd` is unavailable)

It also states four things about its own scope: how much of the tree it did NOT judge (read from `git status --porcelain`, so an untracked neighbour module is counted too), how much of the COMMIT it compared against the work item's declared axes and how much of it no node owns (`beadloom scope-check --porcelain`, whose verdict the hook prints whatever it says — including `NOT CHECKED` and the reason, which used to reach only stderr and be discarded), which paths `active-sync --stage` corrected and did NOT add to the commit, and a `# beadloom-hook-scope: commit` marker that `beadloom waves` reads to tell whether an installed hook is the commit-scoped one. An installed hook keeps its old behaviour until `install-hooks` is re-run, and the old one is the silent one.

What it cannot do: a neighbour's hunk swept into a commit, inside a file the committer legitimately touches, is not caught and cannot be caught here — the swept hunk is inside the commit, which is the region the gate judges.

In `warn` mode, violations print warnings but do not block the commit. In `block` mode, ruff/mypy/architecture-lint/sync-check violations exit non-zero and prevent the commit — with one stated exception: a leg that did not run reads `NOT CHECKED` and never blocks in either mode, because a check that did not happen must not turn a missing `PATH` entry into a refused commit. That covers a type check whose surface could not be derived, a lint that printed no verdict, and a ruff that exited with anything but `0` or `1`: ruff's exit code is read as ruff's own since BDL-UX #327, with its standard error shown.

**Pre-push hook** runs the full Beadloom Gate (`beadloom ci --format rich --tee <temporary file>`), every step of it in the order the [application README](../application/README.md#api) lists, plus the landscape gate when the project declares satellites. It reads the verdict line from the `--tee` copy, because a report the shell captured and reprinted was lost on a non-blocking pipe (BDL-UX #226). This is the authoritative blocking gate; it exits non-zero on any failure, preventing the push. A Gate that exits without printing its verdict line is reported as "the Gate did not run" and the push is refused. If `beadloom` is not on the PATH git runs the hook with, the push is refused with a sentence that says so (BDL-UX #326); until BDL-083 S1a that branch was a silent no-op that let the push through.

## Invariants

- A doc-code pair is determined by a shared ref_id
- doc_path is taken from the docs table (linked to a node via ref_id)
- code_path is taken from code_symbols (via annotations pointing to a ref_id)
- When staleness is detected, the status is updated in the sync_state table
- A pair reads `ok` only when a comparison actually happened; *unverifiable* and *unchanged* never print the same word
- A document edit alone never makes a pair stale: it reads `doc_changed` until a reindex records the document (BDL-UX #392)
- A baseline's provenance is carried verbatim across a reindex and never promoted -- a fabricated baseline does not become earned by being copied
- `_compute_symbols_hash` returns an empty string when no symbols are annotated with the given ref_id, allowing callers to skip drift checks for unlinked nodes
- Source coverage excludes boilerplate files: `__init__.py`, `conftest.py`, `__main__.py`
- Source coverage reads the files the index would read and no others: the extensions and the walk are `infrastructure.scan_paths`'s, so the files read under a source are the same before and after a reindex (BDL-UX #375)
- Doc coverage uses word-boundary matching (`\b<stem>\b`, case-insensitive) for module name detection

## API

### Module `src/beadloom/doc_sync/engine.py`

- `build_sync_state(conn: sqlite3.Connection) -> list[SyncPair]` -- Build sync pairs from docs and code_symbols sharing a ref_id.
- `run_sync_check(conn: sqlite3.Connection, project_root: Path | None = None, *, section_requirements: Mapping[str, tuple[str, ...]] | None = None) -> SyncRun` -- (`beadloom-j93v`) The sync check as one run: its rows, and what its untracked-file check read, so the population a surface states and a second check of the same run read those files instead of walking the scan paths again. `sync-check` and the Gate's sync-check step call it. One `sync-check` walked the scan paths twice before and walks them once now: measured on 2026-10-22 over a synthetic tree of 50,402 files, most under a `node_modules` folder, where one walk takes 1.24-1.26 s, `sync-check` went from 2.87 s to 1.60-1.63 s.
- `check_sync(conn: sqlite3.Connection, project_root: Path | None = None, *, section_requirements: Mapping[str, tuple[str, ...]] | None = None) -> list[dict[str, Any]]` -- The rows of `run_sync_check`, for a caller that states no population. Multi-phase sync check. Returns list of dicts with fields: `doc_path`, `code_path`, `ref_id`, `status`, `reason`, `baseline`, and optional `details`. Runs hash comparison, symbol drift detection, git corroboration of fabricated baselines, source coverage, doc coverage, the declared-surface check, and — only when `section_requirements` is supplied — the document-shape phase. `section_requirements=None` means structure was NOT checked; the requirements come from the `onboarding` PEER domain and so are injected by the application layer rather than read here.
- `find_missing_declared_docs(conn, project_root) -> list[dict[str, str]]` -- (re-exported from `declared_docs.py`) Docs the graph declares that are not on disk. Each entry carries `ref_id`, `doc_path` (project-relative) and `index_path`.
- `mark_synced(conn: sqlite3.Connection, doc_path: str, code_path: str, project_root: Path) -> None` -- Recompute hashes for a doc-code pair and mark as synced. Updates `symbols_hash` baseline.
- `pairs_of_ref(conn: sqlite3.Connection, ref_id: str) -> list[tuple[str, str]]` -- Every `(doc_path, code_path)` pair the ref owns, in stable order. The addressable unit of an attestation.
- `attest_ref(conn: sqlite3.Connection, ref_id: str, project_root: Path, *, scope: Collection[tuple[str, str]] | None = None) -> Attestation` -- (BDL-061.85) Re-baseline a ref, claiming only the pairs in *scope*. **A fact and a claim used to be one `UPDATE`.** The node-level `symbols_hash` is a fact about the index and is carried forward for every pair, so the `sibling_symbols_changed` verdict clears once the file that caused it is re-baselined; `doc_hash_at_sync`, `code_hash_at_sync`, `file_symbols_hash`, `file_symbols`, `synced_at` and `baseline_source = attested` are a claim about a document somebody read and are written only inside the scope. `scope=None` is the deliberate whole-ref attestation. Returns `Attestation(attested, carried)`, the two populations named separately so a summary cannot report the first and hide the size of the second (BDL-UX #163).
- `mark_synced_by_ref(conn: sqlite3.Connection, ref_id: str, project_root: Path) -> int` -- The whole-ref attestation (`attest_ref` with no scope). Returns the number of rows updated. No surface attests through it since BDL-UX #403: `sync-update` and the MCP `mark_synced` tool both claim through `attest_ref_rows` in the application layer's `ref-attestation`, which attests only a stale or an unverified pair; this whole-ref form attests every pair, a missing one included, and is kept for the engine's own callers and tests.
- `check_sync_since(conn: sqlite3.Connection, *, project_root: Path, since: str) -> list[dict[str, Any]]` -- Report doc-code pairs that drifted **relative to a git ref baseline** (instead of the stored `sync_state`). A pair is stale-since-ref iff its code file changed between `since` and the working tree **and** its linked doc was *not* correspondingly updated since `since` (if the doc also changed, the dev already touched it → `ok`). Reads git (`git cat-file --filters <ref>:<path>`, the bytes a checkout of the ref writes) + disk only, and hashes both sides as bytes with `content_digest`, as the index does (BDL-UX #370); mutates neither `sync_state` nor the working tree; result shape mirrors `check_sync` so the JSON/porcelain renderers are shared. This is what makes drift detection survive a fresh CI checkout (a clean clone re-baselines `sync_state` to the just-pushed code, masking per-push drift).
- `VERDICTS_WORST_FIRST`, `SINCE_VERDICTS` -- (BDL-UX #419) Every verdict a `sync-check` row can carry, worst first (`missing`, `stale`, `incomplete`, `unchecked`, `unverified`, `doc_changed`, `exempt`, `ok`), the order the portal's badge ranks by and the `--report` table counts in; and the two verdicts `check_sync_since` gives, `stale` and `ok`.
- `STATUS_SURFACE_DRIFT`, `REFERENCE_VERDICTS_WORST_FIRST` -- (BDL-UX #425) The verdict of a reference document whose watched surface moved (`surface_drift`), and a reference row's verdicts worst first (`surface_drift`, `ok`), the order the `--report` reference table counts in.
- `_validate_git_ref(project_root: Path, ref: str) -> bool` -- `git rev-parse --verify <ref>`; an all-zero SHA (force-push / first-push sentinel) never resolves so it is rejected. Mirrors `graph.diff._validate_git_ref`.
- `check_source_coverage(conn: sqlite3.Connection, project_root: Path, *, reads: Sequence[SourceRead] | None = None) -> list[dict[str, Any]]` -- Check if every file the index would read under a node's directory is tracked. Returns list of dicts with `ref_id`, `doc_path`, `untracked_files`; `check_sync` ends each row's details with what was read under the source (BDL-UX #375). *reads* are a run's `SyncRun.reads`, judged instead of walking the scan paths again; the Gate's doctor step passes its sync-check step's (`beadloom-j93v`).
- `attestation_clears(reason: str) -> bool` -- (BDL-069) Whether re-attesting a stale pair can clear *reason*; reads `REASONS_ATTESTATION_CLEARS`, and is `False` for a reason nothing has measured.
- `content_remedy(row: Mapping[str, Any]) -> str` -- (BDL-069) What clears a stale row whose reason re-attesting cannot clear, in the one wording the gate, the `--report` footer and `sync-update` all print. An `untracked_files` row names its files from the row's internal `untracked` key, the details without what the check read (BDL-UX #375). No surface publishes that key or `unread`: a row leaves the engine for a client only through `sync_rows.public_row`.
- `check_doc_coverage(conn: sqlite3.Connection, project_root: Path) -> list[dict[str, Any]]` -- Check if documentation mentions module names from the source directory. Returns list of dicts with `ref_id`, `doc_path`, `missing_modules`.
- `build_reference_state(conn: sqlite3.Connection, project_root: Path) -> int` -- (BDL-057 Layer 2) Discover `watches`-annotated reference docs and baseline each one's aggregate surface hash into the `reference_state` table. The baseline is **preserved across reindex** for docs already tracked with the same `watches` set (so accrued surface drift survives a routine reindex, mirroring the symbol-pair fixpoint concern); a fresh baseline is taken only for newly-discovered docs or when the declared `watches` set changes. Docs whose annotation was removed are dropped. Idempotent. Returns the number of reference docs recorded.
- `check_reference_drift(conn: sqlite3.Connection, project_root: Path) -> list[dict[str, Any]]` -- (BDL-057 Layer 2) Recompute each reference doc's aggregate hash and report drift. Returns one dict per reference doc with `doc_path`, `watches`, `status` (`ok`/`surface_drift`), `reason`, `severity` (always `warning`), and since BDL-UX #445 `declared_by` and `pair_doc_path`: the node the graph declares the document for and the document as that node's pair rows spell it, both `None` for a document no node declares. Persists the new status; never affects the `sync-check` exit code.
- `mark_reference_synced(conn: sqlite3.Connection, doc_path: str | None, project_root: Path, *, all_docs: bool = False) -> int` -- (BDL-057 Layer 2) Re-baseline a reference doc's aggregate hash (or every reference doc when `all_docs`), clearing surface drift. Returns the number of rows re-baselined. (Backs `beadloom sync-update <doc> --yes` / `--all`.)
- `describe_reference_doc(conn: sqlite3.Connection, doc_path: str | None, project_root: Path) -> dict | None` -- the **read-only** counterpart: a reference doc's `watches` set and its current drift status (`ok` / `surface_drift`), with the baseline and current aggregate hashes. `None` when the path is not a tracked reference doc. Executes no `UPDATE` and does not commit. (Backs `beadloom sync-update <doc> --check`, BDL-UX #189.)

### Module `src/beadloom/doc_sync/tables.py`

- `cells_of(line: str) -> list[str] | None` -- The cells of a table line, alignment row included, or `None` when the line is no table row. The raw reading.
- `is_separator(cells: Iterable[str]) -> bool` -- Whether those cells are an alignment row rather than content.
- `table_cells(line: str) -> list[str] | None` -- The cells of a table row that says something; `None` for a separator. Re-exported from `doc_shape.py`, where it used to live, so no caller moved.
- `table_blocks(lines: Iterable[tuple[int, str]]) -> list[Table]` -- The contiguous tables in numbered *lines*, each leading with its own header row. A separator row is dropped and does NOT end a table; everything that is not a table row does. Reading a section as one table is BDL-UX #213 in `doc_quality.py` and BDL-UX #244 in `axes_section.py` -- one sentence found twice, hours apart, in one slice.
- `Table` -- one table, as `(line number, cells)` rows.

### Module `src/beadloom/doc_sync/document_pairs.py`

- `read_blocks(text: str) -> tuple[Block, ...]` -- one document as its sequence of blocks. A blank line ends a block and so does a line of another kind; a fenced block is opaque, because a `#` inside a shell transcript is a comment and not a heading.
- `compare_documents(source: Sequence[Block], follower: Sequence[Block]) -> Comparison` -- the two sequences aligned by `difflib.SequenceMatcher` over block signatures, with the number of pairs it aligned. It names WHERE the sequences diverge and the heading that position stands under; it cannot name which of several identical-shaped paragraphs went missing, and that limit is what lets it compare across two languages.
- `read_pair_declaration(project_root: Path) -> PairDeclaration` -- every `document_pairs:` entry the project wrote: the usable pairs, the count of entries LOOKED AT, and a refusal per entry that could not be used. A half-written entry or a path resolving outside the project is refused rather than guessed, and the refusal travels with the pairs. The resolver that returned only the usable pairs was deleted in BDL-069 (`beadloom-rqma.9`): a caller that cannot see the refusal tells a project which mistyped a key that it declared nothing, which is BDL-UX #270.
- `check_document_pairs(project_root: Path) -> PairReport` -- every declared pair compared, with the blocks each file held, the pairs aligned, and every path it could not read.
- `UNPAIRED_BLOCK`, `BLOCK_KIND`, `ROW_COUNT` (`CHECK_NAMES`) -- the three checks; `HEADING`, `PARAGRAPH`, `CODE`, `LIST`, `TABLE` (`BLOCK_KINDS`) -- the five block kinds.

### Module `src/beadloom/doc_sync/version_surface.py`

- `read_version_surface(project_root: Path) -> VersionSurface` -- every place *project_root* states its own version, each attributed to the instrument whose population holds it, with the places no instrument holds named as such. A project declaring no version this reader can follow gets an empty `places` and a stated `unresolved` reason.
- `VersionSurface` -- `source_of_truth`, `unresolved`, `places`, `instruments`, `population`, and the `unchecked` projection. `Instrument` carries the population it was DERIVED to hold, so a report names what each check covers rather than that it ran.
- `SKIPPED_DIRECTORIES`, `READ_SUFFIXES` -- the sweep's declared bounds, reported on every run beside the suffixes it did not read and every file it could not decode.
- The sweep is by the CURRENT literal, so a place that already states an old version is invisible to it: run it BEFORE the bump. Reading every version token this project's prose attributes to itself instead returns 674 claims across 137 files, because the planning archive holds every version it ever had.

### Module `src/beadloom/doc_sync/doc_shape.py`

- `read_sections(text: str) -> tuple[Section, ...]` -- Every heading with its line number, its depth and its body, FENCES SKIPPED: a `## ` inside a fenced block is a quoted template, not a section of this document. `Section.is_empty` is true only when neither the heading nor anything nested under it says anything -- judging a heading's own lines alone reported 155 documents on this repository whose `## Code Standards` is a heading over four `###`.
- `document_sections(text: str) -> tuple[str, ...]` -- Every heading in a markdown document, at any depth.
- `carries_section(sections: Iterable[str], required: str) -> bool` -- Whether a required section is stated. Case-insensitive, whole-word and depth-independent, so `## Features and components` carries `Features` and `## Featureset` does not.
- `peer_section_shape(documents, requirements) -> (conventions, lost)` -- the peer-relative policy over ANY corpus of `kind -> documents`, so generated node documentation and the flow's planning documents are judged by ONE implementation of "does a majority carry this".
- `check_section_shape(conn, project_root, requirements) -> list[dict[str, Any]]` -- Phase 5 of `check_sync`, expressed over that policy. Peer-relative: a section is required of a node kind only when a MAJORITY of that kind's documents carry it; a minority reports the KIND once with its ratio (`Source (5/39)`) instead of reporting every document that follows the project's actual convention.
- `check_planning_sections(documents, requirements) -> PlanningShapeReport` -- the same policy over PLANNING documents (BDL-068 S1.4), returning `missing-section` (peer-relative) and `empty-section` (not: a heading with nothing under it is a defect whatever the peers do) as `QualityFinding`s, plus the conventions and the kinds no template describes.
- `STATUS_INCOMPLETE` (`incomplete`), `REASON_MISSING_SECTIONS`, `REASON_SECTION_NOT_IN_USE` -- deliberately absent from `BLOCKING_STATUSES`, and never written to `sync_state`: the column would then mean two things, and a check that writes to what it inspects cannot be trusted about it.

### Module `src/beadloom/doc_sync/doc_quality.py`

- `check_document(text: str, *, path: str, placeholders=(), decision_sections=()) -> QualityReport` -- The five checks over one document, returning the findings and how much each check had to READ. `decision_sections` names the sections the shipped templates put a decision table under; it is passed in for the reason `placeholders` is, because the templates are composed one layer up.
- `check_documents(paths, *, project_root, placeholders=(), decision_sections=()) -> QualityReport` -- The same over a set, aggregated per check and per document KIND. A document that does not decode is counted, carries a named `unreadable` finding and is left out of its kind's denominators.
- `document_kind(path: str) -> str` -- The file's stem: `PRD.md` is a `PRD`. A project whose documents are `prd.md` gets `prd` as a kind of its own, which is honest — nothing was told the two are the same.
- `document_status(text) -> str` / `is_approved(text) -> bool` -- The `> **Status:**` line, and whether it is one of `APPROVED_STATUSES` (`approved`, `accepted`). A Draft is allowed its open questions.
- `declares_decisions(section_title, header, *, declared_sections=()) -> bool` -- Whether the DOCUMENT declares a table as decisions: a column naming the thing decided, or a section the shipped templates put a reason-carrying table under. Nothing here reads the cells, because nothing could -- a measurement row and a decision row are the same two strings to a checker (BDL-UX #213).
- `is_declared_section(heading, declared_sections) -> bool` -- Whether a heading IS a declared section, its whole title with a leading number stripped: the test an ENCLOSING heading meets, so `# BDL-083 — the derived axes, undecided` encloses nothing while `## Axes` does (BDL-UX #367).
- `placing_heading(title, enclosing, header, *, declared_sections=()) -> str | None` -- The heading that declares a table as decisions: its own heading by `declares_decisions`, else the nearest heading it is nested under that `is_declared_section`, else `None`. A table under a subsection of `## Axes` is the Axes section's table, the placement `axes-section` reads the same section with (BDL-UX #316, #367).
- `sections_with_a_decision_table(text: str) -> tuple[str, ...]` -- The section titles under which *text* states a table carrying a reason column. Run over the shipped templates by `shipped_decision_sections`, so the declared forms are derived rather than listed.
- `REASON_COLUMNS` -- the header cells a table states its reasons under, read once by the check and by the derivation so the two cannot classify different tables.
- `UnclassifiedTable` -- `path`, `line`, `section`, `header`, `rows`: a table with a reason column the document never declared as decisions. A verdict, not a finding; its rows are absent from `applicable` as well as from `findings`.
- `QualityReport` -- `findings`, `documents`, `applicable` (per check), `by_kind` (per `KindCoverage`), `decision_tables` (the tables `decision-reason` judged) and `enclosed_tables` (of them, those a declared section enclosing their heading placed), `unclassified`, `unreadable`, and the properties `checks_that_read_nothing` and `kinds_that_read_nothing`. The second exists because the first is a global OR over the corpus and goes silent as soon as one document carries one row, so it cannot see a check that is blind on a whole document kind.
- `names_a_witness(statement: str) -> bool` -- Whether a goal names something an observer could go and look at: a quantity, a named artifact (an inline code span, a `--flag`, a file name, a `snake_case` identifier) or an observable outcome (`exits`, `fails`, `passes`, `detects`, `green`).
- `states_an_unbounded_improvement(statement: str) -> bool` -- Whether a goal's predicate is a quality rather than an outcome (`improve`, `establish`, `clean up`, `make`/`keep` something *better*). `measurable-goal` reports a goal only when this holds AND `names_a_witness` does not; it shipped as a numeral detector and reported 154 of 235 goal statements here, against 4 of 232 now (`beadloom-mr2l.70`).
- `CHECK_NAMES` (the five), `CONTENT_CHECKS` (the four that read ITEMS; `unfilled-placeholder` counts documents OPENED and would report every kind as read).

### Module `src/beadloom/doc_sync/git_baseline.py`

- `changed_paths(project_root: Path) -> frozenset[str] | None` -- Project-relative paths that differ from `HEAD`: modified, staged, deleted, renamed (both endpoints) and untracked. Parses `git status --porcelain -z -uall` (NUL format, so a path with spaces or non-ASCII bytes cannot round-trip wrong) and re-roots repository-relative paths onto the project via `git rev-parse --show-prefix`. Returns `None` -- *git could not answer*, never *nothing changed* -- outside a work tree, without git, or before the first commit.
- `commits_since(project_root: Path, ref: str, *, trailer: str | None = None) -> tuple[BranchCommit, ...] | None` -- The commits `HEAD` holds that *ref* does not, newest first, each a frozen `BranchCommit(sha, message, paths, trailer_values)` whose paths are project-relative and include both ends of a rename (`git log --name-only -z --no-renames ref..HEAD`). `trailer_values` holds the values of the trailer `trailer=` names, as git parses the message (`%(trailers:key=...,valueonly)`), and is empty when none was asked for; the Gate's ownership report asks for `Bead` (BDL-083 D10). `None` for an unknown ref or when git cannot answer.
- `commits_in(project_root: Path, revisions: Sequence[str], *, trailer: str | None = None) -> tuple[BranchCommit, ...] | None` -- The commits a `git log` revision list selects, in the same record; `commits_since` is its `<ref>..HEAD` case (BDL-083 S2g, for `application.landing_slot`, which lists what a push carries as `<old>..<new>` or `<new> --not --remotes`). `None` when git cannot answer.
- `text_at(project_root: Path, ref: str, path: str) -> str | None` -- The text of a repository path at a commit (`git show <ref>:<path>`); `None` when the commit holds no such path or git cannot answer (BDL-083 S2g: the export a push would land).
- `merge_base`, `is_ancestor`, `short_commit`, `commit_distance`, `branch_names`, `branch_start_point` -- Where a branch left the branch it was cut from (BDL-083 S1d, for `application.scope_base`): the merge-base of two refs, ancestry, an unambiguous short hash, a commit count, every local and remote-tracking branch with symbolic refs left out, and the start point the reflog recorded when a branch was created. `None` or `False` when git cannot answer.

### Module `src/beadloom/doc_sync/source_reach.py`

- `read_sources(conn: sqlite3.Connection, project_root: Path, doc_paths: Mapping[str, str]) -> list[SourceRead]` -- Every node with a directory `source` on disk and a document in *doc_paths*, each with the files `scan_code_files` finds under its covering prefix. A node whose source is not a directory, or which has no document, is not judged.
- `SourceRead(ref_id, source, doc_path, files)` -- One judged node; `sentence()` is the `read N file(s) under <source>, K extension(s), depth unlimited` clause its rows' details end with.
- `UntrackedReach(files, sources, extensions)` -- The run's population, `UntrackedReach.of(reads)` counting each file once though a nested source reads it twice; `sentence()` for the closing line, `payload()` for `--json` (`{files, sources, extensions, depth: "unlimited"}`).

### Module `src/beadloom/doc_sync/sync_rows.py`

What one sync-check run hands the surfaces that report it (`beadloom-j93v`, from the pbi2
verdict on BDL-UX #375).

- `public_row(row: Mapping[str, Any], *, with_baseline: bool = True) -> dict[str, str]` -- The one key selection `sync-check --json` and the MCP `sync_check` tool publish a row through: `status`, `ref_id`, `doc_path`, `code_path`, `reason` (default `ok`), `baseline` (default `index`, left out under `--since`), and `details` on a row that has any. The engine's internal `untracked` and `unread` keys stay behind. Until this function the MCP tool returned the engine's rows unchanged and carried both.
- `SyncRun(rows, reads)` -- The rows of one run and every `SourceRead` its untracked-file check judged. `reach` is the run's `UntrackedReach`, which `sync-check` states on its closing line and as `summary.untracked_check`, and `read_of(ref_id)` is one node's read, which the human output prints once per node.

### Module `src/beadloom/doc_sync/symbol_surface.py`

- `annotated_symbols(conn: sqlite3.Connection, ref_id: str, *, file_path: str | None = None) -> list[tuple[str, str, str]]` -- `(file_path, symbol_name, kind)` of every symbol annotated with the node, optionally in one file, in the order the node's symbol hash is computed in.
- `file_surface(conn: sqlite3.Connection, ref_id: str, file_path: str) -> tuple[Symbol, ...]` -- One file's `(name, kind)` symbols under the node, in name order; empty for a file that declares none.
- `record(surface: tuple[Symbol, ...]) -> str` / `read_recorded(stored: str) -> tuple[Symbol, ...] | None` -- The text `sync_state.file_symbols` holds. An empty surface records as `[]`; `NOT_RECORDED` (`''`) and any value this module did not write read back as `None`.
- `describe_move(before: tuple[Symbol, ...], after: tuple[Symbol, ...]) -> str` -- The move in words, `added b; removed a; changed kind of k`, each part only when it names a symbol; `''` for no move (BDL-UX #346).

### Module `src/beadloom/doc_sync/declared_docs.py`

- `count_declared_docs(conn: sqlite3.Connection) -> int` -- How many docs the graph declares, existing or not: the documents in `declared_docs` plus the entries refused for resolving outside the docs directory (`refused_docs`, BDL-UX #449).
- `find_missing_declared_docs(conn: sqlite3.Connection, project_root: Path) -> list[dict[str, str]]` -- Declarations the tree no longer satisfies, in declaration order.
- `find_declared_docs_without_row(conn: sqlite3.Connection, project_root: Path) -> list[DeclaredWithoutRow]` -- Every declared entry `count_declared_docs` holds and no `sync-check` row shows, by node then entry: a refusal read from `refused_docs`, an entry on disk that is no `DOCUMENT_PATTERN` file, or a document the last reindex did not read (BDL-UX #455). `DeclaredWithoutRow(ref_id, entry, reason, why)` carries the token (`REASON_REFUSED`, `REASON_NOT_A_DOCUMENT_TYPE`, `REASON_NOT_INDEXED`) and the words every output prints.

### Module `src/beadloom/doc_sync/surface_ledger.py`

- `SurfaceLedger(declared_pairs, declared_docs, recorded_at, pairs)` / `SurfaceVerdict(recorded, shrank, message, headline, dropped)` -- `headline` is the same fact in a few words for a one-line step summary, `message` the actionable form for a finding; both, so a summary never has to elide the numbers. `pairs` is the sorted `(doc, file)` list the ledger counted (`()` for a ledger recorded before BDL-083 S2f), and `dropped` the recorded pairs the current run no longer declares.
- `ledger_path(project_root) -> Path` -- `.beadloom/sync-surface.json` (committed).
- `read_ledger(project_root) -> SurfaceLedger | None` -- `None` when absent or malformed; the caller reports "not recorded" rather than crashing a gate over two integers.
- `write_ledger(project_root, *, declared_pairs, declared_docs, recorded_at="", pairs=()) -> Path` -- Record the surface. `recorded_at` is injected by the caller, never `now()` here, so the file is byte-stable for a fixed input. The pairs are written sorted and distinct, one per line, so a dropped pair is one removed line in a diff.
- `compare_surface(ledger, *, declared_pairs, declared_docs, pairs=None) -> SurfaceVerdict` -- Three outcomes and only one is silence: *not recorded*, *shrank* (both numbers named), or grew/unchanged. Given the current run's pairs and a ledger that records its own, a shrunken surface's message names the dropped pairs (ten, then `and N more`); a ledger without a pair list says it cannot name them and how to re-record it (BDL-083 S2f, BDL-UX #353).

### Module `src/beadloom/doc_sync/surface.py`

- `VALID_SURFACES: tuple[str, ...]` -- The known coarse surfaces: `("cli", "graph", "flow.yml")`.
- `parse_watches(text: str) -> list[str] | None` -- Parse the `<!-- beadloom:watches=cli,graph,flow.yml -->` annotation; returns the ordered, de-duplicated list of *known* surfaces in declared order, or `None` when absent / no known surface (unknown tokens are silently dropped).
- `cli_signature() -> str` -- SHA-256 of the sorted Click command + option-flag tree (command paths + flag names), so adding/removing a command or flag moves it but help-text edits do not.
- `graph_signature(conn: sqlite3.Connection) -> str` -- SHA-256 of the sorted node `ref_id|kind` set plus the sorted edge `src|dst|kind|contract_key` set (a coarse identity set, not node content).
- `flow_signature(project_root: Path) -> str` -- SHA-256 of `.beadloom/flow.yml` re-serialized canonically (sorted keys), or `""` when absent/invalid; comments and key order do not move it.
- `surface_signature(surface: str, conn: sqlite3.Connection, project_root: Path) -> str` -- Dispatch to the per-surface signature; raises `ValueError` for an unknown surface.
- `aggregate_hash(watches: list[str], conn: sqlite3.Connection, project_root: Path) -> str` -- SHA-256 of the watched surfaces' signatures concatenated in declared order (order-sensitive by design).

### Module `src/beadloom/doc_sync/doc_indexer.py`

- `classify_section(heading: str) -> str` -- Classify a section heading into: `spec`, `invariants`, `api`, `tests`, `constraints`, or `other`.
- `chunk_markdown(text: str) -> list[dict[str, Any]]` -- Split Markdown text into chunks by H2 headings. Each chunk contains `heading`, `section`, `content`, `chunk_index`. Chunks exceeding `MAX_CHUNK_SIZE` (2000 chars) are split by paragraphs.
- `index_docs(docs_dir: Path, conn: sqlite3.Connection, *, ref_id_map: dict[str, str] | None = None) -> DocIndexResult` -- Scan a directory for the files `DOCUMENT_PATTERN` (`*.md`) matches, chunk them, and insert into SQLite.

### Module `src/beadloom/services/commands/docsync.py`

CLI commands for doc-sync operations. This module was split from `services/cli.py` in BDL-059.

- `sync_check(*, porcelain: bool, output_json: bool, output_report: bool, ref_filter: str | None, since_ref: str | None, record_surface: bool, project: Path | None) -> None` -- Check doc-code synchronization status. Exit codes: 0 = all ok, 1 = error, 2 = a pair is stale **or missing**; a `doc_changed` pair does not move it. `--record-surface` writes the committed declared-surface ledger from the live run.
- `install_hooks(*, mode: str, remove: bool, pre_commit: bool, pre_push: bool, project: Path | None) -> None` -- Install or remove beadloom git hooks. By default installs BOTH pre-commit and pre-push hooks. Use `--pre-commit` / `--pre-push` to select one.
- `active_sync(*, epic: str | None, check_only: bool, output_json: bool, no_export: bool, stage: bool, project: Path | None) -> None` -- Reconcile ACTIVE.md bead-status tables from `bd` (the source of truth). No-op when `bd` is unavailable or no ACTIVE table exists.
- `sync_update(ref_id: str | None, *, check_only: bool, assume_yes: bool, all_refs: bool, project: Path | None) -> None` -- Show sync status and update docs for a ref_id. Supports interactive editor mode, non-interactive re-baseline (`--yes`), and batch re-baseline (`--all`).

### CLI (`beadloom sync-check`)

```
beadloom sync-check [--porcelain] [--json] [--report] [--ref REF_ID] [--since GIT_REF]
                    [--record-surface] [--project DIR]
```

| Flag | Description |
|------|----------|
| `--porcelain` | TAB-separated machine-readable output |
| `--json` | Structured JSON output: `summary` (incl. `missing`, `unverified`, `exempt`, `incomplete`, `doc_changed` since BDL-UX #392, `unchecked`, `declared_docs`, since BDL-UX #455 `refused_docs`, the advisory `surface_drift` count, since BDL-UX #375 `untracked_check`, what the untracked-file check read, and since BDL-UX #412 `scope`, the rows `total` counts: `project`, `ref:<ref>`, `staged` or `ref:<ref>+staged`), the symbol-pair `pairs` array (each with its `baseline`), since BDL-UX #455 the `declared_without_row` list of every declared entry no row shows (`{ref_id, entry, reason, why}`), an additive `references` array for reference-doc surface drift, and `declared_surface` (the ledger verdict). `ok + stale + missing + unverified + exempt + incomplete + doc_changed` sums to `total`; `unchecked` counts nodes, not pairs, and is outside the sum. The `--since` shape is a fixed contract and is left untouched. |
| `--report` | Markdown report for CI posting |
| `--ref` | Filter results by ref_id. The closing line is led `Sync check of <ref>` and names the untracked check's reach as the project's, `untracked check read across the project: …`, as a `--staged` run that narrowed is led `Sync check of the staged pairs` (BDL-UX #412). A ref no pair names counts zero rows under the same lead (BDL-UX #420) |
| `--since` | Baseline = code state at this git ref (e.g. the push's parent) instead of the stored `sync_state`; reports pairs whose code drifted since the ref while the doc was not correspondingly updated. Delegates to `check_sync_since`; invalid/zero refs are rejected via `_validate_git_ref`. Below the git root it is refused with exit 1 and both roots named (BDL-083 S2e, BDL-UX #325): there it read `git show <ref>:<path>` (`git cat-file --filters <ref>:<path>` since BDL-UX #370) by the project's path, both sides came back empty, and every pair read `ok`. |
| `--record-surface` | Record the declared surface (pair + declared-doc counts, and the `(doc, file)` pair list) to the committed `.beadloom/sync-surface.json`, so a later run can tell when it SHRANK and name the pairs it dropped. A deliberate act: no ordinary run rewrites it. |
| `--project` | Project root (default: current directory) |

Exit codes: `0` = all ok, `1` = error, `2` = a pair is stale **or missing**.
`unverified` pairs, `doc_changed` pairs and a shrunken surface are reported by name
and do not change the exit code -- they are warnings, not verdicts about the code.
Before BDL-UX #392 a document edited alone exited `2`, every pair of it read
`stale (hash_changed)`; it exits `0` now.

### CLI (`beadloom sync-update`)

```
beadloom sync-update [REF_ID] [--check] [--yes|-y] [--all]
                     [--pair DOC_PATH]... [--code CODE_PATH]... [--all-pairs]
                     [--project DIR]
```

Show sync status and update docs for a ref_id. **Every mode reads the ref through the one reader and prints its rows through the one formatter** (BDL-UX #395): `_read_pairs` (`read_pairs` in `application/ref_attestation.py`, which the MCP `mark_synced` tool reads through too, BDL-UX #403) is the run `sync-check` takes, section requirements included, and each row prints through `_row_lines`, so a row of `sync-update` is the row `sync-check` prints for the same pair. The interactive mode (default) then opens, in `$EDITOR`, each document with a stale or unverified pair, after a prompt, and attests those pairs through `attest_ref` once the editor closes. The non-interactive mode (`--yes`) resolves a SCOPE and calls `attest_ref` without a prompt.

**An attestation reaches only what it can bring current.** A `stale` pair is attested (the person read the document against the moved code), and so is an `unverified` one (the person records the baseline). Every other row is named under `Named and left: N row(s) an attestation cannot bring current:`, one line per row with what clears it, and left as it was: a `missing` pair names the gone file and the reindex that retires a code file's pair, or the graph's `docs:` entry for a gone document, and no `sync_state` row is written for it; an `exempt` pair is named as exempt; a `doc_changed` pair names the reindex that records the document; an `incomplete` document names its missing sections; a stale row with no code file names `content_remedy`. An `ok` pair has nothing to do in any mode, `--pair` and `--all-pairs` included. Measured on f990f5f3 over `tests/support/every_verdict_project.py`: the interactive run printed `All docs for <ref> are up to date.` over the missing, unverified, exempt, incomplete and doc_changed nodes; `--yes`, `--pair`, `--code` and `--all-pairs` over the missing pair raised `sqlite3.IntegrityError: NOT NULL constraint failed: sync_state.code_hash_at_sync` with exit code 1 and nothing on stdout (`beadloom-y1ew`, BDL-UX #399); `--pair` and `--code` turned the doc_changed pair ok and wrote an attested baseline for the exempt, incomplete and ok pairs; and `--all --yes` reached only the stale node and closed `Re-checked after attesting: no pair is still stale.` with the missing pair left. `All docs for <ref> are up to date.` is now printed only when every row of the ref reads ok. A run over one ref prints, after its pair rows, the rows of the ref's own reference documents — the ones `CheckPopulation.references_of` picks from `check_reference_drift`'s rows — through `_reference_line`, and that sentence and `Re-checked after attesting: every row of <ref> reads ok.` need each of them ok too: both were printed over the ref's own document drifted from the surface it watches, whose row no mode of `sync-update <ref>` printed (BDL-UX #447).

Each run closes with one line that states what it did and counts every row after it, as `sync-check`'s closing line counts them and through the same function. A run over one ref names the untracked check's reach as the project's, `untracked check read across the project: …`, because the check reads every source whichever ref the line counts; `--all` counts the project's rows and keeps `untracked check read: …` (BDL-UX #410):

```
Sync update of gone: 0 pair(s) attested, 1 row(s) named and left, 0 attestable pair(s) left unclaimed; after the run: 1 row(s): 0 ok, 0 stale, 1 missing, 0 unverified, 0 exempt, 0 incomplete, 0 doc_changed; untracked check read across the project: …; measured by beadloom …
```

**The scope is the fix for BDL-UX #163 (bead `.85`).** `sync-update <ref> --yes` used to re-baseline every pair the ref owned, so a run that revised one document recorded a claim about its siblings; measured over one epic, 1 pair revised against 27 re-attested, then 13/20, 26/56 and 15/10. The default scope is the stale and unverified pairs -- the ones an attestation can bring current -- except a pair reported `unverified` because a sibling moved. That pair is exactly the one bead `.78` said nobody can revise, and it is left unclaimed with its baseline standing: the attestation of the file that moved carries the node's surface to it, which clears it. This is not cosmetic: `check_sync` corroborates an `index_build` baseline against git instead of trusting it, so a bulk re-attestation used to switch the harder check off for documents nobody had opened. `--pair`, `--code` and `--all-pairs` claim such a pair, because they say somebody read it.

**A narrowed attestation attests the pair it names and no other (BDL-UX #372).** `attest_ref` carries the node's current `symbols_hash` to the pairs outside the scope only when none of the pairs behind it has a symbol move of its own or an unrecorded file surface; otherwise it withholds the carry from all of them, so a pair whose file moved and that nobody named keeps reading `symbols_changed`. Before this, `--pair <doc> --code <file>` turned the document's other pairs ok as well, observed twice on this repository on 2026-10-21; on the monorepo fixture both pairs of `backend/digest.md` read ok and `sync-check` exited 0 after one was attested, and now the other stays stale and `sync-check` exits 2. `Attestation.refreshed` names the pairs the carry moved, and `_report_attestation` prints one population line per document — attested, left as they were, and those given only the node's surface when there are any — and the ref's `Left unclaimed` count of its stale and unverified pairs the run did not claim, whatever it is, with how many of them the carry reached. The rule and the reindex half are in the [sync-check SPEC](features/sync-check/SPEC.md).

**A run names what it did not clear (BDL-069, the RFC's Q1).** After attesting, `_report_left` reads the ref again through `_read_pairs`, or every ref under `--all`, and prints each pair still stale or unverified with why: a reason re-attesting cannot clear prints `content_remedy`, a pair outside the run's scope prints `not claimed by this run` with the `--pair <doc> --code <code>` that attests exactly it, a sibling names the file that moved, and a pair attested and still stale says so. A run after which every row reads ok prints `Re-checked after attesting: every row … reads ok.`; the sentence it replaced said `no pair … is still stale.` beside a missing pair that blocks the Gate (BDL-UX #395). The evidence is first-hand: during BDL-069's scoping `sync-update --yes --all` exited 0 with `Marked 2 ref(s) synced (4 pair(s) total)` over a `missing_modules` staleness, and the operator believed the defect fixed. Every mode exits 0 whatever the verdicts, as it did; the runs over a missing pair that crashed with exit code 1 now exit 0 and name it.

| Argument/Flag | Description |
|---------------|----------|
| `REF_ID` | Optional positional argument; the symbol-pair ref to update, **or** a reference doc's path (e.g. `docs/architecture.md`) to clear its surface drift. Required unless `--all` is used. A reference doc prints its row as `sync-check` prints it, `` [warn] <doc> (surface drift: watches=…; run `beadloom sync-update <doc>`) `` or `[ok] <doc> (watches=…)`, in every mode, and is re-baselined only when its watched surface moved: by `--yes` at once, by the interactive mode after the editor closes. Before BDL-UX #395 `--check` worded the row `[surface drift] <doc> watches …`, and `--yes` and the interactive mode re-baselined the document unasked whether or not it had drifted. |
| `--check` | Report only — never write. Holds for a reference doc's path as well as for a symbol-pair ref: the branch that handles a doc path used to be reached *before* this guard, so `--check` re-baselined the doc it was asked to describe and printed `Re-baselined reference doc <path>` (BDL-UX #189, the shape of #147's mutating `lint`). It now prints the doc's row as `sync-check` prints it, `watches` set and drift status, through the read-only `describe_reference_doc` and the one reference-row formatter `_reference_line` (BDL-UX #395). Over a symbol-pair ref it prints the ref's rows as `sync-check` prints them — the run `sync-check` takes, section requirements included, through the one row formatter `_row_lines` — and a closing line `Sync check of <ref>: N row(s): …` that counts them by verdict and names the instrument, over zero rows for a ref no pair names (BDL-UX #420). Before BDL-UX #394 it printed `[ok]` for a `missing`, `unverified` or `exempt` pair and no row for an `incomplete` document. It exits 0 whatever the verdicts. |
| `--yes` / `-y` | Non-interactive: attest the ref's stale and unverified pairs without an editor or prompt, and name the rest. |
| `--all` | With `--yes`: every ref holding a row that is not ok (for the fixpoint loop), then every reference doc whose surface drifted. Requires `--yes`; mutually exclusive with an explicit `REF_ID`. Each ref is scoped as a bare `--yes` scopes it. Before BDL-UX #395 it selected refs by `stale` alone, so a ref whose only bad pair was missing was never reached, and it counted every reference doc as re-baselined, the undrifted ones included. |
| `--pair DOC_PATH` | Repeatable. Attest this document's stale and unverified pairs -- the operator read it, and that is the grounds; its other pairs are named or have nothing to do. An unknown path is refused with the ref's real document paths, because a typo that selected nothing would print `Nothing to attest`, which reads exactly like a ref that needed no work. |
| `--code CODE_PATH` | Repeatable. Narrow `--pair` to one code file; given alone, claims that file under every document of the ref. Named as a separate axis because a document paired with several code files is a document several agents can be changing at once: measured on the BDL-061 drift branch, `domains/doc-sync/README.md` was stale against one agent's `engine.py` and another's `surface.py` in the same run. The narrowing holds for the verdicts too since BDL-UX #372: a pair of the document left out stays as it was, and the output gives each document's population (`<doc>: 1 of its 2 pair(s) attested, 1 left as they were`). |
| `--all-pairs` | The deliberate whole-ref attestation: claim every stale or unverified pair the ref owns, a sibling's included, which a bare `--yes` leaves to the carry. What an operator who really did read all of it types. Requires `--yes`; mutually exclusive with `--pair`/`--code` and with `--all`. |
| `--project` | Project root (default: current directory). |

### CLI (`beadloom install-hooks`)

```
beadloom install-hooks [--mode {warn,block}] [--remove] [--pre-commit] [--pre-push] [--project DIR]
```

Installs or removes beadloom git hooks. By default installs **both** the pre-commit hook (lighter warn/block check) and the pre-push hook (the authoritative blocking Beadloom Gate). Use `--pre-commit` or `--pre-push` to select one. The `--remove` flag deletes the selected hook(s).

| Flag | Description |
|------|----------|
| `--mode` | Hook mode: `warn` (default) or `block`. In warn mode, violations print warnings but do not block. In block mode, violations exit non-zero and prevent the commit/push. |
| `--remove` | Remove the selected hook(s). |
| `--pre-commit` | Operate on the pre-commit hook only. |
| `--pre-push` | Operate on the pre-push Gate hook only. |
| `--project` | Project root (default: current directory). |

### CLI (`beadloom active-sync`)

```
beadloom active-sync [--epic EPIC] [--check] [--json] [--no-export] [--stage] [--project DIR]
```

Reconcile ACTIVE.md bead-status tables from `bd` (the source of truth). For each epic's ACTIVE.md, rewrites the bead-status table's Status cells to match `bd` (rich coordinator notes are preserved when the state agrees). Default = fix mode (writes + syncs the tracked `.beads/issues.jsonl` via `bd export`); `--check` reports drift without writing (exit 1 on drift).

No-op contract: if `bd` is unavailable OR there is no ACTIVE file with a bead-status table, this exits 0 and writes nothing (a non-flow repo is never affected).

Every run states what it did NOT reconcile, in three lists rather than one. Rows it could not map onto a bead are reported by CELL with the shape that made each unresolvable. Beads the tracker holds under a table's epic are reported by BEAD, split in two: those a row NAMES and this run could not read (the cell is quoted; fix it), and those no row names at all (add a row). The split is BDL-068 S5's review Major 1 — the two were one list, so 38 of the 79 beads reported as carried by no row had a row the same run had already printed as `bead-and-text` or `more-than-one-bead`, and a reader acting on the message would add a row that was already there. No list is ever written into a table.

`--stage` (fix mode) re-stages the corrected content of the paths this commit ALREADY stages and names every path it corrected and did not stage, under a fixed `  withheld: ` line. It never adds a path to a commit: the index at commit time is the set of paths the committer chose, and this command used to override that choice (BDL-UX #207). Under `--stage`, `bd export` runs only when the commit already carries `.beads/issues.jsonl` — a refresh that cannot be committed keeps no tracked artifact honest and dirties a shared working tree instead. The by-hand path (no `--stage`) exports as before.

| Flag | Description |
|------|----------|
| `--epic` | Reconcile only this epic's ACTIVE.md. |
| `--check` | Report drift without writing; exit 1 if any drift, 0 if clean. |
| `--json` | Machine-readable JSON output. |
| `--no-export` | Skip the `bd export` jsonl sync (fix mode only). |
| `--stage` | Re-stage the reconciled ACTIVE.md(s) + the exported jsonl that this commit ALREADY stages (fix mode only). Never adds a path to a commit; the ones it corrected and withheld are named. Best-effort (no git → skip). |
| `--project` | Project root (default: current directory). |

## Testing

Tests: `tests/test_sync_engine.py`, `tests/test_cli_sync_check.py`, `tests/test_cli_sync_update.py`,
`tests/test_source_coverage.py`, `tests/test_doc_coverage.py`,
`tests/integration/doc_sync/test_surface.py`, `tests/test_reference_drift.py`,
`tests/test_cli_reference_drift.py`
