# The Public API

<!-- beadloom:watches=cli -->

Beadloom's version number follows [Semantic Versioning](https://semver.org/).
The standard's first rule is that the software declares a public API, because a version number is
a promise about that API and about nothing else. This document is the declaration. The
*Public API* section of [`CONTRIBUTING.md`](../../CONTRIBUTING.md#public-api) holds the same list,
and each release's section of [`CHANGELOG.md`](../../CHANGELOG.md) classifies its changes against
it.

The composition below is the owner's ruling of 2026-10-08. A change to the list is itself a change
to the promise, so it is made by the owner and recorded in the change log of the release that
makes it.

---

## Workflow changes

The 10.0.0 candidate removes commands, MCP tools and generated files. It also
changes exit codes on existing inputs. These changes are **unreleased**. Follow the
[upgrade and recovery guide](workflow-upgrade.md) for a single project-wide conversion.
Older development notes about regenerating adapters or calling `complete_bead`
describe intermediate builds.

### Commands and exit codes

| Surface | Change |
|---|---|
| `setup-agentic-flow`, `setup-rules`, `setup-mcp` | Removed with all their options. Each is an unknown command, exit 2. |
| `init` | Bootstrap leaves client settings alone. All modes refuse a declared workflow, including `--force`, with exit 1. |
| `config-check --fix` | Can create missing project guidance. Leaves existing unverified edits and client files intact. Blocking drift after repair still exits 1. |
| `prime --update` | Regenerates `.beadloom/AGENTS.md` with the current catalog. It does not refresh client adapters. |
| `active-sync` | Requires `--check`. Direct repair, `--stage` and `--no-export` exit 1. A check exits 1 for drift, 0 for agreement or a reported skip. |
| `issue-number allocate` | Exits 2 for a declared workflow. The writer reserves numbers from checkpoint observations. Standalone allocation for other issue logs remains available. |
| `install-hooks` | Resolves Git's effective path, verifies invocation on install and exits 1 on conflicts or unavailable verification. Pre-commit only inspects ACTIVE. |
| `ci` | A declared workflow requires trusted evidence. Missing evidence or a failed verification exits 1. A legacy `tools` declaration alone produces a local diagnostic skip. |
| `setup-branch-protection` | The default required list drops `ai-techwriter`. Reapplying replaces the set. Pass the full list with repeated `--check` to keep it. |
| `mcp-serve` | Starts without an index. Architecture calls then return an in-band error until indexed. |

[`beadloom flow`](../services/cli.md#workflow-discovery) adds discovery and read-only
`templates`. The `task-init`, `coordinator` and `checkpoint` subcommands also accept
`--request -`, a versioned JSON object on stdin. Exit 0 means `ok`, 1 means `refused`,
`conflict` or `partial` and 2 means `invalid` or `unavailable`. A partial write names the
verified and pending effects. See [managed transitions](../services/cli.md#managed-transitions).

### MCP and generated files

The [MCP catalog](../services/mcp.md#managed-workflow) replaces `task_init`,
`bead_context`, `complete_bead` and `checkpoint` with `work_inspect` and `work_apply`.
Old calls return `outcome=refused` and `reason=outside_workflow` even before conversion.
The general server retains the architecture tools. A scoped executor sees only the
workflow pair. A client must inspect the assignment and obtain an authorised request
template. The former one-call creation and completion contracts have no aliases.

The `work` mapping accepts integer `version: 1`, a stable `project_id` and an optional
project-relative `root` (default `development/docs/features`). Declare it once in
`.beadloom/config.yml` or `.beadloom/flow.yml`. Combining `work` with `flow.yml`'s
old `tools` selection is invalid. The declaration alone grants no access.

Bootstrap generates `.beadloom/AGENTS.md` with the new tool list. Setup and repair
no longer generate client instructions, role adapters, command files, hook registrations,
MCP settings or a client manifest. The converted project has one planning tree,
`ROADMAP.md`, authoritative `Issues/<number>.md` records and a generated `Issues.md`.
The writer maintains ACTIVE and the tracker projection. Local Git hooks, MCP transport,
`setup-ai-techwriter` and `setup-branch-protection` remain optional. None supplies the
trusted host. The offline source kit and the private journal are operator internals.

## What is public

1. **The commands, their options and their exit codes.** Every `beadloom` command and subcommand,
   every option it accepts, and the exit code it returns for a given input. The reference is
   [`docs/services/cli.md`](../services/cli.md) and `beadloom <command> --help`.
   The [workflow changes](#workflow-changes) supersede earlier unreleased setup behaviour.
   Added in 9.0.0 (BDL-080 S3c): the value `fsd` of `init --preset`, beside
   `monolith`, `microservices` and `monorepo`.
   Changed in the 10.0.0 candidate (BDL-083 S1), each under
   *Breaking* in the change log: the pre-push hook without `beadloom` on its `PATH` (0 → 1),
   `issue-number check` over a declared log the tree does not hold (0 → 1), and
   `lint --fail-on-warn` over an import rule with nothing to ban (1 → 0).
   Changed in the 10.0.0 candidate (BDL-083 S2), each under
   *Breaking* in the change log with its measurement:
   - the pre-push hook exits 1 on a push whose exported `.beads/issues.jsonl` holds the merge
     slot for a bead the push carries (0 → 1, RFC D12);
   - `waves` exits 1 when the merge slot is held by a bead the tracker lists as closed (0 → 1);
   - `clean-room --carry <path>`, where HEAD holds the path as a file and the working tree does
     not, builds the room with the path deleted (2 → 0 or 1, also for a path `--rebuild`
     remembers);
   - `config-check` and `ci` in a `git worktree` or a clean room of a project whose root
     manifest does not name it (1 → 0, RFC D7);
   - `init` in every mode, `doctor` and `sync-check --since` on a project root below the git
     root (0 → 1), and `ci` and the pre-push hook through the doctor step;
   - `doctor` exits 1 on any `ERROR` row, not only the git-root one, the rule the Gate's
     doctor step already applied;
   - before conversion, `config-check` can detect missing composed layers in an older
     installation (0 → 1, RFC D13). Review the files as migration inputs.
   Command added (BDL-083 S2g, unreleased): `landing-check [--stdin] [--project DIR]`, exit 0
   when no ref of the push lands its own hold, 1 when one does, 2 when the push could not be
   judged.
   Changed in the 10.0.0 candidate (BDL-083 S4), each under
   *Breaking* in the change log with its measurement:
   - `sync-check` exits 0 where the pair that moved is a test, a helper or a runner
     configuration under a recorded test root or a test beside the code (2 → 0, BDL-UX #349,
     #366), where a file another node owns was read as the directory's (2 → 0, #342, #347),
     and on a freshly indexed tree whose code holds CRLF line endings (2 → 0, #370);
   - `sync-check` exits 0 on a document edited after the index beside code that did not move,
     whose pairs read `doc_changed` where they read `stale (hash_changed)` (2 → 0, #392), and so
     does the pre-commit hook's `sync-check --staged` over a commit that stages that document;
     `sync-update <ref> --yes` attests no such pair, where it attested them as stale;
   - `sync-check` exits 2 on a code edit made after the reindex that recorded a document edit,
     on the second run as on the first (0 → 2, #361), on a committed code edit after a reindex
     over an index no check had read (0 → 2, #373), on a line-ending conversion against an
     attested baseline and under `--since` (0 → 2, #370), on the pairs a narrowed
     `sync-update --pair --code` did not name (0 → 2, #372), and on a committed source file
     the index has not read that is not a `*.py` directly in the node's directory (0 → 2,
     #375);
   - `sync-update <ref> --yes`, and its `--pair`, `--code` and `--all-pairs` forms, over a ref
     holding a pair whose code file is gone exit 0 and name the pair, where they crashed with
     `sqlite3.IntegrityError` (1 → 0, #399); every mode of `sync-update` attests only a stale
     or an unverified pair and names the rest (#395);
   - `scope-check` on an `## Axes` section read as zero rows exits 0 with `NOT CHECKED`
     (2 → 0, #316), a false finding removed on every owned path;
   - `lint` reads `test_edges:` on a `layers` rule, a key 9.0.0 accepted by ignoring it:
     `exclude` leaves out the edges only tests import through (1 → 0 where only such an edge
     crossed), and any value other than `include` and `exclude` is refused as a configuration
     error (exit 2, #338);
   - an import from a file another node owns is attributed to that node, a Go package import to
     the owner of the package's first file included (#342, #383), so a `lint` verdict over the
     moved edges can move on a project nobody edited.
   `doctor`'s exit code does not move against 9.0.0 over an index table it cannot read: its row
   reads `[not run]` where 9.0.0 read `[ok] Every indexed path is POSIX.`, beside an `[ok]` row
   naming the tables it read clean (BDL-UX #380, #384, #393).
2. **The keys of `.beadloom/config.yml`.** Every key a command reads, and the values each key
   accepts. A key is documented in the reference of the node whose code reads it: `tests:` in the
   [test-mapping SPEC](../domains/context-oracle/features/test-mapping/SPEC.md), `site:` in the
   [site-generation SPEC](../domains/application/features/site-generation/SPEC.md).
   The 10.0.0 candidate adds [`docs_audit.ignore[].contexts`](../domains/doc-sync/features/docs-audit/SPEC.md#restrict-an-exception-to-reviewed-text).
   This optional list of literal excerpts narrows an exception to reviewed
   wording. Existing three-key rules keep their original scope.
   Keys added in 9.0.0 (BDL-080 S4d): `site.logo`, the path of the project's SVG or
   PNG logo relative to its root, shown in the portal's nav; `site.powered_by`, `true` or
   `false`, the "Powered by Beadloom" footer; and `site.repo_icon`, the icon beside the
   header's repository link. `site.repo_icon` takes a value vocabulary: `github`, `gitlab`,
   `bitbucket`, `codeberg`, `gitea`, `azuredevops`, `git`. Without it the icon is read from the
   host of `site.repo_url`, which gives `azuredevops` for an Azure DevOps host as it has since
   the release that declared this API. BDL-080 S4e let `site.repo_icon` name it for a
   self-hosted server. `site.logo` is the portal's favicon too (BDL-080 S4e); without it, or
   when the file is Beadloom's own square icon byte for byte, the favicon is Beadloom's (the
   owner accepted that rule on 2026-10-10, `beadloom-e1xo`): the theme-adaptive SVG and a PNG
   per colour scheme under `public/brand/`.
   Key added in 9.0.0 (BDL-080 S3a): `imports.aliases`, a mapping of an import alias
   to a folder or file relative to the project root (`.` for the root), read by the reindex
   ([reindex SPEC](../domains/application/features/reindex/SPEC.md#import-aliases)) for the
   import resolver, whose
   [SPEC](../domains/graph/features/import-resolver/SPEC.md#non-relative-jsts-specifiers) says
   how an alias is matched.
   An unknown key under `imports:`, an alias that is a pattern or a path, and a value that names
   nothing in the project are refused by `config-check` and the Gate, with exit code 1.
   Earlier releases accepted an `imports:` block by ignoring it, so that refusal is a
   configuration that was accepted and is now refused, and the change log of 9.0.0 lists it
   under *Breaking*.
   The same holds of every key a release accepts by ignoring it: the next major version may
   read it or refuse it. 9.0.0 does so for four places, each under *Breaking*: the `imports:`
   block, `scope:` and `title:` on a `layers` rule, and `tag_prefix` beside `kind` in a node
   matcher.
   Keys added in the 10.0.0 candidate (BDL-083 S2):
   `project_name`, read before a root manifest for the legacy project-name comparison
   (S2c, the
   [project-name DOC](../domains/onboarding/components/project-name/DOC.md)); and
   `rooms.pipelines`, a list with the vocabulary `github`, `gitlab`, naming the pipeline files
   the room census and the Gate's coverage statement read, every file present when unset (S2F1,
   the [verdict-room DOC](../domains/application/components/verdict-room/DOC.md)). A project
   that holds both `.github/workflows/` and `.gitlab-ci.yml` and declares no key gains the
   GitLab rooms: a finding-set move in a report that moves no exit code.
3. **The keys and the value vocabularies of the JSON outputs**: `ctx --json`, `status --json`,
   the debt report (`status --debt-report --json`) and `export`, whose artifact is JSON without
   an option. A vocabulary is the set of values a key can take. The activity level is one:
   `hot`, `warm`, `cool`, `quiet`, `dormant`. A script that matches on a value depends on the
   vocabulary as much as on the key that carries it. The portal's other JSON files,
   `dashboard.data.json` and `landscape.data.json`, are not outputs on this list: their keys
   carry no promise (item 5).
   Key added in the 10.0.0 candidate (BDL-082 S1a): an edge of
   `export` carries `via` with the
   vocabulary `@x` when every import behind the edge goes through the target slice's `@x`
   cross-import API, and no `via` key otherwise. The export stays `schema_version` 2.
   Changed in the 10.0.0 candidate (BDL-083 S4), under *Breaking*
   in the change log: `status --json` `stale_count` counts the pairs the index records as
   `stale`, where it counted stale and missing pairs together (a value that keeps its name and
   changes its meaning), and the key `missing_count` counts the missing ones (BDL-UX #362). The
   debt report counts stale PAIRS under `doc_gaps.stale`, where it counted nodes, so its score
   and a `--fail-if score>N` verdict can move on a project nobody edited.
   Changed in the 10.0.0 candidate (BDL-083 S4), under *Breaking*:
   after a `sync-check` over a document edited since the index beside code that did not move,
   `status --json` `stale_count` and the debt report's `doc_gaps.stale` no longer count that
   document's pairs, because the check records them `ok` (BDL-UX #392). A `--fail-if score>N`
   verdict can move on such a tree.
   Key added in the 10.0.0 candidate (BDL-083 S4): an edge of
   `export` and of `ctx --json` carries `from_tests: true` when every importer behind it is a
   recorded test file, and no `from_tests` key otherwise (BDL-UX #338). The export stays
   `schema_version` 2. A test whose mirror several test roots resolve leaves the `test_files`
   of `ctx --json` unless exactly one root holds its module file (BDL-UX #339).
   The other JSON outputs keep no promise, and that includes the keys S4 added to them:
   `instrument`, the beadloom that measured a run, in `ci`, `sync-check`, `lint`,
   `scope-check`, `docs quality` and `waves` (BDL-UX #374); `axes_read` in `scope-check --json`
   (#316); `axes.blocks[]` in `waves --json` (#368); `summary.untracked_check`,
   `summary.scope` and the unchecked reason `only_test_files` in `sync-check --json`
   (#375, #412, #439, #366), and `layer_populations[].from_tests` and
   `excluded_tests` in `lint --format json` (#338).

   For stored baselines, [`sync-check --json`](../services/cli.md#beadloom-sync-check)
   includes `summary.scope` even when no pair matches. The object has two fields.
   `ref` is the selected ref ID or null. `staged` is a boolean indicating whether
   Git supplied the staged paths and the filter was applied. A whole-project
   run returns `{"ref": null, "staged": false}`. Read the fields directly.
   `--since` omits this object.
4. **The MCP tools** the server lists, with their arguments and the keys of what they return. The
   reference is [`docs/services/mcp.md`](../services/mcp.md). The [new workflow pair](#mcp-and-generated-files)
   supersedes the unreleased BDL-083 changes to the retired `complete_bead` result.
   Changed in the 10.0.0 candidate (BDL-083 S4). A row of
   `sync_check` carries exactly `status`, `ref_id`, `doc_path`, `code_path`, `reason` and
   `baseline`, then `details` on a row that has any, the keys `sync-check --json` gives its
   pair (`beadloom-j93v`). An `incomplete` row carries `baseline` with the value `index`, a key
   the 9.0.0 tool did not return on such a row. The internal keys `unread` and `untracked`
   reached no release. `mark_synced` keeps its one argument, `ref_id`, and gains the keys
   `attested`, `named`, `unclaimed`, `counts` and `summary` (BDL-UX #403). A value whose meaning
   changed, under *Breaking* in the change log: `pairs_synced` counts the pairs the call
   attested, only stale or unverified ones, where 9.0.0 counted every pair of the ref it wrote,
   and the call over a pair whose code file is gone answers where it raised
   `sqlite3.IntegrityError`. In what `why` returns, a flattened node reached through an edge only
   tests import through carries `edge_from_tests: true`, and `impact_summary` gains
   `test_edges`, zero included (BDL-UX #338). `get_status` keeps its keys, and its `stale_count` is the number `status --json` now
   gives under the same name.
   Value added in the 10.0.0 candidate (BDL-083 S4): a row of
   `sync_check` takes `doc_changed` as its `status` and its `reason`, with `details` naming
   `beadloom reindex`, for a pair whose document changed after the index beside code that did
   not move, where the 9.0.0 tool returned `stale` and `hash_changed` (BDL-UX #392).
5. **The portal data file's schema**: the `schema_version` the generator writes and the keys under
   it. The reference is
   [`docs/services/vitepress-site/architecture-data.md`](../services/vitepress-site/architecture-data.md).
   Key added in 9.0.0 (BDL-080 S4c): the top-level `source_ref`, the revision the source links
   name, present when the file carries source links. It is
   `{commit, linked, pushed}`: `commit` is the full hash the portal was built from; `pushed` is
   `true` or `false`, and `false` only when git says no branch of `origin` holds the commit;
   `linked` is the revision every source link names, either the same hash as `commit` (a pushed
   commit, or an unpublished one no branch stands in for) or the name of a branch on `origin`
   (the branch's upstream when it is on `origin`, `origin`'s branch of the same name, or
   `origin`'s default branch). Both are judged by `origin`'s branches only, even when
   `site.repo_url` names a repository on another forge (a decision of BDL-080 that may be
   revisited).
   Keys added in 9.0.0 (BDL-080 S4a): the top-level `lint`, lint's reach over the whole
   project, `{errors, warnings, nodes_with_findings, nodeless}`, where each entry of `nodeless`
   is `{rule, severity, message, file, line}` and `severity` takes the vocabulary `error`,
   `warn`; it is omitted when lint did not run. And a node's `debt.inside`, the debt of the
   nodes inside a box without the box's own, `{nodes, score, by_reason}`, where `by_reason`
   is keyed by the debt report's reasons; it is present on a node another node is `part_of`.
   Value added in the 10.0.0 candidate (BDL-083 S1b): `severity`
   also takes `info`, carried by a `nothing_to_ban` statement, a `forbid_import` or
   `test_import_boundary` rule that can match an import path and matches none today. A
   statement at `info` counts in neither `lint.errors` nor `lint.warnings`.
   `dashboard.data.json` and `landscape.data.json` are not this file and are not on this list.
   The keys BDL-080 added to the first, `lint.nodes_with_findings`, `lint.nodeless` and the
   top-level `pages`, are described in
   [`dashboard-data.md`](../services/vitepress-site/dashboard-data.md), the second is described
   in [`landscape-data.md`](../services/vitepress-site/landscape-data.md), and neither carries a
   promise.
   The doctor figures BDL-083 S4 added to `dashboard.data.json`, `doctor.not_run` and
   `doctor.not_run_checks` (BDL-UX #384), and `doctor.partly_run` and
   `doctor.partly_run_checks` (BDL-UX #387), are described there on the same terms.
   Key added in the 10.0.0 candidate (BDL-082 S1a): a `depends_on`
   edge carries `via` with the
   vocabulary `@x`, on the same edges and with the same meaning as in `export` (item 3), beside
   `violation`. The file stays schema 2.
   Key added in the 10.0.0 candidate (BDL-083 S4): a `depends_on`
   edge carries `from_tests: true` on the same edges and with the same meaning as in `export`
   (item 3, BDL-UX #338). The file stays schema 2.
6. **The files generated for an adopter** include what `init`, `docs site`, `docs generate`,
   `install-hooks` and the managed workflow write into a project, their paths and what
   they mean to the project that receives them. That covers every file
   `init` writes, the [workflow documents](#mcp-and-generated-files) and the portal's entry files
   that `docs site` writes: `package.json`, the data files under `public/` and the pages. It
   does not cover the internal paths of the scaffold's theme under `.vitepress/theme/`, which
   follow the viewer's own slices and move when a slice is cut. A promise about them would make
   every refactoring of the viewer a major release (owner's ruling, 2026-10-10), so the change
   log of 9.0.0 lists the 42 theme files that release renamed or moved under *Changed*. A file
   of yours under `.beadloom/site/` that replaces a theme file is tied to that file's path: it
   is copied to the same path on every run whether or not the theme still ships a file there.
   Added in 9.0.0 (BDL-080 S3): for a Feature-Sliced frontend, `init` writes nine rules
   into `.beadloom/_graph/rules.yml`, two of them of rule types new in this release,
   `slice_public_api: {tags}` and `slice_shape: {tags, segments}` (the
   [rule-engine SPEC](../domains/graph/features/rule-engine/SPEC.md) is their reference); a
   `lint:fsd` script in `package.json`; and, for any project whose `babel.config.*`,
   `.babelrc` or `vite.config.*` declares aliases, the `imports.aliases` block of
   `.beadloom/config.yml`.
   Changed in the 10.0.0 candidate (BDL-082 S2a): for a
   Feature-Sliced frontend `init` writes eight rules where 9.0.0 wrote nine. The cohesion
   check for `pages` is no longer written, `fsd-public-api` also carries `fsd-shared` and
   `fsd-app`, and `fsd-slice-shape` is written with `discouraged:`. A slice inside a slice
   group is a node of its own, `<layer>-<group>-<slice>`. `init` writes `rules.yml` only where
   none exists, so a project initialised by 9.0.0 keeps the file it has.
   Key added in the 10.0.0 candidate (BDL-082 S1b): `discouraged:`
   of a `slice_shape` rule, a
   list of folder names a slice's top is discouraged from holding. Omitted, it is the 69 names
   of the `segments-by-purpose` rule of `@feature-sliced/steiger-plugin`, in the release the
   portal scaffold pins. `segments:` keeps its
   meaning as the known-good set. The FSD rules follow the specification's text where it and
   Steiger differ: `@x` is accepted on the entities layer only, an `@x` API is open to the one
   slice it names, an `@x` pair declared in the graph YAML is a crossing, and `app/store` is
   no finding. The
   [rule-engine SPEC](../domains/graph/features/rule-engine/SPEC.md#where-beadloom-and-steiger-differ)
   lists the differences as measured.
   Changed in the 10.0.0 candidate (BDL-083 S2):
   the pre-push hook `install-hooks` writes runs `beadloom landing-check --stdin` before
   the Gate (S2g). Client-specific files composed in S2 are now migration inputs.
   Changed in the 10.0.0 candidate (BDL-083 S4): both hooks
   `install-hooks` writes run the project's own `.venv/bin/beadloom` (or
   `.venv/Scripts/beadloom.exe`) beside the repository's top level when it is there, and the
   `beadloom` on the `PATH` only otherwise, chosen each time the hook runs. The pre-commit hook
   prints `Beadloom pre-commit checks run <path>`, and the pre-push hook adds `-- run by <path>`
   after the landing-check and the Gate verdicts (BDL-UX #374). `init` reads a folder as source
   by the extensions the index reads, Swift aside, so a folder holding only `.mjs`, `.cjs`,
   `.kts` or C, C++ or Objective-C files is written as a scan path with its extension under
   `languages:`, and a folder holding only `.rb` files is not (BDL-UX #376).
   Key added in the 10.0.0 candidate (BDL-083 S4): `test_edges:` of
   a `layers` rule in `rules.yml`, the vocabulary `include` (the default) and `exclude`
   (BDL-UX #338, the
   [rule-engine SPEC](../domains/graph/features/rule-engine/SPEC.md)).

**The promise.** Within one major version, nothing on this list is removed, renamed or changed
in a way that breaks a reader that used it as documented. A release that does any of those is a
new major version, and its change log names the change under *Breaking* before anything else.

## What is not public

**Python import paths are not public API.** The modules, classes and functions under `beadloom.*`
can move, be renamed or be removed in any release, and the version number does not say when. They
are laid out by the architecture graph, which decomposes a module when its responsibility splits,
and a promise about import paths would forbid exactly that. A program that needs Beadloom's data
reads it through one of the public surfaces above: `ctx --json`, `export`, the MCP tools or the
portal data file.

The node documents under `docs/domains/` and `docs/services/` carry a section headed *Public API*.
That section describes a module's interface to the rest of this codebase, and it is not part of the
promise this document makes.

## How a change sets the version

| Change to a public surface | Version part |
|---|---|
| A command, option, key, MCP tool or generated file is removed or renamed | MAJOR |
| A value is removed from a vocabulary, or a value keeps its name and changes its meaning | MAJOR |
| The same input gets a different exit code, including a configuration that was accepted and is now refused, except a false finding removed (below) | MAJOR |
| A reported value that a `--fail-if` threshold judges moves on a project nobody edited | MAJOR |
| A data file schema the released viewer cannot read | MAJOR |
| A command, option, key, MCP tool or generated file is added | MINOR |
| A value is added to a vocabulary | MINOR |
| A schema version that keeps every key of the previous one | MINOR |
| A fix that changes no public surface | PATCH |

A value added to a vocabulary is minor because a reader is expected to tolerate a value it does
not know, as the portal viewer does with an activity level it has not seen. A value removed is
major because a reader that matched it stops matching, and nothing tells it so.

**A false finding removed is a fix** (the owner's ruling of 2026-10-11, BDL-082). The exit-code
row above is about a reading the project promised. When a rule read an input against the very
convention it claims to check, and a release corrects that reading, the findings it removes were
never part of the promise:

| Change to an exit code | Version part |
|---|---|
| A release removes findings that were false on an input a rule read against its own convention, and no input moves from passing to failing | MINOR, or PATCH when the release adds nothing |
| A release adds findings on an input nobody changed | MAJOR |

The two cases are told apart by what the rule meant before the release. The first release
named against this guide gave the rules input they had never had: imports the release before
it did not read became `depends_on` edges, so `lint --strict` could fail on a project nobody
edited. That was a new semantic, and its change log listed it under *Breaking*, together with
the exit code it moved from 1 to 0 at the same time. BDL-082 corrected a misread convention:
`fsd-layers` and `fsd-public-api` reported the specification's own `@x` example as findings,
and feature-sliced.design 2.1 allows that import on the entities layer. That example moves
from exit 1 to 0, and no probe written from the specification's reference pages
moved from 0 to 1 (measured by `beadloom-wvzg` on 2026-10-11). So BDL-082 is a minor release,
and its change log measures both directions.

A threshold verdict is the case that is easiest to miss. `status --debt-report --fail-if score>N`
returns its exit code from a score, so a release that changes how the score is counted changes an
exit code for a project that changed nothing. That is listed under *Breaking* even when no key and
no vocabulary moved.

A change is classified by the highest row it reaches, and the change log states, in one sentence
at the top of the release, which line made the version what it is.

## Why the guide watches the CLI

The marker at the top of this file asks `beadloom sync-check` to warn when the command and option
tree changes. A command or option that changes is a public API change by item 1, so the warning is
the prompt to classify it before the release is named.
