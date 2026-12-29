# Sync Check

The doc-code synchronization engine for the doc-sync domain.

**Source:** `src/beadloom/doc_sync/engine.py`

---

## Specification

### Purpose

Track whether each documentation file is still in sync with the code it
describes, and warn when a high-traffic overview doc may have drifted from a
broad interface surface. Two layers cooperate without interfering:

- **Symbol-pair freshness** pairs a node's `docs:` entries with the source files
  attributed to that node, computes a freshness signal from the code
  `symbols_hash` (plus git state), and reports each pair with one of six
  verdicts — `ok`, `stale`, `missing`, `unverified`, `incomplete`, `exempt`.
- **The declared surface** is checked against the tree, so a doc the graph names
  and the tree does not hold is a failure rather than one less thing to check.
- **Unchecked accounting** names every node that declares a doc but contributes
  no pair, so a green verdict can never be read as "checked" when it means
  "nothing was looked at".
- **Reference surface drift** (BDL-057 Layer 2) watches a few hand-declared
  overview docs against a coarse interface surface and emits an advisory warning
  when the surface changes.

### Symbol-pair freshness

A node's source files are the files whose symbols carry its annotation
(`# beadloom:<kind>=<ref>`) together with the files the node's declared `source`
**owns** that no annotation claims (most-specific-source wins, so a container
never claims a nested node's files). A node that claims nothing by annotation
keeps every file it owns. Pairing on annotations alone left any node whose
annotation is not a comment tree-sitter reads — or which declares only
`source:` — with no pairs at all, kind-independent, and a freshness gate with no
pairs reported "clean" for files it never opened (BDL-UX #146).

**One annotation does not replace a node's other files (`beadloom-oo4m`, BDL-076
K2).** Until K2 the annotated files were taken INSTEAD of the owned ones, so one
`// beadloom:component=` line in one `.vue` file cut the pairs of the site theme
from seventeen to one, and nothing said so. Now an annotated node also keeps a pair for
every owned file that no annotation claims for any node. Boilerplate
(`__init__.py`, `conftest.py`, `__main__.py`) joins only through the
no-annotation fallback, as before. Measured by K2 on this repository: the site's
pairs went from 45 to 64, one per indexed theme file, and the Python pairs from
523 to 526, none removed. The three added (`cli.py`, `graph/rule_engine.py`,
`tui/widgets/domain_list.py`) had lost their pair the same way.

The owned-file fallback reads **`file_index`**, not `code_symbols`
(BDL-061.50). Keyed on symbols, the #146 fallback carried the very blindness it
was written to close: a module holding no top-level `def`/`class` — a pure
re-export facade — has no symbol row, so it was unreachable through BOTH the
annotation path and the fallback. On this repository that module was
`application/graph_reads.py`, 75 lines and fully indexed, and `sync-check`
reported its node as unchecked with the reason `no_indexed_code`, sending the
reader to look for code the index already held (review `.7` MAJOR 3). A file
with no symbol is still a file whose content can change under a doc.

Because a node's owned files are now read from `file_index`, a full `reindex` —
which drops every table first — populates `file_index` **before** it builds
`sync_state`, not at the end of the run. Populated after, the very first build
of a fresh index saw an empty table and produced those pairs only on the SECOND
reindex: a checker whose input arrives after it runs reports clean because there
was nothing there.

`build_sync_state` records the baseline doc and symbol hashes for each pair;
`check_sync` re-reads files from disk to detect changes since the last sync,
independently of reindex, and also runs source-coverage and doc-coverage checks
to catch untracked files and missing module mentions. The source-coverage
backstop (`check_source_coverage`) reads every file the index would read under the
node's source directory, in every extension the index reads and at any depth, from
the disk (BDL-UX #375, below), so a file added since the last reindex is judged as
the reindex will judge it. The doc-coverage check (`missing_modules`) still reads only
the `*.py` stems directly in the source directory. Both read only the files the directory's node, or
a part of it, owns (BDL-UX #347, below). `mark_synced` (and
`mark_synced_by_ref`) re-baselines a pair once its doc is brought up to date.
`check_sync_since` compares against a git ref for diff-based checks.

### An annotated module pairs with one document (BDL-UX #342)

A node that claims nothing by annotation kept every file its source owns, annotated
elsewhere or not, so until `beadloom-kela` a module annotated to one node inside another
node's source directory paired with both nodes' documents. Measured on 2026-10-20 over a
copy of the monorepo fixture: `# beadloom:component=fh-auth` on
`backend/src/file_history/entries.py`, a module inside `file-history`'s source, paired with
`backend/fh-auth.md` and with `backend/file-history.md`.

One owner per file: `build_sync_state` drops from a node's owned files every file an
annotation claims for another node, and `check_source_coverage` does not count such a file
as an untracked file of the directory's node. The claim is the rule of
`infrastructure.file_owner`, which the import edges and `doctor` read as well. An annotation
that names a node whose source holds the file agrees with the directory and claims nothing,
so the domain-and-feature pair (`domain=graph` beside `feature=import-resolver`) moves no
pair. On the fixture the module now pairs with `backend/fh-auth.md` alone and `sync-check`
exits 0. On this repository the 4 claimed files (the `docs-audit` helpers in `doc-sync`'s
source) already paired with `docs-audit` alone, so the pair set is unchanged.

### A file with its own node is not the directory's (BDL-UX #347)

The coverage backstop read the `*.py` directly in a node's source directory from the disk,
and until `beadloom-su66` it counted each one for the directory's node whoever owned it.
Measured on 2026-10-21 over a copy of the monorepo fixture: a node `fh-auth` whose `source:`
is `backend/src/file_history/auth.py`, `part_of` the backend service, made both pairs of
`file-history` `stale (untracked: auth.py)` and `sync-check` exit 2, with the file annotated
`component=fh-auth` and without it. The annotation half of the entry, a file another node
claims by annotation, is #342's.

A file's owner is the rule of `infrastructure.file_owner`: the one node an annotation claims
it for, else the node with the most specific source. A directory node's checks read a file
only when its owner is the node or a node `part_of` it, since a part's files are its
container's to cover, credited by the part's pairs. Both checks ask the one ownership table,
`FileOwnership`, read once per check (`owned_within`), the table the import resolver and
`doctor` read too (`beadloom-swov`). A file outside that scope is not the
directory's untracked file (`check_source_coverage`) and not its missing module
(`check_doc_coverage`), because its own node's document covers it. The second reader is
named because fixing the first alone turned the same file into `missing_modules: auth` on
`file-history`.

The `untracked_files` details name each file's owner, grouped by owner. The owner is the
row's node or a part of it, and a part with no pair of its own is the case where the two
differ: were `fh-auth` `part_of` `file-history` with no document, the row would read
`auth.py (owned by fh-auth); stray.py (owned by file-history)`. On the
fixture `sync-check` now exits 0 over the same 20 pairs, and only the two `file-history`
rows change, `stale` to `ok`. On this repository no row changes, because no pair read
`untracked_files` or `missing_modules` before the change.

### A test file beside the code pairs with no document (BDL-UX #349)

A test beside the code is read by the code scan, so `file_index` holds it as code, and
until `beadloom-fvi6` `build_sync_state` paired it with the node's document like any other
file the node owns. Measured on 2026-10-20 on Beadloom 9.0.0 over a copy of the monorepo
fixture (`tests.beside_code: true`): one line appended to `KpiPanel.spec.ts` made
`frontend/widgets-kpi-panel.md` `stale (hash_changed)` and `sync-check` exit 2, over a
document that does not describe the test.

Such a file is the node's test, not its code. `build_sync_state` gives it no pair, and
`check_source_coverage` does not count it as an untracked file of the node. The test
binding still holds it (`test_files`). On the fixture the surface went from 21 pairs to
19, the same edit read no stale pair, and `sync-check` exited 0.

### A file under a test root is a test wherever the root lies (BDL-UX #366)

`beadloom-fvi6` left a test root declared inside a source pairing as code. This repository
declares `src/beadloom/site_scaffold/e2e` a test root inside the source of
`vitepress-site`, and until `beadloom-ba9w.30` the 54 files under it (33 Playwright specs,
the runner's configuration and 20 helpers under `support/`) were pairs of
`services/vitepress-site.md`. Measured on 2026-10-21 on the S4 code: one line appended to
`card.spec.js` and one to `support/viewer.js` read `stale (hash_changed)` on both and
`sync-check` exited 2.

The owner's ruling of 2026-10-20: a file under a declared test root is a test wherever the
root lies. The population is `repository.read_recorded_tests`, a `RecordedTests` read by
membership (`path in tests`): every file the test index recorded, and every file under the
recorded layout's test roots and build-tool test trees, recorded or not, so a helper no test
pattern matches is a test too. It replaces `get_beside_code_test_files`, whose population
it contains. Three readers leave such a file out of a node: `build_sync_state` gives it no
pair, `check_source_coverage` counts it as no untracked file, and `check_doc_coverage`
does not require the document to name it as a module, so a Python test beside the code no
longer reads `missing_modules` (the finding of `beadloom-js85`).
The same reader answers for the graph: the `edges.from_tests` flag reads it too
(`beadloom-evgb`, BDL-UX #338 with #366), so a helper under such a root is a test for the
edge it derives as it is for the pairs. A database error other than the missing test tables
of an older index raises from the read rather than reading as no test recorded.

On this repository the declared surface went from 851 pairs to 797, all 54 of them
`services/vitepress-site.md` with a file under `src/beadloom/site_scaffold/e2e/`, and
`sync-check` read the non-blocking `declared surface SHRANK` notice naming them until the
ledger was re-recorded. `sync-check` exited 0 before and after, the same two edits read no
stale pair, and the 33 specs are still bound to the 18 `site-*` nodes their `tests:` lists
name. On a copy of the monorepo fixture with a test root declared inside the dashboard
page's source, the surface went from 21 pairs to 19 and an edit under the root read no stale
pair.

### The untracked-file check reads every file the index would read (BDL-UX #375)

Until `beadloom-m9b6` the disk half of the coverage backstop listed the `*.py` directly in a
node's source directory and nothing else. Measured on 2026-10-21 on Beadloom 9.0.0 over a
copy of the monorepo fixture: a committed `frontend/src/entities/metric/model/format.ts` and
a committed `backend/src/digest/render/plain.py`, with no reindex, read rc 0 over 22 rows,
and neither file was in any row. `reindex --full` then read 24 rows, both files paired. The
Gate reindexes first and hid it, and a plain `sync-check` did not.

The owner's ruling of 2026-10-21: the check reads every file the index would read, in every
extension the index reads, at any depth under the node's source. The extensions and the walk
are the index's own, `infrastructure.scan_paths.CODE_EXTENSIONS` and `scan_code_files`, the
walk that fills `file_index`, so the check keeps no second list to fall behind the index. A
source outside every scan path reads nothing, as the index reads nothing there. Whose file it
is follows #347, and a `part_of` child's files stay in its container's scope, so a part's new
file also marks its container's document. Tests are left out by #349 and #366, and a test
added beside the code since the last reindex is left out by the recorded layout's patterns,
because the next reindex records it as a test (`RecordedTests`, through
`infrastructure.path_patterns`).

The check states what it read. Each `untracked_files` row's details end with the clause
`read N file(s) under <source>, K extension(s), depth unlimited`, and the closing line and
the `--json` summary state the run's population:

```
Sync check: 23 row(s): 14 ok, 6 stale, 0 missing, 0 unverified, 0 exempt, 3 incomplete; untracked check read: 23 file(s) under 11 source(s), 20 extension(s), depth unlimited; measured by beadloom <version> from <import path>
```

That is the fixture after the two commits and before any reindex: rc 2, six rows stale on
`untracked_files` over four documents (the digest's two pairs, the metric entity's two, the
backend README's pair, and one row for the frontend README, which has no pair of its own).
After `reindex --full` the same 23 files are read, both files are paired, and the run reads
rc 0 over 24 rows. A test committed beside the metric model with no reindex reads rc 0.
On this repository no row read `untracked_files` before or after, and the run reads 592
files under 55 sources. The two modules the change adds give four pairs, 805 rows to 809.

### One run reads once, and publishes its rows in one shape (`beadloom-j93v`)

The pbi2 review of `beadloom-m9b6` found three things about how a run reports what it read.
All three were measured on 2026-10-22 at `a5a81ed8` over a node with two pairs and a
TypeScript file written under its source with no reindex.

The population was a second walk. `check_sync` read the files under each source once for
the verdict, and `untracked_reach` read them again for the closing line, so one `sync-check`
walked the scan paths twice and `beadloom ci` walked them once in its sync-check step and once
more in its doctor step. `run_sync_check` now returns the run as a `SyncRun`, its rows and the
`SourceRead`s its untracked-file check judged, and the closing line, `summary.untracked_check`
and the Gate's doctor step read those. One `sync-check` walks once, and so does one
`beadloom ci` across both steps; `beadloom doctor` on its own walks once, as before. Over a
synthetic tree of 50,402 files, most under a `node_modules` folder, one walk took 1.24-1.26 s:
`sync-check` went from 2.87 s to 1.60-1.63 s and `ci --no-reindex` from 3.57 s to
2.33-2.35 s. On this repository the walk reads 592 files in 0.037 s, and `sync-check` read
1.72-1.78 s before and 1.65-1.69 s after, which is inside the run-to-run spread.

The MCP `sync_check` tool returned the engine's rows unchanged. Its rows carried `untracked`
and `unread`, the engine's channels to the remedy, beside the seven keys `sync-check --json`
gives a pair. Both surfaces now publish a row through one key selection,
`doc_sync.sync_rows.public_row`: `status`, `ref_id`, `doc_path`, `code_path`, `reason` and
`baseline`, then `details` on a row that has any, with `baseline` left out under `--since`.
Neither internal key was in a released version.

The human output printed what was read on every pair, after the `untracked:` label:

```
  [stale] widgets: widgets.md <-> src/widgets/alpha.py (untracked: panel.ts (owned by widgets); read 3 file(s) under src/widgets/, 20 extension(s), depth unlimited)
  [stale] widgets: widgets.md <-> src/widgets/beta.py (untracked: panel.ts (owned by widgets); read 3 file(s) under src/widgets/, 20 extension(s), depth unlimited)
```

The label covered a sentence about the files read, as though they were the files untracked.
The pair lines now carry the files alone, and the sentence prints once per node, after the
node's last `untracked_files` pair:

```
  [stale] widgets: widgets.md <-> src/widgets/alpha.py (untracked: panel.ts (owned by widgets))
  [stale] widgets: widgets.md <-> src/widgets/beta.py (untracked: panel.ts (owned by widgets))
    widgets: the untracked check read 3 file(s) under src/widgets/, 20 extension(s), depth unlimited
```

The `--json` details keep the sentence, because a JSON row is read on its own.

### The seven verdicts — unverifiable is not clean

`ok` and `stale` are outcomes of a comparison that HAPPENED. `missing` and
`unverified` are states in which the checker cannot know, and they exist because
they used to print `ok`. `incomplete` and `exempt` were added later and each
answers a different question again — the document's SHAPE, and a freshness
exemption the project DECLARED. `doc_changed` (BDL-UX #392, below) is a comparison
that happened and found the document moved after the code:

| Verdict | Reason | Meaning | Exit |
|---|---|---|---|
| `ok` | `ok` | compared against a baseline and unchanged | 0 |
| `stale` | `hash_changed`, `symbols_changed`, `hash_changed_since_head`, `untracked_files`, `missing_modules` | compared and drifted | 2 |
| `missing` | `doc_missing`, `code_missing`, `declared_doc_missing` | the thing to check is not there | 2 |
| `unverified` | `no_baseline`, `sibling_symbols_changed` | there was nothing to compare against, or nothing this pair can settle | 0, reported by name |
| `incomplete` | `missing_sections`, `section_not_in_use` | the document is current and does not carry the shape its kind requires | 0, reported by name |
| `exempt` | `working_space` | the document is in the WORKING space and is exempt from freshness by declaration | 0, reported by name and counted |
| `doc_changed` | `doc_changed` | the document changed after the index was built, beside code that did not move; `beadloom reindex` records it | 0, reported by name and counted |

Every result also carries `baseline` — `index`, `git:HEAD` or `none` — so a green
result says what it was green against (BDL-UX #175).

`missing` blocks. Deleting a document was the cheapest way to satisfy a gate
whose whole promise is that docs stay current: the pair simply stopped existing
and every count still read fresh (BDL-UX #174, measured `275 → 269 pair(s)
fresh`, `beadloom ci` exit 0). The pair-level check catches a doc deleted since
the last index; `declared_doc_missing` catches it after a reindex, because the
declaration lives in the committed graph YAML and a deleted file cannot remove
it.

`unverified` does not block, and is never counted as fresh. `beadloom ci` prints
the sync-check step as **WARN** with the count, rather than `PASS`.

The human output closes on the seven verdicts counted, zero included, and names the beadloom
that counted them (BDL-UX #374). Since BDL-UX #375 it also states what the untracked-file
check read, a clause the `--since` mode omits because it runs no such check:

```
Sync check: N row(s): a ok, b stale, c missing, d unverified, e exempt, f incomplete, g doc_changed; untracked check read: F file(s) under S source(s), K extension(s), depth unlimited; measured by beadloom <version> from <import path>
```

The untracked-file check reads every source of the project in one run, whichever rows a line
counts. So a line that counts one ref's rows states the same reach as the project's,
`untracked check read across the project: F file(s) under S source(s), …` (BDL-UX #410, the
wording rule of #181 and #187). Those lines are `sync-update <ref> --check`'s, the closing line
of every attesting mode of `sync-update <ref>`, and the MCP `mark_synced` tool's `summary`.
Before, they read `untracked check read: …` beside one ref's count, and a reader took the
project's reach as the ref's. `sync-update --all`'s closing line counts the project's rows and
keeps `untracked check read: …`.

`sync-check --ref` and `--staged` narrow the rows its line counts and not the reach the check
read, so since BDL-UX #412 a narrowed `sync-check` line names its rows in its lead and labels
the reach the same way: `Sync check of <ref>`, the lead `sync-update <ref> --check` prints,
`Sync check of the staged pairs` (the pairs this commit stages either side of), or
`Sync check of the staged pairs of <ref>` for both flags. One object,
`application.ref_attestation.CheckPopulation`, gives the lead, the `narrowed` flag
`population_line` labels the clause by, and the `--json` token, so the words and the field
cannot name two populations. Measured at `95552230` over the every-verdict fixture, before:

```
Sync check: 1 row(s): 0 ok, 0 stale, 1 missing, 0 unverified, 0 exempt, 0 incomplete, 0 doc_changed; untracked check read: 6 file(s) under 7 source(s), 20 extension(s), depth unlimited; measured by beadloom …
```

and after, for `sync-check --ref gone`:

```
Sync check of gone: 1 row(s): 0 ok, 0 stale, 1 missing, 0 unverified, 0 exempt, 0 incomplete, 0 doc_changed; untracked check read across the project: 6 file(s) under 7 source(s), 20 extension(s), depth unlimited; measured by beadloom …
```

In stored-baseline mode, `summary.scope` describes the filters applied to the
rows counted by `summary.total` (BDL-UX #412, #439). Both keys are always present.
The project-wide counts in `untracked_check` and `declared_docs` keep their reach.

| Filters | `summary.scope` |
|---|---|
| Whole project | `{"ref": null, "staged": false}` |
| `--ref moved` | `{"ref": "moved", "staged": false}` |
| `--staged` | `{"ref": null, "staged": true}` |
| `--ref moved --staged` | `{"ref": "moved", "staged": true}` |

The staged examples assume Git answered. An empty index selection still gives
`staged: true`, even when no pair matches. If Git cannot report staged paths,
`commit_scope` reads `not_narrowed` and `scope.staged` is false. Any ref filter
remains in effect. The ref is the original ID, even when it contains punctuation.

`--since` omits `summary.scope` and runs no untracked-file check. Its human lead
still names the rows it counts. The whole-project line keeps its original wording.

A narrowed run that matched no pair prints the same line over zero rows (BDL-UX #420). The
sentence `No sync pairs found` belongs to the project's population alone: it is printed only
when the run is not narrowed and has no pair, no reference document and no unchecked node to
print. Before, a narrowed run printed it on the same condition, so over a project that declares
no reference document `--ref NOPE` named neither the ref nor the staging, while over a project
that declares one the same flag printed the counted lead. Measured at `73564924` over a git
copy of the every-verdict fixture, before:

```
No sync pairs found; measured by beadloom …
```

and after, for `sync-check --ref NOPE`:

```
  [warn] declared surface not recorded — run `beadloom sync-check --record-surface` to record it, so a future run can tell when the surface shrinks
Sync check of NOPE: 0 row(s): 0 ok, 0 stale, 0 missing, 0 unverified, 0 exempt, 0 incomplete, 0 doc_changed; untracked check read across the project: 6 file(s) under 7 source(s), 20 extension(s), depth unlimited; measured by beadloom …
```

`--ref NOPE --staged`, `--ref gone --staged` and a `--staged` run with nothing staged are led
`Sync check of the staged pairs of NOPE`, `… of gone` and `Sync check of the staged pairs`. The
`[warn]` line about the declared surface is the one a narrowed run over pairs prints. The whole
project's sentence over a project with no pair, and a `--staged` run git cannot answer, which
narrows nothing, keep `No sync pairs found; measured by …` byte for byte. `--json` and
`--report` were already counted over zero rows and are unchanged.

The closing line is the `--json` `summary` in words; until then
the output listed rows and printed no verdict line of its own, so it had nowhere to name its
instrument. `--json` carries the same instrument under `instrument`, `{version, path,
mismatch}`, in both the stored-baseline and the `--since` mode, and `--report` ends on an
italic `Doc sync report; measured by …` line. When `.venv/bin/beadloom` beside the project
root imports another copy than the running one, one `Instrument mismatch: …` line goes to
stderr first. No exit code moves on either.

### Every declared entry the count holds has a row or a name (BDL-UX #455)

`summary.declared_docs` counts every `docs:` entry of the graph, the refused ones among them
(BDL-UX #449). Until BDL-UX #455 an entry no row showed was counted and named nowhere.
Measured at `af7019d6`: node `added` declaring `[../NOTES.md, README.md]` printed
`[missing] added: docs/README.md`, the closing line `2 row(s)` and `declared_docs: 3`; node
`added` declaring `[x.txt]`, with `docs/x.txt` on disk, printed `1 row(s)` and
`declared_docs: 2`. The owner ruled on 2026-10-25 that a `docs:` entry is never dropped
silently and the counts add up, and on 2026-10-27 that the ruling covers `sync-check`: a
number the reader cannot reconcile with the rows under it is a false number.

So `sync-check` names every declared entry no row shows, with one of three reasons, each a
token and its words:

- `refused_outside_docs_dir` — `refused: outside <docs_dir>/`, carrying the configured docs
  directory's name. The reindex refused the entry (BDL-UX #449). The refusals are read from
  the `refused_docs` table through `read_refused_docs`, and the words are
  `RefusedDoc.reason`, the ones `RefusedDoc.bracket` puts in brackets for `doctor`, so the
  refusal has one rule and one wording.
- `not_a_document_type` — `not a document type the index reads`. The entry resolves inside
  the docs directory and is on disk, and it matches no `doc_indexer.DOCUMENT_PATTERN`
  (`*.md`), the files the index reads as documents.
- `not_indexed` — `` on disk, not read by the last reindex; run `beadloom reindex` ``. The
  entry is a `*.md` document the index holds no row for, because it was written after the
  last reindex.

A refused entry is named as the graph wrote it, an accepted one project-relative. A declared
document absent from the disk keeps its `missing` row and is not named again. The three
outputs name the same entries in the same words:

```
  [warn] added: ../NOTES.md (refused: outside docs/)
  [warn] added: docs/x.txt (not a document type the index reads)
```

- The human output prints one `[warn]` line per entry after the unchecked nodes' lines, and
  `No sync pairs found` is printed only when there is no such line either.
- `--json`, in the stored-baseline mode, carries `summary.refused_docs` beside
  `summary.declared_docs`, and a top-level `declared_without_row` list of
  `{ref_id, entry, reason, why}` after `unchecked`.
- `--report` names the entries under `### Declared documents no row shows`, in a fenced block
  holding the human lines, after the pair sections. An entry is not known to be current, so
  it withholds the whole project's closing sentence, as an unchecked node does, and under
  `--ref` the ref's own sentence. Under `--staged` the entries are no staged pair's, and the
  sentence is judged without them, as it is without the unchecked nodes.

A named entry is not a row: the closing line's count is unchanged, and so is every exit code.
Over an unnarrowed run, `declared_docs` is the documents the pair and unchecked rows show plus
the entries `declared_without_row` names; a test holds the identity over both measured shapes
and over this repository. `declared_docs` and `refused_docs` are the project's under every
narrowing, as `declared_docs` always was. `--ref` names only its own ref's entries, and
`--staged` names the project's, as it does the unchecked nodes. `--since` names none and its
JSON shape is unchanged, because that mode runs no declared-surface check. `--porcelain` is
unchanged: it is the five-column record a hook parses, and it prints no count.

### The Markdown report counts every verdict and names the rows it counts (BDL-UX #419)

`sync-check --report` prints the same rows as the human output, as Markdown for a CI comment or
a step summary. Its status table counted `ok` and `stale`, and `doc_changed` when there was one,
and it closed `All documentation is up to date.` whenever no row was stale. Measured at
`4c78afcc` over the every-verdict fixture: the whole project's eight rows (2 ok, 1 stale,
1 missing, 1 unverified, 1 exempt, 1 incomplete, 1 doc_changed) printed a table of OK 2,
Stale 1 and `Document changed after the index` 1, so four rows were invisible.
`--report --ref gone`, one missing pair, printed OK 0 and Stale 0, closed
`All documentation is up to date.` and exited 2. The heading
`## Beadloom Doc Sync Report` named neither the ref nor the staging.

The report follows the #395 ruling, as `sync-update` does:

- **The table counts every verdict the run can give, worst first, zero included.** The order
  is `VERDICTS_WORST_FIRST`, the one the portal's badge ranks a document's rows by: `missing`,
  `stale`, `incomplete`, `unchecked`, `unverified`, `doc_changed`, `exempt`, `ok`. Each row is
  labelled with the token the closing line and `--json` count it under. `unchecked` counts
  nodes, the ones that declare a document and contribute no pair, and the line under the table
  says so. #442 wrote it `` … the other verdicts count the N row(s) the check judged. ``;
  since BDL-UX #461 and #465 it reads `` `unchecked` counts the nodes that declare a document and contribute no pair; the other verdicts count the N row(s) the check read. ``
  and names the `unverified` and the `exempt` rows apart from the judged ones when there are
  any. What 'judged' covers is stated once, in the section on the note below.
  Under `--since` the table counts `stale` and `ok` alone (`SINCE_VERDICTS`), because that
  mode compares the code and the document at a git ref with the tree and judges no section, no
  exemption, no baseline and no node without a pair.
- **Every row that needs attention is named under its verdict.** A stale pair is a row of the
  `### Stale Pairs` table, with the closing instructions it always had. A `missing`,
  `incomplete`, `unchecked`, `unverified` or `doc_changed` row is named under a heading of its
  verdict, `` ### `missing` rows ``, in a fenced block that holds the line the human output
  prints for it. The lines come from `_row_line` and `_unchecked_line`, the functions the human
  output prints them through, so the two shapes cannot word one row differently. The fence is
  longer than any run of backticks inside it, so the block holds the line byte for byte. An
  `ok` or `exempt` row is counted and not listed.
- **`All documentation is up to date.` is printed only over at least one row, every one `ok`,
  and no `unchecked` node.** A report over no row has measured nothing, and a node that
  contributes no pair was not checked. Since BDL-UX #425 every reference row must read `ok`
  too; see the next section. That is the whole project's sentence: since BDL-UX #442 a
  narrowed report's sentence names its rows and is judged over its own pair rows, and since
  BDL-UX #445 over the reference documents that are documents of those rows; see the section
  on it below. #419 let an `exempt` row earn the sentence as well. Since BDL-UX #450 an
  `exempt` row is one the check did not judge: it still withholds no sentence, and the report
  names it as not judged instead of calling it up to date; see the section on it below.
- **The heading names the rows the report counts**, with `CheckPopulation.of_clause`, the
  words the closing line's lead carries after `Sync check`:
  `## Beadloom Doc Sync Report of gone`, `## Beadloom Doc Sync Report of the staged pairs` and
  `## Beadloom Doc Sync Report of the staged pairs of moved`. The whole project's heading is
  `## Beadloom Doc Sync Report`, as it was, and so is its `### Stale Pairs` section; a scenario
  holds both to the words they printed before the change.

The same fixture after the change: the whole project's table reads `missing` 1, `stale` 1,
`incomplete` 1, `unchecked` 0, `unverified` 1, `doc_changed` 1, `exempt` 1, `ok` 2, with a
section for each of the five rows that needs attention and no `up to date` sentence.
`--report --ref gone` is headed `## Beadloom Doc Sync Report of gone`, counts `missing` 1 and
every other verdict 0, names the pair under `` ### `missing` rows `` and prints no `up to date`
sentence. No exit code moves. Under `--staged` the `unchecked` row counts the nodes the human
output names, which are the project's; whether a narrowed run narrows them is BDL-UX #421.

### The Markdown report carries the reference documents (BDL-UX #425)

The human output prints two populations: the pair rows, then the rows `check_reference_drift`
produces for the reference documents. `--report` read the first and not the second. Measured
at `35ad654d` over a project with one `ok` pair and two reference documents, `docs/overview.md`
watching `graph` and `docs/commands.md` watching `cli`, after a node was added to the graph:
the plain run printed `[ok] docs/commands.md (watches=cli)` and
`[warn] docs/overview.md (surface drift: watches=graph; …)`, and `--json` counted
`surface_drift: 1`, while the report printed the pair table and closed
`All documentation is up to date.` with no reference row anywhere in it.

The report follows #419's rule over the second population:

- **A second table counts the reference rows, worst first, zero included**, under a line that
  names the population: `The project's N reference document(s), each compared with the surface it watches:`
  and the columns `| Reference status | Count |`. The order is
  `REFERENCE_VERDICTS_WORST_FIRST`, `surface_drift` then `ok`, the tokens `--json` names in
  `references`. The table stands under the pair table and its note. It is a table of its own
  because a reference document is not a pair, so one total over both would count two
  populations. The rows are the project's under `--ref` and `--staged` as well, as in the
  human output; whether a narrowed run narrows them is BDL-UX #421.
- **A drifted reference document is named under `` ### `surface_drift` rows ``**, after the
  pair sections, in a fenced block holding the line the human output prints for it. The line
  comes from `_reference_line`, the function `sync-check` and `sync-update` print the row
  through. An `ok` reference document is counted and not listed.
- **`All documentation is up to date.` needs every reference row `ok`**, on top of #419's
  condition, which still requires at least one pair row. That sentence is the whole project's:
  a narrowed report's sentence is judged over its own pair rows (BDL-UX #442) and the
  reference documents of those rows (BDL-UX #445).
- **A project with no reference document gets #419's report byte for byte**, with no table and
  no line about reference documents. `--since` evaluates no reference document, so its report
  counts none, as its human output prints none.

The same fixture after the change: the reference table reads `surface_drift` 1 and `ok` 1, the
drifted document is named under `` ### `surface_drift` rows ``, and no `up to date` sentence is
printed. The human output and `--json` are unchanged, and no exit code moves: surface drift is
a warning.

### A narrowed report says up to date of the rows it counts (BDL-UX #442)

A narrowed report names its rows in its heading, and its closing sentence named none. Measured
at `cd214c6d` over a git copy of the every-verdict fixture: `--report --ref steady` was headed
`## Beadloom Doc Sync Report of steady`, counted `ok` 1 and closed
`All documentation is up to date.` with exit code 0, while `sync-check` over the whole project
exited 2 over a missing and a stale pair. With the steady node's document staged, `--staged`
and `--ref steady --staged` closed with the same sentence. Over the reference-bearing fixture,
`--report --ref steady` withheld the sentence although steady's one row was ok, because the
project's `docs/overview.md` had drifted. One sentence was decided by the ref's pair rows and
the project's reference rows, and it named neither.

- **The sentence names its rows with `CheckPopulation.of_clause`**, the words the heading
  carries after the report's title: `All documentation of <ref> is up to date.`,
  `All documentation of the staged pairs is up to date.` and
  `All documentation of the staged pairs of <ref> is up to date.`. The whole project's
  sentence is `All documentation is up to date.`, as it was.
- **A narrowed sentence is judged over the narrowed pair rows:** at least one row, every one
  `ok` or `exempt`, the `exempt` ones named as not judged since BDL-UX #450. The reference
  table is the project's under every narrowing, and the report counts it under the line that
  calls it the project's (#425; ruling 5 on #421).
  Under `--staged` the `unchecked` nodes are the project's as well. A reference document that
  is the document of none of the narrowed rows, and those `unchecked` nodes, do not decide a
  sentence about other rows. Since BDL-UX #445 a reference document that is the document of
  one of them does; see below. A ref's own `unchecked` node contributes no pair, so a ref that
  has one has no pair row to call up to date.
- **The whole project's sentence keeps its condition:** at least one pair row, every one `ok`
  or `exempt`, no `unchecked` node, and every reference row `ok`. Since BDL-UX #450 the
  `exempt` ones are named as not judged.

**A reference document of the report's own rows belongs to them (BDL-UX #445).** A document
the graph declares for a node can carry a `watches` line as well, and then it is a reference
document too: `_discover_reference_docs` reads every `*.md` under the docs directory. Measured
at `9b11e922` by the coordinator and at `73b85df4` by `beadloom-f4ij`, over a git copy of the
reference-bearing fixture whose `docs/steady.md`, the document of node `steady`, was given the
line `<!-- beadloom:watches=graph -->`, baselined, and then drifted by a node added to the
graph: `--report --ref steady` named `[warn] docs/steady.md (surface drift: …)` under
`` ### `surface_drift` rows `` and closed `All documentation of steady is up to date.`, exit
code 0. With that document staged, `--staged` and `--ref steady --staged` closed with the same
sentence of the staged pairs beside the same row.

- **The rows a narrowed sentence speaks of include the reference documents of its own pair
  rows.** `check_reference_drift` names, on every reference row, the node whose document it is
  (`declared_by`, read from the `declared_docs` the reindex caches from the graph's `docs:`
  lists) and the document as that node's pair rows spell it (`pair_doc_path`), both `None`
  for a document no node declares. `CheckPopulation.references_of` is the one rule: the whole
  project speaks of every reference row, and a narrowed population of a reference row whose
  `(declared_by, pair_doc_path)` is the `(ref_id, doc_path)` of one of its pair rows. Under
  `--ref` that is a document the ref declares; under `--staged` it is the document of a staged
  pair, whichever side of the pair the commit stages.
- **Such a row must read `ok` for the narrowed sentence**, as the project's reference rows must
  for the whole project's.
- **The report names those rows under the project's reference table**, each with its verdict,
  in one line built from `CheckPopulation.of_clause`:
  ``1 of the 3 is a document of steady: `docs/steady.md` (surface_drift).``, or
  `2 of the 4 are documents of …` for more than one. The project's table and its count stay
  as they were, and the drifted document is still named under `` ### `surface_drift` rows ``.
- **A reference document of none of the narrowed rows still decides the whole project's
  sentence only.** `docs/overview.md`, which no node declares, drifted beside
  `docs/steady.md` baselined: `--report --ref steady` names `docs/steady.md (ok)` under the
  table and closes `All documentation of steady is up to date.`.
- **The whole project's report, the plain run, `--porcelain` and `--json` are unchanged**: the
  `--json` reference rows carry the five keys they carried, and the plain run prints no
  up-to-date sentence. No exit code moves.

The same fixtures after the change: the four narrowed reports with `docs/steady.md` drifted —
`--ref steady` over the committed and the staged copy, `--staged`, `--ref steady --staged` —
gain the line under the reference table and lose the sentence; every other report measured,
the every-verdict fixture's ten and the plain reference fixture's five included, is the one
printed before, byte for byte.

`sync-update <ref>`'s interactive run closes with a sentence of its own,
`All docs for <ref> are up to date.`, printed only when every row of the ref reads `ok`
(#395). The two rules differed on an `exempt` row, which the report called up to date (#419)
and the interactive run did not. Since BDL-UX #450 they are one rule: neither says 'up to
date' of an `exempt` row.

**`sync-update <ref>` prints and judges the same reference rows (BDL-UX #447).** Measured at
`e0ded298` by the coordinator and at `2f99ca11` by `beadloom-m0eg`, over the same git copy
with `docs/steady.md` drifted: `sync-check --ref steady` printed
`[warn] docs/steady.md (surface drift: …)`, while `sync-update steady` with its standard input
closed printed the `[ok]` pair row, `All docs for steady are up to date.` and its closing
line, exit code 0, and no row for that document. `sync-update steady --check`, `--yes`,
`--pair` and `--all-pairs` printed no row for it either.

- **Every single-ref mode prints the ref's reference rows after its pair rows**, the ones
  `CheckPopulation.references_of` picks for the ref, read by `check_reference_drift` and
  printed through `_reference_line`, the line `sync-check --ref` prints for them. The
  reference documents of no row of the ref are the project's, and `sync-update <ref>` neither
  prints nor reads them. `sync-update --all --yes` prints the project's drifted ones once,
  after every ref, as it did.
- **`All docs for <ref> are up to date.` needs each of those rows `ok`**, on top of #395's
  every pair row `ok`; an `exempt` pair row still withholds it. So does
  `Re-checked after attesting: every row of <ref> reads ok.`: measured at `2f99ca11` over the
  same copy with steady's code given a new symbol, `sync-update steady --yes` attested the
  stale pair and printed that sentence over the drifted document. When a sentence is
  withheld, the drifted row names the command that clears it,
  `beadloom sync-update docs/steady.md`; no sentence is added. Attesting a pair does not
  re-baseline the document, as before.

The same copies after the change: over the drifted document the five single-ref runs —
interactive, `--check`, `--yes`, `--yes --pair steady.md`, `--yes --all-pairs` — gain the
`[warn]` row after the pair row, and the interactive run loses the sentence. After
`sync-update docs/steady.md --yes` the same five gain `[ok] docs/steady.md (watches=graph)`,
the interactive run closes `All docs for steady are up to date.`, and `docs/overview.md`,
which no node declares, prints in none of them. Every `sync-check` form,
`sync-update --all --yes`, `sync-update <document> --check`, and every run over the
every-verdict and the plain reference fixture are the ones printed before, byte for byte. No
exit code moves.

The same fixtures after the change: `--report --ref steady` over the every-verdict fixture
closes `All documentation of steady is up to date.`, exit code 0, and the whole project still
exits 2. Over the reference-bearing fixture it closes with the same sentence, after the
project's reference table and the drifted document under `` ### `surface_drift` rows ``. The
whole project's report over the reference-bearing fixture is unchanged byte for byte. Over the
every-verdict fixture one line moved, in every report with a stale pair: the re-attest
instruction under `### Stale Pairs` is followed by one blank line, not two. The human output,
`--porcelain` and `--json` are unchanged, and no exit code moves.

### The report says up to date only of the rows it judged (BDL-UX #450, #440)

An `exempt` row is a row the check did not judge: `sync-check` prints it as
`[exempt] … (not checked: …)`. The report called it up to date. Measured at `2f99ca11` by the
coordinator and at `ee6b229c` by `beadloom-tek4`, over the every-verdict fixture:
`--report --ref excused` counted `exempt` 1 and `ok` 0 and closed
`All documentation of excused is up to date.`, exit code 0, while `sync-update excused` named
the same row `exempt from freshness by declaration, so there is nothing to attest` and said no
'up to date'. A whole project of one `ok` and one `exempt` row closed
`All documentation is up to date.`, and so did `--staged` over those two pairs, with
`of the staged pairs`. A report over no pair row at all — `--ref gone` after a reindex has
retired the pair of the gone code file, `--ref` of a node the graph does not hold, an empty
`--staged` — ended with its zero-count table and said nothing in place of the sentence it
withheld (BDL-UX #440).

The owner's ruling of 2026-10-25: 'up to date' is said only of the `ok` rows, and never of an
`exempt` row; the report states what it did not judge; one rule across `sync-check --report`
and `sync-update`. What 'judged' covers is stated once, in the section on the note below.

- **The report closes with one of four sentences, each naming its rows** with
  `CheckPopulation.of_clause`:
  - every pair row `ok`: `All documentation{of_clause} is up to date.`, as before;
  - `ok` rows beside `exempt` ones:
    `All judged documentation{of_clause} is up to date; N row(s) exempt by declaration, not judged.`;
  - `exempt` rows alone, so no pair was judged:
    `No pair judged{of_clause}; N row(s) exempt by declaration, not judged.`;
  - no pair row at all: `No pair read{of_clause}; nothing judged.`, beside an `unchecked` node
    as well, which contributes no pair.
- **The conditions that withhold the sentence are #419's, #425's, #442's and #445's,
  unchanged.** A pair row that needs attention, a reference row the sentence speaks of that is
  not `ok`, and on the whole project's sentence an `unchecked` node withhold every one of the
  three sentences over pair rows. A report over no pair row and a reference row the sentence
  speaks of prints no sentence: a reference row is a verdict the check reached, so 'nothing
  judged' would be false there.
- **One object decides it.** `ClosingSentence` in the sync-check command module is built by
  `ClosingSentence.over` from the pair rows, the reference rows `CheckPopulation.references_of`
  picks and the `CheckPopulation` that names them; `text` is the report's sentence.
  `sync-update <ref>` asks the same object `every_row_ok` before it prints
  `All docs for <ref> are up to date.` and `Re-checked after attesting: every row of <ref> reads ok.`,
  so an `exempt` row withholds those sentences, as #395 ruled.

The same fixtures after the change: `--report --ref excused` closes
`No pair judged of excused; 1 row(s) exempt by declaration, not judged.`; the whole project of
one `ok` and one `exempt` row closes
`All judged documentation is up to date; 1 row(s) exempt by declaration, not judged.`, and
`--staged` over those two pairs closes the same sentence `of the staged pairs`;
`--report --ref gone` after the reindex closes `No pair read of gone; nothing judged.`,
`--ref NOPE` closes `No pair read of NOPE; nothing judged.`, and an empty `--staged` closes
`No pair read of the staged pairs; nothing judged.`. `--report --ref steady` closes
`All documentation of steady is up to date.`, and the every-verdict fixture's whole-project
report is the one printed before, byte for byte. `sync-update`'s output, the plain run,
`--porcelain` and `--json` are unchanged, and no exit code moves. The note under the status
table kept #442's words here and called the `exempt` rows judged; BDL-UX #461 moved it, in the
next section.

### The report's note counts the rows the check read (BDL-UX #461, #465)

The note under the status table counted every pair row as judged. Measured at `064aba91` by
`beadloom-b4ql` over a project of one `ok` and one `exempt` row, the whole-project report
printed
`` `unchecked` counts the nodes that declare a document and contribute no pair; the other verdicts count the 2 row(s) the check judged. ``
and, two lines below,
`All judged documentation is up to date; 1 row(s) exempt by declaration, not judged.`: one
page said 'judged' of two rows and 'not judged' of one of them. `--staged` over those two pairs
printed the same note above the staged sentence, and `--report --ref excused` printed
`the 1 row(s) the check judged` above `No pair judged of excused`.

The owner's ruling of 2026-10-25 was then read as 'judged' being said of the `ok` rows only, and
the note counted what the check read and named the judged and the `exempt` rows apart.

The same fixtures after #461's change: the whole project of one `ok` and one `exempt` row and
`--staged` over those two pairs print
`the other verdicts count the 2 row(s) the check read: 1 judged, 1 exempt by declaration.` above
their unchanged sentences; `--report --ref excused` prints
`the 1 row(s) the check read: 0 judged, 1 exempt by declaration.`; the every-verdict fixture's
whole-project report prints `the 8 row(s) the check read: 7 judged, 1 exempt by declaration.`
and moves by that line alone. `--report --ref steady`, `--ref NOPE` and a project of `ok` rows
alone print the note they printed before. The closing sentences, `sync-update`, the plain run,
`--porcelain` and `--json` are unchanged, and no exit code moves.

`beadloom-d5i5`'s third review pass found the note counting a row the check did not verify,
and this page, before this change, stating 'judged' two ways: of the `ok` rows only, and four
lines below of `stale`, `missing` and every other verdict the check reached. Measured at
`6b62889c` by the review and at `0a5324a8` by `beadloom-x1dl` over the every-verdict fixture,
the whole-project report printed
`the other verdicts count the 8 row(s) the check read: 7 judged, 1 exempt by declaration.`
while its table named
`[not verified] unsure: unsure.md <-> src/unsure/unsure.py (not checked: no baseline — the index was rebuilt and git could not supply one)`,
and `--report --ref unsure` printed `the other verdicts count the 1 row(s) the check judged.`
over that one row, exit code 0. On this repository the report printed
`the other verdicts count the 829 row(s) the check judged.` over 825 `ok` and 4 `incomplete`
rows.

**What 'judged' covers (BDL-UX #465).** This paragraph is the rule's one statement; the note,
the closing sentences, their tests and their goldens follow it. A row is judged when the check
reached a verdict on it: `ok`, `stale`, `missing`, `incomplete` or `doc_changed`. An
`unverified` row has no baseline to be compared with and an `exempt` row is excused by
declaration, so neither is judged: each is named apart, the first as `not verified`, the row
line's own marker, and the second as `exempt by declaration`. 'Read' is the population, every
pair row the run counted whatever its verdict. 'Up to date' is said only when every judged row
is `ok`. The rulings, in order: 2026-10-25 (BDL-UX #450), 'up to date' is said of the `ok`
rows only and never of an `exempt` row; 2026-10-26 (BDL-UX #465, option (a)), 'judged' covers
every row with a verdict, and the `unverified` and the `exempt` rows are named apart, never
counted as judged; 2026-10-27 (question 6, #461's variant B), the note says 'read' over every
population.

- **The note** says `the other verdicts count the N row(s) the check read.`. Where an
  `unverified` or an `exempt` row is among them it goes on with the judged, the `unverified`
  and the `exempt` rows: `… the N row(s) the check read: M judged, U not verified, K exempt by declaration.`.
  A part that counts no row is left out, except the judged part, which names a zero too:
  `the 1 row(s) the check read: 0 judged, 1 not verified.`.
- **The closing sentences** are the four of the section above. An `unverified` row needs
  attention, so no sentence closes a report that holds one: the row is named under
  `` ### `unverified` rows `` and counted apart in the note, and no line of the report says
  'up to date'.
- **One object counts both.** `ClosingSentence.counted` gives the note's count from the rows
  the closing sentence is decided by, and `ClosingSentence.judged` is every row read but the
  `unverified` and the `exempt` ones, so the note and the sentence cannot count the rows two
  ways. `_build_sync_report` builds the object once and reads `counted` for the note and `text`
  for the sentence.

The same fixtures after #465 and #461's variant B, measured by `beadloom-x1dl`: the every-verdict
fixture's whole-project report prints
`the 8 row(s) the check read: 6 judged, 1 not verified, 1 exempt by declaration.`;
`--report --ref unsure` prints `the 1 row(s) the check read: 0 judged, 1 not verified.` and no
closing sentence, as before; a project of one `ok` and one `unverified` row prints
`the 2 row(s) the check read: 1 judged, 1 not verified.`; `--report --ref steady` and a project
of `ok` rows alone print `the 1 row(s) the check read.`, `--ref NOPE` prints
`the 0 row(s) the check read.`, and this repository prints `the 829 row(s) the check read.`.
A project of one `ok` and one `exempt` row and `--report --ref excused` print the note they
printed before. Every report moves by that line alone; the closing sentences, `sync-update`,
the plain run, `--porcelain` and `--json` are unchanged, and no exit code moves.

### A document edited after the index is not stale (BDL-UX #392)

A pair whose document differs from the hash the index recorded for it, while its code is the
code the pair's baseline holds, reads `doc_changed`: the verdict and the reason are one token,
and the row's details say that the document changed after the index was built and that
`beadloom reindex` records its new hash. The closing line and the `--json` summary count such
rows in a bucket of their own, `doc_changed`, so the seven counts sum to the total. The row alone leaves the exit code at 0, and
`sync_state.status` records `ok` for it, so `status`, `doctor`, the debt report and the
portal's node card, which read the recorded verdict, count no stale pair for it.

The owner's rule of 2026-10-24. Observed twice on that day: on the released 9.0.0 and on the
branch, an edit to a document alone read every pair of the document `stale (hash_changed)`,
exit 2, until a reindex or a re-attestation (21 pairs of `docs/domains/doc-sync/README.md`;
the digest's pairs of the monorepo fixture). The fact was true — the index held the old hash
— and the word was false: `stale` says the code moved after the document was last brought
current, and here the document moved after the code. No verdict is lost by not blocking: the
reindex reads the pair `ok`, since a reindex that reads a document edit takes the code beside
it as the pair's baseline.

`doc_changed` is the `ok` a reindex would record, and nothing else. The engine assigns it
only after every other comparison of the pair read `ok`: the code against its baseline, the
symbol surface, and, for an `index_build` baseline, git. A stale reason that needs no baseline
overrules it as it overrules `ok` — `untracked_files` and `missing_modules` read through it —
because a non-blocking verdict that kept a blocking one off the row would lose it.

The other cases keep their verdicts:

| Edited since the index | The moved file's pair | The document's other pairs | Exit |
|---|---|---|---|
| the document alone | `doc_changed` | `doc_changed` | 0 |
| the code alone | `stale (hash_changed)` | `ok` | 2 |
| both | `stale (hash_changed)`, on every run | `doc_changed` | 2 |
| the document, then a reindex | `ok` | `ok` | 0 |

**An edit the index has not recorded, observed beside code that moved, is not recorded by the
check.** A run that observes a document edit records its hash as the pair's last edit and the
baseline as `attested` (BDL-UX #175) — except where the index has not recorded the document
and the code moved from the pair's baseline. Recorded there, the next run would hold a last
edit equal to the document and a code baseline that no longer said the code had moved, so the
pair would read `stale` once and `doc_changed` after it, the shape #361 removed. Left
unrecorded, it reads `stale (hash_changed)` on every run, and the reindex that reads the
document takes the code beside it as the baseline and reads the pair `ok`, whether or not a
check ran between the edits and the reindex. Before #392, a pair never checked since its
reindex, with its document and its code edited, recorded the document's hash at the first
check and kept reading `stale` after the next reindex, measured on HEAD 924ee84d; the check no
longer decides that answer.

`--since <ref>` is not changed by this rule. Its baseline is the ref, not the index, and it
already reads a pair whose document changed since the ref and whose code did not as `ok`.

No mode of `sync-update` attests a `doc_changed` pair: the check already recorded the observed
edit as attested, and the reindex records the hash. Each such pair is named with the reindex
that records it, where a run that attested nothing said that no document had been revised.
Until BDL-UX #395 `--pair <doc_path>` and `--code <file>` still attested it and turned it ok
without the reindex; every mode now agrees (see "Every mode of `sync-update` names each row"
below).

### The staleness fact is computed per FILE, and a sibling gets a different word

`symbols_hash` is the symbol surface of the whole NODE. `file_symbols_hash` is
the surface of one pair's OWN code file. Both are stored per pair, and they
answer different questions: the node hash says the document's subject moved, the
file hash says whether it moved *here*. Only the second can make a pair `stale`.

While only the node hash existed, one changed file marked every pair the node
owns `stale/symbols_changed` (BDL-UX #182). The followers could not be revised —
nothing about their files had changed — so the only remaining action was the
bulk re-attestation #163 was filed to prevent, and the tool *required* it rather
than merely permitting it. Measured on this repository at HEAD `e255a21`, in two
clean rooms differing only in this change: appending one function to
`application/architecture_view.py` (now `application/site/architecture_view.py`) produced **69 stale pairs, 67 of which named
a file nobody had touched**; the same perturbation now produces **2 stale pairs
and 67 `unverified/sibling_symbols_changed`**, each carrying
`details: architecture_view.py`. Both runs exit 2. The gate still bites; it bites
on the pairs somebody can act on.

The three states are three words:

- **`stale/symbols_changed`** — this pair's own file moved its symbols. The
  writer can see what moved and revise the document against it.
- **`unverified/sibling_symbols_changed`** — a different file of the same node
  moved; this one did not. The comparison this pair *can* make came out equal,
  and the one it cannot make — whether the shared document still describes the
  node — is not a fact about this file. The row names the file that did move,
  and `sync-update` is not offered for it.
- **`ok`** — nothing under this node moved at all.

A row that recorded no file-level fact keeps the node-level answer. Reading a fact
nobody recorded as *unchanged* would make an un-rebuilt index quieter than a rebuilt
one, which is the one failure worse than the noise this replaces.

### The baseline records the file's symbols, so a verdict can name them (BDL-UX #346)

`file_symbols_hash` alone could not tell the two empties apart. A file that declares
no symbol of the node — an `index.ts` that only re-exports, a test file beside the
code — hashes to `''`, which is also the value of a row written before the column
existed. Such a file therefore kept the node-level `stale/symbols_changed` verdict
while nothing in it had changed. A hash also says that a surface moved and cannot
say which symbols did. Measured on 2026-10-20 on Beadloom 9.0.0 over a copy of the
monorepo fixture: a new exported function in the metric entity's model, and the
document naming it, left **three pairs `stale (symbols_changed)` over three runs**,
two of them about files that did not change, and no output named the symbol.

`sync_state.file_symbols` records the pair's own file surface as a list, one
`[name, kind]` per symbol (`doc_sync/symbol_surface.py`). Every attestation writes
it beside the hash, and a reindex carries it under the same rule as the hash. Three
values read three ways:

- **`''`** — never recorded: a row written before the column existed, or one the
  reindex left unrecorded while its node was in drift. The hash is compared if one
  was recorded; otherwise the node-level answer stands.
- **`[]`** — recorded, and empty. The file declared no symbol of the node at the
  baseline, and a file that still declares none did not move.
- **a list** — recorded. The current surface is compared with it, and the
  difference is the row's `details`: `added under`, `removed onTarget`,
  `changed kind of Metric`, joined by `; `.

The plain `sync-check` line for `stale/symbols_changed` prints those details and the
action that clears the reason, because a document edit does not:

```
[stale] entities-metric: frontend/entities-metric.md <-> frontend/src/entities/metric/model/metric.ts (symbols_changed: added under) — editing the document does not clear it; re-attest with `beadloom sync-update entities-metric --yes`, or `--pair frontend/entities-metric.md` for this document only
```

The same fixture after this change reports the model's pair `stale` naming `under`,
and the index and the spec file `unverified/sibling_symbols_changed` naming
`metric.ts`. The exit code stays 2 on the pair that moved, and the named
`sync-update` clears all three. An index written before the column existed reports
what it reported before until its next attestation, which records the list.

The per-file baseline is CARRIED across a reindex, exactly like the node hash and
the baseline provenance, and it may never CONTRADICT the node one. A node hash
carried from an earlier generation that no longer matches the tree, beside a file
hash computed from that same tree, states two incompatible things — something
under this node moved, and no file moved — and the second one silently wins.
Measured on this repository at the first reindex after the column was added:
**77 pairs read `sibling_symbols_changed` with nothing named in `details`**,
because every file baseline had just been fabricated from the post-edit tree.

So the file fact is written for a node that is NOT in drift, where "no file moved"
is what the index already says and recording it adds no claim, and withheld for a
node that IS in drift, where the node-level answer stands until the drift is
attested. A file that ARRIVED on a node in drift gets none either: its arrival is
part of what moved the node hash.

The consequence for an upgrade is worth stating plainly. Every node that is
currently clean acquires its file-level facts on the reindex that adds the column
and is judged per file from then on. A node that is already in drift keeps the
old node-level report until its next attestation — the pass the writer was going
to make anyway — and converges there. No node pays a storm it was not already
going to pay. The stricter rule of withholding the facts from every node was
tried and measured: perturbing one `application` module then left `site-generation`'s
16 untouched pairs reading `symbols_changed`, because that node had never been
stale and so had never been attested.

Recomputing a carried file fact would re-baseline against the tree the index was
just built from, which is how integrating a parallel wave used to erase the drift
it brought in and re-baseline pairs it never touched (BDL-UX #133). The two issues
share one root — the fact was stored at the wrong granularity — and one fix: after
an integration and a reindex, only the pairs whose own file the integration changed
are reported stale, and the untouched pairs keep the baseline they were integrated
with.

`exempt` does not block either. The WORKING space — `ACTIVE` by default — is
exempt from freshness by DECLARATION (`doc_roots.working` in
`.beadloom/config.yml`), and the row carries the declared reason in `details`
so a skip always says why. It is a declaration rather than an inference from a
missing pair, because deleting a pair must not make a check quieter
(BDL-UX #174). An ACTIVE document records progress within a bead rather than
what the code is, so holding it against the code would compare a document to
something it never described. A wrong declaration is detectable — `beadloom
docs spaces` reports an exemption that excuses nothing and a document the graph
declares as a node's documentation while the config declares its kind
ephemeral.

Two properties make that detection reachable rather than merely present
(`beadloom-mr2l.75`):

- **One spelling.** A `sync_state` row names its document relative to the docs
  directory and every root glob is written relative to the project, so the two
  readers of one declaration held two strings for one file. `check_sync` asks
  `DocSpaces.project_path(doc_path)` before classifying, so a root-declared
  exemption reaches freshness and the report alike. The docs directory comes
  from `resolve_docs_dir`, the single reader of the `docs_dir` config key.
- **The exemption covers freshness only.** A pair whose document or code file is
  gone is reported `missing` before any exemption is applied, so a WORKING
  declaration cannot make a deleted file quieter than a present one.

An excused pair says so on every surface (`beadloom-mr2l.76`). It carries an
`exempt` key in the `--json` summary, prints `[exempt]` with its declared reason
rather than `[ok]` in the rich output, and is counted in the gate line
(`326 pair(s) fresh, 4 exempt — <reason>`). It had none of those: the gate
printed `326 pair(s) fresh` where the same tree without the declaration printed
326 of 330, which is the shape the gate summary had already been rewritten
against once (BDL-UX #174/#175).

`incomplete` does not block either, and for a different reason: it is a NEW
check (BDL-061 S4b) and every new check ships as `warn`, so no adopter's green
project turns red on upgrade. It had no counter in the `--json` summary, so
`ok + stale + missing + unverified` did not sum to `total` when any row was
incomplete — measured on this repository, 2026-08-24: `total 326 = 240 ok +
82 stale + 4 incomplete`, with the summary accounting for 322. Review
`beadloom-mr2l.15` M5 filed it and `beadloom-mr2l.76` closed it together with
the same gap under `exempt`: **the verdicts now sum to the total**, as
`ok + stale + missing + unverified + exempt + incomplete`. `unchecked` is
deliberately outside that sum — it counts NODES that contribute no pair at all,
a different population from the pairs the verdicts describe. `incomplete` is the
only verdict here about a document's
STRUCTURE rather than its currency — the five reasons above all compare content,
and none of them can see a README edited down to a title. The verdict is never
written to `sync_state`: the status column would then mean two different things,
and the check that produces it reads without touching what it reads.

Phase 5 runs only when the caller passes `section_requirements`. The required
sections are derived from the composed doc templates, which live in the
`onboarding` PEER domain, so they are computed in the application layer and
injected. Eight surfaces pass them in: the CI gate, `beadloom sync-check`, every mode of
`beadloom sync-update` (`--check` since BDL-UX #394, the attesting and interactive modes since
#395), the MCP `sync_check` tool, the MCP `mark_synced` tool (since BDL-UX #403), the TUI
dashboard, the portal's published-docs badge (since BDL-UX #390) and the doc baseline of
`beadloom waves` (since BDL-UX #396). Four of them pass them through one call, `read_pairs` in
[`ref-attestation`](../../../application/components/ref-attestation/DOC.md): `sync-update`,
both MCP tools and `waves`. The attesting modes passed none until #395, on the grounds that
re-baselining a pair cannot fix a missing section; that is true, and it is why they name the
document's missing sections rather than leave the row out. See
[`doc-shape`](../doc-shape/SPEC.md).

One call of the run passes none, and it is named with its reason in
`RUNS_WITHOUT_SECTION_REQUIREMENTS` in `application/doc_shape.py`: `sync-check --since`, the
ref-relative pair view, which compares each pair's code against a git ref and runs none of the
current-tree phases, so its rows hold no `incomplete` verdict. A self-check scans the package
for every call of `check_sync`, `run_sync_check`, `check_sync_since` and `read_pairs` and holds
each one to that mapping: a call that passes nothing and is named nowhere is red, and so is an
entry naming a call the package no longer makes (BDL-UX #396). `waves` passed nothing and was
named nowhere until then, so a document `sync-check` reads incomplete was fresh to its plan.

### `sync-update --check` prints the rows `sync-check` prints

`sync-update <ref> --check` reports one ref, and it reports it in `sync-check`'s words:
the rows come from the run `sync-check` takes, section requirements included, and each is
printed through `_row_lines` in `services/commands/docsync.py`, the one formatter of a row's
human line, which `sync-check` prints through too. Its closing line counts the ref's rows
by verdict, zero included, through the function `sync-check`'s closing line is built by,
and names the beadloom that measured it:

```
$ beadloom sync-update gone --check
  [missing] gone: gone.md <-> src/gone/gone.py (the paired code file is gone)
Sync check of gone: 1 row(s): 0 ok, 0 stale, 1 missing, 0 unverified, 0 exempt, 0 incomplete, 0 doc_changed; untracked check read across the project: …; measured by beadloom …
```

Before BDL-UX #394 `--check` chose its marker from two words, `[stale]` for a stale pair
and `[ok]` for every other, so a pair that blocks the Gate read ok in the one command that
exists to show a ref's state. Measured on HEAD 6cd53c60 over a project holding one node in
each verdict (`tests/support/every_verdict_project.py`): the `missing`, `unverified` and
`exempt` pairs each printed `[ok]`, the rows named no ref and no reason, and a document the
check reads `incomplete` had no row, because `--check` passed the check no section
requirements. Now each of the seven verdicts prints the row `sync-check` prints for it, and
a row whose status has no marker prints its own token in brackets rather than `[ok]`. The
exit code of `--check` is unchanged: it exits 0 whatever the verdicts, as it did.

A ref no pair names and no reference document answers to prints the line `sync-check --ref`
prints for it, over zero rows and from the same `CheckPopulation`:
`Sync check of NOPE: 0 row(s): 0 ok, …; untracked check read across the project: …; measured by beadloom …`.
Before BDL-UX #420 it printed `No sync pairs found for NOPE.`, in words of its own.

### Every mode of `sync-update` names each row, and attests only what it can bring current

The attesting modes — interactive `sync-update <ref>`, `--yes`, `--all --yes`, `--pair`,
`--code` and `--all-pairs` — read the ref through the same run `--check` reads it through
(`read_pairs` in `application/ref_attestation.py`, section requirements included) and print
its rows through `_row_lines` before they attest anything. An attestation then reaches only
the two verdicts it can bring current, by the owner's rule of 2026-10-24 (BDL-UX #395):

| Verdict | What every mode does with it |
|---|---|
| `stale` | attested: the person read the document against the moved code |
| `unverified` | attested: the person records the baseline; a sibling's `unverified` is left to the carry by a run that names no pair |
| `missing` | named with the gone file and what retires the pair, and no `sync_state` row is written for it; the ref's other pairs are attested as usual |
| `exempt` | named as exempt from freshness by declaration |
| `doc_changed` | named with the reindex that records the document |
| `incomplete` | named with the document's missing sections |
| `ok` | nothing to do, in every mode, `--pair` and `--all-pairs` included |

A stale row with no code file, which the coverage phases add for a node that holds no pair,
is named with `content_remedy`. The named rows print under one heading, one line each:

```
$ beadloom sync-update gone --yes
  [missing] gone: gone.md <-> src/gone/gone.py (the paired code file is gone)
Nothing to attest for gone: no pair of its 1 pair(s) is stale or unverified.
Named and left: 1 row(s) an attestation cannot bring current:
  gone: gone.md <-> src/gone/gone.py (missing) — src/gone/gone.py is gone, so there is no code to attest against: restore it, or run `beadloom reindex`, which retires the pair of a code file the tree no longer holds
Sync update of gone: 0 pair(s) attested, 1 row(s) named and left, 0 attestable pair(s) left unclaimed; after the run: 1 row(s): 0 ok, 0 stale, 1 missing, 0 unverified, 0 exempt, 0 incomplete, 0 doc_changed; untracked check read across the project: …; measured by beadloom …
```

The reindex is the remedy for a gone code file because a pair comes from the files the index
read: measured over the fixture, `beadloom reindex` after the deletion retires the pair, and
the node is then reported as not checked (`no indexed code under 'src/gone/'`). A gone
document is retired in the graph, by its node's `docs:` entry: after a reindex alone it reads
`missing (declared_doc_missing)`.

The closing line states what the run attested, what it named and how many stale or unverified
pairs it left unclaimed, then counts every row the re-check read after the run through the
function `sync-check`'s closing line is built by: one ref's rows, or every row under `--all`.
`--all` reaches every ref holding a row that is not ok, and each reference document whose
watched surface moved; a reference document whose surface did not move is not re-baselined
and not counted. `All docs for <ref> are up to date.` is printed only when every row of the
ref reads ok, and `Re-checked after attesting: every row … reads ok.` only when the re-check
reads every row ok; for one ref, each reference row of its own documents counts as one of
its rows in both (BDL-UX #447).

Measured on f990f5f3 over `tests/support/every_verdict_project.py`, one fresh build per run:
the interactive run printed `All docs for <ref> are up to date.` over the missing, unverified,
exempt, incomplete and doc_changed nodes; `--yes`, `--pair`, `--code` and `--all-pairs` over
the missing pair raised `sqlite3.IntegrityError` (`NOT NULL constraint failed`, on
`sync_state.code_hash_at_sync`), exit code 1 and nothing on stdout
(BDL-UX #399, `beadloom-y1ew`); `--pair` and `--code` turned the doc_changed pair ok and wrote
an attested baseline for the exempt, incomplete and ok pairs; and `--all --yes` reached only
the stale node and closed `Re-checked after attesting: no pair is still stale.` with the
missing pair left. On the same fixture every one of those 36 runs now exits 0 and raises
nothing. Every mode exits 0 whatever the verdicts, as before; the runs that crashed are the
only exit code that moved, from 1 to 0.

An `ok` pair is not attested by `--pair` or `--all-pairs` either. Measured before the rule was
applied to them: in a git project whose pair read `ok` on an index-built baseline, attesting
it and not attesting it gave the same verdict, `stale (hash_changed)`, after a commit that
moved the code and a reindex, so the attestation of an `ok` pair records nothing a later
verdict reads.

### The MCP `mark_synced` tool attests by the same rule (BDL-UX #403)

The tool is the second surface that attests, and it attests through the same two functions as
`sync-update`: `read_pairs` and `attest_ref_rows` in `application/ref_attestation.py`. The
command and the tool are peer services, and the layer rule forbids either to import the
other, so the reader, the claim and their sentences sit one layer below both. The tool takes
the claim `sync-update <ref> --yes` makes, because it names no pair. It attests the ref's
`stale` and `unverified` pairs, leaves a sibling's `unverified` to the carry, and names every
other row that is not ok with `why_named`, the sentence `sync-update` prints after the dash.
It writes no `sync_state` row for a named row. Its `summary` is `sync-update`'s closing line
built by `closing_line`, without the `; measured by beadloom …` clause the CLI appends, and its
`counts` are the ref's rows after the call, by verdict, zero included.

Before, the tool attested every pair of the ref through `mark_synced_by_ref`. Measured on
`28a45c20` over `tests/support/every_verdict_project.py`, one fresh build per verdict: over the
missing pair it raised `sqlite3.IntegrityError` (`NOT NULL constraint failed`, on
`sync_state.code_hash_at_sync`), and it wrote an attested baseline for the doc_changed,
exempt, incomplete and ok pairs, so the doc_changed pair read ok without the reindex that
records it. It returned `pairs_synced: 1` for each of those and named nothing. Now the tool
answers over all seven verdicts, writes a row only for the stale and unverified pairs, and
names the four others with what clears them.

### The scope of an attestation

Bead `.78` moved the freshness FACT to the file. The CLAIM stayed on the ref:
`sync-update <ref> --yes` re-baselined every pair the ref owned, so a run that
revised one document recorded a reading of its siblings. Measured over one epic
of this repository: 1 pair revised against 27 re-attested, then 13 against 20,
26 against 56 and 15 against 10. Every one of those runs was honest and none was
evidence — which is exactly the hazard BDL-UX #163 was filed for, alive one layer
below where `.78` closed it.

`attest_ref` splits the two things that were one `UPDATE`:

- the node-level `symbols_hash` is a **fact about the index** and is carried
  forward to the pairs outside the scope. Left behind, the
  `unverified/sibling_symbols_changed` verdict would stand forever on a pair
  whose mover has since been re-baselined and can therefore no longer be named,
  and a signal that reading cannot clear is a signal people clear with a bulk
  re-attestation. The carry is withheld from every such pair when one of them has
  a symbol move of its own, or no recorded file surface to tell (see below);
- `doc_hash_at_sync`, `code_hash_at_sync`, `file_symbols_hash`, `file_symbols`,
  `synced_at` and `baseline_source = attested` are a **claim about a document somebody read**,
  and are written only inside the scope.

The default scope of `sync-update <ref> --yes` is the stale and unverified pairs — the ones
an attestation can bring current — except a sibling's `unverified`, which the attestation of
the file that moved clears through the carry. Until BDL-UX #395 it was the `stale` and
`missing` pairs, and a missing pair failed the attestation's `NOT NULL` code hash. What withholding the claim
buys is not cosmetic: a pair whose baseline stays `index_build` is corroborated
against git rather than trusted (step 1 above), so the bulk form used to switch
the harder check off for every document nobody had opened.

A pair is addressable **by document, by code file, or by both**. The document is
the usual unit, because a document is the artifact somebody reads. The code file
is a separate axis because a document paired with several files of one node is a
document several agents can be changing at once: measured on the BDL-061 drift
branch, `domains/doc-sync/README.md` was stale against one agent's `engine.py`
and another's `surface.py` in the same run, and claiming the document as a whole
would have recorded a reading of a change the operator had not seen.

`--all-pairs` is the deliberate whole-ref attestation and is kept, because an
operator who really did read all of a ref's documents must be able to say so in
one command; taking that away would be its own cost. It claims every stale or unverified
pair of the ref, a sibling's included, and nothing an attestation cannot bring current.

### A narrowed attestation attests the pair it names and no other (BDL-UX #372)

`sync-update <ref> --yes --pair <doc> --code <file>` used to turn the document's other
pairs ok as well. The check judges symbol drift only where a pair's node-level
`symbols_hash` differs from the node's, and the attestation carried the node's current
hash to every pair it did not claim, so a pair whose own file had moved passed the
check without anybody having read it. Observed twice on this repository on 2026-10-21,
by two beads that never touched each other's files, and measured on the monorepo
fixture: the document `backend/digest.md` paired with two files whose symbols moved,
both pairs `stale (symbols_changed)`; the narrowed run printed `attested 1 pair(s)`,
and afterwards both pairs read `ok` and `sync-check` exited 0. Now the pair nobody
named stays `stale (symbols_changed)` and `sync-check` exits 2.

`attest_ref` gives the pairs outside the scope the node's current hash only when that
can hide no move nobody read. Among the pairs whose stored hash is behind the node's,
if any has a recorded file surface that differs from the tree's, or recorded none, the
carry is withheld from all of them: that pair keeps reading `symbols_changed`, and its
siblings keep reading `unverified/sibling_symbols_changed` and naming it, until somebody
attests it. Once every pair of the moved file is attested, the next attestation carries
the hash and the sibling verdicts clear, as before. A reindex keeps each pair's own
`symbols_hash` rather than one per node, and judges the node in drift for a pair
against that pair's own hash: before this, the rebuild gave every pair of a node the
last row's value, which cleared the unread move again on the next `reindex`.

The output states the population. Under the attested pairs, one line per document the
run attested a pair of, and per document named by `--pair`, gives how many of the
document's pairs it attested and how many it left as they were, zero included:

```
Re-baselined digest: attested 1 pair(s).
  attested: backend/digest.md <-> backend/src/digest/sections.py
  backend/digest.md: 1 of its 2 pair(s) attested, 1 left as they were
  Left unclaimed: 1 stale or unverified pair(s) nobody named — their baseline stands. ...
Still stale after this run: 1 pair(s) — the verdict on these did not move:
  digest: backend/digest.md <-> backend/src/digest/__init__.py (symbols_changed: added heading; removed title) — not claimed by this run; attest it with `--pair backend/digest.md --code backend/src/digest/__init__.py`
```

A pair that received the node's current hash and nothing else is counted apart, as
`N given only the node's current symbol surface`, because that fact clears its
`sibling_symbols_changed` verdict; the clause is printed only when N is above zero,
since the attested and left counts add up to the document's pairs without it. The
`Left unclaimed` count of the ref's stale and unverified pairs the run did not claim is
printed whatever it is, `0 pair(s)` included; it says how many of them the carry reached,
and offers `--pair` and `--all-pairs` only for the ones it did not. A
`--pair` and a `--code` whose pairs do not meet attest nothing and say so:
`Nothing attested for <ref>: no pair it owns is both on --pair and on --code.`, then
the document's line with `0 of its N pair(s) attested`.

### What re-attesting can clear, and what it cannot

An attestation rewrites a recorded baseline. A stale reason that compares against
a recorded baseline is cleared by it, and a reason that reads what a file says is
not. Before BDL-069 every stale reason printed "run `sync-update`", so
`missing_modules` inherited an instruction that could not clear it: on a
repository whose package document did not name one of its modules,
`sync-update --yes --all` exited 0, reported the pairs re-attested, and left the
verdict where it was (BDL-UX #282).

Which reasons move was measured through the real reindex, `attest_ref` and
`check_sync` pipeline, one reason at a time, rather than read off the code:

| Stale reason | Re-attesting clears it | What clears it otherwise |
|---|---|---|
| `hash_changed` | yes | — |
| `hash_changed_since_head` | yes | — |
| `symbols_changed` | yes | — |
| `untracked_files` | no — no pair exists for the file | an annotation on the file, or a `beadloom:track` marker in the document; for a file the index has not read, `beadloom reindex --full` first |
| `missing_modules` | no — the check reads the document's text | naming each module in the document |

`REASONS_ATTESTATION_CLEARS` holds the first three and is an ALLOW-LIST: a reason
added later is not clearable until it has been measured to be, so it cannot inherit
a re-attest instruction by default. `content_remedy(row)` is the one wording of
what clears every other reason, and the gate's remediation, the `sync-check
--report` footer and `sync-update`'s account of what it left all print it. An
unmeasured reason gets "revise the document", which is true of every reason, and
says that nothing has measured whether re-attesting clears it.

The `untracked_files` wording depends on whether the index has read the file. The
coverage backstop reads every file the index would read under a node's source from the
disk, so a file added since the last reindex is untracked before any reindex has read it. For
such a file the remedy names `beadloom reindex --full` as its first outcome, because a
reindex pairs a file under the node's source. The annotation and the marker follow, for
a file still untracked after it (BDL-UX #348, `beadloom-js85`). The files the index has
not read ride the row as `unread` for the remedy only. The files themselves ride it as
`untracked`, so the remedy names them without the details' closing clause on what was read
(BDL-UX #375). No surface publishes either key: `sync-check --json` and the MCP `sync_check`
tool publish a row through `sync_rows.public_row` (`beadloom-j93v`).

Clearing a reason can reveal the next one. A pair stale on `hash_changed` whose
document also lacks a module reads `missing_modules` once it is attested, because
the coverage phases only overwrite an `ok` or `unverified` verdict. The printed instruction still
cleared the reason it was printed for, and `sync-update` names the new one.

The token alone does not decide it. `check_sync_since` spells its verdict
`hash_changed` and compares against the code at a git ref, which an attestation does
not write: measured, attesting every pair left `sync-check --since HEAD` exactly as
stale. The flag answers for the stored-baseline check, and the `--report` footer
under `--since` tells no pair to re-attest.

A pair that is `unverified` with `no_baseline` is cleared by the bare
`sync-update <ref> --yes` since BDL-UX #395: the person records the baseline. Before, that
form claimed the stale and missing pairs only and attested nothing here. `--pair <doc_path>`
clears it as well, and that is the form the gate names.

### Where the baseline lives

**Not in the database.** `.beadloom/beadloom.db` is a derived cache: git-ignored,
per-machine, dropped by every rebuild and absent on every fresh CI checkout. A
baseline kept only there is destroyed by the act that most needs it — a rebuild
records the tree it is indexing AS the baseline, and nothing can be stale
relative to a baseline created a second ago (BDL-UX #175).

Two baselines live outside it, and both are committed:

1. **Freshness — git.** Each pair's stored baseline carries its provenance
   (`baseline_source`): `index_build` (copied from the tree at build time, worth
   nothing on its own), `carried` (inherited from an earlier index generation),
   or `attested` (`sync-update`, or an observed doc edit). A pair whose baseline
   is `index_build` and which would otherwise read `ok` is corroborated against
   git — code that differs from `HEAD` while its doc does not is drift the
   rebuild absorbed. Where git cannot answer (no repository, no commit, no git),
   the pair is `unverified`.
   Provenance is carried verbatim across a reindex and never promoted: a
   fabricated baseline does not become earned by being copied.
   A run that observes a doc edit records it before it judges the pair: the
   doc's hash becomes the pair's last edit, and the comparison reads the
   recorded baseline. Until BDL-083 S4 the run judged first, so a pair whose
   code had moved read `stale (hash_changed)` once and `ok` on the next run over
   the same tree (BDL-UX #361).
   A check never moves the code baseline. A reindex that read the doc's edit
   recorded it beside the code it was observed with, so a code edit made after
   that reindex reads `stale (hash_changed)` on every run, as the same code edit
   reads without the doc edit. The first S4 fix took the moved code as the
   baseline there and read the pair `ok` on every run (S4R on BDL-UX #361). The
   second moved the baseline only while the index had not recorded the doc, where
   the code then either had not moved, so the move changed nothing, or had moved,
   where BDL-UX #392 records nothing at all (above).
   A reindex keeps a pair's code baseline while its doc has not moved since the
   baseline was recorded, whether or not a check ever ran: the doc's recorded
   hash is its last edit where a check wrote one, and otherwise the hash the
   baseline was built with. Until BDL-083 S4 the rebuild read the last edit
   alone, so on a tree indexed and never checked the first run after `reindex`
   judged a committed code edit against itself and read `ok`, where a second
   run read `stale (hash_changed)` (BDL-UX #373).
2. **Surface size — `.beadloom/sync-surface.json`**, committed. It records how
   many pairs and declared docs there were, so a run whose count FELL can say so
   instead of printing a smaller number. Since BDL-083 S2f it also records the
   `(doc, file)` pairs it counted, one per line, and a run whose count fell names
   the recorded pairs it no longer declares (BDL-UX #353: a Windows checkout
   counted 167 pairs where the macOS checkout of the same commit counted 347).
   Written only by
   `sync-check --record-surface`: a check that silently re-records the number it
   is checking against re-attests without evidence (BDL-UX #163).

The database still holds the working baseline and stays the fast path; it is a
cache of a fact recorded elsewhere, not the record.

### What a file's hash is: its bytes as stored (BDL-UX #370)

A pair is fresh when each of its files hashes to what its baseline recorded, and the baseline
is written by the reindex: from `file_index` for a module reached through its node's `source:`,
from `code_symbols` for an annotated module, and from `docs` for the document. The index and
the check hash a file with one function,
[`infrastructure/content_digest`](../../../infrastructure/components/content-digest/DOC.md):
the sha256 of the file's bytes as stored, with nothing decoded.

Until BDL-083 S4 they hashed one file two ways. `file_index` held the digest of the bytes,
`code_symbols` and `docs` the digest of the text `read_text()` returns after newline
translation, and the check hashed that text. MEASURED on the monorepo fixture with
`backend/src/digest/sections.py` converted to CRLF and committed: `reindex --full`, then
`sync-check` twice, read the pair `stale (hash_changed)` and exited 2 in both runs. After the
change both runs read every digest pair `ok` and exit 0.

By the owner's ruling of 2026-10-21 the content is the bytes, so:

- a freshly indexed tree reads `ok` whatever its files' line endings;
- a line-ending conversion is a change of content, as it is for git: a file converted from CRLF
  to LF, or back, reads `stale (hash_changed)`, with or without a reindex after it, until it is
  re-attested;
- a checkout that switches `core.autocrlf` rewrites its files' bytes and re-attests its pairs
  once.

`--since <ref>` holds the ref's side to the same rule. It hashes the bytes a checkout of the
ref writes (`git cat-file --filters <ref>:<path>`), which applies `core.autocrlf` and the
`eol` attributes, rather than the blob as committed. A checkout that writes CRLF over an LF
commit therefore reads no drift, where git sees none either, and a conversion git sees in the
working tree reads as drift.

### Reference surface drift

A reference doc opts in with an in-doc annotation declaring a coarse `watches:`
surface — `<!-- beadloom:watches=cli,graph,flow.yml -->`. On reindex,
`build_reference_state` records the aggregate hash of the declared surfaces in a
separate `reference_state` table; the baseline is preserved across reindex for a
doc already tracked with the same `watches` set, so a routine reindex after a
surface change cannot silently re-baseline and swallow the warning.
`check_reference_drift` recomputes the current aggregate hash and reports
`status='surface_drift'` with `reason='surface_drift'` and **severity =
warning** when it differs. `mark_reference_synced` re-baselines a reference doc
(via `sync-update <doc>`), clearing the drift. The signatures themselves live in
`surface.py` (coarse identity sets, not file content).

For `watches=flow.yml`, an inaccessible, missing or unparseable file has
an empty signature. A denied file status check stops before reading the
contents. This also covers invalid UTF-8, invalid tagged values, numeric
overflow during construction and excessive nesting. Even a parsed value may exceed the recursion
limit during serialization. That failure also returns an empty signature.
A valid value keeps its normalized YAML digest. A reference comparison can
still report a changed signature. The [configuration check](../../../onboarding/features/config-check/SPEC.md#repair)
owns the blocking diagnostic for a failed read.

`--check` holds on this path as well as on the symbol-pair one. It did not
until BDL-061 S3b: the reference-doc branch was reached *before* the `check_only`
guard, so `beadloom sync-update <doc-path> --check` re-baselined the doc and
printed `Re-baselined reference doc <path>` — measured, the drift count fell from
7 to 6 on a run whose flag asked for a report (BDL-UX #189, the same defect as
#147's mutating `lint`, and #163's evidence-free re-attestation reached by
accident rather than by choice). The guard now runs first and
`describe_reference_doc` answers it: one `SELECT`, one recomputed aggregate hash,
no `UPDATE` and no `commit`.

```
$ beadloom sync-update docs/architecture.md --check
  [warn] docs/architecture.md (surface drift: watches=cli,graph; run `beadloom sync-update docs/architecture.md`)
```

The row is the one `sync-check` prints for the document, made by one function,
`_reference_line`, in every mode: until BDL-UX #395 `--check` printed
`[surface drift] docs/architecture.md watches cli, graph` for it. `--yes` and the interactive
mode print the row too and re-baseline the document only when its surface moved, the
interactive mode after the editor closes; they printed no row and re-baselined it unasked.

**Stated limit: the annotation is matched anywhere in the document.**
`parse_watches` searches the whole text, so a document that *shows* the syntax
opts itself in — including inside a fenced code block. Measured on this
repository: `docs/domains/context-oracle/features/code-indexer/SPEC.md` declares
no watch of its own and is nevertheless tracked as `watches=cli,graph`, from an
example in a fenced block whose own caption reads "an EXAMPLE: not read". It is
the same class BDL-061 S6 closed for the wave declaration, where a `refs:` inside
a sentence became a scope, and the same repair applies — anchor the annotation to
the start of a line and ignore fenced content. Filed as `beadloom-mr2l.86`. The
cost today is one advisory warning on a document that declared nothing, and the
document is deliberately left un-attested rather than baselined into a
declaration it never made.

### `--staged`: the commit gate judges the commit

A shared working tree makes a whole-tree check meaningless for any single
committer. In a multi-agent wave — the mode `/coordinator` prescribes, not an
exotic one — the pre-commit hook failed one agent's commit on a neighbour's
half-written file, in a module the committer had never opened (BDL-UX #118).
Serialising *who* commits does not help: the merge slot orders the commits and
leaves the tree exactly as shared as it was.

`beadloom sync-check --staged` narrows the run to the pairs this commit stages
either side of — **either** side, because the commit that fixes a stale pair
stages the DOC — and states what it therefore did not check:

```
$ beadloom sync-check --staged
Scoped to the commit: 1 pair(s) checked, 27 pair(s) outside this commit were
not checked — the pre-push Gate judges the whole tree.
```

Three properties make it a narrowing rather than a weakening:

- **Nothing stops being enforced.** The pre-push Gate still runs `beadloom ci`
  over the whole tree, so no pair reaches `main` unjudged. What moves is *when* a
  pair is judged, from "whenever a neighbour happens to be mid-edit" to "when the
  commit that changes it is made".
- **Commit accounting.** Only `--staged` adds `summary.not_checked_outside_commit`
  and `summary.commit_scope` to JSON. In `--porcelain` it adds a separate
  five-column record with `scope` in column one, three empty columns and
  `CommitScope.describe()` in column five. That last column reports the
  commit counts or why Git could not narrow the run. A ref filter alone
  emits no such record. The JSON object `summary.scope` describes the row
  filters on every stored-baseline run, including runs without `--staged`.
- **An absent answer narrows nothing.** When git cannot say what is staged — no
  work tree, no `git`, no `HEAD` — every pair is kept and `commit_scope` reads
  `not_narrowed`. Narrowing on an absent answer would be inventing the scope,
  which is the same category error as inventing a baseline (BDL-UX #175).

Stated rather than assumed: the content compared is the **working-tree** content
of the staged paths, not the staged blobs, so a partially staged file is judged
including the part the commit leaves behind. The hooks `beadloom install-hooks`
writes use this mode, and both of them say so in their own header.

#### What the installed hook says about its own scope

Three things, and the third names a limit rather than a repair:

- **How much of the tree it did not judge**, read from `git status --porcelain`
  rather than from `git diff --name-only`. The second lists only tracked files
  with unstaged modifications, so a neighbouring agent's brand-new module was not
  counted — and a new module is the largest unjudged thing a neighbour can leave
  in a shared tree. The second status column is non-blank for a working-tree
  modification and `?` for an untracked path, so one call answers both.
- **What it corrected and did NOT add to the commit.** `beadloom active-sync
  --stage` used to stage the reconciled ACTIVE tables and the tracker export
  while the commit was in flight, and an agent who had deliberately unstaged
  another agent's export got it back (BDL-UX #207). It now re-stages only the
  paths the commit already carries and prints the rest under a `  withheld: `
  line, which the hook shows. A commit made with an explicit pathspec does
  exclude a staged path it does not name — measured on git 2.49.0 — but not one a
  pre-commit hook stages, because a pathspec commit builds a temporary index and
  a hook's `git add` writes into that one.
- **A marker line, `# beadloom-hook-scope: commit`.** An installed hook keeps its
  old behaviour until `install-hooks` is re-run, and nothing tells a repository
  to; `beadloom waves` reads the marker to tell whether the gate a concurrent
  wave is about to commit through judges the commit or the whole tree.

**What the commit gate cannot do, stated so it is not mistaken for done.** A
neighbour's hunk swept into a commit — inside a file the committer legitimately
touches — is not caught and cannot be caught here: the swept hunk is *inside* the
commit, which is precisely the region the gate judges. The check that would catch
it compares the staged paths against the scope the committing bead declared,
which needs the bead's identity at commit time and is therefore a wave-protocol
question rather than a hook one.

## Invariants

- Baselining is explicit (`mark_synced` / `sync-update`); the engine never
  silently marks a stale doc fresh.
- Symbol-pair `sync_state` logic and its reason-masking / fixpoint behaviour are
  untouched by Layer 2, which lives in its own `reference_state` table and is
  additive in output.
- `sync-check` exits 2 when a row it counted, after `--ref` and `--staged` narrowed
  them, is `stale` or `missing` (`BLOCKING_STATUSES`), and 1 when it cannot
  judge: no index, an invalid `--since` ref, `--since` on a project root below the
  git root. `surface_drift`, `unverified`, `incomplete`, `exempt`, `doc_changed`
  and the unchecked accounting are counted and printed and never change the exit
  code (BDL-UX #424).
- A document edit alone does not make a pair stale: the pair reads `doc_changed`
  until a reindex records the document, and `ok` after it (BDL-UX #392).
- A pair reads `ok` only when a comparison happened. Nothing that was not
  checked prints the word a checked pair prints.
- A declared doc that is not on disk fails, whether or not a reindex has
  removed its pairs.
- A `docs:` entry that resolves outside the docs directory is no document of the check:
  it yields no pair and no `missing` row, and `reindex`, `doctor` and `lint` refuse it by
  name (BDL-UX #449). `declared_docs` counts it, so the summary's `declared_docs` is the
  documents inside the docs directory plus those refusals, and it does not move when a
  refused entry is moved under the docs directory and declared there. `sync-check` names
  each refusal, with every other declared entry no row shows (BDL-UX #455).
- An empty `sync_state` is not a clean verdict: the source-coverage and
  doc-coverage phases still run, and any node that declares a doc without
  contributing a pair is listed with the reason it could not be checked.
- The reference baseline survives reindex for an unchanged `watches` set, so a
  drift accrued since the last `sync-update` is still reported.
- **Both sides of a hash comparison hash the same content, the file's bytes as
  stored, from one function** (`infrastructure/content_digest.file_digest`): the baselines the
  reindex records in `file_index`, `code_symbols` and `docs`, the working tree `sync-check`
  reads, and, for `--since`, the bytes a checkout of the ref writes (BDL-UX #370). Nothing is
  decoded, so neither side consults the image's locale, and a verdict cannot be an artefact of
  the environment. MEASURED before the decoding rule of BDL-061.40 on this repo with
  `docs/architecture.md` unchanged at `HEAD`: an ambient `latin-1` made
  `sync-check --since` report drift in a file nobody touched, and an ambient `ascii` raised an
  uncaught `UnicodeDecodeError` out of a command that runs inside `beadloom ci`.
- A file whose bytes are not UTF-8 still has a digest, so one latin-1 source file cannot crash
  the Gate. `_file_content_at_ref` returns `None` for *absent at that ref* and for nothing
  else: an unreachable `git` is not caught into `None`, because that would report drift in an
  untouched file.

### What a green result proves, and what it still does not

Both gaps recorded here previously — a rebuilt index reporting every pair fresh
(BDL-UX #175) and a missing file reading `ok` (BDL-UX #174) — are CLOSED by the
four verdicts and the git corroboration above. What remains true and is stated
rather than left to be discovered:

- The git leg compares the working tree against `HEAD`. It catches drift the
  rebuild absorbed, including uncommitted work; it does not judge whether a doc
  committed long ago still describes its code. That question is answered by
  `--since <ref>` (which the CI harness passes on a fresh checkout) and by the
  carried index baseline on a machine that has one.
- A project that is not a git repository and has just been indexed has no
  baseline at all. It reports `unverified` and says so, and the way back to a
  checkable state is `sync-update <ref> --yes`, which attests an unverified pair
  since BDL-UX #395, or `--pair <doc_path>` for one document.

## API

Module `src/beadloom/doc_sync/engine.py`:

- `build_sync_state(conn) -> list[SyncPair]` — record symbol-pair baselines.
- `check_sync(conn, project_root=None) -> list[dict]` — report per-pair
  verdicts, plus source/doc coverage findings.
- `check_sync_since(conn, project_root, ref) -> list[dict]` — diff-based check
  against a git ref. Its rows carry the verdicts in `SINCE_VERDICTS`, `stale` and `ok`.
- `VERDICTS_WORST_FIRST` — every verdict a `sync-check` row can carry, worst first: `missing`
  … `ok`. The portal's badge ranks a document's rows by it and the `--report` table counts
  the verdicts in it (BDL-UX #390, #419).
- `find_unchecked_doc_nodes(conn) -> list[dict]` — nodes that declare a doc but
  contribute no pair, each with the reason. Advisory. Four reasons, all asked
  of `file_index` since BDL-061.50 so that each is TRUE of the index rather than
  of the symbol table:
  - `no_source` — the node declares no `source` at all.
  - `files_owned_by_nested_nodes` — files are indexed under it, but every one
    belongs to a more specific node. Nothing to do.
  - `only_test_files` — files are indexed under it, and every one is a test, which
    pairs with no document (BDL-UX #366). Measured on the monorepo fixture, a node
    whose only file is a spec beside the code read `files_owned_by_nested_nodes`
    before; nothing to do.
  - `no_indexed_code` — the index holds no code file under the declared source.
    Index the code (or check the path: a `source` naming no path on disk is
    reported by `reindex` as a warning).
- `why_not_checked(row) -> str` — the sentence `sync-check` prints after
  `not checked:` for a row of `find_unchecked_doc_nodes`, such as
  `no indexed code under 'src/gone/'`. The command's `[warn]` row and the portal's
  published-docs badge both call it, so the two say one thing about one document
  (BDL-UX #409). `STATUS_UNCHECKED` (`unchecked`) is the token `--porcelain` prints for
  such a row and the badge's status; `REASON_NO_SOURCE` (`no_source`) is the reason the
  badge leaves a `reference`, because that document is tied to no code.
- `STATUS_OK` / `STATUS_STALE` / `STATUS_MISSING` / `STATUS_UNVERIFIED`,
  `BLOCKING_STATUSES`, `BASELINE_INDEX` / `BASELINE_GIT` / `BASELINE_NONE`,
  `BASELINE_SOURCE_INDEX_BUILD` / `_CARRIED` / `_ATTESTED` — the verdict and
  baseline vocabulary, owned by the domain that interprets it.
- `STATUS_DOC_CHANGED` / `REASON_DOC_CHANGED` (both `doc_changed`) and
  `DOC_CHANGED_DETAILS`, the sentence the row's details carry — the verdict of a
  document edited after the index beside code that did not move (BDL-UX #392).
  Not in `BLOCKING_STATUSES`.
- `REASON_HASH_CHANGED` / `REASON_HASH_CHANGED_SINCE_HEAD` /
  `REASON_UNTRACKED_FILES` / `REASON_MISSING_MODULES`, beside the existing
  `REASON_SYMBOLS_CHANGED` / `REASON_SIBLING_SYMBOLS_CHANGED` — the stale-reason
  tokens `check_sync` emits.
- `REASONS_ATTESTATION_CLEARS` / `attestation_clears(reason) -> bool` — whether
  re-attesting can clear a stale reason; `False` for any reason not measured.
- `content_remedy(row) -> str` — what clears a stale row whose reason
  re-attesting cannot clear. See *What re-attesting can clear, and what it cannot*.
- `mark_synced(...)` / `mark_synced_by_ref(...)` / `attest_ref(..., scope=...)`
  / `pairs_of_ref(...)` — re-baseline a symbol pair, a scope of pairs, or a
  whole ref. See *The scope of an attestation* below.
- `Attestation(attested, carried)` — the two populations one re-baseline
  produced, named separately.
- `build_reference_state(conn, project_root) -> int` — baseline every
  `watches`-annotated reference doc; returns the count recorded.
- `describe_reference_doc(conn, doc_path, project_root) -> dict | None` — the
  **read-only** counterpart to `mark_reference_synced`: a doc's `watches` set and
  its current drift status, `None` when it is not a tracked reference doc.
  Writes nothing, commits nothing; this is what `--check` calls.
- `check_reference_drift(conn, project_root) -> list[dict]` — recompute and
  report reference surface drift (warning severity). Each row names the node the graph
  declares the document for, `declared_by`, and the document as that node's pair rows spell
  it, `pair_doc_path`; both `None` for a document no node declares (BDL-UX #445).
- `STATUS_SURFACE_DRIFT` (`surface_drift`) and `REFERENCE_VERDICTS_WORST_FIRST`
  (`surface_drift`, `ok`) — a reference row's verdicts, worst first; the `--report` reference
  table counts them in that order (BDL-UX #425).
- `mark_reference_synced(conn, doc_path, project_root, *, all_docs=False) -> int`
  — re-baseline a reference doc, clearing its drift.

Module `src/beadloom/doc_sync/symbol_surface.py` — a code file's annotated symbol
surface under one node, as the baseline records it (BDL-UX #346):

- `annotated_symbols(conn, ref_id, *, file_path=None) -> list[tuple[str, str, str]]` —
  `(file_path, symbol_name, kind)` of every symbol annotated with the node, in the order
  the node's symbol hash is computed in.
- `file_surface(conn, ref_id, file_path) -> tuple[Symbol, ...]` — one file's
  `(name, kind)` symbols under the node; empty for a file that declares none.
- `record(surface) -> str` / `read_recorded(stored) -> tuple[Symbol, ...] | None` —
  the text `sync_state.file_symbols` holds, where an empty surface records as `[]`
  and `NOT_RECORDED` (`''`) reads back as `None`.
- `describe_move(before, after) -> str` — the move in words (`added b; removed a;
  changed kind of k`); `''` when the two surfaces are the same.

Module `src/beadloom/doc_sync/declared_docs.py` — the declared surface vs disk:

- `count_declared_docs(conn) -> int` — how many docs the graph declares: the documents in
  `declared_docs` plus the entries refused for resolving outside the docs directory
  (`refused_docs`, BDL-UX #449).
- `find_missing_declared_docs(conn, project_root) -> list[dict]` — declarations
  the tree no longer satisfies (re-exported from `engine`).
- `find_declared_docs_without_row(conn, project_root) -> list[DeclaredWithoutRow]` — every
  declared entry no `sync-check` row shows, by node then entry (BDL-UX #455).
  `DeclaredWithoutRow(ref_id, entry, reason, why)` is one entry, and `reason` is
  `REASON_REFUSED`, `REASON_NOT_A_DOCUMENT_TYPE` or `REASON_NOT_INDEXED`.

Module `src/beadloom/doc_sync/git_baseline.py` — the baseline that cannot be lost. It
answers one KIND of question: *what does git say about this working copy?* BDL-068 S1.6
widened it from the first two entries to the last three rather than opening a second
subprocess call to `git` elsewhere in the product — two readers of one tool are two things
that can disagree about what a path is relative to, and `_project_relative` is the answer to
that.

- `changed_paths(project_root) -> frozenset[str] | None` — project-relative paths
  differing from `HEAD`; `None` means *git could not answer*, never *nothing
  changed*.
- `staged_paths(project_root) -> frozenset[str] | None` — the paths this commit
  would record, for the commit-scoped run.
- `paths_changed_since(project_root, ref) -> frozenset[str] | None` — the paths
  this branch changes against *ref*, as `ref...HEAD`. The three-dot form, and
  that is a measurement rather than a preference: it asks what this branch
  changed since it LEFT the ref, which is what a pull request contains, while
  the two-dot form also reports every commit that landed on the trunk meanwhile
  as this branch's work. Measured on this repository with a local `main` two
  commits behind the remote.
- `current_branch(project_root) -> str | None` — the checked-out branch, through
  `git branch --show-current` rather than `rev-parse --abbrev-ref HEAD`: the
  second answers `HEAD` on a detached checkout, which reads as a branch named
  `HEAD` rather than as the absence of one.
- `ref_exists(project_root, ref) -> bool` — whether git resolves *ref* here.
- `commits_since(project_root, ref) -> tuple[BranchCommit, ...] | None` — the commits
  `HEAD` holds that *ref* does not (`ref..HEAD`), newest first, each a `BranchCommit(sha,
  message, paths)` with the project-relative paths it added, modified or deleted
  (`--no-renames`, so a rename changes both of its paths). Added by BDL-083 S1c for the
  Gate's ownership report, which attributes a finding to the bead whose commits changed its
  files. `None` means git could not answer, never *no commits*. Since BDL-083 S1 fix 3
  (`beadloom-7kas`, RFC D10) it takes `trailer=`, a trailer key whose values each commit
  carries as `BranchCommit.trailer_values`, read by git itself
  (`%(trailers:key=<key>,valueonly)`): the message's final paragraph only, the key in any
  case. The ownership report asks for `Bead`, because a commit is a bead's by its `Bead:`
  trailer and by nothing else. A key that could close the placeholder is a `ValueError`.
- `commits_in(project_root, revisions, *, trailer=None) -> tuple[BranchCommit, ...] | None`
  — the commits a revision list selects, in the record `commits_since` returns; since BDL-083
  S2g `commits_since` is its `<ref>..HEAD` case. Added for the landing check, which lists
  what a push carries the way git says it: `<old>..<new>`, or `<new> --not --remotes` for a
  branch no remote holds.
- `text_at(project_root, ref, path) -> str | None` — the text of a repository path at a
  commit (`git show <ref>:<path>`), `None` when the commit holds no such path or git cannot
  answer. Added by BDL-083 S2g to read the export a push would land.
- `merge_base(project_root, first, second) -> str | None`, `is_ancestor(project_root,
  ancestor, descendant) -> bool`, `short_commit(project_root, ref) -> str | None`,
  `commit_distance(project_root, ancestor, descendant) -> int | None`,
  `branch_names(project_root) -> tuple[str, ...] | None` (local and remote-tracking, symbolic
  refs such as `origin/HEAD` left out) and `branch_start_point(project_root, branch) -> str |
  None` (the start point the reflog recorded when *branch* was created; for `Created from
  HEAD`, the branch the HEAD reflog says was checked out when *branch* was first entered).
  Added by BDL-083 S1d for `application.scope_base`, which judges a branch against the
  merge-base with the branch it was cut from. Each answers `None` or `False` when git cannot
  answer, never a guess.

Module `src/beadloom/doc_sync/surface_ledger.py` — the committed surface record:

- `read_ledger(project_root) -> SurfaceLedger | None`
- `write_ledger(project_root, *, declared_pairs, declared_docs, recorded_at="", pairs=())`
- `compare_surface(ledger, *, declared_pairs, declared_docs, pairs=None) -> SurfaceVerdict`
  — `recorded` / `shrank` / `message` / `headline` / `dropped`; an absent ledger says "not
  recorded". `dropped` is the recorded pairs the current run does not declare; a
  shrunken surface's message names them, and `sync-check --json` carries them as
  `declared_surface.dropped`. The headline rides on the gate's sync-check line even when the step
  FAILS, because the run that deleted a doc is the run whose count fell.

Module `src/beadloom/doc_sync/surface.py`:

- `parse_watches(text) -> list[str] | None` — parse the `watches` annotation.
- `cli_signature()` / `graph_signature(conn)` / `flow_signature(project_root)`
  — coarse identity signatures for the watched surfaces.
- `aggregate_hash(watches, conn, project_root) -> str` — SHA-256 of the
  declared surfaces' signatures, concatenated in declared order.

## Testing

Tests: `tests/test_sync_engine.py`, `tests/test_sync_since.py`,
`tests/integration/doc_sync/test_surface.py`, `tests/test_reference_drift.py`,
`tests/test_cli_reference_drift.py`,
`tests/test_integration_reference_freshness.py`,
`tests/test_e2e_sync_honest.py`, `tests/test_s2_lying_checks.py`,
`tests/test_a_remediation_can_be_followed.py` (the allow-list measured reason by
reason, over `tests/support/stale_pair_project.py`)
