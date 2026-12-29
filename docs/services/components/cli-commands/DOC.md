# CLI Commands (component)

The Click command groups the CLI service is assembled from.

**Source:** `src/beadloom/services/commands/`

**Dependencies:** `click`, `rich`, the `application` layer, and — through
`_root` — nothing above it.

---

## Overview

For [configuration repair](../../cli.md#beadloom-config-check), the
setup command separates unreadable flow input from an invalid schema.
Both can stop repair before creating a missing guide. A work declaration
uses the workflow policy reader and stays protected from legacy writes.
On a declared workflow, `active-sync --check` compares the coordinator
parent's stable `tracking` row independently of the actual closure recorded
by the tracker. Task readiness uses the original tracker states for every
dependency, so a closed parent cannot block another task through its
displayed status or its position in the response.

The [issue number allocator](../../cli.md#beadloom-issue-number) also
checks the project binding. Ambiguous or unreadable declarations stop
allocation before the command creates a ledger or reservation.

The public command `link` is registered explicitly on `link_graph_url`.
The distinct callback name keeps the source analysis from confusing graph
writes with tracker links or filesystem hard links in the workflow host.

`services/cli.py` used to be one module holding every command. BDL-059 S4 split
it by responsibility: each module here owns one nameable group of commands and
registers them onto the shared `main` Click group defined in `_root.py`.
`beadloom.services.cli` imports the modules to wire them, so
`from beadloom.services.cli import main` still resolves to the same object it
always did.

The node's `source` is the **directory**, not a file. A component whose source
is a package `__init__.py` records that file as its whole surface, and every
symbol reader then sees an empty façade (BDL-UX #157). Pointing at the directory
keeps all command modules inside the node for `module-coverage` and for the
symbol counts.

## Presentation only

These modules parse arguments, call one application or domain entry point, and
render. No command holds a query or a decision: `status` renders what
`application.status.gather_status` read, `guard` renders what
`application.guards.invocation.run_invocation` decided, `review-brief` renders
what `application.review_brief` assembled. A command that starts computing an
answer belongs in the layer below, and `architecture-layers` (severity `error`)
is what holds that line.

A managed `flow` read renders project guidance, the authenticated role's duties,
applicable commands and their origins. The terminal omits the signing ticket.
The JSON form includes a receipt and request templates only when the host
permits a transition. The terminal prints the available document paths,
checkpoint author and current owner separately. It also shows the permitted
issue facts and the coordinator's review and check results when available.

## The modules

| Module | Commands |
|---|---|
| `_root.py` | the shared `main` group, the two missing-parser helpers and `announce_instrument` — no command of its own. `announce_instrument(project_root)` (BDL-UX #374) measures the beadloom the run is taken with, prints the `Instrument mismatch: …` line on stderr when the project's `.venv/bin/beadloom` imports another copy, and returns the `Instrument` the command names in its verdict line. `_warn_missing_parsers` prints `⚠ No parser available for <extensions> files.`; `_echo_unread_code` (BDL-082 S2a) prints the unread-code line described under `reindex` below and returns whether it printed one; both name `_INSTALL_LANGUAGES`, the install command, runnable as printed. The summary `beadloom --help` prints is `help=_HELP`, derived from the package docstring rather than written as the group's own docstring: it was a third hand-written copy of the product description and shipped the 1.x sentence through both 3.0 patch releases (BDL-UX #211) |
| `flow.py` | `flow` discovery, scoped inspection, JSON requests and read-only template previews from `application.work`. |
| `query.py` | `ctx`, `graph`, `why`, `search`, `prime` |
| `index_ops.py` | `reindex`, `doctor`, `diff`, `link` |
| `status.py` | `status` |
| `docsync.py` | `sync-check`, `sync-update`, `install-hooks` and read-only `active-sync --check`. Hooks never export or stage an ACTIVE correction. |
| `hook_templates.py` | no command: the text of the git hooks `install-hooks` writes |
| `hook_installation.py` | Resolves the worktree's Git path, protects foreign hooks and verifies invocation before reporting success. |
| `federation.py` | `export`, `federate`, `lint`, `ci`. An embedding host can supply the trusted workflow Gate channel. |
| `docs.py` | `docs generate`, `docs polish`, `docs site`, `docs audit`, `docs quality`, `docs spaces` |
| `setup.py` | `setup-ai-techwriter`, `setup-branch-protection`, `config-check`, `mcp-serve` and `init`. Bootstrap never configures an editor. |
| `dashboard.py` | `tui`, `ui`, `watch` |
| `snapshot.py` | `snapshot save`, `snapshot list`, `snapshot compare` |
| `guard.py` | `guard` |
| `waves.py` | `waves` |
| `clean_room.py` | `clean-room` |
| `review_brief.py` | `review-brief` assembles the brief. `--release` reports the first and latest verdicts and the reviewed assignments. |
| `impact.py` | `impact`, `axes`, `scope-check` |
| `mutation.py` | `mutation` |
| `rooms.py` | `rooms` |
| `typed_surface.py` | `typed-surface` |
| `version_surface.py` | `version-surface` |
| `bd_calls.py` | `bd-calls` |
| `issue_number.py` | `issue-number allocate`, `issue-number check` |
| `landing_check.py` | `landing-check` |

### Review brief and comment release

`review_brief.py` reads the requested bead and its comments through `run_bd` using
`--json --readonly --sandbox`. It checks the bead ID and each comment's `issue_id`
and text before creating `AuthorNote` records with tracker authors, times and IDs.
The ordinary brief uses `assemble_brief` and always omits comment text. The release
path needs no graph index or Git measurement.

`_run_release` calls `verdict_recorded` before looking up contributors. Without a
recognised marker on that bead, it reports `WITHHELD` and exits `3`. For a dedicated
review, `resolve_reviewed_work` requests the explicit blockers through
`_linked_assignments`. Each batch uses `bd list --id IDS --all --limit 0` with the
same JSON and read flags. This includes closed assignments without requesting
their comments. A failed read or invalid tracker response shape exits `2`.

`release_notes` checks all verdict authors and orders the verdicts by tracker time.
`_render_release` and `_release_as_dict` distinguish the latest decision from the
first verdict that allowed disclosure. Both use `_release_exit_code`. Released
comments with an identity, assignment or ordering finding give exit `1`. Exit `0`
means no such finding, even when the latest verdict reports issues. The report
cannot verify real identities or the candidate revision. See the
[CLI examples](../../cli.md#beadloom-review-brief) and
[assignment rules](../../../domains/application/features/review-brief/SPEC.md#which-assignments-count).
`tests/test_cli_review_brief.py` covers both output formats.

### Other command details

`docs site` renders what `application.site.generate_site` wrote (BDL-076 B1, B2, `beadloom-ujzb.13`, `beadloom-ujzb.20`): `Generated N files under <out>`, then the scaffold line `Scaffold (beadloom <version>): N written, N updated, N unchanged, N retired, N empty folders retired, N moved pages retired, N copied from .beadloom/site/` (the moved pages since BDL-081 R2: the node pages `application.site.moved_pages.retire_moved_pages` removed from a section the node's page has left, a section they leave empty counted with the empty folders), then on stderr every file it kept with the reason and the remedy. A `site:` block it cannot use exits 1 before anything is written, each refusal printed as `site.<key>: <why>` with its remedy. Its `--out` defaults to `onboarding.ignore_block.PORTAL_DIR`, the directory `init` ignores. On stderr it warns when `site.base` is `/` and `origin` is a `github.com` project repository, which Pages serves under `/<repo>/` (`application.site.pages_base.base_warning`), and since BDL-080 S4c when the portal was built from a commit no branch of `origin` holds (`_warn_about_an_unpublished_commit` over `application.site.source_ref.unpublished_warning`: `Warning: the portal was built from <short sha>, which is on no branch of origin, so its source links point at <branch> instead; ...`, or, with no stand-in, ``... and no branch of origin stands in for it, so its source links point at <short sha> and stay dead until it is pushed. Push it, or record origin's default branch with `git remote set-head origin --auto`, and run `beadloom docs site` again.``; only `origin`'s branches count since BDL-080 S4h); the exit code is the generation's. With `--pages-workflow` it then writes `.github/workflows/beadloom-portal.yml` through `application.site.pages_workflow.write_pages_workflow` and prints `Pages workflow: <path> <written|updated|unchanged|kept> (base <base>, Node <major>, portal <dir>/, branch <name>)`, or `no branch` with a stderr note naming `git remote set-head origin --auto` when git records no `origin/HEAD`. An `--out` outside the project exits 1 before anything is written.

`init` prints, beside the working-set block, what became of the portal line (`Ignored: /site/ ...` or `Not ignored: /site/ - <reason>`, from `onboarding.ignore_block.ensure_portal_ignored`) and, when it saw Swift files outside every `Package.swift` target, `Not read: N .swift files outside any Package.swift target (Xcode: X.xcodeproj) - ...` (`onboarding.scanner.swift_layout.unread_swift`). Since BDL-076 `beadloom-ujzb.24` it also prints `Also scanned: <folders> - code in a module's folder outside its source roots; its files belong to that module's node` and `Not read: <file> - a code file lying directly in a folder that holds a module; ...` (`onboarding.scanner.project_scan.CodeBesideModules.sentences`), and ``Not scanned: site/ - holds the portal `beadloom docs site` wrote (its files carry the generated marker), which is output, not the project's code`` (`unscanned_portals_sentence`). Each of these lines is silent when there is nothing to say, and each is printed by `init --yes`, `init --bootstrap` and the wizard. Since BDL-080 S3 it also prints, each line silent when there is nothing to say, the aliases it read (`Import aliases: N read from <files> by a text scan, not by running it (<alias> -> <folder>, ...); written under imports.aliases: in .beadloom/config.yml - confirm them`, then `; not written: <alias> (<why>)` for each it named and did not write; `_echo_import_aliases` over `onboarding.scanner.alias_scan.AliasScan.sentence`) and, for a Feature-Sliced frontend, what it did about Steiger (`Steiger: wrote the script 'lint:fsd' ('steiger ./src') into package.json, ...`, or `already runs it (script '<name>'); kept as is`, or `package.json left alone (<why>)`; `_echo_steiger_script` over `onboarding.scanner.steiger_script.SteigerScript.sentence`). `--preset` accepts `fsd` beside `monolith`, `microservices` and `monorepo`. When `init`'s verdict on the graph it wrote finds only error findings that judge the code — `layers`, `slice_public_api` and `slice_shape` (`_kinds_that_judge_the_code`, `_only_the_code_fails`) — it prints `Error: your code does not pass the rules this command wrote alongside it.` (or `the rules already in .beadloom/_graph/rules.yml` when it did not write them), one line per finding naming the rule and its file and line or node (`_code_finding_line`), and that each is a finding about the project, not a defect in the scaffold (`_report_rules_the_code_fails`); the exit code stays 1, as the Gate's lint step says. `init` hands `_holds_generated_portal` to onboarding as the `is_portal` probe: the scaffold's own marker test (`application.site.scaffold.read_marker` over `shipped_files()`), so a top-level folder holding the portal `docs site` wrote is not scanned, and its untracked files do not keep the `/site/` line out.

`link` reads `.beadloom/_graph/` through `onboarding.graph_files.each_graph_file`, which is where the skip policy is stated: BDL-069 measured that it reads the directory for NODES, so a graph file it cannot parse must leave the answer "that node is not in the graph" rather than a traceback at whoever ran the command.

Both modes of `reindex` turn `ReindexConfigError` into a Click error before printing counts. The command exits 1 and names `.beadloom/config.yml` on stderr without printing its contents. The existing index stays intact.

After a successful run, `reindex` prints a `Tests:` line (BDL-074 C1): `_echo_tests_line` opens the index read-only and prints `application.reindex.test_index.describe_placements` over `placement_counts` and, since BDL-074 F1, `kind_counts`, so the bound and unplaced counts come from the `test_files` table — the bound count naming the files bound beside the code in parentheses when there are any (BDL-074 G2) — and each kind of the `other_kind` files is named with its own count (`72 acceptance step, 103 self-check`) instead of "bound by other means". Both reads answer an index without that table with empty counts, and a locked index raises rather than printing a count of zero (S4R Minor 6, `beadloom-vc0c`). Tested in `tests/integration/services/commands/index_ops/test_the_tests_line_names_each_kind.py`. Since BDL-078 the bound count also names the flat Python tests bound by the module named or imported (`beadloom-76mk`), and `_echo_activity_line` prints `Activity: <note>` after `Tests:` when a full reindex measured activity on a shallow clone, the note from `infrastructure.git_activity.activity_history_note` over `ReindexResult.activity_history` (`beadloom-btkd.9`); a full history prints nothing. Since BDL-080 S1a `reindex` prints `ReindexResult.infos` as an `[info]` block after the `[warn]` block: one line per graph node read through a kind alias, such as `[info] Node 'X' declares kind 'site', read as 'service' (an accepted alias)`. Nothing in it is to fix, and it does not change the exit code.

Since BDL-082 S2a `reindex` prints, before its `Tests:` line and whether or not anything
changed, one line per language whose code files the index holds and no installed parser reads,
most files first (`_echo_unread_code` over `application.reindex.read_unread_code`):
`<N> <Language> files, no parser installed — install with: uv tool install "beadloom[languages]"`. The
line is information and moves no exit code. Where it printed, the older `⚠ No parser
available` warning, which a run that indexed 0 symbols prints, is skipped (`beadloom-us5r.2`),
so `reindex --full` names a missing parser once. `init` prints the same line after its `Index:`
line: in `--yes` indented, in `--bootstrap` after a `⚠` mark and in place of the older warning
on the same condition, and in the wizard when its own run re-indexed (not after `cancel` at the
graph review, BDL-UX #324). Tested in `tests/test_cli_reindex.py`,
`tests/integration/services/commands/setup/test_the_init_wizard_names_the_code_it_could_not_read.py`
and `tests/acceptance/application/reindex/the_index_names_the_code_it_could_not_read.feature`.

`init` prints the same `Tests:` line after its reindex and, below it, every test file bound to no node, by path and placement (`_echo_test_binding`, BDL-078 `beadloom-76mk`), reading the index through `infrastructure.db.readonly_connection` (`beadloom-btkd.18`). The list is indented rather than prefixed, because under `--bootstrap` the prefix is a check mark. A project with no test file, or an index without the test tables, prints neither. `bootstrap_project` writes `tests: {flat_tests: true}` into `.beadloom/config.yml` for a project whose languages include `.py`.

Three commands refuse a project root below the git root, by name and at exit 1 (BDL-083 S2e,
BDL-UX #325, the owner's ruling of 2026-10-12): `init`, before any writer runs and in every
mode (`_refuse_a_project_root_below_the_git_root` in `setup.py`); `sync-check --since`, before
it validates the ref (`_refuse_since_below_the_git_root` in `docsync.py`), because there both
sides of every pair read empty and every pair read `ok`; and `doctor`, which exits 1 whenever a
check reads `ERROR`, the rule its Gate step applies to the same rows, and the `git_root` row is
the only built-in `ERROR`. Each prints `infrastructure.git_root.NestedRoot.sentence()`, which
names both roots. `sync-check` without `--since` is not refused: it translates its paths
through `git rev-parse --show-prefix`. Tested in
`tests/acceptance/infrastructure/git-root/a_project_root_below_the_git_root_is_refused.feature`.

`ctx` states the node's activity in the node card's words (`_describe_activity`, BDL-078 F-activity): `Activity: <mark> <level> (N lines changed in 30 days)`, with `ACTIVITY_MARKS` giving one mark per level (`hot`, `warm`, `cool`, `quiet`, `dormant`), `no change in 30 days` / `no change in 90 days` for `quiet` / `dormant` from `NO_CHANGE_WORDS`, and the count through `count_in_words` (`1 line`, `1 commit`; `beadloom-btkd.18`). An activity recorded before changed lines were counted is said in commits.

`ctx` prints the node's `Tests:` line from the bundle's `tests` key and, when any test file is unplaced, one line under it (BDL-074 C2): `_format_markdown` prints the bundle's `test_unplaced` sentence, which the builder stated against the test layout the index recorded (BDL-074 G2), and appends ", so the count above can be short". A bundle built before that key existed — the context cache keeps bundles — falls back to `context_oracle.test_binding.describe_unplaced` over its `test_placements`, which names the default layout's folders. A bundle with no unplaced file, or with neither key, prints no such line. Since `beadloom-2mj3.15` `_format_markdown` also prints the bundle's `test_recognition` clause under `Tests:`, capitalised, after the unplaced line when there is one, whether or not any file is unplaced: which paths a test file is read under, because a count of bound files is a count of the files those patterns matched. A bundle without that key (built before it, or over an index with no recorded test layout) prints no such line. Tested in `tests/unit/services/commands/test_the_ctx_markdown_states_the_tests_line.py` (moved there by BDL-074 F2), `tests/unit/services/commands/test_the_ctx_markdown_prints_the_bundles_unplaced_sentence.py` and `tests/unit/services/commands/test_the_ctx_markdown_says_which_files_count_as_tests.py`.

`sync-check`'s closing line (`_population_line`, imported into `docsync.py` from `application/ref_attestation.py`) ends, outside `--since`, with what the untracked-file check read, `untracked check read: F file(s) under S source(s), K extension(s), depth unlimited`, from `SyncRun.reach`, the reads the verdict was taken from, so one `sync-check` walks the scan paths once (`beadloom-j93v`), and `--json` carries the same population as `summary.untracked_check` (BDL-UX #375). `--since` runs no such check and states no such clause. The human output prints what the check read for one node once, after the node's last `untracked_files` pair (`_read_lines`), and the pair lines carry only the files after `untracked:`. `--json` pairs and the MCP `sync_check` rows go through one key selection, `doc_sync.sync_rows.public_row`. The human lines of the rows go through one formatter, `_row_lines` over `_row_line` (BDL-UX #394): `sync-update <ref> --check` prints the ref's rows through it, from a `run_sync_check` given the same section requirements, and closes with `_population_line` led by `Sync check of <ref>` with `narrowed=True`, so its reach clause reads `untracked check read across the project: …` (BDL-UX #410), and a row of one command is the row of the other. `sync-check` takes its lead and its reach label from one `CheckPopulation` (`application/ref_attestation.py`), built from `--ref` and a `--staged` narrowing that happened: a narrowed line is led `Sync check of <ref>`, `Sync check of the staged pairs` or `Sync check of the staged pairs of <ref>` and labels the reach as the project's, the whole-project line keeps `Sync check:` and `untracked check read: …`, and the stored-baseline `--json` summary carries the same population in `scope` (BDL-UX #412, #439). Its `ref` field holds the selected ID or null. Its `staged` field records whether Git supplied a staged selection, including an empty one. `sync-update <ref> --check` takes its lead from the same object, so the two commands share the words. A narrowed run that matched no pair prints that lead over zero rows, and `--check` over a ref no pair names and no reference document answers to prints the same line, so `No sync pairs found` is printed only when `CheckPopulation.narrowed` is false (BDL-UX #420). A status no marker is written for prints its own token in brackets, not `[ok]`. Every declared entry `declared_docs` counts and no row shows is printed by one function, `_declared_without_row_line`, after the unchecked nodes in the human output and under `### Declared documents no row shows` in `--report`, and `--json` carries the same entries as `declared_without_row` beside `summary.refused_docs` (BDL-UX #455).

`ctx` lists an edge whose bundle entry carries `from_tests: true` (BDL-UX #338) under `### Test edges`, after `### Edges`, and leaves it out of `### Edges`; the heading is printed only when such an edge exists, because the markdown has no population line (`beadloom-ba9w.31`). `graph`'s Mermaid (`_format_mermaid`) draws the same edge dotted, `src -.->|depends_on, from tests| dst`.

`status --debt-report --category` narrows the Rich report with `dataclasses.replace(report, categories=...)`. The hand-built `DebtReport` it replaced named five fields and dropped every later one, `layer_populations` included; `replace` keeps `layer_populations` and `test_population`.

`config-check` reads the mutation scope before attempting `--fix`. A
failed flow read returns exit 1 with the safe diagnostic. The same
failure makes a mutation report or change plan unanswerable, so
`mutation` exits 2 and writes the reason to stderr.

`config-check` prints a `CLAUDE.md:` line on every run in which the body of
`.claude/CLAUDE.md` is compared (`_echo_claude_comparison`, BDL-083 S2c, BDL-UX #334): the
compared file, the flow configuration the composition was resolved from, its layers and the
project name with its source, from `onboarding.claude_md_comparison`. The Gate's step summary
ends with the same sentence.

`config-check` prints three derivations beside the drift list, because none has a Gate
step of its own: the declared mutation scope (`check_mutation_scope`, warn-only — Beadloom
owns no runner to hang a step on); whenever a project declares at least one duty, the
population `role_duties.duty_report()` could not inspect; and, for any project with a
`flow.yml`, the per-tool corpora, the unreached tools and the not-judged population of
`role_map.role_map_report()`. Beside the drift list it also prints the refused values of the `site:` and, since BDL-078 `beadloom-btkd.1`, the `activity:` block of `.beadloom/config.yml` (`_echo_activity_setting_refusals` over `application.activity_settings.read_activity_exclusions`), and since BDL-080 S3a the `imports:` block (`_echo_import_alias_refusals` over `application.import_aliases.read_import_aliases`), and exits 1 on any of them. Since BDL-080 S4d it also prints, without blocking, a declared `site:` block with no `repo_url:` (`! site.repo_url: ... the portal's header has no repository link`, from `application.site.site_config.unlinked_repository`, with the remedy to declare `repo_url:`).

The last two print on the clean path as well as the blocking one: a check that speaks only
when it finds something hands the reader a clean list, and a clean list is trusted and
stopped at. The duty block stays silent for a project that declares no duty, where there is
no verdict to qualify.

The duty block also names the corpus it read — the COMPOSITION this flow would write, not the
role files on disk — and counts the adapters that exist there, printing `NOTHING TO CHECK`
when none do. Until BDL-068 S4's fix bead a project that had never run `setup-agentic-flow`
was told a duty was checked over ten composed artifacts with no blocking drift, which is true
of the composition and says nothing about a corpus no role could receive (BDL-UX #241). The
exit code is unchanged: an unscaffolded project is not in drift.

The role-map block (BDL-068 S6, BDL-UX #252) names how many roles this flow composes and how
many of the DECLARED TOOLS a map artifact was read for, then one line per map — the tool, the
artifact its reader opens and the designation count in it — then the unreached tools, then
every line that mentions two or more roles in a shape the derivation does not read. It names
those rather than judging them, because some of them should enumerate every role and some
should not: a wave order `dev → test → review → tech-writer` names four roles and `Explore`
is not a wave.

The tool axis is printed since BDL-068 `.84`, and printed at zero: `Unreached: 0 of 1
declared tool(s)` is a sentence rather than an empty list, because an empty list under a
heading reads as "nothing to say here". Before `.84` the block named the composed
`CLAUDE.md` for every project, including one whose `flow.yml` declares `cursor` alone.
Measured on this repository, which declares `claude` alone: 1 of 1 tool, 16 designations, 6
of them rosters, 5 not-judged lines. On a `cursor`-only project, measured before BDL-083
S2h: 1 of 1 tool, `.cursor/rules/beadloom-flow.md`, 1 designation, 2 not-judged lines. Since
S2h the `cursor` map is `.cursor/rules/beadloom-flow.mdc`, the composed core, so its counts
are the `claude` map's for the same declaration (BDL-UX #356).

`setup-branch-protection` uses eight hosted checks by default. A caller that requires
the self-hosted writer must pass the complete set through repeated `--check` options.
The [CLI reference](../../cli.md#beadloom-setup-branch-protection) lists the defaults.

`setup.py` keeps project setup independent of client configuration.
The duty and role-map diagnostics above describe projects awaiting
conversion. A repair can create missing `.beadloom/AGENTS.md` guidance.
It preserves user instructions, editor rules and MCP settings.

`guard.py` prints one line no other verdict has: for an `unresolved` outcome — the guard could
not evaluate itself — it states, between the `not checked:` lines and the `fix:` line, that the
edit was allowed through unchecked. The sentence is `PERMITTED_UNGUARDED` and it lives in the
application layer, so a second harness renderer cannot phrase it differently. It is printed
before the remediation because a permitted edit read as a failed one is the misreading this
outcome exists to prevent (BDL-UX #254).

`guard.py` renders the binding surface above the firing rows, in three sentences rather than
two. `NOT CHECKED` when a source could not be read, `NOTHING TO CHECK` when both were read and
the granted tools include no write path, and the fraction otherwise — `0 of 0 write path(s)
bound` was printed for the middle case and read as full coverage (BDL-UX #239). A `read from:`
line names the artifacts on disk the answer was derived from, which is the same sentence
`config-check`'s duty block prints about its own corpus and for the same reason: the two
commands answer neighbouring questions of different things, and a reader who cannot tell which
one is in front of them has two reports that look like they agree.

`mutation.py` renders what `application.mutation_scope` decided: the score a run produced
over the scope `.beadloom/flow.yml` declared. It reads the counters a runner wrote and
names none — Beadloom owns no mutation runner, so the module knows counter NAMES and not a
tool (BDL-068 S3.1). It prints the ROOM on every report, including the one carrying no run
at all: such a report exits 1, so it is a verdict, and it named no room until BDL-068 S3.3
(BDL-UX #181).

Since BDL-074 D1 `mutation.py` also takes three additive options. `--changed-since REF` reads
the change through `diff_since` and `plan_change` and prints its population before the
declared scope. With it, `--target` is no longer required beside `--stats`, the run covers the
changed files, and the declared targets print as `Judged by this run: the functions above — a
change covers functions, not declared targets`. `--survivors FILE` prints `Survivors: N over K
node(s)` and one line per node. `--sample-of N` prints the Wilson interval, and with
`--min-score` the floor is missed only when the interval's upper bound is under it
(`_below_floor`), so a sample whose point estimate falls under the floor while its interval
reaches it exits 0. The index is opened read-only for the change and the survivors. Exit 2
also covers an unreadable change or survivor list, `--sample-of` without `--stats`, a sample
larger than its population, and a missing index. `--json` gains `change`,
`survivors_by_node` and `sample`, each `null` when unused.

`waves.py` gathers what the graph cannot see and renders what `application.waves` decided, at every wave size. It reads six things at the services edge and hands them over as a `WaveEnvironment`: what differs from `HEAD`, what the installed pre-commit hook judges, the doc baseline's rows counted by verdict (the run `sync-check` takes, read through `read_pairs` with the section requirements, so a document the check reads `incomplete` is counted as the check counts it, BDL-UX #396), every instruction of the landing lock in the composed flow artifacts, the rows of the document every route of the composed `/task-init` writes, and the node population of the graph itself -- from the files through `each_graph_file` and from the index through `get_all_nodes`, held apart so that a difference between the plan's own two inputs is a verdict the application layer takes rather than one this edge takes for it (BDL-UX #261). The last population is DERIVED rather than listed, by `bd_seam.population.flow_artifacts` -- the agent directories come from `TOOL_AGENT_DIRS`, the slash commands from `COMMAND_FILES` and the project layer from `.beadloom/flow` -- so a tool added to the flow is read by the same act. The instructions are parsed by the seam's one grammar (`text_invocations`) and judged by `application.waves.landing`, which since BDL-068 S5 carries no grammar of its own. The composed file on disk is read rather than the composition, because what decides an agent's behaviour is the file it is handed: a template fixed and never recomposed leaves the instruction wrong and the check red, which is the correct verdict. Since BDL-083 S2g `_tracker_census` also returns who holds the landing slot, read by `application.landing_slot.slot_hold` from the same `bd list --all --json` answer the census reads, and `_environment` hands it over as `WaveEnvironment.landing_slot`: a second call for it would be a second population of one fact. Each
wave prints its beads, the `gate_owner` that measures the combined tree, and the clean room
each bead owes — `room-<bead-id>`, also under `rooms` in `--json`. Before BDL-068 S4 the gate
owner and the shared media were printed only for a wave of more than one bead, so the
instrument spoke where a coordinator was already thinking about concurrency and was silent
where it was not (BDL-UX #228); the room is named after the bead because two agents once each
built one at a shared scratchpad path and one measured over the other's files (BDL-UX #235).

It also reads the records of the beads the tracker lists as in progress (`_running_records`,
through the same `bd show` call form `_read_bead` makes for a planned bead) and hands them to
the planner, which compares the plan against those under its work item (BDL-UX #283). The
reader is tolerant where the planned-bead reader is strict: a running bead the tracker cannot
show is left out, and the plan reports it as `running_not_compared` rather than refusing to
decide a shape over beads it was not asked to plan. The first line carries the comparison
beside the plan's own count — `0 serialisation(s), 1 against 1 running bead(s)` — each wave
names the running beads a bead of it waits for, and `--json` carries the same facts under
`running`. Since BDL-UX #453 the running work holds wave 1: `_render_waves` prints
`Wave 1: no bead of this plan` and the `running_wave_line` when that work holds every planned
bead back, and `_render_serialisations` prints the rows against running work directly after the
plan's own, through the one `_serialisation_row` both blocks use, so a pair reads the same
whether its second bead is planned or running. The first line counts `WavePlan.wave_count`.

Since BDL-UX #458 `_read_bead` records the id the tracker ANSWERED with (`_tracker_id`), not
the one typed: bd resolves `gy2n` to `beadloom-gy2n`, and a plan that kept the typed form held
`gy2n` against a census keyed by the full id, so `waves gy2n flt2` derived no work item and
printed `running work not compared`. `_read_beads` keeps one record per answered id, so a bead
typed twice is planned once, and the ids the running records are compared against are the
records' own. `_work_item_id` resolves a `--parent` through the same `bd show` call form, and an
id bd cannot show keeps its typed form, so the flag's answer for an id nobody holds is unchanged.
Which bead is a candidate work item is decided in `application.waves.population`, not here.

It also gathers the work item's `## Axes` at this edge, beside the three machine-observed
media and for the same reason — the application layer keeps taking its input as data — and
prints what every bead's declared `refs:` was held against: the work item, the document, how
many nodes it approves, how many declared refs agree, how many the derivation did not reach,
how many it swept and nobody ruled on, and how many axis rows name no node. The fourth count
arrived with BDL-UX #250, when a node stopped being approved for having been swept: calling
such a node `not_derived` would state something false, so it is counted under a name of its
own. That block is printed for a clean plan too, because the
counts are how a reader tells a plan whose declarations agreed from one whose declarations
nothing could be compared against (BDL-UX #232). The seed and what the derivation could not
reach below those counts are the lines `WorkItemAxes.derivation_lines()` returns, printed as
they are; `--json` carries the same blocks under `axes.blocks` (BDL-UX #368).

`clean_room.py` builds the room `waves.py` names. It is the same spelling — the path comes
from `room_for`, so the room a plan prints and the room a command creates cannot diverge — and
it adds the two properties a printed name cannot carry: the directory is created rather than
entered, and `--rebuild` replaces a room rather than refreshing one. A rebuild reads the
request out of the record it is about to delete — the carried files and the extras the caller
pinned — because retyping that list was measured at 16 `--carry` flags twice on one bead, and
what an agent reaches for under that friction is copying files into the live room, which is
#243 again. What is reused is the LIST: the files are copied from the working tree at build
time, and an option named beside `--rebuild` replaces its remembered counterpart. `reused[]`
in `--json`, and one line in the human shape, name what was taken from the replaced room. The bead is looked up
through the `bd` seam at this edge, which is what makes the three exit codes distinguishable:
`0` the room was built, it holds its own interpreter, and the tracker says the bead is
`in_progress`; `1` it was built and something about the measurement it supports
is unconfirmed (the bead is not in progress, the tracker did not answer, or the room holds no
interpreter of its own); `2` no room was built. A tracker that answers and has no such
bead is a refusal rather than a finding, because a room named after a bead nobody holds cannot
say whose it is; a tracker that cannot be reached is a finding, because refusing there would
make the command unusable wherever `bd` is not installed. The room's own limits are printed
beside its path, as the list `application.waves.ROOM_LIMITS` holds and `limits` in `--json` —
no `.git`, so a freshness check inside has no baseline and a test or tool that reads git fails
or skips there for that reason and not for the bead's (BDL-UX #333), and a verdict that is a
claim about its files and never about the combined tree — followed by the optional extras its
invocation's interpreter has, because those and not the files decided 82 mypy errors against 0
on one code base (BDL-UX #235, #243, #181, #236). Since BDL-083 S2b the human shape also prints
the `measured project:` the room was built for, and the `Measure in the room` hint is that
project's — its sources, its first package and its `testpaths` — rather than this repository's
layout; `--json` carries it as `distribution`, and `environment.lock` / `environment.resolution`
say whether the environment came from the project's `uv.lock`. Since BDL-083 S2d (BDL-UX #335)
a carried path that `HEAD` holds and the working tree does not is deleted in the room instead
of refusing it with `file_missing`, so a rename is carried as its two sides: the human shape
prints a `deleted in the room` line and `--json` a `deleted` list beside `carried`. Both shapes
also name every file where the working tree differs from `HEAD` that the room does not carry —
`not_carried` in `--json`, a list of `{path, change}` or `null` when git did not answer, and a
block of at most twenty lines in the human shape — because those are what the room's verdict
leaves out. A third limit says a carried file is copied whole, a neighbour's edits in it
included. The exit codes do not move: a left-out difference is a report, not a finding, since
every shared tree has one.

Since BDL-UX #256 the command also gives the room the interpreter that verdict is taken
under: `--extras` names the optional extras to install, the default being the union of every
extra any leg of the project's workflows installs, and `--no-environment` declines one. The
option surface is thin here on purpose — the choice and the install are
`application.waves.room_env`, and this module only turns a room without an interpreter into
one finding and one exit code. A caller who DECLINED an environment is told nothing, because a
finding reports what a run did not do that it was asked to do.

`rooms.py` renders what `application.rooms` derived: the room this run is in, the rooms the
project declares — interpreters from its packaging metadata, legs from its CI workflows — and
the ones the run did not enter (BDL-068 S3.2). `--dimension <axis>` prints one axis, one value
per line, which is the form a completion checklist loops over instead of a spelled-out list
that goes stale. It exits 2 when the named axis is carried by no declared room, and names the
axes that exist: an empty answer would read as "this project has no such axis", which is the
clean list an agent trusts and stops at. Since BDL-068 S6 the census carries an `extras` axis —
the optional extras a leg installs against the ones this run has — and this renderer prints the
project's own extras with the distributions each absent one needs. The values of an axis are
printed in a stable order: they come from a set, so an axis whose values are not versions was
previously printed in the hash order of that set, which differs between processes.
A census that derived no room — no readable pipeline, in the census's words — is printed as
`rooms: not derived — <reason>` by `rooms`, carried as `not_derived` in `rooms --json`, and
refused with the reason by `--dimension` (exit 2). `federation.py` prints the same sentence
under the `ci` verdict in the rich and GitHub formats and carries `room.not_derived` in
`--format json`, where 9.0.0 printed `0 of 0 declared room(s)` (BDL-083 S2a, BDL-UX #332).

`typed_surface.py` renders what `application.typed_surface` derived: the files this project
declares type-checked, read from its own `[tool.mypy]` (BDL-068 S4, BDL-UX #231). `--filter`
takes staged paths on standard input and prints the ones inside the surface, led by the same
`# ` verdict marker `scope-check --porcelain` uses, so the pre-commit hook splits a verdict from
a payload on one shape. The verdict has three sentences and not two, because a surface that could
not be derived, a surface with nothing staged inside it and a surface with files to check are
three different facts: the pre-commit hook used to hand `mypy` every staged `.py` under `src/`
or `tests/`, which is 970 errors in 90 files on this repository and not one of them a violation
of a declared standard. The hook then reached that derivation through the same two directory
names until `beadloom-0mdo.42` (BDL-UX #240) — so on a flat-layout project, where the package
sits at the repository root, the filter admitted no package file and the leg's three sentences
were unreachable. `staged_py` now selects by suffix, and each leg narrows that population by its
own declaration.

`version_surface.py` renders what `doc_sync.version_surface` derived: every place this project
states its own version, each attributed to the instrument whose population holds it, and the ones
no instrument holds (BDL-069 S3, BDL-UX #281). The rendering decision is the grouping. The
derivation returned 54 places across 27 files on this repository on 2026-09-11,
44 of them judged by nothing and nine of those in one issue log, so a flat per-line
list is a report nobody finishes — which fails in the same way as not printing it. A group is one
file AND one reason together, so a file whose lines fall outside for two different reasons reads
as two facts rather than one averaged sentence. A header whose reason wraps continues deeper than
the rows under it, because at a row's indent the second line reads as a place with no line number.
Places nothing checks do not make the exit code non-zero: the gap is what the report exists to
state. Exit `2` is for a version that could not be derived at all, and carries the reason on
standard output.

`hook_templates.py` holds the hook TEMPLATES, lifted out of `docsync.py` in BDL-083 S1a
(`beadloom-7i09`), where they were about 400 of its 2020 lines; `docsync.py` keeps the command
that writes them. Since S1 fix 3 (`beadloom-7kas`) every name another module imports from it
is public — `HOOK_ENCODING`, `HOOK_SCOPE_MARKER`, `HOOK_COMMIT_SCOPE`, `REATTEST_INSTRUCTION`,
`HOOK_TEMPLATE_WARN`, `HOOK_TEMPLATE_BLOCK`, `HOOK_TEMPLATE_PRE_PUSH` and `hook_type_check` —
and the callers import them from `hook_templates.py`, not through a re-export in `docsync.py`:
a private name imported by a second module is no longer private.
The coherence check uses `active-sync --check`. It reports drift without
editing, exporting or staging anything. In a managed project it creates
the temporary project before writing the root binding. It compares only
the configured feature tree and reports drift at the original paths.
The CLI hides the retired write
flags and refuses them when supplied. Tests exercise the installed body
through `pre_commit_hook_body(blocking=...)`.

Since BDL-083 S1a no leg of the composed hooks passes without running (BDL-UX #326, #327).
The pre-push hook without a beadloom — no `.venv/bin/beadloom` beside the repository and none
on the PATH git runs it with — prints three sentences on standard error — the Gate did not run
and the push is refused, how to create the project's environment, put `beadloom` on that PATH or
remove the hook, and `git push --no-verify` — and exits `1`; it exited `0` in silence before,
and the move is one of BDL-083's three MAJOR ones. With a beadloom present it runs
`"$beadloom_bin" ci --format rich --tee <temporary file>`, because the rich format is the one that
prints a verdict line whatever git's standard output is. The verdict is found in the copy by
`GATE_VERDICT_PATTERN`, which a test holds against `_format_gate_rich`; an exit code with no
verdict line is reported as "the Gate did not run" and refused whatever the code was, never as
stale documentation.

Since BDL-083 S1e2 the report reaches the terminal once, written by `ci` itself (BDL-UX #226).
Until then the hook captured it in a command substitution and reprinted it with `printf`, which
gives up on a non-blocking pipe: measured at `12c35cf3` under `dash`, with the reader starting
late, the reader got 65575 bytes, no verdict line and no sentence from the hook, and the hook
exited `0`. `ci` writes through `console_streams.write_whole`, which waits for the reader. The
hook's own sentences go through a `say` function that retries while the pipe is full; each is
shorter than `PIPE_BUF` (512 bytes on Darwin), so a retry repeats nothing, and a test holds
that bound over the template. A verdict that names crashed steps is answered with "a step that
crashed checked nothing" rather than "the findings above name their fixes", by the
`step(s) crashed` clause a test holds against `crashed_clause`.

Since BDL-083 S2g (`beadloom-89gm`, BDL-UX #354, RFC D12) the pre-push hook runs
`"$beadloom_bin" landing-check --stdin` before the Gate, with git's own input: one line per pushed ref.
`landing_check.py` reads those lines with `application.landing_slot.pushed_refs` and prints the
verdict `check_push` returns, led by `Landing lock: ` (`LANDING_VERDICT_LEAD` in the template):
exit `1` and `REFUSED` when the export at the pushed commit still holds the merge slot for a
bead whose `Bead:` trailer the pushed commits carry, `0` and `clean` otherwise, `2` and
`NOT CHECKED` when git could not answer or the input is not what git writes. The hook refuses
the push only on `1` with a `REFUSED` verdict line, prints the verdict's lines (the release,
`bd export`, the commit that lands the export by path, the sequence) and `--no-verify`. Any
other answer prints its verdict, or `NOT CHECKED` when there is none, and the Gate runs as
before. Without `--stdin` the command judges `HEAD` as a branch no remote holds yet. The move
from `0` to `1` on a push 9.0.0 let through is an exit-code move of the hook.

Since BDL-083 S1e a step that raises no longer ends `ci` (BDL-UX #318): the application layer
reports it as an `ERROR` step and the command renders it. `_gate_verdict_line` puts the
`N step(s) crashed: <steps>` clause inside the verdict, before `gate blocked`, so the line
still matches `GATE_VERDICT_PATTERN`; `_gate_crashed_lines` prints a `Crashed` block under it
with each step's exception. `--format json` adds `error` to every step and a top-level
`crashed` list, and `--format github` adds one `::notice::` with the clause.

The pre-commit hook gained an architecture-lint leg, `_hook_architecture_lint`, that runs
`"$beadloom_bin" lint --staged --strict --format rich` and finds its verdict by
`graph.lint_scope.COMMIT_SCOPE_LEAD`. An error on a node the commit touches warns in the warn
mode and blocks in the blocking one; no verdict line is `NOT CHECKED` and never blocks.
Measured on this repository: 1.2 s with a warm index, 4.5 s when the incremental reindex
first has the bead's changed files to read. The ruff leg, `_hook_ruff_check`, hands the staged
files to ruff as arguments rather than through `xargs`, which folds ruff's exit code to `1`
(BSD) or `123` (GNU); `0` is clean, `1` is violations, and any other code is "ruff did not
run" with ruff's or uv's own standard error shown. It runs `uv run ruff check` from the
outermost directory holding a `pyproject.toml` between the repository root and each staged
file, so `uv` finds the environment of the project that holds the file, and ruff reads the
nearest configuration above each file by itself. Outermost rather than nearest, because this
repository holds whole projects as test data under `tests/fixtures/`, where `uv run` would
build an environment inside the fixture.

Since BDL-UX #374 (`beadloom-ub74`) both hooks run the project's own environment's beadloom.
`HOOK_BEADLOOM`, the block each template opens with after the scope marker, sets
`beadloom_bin` to `.venv/bin/beadloom` (or `.venv/Scripts/beadloom.exe`) beside
`git rev-parse --show-toplevel` when it is executable, and to the bare `beadloom` otherwise, so
PATH chooses only when the project holds no environment; `beadloom_ran` is the path the choice
resolved to, by `command -v`. Every call and every presence check goes through
`"$beadloom_bin"`, and `tests/unit/services/commands/test_the_hooks_call_no_bare_beadloom.py`
fails on a line that runs `beadloom` by name. The choice is made when the hook runs, so an
environment created after `install-hooks` is used without re-running it. Measured on this
repository on 2026-10-21 before the change: both installed hooks called a bare `beadloom`, PATH
resolved it to the released version installed as a tool, the pre-push `landing-check` answered
`No such command`, the pre-commit lint leg read `Architecture lint: NOT CHECKED` because that
release has no `lint --staged`, and its scope leg warned about two paths the tree's own scope
check did not. The pre-commit hook opens with `Beadloom pre-commit checks run <path>`; the
pre-push hook names the path in `Running Beadloom Gate (<path> ci)...`, after the landing verdict
(`-- run by <path>`) and in its own verdict line, `Beadloom Gate: <verdict> -- run by <path>` on
a pass and `Beadloom Gate blocked this push: <verdict> -- run by <path>` on a block.

Every command that prints a verdict or a population line names the beadloom that produced it in
that line, through `Instrument.measured`: `; measured by beadloom <version> from <import path>`.
`ci` puts it inside its verdict line (`PASS — measured by … — gate clean`) so the line still
ends where `GATE_VERDICT_PATTERN` looks; `lint` in its rich summary line, in its commit-scope
sentence and in the clean `0 violations` sentence; `sync-check` in a closing population line,
`Sync check: N row(s): a ok, b stale, c missing, d unverified, e exempt, f incomplete`, which the
human output did not have, and in the `--report` footer; `doctor` in a closing
`Doctor: <doctor_summary>` line, the sentence the Gate's doctor step prints; `scope-check` in
its verdict, plain and `# `-marked porcelain alike, which the pre-commit hook prints;
`landing-check` in its first line; `docs quality` in its `N document(s) read` line and in the
no-documents sentence; `config-check` in both its verdicts; `waves` in its first line. Each
`--json` (`ci`, `sync-check`, `lint`, `scope-check`, `docs quality`, `waves`) carries an
`instrument` object, `{version, path, mismatch}`. Porcelain and github records other than those
verdict lines are left as they were, because their consumers parse fixed fields. No exit code
moves on any of it.

`lint --staged`, in `federation.py`, composes git's staged paths (`doc_sync.git_baseline`)
with the index's ownership rule (`infrastructure.repository.get_owning_ref_id`) and hands
both to `graph.lint_scope.scope_lint_to_commit`. Its sentence leads the output in every
format: as is in `rich`, marked `# ` in `porcelain`, as a `::notice::` in `github`, and as a
`commit_scope` object in `json`.

The instructions `docsync.py` prints come from the doc-sync engine's vocabulary, not from a
list kept here (BDL-069, BDL-UX #282). `REATTEST_INSTRUCTION` names the reasons in
`REASONS_ATTESTATION_CLEARS`, and both the hook's closing line (`_HOOK_REMEDIATION`, with
backticks turned into quotes because the hook echoes it inside double quotes) and the
`sync-check --report` footer print it only as far as it is true; every other stale pair gets
`content_remedy`, and under `--since` every stale pair gets `_SINCE_REF_REMEDY`, because that
mode reads git history and no attestation writes it. The plain `sync-check` line for
`stale/symbols_changed` is built by `_symbols_changed_line`: the symbols that moved, from the
engine's `details` (`added under`), and `_SYMBOLS_CHANGED_REMEDY`, which says a document edit
does not clear the reason and names `sync-update <ref> --yes` or `--pair <doc>` — before
BDL-UX #346 only `--report` named the re-attestation. `_report_attestation` prints the count of
pairs a `sync-update --yes` attested and then each of them on a line of its own,
`  attested: <doc> <-> <code>`: before BDL-UX #349 it printed `attested 3 pair(s)` and named
none, so nobody could see that a spec file was one of the three. Under them `_report_documents`
prints one line per document the run attested a pair of or named by `--pair`: how many of its
pairs were attested and how many left as they were, zero included, and those given only the
node's current symbol surface when there are any (BDL-UX #372: a narrowed run printed one pair
and turned the document's others ok, with nothing in its output to show it). The ref's stale
and unverified pairs the run did not claim stay a count, printed whatever it is by
`_report_unclaimed` with how many of them the carry reached. `sync-check` prints a
`doc_changed` row as `[doc changed]` with the engine's details, counts it on the closing line
and in `--json`'s summary as `doc_changed`, and in `--report` under its verdict; the row does
not move the exit code.
`sync-check` decides its exit code once, after it prints: 2 when a row `--ref` and `--staged`
left holds a status in the engine's `BLOCKING_STATUSES` (`stale`, `missing`), 1 from the
refusals before any row is read (no index, an invalid `--since` ref,
`_refuse_since_below_the_git_root`), and 0 otherwise, whatever the other verdicts, the
reference rows and the unchecked nodes read (BDL-UX #424).

`_build_sync_report` builds the `sync-check --report` Markdown from the rows the human output
prints (BDL-UX #419, the #395 ruling applied to the report). `_report_verdicts` gives the
table's verdicts: `VERDICTS_WORST_FIRST` from the doc-sync engine, or `SINCE_VERDICTS` under
`--since`, plus any verdict a row carries, zero counts included. `_stale_section` prints the
`### Stale Pairs` table and its closing instructions as before. `_verdict_section` prints every
other row that needs attention under `` ### `<verdict>` rows ``, as the lines `_row_line` and
`_unchecked_line` print for the human output, in a fence longer than any backtick run inside.
`ClosingSentence` is the one object that decides the report's closing sentence (BDL-UX #450,
the owner's ruling of 2026-10-25, with #440 folded in): `ClosingSentence.over` counts the pair
rows read, the `unverified` and the `exempt` ones among them, the reference rows the sentence
speaks of and whether any of those, or an `unchecked` node, needs attention, and `text` names
the rows with
`CheckPopulation.of_clause`. Every pair row `ok` closes `All documentation is up to date.`;
`ok` rows beside `exempt` ones close
`All judged documentation is up to date; N row(s) exempt by declaration, not judged.`;
`exempt` rows alone close `No pair judged; N row(s) exempt by declaration, not judged.`; no
pair row at all closes `No pair read; nothing judged.`, unless a reference row was read, which
the check did judge. A row that needs attention withholds the three sentences over pair rows.
`_report_closing` builds the object for the report from the rows, the `unchecked` nodes, the
reference rows and the population. `_build_sync_report` builds it once, before the table, and
the note under the table counts the rows in `ClosingSentence.counted`'s words
(BDL-UX #461, #465): `the N row(s) the check read`, and beside `unverified` or `exempt` rows
`the N row(s) the check read: M judged, U not verified, K exempt by declaration`, a part that
counts no row left out but the judged one. A row is judged when the check reached a verdict on
it, so `ClosingSentence.judged` counts neither an `unverified` nor an `exempt` row, and the
note and the sentence call the same rows judged. The heading carries `CheckPopulation.of_clause`, so it
names the ref or the staging in the words of the closing line's lead, and so does the
sentence: a narrowed report closes `All documentation of <ref> is up to date.` or
`... of the staged pairs ...`. A narrowed sentence is judged over the narrowed pair rows and
the reference rows `CheckPopulation.references_of` picks for them: a reference document that
is the document of one of those pair rows, which `check_reference_drift` names under
`declared_by` and `pair_doc_path` (BDL-UX #445). Every other reference row, and the
`unchecked` nodes under `--staged`, are the project's and decide only the whole project's
sentence (BDL-UX #442). `_own_references_line` names the picked rows under the project's
reference table, each with its verdict:
``1 of the 3 is a document of steady: `docs/steady.md` (surface_drift).``. A whole-project
report prints no such line. `_stale_remedies` puts a blank line after the re-attest
instruction only when a content remedy follows it, so no two blank lines stand together in the
report.
`_reference_table` counts the reference rows `check_reference_drift` produced, the
project's under every narrowing, by `REFERENCE_VERDICTS_WORST_FIRST` under a line naming their
number, and prints nothing when the project declares no reference document, so that report
carries no reference line; each drifted one is named after the pair sections under
`` ### `surface_drift` rows ``, as `_reference_line` prints it for the human output
(BDL-UX #425).

Every mode of `sync-update` reads a ref through `_read_pairs` — `sync-check`'s run, section
requirements included — and prints its rows through `_row_lines` before it attests anything
(BDL-UX #395). `_attest_rows` serves `--yes`, `--pair`, `--code`, `--all-pairs` and each ref of
`--all`, and prints the claim `attest_ref_rows` makes. The reader, the claim, `_is_attestable`,
`_claimed_by_default`, `_why_named` and the closing line's words are imported from
`application/ref_attestation.py` under these names, because the MCP `mark_synced` tool, a peer
service, reads and attests through the same functions (BDL-UX #403); `_attest_interactively` serves the interactive mode; `_update_ref` and `_update_all`
read the ref again after a write and print the closing line `_closing_line` builds over
`_population_line`: what the run attested, named and left unclaimed, then every row after the
run counted as `sync-check` counts it. `_update_ref` passes `of_one_ref=True`, so the line
names the untracked check's reach as the project's beside the ref's count, and `_update_all`
passes `False`, because it counts the project's rows (BDL-UX #410). Only a
`stale` or `unverified` pair is attested (`_is_attestable`), a sibling's `unverified` only when
the run names it (`_claimed_by_default`). `_report_named` names every other row that is not ok,
with what clears it from `_why_named`, and writes nothing for it, so a `missing` pair no longer
fails the attestation's `NOT NULL` code hash (BDL-UX #399). After a write `_report_left` names
each stale or unverified pair the verdict did not move for, choosing between four causes in
`_why_left`: a sibling waits for the file that moved, the reason is one re-attesting cannot
clear, the pair was outside what the run claimed, or it was attested and the re-check still
found the reason. Every mode exits 0 whatever the verdicts. A reference doc's row is printed by
`_reference_line`, the one wording of `sync-check` and every `sync-update` mode, and
`_update_reference_doc` re-baselines the doc only when its surface moved. A run over one ref
also prints the rows of the ref's own reference documents after its pair rows:
`_references_spoken_of` reads them with `check_reference_drift` and picks them with
`CheckPopulation.references_of`, the rule `--report` uses (BDL-UX #445). `_update_ref` passes
them to `_attest_interactively`, to `_attest_rows` and to `_report_left`, and `_check_only`
prints them before its closing line; `_update_all` passes none, because it prints the
project's drifted ones once, after every ref. `All docs for <ref> are up to date.` and
`Re-checked after attesting: every row of <ref> reads ok.` need each of them `ok` beside every
pair row; the drifted row names the command that clears it (BDL-UX #447). Both sentences ask
`ClosingSentence.every_row_ok`, the object the report's sentence is decided by, so an `exempt`
row withholds them as it keeps the report from calling it up to date (BDL-UX #450). `_pair_label`
is the one rendering of a pair — `doc_path <-> code_path`, or the document alone for a row with
no code file — and every `sync-check` line that names a pair goes through it, so two pairs over
one document never print one line.

The command's own report prints one echo per population and never one echo for two. `_echo_unresolved`
names the rows it could not map onto a bead, `_echo_named_by_an_unresolved_row` the beads whose row it
read and could not resolve, and `_echo_unlisted` the beads no row names at all. The middle one was
missing until the S5 review measured its absence: nearly half the beads reported as carried by no row
had a row `_echo_unresolved` had printed two lines above, so one run made two statements about the same
row. The counts, and the run they were taken on, are in the
[`active-table` component doc](../../../domains/application/components/active-table/DOC.md).

`impact.py` holds three commands over one subject and not three subjects: `impact` derives a
work item's axes from the source and renders the `## Axes` section, `axes` reads a section
back and generates the `refs:` line from it, and `scope-check` (BDL-068 S1.6) compares the
paths a commit stages against the section the work item declared. One document, written by
the first, read by the second and enforced by the third. `axes --refs` renders ONE line for
the whole work item, and its help says so since BDL-UX #245: a work item's axes are the UNION
of its slices' and a bead's scope is a SUBSET chosen for that bead, so this line is the ceiling
a bead's own scope sits inside and never that scope itself. Handing it to every bead would make
every pair share a node and collapse every wave to a wave of one. `scope-check` exits 2 when a path
falls outside and 0 otherwise, and a run that could not find a branch, a work item, an index
or a section prints its reason rather than a clean sheet. Every verdict line ends with `axes
read: N table(s), M row(s), K approved node(s)`, zero included, and `--json` carries the same
counts as `axes_read: {tables, rows, approved}` (BDL-UX #316); a section read as zero rows is
`NOT CHECKED` with a reason that opens with `0 axes read:`, exit 0. `--base [REF]` (BDL-083 S1d) judges
the branch instead of the staged paths: against REF, or without one against the merge-base
with the branch it was cut from, else the trunk (`application.scope_base`); `--since REF` is
the same as `--base REF`. The header and the JSON `base` object name the base, the rule that
chose it and the files it attributed to the parent branch. `review-brief` takes the same base
unless `--since` names one, prints it as its `Base:` line and carries it as `base` in JSON. `--porcelain` LEADS with that line,
marked `# ` and on standard output, whether the run compared anything or not: the reason used
to go to standard error alone, and the pre-commit hook reads the command as `2>/dev/null`, so
a clean run and an unattributable one were the same empty string there and the gate printed
the same nothing for both (`beadloom-0mdo.32`, the residue of `beadloom-mr2l.81`). A finding
line opens with a project-relative path, so the marker separates the two without either side
parsing the other.

The pre-commit hook `install-hooks` writes calls it with `--porcelain`; it WARNS in both hook
modes, including the blocking one. Measured over the eleven commits of `features/BDL-068`
before the reader was written — 52 paths, of which 11 have an owner in the graph and 41 have none, 0 findings — the
false-positive rate is zero, and that is still not enough to block on: only two of those
commits touched an owned path at all, and one work item in 64 carries a `## Axes` section
today, so a check that blocked would meet a repository that cannot satisfy it and be answered
with `--no-verify`.

Every module carries `# beadloom:component=cli-commands`, so a module added here
without one is reported by `module-coverage` rather than joining the graph
silently.

## The one adapter these commands wire in

The rule above — parse, call one entry point, render — has one deliberate
exception, and it is a wiring decision rather than a computation. `ci` constructs
`services.guard_probes.BdWorkTracker` and hands it to `run_ci_gate`, because the
Gate's ownership report (BDL-068 S6) has to ask the tracker which beads are
claimed and the `bd` seam lives in THIS layer: `architecture-layers` (severity
`error`) forbids the application layer from importing it. The command decides
nothing about ownership; it supplies the port and renders the block the
application layer computed, under the verdict beside the room and coverage lines.
`--format json` carries the same report as `ownership`, and `--format github`
renders the same sentences one `::notice::` each — the rule the attribution was
made by first, then the commit it was compared against, then one per owning bead:
`owned by <bead>: N finding(s) introduced, M present before this commit, by the files its commits changed`
(BDL-UX #329; the base comparison since BDL-083 S4, BDL-UX #400).
It is the same arrangement `guard` already uses for the flow guards.

## The one command that ends in a verdict

`init` renders its summary and then runs one more application call before it returns: the
Gate's `lint_step` over the graph it has just written, exiting 1 when the graph fails the
rules on disk (BDL-067, closing BDL-UX #192). The check stays
in the application layer and this module only calls it and renders its findings, so the rule
above holds — but the exit code is a decision this command makes, and every branch that writes
a file under `.beadloom/_graph/` makes it: `--yes` in any mode, `--bootstrap`, `--import`, and
the default interactive wizard.

`init` also hands the re-index IN. Both init entry points take it as a required keyword
argument and this command supplies `application.reindex.reindex`, because onboarding is a
domain and the re-index is an application use case: the domain importing it ran against the
declared direction `services → application → domains → infrastructure`, and it was the only
import in this repository that did so (BDL-070 `beadloom-46am`, which holds the measurement —
a count of judged edges moves with every commit and is not a fact this document can keep). A service sits above both
and reaches down to each, which is what makes this the right place to resolve it. Nothing about
WHEN the re-index runs moved: it still runs inside `init_flow`, after every block that writes a
graph file, which is what the verdict above depends on.

The enumeration is over branches that WRITE rather than over branches that bootstrap, since
BDL-067 `.17`. Until then the guard was `"bootstrap" in result` and `--import` was carved out
on a stated reason — it re-indexed nothing, so there was no index of its own output to judge —
while `--yes --mode import` was carved out on another: both headlines opened with *the graph
this command just wrote*, and that run wrote no bootstrap graph and no rules. Both reasons
held only until the next `init` on the same tree. The wizard's re-init does not delete
`.beadloom/`, so an `imported.yml` from an earlier run survived into a later bootstrap that
wrote `domain-needs-parent` and met the unparented nodes — reported by a run that had written
neither them nor `import_docs` (the review of `.16`, major 2). The `--import` branch now
re-indexes what it wrote before judging it, which removes the reason rather than the check.

Stated because it is the limit of that change: judging every writing run does not make the
import-only run report its own orphans. On a virgin tree it writes no `rules.yml`, so
`lint_step` evaluates nothing and passes honestly. What the change buys is that no branch is
excluded by an accident of another module, and that the run which does meet the rule describes
it truthfully.

The wizard was added in BDL-067 `.6` — the verdict shipped at two call sites because the
covering tests counted the two **bindings** of `bootstrap_project` rather than the branches,
and the wizard shares the `--yes` binding. It is skipped on exactly one path, the wizard's
`edit` review answer, where the graph has just been handed to the user to edit and nothing has
re-indexed.

Whether a verdict is owed is asked of the TREE, not of the branch, since BDL-067 `.21`: the
verdict returns without linting when nothing under `.beadloom/_graph/` changed between the
start of the run and the verdict, using the digest it already takes to answer whose failure it
is. That replaced a branch answering the same question by its position in the source, which is
how the wizard's `cancel` answer came to write `services.yml` and `rules.yml` — both are
written before "Proceed with this graph?" is asked — and then exit 0 through `sys.exit(0)`
with no verdict at all (the review of `.20`, major 2). `init` now contains no `sys.exit`, so
the cancelled result reaches the same guard as every other wizard answer, and the wizard's
OTHER cancelled answer, the re-init prompt asked before any writer runs, is correctly left
unjudged: reporting there would name an existing tree's failures under a withdrawal line
stating that a scaffold was written.

Each evaluated-rule line names the rule, the violating node, and the graph file that node was
written into, read off `.beadloom/_graph/*.yml` rather than off any writer's return value. It
named `services.yml` by habit until BDL-067 `.14`, and the review of `.13` measured the cost:
the failing node was `payments`, written by the import step into `imported.yml`, and the
adopter was sent to two files that do not contain it. The `node` key the line reads comes from
the shared finding shape; before `.14` the node was named only inside the English of `why`.
The line that pre-empts the adopter's next command states the step's name and its summary —
`` `beadloom ci` will fail its lint step: <summary>`` — rather than quoting a rendering of it.
`ci` picks `rich` only on a TTY and `github` otherwise, and the github renderer builds its own
step line instead of calling `gate_step_line`, so quoting `gate_step_line` was wrong in exactly
the scripted context `--yes` serves: one non-TTY shell had `init` promise
`[FAIL] lint: 2 error(s), 0 warning(s)` where `ci` printed
`::notice::lint FAIL: 2 error(s), 0 warning(s)` (the review of `.16`, the minor). The name and
the summary are the two fields every renderer reads off the step, so a sentence built from them
survives all three and any renderer added later.

Two shapes of failure are rendered separately. Rules that were evaluated and failed are named
as rules; a `rules.yml` the loader refuses is rendered as the loader's complaint, because the
finding the Gate raises there carries the step's own name (`lint`) in `rule` and the reason in
`why` — printing the name told an adopter with a hand-edited rules file that a rule called
`lint` had failed.

The evaluated-rule report also names **whose** the failure is, from two facts about the tree
rather than from one boolean about a writer's return value. `init` samples
`.beadloom/_graph/` before any writer runs (`_graph_sample`) and again at verdict time, at two
grains at once: the FILE grain (`_graph_files_now`, a digest of each file's bytes) and the NODE
grain (`_graph_nodes_now`, a digest of each node as written, keyed by ref_id). The headline's two
halves and the sentence under them are then chosen from `(this run wrote the failing node, this
run wrote rules.yml)` through `_GRAPH_HALF`, `_RULES_HALF` and `_ATTRIBUTION` — tables over the
full product, so a corner cannot be left unwritten. Only the corner where both are this run's
calls the red a defect in Beadloom's bootstrap and asks for a report. The other three name what
was already there and ask for nothing.

Each of those three denials is made at the grain its own half of the key is read at, which is
what keeps it checkable against the tree: the two corners chosen by the NODE deny writing the
node, and the corner chosen by `rules.yml` denies writing that file. Both node-chosen sentences
said `graph file(s)` until BDL-067 `.27` — `.24` moved the key to the node and left the words
behind, so the claim no longer followed from what selected it. MEASURED by the review of `.26`,
twice: a run that rewrote an inherited graph file in order to annotate the failing node's
sibling then told the adopter it had not written that file, while `git diff` showed it modified.

The two grains answer different questions and neither can answer the other's, which is why they
are sampled together in one place rather than separately. The FILE grain answers the verdict's
precondition — did this run change the adopter's tree at all — and the `rules.yml` half, since a
rules file holds no nodes and the file is its grain. The NODE grain answers whether this run
produced the node that fails, and it took that half over in BDL-067 `.24`, by the decision of the
review of `.23` (major 4). Read at the file grain, that half said yes whenever any writer touched
the file the failing node happened to sit in — and `generate_skeletons` touches inherited files by
default, since it writes a README for every node in the tree that has none and patches `docs:`
back into that node's file. So a node no writer in this run produced, sharing a file with a node
that gained a `docs:` field, was announced as *the graph this command just wrote* and the adopter
was asked to file a bug report about it, on the common path.

`created or changed` rather than `created`: a node this run rewrote into failing — a `kind` or
`source` change on a ref_id that was already there — stays ours, so the instrument's error
direction is not "hide our own defect".

MEASURED at `.24`, and stated because the decision predicted otherwise: the finer grain does not
move the case where the annotated node IS the failing node. `generate_skeletons` writes the
`docs:` field into that node's own entry, so the node is one this run changed at either grain, and
`init --bootstrap` over an inherited undocumented orphan still asks for a bug report. What the
finer grain does move is the case where the annotated node and the failing node are different
nodes in one file, which is the ordinary shape of an inherited graph file. Both are pinned in
`tests/test_init_report_says_whose_failure_it_is.py`.

Until BDL-067 `.17` a single boolean about `rules.yml` chose both sentences, and there was no
counterpart for the node: a run that bootstrapped over an inherited `imported.yml` said *the
graph this command just wrote* about nodes it had not written and asked the adopter to file a
bug against `import_docs`, which had not run (the review of `.16`, major 2). The digest is read
off the directory rather than off any writer's return value for the same reason
`_graph_file_of_each_node` reads the files: the point is to cover writers this module does not
know about, and `init` gained a second one four waves into this epic. Its two limitations are
stated in the docstring. A file rewritten byte-for-byte with what was already there reads as one
this run did not write — and in that case both answers name the same rules and the same nodes. A
file that cannot be read is left out of the digest rather than digested, so a file unreadable
before the run and readable after it reads as one this run wrote. `.6` established the rules half and applied it to the unloadable-rules branch alone,
which is how the evaluated-rules branch went on blaming Beadloom for a hand-written
`service-needs-parent` until `.9` — measured by the review of `.8` on a scratch TypeScript
project.

`WITHDRAWN_COMPLETION_CLAIM` is printed by the verdict itself, so no branch can decline it.
Every branch has announced a scaffold by the time the verdict runs: the wizard's
`Initialization complete!` and `Next steps:`, `--bootstrap`'s four check marks, `--yes`'s
`Initialized beadloom (mode: ...)` and summary, `--import`'s `Classified N documents`. Until
BDL-067 `.17` it was a `claim_to_withdraw` argument that one of the call sites passed, under a
docstring asserting that the `--bootstrap` branch took its verdict first and never made the
claim — it makes it, four check marks and then the error with no withdrawal, measured by the
review of `.16` (major 3). That false sentence is why the omission read as a decision for two
waves. The line is printed here rather than inside `interactive_init`, which would put a
services-layer decision in the onboarding domain.

That one line precedes **both** report shapes, so it states only what is true of both: the
check did not pass. Until BDL-067 `.12` it read `it does not pass the rules it is checked
against:` and opened the unloadable-rules report, whose next two lines say the graph was not
checked and that no rule was evaluated — the review of `.11` measured the contradiction on two
different unloadable files, so it was the branch and not one parse error. The colon went with
the claim: it promised the list of failing rules that `_report_rules_the_graph_fails` prints
and this branch does not. A second withdrawal string for the second shape was rejected for the
reason `RULES_CONFIG_ERROR` is shared at all — two strings to keep in step is how they drift.
The assertions that hold this are stated over the line as printed rather than over the
constant, so a second string added later is judged by the same claim.

## Related

- `cli` — the registration shell this component is wired into
  ([docs/services/cli.md](../../cli.md))
- `guard-probes`, `bd-seam` — the other two `services`-layer components

`issue_number.py` is the one surface that WRITES rather than reports. `allocate` takes the next number in a numbered issue log by creating one claim file per number with `O_CREAT | O_EXCL`, so two writers racing receive two numbers instead of one; `check` runs the three legs the Gate's `issue-log` step runs. Both refuse a project that declares no `issue_log:` block rather than guessing a path, and `allocate` exits 2 naming the key (BDL-068 S6, BDL-UX #187). Since `beadloom-rqma.8` both also tell a project that declared the block BADLY from one that declared nothing: a misspelled `ledger:` makes `allocate` exit 2 with the entry, the key it lacks and the keys it has, and makes `check` exit 1 with `1 entr(ies) declared, 1 unusable — no leg ran.` rather than the `No duplicate, unwritten or unclaimed number.` it used to print, at exit 0, over a log it had never opened (BDL-UX #270, closed on the Gate leg one bead earlier and on these two here). `beadloom-rqma.9` added the third state to `check`: over a `.beadloom/config.yml` it could not read at all it said `Whether this project declares an issue log is unknown — no leg ran.` instead of the opt-out's own sentence, at exit 0 and with `"undetermined": true` in the payload, because a check that never saw the key cannot assert an opt-out. Since `beadloom-6xdt` `check` takes its exit code from the Gate's own `issue-log` step (`application/gate_issue_log.py:step_issue_log`) rather than deciding it twice: over a declared log the tree does not hold it printed "no leg ran" at exit 0 while the Gate failed the step, and it now exits 1 with the Gate's finding (BDL-UX #331). `check`'s verdict names the population it did NOT reach: the entries below the ledger's floor, which `unclaimed-number` skips by design, and the numbers it cannot account for, spelled out rather than counted and bounded so an adopter with a hundred gaps gets a line they can read (BDL-UX #267).

`bd_calls.py` renders the derived `bd` call-site population that `bd_seam` computes. BDL-068's
CONTEXT Q4 decided the shape: an External `bd` finding is answered by deriving our own call
sites and stating what each assumes about the answer, never by a wrapper, because a wrapper is
a second thing to keep in step with upstream and a derived population fails on a call site
added later. `beadloom bd-calls` prints the population by channel, the verdict counts, the
selected sites and the regions the derivation did not reach; `--assumption` and `--unsettled`
narrow it, `--json` emits the same facts as data, and `--strict` turns an unsettled site into
exit 1. The default is exit 0 over unsettled sites, because most of them are instructions to a
person and the fix for an instruction is a role duty rather than an exit code. `--assumption`
with a name the derivation does not judge exits 2 rather than printing an empty list, which
would read as "no site makes that assumption". Measured on this repository: 278 sites, 12 in
Python, 264 in instructing artifacts and 2 in `.git/hooks/`.
