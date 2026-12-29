# Changelog

All notable changes to Beadloom are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

**Target 10.0.0.** The new workflow removes public CLI commands and MCP
tools. Existing projects need a verified conversion before managed writes.
This major version is a development candidate. Publication follows live
acceptance on Beadloom.

**Independent GitHub check (#545).** A trusted host can verify a detached
workflow certificate against a pull request before the other checks finish.
Final acceptance separately requires current successful results from the
approved GitHub Apps. Deployment and branch protection remain operator
decisions.

**Breaking workflow change (BDL-085).** The commands `setup-agentic-flow`,
`setup-rules` and `setup-mcp` have left the command registry. Bootstrap and
repair no longer install clients. The MCP registry uses `work_inspect` and
`work_apply` in place of the four old process handlers. `active-sync` accepts
inspection only. A declared workflow reserves issue numbers through the
trusted writer. Projects using the old layout require one verified conversion
before managed writes.

**Documentation checks.** An optional `contexts` list on a
[`docs_audit.ignore` entry](docs/domains/doc-sync/features/docs-audit/SPEC.md#restrict-an-exception-to-reviewed-text)
limits the exception to reviewed wording. A historical measurement
can now sit beside a current claim in the same file without hiding the
claim from the audit. Older clients ignore this additional restriction.
`config-check` also retains manual repair advice for missing or expired
flow suppressions during migration (#553). When no specific advice is
available, the Gate recommends correcting the setting manually and running
`beadloom config-check`. An interrupted conversion requires the operator
and the original vault (#554).

**Offline conversion (#550, #551).** The kit checks tracker coverage at preview
and binding. Reviewed inactive rows keep their history without acquiring
work authority. Historical examples and fixtures can be pinned by file.
The kit preserves individually reviewed holds, checks native project identity
and binds imported work to the restored database. A replaced inner database
invalidates the original binding.

**Invalid workflow YAML (#555).** `config-check` now reports the path
and available coordinates without printing the affected line. It exits
1 before any repair. The Gate reports a blocking configuration finding
and continues with the remaining checks. An unreadable scope makes
`mutation` exit 2 without a score.

**Release contents (BDL-085, #552).** The source distribution supplies the
package sources and assets, build metadata, README, license and the matching
[offline migration kit](migration/README.md). Local workflow state, client
settings and tracker exports stay outside both distributions. The wheel
contains only the runtime package and its distribution metadata.

Use [the CLI workflow](docs/guides/agentic-flow.md) to start or resume
work. The [API change list](docs/guides/public-api.md) describes the
removed entry points and the two MCP operations. Read [upgrade and
recovery](docs/guides/workflow-upgrade.md) before replacing the previous
installation. Operators must issue fresh evidence for the approved role,
test and review-resolution requirements. A journal imported during conversion
accepts ordinary access only after verified publication and activation.
A fresh journal has no conversion prerequisite. Git hook installation
probes invocation and refuses conflicting or unsupported paths.

**Branch protection change (2026-12-16, `beadloom-7p1f`).** The default
`setup-branch-protection` payload now requires eight hosted checks. The optional
`ai-techwriter` check was removed from the default when this repository retired
its runner. Reapplying the command replaces the required set. Projects that require
the writer must pass their full list of checks explicitly with `--check`.
The writer templates remain available through `setup-ai-techwriter`.

**The next version is major (the owner's ruling of 2026-10-18, BDL-083 RFC D8): BDL-083 S1, the
gates that lie, gives three commands a different exit code on an input 9.0.0 accepted.** The
pre-push hook without `beadloom` on its `PATH` and `issue-number check` over a declared log the
tree does not hold move from 0 to 1, and `lint --fail-on-warn` over an import rule with nothing
to ban moves from 1 to 0. Beside them, the Gate's `scope-check` step judges a different set of
files on a branch cut from an unmerged branch, the role files 9.0.0's templates composed drift,
and the MCP `complete_bead` tool's ownership verdict loses the value `unowned`. S1 merged into
`main` as `ab174d34` (PR #106).

**BDL-083 S2, the monorepo on GitLab, moves the exit code of the pre-push hook and of seven
commands on inputs 9.0.0 accepted.** The pre-push hook refuses a push whose export holds the landing slot for its own
bead (0 → 1). `waves` fails on a slot held by a closed bead (0 → 1). `clean-room` builds a room
for a carried deletion (2 → 0) and an environment for a monorepo's Python project (1 → 0).
`config-check` and `ci` give a worktree and a room the checkout's verdict (1 → 0). `init`,
`doctor` and `sync-check --since` refuse a project root below the git root (0 → 1), and
`doctor` exits 1 on any `ERROR` row. `config-check` exits 1 on a tool that lacks a composed
layer and on files composed before this release. Each is under *Breaking* with its
measurement, taken on 2026-10-19 and 2026-10-20 on Darwin arm64 under CPython 3.13.7 (the 9.0.0
side by `beadloom-w2v6` under 3.12.12, the interpreter uv chose for that worktree), on the
monorepo fixture under `tests/fixtures/` or on this repository. Every other line adds a
command, a key, a value, a file or a sentence, and each names its bead. PR #107 merged
into `main` as `41245dc7` on 2026-10-20.

**BDL-083 S4, the false-stale family, moves the exit code of `sync-check` and `scope-check` and
of `lint` over a `rules.yml` key 9.0.0 ignored, and changes what `status --json` counts as
`stale_count`.** `sync-check` no longer reads a test, a file another node owns, a freshly
indexed CRLF tree or a document edited after the index beside unchanged code as a stale
document (2 → 0), and it now reads a code edit a reindex absorbed,
the neighbours of a narrowed attestation, a line-ending conversion and a committed file the
index has not read yet as stale (0 → 2). `scope-check` over an `## Axes` section read as zero
rows exits 0 with `NOT CHECKED` (2 → 0). Every verdict names the beadloom that measured it, and
the hooks run the project's own `.venv/bin/beadloom`. Each move is under *Breaking* with its
measurement, taken from 2026-10-20 to 2026-10-24 on Darwin arm64 under CPython 3.12.12 and
3.13.7, on the monorepo fixture under `tests/fixtures/` or on this repository, against the S3
merge `68e8aa8d` or the parent of the bead that made it. PR #110 merged into `main` as `3ee9c460` on 2026-12-16.

BDL-082, merged before it, is minor by the
[public-API guide](docs/guides/public-api.md#how-a-change-sets-the-version): it adds keys and
values, and the only exit codes it moves are false findings removed on inputs 9.0.0 read against
the feature-sliced.design specification, with no input moving from passing to failing in the
probes measured below (the owner's ruling of 2026-10-11).

### Breaking

- **The pre-push hook refuses a push it cannot judge (`beadloom-7i09`, BDL-UX #326, RFC D1).**
  Without `beadloom` on the `PATH` git runs the hook with, the hook exits 1 with three sentences
  on stderr: the push was not judged and is refused, how to put `beadloom` on that `PATH` or
  remove the hook, and `git push --no-verify`. Measured with the hook `install-hooks` writes, run
  as `/bin/sh .git/hooks/pre-push` with `PATH=/usr/bin:/bin`: rc 0 and nothing printed with the
  9.0.0 template at `fbc24284`, rc 1 at `32197286`. A push to a bare remote from the monorepo
  fixture, `env -i PATH=/usr/bin:/bin`: 9.0.0 pushed with rc 0, this release refuses with rc 1 and
  the remote holds nothing (`beadloom-rupp`). A Gate run that prints no verdict line is now
  refused too, whatever its exit code, with `the Gate did not run: beadloom ci exited N without a
  verdict`, where every non-zero exit used to be reported as stale documentation. Held by
  `tests/test_cli_hooks.py::TestInstallHooksPrePush::test_pre_push_without_beadloom_fails_with_a_sentence`,
  red on 9.0.0 with 14 more tests of that file. *Upgrade:* step 1.
- **`issue-number check` exits 1 on a declared log the tree does not hold (`beadloom-6xdt`,
  BDL-UX #331, RFC D5).** The command takes its exit code from the Gate's own `issue-log` step,
  so the two cannot disagree again. Measured over this repository's `.beadloom/config.yml` copied
  to a scratch project with the log absent: 9.0.0 exits 0 with `The declared issue log is missing
  or unreadable — no leg ran.` while the Gate's step on the same project fails. This release exits
  1 with `The declared issue log could not be read — no leg ran.`, then the Gate's finding and its
  remediation. Every other state keeps its exit code, and a project that declares no log is still
  exit 0. The JSON payload is unchanged. Held by
  `tests/test_issue_number_command.py::test_check_exits_1_on_a_declared_log_the_tree_does_not_hold`,
  red on 9.0.0 by `assert 0 == 1`. *Upgrade:* step 4.
- **An import rule with nothing to ban is stated at `info`, so `lint --fail-on-warn` exits 0 on it
  (`beadloom-q8x6`, BDL-UX #328, RFC D2).** A `forbid_import` or `test_import_boundary` rule whose
  `to:` glob can match an import path and matches none today was a `rule_liveness` warning saying
  the rule cannot fire. It is now the rule type `nothing_to_ban` at the new severity `info`.
  Measured on the monorepo fixture: 9.0.0 prints `[WARN] domain-no-io-imports-digest-os ...
  cannot fire: its to glob os/** matches 0 of 16 indexed import paths`, and `--fail-on-warn`
  exits 1. This release prints `[INFO] domain-no-io-imports-digest-os: 0 imports of os/** in the
  project; the rule is live`, and `--fail-on-warn` exits 0. `--strict` exits 0 on both. Three imports
  of `os` added to the fixture (`import os`, `from os import path`, `import os.path`) give 3
  errors and exit 1. By the guide's second table this is a
  false finding removed, and no input measured moved from passing to failing. It is listed here
  because a pipeline that gated on `--fail-on-warn` passes where it failed. A glob whose only
  reason to be unmatchable is a source root inferred from the index stays a warning. Held by
  `tests/integration/graph/rules/test_a_rule_with_nothing_to_ban_fails_no_lint_on_warnings.py`,
  red on 9.0.0 by `assert 1 == 0`. This repository's own lint finding set did not move.
- **The Gate's `scope-check` step judges a branch against the branch it was cut from
  (`beadloom-fgu8`, BDL-UX #330, RFC D4).** The base is the merge-base with the branch the working
  branch was cut from, else the trunk (`origin/<trunk>`, else `<trunk>`), and the step's line
  ends with it. Measured with `beadloom ci` on the monorepo fixture, `main` ← `features/W1`
  (unmerged, editing two frontend files) ← `features/W2` (editing `backend/src/digest/sections.py`
  inside its declared axes): 9.0.0 reports `2 path(s) outside the axes W2 declares ...; 3 judged`,
  both of them `features/W1`'s files, with no base printed. This release reports `0 path(s)
  outside ...; 1 judged ...; against a9d3e59 (the merge-base with features/W1, the branch this one
  was cut from; 2 file(s) attributed to the parent branch)`. The step is warn only and passes on
  both, so no exit code of `ci` moves. `scope-check --since REF` judges as before, and
  `--base main` restores the two findings. In pull-request CI the branch is now read from
  `GITHUB_HEAD_REF` or `CI_MERGE_REQUEST_SOURCE_BRANCH_NAME` before the checkout's own name, so
  the step runs on a detached checkout where it skipped (BDL-UX #300, measured on the fixture
  only). Held by `tests/acceptance/application/declared-scope/scope_base.feature`, five scenarios
  red on 9.0.0.
- **Role files composed before this release drift, so `config-check` and the Gate exit 1 until
  `setup-agentic-flow` runs (`beadloom-7kas`, `beadloom-ba9w.18`, RFC D10).** The composed commit
  format carries the git trailer `Bead: <bead-id>` in the message's final paragraph, beside the
  other trailers, and the landing fragments and the coordinator's commit line and checklist say
  so. Measured on this repository's tree at `0f1cb9a3`, the branch point of BDL-083, whose role
  files the templates of that commit composed: `config-check` exits 0 under that commit's code and
  1 under this release's, with 7 drifted artifacts (`.claude/CLAUDE.md`, the five role files and
  `.claude/commands/coordinator.md`), each `composed body is stale`. *Upgrade:* step 2.
- **The MCP `complete_bead` tool's ownership verdict loses `unowned`, and `owned` changes its
  meaning (`beadloom-b23f`, `beadloom-7kas`, BDL-UX #329, RFC D3 and D10).** In 9.0.0 a finding
  was `owned` by every claimed bead whose `refs:` named a node covering it, and `unowned` when a
  node was derived and no claim covered it. Now a finding is `owned` by a claimed bead whose
  commits on `<base>..HEAD` changed a file the finding is about, and `unattributed` otherwise. A
  commit is a bead's when its message carries `Bead: <bead-id>` in its final paragraph, and by
  nothing else: a bead id mentioned elsewhere in the message binds no commit, and `refs:` attribute
  no file. Measured on this branch's 24 commits at `996781dd`, over all 1285 tracker ids: 17
  (bead, commit) bindings over 14 beads by any mention, 4 over 3 by the trailer. On this
  repository, 9.0.0's code printed `unattributed — 659 finding(s): no node could be derived from
  them` where this release names the rule and the base. `owners.findings[].verdict` takes `owned`
  and `unattributed`. The same change reaches `beadloom ci`'s `ownership` block in all three
  formats, which the guide does not declare. *Upgrade:* step 3.
- **The MCP `complete_bead` tool's ownership verdict takes `present_before` and `not_compared`,
  and `owned` no longer covers a finding that held at the base (`beadloom-5hp4`, BDL-UX #400).**
  The vocabulary the entry above names grows by two: a finding on a claimed bead's files that
  holds at the commit `<base>..HEAD` begins at too is `present_before`, and `not_compared` when
  that commit could not be read. `owners` gains `comparison` and each `claims` entry gains
  `introduced`, `present_before` and `not_compared`. No exit code moves. The measurement is in
  the *Fixed* entry of the same bead.

- **The pre-push hook refuses a push whose export still holds the landing slot for a bead the
  push carries (`beadloom-89gm`, BDL-UX #354, RFC D12).** The merge slot is tracker state
  exported into `.beads/issues.jsonl`, so the trunk says what the last landed export says. The
  hook runs `beadloom landing-check --stdin` before the Gate. A push whose export at the pushed
  commit holds the slot for a bead whose `Bead:` trailer the pushed commits carry exits 1 with
  `Landing lock: REFUSED -- ...` and the four commands that land the release. Measured on a copy
  of the monorepo fixture with a bare remote, `install-hooks --mode block` and bd 1.0.4, in the
  9.0.0 order (acquire, commit with the export, push, release): 9.0.0 pushed with exit 0, and a
  second clone's `bd merge-slot acquire` exited 1 with `Slot held by: <bead>`. This release
  refuses the push with exit 1 and the remote receives nothing. After release, `bd export` and a
  commit of the export, the push reads `Landing lock: clean -- the export at <commit> shows the
  merge slot free`, and the second clone's `acquire` exits 0. A hold by a bead the push does not
  carry reads `clean`, and a check that could not judge the push reads `NOT CHECKED` and never
  blocks. Held by
  `tests/integration/services/commands/test_a_push_landing_its_own_slot_hold_is_refused_by_git.py`,
  red on 9.0.0 by the push's exit 0. *Upgrade:* steps 6 and 7.
- **`waves` exits 1 when the merge slot is held by a bead the tracker lists as closed
  (`beadloom-89gm`, BDL-UX #354, RFC D12).** The `landing-order` precondition reads the slot's
  hold from the tracker answer the plan already takes. Such a holder cannot be waited on, so the
  line reads `failed`, names the slot and the holder, and gives the one remedy, `bd merge-slot
  release --holder <closed-bead>`. Measured on a copy of the monorepo fixture: `landing-order:
  passed` on 9.0.0, `failed — the landing slot mono-merge-slot is held by mono-tba, a bead the
  tracker lists as closed` now. A hold by an open or in-progress bead is not judged. Held by
  `tests/test_cli_waves.py::TestALandingSlotHeldByAClosedBead`, red on 9.0.0 by `assert 0 == 1`
  on an otherwise clean plan.
- **`clean-room --carry <path>`, where HEAD holds the path and the working tree does not, builds
  the room (`beadloom-flrc`, BDL-UX #335, RFC D6).** The path is deleted in the room and named
  under `deleted in the room, because HEAD holds them and the working tree does not`, so the old
  side of a rename is neither imported nor collected. The rule holds for a path `--rebuild`
  remembers too. Measured on the monorepo fixture after `git mv` of
  `backend/src/digest/sections.py`, carrying both sides: 9.0.0 exits 2 with `file_missing`, this
  release exits 0. A path neither the tree nor HEAD holds is still `file_missing` (exit 2), and a
  directory HEAD holds and the tree does not is `not_a_file`. Held by
  `tests/test_cli_clean_room.py::TestDeletionsAndTheDifferencesLeftOut::test_a_carried_deletion_builds_the_room_at_exit_zero_and_the_text_names_it`,
  red on 9.0.0 by `assert 2 == 0`.
- **`clean-room` builds an environment for the Python project that owns the carried files
  (`beadloom-cptm`, BDL-UX #333, RFC D6).** In a monorepo whose root is not a Python project,
  9.0.0 built no interpreter and exited 1 with `no environment was built: no leg of this
  project's workflows installs it`. Measured on the monorepo fixture carrying
  `backend/src/digest/sections.py`: this release reads `measured project:
  backend/pyproject.toml`, installs it from `backend/uv.lock` with `uv sync --frozen` and exits 0,
  and the hint it prints runs as printed (1 passed). Held by
  `tests/integration/application/waves/test_a_room_of_the_monorepo_builds_the_backend_environment.py`,
  red on 9.0.0 by `assert 1 == 0`. *Added* has the rule.
- **`config-check` and `ci` give a `git worktree` and a clean room the checkout's verdict
  (`beadloom-ixbd`, BDL-UX #334, RFC D7).** The composed `CLAUDE.md` takes the project's name
  from what the project declares, never from the directory it sits in. Measured on a copy of
  the monorepo fixture, which names itself in no root manifest: 9.0.0 exits 0 in the checkout and
  1 in a worktree and in a room, for both commands, with `.claude/CLAUDE.md: composed body is
  stale`. This release exits 0 in all three. On this repository nothing moved, because
  `pyproject.toml` names it. Held by
  `tests/integration/onboarding/config_sync/test_config_check_and_ci_give_the_checkouts_verdict_in_a_worktree.py`
  and
  `test_the_verdict_names_what_it_compared.py::test_a_room_of_the_checkout_exits_0_and_names_both_files`,
  red on 9.0.0 by `assert 1 == 0`.
- **`init`, `doctor` and `sync-check --since` exit 1 on a project root below the git root
  (`beadloom-7pd6`, BDL-UX #325).** Git answers in paths relative to its own root, so below it
  `--since` compared two empty sides. Measured on the monorepo fixture committed one folder
  below its git root: `sync-check --since HEAD` after a change to
  `backend/src/application/__init__.py` exited 0 with every pair `[ok]`, `doctor` exited 0 with
  no word and `init --yes` exited 0 and wrote `.beadloom/`. This release exits 1, 1 and 1, each
  naming both roots, and `init` writes nothing in any mode. At the git root the same change
  reads `[stale]` and `doctor` exits 0. Through the doctor step, `ci` and the pre-push hook exit 1
  in that layout. Held by
  `tests/acceptance/infrastructure/git-root/a_project_root_below_the_git_root_is_refused.feature`
  and the `init`, `doctor` and `sync-check --since` integration tests, red on 9.0.0 by
  `assert 0 == 1`.
- **`doctor` exits 1 on any `ERROR` row, not only the git-root one (`beadloom-7pd6`).** That is
  the rule the Gate's doctor step already applied to the same rows. No built-in row emitted
  `ERROR` before this release, so the git-root row is the only input that moves the exit code
  today. Measured on the nested fixture above: exit 0 with 9.0.0, exit 1 with `[ERR] Project root
  refused: the git root is above the project root`. Held by
  `tests/integration/application/doctor/test_doctor_refuses_a_project_root_below_the_git_root.py`,
  red on 9.0.0 by `assert 0 == 1`.
- **`config-check` exits 1 on a tool that lacks a layer another declared tool reads
  (`beadloom-ybxm`, BDL-UX #356, RFC D13).** Measured on the monorepo fixture composed by 9.0.0
  for `claude` and `cursor`: 9.0.0 exits 0, this release exits 1 with `` `cursor` lacks 8 layer(s)
  `claude` reads: core (5 fragment(s)), architecture:ddd (1), stack:python (2) `` on `.cursor`,
  and exits 0 after `setup-agentic-flow` recomposes the project. Held by
  `tests/integration/onboarding/config_sync/test_config_check_exits_1_on_a_tool_lacking_a_layer.py`,
  red on 9.0.0 by `assert 0 == 1`. *Upgrade:* step 7.
- **Files composed before this release drift again, so `config-check` and the Gate exit 1 until
  `setup-agentic-flow` runs (`beadloom-7pd6`, `beadloom-89gm`, `beadloom-ybxm`).** The composed
  core gains "The project root is the git root" and the landing sequence acquire → commit →
  release → export → the export landed → push. The landing fragments and the coordinator
  checklist gain the sequence, and `task-init` writes its plan file under `$(mktemp -d)`.
  Measured on a worktree of `ab174d34`, the tree S1's merge left composed, with this release's
  code: exit 1 with 8 drifted artifacts (`.claude/CLAUDE.md`, the five role files,
  `.claude/commands/coordinator.md` and `.claude/commands/task-init.md`), each `composed body is
  stale`. *Upgrade:* step 7.

- **`sync-check` pairs no test with a document (`beadloom-fvi6`, `beadloom-ba9w.30`, BDL-UX
  #349, #366).** A file the test index recorded, and every file under a recorded test root or
  build-tool test tree wherever the root lies, helpers and runner configuration included, pairs
  with no document and is neither an untracked file nor a missing module of its node. The test
  binding still holds it. Measured on the monorepo fixture: 21 → 19 pairs, and a one-line spec
  edit exits 2 with `stale (hash_changed)` before and 0 after. A Python test beside the code no
  longer reads `missing_modules` (2 → 0). On this repository 851 → 797 pairs: the 54 pairs of
  `vitepress-site` with `src/beadloom/site_scaffold/e2e` (33 specs, the Playwright
  configuration and 20 helpers) leave, and the 33 specs stay bound to 18 `site-*` nodes. A node
  whose only indexed files are tests reads the unchecked reason `only_test_files`, where it
  read `files_owned_by_nested_nodes`. A project whose surface ledger records such pairs reads
  the non-blocking `declared surface SHRANK` notice naming them until it re-records. Held by
  `tests/acceptance/doc-sync/sync-check/a_file_under_a_test_root_is_a_test_wherever_the_root_lies.feature`
  and `a_test_beside_the_code_pairs_with_no_document.feature` beside it, red first by
  assertion. *Upgrade:* step 12.
- **A pair whose own file declares no moved symbol is not stale, and a `symbols_changed` row
  names what moved and what clears it (`beadloom-qvmp`, BDL-UX #346).** Measured on the
  monorepo fixture's metric entity, with `under` added to the model: 3 pairs `stale
  (symbols_changed)` before. After, the model's pair reads `` (symbols_changed: added under) —
  editing the document does not clear it; re-attest with `beadloom sync-update entities-metric
  --yes`, or `--pair frontend/entities-metric.md` for this document only ``, and the index file
  and the spec read `[not verified]` (`sibling_symbols_changed`, naming the file that moved).
  The exit code stays 2 there, because the model's own pair moved, and the named `sync-update`
  then exits 0. A stale `symbols_changed` row carries `details` in `--json` and in the Gate's
  reason. The surface is recorded per pair in the new `sync_state.file_symbols` column. An
  index written before it reports as before until its next attestation or rebuild. Held by
  `tests/acceptance/doc-sync/sync-check/symbols_changed_names_what_moved.feature`.
- **A file another node owns belongs to that node for pairs, checks and edges alike
  (`beadloom-kela`, `beadloom-su66`, `beadloom-swov`, `beadloom-4epc`, BDL-UX #342, #347,
  #383).** One reader, `infrastructure.file_owner.FileOwnership`, decides a file's owner: the
  one node an annotation claims it for, else the most specific `source:`. Measured on the
  monorepo fixture: the pairs naming an annotated module 2 → 1, and the edge
  `application-digest -> file-history` becomes `application-digest -> fh-auth`. A file whose
  own node sits inside the directory is no longer the directory's untracked file or missing
  module: `sync-check` 2 → 0 (18 ok and 2 stale → 20 ok), and the remaining details name each
  file's owner, `auth.py (owned by fh-auth)`. A Go package import is attributed to the owner of
  the package's first file: on a three-node Go project with `berths.go` annotated `//
  beadloom:domain=anchor`, the edges `{anchor→ledger, ledger→berths}` become `{anchor→ledger,
  ledger→anchor}`. Swift and JVM imports still name a directory. An edge that moves can move a
  layer, cycle or forbid verdict of `lint` on a project nobody edited. On this repository two
  false edges left and no `lint` verdict moved. `doctor` gains the `file_owner` check, which
  warns on a file two nodes claim and names its remedy. Measured on this repository: 4 such
  rows when the check landed, 0 once a claim by a direct `part_of` child of the node holding
  the file stopped being one. A full reindex went 14.3 → 13.2 s. Held by
  `tests/acceptance/doc-sync/sync-check/a_file_with_its_own_node_is_not_the_directorys.feature`,
  `tests/acceptance/graph/import-resolver/an_import_lands_on_the_annotated_owner.feature` and
  `a_go_package_import_lands_on_its_file_s_owner.feature` beside it.
- **Two runs over one tree give one answer, and a code edit a reindex absorbed reads stale
  (`beadloom-zl7e`, `beadloom-5lnh`, `beadloom-gri6`, BDL-UX #361, #373).** A run that observes
  a document edit records it before it judges the pair. The check does not move the code
  baseline (since `beadloom-597t`, below; before it, only while the index had not recorded the
  document), so a code edit made after the reindex that recorded a document edit reads
  `stale (hash_changed)` on every run, where 9.0.0 read it stale once and `ok` on the next run over the same tree. Measured on
  the monorepo fixture (reindex, check, edit the document, reindex, edit the code, check
  twice): rc 2 on both runs, where the first S4 fix had read `ok` twice, rc 0. A reindex keeps
  a pair's code baseline while its document has not moved since the baseline was recorded,
  whether or not a check ever ran. Measured on the fixture over 16 sequences (both reindex
  paths, with and without a check, committed or not, a body or a symbol edit): 4 of the 8
  never-checked sequences read `ok`, and all 16 now read `stale (hash_changed)`, rc 0 → 2 on a
  committed code edit after either reindex. The uncommitted edit reads `hash_changed` where it
  read `hash_changed_since_head`. A fresh CI checkout is unaffected. A local index reads stale
  once where a reindex had absorbed a code edit. Held by
  `tests/acceptance/doc-sync/sync-check/two_runs_over_one_tree_give_one_answer.feature` and
  `the_first_check_judges_a_code_edit_as_a_second_would.feature` beside it. *Upgrade:* step 13.
- **A document edited after the index is not stale (`beadloom-597t`, BDL-UX #392, the owner's
  rule of 2026-10-24).** A pair whose document differs from the hash the index recorded, while
  its code is the code the pair's baseline holds, reads `doc_changed`: the status and the reason
  are one token, the details name `beadloom reindex`, which records the new hash, and the
  closing line and the `--json` summary count it in a bucket of its own, `doc_changed`. It does
  not move the exit code, and the index records the pair `ok`, so `status --json` `stale_count`
  and the debt report do not count it. Measured on a one-node project, one document paired with
  two code files, indexed, committed and checked once, then the document edited alone: on the
  released 9.0.0, both pairs `[stale] … (hash_changed)`, rc 2, twice, with no closing line; on
  the branch at `924ee84d`, the same rows and
  `Sync check: 3 row(s): 0 ok, 2 stale, 0 missing, 0 unverified, 0 exempt, 1 incomplete`, rc 2;
  now both pairs `[doc changed]`,
  `Sync check: 3 row(s): 0 ok, 0 stale, 0 missing, 0 unverified, 0 exempt, 1 incomplete, 2 doc_changed`,
  rc 0, twice. The code edited alone still reads `stale (hash_changed)` with rc 2, the code and
  the document edited together read the moved file's pair stale on every run and the other
  pair `doc_changed`, rc 2, and a reindex after the document edit reads both pairs `ok`, rc 0.
  `doc_changed` is assigned only where every other comparison read `ok`, so `untracked_files`,
  `missing_modules`, a symbol move and the git corroboration still win over it. An edit the
  index has not recorded, observed beside code that moved, is no longer recorded by the check,
  so such a pair whose first check since its reindex came after both edits reads `ok` after
  the next reindex, as it does when no check ran, where it read `stale (hash_changed)` (2 → 0). The pre-commit
  hook's `sync-check --staged` over a commit that stages such a document exits 0 (2 → 0).
  `sync-update <ref> --yes` claims no `doc_changed` pair, where it claimed them as stale, and a
  run that attests nothing says how many pairs read `doc_changed` and names the reindex. The
  MCP `sync_check` tool returns such a row, and the Gate's sync-check line, under
  `--no-reindex`, counts it in a clause of its own. `--since` is unchanged. Held by
  `tests/acceptance/doc-sync/sync-check/a_document_edited_after_the_index_is_not_stale.feature`.
- **A file's line endings are part of its content (`beadloom-tvap`, BDL-UX #370).** The index
  and the check hash a file's bytes as stored, through one function,
  `infrastructure.content_digest`, where the index hashed the bytes and the check the
  newline-translated text. Measured on the monorepo fixture with `sections.py` converted to
  CRLF: `stale (hash_changed)` on every run of a freshly indexed tree, rc 2, before, and `ok`
  twice, rc 0, after. A line-ending conversion of an annotated module or a document against an
  attested baseline moves 0 → 2. `sync-check --since <ref>` over a conversion git sees moves 0
  → 2: the ref side reads `git cat-file --filters`, the bytes a checkout writes, so a
  converting checkout (`core.autocrlf`) reads no drift, and a smudge filter such as Git LFS now
  runs on that read. Upgrade measured on `tests/support/crlf_project` with an attested
  baseline: every pair whose file holds a CR byte reads stale on the first run, the second and
  after a reindex, and one `sync-update <ref> --yes` clears it. A project without CR bytes sees
  nothing, and this repository holds none. Held by
  `tests/acceptance/doc-sync/sync-check/a_files_line_endings_are_part_of_its_content.feature`.
  *Upgrade:* step 13.
- **A narrowed attestation attests only the pair it names (`beadloom-e8ds`, BDL-UX #372).**
  `sync-update <ref> --yes --pair <doc> --code <file>` handed the node-level symbol hash to the
  ref's other pairs and turned them `ok`. Measured on the monorepo fixture, two annotated
  modules of `digest` each renaming a symbol: after the narrowed run `sync-check` read both
  pairs `ok`, rc 0, and it now reads the other pair `stale (symbols_changed)`, rc 2. A sibling
  that reads `unverified (sibling_symbols_changed)` stays so until every pair of the moved file
  is attested. The run prints each attested pair (`  attested: <doc> <-> <code>`,
  `beadloom-fvi6`), then one line per document, `<doc>: A of its N pair(s) attested, L left as
  they were`, with `, R given only the node's current symbol surface` above zero, and the ref's
  `Left unclaimed` line whatever its count. A `--pair` and `--code` whose pairs do not meet
  print `Nothing attested for <ref>: no pair it owns is both on --pair and on --code.`, where
  the old line said no pair was stale. Held by
  `tests/acceptance/doc-sync/sync-check/a_narrowed_attestation_attests_only_the_pair_it_names.feature`.
- **The untracked-file check reads every file the index would read (`beadloom-m9b6`,
  `beadloom-js85`, `beadloom-j93v`, BDL-UX #375, #348).** It read `*.py` directly in the node's
  directory, and it reads every file of the 20 extensions the index reads (`CODE_EXTENSIONS`)
  at any depth under a node's source inside a scan path. Measured on the monorepo fixture with
  a committed `format.ts` and a nested `plain.py` and no reindex: rc 0 with neither file in any
  row, then rc 2 with 6 `untracked_files` rows over 4 documents, and after `reindex --full`
  both are paired. The incremental reindex runs in the full reindex's order, so a new code file
  is paired by the next incremental reindex (on the fixture `untracked_files` 2 → 0, rc 2 → 0);
  a file the index has not read keeps rc 2, and its remedy says to run `beadloom reindex
  --full` first. The closing line gains `; untracked check read: N file(s) under M source(s), K
  extension(s), depth unlimited`, `--json` gains `summary.untracked_check`, and the text prints
  the read sentence once per node. One run walks the scan paths once, where `sync-check` and
  `ci --no-reindex` walked them twice: on a 50,402-file synthetic tree 2.87 → 1.62 s. A source
  outside every scan path now reads nothing, as the index does. Held by
  `tests/acceptance/doc-sync/sync-check/every_file_the_index_reads_is_read_before_a_reindex.feature`
  and
  `tests/acceptance/application/reindex/an_incremental_reindex_pairs_the_files_it_read.feature`.
- **`scope-check` judges nothing against an `## Axes` section read as zero rows
  (`beadloom-zuby`, BDL-UX #316).** The section is its heading and every heading nested under
  it, one derivation block per heading, and a subsection's table is read as axes when its
  header names `Node` and `Axis` or `In scope`. A section read as zero rows is an
  `empty-section` finding, and `scope-check` answers `NOT CHECKED` with a reason opening `0
  axes read:` and exits 0, where it put every owned path outside and exited 2. The Gate's step
  is a named skip there. Every verdict ends `axes read: N table(s), M row(s), K approved
  node(s)`, zero included, and `--json` carries `axes_read`. Measured on BDL-083's RFC: rc 2
  with 29 of 29 owned paths outside, then rc 0 with none, 16 tables, 884 rows and 27 approved
  nodes read. BDL-080's flat table gives byte-identical findings plus the clause, and `docs
  quality` reads 121 more `axis-without-a-scope-decision` warnings on rows it could not see
  before. By the guide's second table the findings removed were false. The move is listed here
  because a pipeline that gated on exit 2 passes. Held by
  `tests/acceptance/doc-sync/scope-check/the_verdict_states_the_axes_it_read.feature`.
- **`status --json` `stale_count` counts the pairs recorded stale, and `missing_count` is new
  (`beadloom-r9t5`, BDL-UX #362, the owner's ruling of 2026-10-20).** `stale_count` counted
  stale and missing pairs together and now counts the stale ones, the number MCP `get_status`
  gives, and `missing_count` counts the missing ones. The Rich `status` row `Stale docs`
  becomes `Recorded stale pairs`, with the trend arrow, and `Recorded missing pairs`. The debt
  report counts stale PAIRS, as its SPEC weights them, so the score rises by one `stale_doc`
  weight per further stale pair of a node and a `--fail-if score>N` threshold can move on a
  project nobody edited: measured on the monorepo fixture, Documentation Gaps 2 → 3 points.
  `doctor`'s sync rows read the verdict the index holds and say so, with one `[info]` line
  after the warnings: `` [ok] No pair is recorded stale or missing in the index; `beadloom
  sync-check` computes the current verdict. `` It read `No stale sync entries.` after a reindex
  while `sync-check` on the same tree read two stale pairs. `prime`, `why`, the TUI and the
  portal mark a number read from the index as `recorded`. Held by
  `tests/acceptance/application/status/status_counts_recorded_stale_and_missing_pairs.feature`
  and
  `tests/acceptance/application/debt-report/the_debt_report_counts_recorded_stale_pairs.feature`.
  *Upgrade:* step 15.
- **A layer rule reads `test_edges:`, which 9.0.0 accepted by ignoring it (`beadloom-rq15`,
  BDL-UX #338, the owner's ruling of 2026-10-21).** An edge whose importers are all recorded
  test files carries `from_tests`, a column of the index and an attribute of `export`, `ctx
  --json` and the portal data file. A `layers` rule takes `test_edges: include`, the default
  and the verdict it gave before, or `exclude`. Any other value is a load error naming the
  rule, rc 2. Measured on the monorepo fixture: the entry's second case exits 1 under the
  default and 0 under `exclude`, with the edge still in the graph and marked. At `68e8aa8d` the
  key is accepted and changes nothing, rc 1. The population clause gains `, K from tests only,
  J test edge(s) excluded` wherever it is printed, zero included; `lint --format json`'s
  `layer_populations[]` gains `from_tests` and `excluded_tests`, and the porcelain `#
  layer_population:` record gains the same two fields at its end. Neither lint output is on the
  declared list, and a consumer that counts the record's fields reads two more. On this
  repository no edge is from tests, so `lint` does not move. Every reader shows a test edge
  apart: `ctx` under `### Test edges`, `why` as `[depends_on, from tests]` with a `Test edges:
  N` row and `impact.test_edges`, the Mermaid graph dashed, the portal under `## Test
  dependencies`, the TUI with `K from tests` (`beadloom-ba9w.31`, `beadloom-1mpi`, BDL-UX
  #371). `docs polish` keeps code edges in `depends_on` and `used_by` and gives test edges
  `test_depends_on` and `test_used_by`. A helper under a test root makes a test edge, as it
  pairs with no document, because the edge flag and the pairs read one set of recorded tests
  (`beadloom-evgb`). Held by
  `tests/acceptance/graph/rule-engine/a_layer_rule_includes_or_excludes_test_edges.feature`.
- **`sync-update` attests only a stale or an unverified pair, in every mode, and exits 0 over
  the missing pair it crashed on (`beadloom-pnpr`, BDL-UX #395 and #399, the owner's ruling of
  2026-10-24).** `sync-update <ref> --yes`, and its `--pair`, `--code` and `--all-pairs` forms,
  over a ref holding a pair whose code file is gone raised
  `sqlite3.IntegrityError: NOT NULL constraint failed: sync_state.code_hash_at_sync`, with exit
  code 1 and nothing on stdout, measured on f990f5f3 and on the released 9.0.0
  (`beadloom-y1ew`). They exit 0 now, name the pair with the gone file and the
  `beadloom reindex` that retires it, and attest the ref's other pairs (1 → 0). What each mode
  attests moves with the rule: a bare `--yes`, `--all --yes` and the interactive mode attest an
  `unverified (no_baseline)` pair, which they left; `--pair`, `--code` and `--all-pairs` write
  no baseline for an `ok`, `exempt`, `doc_changed` or `incomplete` pair's document, and no
  longer turn a `doc_changed` pair ok without the reindex; `--all` reaches every ref holding a
  row that is not ok, where it reached the stale ones only, and re-baselines and counts only the
  reference docs whose watched surface moved; `--yes` and the interactive mode re-baseline a
  reference doc only when its surface moved, the interactive mode after the editor closes.
  Measured before the rule was applied to `--pair` and `--all-pairs`: attesting an `ok` pair
  and not attesting it gave the same `stale (hash_changed)` after a commit that moved its code
  and a reindex. Every mode still exits 0 whatever the verdicts. Held by
  `tests/acceptance/doc-sync/sync-check/sync_update_attests_only_what_an_attestation_brings_current.feature`.
  *Upgrade:* step 17.
- **The MCP `mark_synced` tool attests only a stale or an unverified pair, and `pairs_synced`
  counts the pairs it attested (`beadloom-9xb1`, BDL-UX #403, the owner's #395 ruling applied
  to the MCP surface).** The tool attested every pair of the ref through
  `mark_synced_by_ref`. Measured on `28a45c20` over a project holding one node in each
  verdict, one fresh build per verdict: over the missing pair it raised
  `sqlite3.IntegrityError: NOT NULL constraint failed: sync_state.code_hash_at_sync`, and over
  the doc_changed, exempt, incomplete and ok pairs it wrote an attested baseline and returned
  `pairs_synced: 1`, so the doc_changed pair read ok without the reindex that records it. It
  now claims what `sync-update <ref> --yes` claims, through the same function: `pairs_synced`
  is 0 over those five verdicts and 1 over the stale and the unverified pair, and the missing
  call answers instead of raising. The tool's one argument, `ref_id`, is unchanged. Held by
  `tests/acceptance/services/mcp-server/the_mark_synced_tool_attests_only_what_an_attestation_brings_current.feature`.
  *Upgrade:* step 18.

### Upgrading — what to check

1. **Re-run `beadloom install-hooks`.** An installed hook keeps the text it was written with. The
   new pre-push hook refuses a push without `beadloom` on its `PATH` and reads the verdict from
   `beadloom ci --tee`, and the new pre-commit hook gains the architecture-lint leg
   (`beadloom lint --staged --strict`) and a ruff leg that reads ruff's own exit code. A hook
   written by 9.0.0 keeps working with this release, because it does not pass `--tee`. A hook
   written by this release over an older `beadloom` reports `the Gate did not run`.
2. **Re-run `beadloom setup-agentic-flow`** so the composed commit format carries the `Bead:`
   trailer, then `beadloom config-check`.
3. **End every commit message with the trailer block**: `Bead: <bead-id>` in the last paragraph,
   beside `Co-Authored-By` and any other trailer, with no blank line between them and nothing
   after them. `git log -1 --format='%(trailers:key=Bead,valueonly)'` prints the bead id when the
   commit is bound and nothing when it is not. Commits without the trailer are `unattributed`.
   Reading the trailer needs git 2.22 or later. An MCP client that matched `unowned` matches
   `unattributed`.
4. **If a script reads `issue-number check`'s exit code** over a project that declares
   `issue_log:`, point `issue_log.path` at the log, or remove the declaration.
5. **If a pipeline runs `lint --fail-on-warn`**, read the `[INFO]` lines it now passes over: each
   is a rule that would fire on the first import its `to:` glob names.
6. **Re-run `beadloom install-hooks`** so the pre-push hook runs `beadloom landing-check`, and
   land every release of the slot before the push: acquire → commit → `bd merge-slot release
   --holder <bead>` → `bd export -o .beads/issues.jsonl` → commit the export by path → push. A
   slot a closed bead still holds on the trunk is freed by `bd merge-slot release --holder
   <closed-bead>`. On a repository `bd init` set up, check `git config core.hooksPath`: bd 1.0.4
   points it at `.beads/hooks`, where `install-hooks` does not write (known limitation below).
7. **Re-run `beadloom setup-agentic-flow`**, then `beadloom config-check`. A project that declares
   `cursor` gets the `.cursor/rules/*.mdc` rules in place of the pointer
   `.cursor/rules/beadloom-flow.md`, which is listed as an older layout's file and kept: remove it
   with the `rm -f` line the command prints.
8. **A project that names itself in no root manifest** sets `project_name:` in
   `.beadloom/config.yml`, then re-runs `setup-agentic-flow` once: the first `config-check` after
   adding the key reads `composed body is stale`.
9. **A project that holds both `.github/workflows/` and `.gitlab-ci.yml`** declares
   `rooms.pipelines` if one of them is a mirror no run takes; without it the census reads both.
10. **Put `.beadloom/` at the git root.** A project root below it is refused by `init`, `doctor`,
    `sync-check --since` and, through `doctor`, by `ci` and the pre-push hook.
11. **On Windows, run `beadloom reindex --full` once**, so the index is rebuilt with POSIX paths;
    `doctor` names an index that still carries a backslash.
12. **If `sync-check` prints `declared surface SHRANK` after the upgrade**, read the pairs it
    names. Where each is a test, a helper or a runner configuration under a test root, re-record
    the ledger with `beadloom sync-check --record-surface` and commit it.
13. **Expect one stale read on a local index, and attest it after reading the pair.** A pair whose
    file holds a CR byte reads `stale (hash_changed)` until `beadloom sync-update <ref> --yes`,
    and so does a pair whose code edit a reindex had absorbed into its baseline. A fresh CI
    checkout reads neither.
14. **Re-run `beadloom install-hooks`** so both hooks run the project's own `.venv/bin/beadloom`
    when the project has one. A hook written by an earlier release runs the bare `beadloom`, so
    whichever copy comes first on the `PATH` judges the tree.
15. **If a script reads `status --json`**, read the missing pairs from `missing_count`:
    `stale_count` no longer includes them. A `status --debt-report --fail-if score>N` threshold
    can move, because a node now weighs one `stale_doc` per stale pair.
16. **If a script reads `sync-check`'s rows or its exit code**, read `doc_changed` as a verdict
    of its own: a document edited after the index beside unchanged code reads `doc_changed`,
    exit 0, where it read `stale`, exit 2. `beadloom reindex` records it, and no mode of
    `sync-update` attests such a pair: `--pair <doc_path>` did until BDL-UX #395, and now names
    the reindex as the other modes do.
17. **If a script runs `sync-update --yes` or `--all --yes`**, expect it to attest the
    `unverified` pairs it left before, and to name every `missing`, `exempt`, `doc_changed` and
    `incomplete` row instead of attesting it. A missing pair is retired by `beadloom reindex`
    when its code file is gone, and in the graph's `docs:` when its document is gone; no
    attestation retires it. A script that drives the interactive mode over a reference doc
    answers its prompt, and one that matched `No stale refs to re-baseline.` or
    `no pair … is still stale.` reads the closing line `Sync update of …` instead.
18. **If an agent reads what the MCP `mark_synced` tool returns**, read `pairs_synced` as the
    pairs attested, not the pairs written, and read `named` for the rows the call left: a
    `missing`, `exempt`, `doc_changed` or `incomplete` row is named with its `remedy` and no
    longer attested. `counts` and `summary` state the ref after the call.
19. **If a workflow uses `ci-templates/action.yml` with the default `fail-on-stale: false`**,
    expect a stale or missing pair to leave the check green and to be posted in the report
    comment. Before this release the step failed at exit 2 whatever the input said. Set
    `fail-on-stale: true` to keep the check failing over such a pair. A run that could not
    judge fails the check, as it did before.

### Added

- **Shared workflow operations** (BDL-085). `beadloom flow` lists entry
  points and project duties. `beadloom flow templates` previews planning
  documents, ROADMAP and Issues without installing editor files. In a project
  with explicit bindings, `beadloom flow --task ID` looks up the assignment
  and checks its document, reference and blocker information. An exported
  snapshot is marked offline. Inspection cannot transfer a claim or certify
  approval, review or completion. An embedding host may supply a read channel
  for role-filtered decisions, checkpoint details and candidate-bound evidence.
  Host preflight checks current transition, protected integration and isolation
  evidence together. The caller receives no write permissions. The host can
  now run a constrained job with a local pinned Docker image and inspect
  classic branch protection through read-only GitHub requests. Only explicit
  Git inputs enter the workspace. The result stays separate from the checkout.
  A private host journal tracks plan decisions and external write recovery
  across sessions. The internal host can bind an approved graph, recover lost
  acknowledgements and transfer a confirmed checkpoint using embedded Beads.
  It also reconciles ROADMAP and numbered Issues under the same project
  lock. An interrupted index write keeps the original issue number and
  the next confirmed read includes unresolved issue IDs.
  The internal coordinator verifies role evidence, review rounds and
  rework on the same assignments. For managed projects, `beadloom ci`
  now requires detached workflow evidence from a trusted host. A separate
  final decision verifies protected checks on the current candidate.
  With a trusted launcher the CLI accepts versioned JSON transitions on
  stdin. The managed MCP bridge exposes `work_inspect` and `work_apply`.
  Both use the same signed context, approval checks, pending operations
  and receipts. Without the host, standalone flow commands remain read-only.

- **`beadloom landing-check [--stdin] [--project DIR]` (`beadloom-89gm`, BDL-083 S2g).** It reads
  the export at the pushed commit (`git show <commit>:.beads/issues.jsonl`, never the working
  file) and the `Bead:` trailers of the commits the push carries. The first line is the verdict,
  `Landing lock: clean`, `REFUSED` or `NOT CHECKED`, and the exit code is 0, 1 or 2. `--stdin`
  reads the refs as git hands them to a pre-push hook. The pre-push hook runs it (*Breaking*).
- **`rooms.pipelines` in `.beadloom/config.yml` (`beadloom-ba9w.22`, RFC D6 as amended by the
  owner's ruling of 2026-10-19).** A list of `github` and/or `gitlab`, naming the pipeline files
  the room census and the Gate's coverage statement read. Unset, every file present is read. A
  present file the key leaves out, and a named pipeline with no file, are `Unresolved` entries
  naming the key, never errors. A name outside the vocabulary, a value that is not a list and an
  unknown key under `rooms:` are `Unresolved` entries too. This repository declares `[github]`,
  because its `.gitlab-ci.yml` is a mirror no run takes: 33 rooms, 36 without the key.
- **A GitLab pipeline is a source of rooms (`beadloom-3618`, BDL-UX #332, RFC D6).** Each job of
  `.gitlab-ci.yml` is a leg with the dimension `image` (and `python` from an official
  `python:X.Y` tag) and the extras its `script:` lines install. A run on the host never enters
  an image. `include:`, `extends:` and `parallel: matrix` are named and not expanded. Every room
  carries its `source`, for instance `.gitlab-ci.yml: backend-tests`. Measured on the monorepo
  fixture: 0 rooms and `0 of 0 declared room(s)` on 9.0.0, 2 rooms and `0 of 2` now. Python
  projects are found as every `pyproject.toml` under a scan path or between the root and one.
- **`not_derived` in `rooms --json` and in the `room` of `ci --format json` (`beadloom-3618`).**
  `null`, or the reason the census derived no room. The text surfaces print `rooms: not derived —
  <reason>` (see *Changed*).
- **`project_name:` in `.beadloom/config.yml` (`beadloom-ixbd`, RFC D7).** The name the composed
  `CLAUDE.md` heading takes, read before a root manifest. A project that declares neither keeps
  the name its last composition wrote, and `config-check` reports that name as not compared. The
  directory's name serves the first composition only (the owner's ruling of 2026-10-20).
- **The Cursor composition under `.cursor/rules/` (`beadloom-ybxm`, BDL-UX #356, RFC D13).**
  `setup-agentic-flow` on a flow declaring `cursor` writes `beadloom-flow.mdc`, the composed
  core, and `beadloom-{coordinator,task-init,checkpoint,templates}.mdc`, the four commands, each
  an `alwaysApply` rule whose body is byte-identical to the file Claude reads, and prints `Wrote
  <rule> (cursor)`. It replaces the 17-line pointer `.cursor/rules/beadloom-flow.md`, which 9.0.0
  wrote. Measured on a project composed for Cursor alone: the rules are 444, 486, 301, 194 and
  450 lines. `.beadloom/flow/claude/CLAUDE.md` reaches the core of both tools and the new
  `.beadloom/flow/cursor/CLAUDE.md` reaches Cursor's alone (the owner's ruling of 2026-10-20).
- **The room's environment from the measured project's `uv.lock` (`beadloom-cptm`, BDL-UX #311,
  #333, RFC D6).** The room measures the deepest `pyproject.toml` under the scan paths that
  holds a carried file (several: the one holding most, the others on `note:` lines; none: the
  project the census reads) and names it on `measured project: <packaging> (<why>)`. A project
  with a `uv.lock` is installed with `uv sync --frozen` and the chosen extras, in its own
  directory. Without a lock or `uv` the environment is resolved afresh, and the line says so. On
  this repository the rooms built before held gherkin-official 42.0.1 and mypy 2.4.0 where
  `uv.lock` pins 29.0.0 and 2.3.1, and one test failed for that reason alone. The room built now
  holds the pinned versions and that failure is gone. `clean-room --json` and the room's
  `.beadloom-room.json` gain `distribution` (`{directory, packaging, lock, why, notes}`) and
  `limits`, and `environment` gains `lock` and `resolution`.
- **`deleted` and `not_carried` in `clean-room --json` and `.beadloom-room.json`
  (`beadloom-flrc`, BDL-UX #335).** `deleted` lists the carried paths deleted in the room.
  `not_carried` lists every file where the working tree differs from HEAD that the room does not
  carry, as `{path, change}` with `change` taking `modified`, `deleted`, `added`, `untracked` or
  `unmerged`, or is `null` when git did not answer. `carried` now names only the files copied in,
  which is unchanged for every input 9.0.0 accepted. The text names up to 20 such files, and
  `limits` gains a third sentence: a carried file is copied whole, a neighbour's edits included.
- **POSIX paths in the index on every platform (`beadloom-27br`, BDL-UX #353, RFC D11).** Every
  index write site stores `relative_to(root).as_posix()`, and every site that matches a node's
  `source:` normalises it the same way. Nothing moves on POSIX. On Windows a directory `source:`
  now covers its files, where the first outside adopter's teammate measured 167 declared pairs
  against 347 for one commit. Windows was not measured here: the separator is simulated on
  Darwin by `tests/support/windows_separator.py`, which gave 0 declared pairs before and the
  POSIX checkout's set after on the monorepo fixture. `doctor` gains the check `index_separator`,
  which warns per index table holding a backslash and names `beadloom reindex --full`.
- **The pair list in `.beadloom/sync-surface.json` (`beadloom-27br`, RFC D11).** `sync-check
  --record-surface` writes the `(doc, file)` pairs beside `declared_pairs`, one per line, and a
  shrunken surface names the pairs it dropped, ten by name and then `and N more`. `sync-check
  --json` gains `declared_surface.dropped`. A ledger recorded before this release has no list,
  and the message says so. This repository's ledger holds 845 pairs.
- **The portable MCP command (`beadloom-ybxm`, BDL-UX #356).** `setup-mcp` (every `--tool`) and
  `init --bootstrap` write `"command": "beadloom"`, resolved on each clone's own `PATH`, where
  9.0.0 wrote `shutil.which`'s absolute path of the machine that ran them. `setup-mcp` says on
  stderr when `beadloom` is not on that `PATH`, and writes the same file.
- **The `composed-core` component (`beadloom-ba9w.24`).** `onboarding/composed_core.py` names
  the files that carry the composed core, `.claude/CLAUDE.md` and the Cursor core rule, and
  compares and refreshes them as one text, so the two tools cannot carry two texts after a
  release. The behaviour is under *Changed*.
- **The components `git-root`, `project-name`, `landing-slot` and `tool-reach`** hold the rules
  above: `infrastructure/git_root.py`, `onboarding/project_name.py`,
  `application/landing_slot.py` and `onboarding/tool_reach.py`.
- **`scope-check --base [REF]` (`beadloom-fgu8`, BDL-083 S1d).** Bare `--base` judges the branch
  against the derived base (RFC D4, under *Breaking*), and `--base REF` names it. `--since REF` is
  kept as the same as `--base REF`. `scope-check --json` and `review-brief --json` gain `base`:
  `{ref, kind, parent, parent_files, trunk}`, where `kind` takes `explicit`, `parent` or `trunk`.
  `review-brief` prints a `Base:` line, and its default base is the same derived base.
- **`lint --staged` (`beadloom-7i09`, BDL-083 S1a).** It keeps the findings of the nodes that own
  a path the commit stages, by the most specific `source`, and the findings in a staged file, and
  leads with `Lint over this commit: N node(s) own M of K staged path(s) (...)`, counting what it
  left to the push gate. `--format json` gains `commit_scope`: `{staged, owned, nodes,
  left_out}`. The pre-commit hook runs it as `lint --staged --strict`. Measured on this
  repository: 1.17 s and 1.19 s warm, 4.54 s on a first run that reindexed.
- **`ci --tee FILE` (`beadloom-jwfc`, BDL-083 S1e2).** It writes the rendered report to `FILE` as
  well, in UTF-8, before the terminal. The pre-push hook reads its verdict from that copy.
- **The step status `ERROR` (`beadloom-ba9w.13`, BDL-UX #318, RFC D1).** A Gate step that raises is
  reported as `ERROR` with `<class>: <message>`, fails the gate, and the steps after it still run.
  The verdict counts it inside its line, `FAIL — 1 step(s) crashed: docs-audit — gate blocked`,
  and a `Crashed` block names each crashed step. `ci --format json` gains `error` on every step
  (`null` unless it raised) and a top-level `crashed` list, and `--format github` adds one
  `::notice::` with the same clause. Measured with the `docs-audit` step made to raise on the
  monorepo fixture: 9.0.0 exits 1 with 32 lines of traceback and no step line. This release exits
  1 with `[ERROR] docs-audit: crashed — RuntimeError: injected fault`, the seven steps after it
  reported and the verdict above.
- **Keys of the MCP `complete_bead` tool (`beadloom-ba9w.17`, `beadloom-b23f`, `beadloom-g64s`,
  `beadloom-kdx7`).** `not_run_reason` on both verdicts: `null` when the coverage report was
  derived, `the coverage report raised <class>: <message>` when it raised, with `not_run` empty
  then. `room` is `{"reason": "the room census raised <class>: <message>"}` when the census
  raised, where the call used to end in a traceback. On `FAIL`, `owners` is the `ownership`
  payload of `ci --format json` and gains `rule`, `base` and `claims`, and each `owners.findings`
  entry gains `where`, `files` and `uncommitted`. Each `claims` entry is `{bead, commits,
  unread_bead_lines}`: `commits` counts the commits the `Bead:` trailer binds, and each row of
  `unread_bead_lines` is `{placement, stated, count, commits}`, one per place a `Bead: <id>` line
  stands where git reads no trailer, with the commit hashes newest first and `[]` when there is
  none. `placement` takes the vocabulary `outside_final` (outside the message's final paragraph)
  and `unread_final` (in a final paragraph git does not read as a trailer block), and `stated` is
  the sentence the text report prints for it. The tool's description no longer lists the Gate's
  steps: it says the verdict names every step that ran.
- **The keys of `ci --format json` around the verdict (`beadloom-b23f`, `beadloom-4m0w`,
  `beadloom-g64s`, `beadloom-kdx7`).** `ownership` carries `rule`, `base`, `claims` (the shape
  above) and per finding `where`, `files` and `uncommitted`, and no longer carries
  `unread_claims`. `room` and `not_run` are `{"reason": ...}` when the room census or the coverage
  report raised. The command's JSON is not on the guide's list of public outputs.
- **The lint severity `info` and the rule type `nothing_to_ban` (`beadloom-q8x6`).** In
  `lint --format json`, the porcelain severity field, the `[INFO]` marker of the rich format and
  `::notice` in `--format github`, and in the portal data file's `lint.nodeless[].severity`. A
  statement at `info` counts in neither the errors nor the warnings, and the debt report counts it
  in neither (`beadloom-ilrn`). The Gate's lint line adds `, N statement(s) at info` when there is
  one (`beadloom-4m0w`).
- **`init` and `reindex` name the code files they read no symbol from (`beadloom-6e2o`,
  BDL-082 S2a).** A code file under the scan paths whose language has no parser installed is
  counted by language and named on its own line, for instance `8 TypeScript files, no parser
  installed — install with: uv tool install "beadloom[languages]"`: after `init`'s `Index:`
  line in all three branches (`--yes`, `--bootstrap`, the wizard) and after the counts of
  `reindex`, whether or not anything changed. Where it is printed, the older `No parser
  available` warning is not, so `init --bootstrap` and `reindex --full` announce a missing
  parser once (`beadloom-us5r.2`). Information only, and no exit code moves on it.
  Measured before this change
  on the specification's slice-group example with the TypeScript grammar unavailable: `init`
  printed `Index: 0 symbols, 0 imports` and nothing else, and every FSD rule then had no import
  to judge. Measured after it on the fixture `tests/fixtures/site/vue-fsd` as it stood then
  (19 nodes and two planted violations; it holds three since `beadloom-keki`), in an
  environment installed without the extra: `init --yes` exits 0 where it exits 1 with the
  grammar, because the violations are unread, and now says why, in three lines: 26 TypeScript,
  10 Vue and 3 JavaScript files.
- **`discouraged:`, an optional key of a `slice_shape` rule in `rules.yml` (`beadloom-8sml`,
  BDL-082 RFC D4).** A list of folder names a slice's top is discouraged from holding. Omitted,
  it is the 69 names of `@feature-sliced/steiger-plugin` 0.8.0's `segments-by-purpose` rule. An
  empty list discourages none. A value that is not a list of non-empty strings is refused, and
  so is the key on any other rule type or beside a rule's type key, each with a message naming
  `slice_shape`. The `rules` table stores it beside `segments`.
- **The edge key `via`, with the value `@x`, in `beadloom export` and in the portal's data file
  (`beadloom-r15q`, BDL-082 RFC D1).** A `depends_on` edge every import of which goes through
  the target's `@x` cross-import API carries `"via": "@x"`, and any other edge has no `via`
  key. The export stays `schema_version` 2 and the data file stays schema 2. In the index the
  fact is the edge's `extra`: `{"derived": "imports", "via": "@x"}`, or `{"derived": "imports",
  "partly_via": "@x", "not_via": "<file>:<line>"}` when only some imports go through `@x`. The
  second form is not exported.
- **`summary.scope` in `sync-check --json`** (BDL-UX #412 and #439,
  `beadloom-vb4b` and `beadloom-hux5`). Every stored-baseline run identifies
  the rows counted by `summary.total` with an object such as
  `{"ref": "moved", "staged": true}`. The ref ID is null for all refs.
  `staged` is true when the commit filter applied, even to an empty
  selection. It stays false if Git could not report the staged paths.
  `untracked_check` and `declared_docs` still cover the whole project.
  `--since` omits `scope`. The `--porcelain` record is unchanged.

### Changed

- **New runtime dependency: `packaging>=24.2` (BDL-UX #503).** The version a project declares
  in its `pyproject.toml` is normalised by `packaging.version.Version`, the code hatchling,
  setuptools and poetry-core build with. The floor is hatchling 1.32.4's own.
- **A project holding both `.github/workflows/` and `.gitlab-ci.yml` gains the GitLab rooms
  (`beadloom-3618`, `beadloom-ba9w.22`, RFC D6 as amended).** With no `rooms.pipelines` the
  census reads both files: on this repository that is 36 rooms against 33. The ordering S2a
  shipped first, GitHub read and GitLab set aside, was withdrawn by the owner's ruling of
  2026-10-19 before any release. The census is a report and moves no exit code. An `Unresolved`
  entry about the packaging names the file it read (`backend/pyproject.toml`).
- **A census that derives no room says why (`beadloom-3618`).** `rooms` and the three formats of
  `ci` print `rooms: not derived — <reason>` where they printed `0 of 0 declared room(s)` or
  `This project declares no room`. The reason names the files looked for, a pipeline this census
  does not read (a `Jenkinsfile`, `.circleci/config.yml` and five more), or the key that left
  every file unread. The Gate's coverage statement names a file the key left unread instead of
  saying the project declares no pipeline. `rooms --dimension` on such a census still exits 2.
- **The clean room's hint is derived from the project it measures (`beadloom-cptm`).** The
  sources are its `src/` or its directory, the import line names its first package, and the
  suite line runs its pytest `testpaths`, where 9.0.0 printed `<room>/src`, `<room>/tests` and
  `import beadloom` on every project. A project with no importable package gets the suite line
  alone. `What this room cannot answer` is a list of three sentences, and the first now names
  the tests and tools that read git.
- **`config-check` names what it compared (`beadloom-ixbd`, RFC D7).** Every run that compares
  the `CLAUDE.md` body prints `CLAUDE.md: compared .claude/CLAUDE.md against its composition
  from .beadloom/flow.yml, layers ..., with the project name '<name>' from <source>` on stderr.
  The body finding's reason and the Gate's `config-check` summary, in text and in JSON, end with
  the same clause.
- **`config-check`'s file set follows `tools:` (`beadloom-ybxm`).** A project composed for
  Cursor alone no longer reads five `.claude/agents/<role>.md missing` warnings. A project
  declaring `cursor` is told when `.cursor/agents/*` or `.cursor/rules/*.mdc` are missing, so a
  Cursor-only project composed by 9.0.0 reads five `missing` warnings on the rules, at exit 0,
  until `setup-agentic-flow` writes them.
- **A release moves the rendered section of both tools' core alike (`beadloom-ba9w.24`).** On a
  project composed for `claude` and `cursor`, a version bump reports one finding per file with
  one reason, `auto-managed section(s) stale: project-info`, and one `setup-rules --refresh`
  repairs both, printing a line for each file. Measured on a scratch project composed clean,
  then moved from version 1.0.0 to 2.0.0 with a dependency added: before, the Cursor rule read
  `composed body is stale vs CORE + the flow.yml overlays + the project layer` and the refresh
  left it stale (exit 1). Now the refresh is followed by `config-check` exit 0, and the rule's
  body equals `CLAUDE.md` byte for byte. A hand edit inside the rule's rendered section reads
  `section(s) stale`, where it read `hand-edited`. The exit code is 1 before the refresh in both
  versions, as on a project composed for `claude` alone.
- **The composed landing instructions give the order that lands the release (`beadloom-89gm`,
  RFC D12).** The landing fragments in both languages, the coordinator checklist and the core's
  merge-slot line read acquire → commit → release → `bd export` → the export landed → push, and
  name `beadloom landing-check`. The export is landed by one more commit by path.
- **`doctor` prints `No git root above the project root.` and `Every indexed path is POSIX.` on
  every project (`beadloom-7pd6`, `beadloom-27br`).** This repository's doctor step reads 15
  checks, where the tree S1 merged read 13.
- **The Gate names the rule it attributed findings by, and a `Bead:` line git read no trailer from
  (`beadloom-b23f`, `beadloom-7kas`, `beadloom-ba9w.18`).** Every format prints the rule before
  the owners, ``attributed by the files the commits carrying `Bead: <id>` changed``, and the range,
  `over <base>..HEAD`, where the base is the one `scope-check` judges against. A claimed bead
  with no bound commit is told that no commit on the range carries its trailer. When a
  `Bead: <id>` line stands where git reads no trailer, the report counts the commits that carry
  it and says where it stands, outside the message's final paragraph or in a final paragraph git
  does not read as a trailer block, instead of denying the line. A `doc-stale` or `doc-missing`
  finding carries the pair's code file as a second location.
- **The liveness headline of a glob made unmatchable by an inferred source root
  (`beadloom-ba9w.18`).** A `forbid_import` or `test_import_boundary` finding whose only reason is a
  source root inferred from the index reads `Rule 'x' looks unable to fire: ... and looks
  unmatchable: ...`, where it read `cannot fire` and `can match none`, because an importable
  package of that name would still fire it. The rule type, the level (`warn`) and the count of
  inert rules are unchanged.
- **The pre-commit hook's ruff leg reads ruff's own exit code (`beadloom-7i09`, BDL-UX #327).** It
  passes the files as arguments rather than through `xargs`, which folded `command not found` into
  the exit code of violations, shows ruff's or uv's standard error, and runs from the outermost
  directory holding a `pyproject.toml` above each file, so ruff reads the nearest configuration.
  Measured on the monorepo fixture with `uv` and no ruff on the `PATH`: 9.0.0 printed `Warning:
  ruff lint violations in this commit`. This release prints uv's `Failed to spawn: ruff` and
  `Ruff: NOT CHECKED in backend/ -- ruff did not run (exit 2)`. A leg that did not run never
  blocks.
- **The portal draws every title inside its box, routes every line between two top-level nodes
  itself, and names each colour of a line of several kinds in the legend (`beadloom-us5r.1`,
  BDL-082 S2c; the owner's two rulings of 2026-10-11).** A top-level box too small for its
  title is drawn larger and holds its laid-out box: centred where that keeps clear, otherwise
  off its centre a lane from every other box, and where neither fits at the least box for its
  title all the same. No node's title stands on a plate beside its box any more, except on a
  map that does not fit the canvas at the smallest zoom, which keeps its plates by the earlier
  deferral, and the frame's title above the frame. An edge drawn as itself between two
  top-level nodes now follows the overview's own route rather than ELK's, whose runs are
  spaced in layout units. The legend's single grey "several kinds" sample is replaced by one
  entry per colour such lines are drawn in, "several kinds, mostly uses at runtime" with a
  solid indigo sample and "several kinds, mostly depends on" with a solid grey one. A top-level
  leaf whose label is cut short on its card keeps the map's title, drawn whole, at every zoom.
  The overview's router keeps a port through the middle of a box drawn larger however near
  the drawn box's corner it stands, and ends no planned line at the point where an edge of the
  file ends on a top-level box's own border. Measured on the `vue-fsd` fixture (21 nodes)
  before and after: 8 of the shipped browser cases failed (4 titles on plates with lines under them, lines 4.22 px apart, two arrowheads
  with 2.80 and 3.36 px before a bend), and none fail after; on this repository's portal
  `ai_agents` was drawn 8 px wide with its title on a plate beside it, and is now a box 59 px
  wide with its title inside. The test handle's `overviewPlan().routed` names an edge drawn as
  itself as `"\nedge\n" + id`, and its `plates` is empty but on the map held at the smallest
  zoom.

- **`init` reads a slice group as the slices in it (`beadloom-6e2o`, BDL-082 RFC D2).** A
  folder of `pages`, `widgets`, `features` or `entities` is a slice when it holds a standard
  segment (`ui`, `model`, `api`, `lib`, `config`) or an `index` at its top. A folder holding
  neither is a group when it has no code file at its top and a slice below it, at any depth,
  or when it has code at its top and a folder in it holds a standard segment; otherwise it is
  one slice (`beadloom-us5r.2`, `beadloom-us5r.3`, `beadloom-us5r.5`, the owner's ruling of
  2026-10-13). A group gets no node, and each slice in it is one, `<layer>-<group>-<slice>`
  (a group inside a group adds its name), tagged with the layer. `init` reads an `index` with
  the public-API rule's own reader. Measured on 2026-10-13:
  `features/account/settings/{profile,billing}`, where `account` holds only `settings`, gives
  7 nodes against 6, 0 `fsd-public-api` errors against 1, and `billing → profile` as 1
  `fsd-layers` error, invisible when `features-account` was one node;
  `features/checkout/{Checkout.vue, store.ts, store2.ts, components/Total.vue,
  components/Summary/{index.ts, Summary.vue}}`, a slice not yet split into segments, is one
  node holding its 6 files, where reading groups at any depth without the code-at-top clause
  wrote one node for `Summary` and left 4 files in no node; the specification's group with
  `helpers.ts` at its top stays `features-auth-login` and `features-auth-register`,
  `register → login` 1 `fsd-layers` error and `helpers.ts` 1 group-top warning.
  Measured on 2026-10-11 on the
  specification's example (`features/auth/{login,register}`, `register` importing `login`, a
  page importing both) after `init --yes`, `lint --strict`, `30624370` against this tree:
  5 nodes against 6 (`features-auth` becomes `features-auth-login` and
  `features-auth-register`), 2 false `fsd-public-api` "no index" errors against 0, and the
  sharing the specification forbids, invisible before, is 1 `fsd-layers` error
  (`features-auth-register → features-auth-login`). The exit code stays 1. Steiger reports the
  same import (`fsd/forbidden-imports`).
- **`init` writes no cohesion check for `pages` (`beadloom-6e2o`, BDL-082 RFC D3).** FSD 2.1 is
  pages-first: "There's no limit to how much code you can place in a page slice as long as your
  team still finds it easy to navigate". The five other `fsd-cohesion-<layer>` checks stay, so
  `init` writes 8 FSD rules where 9.0.0 wrote 9. An existing `rules.yml` is never rewritten:
  `init` writes one only where none exists, so an adopter who upgrades keeps
  `fsd-cohesion-pages` until they remove it. Measured on a pages-first probe (a 90-symbol page,
  `app`, `shared`): 1 `fsd-cohesion-pages` warning against 0; with a 90-symbol feature beside
  it, its `fsd-cohesion-features` warning stays. Exit code 0 on both, before and after.
- **The rules `init` writes for a Feature-Sliced frontend say the specification
  (`beadloom-6e2o`, BDL-082 RFC D4, D5, D6).** `fsd-public-api` is tagged with every layer,
  `fsd-shared` and `fsd-app` included, so a sidestep into a segment of `shared` or `app` is a
  finding on a project `init` set up. `fsd-slice-shape` is written with `segments:` and the 69
  `discouraged:` names and the specification's reason ("name by purpose, not essence"). The
  header lists the 17 rules `@feature-sliced/steiger-plugin` 0.8.0 turns on in `recommended`,
  one line each, where 9.0.0 named 5, and the comments state `@x` on the entities layer, slice
  groups and the public API of `shared` and `app`. On the two FSD fixtures
  (`tests/fixtures/site/vue-fsd`, `rn-fsd`) `init --yes` writes the same nodes (19 and 18) and
  `lint --strict` reports the same findings before and after.
- **The roles `setup-agentic-flow` composes for a Feature-Sliced project say the specification
  (`beadloom-keki`, BDL-082 RFC D6).** The five `fsd` overlays (dev, explore, review, test,
  tech-writer) state `@x` on the entities layer only (`entities/A/@x/B`, imported by entity B
  alone), slice groups and their `<layer>-<group>-<slice>` nodes, pages-first (start in
  `pages`, extract on a second page's reuse, no size signal for a page), custom segments named
  by purpose with the `discouraged:` names, the three barrel pitfalls (`export *`, an index on a
  segment of a sliced layer, one index per component in `shared/ui` and `shared/lib`) and the
  public API of `shared` and `app`. `insignificant-slice` stays on for an adopter; Beadloom's own
  portal switches it off with its reason written beside the switch, and the overlay names that
  as a reasoned exception, not a default. Removed, because the specification contradicts them:
  "no cross-imports between slices of the same layer" with no exception, a size signal that
  asked to split a page, and a slice's top holding "its segments and its `index` and nothing
  else". A project that composes `ddd`, this repository included, gets no changed file. The two
  FSD fixtures gain what the overlays describe: `vue-fsd` a group `features/payment/{card-form,
  pay-button}` with one planted import between its slices and an `@x` pair in `entities`
  (21 nodes where it had 19; `lint --strict` exit 1 with 3 errors where it had 2, the new one
  `fsd-layers` `features-payment-pay-button → features-payment-card-form`), and `rn-fsd` an
  `@x` pair (19 nodes where it had 18; exit 0 and its 1 warning unchanged). Neither `@x` pair
  is a finding, and each is the one `depends_on` edge marked `via: @x`. On the two new graphs
  the portal's layout of 9.0.0 fails 8 browser cases on `vue-fsd` and 1 on `rn-fsd`. With the
  portal change above (`beadloom-us5r.1`) both fixtures' browser suites pass, measured on
  2026-10-13 with Node 22.9.0, and the strict xfail marks are removed.
- **The FSD rules move exit codes only on inputs 9.0.0 read against the specification
  (BDL-082).** Measured by `beadloom-wvzg` on 2026-10-11 on Darwin arm64, CPython 3.13, on
  scratch projects written from feature-sliced.design's reference pages: each probe copied twice, `init --yes` then
  `lint --strict`, by 9.0.0 (installed with `[languages]`) and by this tree. `init --yes` moves
  with `lint --strict`, since it runs the same check.
  - The specification's `@x` example (`entities/artist` importing `entities/song/@x/artist`)
    goes from exit 1 to 0: as a file, as a folder with an index, and under a `layers` rule with
    a `scope:`.
  - Every probe holding a real violation stays exit 1, with fewer findings and the new wording.
  - Custom segments by purpose stay exit 0, with 6 warnings in 9.0.0 and 4 in this tree.
  - `shared` and `app` with `fsd-shared` and `fsd-app` added to the public-API rule's tags stay
    exit 1, with 10 errors in 9.0.0 (6 of them false) and 4 in this tree (all real).
  - No probe moved from 0 to 1. On this repository `lint --strict` reports 0 errors and 69
    warnings with 9.0.0 and with this tree.

- **`slice_public_api` reads `A/@x/B` as a second public API of slice A, open to slice B alone
  (`beadloom-8sml`, BDL-082 RFC D1).** An import landing on `<A>/@x/<B>.*` or
  `<A>/@x/<B>/index.*` is clean when the importer sits in the slice of A's layer whose folder
  is named B, and a finding for any other importer, whose text quotes the specification ("entity
  A can declare a separate public API just for entity B"). Which layer may use `@x` stays the
  layer rule's question. Measured on 2026-10-11 on scratch projects after `init --yes`, 9.0.0
  against this tree: the specification's own example (`entities/artist` reading
  `entities/song/@x/artist` in three import forms) goes from 3 `fsd-public-api` errors to 0; a
  third entity importing the same file stays 1 error, with the new wording; a
  `features/b → features/a/@x/b` import goes from 1 `fsd-public-api` error to 0, and its
  `fsd-layers` error is unchanged.
- **A `layers` rule accepts a cross-import between two entities, and only between entities
  (`beadloom-r15q`, BDL-082 RFC D1).** The reindex records on a derived `depends_on` edge
  whether every import behind it lands on the target's `@x/<importer's folder>` (a file, or
  that folder's `index`): `via: "@x"` in the edge's `extra` when every one does,
  `partly_via: "@x"` and `not_via: "<file>:<line>"` when some do. The fact is rebuilt with the
  import edges on a full and an incremental reindex; an edge the graph YAML declares keeps its
  own row and records no fact. `beadloom export` and the portal's data file carry the first
  form as `via: "@x"` (see *Added*). The layer rule reads the
  fact off the edge: an edge via `@x` between two nodes of the layer its `layers:` list names
  `entities` is no same-layer crossing; on any other layer it is reported with the
  specification's note ("`@x` is for the Entities layer only", quoting "only use this notation
  on the Entities layer, where eliminating cross-imports is often unreasonable"); a mixed edge
  is reported at the import that does not go through `@x`. Measured on 2026-10-11 on scratch
  projects after `init --yes`, `lint --strict`, this tree before the change (`2d446b23`)
  against after: the specification's own example goes from 1 `fsd-layers` error (exit 1) to 0
  (exit 0); `features/b → features/a/@x/b` stays 1 error, now in the specification's words;
  an artist entity with one import through the song's index beside its `@x` imports stays 1
  error, now at `src/entities/artist/model/rel.ts:2`; a third entity importing the API opened
  to the artist, and the example with the edge declared by hand, stay 1 plain crossing each.
  Steiger 0.7.0 with plugin 0.8.0 (the recommended set, `insignificant-slice` off) agrees on
  three of the five, the mixed edge at the same line; it accepts the features pair, because it
  applies `@x` on every sliced layer, and it does not read the graph YAML, so the declared edge
  is clean to it. On this repository
  `lint --strict` reports 0 errors and 69 warnings before and after, and `site-fsd-layers`
  judges 78 of 470 live `depends_on` edges before and after.
- **`slice_public_api` covers the segments of `shared` and `app` when its `tags:` name them
  (`beadloom-8sml`, RFC D5).** A segment, a node `part_of` a node carrying its tag, is entered
  through its `index`, and in `shared/ui` and `shared/lib` through a per-component index
  (`shared/ui/button/index`) as well; two segments of one layer import each other freely, and
  the layer's own node is not judged. A finding calls the unit a `segment` and names its
  entries. Measured on the probe of the specification's `shared` examples, with `fsd-shared` and
  `fsd-app` added to the rule's tags: 9.0.0 reports 4 errors, two of them false (an import of
  `@/shared/ui/button` read as entering a segment with no index, and `shared/routes` importing
  `shared/ui`); this tree reports 2, the two sidesteps Steiger reports too. With the tags `init`
  9.0.0 writes, both report 0.
- **`slice_shape` is a deny-list by purpose (`beadloom-8sml`, RFC D4).** A folder at a slice's
  top is a finding when its name is in the new optional key `discouraged:` and not in
  `segments:`; any other name is fine, `@x` included. `discouraged:` defaults to the 69 names
  of `@feature-sliced/steiger-plugin` 0.8.0's `segments-by-purpose` rule (`components`,
  `hooks`, `types`, `utils`, `helpers`, `store` and 63 more), may be an empty list, and is
  refused on every other rule type. `segments:` keeps its meaning as the known-good set. The
  `rules` table stores the list beside the segments. Measured on the probe
  `features/x/{ui,analytics,components,hooks}`: 9.0.0 reports 3 warnings, this tree 2
  (`components/`, `hooks/`); on the `@x` example, 1 warning on `@x/` against 0. Inside a slice
  group read as one slice by `init` 9.0.0 (`features/auth/{login,register}`), the 2 warnings
  on `login/` and `register/` are gone. A layer's own node — `shared` or `app` when the rule's
  tags name them — is never judged for shape, nor are its segments: `/docs/reference/layers`
  lists `store`, `routes`, `styles` and `entrypoint` as segments of App, so `app/store/` and a
  code file at `app`'s top are no finding, where Steiger's `segments-by-purpose` reports
  `app/store` (S1 review `beadloom-r4ck`).
- **`slice_shape` reports a code file at the top of a slice group (`beadloom-8sml`, RFC D2).** A
  group is a folder between a sliced layer's folder and its slices that no node claims; "there
  should be no code sharing in that folder". Measured on `features/auth/{login,register}` with
  a node per inner slice and `features/auth/shared.ts`: 9.0.0 reports nothing, this tree 1
  warning. On this repository `site-fsd-public-api` and `site-fsd-slice-shape` report 0
  findings before and after.
- **Where Beadloom and Steiger differ on the slice rules, by the specification's text**
  (measured by `beadloom-wvzg` beside Steiger 0.7.0 with plugin 0.8.0, recommended set).
  `features/b` importing `features/a/@x/b` is a `layers` finding here and clean to Steiger,
  which accepts `@x` on every layer. A feature importing `entities/song/@x/artist` is a
  `slice_public_api` finding here and clean to Steiger: the specification opens that file to
  code inside `entities/artist/` alone. An `@x` pair declared in the graph YAML is a crossing
  here; Steiger reads no YAML. A loose code file in `shared/ui` outside a component folder is a
  finding here when imported. `app/store` is a finding to Steiger and not here. The
  [rule-engine SPEC](docs/domains/graph/features/rule-engine/SPEC.md) keeps the table.

### Fixed

- **Federation reads UTC timestamps ending in `Z` on Python 3.10 (BDL-UX #539,
  `beadloom-ba9w.34`).** At `5b6d6248` the injected UTC clock raised `ValueError`
  and a satellite timestamp with the same suffix yielded an unknown age. On 2026-12-16
  the two clocks on the fixture both measured 30 seconds for the equivalent exports.
  Malformed export timestamps still yield an unknown age.

- **Gemfile heredocs inside Ruby interpolation and across literal line separators
  (BDL-UX #537, `beadloom-ba9w.32`).** At `d48fbe3f` a form feed in a body or
  an opener in string interpolation could expose a literal gem to refresh and doctor.
  The reader now follows physical lines and recognizes interpolated openers.
  On 2026-12-15 it agreed with the 33 additional Ruby fixtures, up from one.

- **Quoted Gemfile heredocs keep literal text out of dependency names (BDL-UX #536,
  `beadloom-dni5`).** At `a2f7a5ec` a quoted delimiter such as `<<~"RUBY-1"` let
  `gem "rspec"` inside the body reach both the generated Tests line and doctor's
  confirmation. On 2026-12-15 the reader kept only the real declarations in 6 of
  120 fixtures accepted by Ruby 2.6.10 before the fix and in all 120 afterwards.

- **Gemfile heredoc and POM CDATA text declares no dependency (BDL-UX #531,
  `beadloom-7kn9`).** Measured on 2026-11-22 at `ccf1f2b0`, a heredoc containing
  `gem "rspec"` made doctor confirm rspec and `setup-rules --refresh` render
  `- **Tests:** rspec`; POM CDATA containing a testng dependency did the same for testng and
  rendered `- **Tests:** junit, testng`. The shared manifest reader now ignores those literal
  bodies: the Gemfile renders no Tests line, the POM renders `- **Tests:** junit`, and doctor
  reads the same declared names. The real rails and junit declarations are unchanged.

- **A setuptools `attr` module is looked for where setuptools looks for it (BDL-UX #501,
  `beadloom-ycv8`).** The version reader took the whole dotted path before the attribute as the
  module and looked for `src/<module>/__init__.py` and then `<module>/__init__.py`. Measured on
  2026-10-28 at `5d55efbc`, over `attr = "VERSION"` and a root `__init__.py` holding
  `VERSION = "1.0.0"` doctor read
  `pyproject.toml declares a dynamic version Beadloom did not follow (neither src/VERSION/__init__.py nor VERSION/__init__.py exists)`,
  and over `attr = "app.about.VERSION"` it named `app/about/__init__.py` beside an existing
  `app/about.py`. Setuptools reads both modules and builds `1.0.0` from each. The module is now
  found as setuptools' `read_attr` finds it: a bare `attr` names the module `__init__`; the
  path comes from `package-dir`, a `packages.find` `where` of one directory, or `src` when
  `src/` is a directory and setuptools' discovery runs; and `<path>.py` is tried before
  `<path>/__init__.py`, the first that exists alone read. Over 37 layouts the reader gave
  setuptools' number, or none where setuptools fails, in 12 before and 36 after. Four layouts
  that gave a version for a build setuptools fails now read `INFO`, and three that compared the
  claim with another module's version now compare it with the one setuptools builds. An absent
  module is named by the two files setuptools tries, `neither app.py nor app/__init__.py exists`.
  The hatch readers, the attribute rule of #497 and this repository's doctor, `prime` and
  composed files are byte-identical.

- **The CLAUDE.md sentence for a project-info section with no fact line names what Beadloom
  read (BDL-UX #487, `beadloom-y06r`).** `setup-rules --refresh` wrote one sentence whatever
  it had read, ``Beadloom found no `pyproject.toml`, `package.json` or `Cargo.toml`, and no `.beadloom/flow.yml` declaring a stack.``
  Measured on 2026-10-28 at `3cb37481` over 30 cells, all 16 fallback cells held it and
  changed: a `pyproject.toml` declaring only `click` that the renderer had just read, a
  dynamic version under a hatch `path`, a `go.mod`, a `package.json` with a `//` comment and
  a `flow.yml` the loader refuses among them. The sentence now names the manifests read
  (``No project facts listed: Beadloom read `pyproject.toml`, which declares no test framework Beadloom knows, no ruff, no mypy and no version.``),
  each file present and not read with its reason, a `dynamic` or workspace version not
  followed, and why no stack was read. `found no` is said only of a project with no manifest,
  and then of all seven manifests the readers look for. The 14 cells with a fact line, every
  other line of the file and doctor's output are byte-identical.

- **The `sync-check --report` note counts the rows the check read, and names the `unverified`
  and the `exempt` rows apart from the judged ones (BDL-UX #465 and #461, `beadloom-x1dl`).**
  Measured on 2026-10-28 at `0a5324a8` over the every-verdict fixture, the whole-project report
  printed `the other verdicts count the 8 row(s) the check read: 7 judged, 1 exempt by declaration.`
  while its table held a `[not verified]` row (`not checked: no baseline`), and
  `--report --ref unsure` printed `the other verdicts count the 1 row(s) the check judged.` over
  that one row. The sync-check SPEC stated 'judged' two ways. By the owner's rulings of
  2026-10-26 and 2026-10-27, a row is judged when the check reached a verdict on it, an
  `unverified` or an `exempt` row never is, and the note says `the N row(s) the check read`
  over every population. The two reports now print
  `the 8 row(s) the check read: 6 judged, 1 not verified, 1 exempt by declaration.` and
  `the 1 row(s) the check read: 0 judged, 1 not verified.`; a report with neither kind of row
  prints `the N row(s) the check read.` where it printed `the N row(s) the check judged.`. The
  count comes from the `ClosingSentence` the closing sentence is decided by. The closing
  sentences, `sync-update`, the plain run, `--porcelain` and `--json` are unchanged, and no
  exit code moved.
- **A composed command or role names no tool as the project's, and the STACK commands of
  `CLAUDE.md` are the ones the project declares (BDL-UX #490, `beadloom-w2dq`).** The stack
  overlays composed one toolchain into every project of a stack. Measured on 2026-10-28 at
  `599c4980` over a Python project whose `pyproject.toml` declares nothing but `[project]`:
  `setup-agentic-flow` wrote `uv run pytest`, `uv run ruff check src/ tests/` and
  `uv run mypy src/` into the STACK section of `.claude/CLAUDE.md` and of the Cursor core
  rule, `Package manager: uv`, `Linter: ruff (lint + format)` and `Typing: mypy --strict` into
  `templates.md`, and `--cov-fail-under=80` into the test role, while section 0.1 of the same
  file read `- **Stack:** Python` alone. The coordinator command carried `Bash(uv:*)`,
  `Bash(pytest:*)`, `Bash(ruff:*)` and `Bash(mypy:*)` for a JavaScript project too, and this
  repository's composed set read `ruff (lint)` in section 0.1 and `ruff (lint + format)` in
  `templates.md`. Under the owner's rule of 2026-10-27, the commands are now the
  `stack-commands` auto-region, rendered from the reading section 0.1's tool lines take and
  re-rendered by `setup-rules --refresh`: a command per declared tool with what its
  configuration says, `uv run` only over a `uv.lock` or a `[tool.uv]` table, and a comment
  naming each tool given no command. The commands and roles, which no refresh reaches, state
  no tool and point at that region. Over the same project the first composition now writes
  three comments and `beadloom ci`. A flow composed before this change reads in
  `config-check` as a composition that moved, and `setup-agentic-flow` recomposes it.

- **The project's name is read from the manifest's project table only (BDL-UX #482,
  `beadloom-v3os`).** The reader took the first `name =` line of a `pyproject.toml` or a
  `Cargo.toml`, whichever table held it. Measured on 2026-10-28 at `36b07a02`: a
  `pyproject.toml` with `[tool.custom]` / `name = "not-the-project"` before `[project]` /
  `name = "real"` made the first `setup-agentic-flow` write `## 0.1 Project: not-the-project`
  into `CLAUDE.md`, `init` name its root service `not-the-project` and `prime` print
  `# Project: not-the-project`. A `Cargo.toml` with `[[bin]]` / `name = "tool"` before
  `[package]` did the same with `tool`. With the change applied all three read `real`. The
  name is read from `[project]`, then from `[tool.poetry]` where `[project]` declares none,
  and from `[package]` in `Cargo.toml`, through the table reader of BDL-UX #480, so a later
  table, a sub-table and an array of tables lend no name. A manifest whose project table
  declares no name names nothing, and the next manifest is read, then the directory, as when
  the file held no `name =` line: a `[project]` without a name beside a named `[tool.other]`
  now gives the folder's name. 15 of 33 measured manifests changed; every command exits 0
  over all of them, before and after.
- **A version read from a `pyproject.toml` is its PEP 440 normal form, and a text that is no
  version is named (BDL-UX #503, `beadloom-uhbd`).** Beadloom reported the version as written,
  and doctor read the claim only as far as its `X.Y.Z`. Measured on 2026-10-28 at `e4f26e35`
  under a `[tool.hatch.version]` `path`: over `__version__ = "1.0.0-rc1"` a claim of
  `1.0.0rc1`, the name hatchling 1.32.4 gives the wheel, read
  `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 1.0.0-rc1`, and
  `setup-rules --refresh` wrote `- **Current version:** 1.0.0-rc1`. Over a triple-quoted
  `__version__` holding `1.0.0`, from which hatch reads `"` and fails to build, the refresh
  wrote `- **Current version:** "`. With the change applied the first reads
  `[ok] Version claim matches: 1.0.0rc1` and writes `- **Current version:** 1.0.0rc1`, and the
  second reads
  `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (the version `"` read from src/app/__init__.py is not a PEP 440 version) — not verified.`
  and writes no version line. A static `[project]` or `[tool.poetry]` version and a
  setuptools `attr` are normalised the same way, through `packaging.version.Version`, now a
  declared dependency (`packaging>=24.2`); a static text PEP 440 does not accept reads
  `` Beadloom could not read pyproject.toml (the version `1.0.0-` in [project] is not a PEP 440 version) ``.
  A claim in any spelling of the declared version matches it, and a `**Current version:**`
  claim of `1.0rc1` or `1!1.0.0`, which had no `X.Y.Z` at its start and gave no row, is now
  compared. `package.json` and `Cargo.toml` versions are read and compared as written. 52 of
  59 measured cases changed; doctor exits 0 over all of them, before and after.
- **Doctor follows a Cargo version inherited from the workspace (BDL-UX #496,
  `beadloom-ihbb`).** Over a `Cargo.toml` whose `[package]` declares
  `version.workspace = true` and whose `[workspace.package]` declares `1.0.0`, a claim of
  `1.0.0` read
  `[info] CLAUDE.md claims version 1.0.0; Beadloom could not read Cargo.toml (version is not a string) — not verified.`
  over a file Beadloom had read, and `setup-rules --refresh` wrote no version line. Measured
  on 2026-10-28 at `195706d6`, the row now reads `[ok] Version claim matches: 1.0.0` and the
  refresh writes `- **Current version:** 1.0.0`; `version = { workspace = true }` reads the
  same. No `Cargo.toml` above the project root is read. An inheritance not followed is named
  as one:
  `[info] CLAUDE.md claims version 1.0.0; Cargo.toml inherits its version from the workspace, which Beadloom did not find (no [workspace.package] table in Cargo.toml, and Beadloom reads no Cargo.toml above the project root) — not verified.`,
  or `whose [workspace.package] table in Cargo.toml declares no version`, or
  `whose [workspace.package] version in Cargo.toml is not a string`. A `[package]` version
  that is a number or another table keeps `version is not a string`. 10 of 16 measured cases
  changed; doctor exits 0 over all of them, before and after.
- **`sync-check` names every declared document its count holds and no row shows (BDL-UX #455,
  `beadloom-gy2n`).** `summary.declared_docs` counted entries no output named. Measured at
  `af7019d6`: a node declaring `[../NOTES.md, README.md]` printed
  `[missing] added: docs/README.md`, `2 row(s)` and `declared_docs: 3`, with `../NOTES.md`,
  which `reindex` refuses since #449, named nowhere; a node declaring `[x.txt]` printed
  `1 row(s)` and `declared_docs: 2`, with `docs/x.txt` named nowhere. The human output now
  prints `[warn] added: ../NOTES.md (refused: outside docs/)` and
  `[warn] added: docs/x.txt (not a document type the index reads)`, a `*.md` document written
  after the last reindex reads
  `` on disk, not read by the last reindex; run `beadloom reindex` ``, `--json` carries
  `summary.refused_docs` and a `declared_without_row` list, and `--report` names the entries
  under `### Declared documents no row shows` and withholds `All documentation is up to date.`
  over them. The refusals are read from #449's `refused_docs` table. The closing line's row
  count and every exit code are unchanged, and this repository's three outputs differ only by
  `"refused_docs": 0` and `"declared_without_row": []` in `--json`.
- **Doctor no longer confirms a test framework a project does not have, and the CLAUDE.md tests
  line names the test tools of every ecosystem (BDL-UX #506, `beadloom-7dsh`).** Any declared
  dependency counted as a test framework to doctor's test-framework sub-check, while the
  renderer knew one name, `pytest`. Measured on 9.0.0 at `2f5ee3cd`: `**Tests:** click` over a
  `pyproject.toml` declaring `click` read
  `[ok] Test framework claim is declared by this project: click`, and the same claim shape read
  `[ok]` over each of the seven manifests. One list of known test tools,
  `onboarding/scanner/known_test_tools.py`, is now read by both, and the agent-prime SPEC
  enumerates it. A declared name off the list reads
  `[info] Test framework claim 'click' names click, which this project declares and Beadloom does not know as a test framework — not verified.`,
  and `setup-rules --refresh` writes `- **Tests:** jest`, `rstest`, `testify`, `rspec` or
  `junit-jupiter` where it wrote no line. This repository's doctor row and composed CLAUDE.md
  are byte-identical.
- **The Gate's ownership report no longer names a bead the owner of a finding that held before
  its commits (BDL-UX #400, with #457 folded in, `beadloom-5hp4`).** A finding was `owned` by
  every claimed bead whose commits changed one of its files. Measured twice on 9.0.0: the lint
  warning `features-have-bound-tests` on `doc-shape` was attributed to `beadloom-ky4s` because
  its commit edited the node's SPEC, and
  `owned by beadloom-3x0f: 1 finding(s), by the files its commits changed` stood over a
  `missing_sections: Features` its base carried too. The report now runs the steps over the
  commit `<base>..HEAD` begins at, in a temporary worktree it removes, and a finding that holds
  there too, by kind, rule, severity, node, files and message, is `present_before` and owned by
  no bead. Measured on 2026-10-27 over both shapes rebuilt as a fixture, before on
  `88da2ea4`'s `src` and after with the change applied, the line moved from
  `owned by bd-1: 1 finding(s), by the files its commits changed` to
  `bd-1 owns no finding: 0 introduced, 1 present before this commit, by the files its commits changed`;
  a finding the commit introduces reads
  `owned by bd-1: 1 finding(s) introduced, 0 present before this commit, by the files its commits changed`.
  The JSON `claims` entry carries `introduced`, `present_before` and `not_compared`, and
  `ownership.comparison` names the commit. A base the Gate cannot read, as in a shallow clone,
  is named as `not compared against the base: <reason>` and no finding is called owned.
- **A hatch version source Beadloom does not execute is named, not read as a literal (BDL-UX
  #502, `beadloom-58j7`).** Under `[tool.hatch.version]` `source = "code"` hatch executes the
  module at `path` and builds the `__version__` it leaves, while Beadloom read the module's
  first `__version__` string literal. Over `__version__ = "1.0.0"` and then
  `__version__ = "2.0.0"`, a claim of `1.0.0` read `[ok] Version claim matches: 1.0.0` and a
  claim of `2.0.0` read
  `[warn] Version drift: CLAUDE.md claims 2.0.0, this project declares 1.0.0`, which
  `setup-rules --refresh` rewrote to `- **Current version:** 1.0.0`, where hatchling 1.32.4
  builds `2.0.0`. Measured on 2026-10-27, before on `65c1230c`'s `src` and after with the
  change applied, both claims read
  `[info] CLAUDE.md claims version <claim>; pyproject.toml declares a dynamic version Beadloom did not follow ([tool.hatch.version] sets source "code", which executes the module for its version, and Beadloom does not execute project code) — not verified.`
  and the refresh writes no version line. An empty `source`, which hatch refuses, and any
  other source (`env`, `vcs`, a plugin) are named the same way with or without a `path`;
  hatch's `regex` source, a table that sets its own `pattern` and a setuptools `attr` read as
  before. 16 of 23 measured cases changed.
- **A `[tool.hatch.version]` `path` is read as hatch's default pattern reads it (BDL-UX #500,
  `beadloom-9uia`).** Beadloom read the module for its first `__version__` assignment, while
  hatchling builds the version from the first line its default pattern
  `(?i)^(__version__|VERSION) *= *(['"])v?(?P<version>.+?)\2` matches. Over a module holding
  `VERSION = "1.0.0"` and then `__version__ = "9.9.9"`, a claim of `1.0.0` read
  `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 9.9.9` and
  `setup-rules --refresh` wrote `- **Current version:** 9.9.9`, where hatchling 1.32.4 builds
  `1.0.0`. `__version__ = "v1.0.0"` read as `v1.0.0`, and an annotated or indented
  `__version__`, which the pattern matches nowhere so the build fails, read as a match.
  Measured on 2026-10-27, before on `fe5868d4`'s `src` and after with the change applied, the
  three rows read `[ok] Version claim matches: 1.0.0`, `[ok] Version claim matches: 1.0.0`
  and
  `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (no line of src/app/__init__.py matches hatch's default version pattern) — not verified.`
  A table that sets its own `pattern` is named and not read by the default one, and a
  setuptools `attr` is read as before. 27 of 42 measured cases changed.
- **A setuptools `attr` version is read from the attribute it names (BDL-UX #497,
  `beadloom-acev`).** Over a `pyproject.toml` declaring `dynamic = ["version"]` and
  `version = { attr = "app.VERSION" }`, with `src/app/__init__.py` holding
  `__version__ = "9.9.9"` and `VERSION = "1.0.0"`, the project's version read `9.9.9`: a claim
  of `1.0.0` was reported as
  `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 9.9.9`, a claim of
  `9.9.9` as a match, and `setup-rules --refresh` wrote `- **Current version:** 9.9.9`.
  Measured on 2026-10-27, before on `75b6d3cd`'s `src` and after with the change applied, the
  row now reads `[ok] Version claim matches: 1.0.0` and the line
  `- **Current version:** 1.0.0`. The attribute is the `attr`'s last dotted component. A
  module that does not assign it is named `<path> assigns no VERSION`, and a chained
  `__version__ = VERSION = "1.0.0"` is read under an `attr`. A `[tool.hatch.version]` `path`
  kept reading `__version__` until BDL-UX #500. 23 of 35 measured cases changed.
- **Doctor's version row names a dynamic version Beadloom did not follow (BDL-UX #495,
  `beadloom-eeje`).** Over a `pyproject.toml` declaring `dynamic = ["version"]` whose
  `[tool.hatch.version]` `path` names a missing file, a claim of `1.0.0` read
  `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`
  The project declares its version, dynamically. Measured on 2026-10-27 at `38d1abcf`, the
  row now reads
  `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (src/app/__init__.py does not exist) — not verified.`
  A `__version__` that is a number, a call or an f-string, a module with no `__version__`, a
  setuptools `attr` module that is missing, and a backend Beadloom does not follow
  (setuptools-scm, flit, pdm, hatch-vcs) are named the same way; 28 of 38 measured cases
  changed. The declaration stops the reading order, so a `package.json` beside it no longer
  turns the claim into version drift and `setup-rules --refresh` no longer writes its version
  into CLAUDE.md. `__version__ = version("app")` no longer reads as the version `app`, and an
  annotated `__version__: str = "1.0.0"` is now read.
- **Doctor's version row names a manifest Beadloom could not read (BDL-UX #479,
  `beadloom-k33s`).** Over a `package.json` holding a `//` comment and declaring `1.0.0`, a
  claim of `1.0.0` read
  `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`
  The project declares its version in a file that does not parse. Measured on 2026-10-27 at
  `b0236144` over the monorepo fixture, the row now reads
  `[info] CLAUDE.md claims version 1.0.0; Beadloom could not read package.json (not JSON: Expecting property name enclosed in double quotes at line 2, column 3) — not verified.`
  A manifest that is not UTF-8, an empty or non-object `package.json`, a `version` that is not
  a string and a `dynamic` version module that is not UTF-8 are named the same way; 20 of 46
  measured cases changed. A manifest not read ahead of the one declaring a version, in the
  reading order `pyproject.toml`, `package.json`, `Cargo.toml`, leaves the version unknown:
  beside a commented `package.json` declaring `1.0.0`, a `Cargo.toml` declaring `2.0.0` no
  longer turns a claim of `1.0.0` into version drift, and `setup-rules --refresh` no longer
  writes `- **Current version:** 2.0.0` into CLAUDE.md. A project whose manifests are read keeps
  its row and its line.
- **The doctor SPEC's Invariants and Constraints state what `run_checks` and
  `beadloom doctor` do (BDL-UX #477, `beadloom-k2zt`).** Judged sentence by sentence and
  measured at `c311f6ca` on 2026-10-27, nine of their 35 sentences were false. A check that
  raises ends the run, so the connection checks do not always execute and a failure in one
  does affect the others: over a locked index `run_checks` raised `database is locked` out of
  `_check_empty_summaries` and called no other check. `_check_agent_instructions` returns one
  row per sub-check that applies, five `OK` rows over a project whose claims all hold rather
  than exactly one, and `_check_stale_sync` adds an `INFO` row after its N warnings.
  `beadloom doctor` before any reindex refuses with exit 1 rather than reading misleading `OK`
  rows, which an index with no row does read (`11 check(s) clean`). `beadloom doctor` is not
  strictly read-only: it opens the index through `open_db`, which switched a rollback-journal
  index to WAL and changed its sha256.
  The other three: `run_checks` also issues a `PRAGMA database_list`, not only `SELECT`s,
  `_check_agent_instructions` also reads the file a `dynamic` version names, and over a
  locked index `beadloom doctor` stops in `open_db`, before the first check.
- **The document-language sentence of CLAUDE.md names where its language came from
  (BDL-UX #489, `beadloom-byad`).** `setup-rules --refresh` ended the sentence with
  ``set by `language: en` in `.beadloom/flow.yml` `` whenever it fell back to English: over a
  `flow.yml` with no `language:` key, over a project with no `flow.yml`, and over a
  `flow.yml` the loader refuses, a `language: ru` beside an unknown stack included. Measured
  on 2026-10-27 at `1563cc9c` over 18 `flow.yml` cases, 14 changed. A `flow.yml` that sets a
  tag reads as before (``Russian — set by `language: ru` in `.beadloom/flow.yml` ``), and
  the three defaults now name the reason: ``Beadloom's default: `.beadloom/flow.yml` sets no `language:` tag``,
  ``Beadloom's default: the project has no `.beadloom/flow.yml` file``, or
  ``Beadloom's default: `.beadloom/flow.yml` is not a valid flow configuration, so no language was read from it``.
  This repository's own CLAUDE.md moves to the first of them. A project composed by
  `setup-agentic-flow` records `language: en` and keeps its sentence.

- **The linter and type-checking lines of CLAUDE.md say only what the project configures
  (BDL-UX #488, `beadloom-b0jl`).** `setup-rules --refresh` wrote
  `- **Linter/formatter:** ruff (lint + format)` and `- **Type checking:** mypy --strict`
  for every project declaring the tool: this repository's toolchain, written as the
  adopter's. Measured on 2026-10-27 at `0b30d7f9` over the monorepo fixture with a
  `pyproject.toml` declaring `ruff` and `mypy` and holding `[tool.mypy] strict = false`, the
  region now reads `- **Linter/formatter:** ruff` and `- **Type checking:** mypy`. Each word
  after the tool's name is read from the configuration the tool itself reads, in the tool's
  lookup order (`mypy.ini`, `.mypy.ini`, `[tool.mypy]`, `setup.cfg`; `.ruff.toml`,
  `ruff.toml`, `[tool.ruff]`), or from a `.pre-commit-config.yaml` hook, and dropped when
  neither says it: ruff is followed by `(lint)`, `(format)`, `(lint + format)` or nothing,
  and mypy by `--strict` or nothing. A Makefile, `tox.ini` or CI workflow is not read. This
  repository's own line moves to `- **Linter/formatter:** ruff (lint)`: it configures
  `[tool.ruff.lint]` and no formatter. Doctor reads neither line, and its rows are unchanged.

- **The tests, linter and type-checking lines of CLAUDE.md name only a tool the project
  declares (BDL-UX #476, `beadloom-cjwe`).** `setup-rules --refresh` wrote
  `- **Tests:** pytest`, the ruff line and the mypy line whenever the tool's name occurred in
  the manifests' text. Measured on 2026-10-27 at `91843ae1` over the monorepo fixture with a
  root `go.mod` that requires `example.com/real` and excludes `example.com/pytest-shim`, the
  project-info region read `- **Stack:** TypeScript` and `- **Tests:** pytest`, and `doctor`
  then read
  `[warn] Test framework claim names nothing this project declares: pytest (declared: real)`.
  The region now reads `- **Stack:** TypeScript` alone and `doctor` closes on
  `14 check(s) clean`. Each line is written when the tool is one of the names the project's
  manifests declare, the names doctor's test-framework sub-check reads, compared as Python
  compares distribution names. A name in a comment, inside another name (`pytest-shim`,
  `ruff-lsp`, `mypy-extensions`), a `[tool.pytest.ini_options]`, `[tool.ruff]` or
  `[tool.mypy]` table and a `package.json` that does not parse now write no line, and
  `pytest-cov` alone writes no tests line. `pytest_cov` declared beside `pytest` now adds
  ` + pytest-cov`. A manifest declaring the tool by name writes the same lines as before.

- **In `go.mod` only a `require` directive declares a dependency (BDL-UX #484,
  `beadloom-fn16`).** The reader of the declared dependency names matched one pattern against
  every line, so the module lines of an `exclude (` and a `replace (` block read as
  requirements. Measured on 2026-10-27 at `e8afb6bf` over the monorepo fixture with a root
  `go.mod` that requires `example.com/real`, excludes `example.com/excluded` and replaces
  `example.com/old` in blocks, `doctor` read a `**Tests:** excluded` claim as
  `[ok] Test framework claim is declared by this project: excluded` and closed on
  `14 check(s) clean`. The row now reads
  `[warn] Test framework claim names nothing this project declares: excluded (declared: real)`
  and the run closes on `1 warning(s)`; a claim naming `old` moves the same way. The file is
  read by its directives, as the `go` command reads it: a `require` line and the lines of a
  `require (` block declare, and `exclude`, `replace`, `retract`, `tool`, `godebug` and the
  other directives declare nothing in either form. A quoted module path and a path of one
  segment in a `require` are now declared, and a block that never closes runs to the end of
  the file. A requirement marked `// indirect` is declared as before. The project-info line
  of CLAUDE.md reads no `go.mod` and is unchanged. A `go.mod` with no `exclude (` or
  `replace (` block, no quoted or one-segment requirement and no unclosed block reads as
  before.
- **A TOML table header written after indentation is read (BDL-UX #480, `beadloom-jdin`).**
  TOML ignores the whitespace before a table header, and the reader of the declared
  dependency names looked for a header at the start of its line only. Measured on 2026-10-27
  at `9823dd97` over the monorepo fixture with a `Cargo.toml` whose header is written
  `  [dev-dependencies]`, `doctor` read a `**Tests:** proptest` claim as
  `[warn] Test framework claim names nothing this project declares: proptest (declared: no dependency)`,
  and a `pyproject.toml` whose header is written `  [project.optional-dependencies]` read a
  `pytest` claim the same way. Both rows now read
  `[ok] Test framework claim is declared by this project: <name>`. Over an indented
  `[project]` table, `setup-rules --refresh` wrote
  `- **Stack:** Python` and no version bullet; it now writes
  `- **Stack:** Python — click, rich` and `- **Current version:** 1.2.3`, and the version
  reader no longer takes the `version` of an indented table after `[project]` as the
  project's. A header is found where TOML finds one: a line of a multi-line array or string
  that begins with `[` is no header, and an array of tables (`[[bin]]`,
  `[[tool.mypy.overrides]]`) ends the table before it, so its keys are no dependencies. An
  indented `module` line of `go.mod` now names the project. The other readers of the seven
  manifests accepted indentation already. A manifest whose headers stand at column one, with
  no array of tables and no line inside a value that begins with `[`, reads as before.
- **A dependency manifest Beadloom cannot read is named, not read as declaring nothing
  (BDL-UX #478, `beadloom-atvb`).** JSON has no comments, so a `package.json` holding one does
  not parse, and the reader of the declared dependency names returned no name for it, the
  answer for a project that declares none. Measured on 2026-10-26 at `83790382` over the
  monorepo fixture with a root `package.json` declaring `jest` under the line
  `// the web client`, `doctor` read a `**Tests:** jest` claim as
  `[warn] Test framework claim names nothing this project declares: jest (declared: no dependency)`
  and closed on `1 warning(s)`. The row now reads
  `[info] Test framework claim 'jest'; Beadloom could not read package.json (not JSON: Expecting property name enclosed in double quotes at line 2, column 3) — not verified.`
  and the run closes on `0 warning(s), 1 info`. The same holds for a trailing comma, an empty
  `package.json` and one whose top level is no object, and for a manifest of any of the
  seven kinds that is not UTF-8, which used to count as absent. A claim that a manifest
  Beadloom read declares still reads `OK`. A UTF-8 byte-order mark is dropped when a
  manifest is decoded, so it no longer hides the first table of a `pyproject.toml` or a
  `Cargo.toml` or makes a `package.json` fail to parse. The project-info line
  `setup-rules --refresh` writes is unchanged over such a file: it names no dependency it
  cannot read.
- **A comment in a dependency manifest declares no dependency (BDL-UX #475, `beadloom-8xcv`,
  closing `beadloom-xx30`).** Both readers of the `pyproject.toml` dependency arrays collected
  every quoted string, a quoted string inside a `#` comment included. Measured on 2026-10-26
  at `676f8c9f`, `"click",  # replaces 'nose'` made `doctor` read a `**Tests:** nose` claim as
  `[ok] Test framework claim is declared by this project: nose`, and the comment line
  `# VitePress's own parser and markdown-it's port` made `setup-rules --refresh` write
  `- **Stack:** Python — click, s, rich` into CLAUDE.md. Both functions now read the arrays
  through one reader, over text whose comments are removed in each manifest's own syntax:
  the row reads `[warn] Test framework claim names nothing this project declares: nose (declared: click)`
  and the line `- **Stack:** Python — click, rich`. The same removal now applies to a `//`
  or `/* */` comment in `build.gradle`, a `<!-- -->` comment in `pom.xml` and a `=begin`
  block in a `Gemfile`, and npm's `"//"` comment key in `package.json` is no dependency. A
  TOML table header followed by a comment no longer hides the table's names, and a
  requirement with an extra (`"rich[jupyter]"`) no longer ends the `[project]` array the
  project-info line reads. This repository's own manifest declared a dependency named `an`,
  taken from a quoted phrase in a comment of its `dev` group, and declares none now.
- **The CLI reference and the doctor SPEC state the severities `doctor` returns (BDL-UX #474,
  `beadloom-28xs`).** `docs/services/cli.md` said the `agent_instructions_cli_commands` leg
  reports `OK` unconditionally, and a testing scenario of the doctor SPEC said an index
  without the `symbols_hash` column returns `OK` with a skip message. Measured at `b0b21c6e`,
  the CLI leg reads `OK` under every `beadloom` command and `INFO`,
  `CLI surface not available in this process — command count not verified.`, for a caller of
  `run_checks` that never imported the services layer. Since `beadloom-mgux` the symbol-drift
  check over a pair table without that column reads `NOT_RUN`, and `beadloom doctor` closes
  on `15 check(s) clean; 1 check(s) not run (symbol_drift)`. Both documents now say so.
- **`beadloom doctor` no longer reads `OK` for a stack or test-framework claim the project does
  not declare (BDL-UX #473, `beadloom-geso`).** The test-framework sub-check looked for each
  word of the `**Tests:**` claim as a substring of the concatenated manifests, so over a
  `pyproject.toml` declaring only `pytest` the claim `jest for this project` read
  `[ok] Test framework claim is declared by this project: jest for this project`, because
  `project` occurs in `[project]`, and the run closed on `14 check(s) clean` (measured at
  `401bb164`). The stack sub-check looked for each declared name as a substring of the claim,
  so `pythonic` named `python`. Both now ask one question: does a name the project declares
  occur in the claim as a whole word? The test-framework names are the dependencies the
  manifests declare, in any group, read by the new
  `project_facts.declared_dependency_names()`. Measured at `ca25d340` the same fixture reads
  `[warn] Test framework claim names nothing this project declares: jest for this project (declared: pytest)`
  and closes on `14 check(s): 0 error(s), 1 warning(s), 0 info`. An `OK` test-framework row
  now names the declared names it found (`pytest + pytest-cov` reads `pytest, pytest-cov`),
  and each `WARNING` row ends with what the other side said: `(declared: <names>)` or
  `(the claim: <claim>)`. A claim naming `Python` and `pytest` reads byte for byte as before,
  and so do the `INFO` rows. The check reads names, not grammar: `Rust, not python` names
  `python` and reads `OK`.
- **The doctor SPEC describes the agent-instructions sub-checks as the code compares them
  (BDL-UX #472, `beadloom-gw8l`).** It said the version claim was compared with
  `beadloom.__version__`, the packages with `src/beadloom/`, the stack with the keywords
  `python` and `sqlite` and the test framework with the string `pytest`, and that a sub-check
  read `OK` or `WARNING`. Since BDL-UX #183 the four project claims are compared with what the
  project declares: the version in its manifests, its own `src/` packages, the `stack:` of its
  `flow.yml` and its dependency manifests, and a fact it does not declare reads `INFO` with
  `not verified`. Measured at `401bb164` over the monorepo fixture with a CLAUDE.md claiming a
  wrong version, stack, test framework and package, `beadloom doctor` reads five `[warn]` rows
  and closes on `17 check(s): 0 error(s), 5 warning(s), 0 info`. With no manifest and no
  `flow.yml` it reads three `[info]` rows. The SPEC now lists each severity a sub-check can
  return, with its condition and its row.
- **The doctor SPEC counts its checks as its own list does (BDL-UX #470, `beadloom-anic`).**
  It said seven connection checks and an eighth over the project root, seven `OK` rows on an
  all-clear, or eight with a project root, and that `_check_git_root` alone emits `ERROR`.
  Measured at `266f552e`, `run_checks` runs ten checks over the connection and two over the
  project root, and an all-clear produces ten `OK` rows, eleven with a project root and no
  instruction file. `beadloom doctor` reads `11 check(s) clean` over the monorepo fixture and
  `17 check(s)` on this repository, because the agent-instructions check gives its six
  sub-checks names of their own. The locked-index line it quotes reads `7 check(s)`, where
  it read `6`.
- **The doctor closing lines the reference documents and these notes quote count the eleventh
  check (BDL-UX #466, `beadloom-voo5`).** `beadloom-3x0f` added `docs_inside_docs_dir`, and the
  CLI reference, the doctor SPEC and the `doctor` entry below still quoted `10 check(s)`.
  Measured at `ee8407e8` over the monorepo fixture with a `code_imports` table without its path
  column and one backslash path in `file_index`, `beadloom doctor` closes on
  `11 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) partly run (index_separator)`,
  and without the backslash path on
  `11 check(s) clean; 1 check(s) partly run (index_separator)`. The entry below now says which
  count it measured when it was written. The CLI reference and the CI-gate SPEC count 17 checks
  for the Gate's doctor step on this repository, where they read 16 and 15.
- **`beadloom waves` without `--parent` holds a plan against the epic its beads sit under, and
  never against a bead with no child (BDL-UX #458, `beadloom-btyv`; the class of #275).**
  Measured on this repository's tracker, bd 1.0.4: `waves gy2n flt2`, `waves gy2n x5jx`,
  `waves tek4` and `waves tek4 gy2n` printed
  `no work item in this census contains every bead the plan was asked about` and
  `running work not compared`, because the plan kept the short ids while `bd show` resolved
  them. At `26a87656`, `waves beadloom-btyv` printed
  `every ready bead under beadloom-d5i5 is in this plan (1 of 28 bead(s) under beadloom-d5i5 are ready)`,
  and `beadloom-d5i5` is a review bead with no child. At `01270602` all of them print
  `(48 of 275 bead(s) under beadloom-ba9w are ready)` and compare the running work under
  `beadloom-ba9w`. A candidate work item is now a bead the tracker names as some bead's parent,
  and the plan names its beads by the id bd answered with: a short id prints in full, one bead
  typed twice is planned once, and `--parent ba9w` derives the plan `--parent beadloom-ba9w`
  derives instead of `0 wave(s) for 0 bead(s)`. A plan typed in full ids that was already held
  against a bead with children prints as before. For a plan that changes, the exit code can
  move either way: a plan typed in short ids no longer fails its `focus-document` check, which
  read the rows by the typed id (`2 of 2 bead(s) … no row of it names — flt2, gy2n`), and the
  running work it is now compared against can add `running_not_compared` when the tracker
  cannot show a running bead.
- **The `sync-check --report` note under the status table counts an `exempt` row as read, not
  judged (BDL-UX #461, `beadloom-b4ql`).** Measured at `064aba91` over a project of one `ok`
  and one `exempt` row, the whole-project report and `--staged` printed
  `the other verdicts count the 2 row(s) the check judged.` two lines above
  `1 row(s) exempt by declaration, not judged.`. They now print
  `the other verdicts count the 2 row(s) the check read: 1 judged, 1 exempt by declaration.`,
  counted by the `ClosingSentence` the sentence is decided by. A report with no `exempt` row
  printed the note it printed before, until #465 (above). The closing sentences,
  `sync-update`, the plain run, `--porcelain` and `--json` are unchanged, and no exit code
  moved.
- **`sync-check --report` says 'up to date' only of the rows it judged, and names what it did
  not judge (BDL-UX #450 and #440, `beadloom-tek4`).** Measured at `ee6b229c` over the
  every-verdict fixture: `--report --ref excused`, one `exempt` row that `sync-check` prints as
  `not checked`, counted `exempt` 1 and `ok` 0 and closed
  `All documentation of excused is up to date.`; a whole project of one `ok` and one `exempt`
  row closed `All documentation is up to date.`; and `--ref gone` after a reindex,
  `--ref NOPE` and an empty `--staged` ended with their zero-count table and no sentence. By
  the owner's ruling of 2026-10-25, the first now closes
  `No pair judged of excused; 1 row(s) exempt by declaration, not judged.`, the second
  `All judged documentation is up to date; 1 row(s) exempt by declaration, not judged.`, and
  the three empty reports close `No pair read of gone; nothing judged.`,
  `No pair read of NOPE; nothing judged.` and
  `No pair read of the staged pairs; nothing judged.`. A report whose every row is `ok` closes
  as before. One object, `ClosingSentence`, decides the sentence, and `sync-update` asks it
  before it says `All docs for <ref> are up to date.`, so the two commands keep one rule.
  `sync-update`, the plain run, `--porcelain` and `--json` print what they printed, and no
  exit code moved.
- **`waves` no longer places a bead in wave 1 beside a running bead it conflicts with (BDL-UX
  #453, `beadloom-dgaq`).** Measured by the coordinator at `2f99ca11`, with `beadloom-m0eg` in
  progress, `beadloom waves beadloom-3x0f beadloom-tek4` printed
  `2 wave(s) for 2 bead(s), 1 serialisation(s), 2 against 1 running bead(s)` and
  `Wave 1: beadloom-3x0f`, and `3x0f` was launched beside `m0eg`. The same pair named in one
  plan serialised as `beadloom-3x0f | beadloom-m0eg — shared_node: axes-section`. The running
  comparison had found that pair with the same derivation and the same four questions; the
  planner gave it to no placement and printed it only at the foot of the plan. Now the running
  work holds wave 1, and a planned bead that conflicts with it starts in wave 2 or later. Over a
  fixture of those three beads the plan reads
  `3 wave(s) for 2 bead(s), 1 serialisation(s), 2 against 1 running bead(s)`, then
  `Wave 1: no bead of this plan` with `in progress, not in this plan: beadloom-m0eg`, then
  `Wave 2: beadloom-3x0f` and `Wave 3: beadloom-tek4`. Its rows follow the plan's own under
  `Serialised against running work:`, in the words the plan's own rows use. The wave count
  includes wave 1 when the running work holds every planned bead back, and `--json` carries each
  wave's own `index`, which then starts at 2. A plan no running bead conflicts with is laid out
  and printed as before, and no exit code moved.
- **A graph `docs:` entry outside the docs directory is refused by name (BDL-UX #449,
  `beadloom-3x0f`).** Measured at `e0ded298`: a node declaring `docs: [../NOTES.md, README.md]`
  got a `missing` row for `docs/README.md` and nothing for `../NOTES.md`, and `doctor` said
  `Node 'added' has no doc linked.`. Now `reindex` prints `[ERR] Node 'added' declares docs:
  ../NOTES.md, which resolves outside docs/ (docs_dir); refused: move the document under docs/
  and declare it there.` (exit 0, as for the graph's other errors). `doctor` prints the same
  sentence as an `ERROR` row of a new `docs_inside_docs_dir` check and exits 1. `lint` reports
  it as an `error` finding `docs-inside-docs-dir`, so `lint --strict` exits 1, on a project
  without `rules.yml` too. `doctor` says `no doc linked` only of a node that declares none.
  `declared_docs` counts the documents plus the refused entries. An absolute path or
  `docs/../x.md` outside the docs directory is refused the same way, and a `./README.md` entry
  now names and links `docs/README.md`. Every doctor summary counts one more check.
- **`init` no longer raises on a `package.json` it cannot decode (`beadloom-ixbd`).** Reading the
  project's name from a non-UTF-8 or unreadable `package.json` raised `UnicodeDecodeError` or
  `OSError` out of `init`. Such a file is now skipped, and the next manifest is read.
- **`beadloom ci` writes its whole report to a pipe that will not wait (`beadloom-jwfc`, BDL-UX
  #226).** An agent's shell sets the write end of the pipe it reads non-blocking, and `ci` wrote
  its report in one call. Measured at `12c35cf3` with the reader starting 2 s late: `ci` exited 1
  with `BlockingIOError` after 83518 of 229492 bytes, and the pre-push hook under `/bin/dash`
  passed on 65575 bytes with no verdict line. The report is now written through
  `console_streams.write_whole`, which sets the descriptor blocking for the write and retries an
  `EAGAIN`: the reader received all 230075 bytes, identical to the copy the same run wrote to a
  file. The wait for room is `poll`, which takes a descriptor of any number: the first version
  waited with `select`, which raised `ValueError` on descriptor 4066 on Linux (`beadloom-tlgk`).
- **A report derived after the Gate's steps that raises no longer takes the verdict with it
  (`beadloom-4m0w`, `beadloom-ba9w.17`).** The room census, the coverage report and the ownership
  report ran outside the step boundary, so an exception in one ended `ci` and the MCP
  `complete_bead` tool in a traceback over steps that had all run. Each is derived through
  `gate_boundary.derive_bounded` now. One that raises is absent, the sentence
  `the <report> raised <class>: <message>` stands under its heading, and the steps' verdict and
  exit code stand.

- **Every verdict names the beadloom that measured it, and the hooks run the project's own
  (`beadloom-ub74`, BDL-UX #374, the owner's ruling of 2026-10-21).** A released copy installed
  ahead of `.venv/bin` on the `PATH` had measured this branch with the old code for an hour.
  `ci`, `lint`, `sync-check`, `doctor`, `scope-check`, `landing-check`, `docs quality`,
  `config-check` and `waves` end their verdict with `measured by beadloom <version> from
  <import path>`: the Gate's line reads `PASS — measured by beadloom <version> from <path> —
  gate clean`, which the hooks of earlier releases still match. `sync-check` and `doctor` gain
  a closing line for it (`Sync check: N row(s): a ok, b stale, …`, `Doctor: <summary>`). The
  JSON outputs carry the top-level key `instrument`, `{version, path, mismatch}`. A run
  measured by a beadloom other than the one in the project's `.venv` prints one `Instrument
  mismatch: …` line on stderr before its verdict, and no exit code changes. Whether the Gate
  should block on it is a later decision. Both hooks run `.venv/bin/beadloom` (or
  `.venv/Scripts/beadloom.exe`) beside the repository's top level when it is there, and the
  `beadloom` on the `PATH` otherwise. The pre-commit hook prints `Beadloom pre-commit checks
  run <path>`, and the pre-push hook adds `-- run by <path>` after the landing-check and the
  Gate verdicts. Measured on this clone with the release first on the `PATH`: the old hooks
  printed `No such option: --tee` and `--staged` and two `NOT CHECKED` verdicts, and the new
  ones run `.venv/bin/beadloom` and the Gate line names it. A piped `lint` with findings prints
  porcelain records and no instrument line. *Upgrade:* step 14.
- **A test mirror binds only where exactly one root holds the module file (`beadloom-5xrz`,
  BDL-UX #339).** With several test roots resolving one mirror, the deepest root won. Measured
  on the monorepo fixture: `backend/tests/unit/digest/test_sections.py` moved from
  `application-digest` (`mirror`) to no node (`unowned`), with a `[warn]` naming both module
  paths, so `ctx --json` lists it under neither node's `test_files`. The reindex's `Tests:`
  line counts it as `1 unowned`. On this repository all 480 mirrored test files resolve under
  one root, and none moved. No exit code moves.
- **`docs quality` judges a table under an `## Axes` subsection as that section's
  (`beadloom-awx4`, BDL-UX #367, the owner's ruling of 2026-10-21).** A table is placed by its
  own heading, else by the nearest heading above it whose whole title is a declared section.
  Every run prints `decision-reason tables: J judged (E placed by the declared section
  enclosing their heading), U not classified (R row(s))`, and `--json` carries
  `decision_tables`. Measured at `0ffcb435`: BDL-083's RFC read 939 rows `NOT CLASSIFIED`, now
  0 with 939 rows judged and no finding. Across the corpus 60 → 25 tables are not classified,
  and `decision-reason` findings 364 over 1319 rows → 483 over 2523. The 119 new ones are empty
  reasons in BDL-082's `axes.md` and BDL-075's Supplement A, undecided by design. The exit code
  stays 0.
- **`waves` prints one seed line per derivation block (`beadloom-ovc9`, BDL-UX #368).** The
  seed of BDL-083's RFC printed as one 2638-character line and prints as 17 lines of at most
  247, under `seed — N derivation block(s) read, M state one:`. A flat section prints
  byte-identical output. `--json` keeps `axes.seed` and `axes.unresolved` and gains
  `axes.blocks[]`.
- **A ruled-out `scope-check` finding names each axis once (`beadloom-jbbi`, BDL-UX #369).** It
  reads `` which the axes `callers`, `branches` name in 2 table(s) and rule out of scope ``
  where it repeated the names once per table, and its fix line counts the rows.
- **One list says which files are code (`beadloom-gzla`, BDL-UX #376).** The index, the
  untracked-file check and the watchers read the 20 extensions of
  `infrastructure.scan_paths.CODE_EXTENSIONS`, and the onboarding scanner all of them but
  `.swift`. `init` now scans a folder holding only `.mjs`, `.cjs`, `.kts`, `.c`, `.h`, `.cpp`,
  `.hpp`, `.m` or `.mm` files as a source folder and writes its extension under `languages:`. A
  folder holding only `.rb` files, which the index never read, is no longer one. Swift is still
  read through `Package.swift` only. `watch` and the TUI react to all 20 extensions beside
  `.yml`, `.yaml` and `.md`. A file under two overlapping scan paths records its symbols once,
  where a full reindex recorded them twice. Measured on this repository: the scanner reads 588
  → 592 files, the 4 added are `.mjs`.
- **`watch` watches the paths the index reads (`beadloom-ywff`, BDL-UX #377).** It watched the
  fixed folders `docs`, `src`, `lib` and `app`, and on a monorepo no code folder. It watches
  the graph directory, the docs directory and every scan path on disk. The first line moves
  from `Watching: .beadloom/_graph, docs` to `4 path(s) watched: .beadloom/_graph, docs,
  backend/src, frontend/src` on the monorepo fixture, and reads `3 path(s) watched:
  .beadloom/_graph, docs, src` on this repository. With nothing to watch it prints `0 path(s)
  watched: none` where it printed `No directories to watch.`, exit 0 in both. The TUI's file
  watcher watches the same paths. `docs audit` names languages by the index's mapping, so
  `.mjs`, `.cjs`, `.vue`, `.kts` and `.mm` count and `.cc` does not: this repository 2 → 3
  languages.
- **A locked index is no longer read as an empty one (`beadloom-evgb`, `beadloom-vc0c`,
  `beadloom-8rc9`, S4R Minor 6).** Every handler under `src/` that names
  `sqlite3.OperationalError`, 23 of them, reads only a missing table as nothing recorded and
  re-raises every other error, a lock included, and a test fails while one does not. The test
  counts, the suite rules, the edge marking, the doc generator and the reindex `Tests:` line
  raise over a lock, where they read an empty population. `lint` says `index cannot be read
  (database is locked)` instead of asking for a reindex; the TUI's status bar reads `stale
  pairs not read: database is locked` where it read `0 stale pair(s)`.
- **`doctor` names a check it could not run (`beadloom-mgux`, `beadloom-vvxy`, `beadloom-zw6d`,
  `beadloom-2hd2`, `beadloom-2w8u`, BDL-UX #380, #384, #387, #393).** A check that could not
  read the index reads `[not run]`, with the database error, and `doctor`'s closing line and the Gate's doctor summary name it after the
  counts, `; K check(s) not run (<names>)`, leaving it out of the clean count. `[not run]`
  fails neither `doctor` nor the Gate. Over a locked index the sync-state checks read `[not
  run]` where they read `[ok]`, and the source-coverage check reads `[not run] Source coverage
  check not run: the index could not be read (database is locked).` where it read `[ok] Source
  coverage check failed — skipping.` The separator check reads every table, keeps the warning
  of each table it read and adds one `[not run]` row per distinct error naming the tables:
  `[not run] Index separator check of table 'code_imports' not run: the index could not be read
  (<error>).` It read `[ok] Every indexed path is POSIX.` over the same index in 9.0.0, so the
  exit code does not move against the release. On this branch, between `beadloom-vc0c` and
  `beadloom-vvxy`, that error raised and `doctor` exited 1. A check whose every row is `[not
  run]` is not run; a check with a finding beside such a row ran in part, is counted among the
  checks that ran and is named in a second clause, `; J check(s) partly run (<names>)`, so a
  warning always belongs to a check that ran: over a backslash path in `file_index` and a
  `code_imports` table without its path column the closing line read
  `10 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) partly run (index_separator)`
  when this entry was written, where the branch
  read `9 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) not run (index_separator)`
  before `beadloom-2hd2`. Since `beadloom-3x0f` added the eleventh check, the line reads
  `11 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) partly run (index_separator)`,
  measured at `ee8407e8`. Beside a table it could not read, the separator check names the
  tables it read clean in one `[ok]` row, so its rows say what it read:
  `[ok] Index separator check read tables 'file_index', 'code_symbols', 'docs': every indexed path in them is POSIX.`
  Over a `code_imports` table without its path column the closing line read
  `9 check(s) clean; 1 check(s) not run (index_separator)` before `beadloom-2w8u`, for a check
  that had read three of its four tables, and
  `10 check(s) clean; 1 check(s) partly run (index_separator)` after it, when this entry was
  written. Since `beadloom-3x0f` it reads
  `11 check(s) clean; 1 check(s) partly run (index_separator)`, measured at `ee8407e8`. A check
  that read no table is still not run. The
  portal's Doctor card reads `warn`, `PASS, 2 not run` and
  `0 errors, 0 warnings; 2 check(s) not run (source_coverage, stale_sync)` over a pair table
  without its `code_path` column, where it read `ok`, `PASS` and `0 errors, 0 warnings`, and `PASS, 1 partly run` and `0 errors, 1 warnings; 1 check(s) partly
  run (index_separator)` for a check partly run; with both it reads `PASS, K not run, J partly
  run`. `dashboard.data.json` gains `doctor.not_run`, `doctor.not_run_checks`,
  `doctor.partly_run` and `doctor.partly_run_checks`. Held by
  `tests/acceptance/application/doctor/a_check_doctor_could_not_run_is_named.feature` and
  `tests/acceptance/application/site-generation/the_doctor_card_names_a_check_not_run.feature`.
- **The MCP `sync_check` tool returns the keys its reference names (`beadloom-j93v`).** A row
  carries `status`, `ref_id`, `doc_path`, `code_path`, `reason`, `baseline`, and `details` when
  it has any, through the one key selection `sync-check --json` uses. The engine's internal
  `unread` and `untracked` keys, added after 9.0.0 and never released, stay behind. An
  `incomplete` row now carries `baseline` with the default `index`, which `sync-check --json`
  already gave it and the 9.0.0 tool did not.
- **The AsyncAPI adapter is described as what it is (`beadloom-ba9w.29`, BDL-UX #160, the
  owner's ruling of 2026-10-20).** Nothing under `src/` imports it, so its five claims, in the
  federation SPEC, the graph README, its own DOC and the node's summary, now call it an unwired
  building block: `body_from:` is carried unread, and message bodies are compared only when
  they are declared inline.
- **`sync-update <ref> --check` names each pair's own verdict, in `sync-check`'s words
  (`beadloom-9r6o`, BDL-UX #394).** It chose its marker from two words, so a `missing`,
  `unverified` or `exempt` pair printed `[ok]`, and a document missing a section its peers
  carry printed no row, because `--check` passed the check no section requirements. Measured on
  HEAD 6cd53c60 over a project holding one node in each verdict, a pair whose code file is gone
  printed `[ok] gone.md <-> src/gone/gone.py`. Each row is now printed through the formatter
  `sync-check` prints it with, and that pair reads
  `[missing] gone: gone.md <-> src/gone/gone.py (the paired code file is gone)`. The output
  closes with `Sync check of <ref>: N row(s): …`, which counts the ref's rows by verdict and
  names the instrument. A row whose status has no marker prints its own token instead of
  `[ok]`, in both commands. The exit code of `--check` is unchanged, 0.
- **The portal's published-docs badge names the document's own verdict (`beadloom-ky4s`,
  BDL-UX #390, the owner's ruling of 2026-10-24).** A document whose pair was `missing`,
  `unverified`, `exempt` or changed after the index was badged
  `📘 reference — overview/guide, not tied to a code symbol`, and a document lacking a section
  its peers carry was badged `✅ fresh`, because the badge read the check without the section
  requirements `sync-check` passes; which row named the badge also depended on the order of
  the rows. Measured on HEAD
  f990f5f3 over a project holding one node in each verdict, the document whose code file is
  gone read `📘 reference`. The badge now reads the check with the same section requirements
  and names the worst of a document's rows, in the order `missing` > `stale` > `incomplete` >
  `unchecked` > `unverified` > `doc_changed` > `exempt` > `ok`, where `unchecked`, the row of a
  document `sync-check` did not check, is the addition of the #409 entry below. That document
  reads `❌ missing — code_missing` until the `beadloom reindex` its remedy names, and after it
  `⚠️ not checked`, as the #409 entry states. A document edited after the index reads
  `📝 doc changed` with the sentence its `sync-check` row prints, which names
  `beadloom reindex`, and the badges add `❔ not verified`, `⏸️ exempt` and `⚠️ incomplete`.
  Only a document tied to no code — one no row of the check names, that no node declares or
  whose node declares no source — is badged `reference`. Two stale reasons on one document are
  both named, sorted.
  Held by
  `tests/acceptance/application/site-generation/the_badge_names_the_documents_own_verdict.feature`.
- **Every mode of `sync-update` names each pair's own verdict, in `sync-check`'s words
  (`beadloom-pnpr`, BDL-UX #395).** The modes that attest judged a ref by `stale` alone.
  Measured on f990f5f3 over a project holding one node in each verdict: the interactive run
  printed `All docs for <ref> are up to date.` over the missing, unverified, exempt, incomplete
  and doc_changed nodes; `--all --yes` never reached the node whose only bad pair was missing
  and closed `Re-checked after attesting: no pair is still stale.` with it left; and `--yes`
  over the unverified, exempt and incomplete nodes said only that no pair was stale. Every mode
  now reads the ref through the run `sync-check` takes, section requirements included, prints
  its rows through `sync-check`'s formatter, names each row an attestation cannot bring current
  under `Named and left:` with what clears it, and closes with
  `Sync update of <ref>: N pair(s) attested, M row(s) named and left, K attestable pair(s) left unclaimed; after the run: …`,
  which counts every row after the run as `sync-check` counts it. The sentence
  `All docs for <ref> are up to date.` is printed only when every row reads ok. A reference doc's row reads the same in
  `sync-check` and every `sync-update` mode, `sync-check`'s wording kept: `--check` printed
  `[surface drift] <doc> watches …` for it.
- **The MCP `mark_synced` tool names what it left, and closes with `sync-update`'s line
  (`beadloom-9xb1`, BDL-UX #403).** It returned `{ref_id, pairs_synced}` and named nothing.
  It reads the ref through the reader `sync-update` reads with, section requirements included,
  and returns `attested`, `named` (each row left, in `sync_check`'s keys, with `remedy`, the
  sentence `sync-update` names it with), `unclaimed` (a sibling's `unverified` pair, with
  `carried_surface`), `counts` (the ref's rows after the call by verdict, zero included) and
  `summary`, which is `sync-update <ref> --yes`'s closing line without its instrument clause.
  The reader, the claim and the words live in the application layer's `ref-attestation`, which
  `sync-update` imports too, so the two surfaces cannot drift apart.
- **`beadloom waves` names a document `sync-check` reads incomplete, and every call of the run
  passes the section requirements or is named (`beadloom-xr2i`, BDL-UX #396).** The plan read
  its doc baseline through `check_sync` with no section requirements and counted only stale
  rows. Measured on `1d83de6d` over a project whose rows were ok, exempt and one document
  lacking a section its peers carry: `sync-check` printed
  `[warn] thin: thin.md (missing sections: Features)` and the plan printed
  `doc-baseline: passed — no doc pair is stale before the wave starts` and nothing more. The plan
  now reads the baseline through `read_pairs`, the reader `sync-update` reads through, and the
  check names every verdict but `ok` and `stale` with its count in `sync-check`'s order. The
  same project prints
  `doc-baseline: passed — no doc pair is stale before the wave starts; sync-check's run also reads rows in other verdicts: 1 exempt, 1 incomplete — …`.
  The check still fails only on a stale pair, so no exit code moves. The MCP `sync_check` handler reads
  through `read_pairs` too, and the dispatcher refuses a call without a project root, the one
  case where the handler read no requirements. `RUNS_WITHOUT_SECTION_REQUIREMENTS` in
  `application/doc_shape.py` names the one call that passes none, `sync-check --since`, with
  its reason, and a self-check scans the package and fails on a call of `check_sync`,
  `run_sync_check`, `check_sync_since` or `read_pairs` that passes nothing and is named nowhere.
- **A closing line that counts one ref's rows names the untracked check's reach as the
  project's (`beadloom-3z7d`, BDL-UX #410).** The untracked-file check reads every source of the
  project in one run, and `sync-update <ref> --check`, every attesting mode of
  `sync-update <ref>` and the MCP `mark_synced` tool's `summary` stated that reach unlabelled
  beside the ref's count. Measured on `3df2f610` over a project holding one node in each
  verdict, `sync-update gone --check` closed with
  `Sync check of gone: 1 row(s): …; untracked check read: 6 file(s) under 7 source(s), …`, so the
  project's reach read as the ref's. The same line now reads
  `Sync check of gone: 1 row(s): …; untracked check read across the project: 6 file(s) under 7 source(s), …`.
  `sync-check`'s whole-project closing line and `sync-update --all --yes`'s keep
  `untracked check read: …`, and no exit code moves. `sync-check --ref` and `--staged` follow
  in the #412 entry. Held by
  `tests/acceptance/doc-sync/sync-check/a_per_ref_closing_line_names_the_reach_as_the_projects.feature`.
- **The portal badges a document `sync-check` did not check in `sync-check`'s words
  (`beadloom-ndzb`, BDL-UX #409, under the owner's #390 ruling).** A document whose node declares
  a source with no indexed code under it was badged
  `📘 reference — overview/guide, not tied to a code symbol`, because the badge read the check's
  pair rows and never the not-checked rows `sync-check` prints from
  `find_unchecked_doc_nodes`. Measured on `843826b6` over a project holding one node in each
  verdict, after the `beadloom reindex` the missing pair's remedy names: `sync-check` printed
  `[warn] gone: gone.md (not checked: no indexed code under 'src/gone/')`, and the badge of
  `gone.md` read `📘 reference`. The badge now reads the same function, and the same document
  reads `⚠️ not checked — no indexed code under 'src/gone/'`, the sentence `sync-check`'s row
  prints, from one function both surfaces call. It carries no coverage phrase at all, not even
  the #413 entry's `coverage — no indexed files`, since its head already says that no code is
  indexed for the node. The order a badge names a document's worst row by places
  `unchecked` after `incomplete`, the other row `sync-check` marks `[warn]`. A document whose
  node declares no source is tied to no code and stays a `reference`. No exit code moves. Held
  by
  `tests/acceptance/application/site-generation/a_document_sync_check_did_not_check_is_badged_not_checked.feature`.
- **The portal badge's coverage figure counts the files the index holds for the node, and
  names them (`beadloom-ect0`, BDL-UX #413).** The figure counted the `*.py` files directly in
  the node's source directory on the disk and read 100% when it found none. Measured on
  `2ea2b7cb` over a project of four nodes after a reindex: a node whose two Python files sit in
  `src/nested/pkg/` and a node of one `.vue` and one `.ts` file both read
  ``coverage 100% (`<ref>`)``, a figure over no file. The figure is now taken over the files
  the index holds for the node — the code files its `source:` owns, in every language
  `reindex` reads and at any depth, unless an annotation decides one for another node, and the
  files an annotation names it in — less the tests and the boilerplate its document is not
  paired with, and the badge names that population: the same two nodes read
  ``coverage 100% — 2 of 2 indexed files documented (`<ref>`)``. A node the index holds no
  file for has no figure, and the badge reads ``coverage — no indexed files (`<ref>`)``, never
  100%. A `not checked` badge (the #409 entry) and a `reference` badge carry no coverage phrase
  at all. Measured over this repository's own index, on the 145 nodes whose badge prints the
  figure: 136 read the same percentage, among them 20 of the 23 whose code files all sit
  directly in a source directory. Six containers rose to 100%, because a file another node
  owns no longer counts against them. `doctor`, `watcher` and `search` fell from 100% to 50%,
  because the one file each declares as its source is not paired with its document. No portal
  data file carries the figure, and no exit code moves. Held by
  `tests/acceptance/application/site-generation/the_badge_coverage_counts_the_indexed_files.feature`.
- **A `sync-check` line narrowed by `--ref` or `--staged` names the rows it counted
  (`beadloom-vb4b`, BDL-UX #412).** The two flags narrow the rows the closing line counts and
  not the reach the untracked-file check read, and the line kept the lead `Sync check:` and the
  unlabelled reach. Measured on `95552230` over a project holding one node in each verdict,
  `sync-check --ref gone` closed with
  `Sync check: 1 row(s): …; untracked check read: 6 file(s) under 7 source(s), …`, one ref's
  row and the project's reach in one sentence. The same run now closes with
  `Sync check of gone: 1 row(s): …; untracked check read across the project: 6 file(s) under 7 source(s), …`,
  the lead `sync-update <ref> --check` prints and the words of the #410 entry, from the same
  function. A `--staged` run that narrowed is led `Sync check of the staged pairs`, and both
  flags together `Sync check of the staged pairs of <ref>`. A `--staged` run git cannot answer
  narrows nothing and keeps the project's words. The whole-project line is unchanged, byte for
  byte, and no exit code moves. Held by
  `tests/acceptance/doc-sync/sync-check/a_narrowed_sync_check_line_names_the_rows_it_counted.feature`.
- **`sync-check --report` counts every verdict and says 'up to date' only when it is
  (`beadloom-qi3l`, BDL-UX #419).** The report's status table counted `ok` and `stale`, and
  `doc_changed` when there was one, and closed `All documentation is up to date.` whenever no
  row was stale. Measured on `4c78afcc` over a project holding one node in each verdict: the
  whole project's eight rows printed a table of OK 2, Stale 1 and `Document changed after the
  index` 1, so the missing, unverified, exempt and incomplete rows were invisible, and
  `--report --ref gone`, one missing pair, printed OK 0 and Stale 0, closed
  `All documentation is up to date.` and exited 2. The table now counts every verdict the run can
  give, worst first and zero included, under the tokens the closing line counts:
  `missing` 1, `stale` 1, `incomplete` 1, `unchecked` 0, `unverified` 1, `doc_changed` 1,
  `exempt` 1, `ok` 2 over the same project, and `stale` and `ok` alone under `--since`. Every
  `missing`, `incomplete`, `unchecked`, `unverified` and `doc_changed` row is named under a
  heading of its verdict, in the line the human output prints for it. The whole project's
  sentence is printed only over at least one row, every one `ok` or `exempt`, with no
  `unchecked` node, and since BDL-UX #450 (above) it is said of the `ok` rows and names the
  `exempt` ones as not judged; a narrowed report's sentence names its rows (BDL-UX #442,
  below). The heading names a narrowed report's rows in the words of the closing line's lead:
  `## Beadloom Doc Sync Report of gone`, `... of the staged pairs`,
  `... of the staged pairs of <ref>`. The whole project's heading and its `### Stale Pairs`
  section are unchanged. A consumer that matched the table's old labels (`| OK |`, `| Stale |`,
  `| Document changed after the index (...) |`) reads the tokens now. No exit code moves. Held by
  `tests/acceptance/doc-sync/sync-check/the_sync_check_report_names_every_verdict_and_its_population.feature`.
- **`sync-check --report` carries the reference documents the plain run prints
  (`beadloom-rrx9`, BDL-UX #425).** The report read the pair rows and not the reference rows.
  Measured on `35ad654d` over a project with one `ok` pair and two reference documents, one of
  whose watched surface had moved: the plain run printed
  `[warn] docs/overview.md (surface drift: watches=graph; …)` and `--json` counted
  `surface_drift: 1`, while the report closed `All documentation is up to date.` with no
  reference row anywhere in it. The report now counts the project's reference documents in a
  second table under the pair table, `surface_drift` 1 and `ok` 1 over the same project, names
  each drifted one under `` ### `surface_drift` rows `` in the line the human output prints, and
  the whole project's report says 'up to date' only when every reference row is `ok` as well
  (a narrowed report's sentence is judged over its own pair rows, BDL-UX #442, and the
  reference documents of those rows, BDL-UX #445). A project with
  no reference document gets the #419 report byte for byte. The human output and `--json` are unchanged, and
  no exit code moves. Held by
  `tests/acceptance/doc-sync/sync-check/the_sync_check_report_carries_the_reference_documents.feature`.
- **The GitHub action records sync-check's exit code and does what its inputs say
  (`beadloom-7sdl`, BDL-UX #426).** The `sync-check` step of `ci-templates/action.yml` ran
  `beadloom sync-check --porcelain` and then `echo "exit_code=$?"` under `shell: bash`, which
  GitHub runs as `bash --noprofile --norc -eo pipefail`. Measured on the step's own text with a
  fake `beadloom` on the `PATH`: at exit 1 and exit 2 the step ended with that code before the
  echo and recorded nothing. So a stale or missing pair failed the check whatever
  `fail-on-stale` said, the report comment was skipped and the `fail-on-stale` step never ran.
  The step now runs `sync-check --report` once, catches its code, writes `report=<path>` and
  `exit_code=<n>` to `$GITHUB_OUTPUT` and ends 0 at exit 0, 1 and 2. The report is also printed
  in the step's log. The comment step posts the report on every run that reached the check,
  whatever it found, and is skipped on cancellation. `fail-on-stale: true` fails the check at
  exit 2, a stale or missing pair. A run that could not judge (exit 1, or any code but 0 and 2)
  fails the check whatever `fail-on-stale` says, with an `::error::` line. The report is
  written under `$RUNNER_TEMP`, no longer `/tmp`. Held by
  `tests/self_check/config/test_the_shipped_action_does_what_its_inputs_say.py`, which walks the
  action's steps with their `if:` expressions evaluated. It is not measured on a GitHub runner:
  this repository's own workflows do not use the action.
- **A narrowed `sync-check` that matched no pair names the rows it counted
  (`beadloom-tnyn`, BDL-UX #420).** The run printed `No sync pairs found` whenever it had no pair,
  no reference document and no unchecked node to print, so the flag's population went unnamed
  only over a project that declares no reference document. Measured on `73564924` over a git
  copy of a project holding one node in each verdict: `sync-check --ref NOPE`,
  `--ref NOPE --staged`, `--ref gone --staged` and a `--staged` run with nothing staged each
  printed `No sync pairs found; measured by …`, while `--json` said `"scope": "ref:NOPE"`. Over
  a project with two reference documents the same flags printed the reference rows and
  `Sync check of NOPE: 0 row(s): …`. Each run now counts its zero rows under the #412 lead,
  `Sync check of NOPE: 0 row(s): 0 ok, …; untracked check read across the project: 6 file(s) under 7 source(s), …`,
  `Sync check of the staged pairs of NOPE`, `… of gone` and `Sync check of the staged pairs`,
  after the `[warn] declared surface not recorded …` line the run prints over pairs. Whatever
  the project declares, the empty run prints that one line shape. `sync-update NOPE --check`
  printed `No sync pairs found for NOPE.` and now prints the closing line `sync-check --ref NOPE`
  prints, from the same `CheckPopulation`. The whole-project sentence over a project with no
  pair, `No sync pairs found; measured by …`, is unchanged, and so is a `--staged` run git
  cannot answer. The `--json` output, the `--report` output and the exit codes are unchanged.
  `sync-update NOPE` and `sync-update NOPE --yes` keep their own sentence, which names the ref.
  Held by
  `tests/acceptance/doc-sync/sync-check/a_narrowed_sync_check_that_matched_no_pair_names_its_rows.feature`.
- **A narrowed `sync-check --report` says up to date of the rows it counts
  (`beadloom-i72n`, BDL-UX #442).** The report's heading named a narrowed population and its
  closing sentence did not. Measured on `cd214c6d` over a git copy of a project holding one node
  in each verdict: `sync-check --report --ref steady` was headed
  `## Beadloom Doc Sync Report of steady`, counted `ok` 1 and closed
  `All documentation is up to date.` with exit code 0, while `sync-check` over the whole
  project exited 2 over a missing and a stale pair. `--staged` and `--ref steady --staged` over
  the staged steady pair closed the same way. Over a project whose reference document drifted,
  `--report --ref steady` withheld the sentence although steady's one row was ok. The sentence
  now names its rows in the words of the heading, `All documentation of steady is up to date.`,
  `All documentation of the staged pairs is up to date.` and
  `All documentation of the staged pairs of steady is up to date.`, and a narrowed sentence is
  judged over the narrowed pair rows alone: the reference documents the report counts are the
  project's, under the line that says so, and so are the `unchecked` nodes under `--staged`
  (BDL-UX #445, below, makes a reference document of those rows theirs).
  The whole project's sentence and its condition are unchanged. One more line moved in every
  report with a stale pair: the re-attest instruction under `### Stale Pairs` was followed by
  two blank lines and is followed by one. The human output, `--porcelain`, `--json` and the exit
  codes are unchanged. Held by
  `tests/acceptance/doc-sync/sync-check/a_narrowed_sync_check_report_says_up_to_date_of_the_rows_it_counts.feature`.
- **A narrowed `sync-check --report` counts the reference documents of its own rows
  (`beadloom-f4ij`, BDL-UX #445).** A node's own declared document that carries a `watches`
  line is a reference document too, and the narrowed sentence was judged over the pair rows
  alone. Measured on `73b85df4` over a git copy of a project with one `ok` pair and two
  reference documents, whose `docs/steady.md`, the document of node `steady`, was given
  `<!-- beadloom:watches=graph -->`, baselined and then drifted by a node added to the graph:
  `sync-check --report --ref steady` named `[warn] docs/steady.md (surface drift: …)` under
  `` ### `surface_drift` rows `` and closed `All documentation of steady is up to date.` with
  exit code 0, and with that document staged `--staged` and `--ref steady --staged` closed with
  the same sentence of the staged pairs. A reference document that is the document of one of
  the narrowed pair rows now belongs to them: the report names it under the project's
  reference table with its verdict,
  ``1 of the 3 is a document of steady: `docs/steady.md` (surface_drift).``, and its drift
  withholds the narrowed sentence, as the project's reference rows withhold the project's.
  `check_reference_drift` names the declaring node on each reference row (`declared_by`,
  `pair_doc_path`), and `CheckPopulation.references_of` is the one rule. A reference document
  no node declares still decides the whole project's sentence only. The whole project's
  report, the human output, `--porcelain`, the `--json` reference rows and the exit codes are
  unchanged. Held by
  `tests/acceptance/doc-sync/sync-check/a_narrowed_sync_check_report_counts_the_reference_documents_of_its_own_rows.feature`.
- **`sync-update <ref>` prints the reference documents of the ref's own rows and judges its
  sentences by them (`beadloom-m0eg`, BDL-UX #447).** #445's rule reached `sync-check --report`
  and not `sync-update`. Measured on `2f99ca11` over the same git copy with `docs/steady.md`
  drifted: `sync-check --ref steady` printed `[warn] docs/steady.md (surface drift: …)`, while
  `sync-update steady` with its standard input closed printed the `[ok]` pair row and
  `All docs for steady are up to date.`, exit code 0, and no row for that document;
  `--check`, `--yes`, `--pair` and `--all-pairs` printed no row for it either; and with
  steady's code given a new symbol, `sync-update steady --yes` attested the stale pair and
  closed its re-check `Re-checked after attesting: every row of steady reads ok.`. Every
  single-ref mode now prints, after the pair rows, the rows `CheckPopulation.references_of`
  picks for the ref, in the line `sync-check --ref` prints for them, and both sentences need
  each of them `ok` beside every pair row (#395's ok-only rule kept). When a sentence is
  withheld, the drifted row names the command that clears it,
  `beadloom sync-update docs/steady.md`. A reference document the ref does not declare is
  printed by none of these runs and withholds nothing. `sync-update --all --yes`,
  `sync-update <document>`, every `sync-check` form and the exit codes are unchanged. Held by
  `tests/acceptance/doc-sync/sync-check/sync_update_over_a_ref_prints_and_judges_the_reference_documents_of_its_own_rows.feature`.

### Known limitations

- **On a repository `bd init` set up, the hooks `install-hooks` writes do not run (BDL-UX #357,
  `beadloom-ba9w.23`).** bd 1.0.4 sets `core.hooksPath=.beads/hooks`, and `install-hooks` writes
  `.git/hooks`. Measured on a copy of the monorepo fixture: the push went through with the hook
  installed until `core.hooksPath` pointed at `.git/hooks`. S3 places the fix.
- **Below the git root, `install-hooks`, `diff --since`, `review-brief` and `export` are not yet
  refused** (BDL-UX #325, S3's re-measurement).
- **The landing check reads the export at the pushed tip only**, not at each pushed commit. A
  neighbour's hold that lands between a release and its export reads `clean`, by design. In a
  fresh clone that imported a trunk export taken before the holder's close landed, the holder
  reads `in_progress`, so `waves` does not report it there.
- **Windows was not measured.** The POSIX index is held by two tests under a simulated separator,
  which covers relative paths only: absolute paths, drive letters and `os.sep` are not
  simulated. The Windows CI leg stays withdrawn (the owner's decision of BDL-074).
- **A carried file shared with a neighbour bead is copied whole.** The room names the limit and
  does not split one file's lines between beads. When the carried files span several Python
  projects, the room builds one environment, for the project holding most of them.
- **`config-check` does not validate `rooms.pipelines`.** An unusable value is named only by the
  census, in `rooms` and in the `unresolved` list of `ci --format json`. The coverage statement's
  unread pipeline files are not in the `not_run` payload of `ci --format json` or the MCP
  `complete_bead` tool, and the MCP tool's `room` carries no `not_derived` reason.
- **`.cursor/rules/*.mdc` files are not reported as orphans when `cursor` leaves `tools:`**
  (`beadloom-ba9w.26`). The `.claude/` core and commands are still written for a project
  composed for Cursor alone, and the guard hooks stay Claude-only.
- **`config-check`'s closing line offers `setup-rules --refresh` under a layer-gap error**, which
  only `config-check --fix` or `setup-agentic-flow` repairs.
- **`review-brief` still names no scope for a review bead that declares none (BDL-UX #344, half
  open).** The base half is closed above. The brief does not yet fall back to the work item's
  declared axes and documents, and prints `DECLARED SCOPE: none declared` (S3 places it).
- **The derived base reads the nearest branch.** A branch cut from the working branch at an older
  commit reads as a parent as well. `--base REF` names the base when that is wrong.
- **The pull-request branch resolution is measured on the fixture only.** No real GitHub Actions
  or GitLab run has measured BDL-UX #300's fix yet. The first pull request after this lands is
  that measurement.
- **An alias that hides `@x` reads as an ordinary import.** Only an import whose specifier has
  an `@x` path segment is located for the edge fact, so a tsconfig `paths` entry
  (`"@song-x-artist"` → `entities/song/@x/artist`, or the prefix `"@song-api/*"` →
  `entities/song/@x/*`) or an `imports.aliases` entry that maps a name without `@x` onto an
  `@x` folder leaves the edge a plain same-layer crossing: one `fsd-layers` error that Steiger
  does not report, measured on all three forms. It errs towards a finding you can see. Write the
  import with its `@x` segment. Reading it would need the resolver to hand the resolved file
  over to the fact.
- **A YAML-declared `@x` pair stays a crossing.** An edge the graph YAML declares keeps its own
  row and records no `@x` fact, so declaring an `@x` pair by hand turns it into a `fsd-layers`
  error (coordinator's ruling on `beadloom-r4ck`: an authored edge is an authored claim, the fact
  describes derived imports). Let the reindex derive the edge from the imports instead.
- **A project initialised by 9.0.0 keeps the FSD rules 9.0.0 wrote.** `init` writes
  `rules.yml` only where none exists, so such a project keeps `fsd-cohesion-pages`, a
  `fsd-public-api` without `fsd-shared` and `fsd-app`, and a `fsd-slice-shape` without
  `discouraged:` (whose default then applies) until its owner edits the file, and its graph
  keeps a slice group as one node until `init` writes the graph again.

## [9.0.0] - 2026-10-10

**This release makes the portal a service, draws every layer rule, and serves a Feature-Sliced
frontend: `init` reads one, the import resolver reads its JavaScript and TypeScript, and the
viewer is cut into slices itself.** The version is major because a project nobody edited can get
a different exit code, in five ways listed under *Breaking*: a node declared `kind: site` is
judged as a service, imports 8.0.0 did not resolve now resolve, role files composed by 8.0.0
drift, `init` reads a Feature-Sliced tree with a different preset, and configuration 8.0.0
accepted by ignoring it is now read or refused.

Every line is classified against the public API declared in
[`docs/guides/public-api.md`](docs/guides/public-api.md). Each exit code below was measured on
2026-10-10 on Darwin arm64 under CPython 3.12, with 8.0.0 installed from PyPI and 9.0.0 built
from this release's tree, the two run on identical files. Removed or renamed by this release:
42 files of the portal scaffold's theme (internal paths, under *Changed*), one generated page
and one JSON key (both under *Breaking*). No command is added, removed or renamed, and one option
gains a value (`init --preset fsd`). The MCP tools and their schemas are unchanged, and so are
the runtime dependencies. `.beadloom/config.yml` only gains keys, and the portal data file stays
schema 2 and only gains keys. BDL-080 landed in #96 (slice 1) and #98 (slices 2 to 4), and
BDL-081 in the pull request this release is cut from. Each line names its bead.

### Breaking

- **A node declared `kind: site` is read as a `service` (`beadloom-je0i`).** The graph loader
  reads `site` as an alias of `service`, so every output that carries a node's kind says
  `service`: `ctx --json` (`focus.kind`, `graph.nodes[].kind`), the MCP `get_context` tool,
  `export` (`nodes[].kind`), the portal data file (`nodes[].kind`) and
  `docs polish --format json`. `status --json` no longer carries the key `by_kind.site`, and the
  node is counted under `by_kind.service`: on this repository at `v8.0.0`, `by_kind` holds
  `service: 4, site: 1` under 8.0.0 and `service: 5` under 9.0.0. `landscape.data.json`, which
  carries no promise, moves the node from the group `other` to the services group. The node's
  page moves from `other/<ref>.md` to `services/<ref>.md`: this repository's
  `other/vitepress-site.md` became `services/vitepress-site.md`. A rule whose matcher names
  `kind: service` now selects the node. Measured on a project with a `kind: site` node and a
  `require` rule over `kind: service`: 8.0.0 reports that the rule matches none of the nodes, a
  warning, and `lint --strict` exits 0; 9.0.0 reports the node as a `require` error and exits 1,
  and `ci` moves from 0 to 1 with it. *Upgrade:* steps 1, 2, 6 and 7.
- **Imports 8.0.0 did not resolve now resolve, so `lint --strict` can exit 1 on an unedited
  JavaScript or TypeScript project (`beadloom-cwzc`).** Three readings are new: the ES module
  imports of a `.mjs` or `.cjs` file, which 8.0.0 indexed as an import target only; a specifier
  read through the `compilerOptions.paths` and `baseUrl` of a tsconfig or jsconfig; and React
  Native's platform files, where `./Button` names `Button.ios.tsx`, `Button.android.tsx`,
  `Button.native.tsx` or `Button.web.tsx`. Each resolved import derives a `depends_on` edge, and
  every rule that judges such edges sees it. Measured on a two-module project whose `deny` rule
  says `ui` must not depend on `store`, one case per reading: with a `.mjs` file in `ui`
  importing `store`, 8.0.0 derives 2 edges and exits 0, and 9.0.0 derives 3 and exits 1 with
  `ui-not-store` at `src/ui/a.mjs:1`; with the import read through tsconfig `paths`, 0 → 1; with
  `../store/Button` where only `Button.ios.tsx` exists, 0 → 1. An alias of the new
  `imports.aliases` key resolves only once the block is written, so it moves nothing by itself.
  The counts that move with these readings are under *Changed*. *Upgrade:* steps 1 and 2.
- **Role files composed by 8.0.0 drift against 9.0.0's role templates, so `config-check` and the
  Gate exit 1 until `setup-agentic-flow` runs (`beadloom-5wh2`).** The coordinator declares the
  cohesion duty and the dev, explore and review roles carry it, and the `fsd` overlay is
  rewritten (under *Changed*). `config-check` compares each composed file with what the
  installed version composes. Measured on this repository at `v8.0.0`, unedited: `config-check`
  and `ci` exit 0 under 8.0.0 and 1 under 9.0.0. The Gate's step reads `config-check FAIL: 4
  drifted artifact(s)` and names `.claude/agents/dev.md`, `explore.md`, `review.md` and
  `.claude/commands/coordinator.md`, each with "composed body is stale". This is the first
  release since the public API was declared whose role templates changed. *Upgrade:* step 3.
- **`init` reads a Feature-Sliced frontend with the new `fsd` preset, where 8.0.0 read it as a
  monolith (`beadloom-5t8d`, `beadloom-af99.14`).** The same tree gets a different graph: each
  slice a `component` tagged `fsd-<layer>`, nine rules in `rules.yml`, an `imports.aliases`
  block when the bundler's configuration declares aliases, and a `lint:fsd` script in
  `package.json`. When the code fails the rules `init` wrote, `init` says so and exits 1.
  Measured on the two Feature-Sliced adopter fixtures: on `vue-fsd`, 8.0.0 chooses `monolith`
  and exits 0, and 9.0.0 chooses `fsd` and exits 1 with `fsd-layers: features-apply-coupon;
  fsd-public-api: src/widgets/product-grid/ui/ProductGrid.vue:3`; on `rn-fsd` both exit 0. On
  each, 9.0.0 writes 21 document skeletons fewer than 8.0.0 (`docs/domains/*/README.md`,
  `docs/services/shared*.md` and `docs/domains/shared/features/shared-api/SPEC.md`), because a
  layer or a slice is no longer written as a domain or a service. The old reading was wrong: it
  judged a Feature-Sliced tree by no Feature-Sliced rule. A tree whose folders share the layer
  names but hold no frontend is still read as 8.0.0 read it (under *Fixed*). *Upgrade:* step 4.
- **Configuration 8.0.0 accepted by ignoring it is now read or refused (`beadloom-cwzc`,
  `beadloom-kgh6`, `beadloom-af99.2`, `beadloom-5wh2`).** Four places, each measured on the same
  files under both versions:
  - **An `imports:` block.** 8.0.0 read none. 9.0.0 reads `imports.aliases` and refuses an
    unknown key, a pattern, a path as an alias and an alias that names nothing: `config-check`
    and the Gate move from 0 to 1 on `imports: {foo: 1}` ("`foo:` is not a key of `imports:`")
    and on an alias whose folder does not exist ("`nowhere` names nothing in the project").
  - **`scope:` on a `layers` rule.** 8.0.0 judged the whole graph. 9.0.0 judges only the edges
    inside the named node's `part_of` subtree, and a scope that names no node makes the rule
    inert with a warning. With a crossing outside the scope, or a scope naming no node,
    `lint --strict` moves from 1 to 0.
  - **`title:` on a `layers` rule.** An empty or non-string title is refused at load:
    `lint --strict` moves from 0 to 2 with "'title' must be a non-empty string".
  - **`tag_prefix:` beside `kind` in a node matcher.** 8.0.0 ignored the prefix and matched by
    the kind alone. 9.0.0 matches both, so a prefix no tag begins with makes the rule inert. On
    `{kind: component, tag_prefix: zzz}` under a `require` rule, `lint --strict` moves from 1,
    with two `require` errors, to 0, with a warning that the rule matches nothing.

  8.0.0 listed the same class, an unread `site:` or `activity:` block refused, under *Breaking*.
  *Upgrade:* steps 2 and 5.

### Upgrading — what to check

1. **Reindex.** `.mjs` and `.cjs` files are now read, so the parser fingerprint changes and the
   first reindex is a full one. It also stores a layer rule's `scope` and `title` in the rules
   index: until the index is rebuilt, the portal shows the rule's wider verdict and its name.
   The reindex prints an `[info]` line for each node read through the `kind: site` alias.
2. **Run `beadloom lint --strict` once on the new version and read what it reports**, before the
   Gate runs it for you. On a node declared `kind: site`, read what the service rules now report
   on it, and give it the tags a service of the project carries or move it to `kind: service`
   outright. On JavaScript and TypeScript code, read the crossings the new import readings find:
   fix the import, or declare a crossing you keep on the rule that caught it, with an `exempt:`
   entry carrying a `reason` and an `until` on `forbid_import` and `layers`, or `unless_edge` on
   `deny`. Read the verdict of each `layers` rule that carries `scope:` or `title:`, and of each
   matcher that sets `tag_prefix` beside `kind`.
3. **If the project composes its role files with `beadloom setup-agentic-flow`, run it again**
   and commit the files it rewrites. Until it runs, `config-check` and the Gate exit 1 on each
   composed file that drifted.
4. **If you run `init` on a Feature-Sliced frontend**, expect the `fsd` preset. Read the nine
   rules it writes and, when it exits 1, the crossings it names: they are the code's, not the
   scaffold's. `init --preset` chooses another preset by name.
5. **If `.beadloom/config.yml` holds an `imports:` block**, run `beadloom config-check`. A key
   the block does not read, or an alias that names nothing, now blocks `config-check` and the
   Gate.
6. **If you publish a portal, run `docs site` with 9.0.0 over it.** The run retires the scaffold
   files 8.0.0 wrote and 9.0.0 no longer ships, the folders they leave empty, and the page of a
   `kind: site` node under `other/`, and its summary line counts each. Measured on this
   repository's portal written by 8.0.0: `67 written, 142 updated, 0 unchanged, 42 retired, 9
   empty folders retired, 1 moved pages retired`; every scaffold file 8.0.0 wrote is updated,
   because its marker names the version that wrote it. A link of your own to `other/<ref>.md`
   now needs `services/<ref>.md`.
7. **If you read a node's kind**, match `service` where you matched `site`: in `ctx --json`,
   `export`, the MCP `get_context` tool and the portal data file. In `status --json`, read the
   node under `by_kind.service`, since `by_kind.site` is gone.

### Added

- **`kind: site` is accepted as an alias of `service` (`beadloom-je0i`).** The graph loader
  reads it as `service`, so the rules, the portal's pages, nav and views, `docs generate`,
  `doctor` and the impact boundary treat a portal as the service it is. `beadloom reindex`
  prints an `[info]` line for each node read through the alias. What the alias does to an exit
  code and to every output that carries a kind is under *Breaking*.
- **Every layer rule in the portal data file (`beadloom-kgh6`, `beadloom-af99.2`).**
  `architecture.data.json` gains a top-level `layer_rules` (each rule's `name`, `title`, `scope`,
  `edge_kind` and `layers`) and, per node, `layer_rule` and `layer_rule_rank`: the rule that
  places the node and its rank there. A `depends_on` edge's `violation` is the union of every
  rule's verdict. `layers`, `layer_order`, `layer` and `layer_rank` keep describing the first
  rule by name, and the six adopter fixtures' files are otherwise byte-identical.
- **`scope:` on a `layers` rule (`beadloom-kgh6`, `beadloom-af99.3`).** The rule judges only the
  edges with both ends in that node's `part_of` subtree, counts only those in its population
  line, and reads no tag outside it. A scope naming no node is a `validate_rules` warning and
  makes the rule inert. Without `scope:` the portal derives the container the rule stratifies.
  Where the first rule by name declares a scope, the original layer keys follow it. 8.0.0
  accepted `scope:` and ignored it; what reading it does to an exit code is under *Breaking*.
- **`title:` on a `layers` rule (`beadloom-af99.2`)**, the name the portal shows the rule by in
  the legend, the Layer filter, the card and the impact summary. The rule's `name` stays its
  identifier in lint, in exemptions and in the portal's URL. An empty or non-string title is
  refused at load, where 8.0.0 accepted any title and ignored it (under *Breaking*).
- **The viewer draws every layer rule (`beadloom-i3zs`, `beadloom-af99.2`, `beadloom-af99.3`).**
  The legend has one group per rule, headed by its title; the Layer filter offers each rule's
  layers by title, while its value and the URL carry `<rule>: <layer>`, and a link naming a bare
  layer still opens on it; the card names the rule that places a node; lanes are given per rule;
  a sixth layer tone, cyan, gives the six Feature-Sliced layers a colour each. A rule scoped to a
  box inside the project draws one box per layer inside it, stacked top to bottom, and that box
  opens only where its layer boxes are readable.
- **The rule-engine SPEC documents the new keys (`beadloom-we9t`):** `scope:` and `title:` on a
  `layers` rule, with their refusals and what a scope narrows, in the
  [rule reference](docs/domains/graph/features/rule-engine/SPEC.md#rulesyml-schema).
- **`tag_prefix:` on a node matcher (`beadloom-5wh2`).** A matcher selects a node carrying any
  tag that begins with the prefix, in every rule that takes a matcher (`check`, `require`,
  `deny`, `forbid`, `scenario_coverage`), so one rule covers a family of tags such as `fsd-*`.
  It combines with `kind`, `ref_id`, `tag` and `exclude`; an empty or non-string prefix is
  refused at load, a prefix no tag begins with makes the rule inert and says so, and the
  `rules` index stores it. Beside `kind`, 8.0.0 accepted the prefix and ignored it (under
  *Breaking*).
- **The Gate names Steiger among what it did not run (`beadloom-5wh2`).** A pipeline step that
  runs `steiger`, or the `lint:fsd` script, is listed under `Not run by this gate:` as the FSD
  linter with its command and job. `npm`, `pnpm` and `yarn` are read as runners in front of a
  script, the way `uv run` already was.
- **The viewer is cut into Feature-Sliced slices, and the scaffold carries Steiger
  (`beadloom-7jgr`).** The graph viewer's 43 files are ten slices under `shared`, `entities`,
  `features` and `widgets`, each entered through its `index`, with a byte-identical dump of nine
  views before and after. The scaffold's `package.json` gains `steiger` and the `lint:fsd`
  script with Steiger's `recommended` set; over the cut it reported 13 errors, 12
  `insignificant-slice` and 1 `inconsistent-naming`, which `beadloom-af99.8` settles below.
- **The portal names lint's reach and the findings bound to no node (`beadloom-5pxv`).**
  `architecture.data.json` gains a top-level `lint` with `errors`, `warnings`,
  `nodes_with_findings` and `nodeless`, a list of findings each with `rule`, `severity`, `message`,
  `file` (`""` when the finding names none) and `line` (`null` when it names none); the key is
  omitted when lint did not run. `severity` takes lint's values, `error` and `warn`. A card with
  no finding reads `none — this project: 0 errors, 69 warnings — 33 on 27 nodes, 36 on none`:
  lint's totals, then the findings on nodes with how many nodes carry them, then the findings on
  none (`beadloom-af99.15`; the findings on nodes are the totals less the node-less ones, so no
  key stores them). The same line stands under a card's own findings, the dashboard's Rule
  findings panel says it the same way, and the card of the box that holds the whole project
  lists the findings bound to no node.
- **A box's debt names the debt inside it (`beadloom-5pxv`).** A node that holds another gains
  `debt.inside` with `nodes` (its `part_of` descendants that carry debt), `score` (the sum of
  their own scores) and `by_reason` (per reason of the debt report, how many of them carry it).
  A leaf's `debt` is unchanged. On this repository's `beadloom` box the card reads `own 0` and
  `inside 38.5 on 32 nodes: dormant 13, high_fan_out 10, oversized 8, undocumented 3`, and the
  box's Inside section repeats the second line (measured on 2026-10-10 at `39b01cd9` with every
  document fresh; a stale document adds a `stale_doc` reason, so the figure moves with the tree).
- **The dashboard names what its numbers were counted over (`beadloom-5pxv`).** In
  `dashboard.data.json`, `lint` gains `nodes_with_findings` and `nodeless`, as above, and a
  top-level `pages` lists the pages the run wrote: `count`, `sections` (each with `name`, `count`
  and `pages`; names `about`, `dashboard`, `architecture`, `nodes`, `landscape`, `docs`, an empty
  section listed with 0) and `languages` (each About page's `language`, `en` or `ru`, and
  `page`). Two panels, Rule findings and Pages, follow the status cards; a data file without the
  keys shows neither. Pages says what the run wrote, `beadloom docs site wrote 297 pages; the
  About page in en (index.md), ru (ru/index.md).` on this repository's portal, since a file a
  project places under `.beadloom/site/` is on the portal and is not counted
  (`beadloom-af99.16`). The dashboard file is not on the public API list, so these keys carry no
  promise; the architecture file's `lint`, `debt.inside` and `source_ref` do.
- **The Source link of a portal built from an unpublished commit names a branch `origin` holds
  (`beadloom-e1xo`, `beadloom-af99.16`).** A local build from a commit that no branch of
  `origin` holds linked every node to a 404. Its links now name the branch's upstream when it
  is on `origin`, else `origin`'s branch of the same name, else `origin`'s default branch, and
  keep the commit when none of them exists; Gitea and Azure DevOps links take their branch
  routes (`src/branch/`, `GB`). Only `origin`'s branches count, because the links name
  `origin`'s address: a commit or an upstream only a fork holds would be a 404 there too.
  `architecture.data.json` gains a top-level `source_ref`, `{commit, linked, pushed}`, present
  when the file carries source links: `pushed` is `false` only when no branch of `origin` holds
  the commit, and `linked` is the commit's hash or the branch's name. The card says `built from
  an unpublished commit; links point at main` under the link, and `docs site` warns on stderr
  without changing its exit code. Measured on this repository, built from the unpushed
  `8dbe844c`: the links to the commit answered 404; of the 139 links to `main`, 127 answered
  200 and 12 answered 404, each of the 12 a folder that `origin/main` does not hold yet.
- **The portal carries a logo, a footer and its forge's icon (`beadloom-af99.7`,
  `beadloom-af99.9`).** Three keys
  join the `site:` block of `.beadloom/config.yml`, each refused by name by `docs site`,
  `config-check` and the Gate when it holds a value the portal cannot use. `site.logo` names the
  project's own SVG or PNG by its path relative to the project root; `docs site` copies it to
  `public/logo.svg` or `public/logo.png` and the nav shows it beside the title, and a project
  that declares none gets no nav logo. An SVG logo drawn in `currentColor` is drawn in the
  title's colour, 32 pixels square, in the light and the dark theme; every other logo keeps its
  colours and proportions and is drawn 32 pixels high too (`beadloom-e1xo`). The logo is the
  portal's favicon too, as it is; a project without one, or whose logo is Beadloom's own icon
  byte for byte, gets Beadloom's: a theme-adaptive SVG and two 32-pixel PNGs for browsers that
  take no SVG favicon, such as Safari, the dark glyph's and the light glyph's behind
  `(prefers-color-scheme: dark)` (`beadloom-e1xo`), which `docs site` writes under
  `public/brand/`. `site.powered_by` (default `true`)
  switches a footer on every page: Beadloom's small icon and "Powered by Beadloom" on one line,
  without a link, and "MIT" and a link to Beadloom's repository drawn with the GitHub mark on the
  next; `false` removes it. `site.repo_icon` names the icon beside the header's repository link,
  one of `github`, `gitlab`, `bitbucket`, `codeberg`, `gitea`, `azuredevops` or `git`; without it
  the icon is read from the host of `site.repo_url` (`github.com`, `gitlab.*`, `bitbucket.org`,
  `codeberg.org`, `gitea.*`, the Azure DevOps hosts, any other host `git`). The scaffold ships
  Beadloom's square icon under `public/brand/`, an `.svg` file carries the generated marker as an
  XML comment, and the identity module `.vitepress/site.generated.mjs` gains `logo`,
  `logoMonochrome`, `favicons` and `poweredBy`. `config-check` names a declared `site:` block
  without `repo_url`, which leaves the header without a repository link, and does not block on
  it.
- **`init` reads Expo Router's routes beside a Feature-Sliced `src/` as one segment of the `app`
  layer (`beadloom-af99.12`).** When the layers are under `src/` and `package.json` names
  `expo-router` among its `dependencies`, `app/` at the project root is written as ONE component,
  `app-routes`, with source `app/`, tag `fsd-app` and `part_of` the `app` container (the root
  service when the layer has none), so the layer rule judges the route files as the top layer.
  The dependency decides, not a file: the router is what reads `app/` as routes, and it makes
  `_layout` optional. `devDependencies`, the config plugin's `root` option and `src/app/` as the
  routes folder are not read. Before, `init` clustered each route folder as a node of its own
  (`app/trail/` as `trail`, outside every layer) and left `app/_layout.tsx` and `app/index.tsx`
  to the root service. Measured on the `rn-fsd` adopter fixture: `fsd-layers` judges 15 of 17
  `depends_on` edges, up from 12 of 15.
- **The import resolver reads tsconfig `paths` and `baseUrl` (`beadloom-cwzc`).** A non-relative
  JS/TS specifier is read through the `compilerOptions.paths` of the tsconfig or jsconfig that
  governs the importing file (every config of the nearest folder holding one, so `create-vue`'s
  `tsconfig.app.json` counts; JSON with comments; relative `extends` followed), then through
  `imports.aliases:`, then under `baseUrl`. Only when none of them names a file does the old
  reading of `@/` and `~/` as `src/` answer. An Expo app whose `@/*` names the project root got
  no edge for those imports before. What the new edges do to `lint --strict` is under
  *Breaking*.
- **`imports.aliases` in `.beadloom/config.yml` (`beadloom-cwzc`).** A mapping of an import alias
  to a folder or file relative to the project root, for the aliases Babel `module-resolver` and
  Vite `resolve.alias` apply and no tsconfig carries; the longest alias a specifier is, or starts
  with followed by `/`, wins. `beadloom init` writes the block from a text scan of
  `babel.config.*`, `.babelrc` and `vite.config.*`, which it does not run, and prints the
  aliases it wrote and those it would not (a regular expression, a value with no string
  literal) for you to confirm. An unknown key, a pattern, a path as an alias and a folder that
  names nothing are refused by name by `config-check` and the Gate (rule `import-aliases`); 8.0.0
  ignored an `imports:` block, so the refusal is under *Breaking*.
  Editing the block, or a tsconfig, re-resolves on the next incremental reindex. Measured on a
  synthetic Vue 3 FSD tree: Vite aliases resolved 0 of 4 before and 4 of 4 after; on an
  Expo-like tree, Babel aliases 2 of 9 before and 10 of 10 after.
- **React Native's platform files resolve (`beadloom-cwzc`).** `./Button` names
  `Button.ios.tsx`, `Button.android.tsx`, `Button.native.tsx` or `Button.web.tsx`, tried in that
  order before the plain extension, for relative and aliased specifiers and for a folder's
  `index`. A module that exists only in those forms was unresolved before (under *Breaking*).
- **`.mjs` and `.cjs` files are read (`beadloom-cwzc`, closing `beadloom-zd4m`).** Both are
  parsed as JavaScript: their symbols are indexed and their ES module imports become edges, where
  before they were import targets only. The parser fingerprint changes, so the first reindex
  after the upgrade is a full one. What the new edges do to `lint --strict` is under *Breaking*.
- **The `fsd` preset: `init` reads a Feature-Sliced frontend slice by slice (`beadloom-5t8d`).**
  Detected before every other preset when three of `app`, `pages`, `widgets`, `features`,
  `entities`, `shared` are folders under `src/` or at the root of a frontend, or chosen with
  `init --preset fsd`. Each slice is a `component` tagged `fsd-<layer>`, `app` and `shared` are
  containers of segment components, and folders beside the layers are nodes tagged
  `fsd-legacy`. `init` writes nine rules: `fsd-layers` (titled `FSD architecture`, scoped to the
  frontend) and `fsd-public-api` at `error`, `fsd-slice-shape` and a cohesion check per layer
  (widgets 80 symbols, the others 60) at `warn`; a `lint:fsd` script running Steiger into
  `package.json` unless one runs it already; and no import edge into the graph YAML, since the
  reindex derives them from the code. When the rules it wrote find the code's own crossings,
  `init` says the code fails them, not the scaffold, and exits 1. On a tree 8.0.0 read as a
  monolith, the detection is under *Breaking*.
- **Two rule types, `slice_public_api` and `slice_shape` (`beadloom-5t8d`).** `slice_public_api:
  {tags: [...]}` reports an import into a slice (a node carrying one of the tags whose source is
  a folder) from outside it that lands on a file other than the slice's `index`, and an import
  into a slice with no `index`. `slice_shape: {tags: [...], segments: [...]}` reports a folder at
  a slice's top that is not one of the segments (`ui`, `model`, `lib`, `api`, `config` by
  default) and a code file there that is not the `index`. Both default to `error`, are refused
  at load when `tags` or `segments` is not a non-empty list of strings, and are inert, and say
  so, when no node carries a tag or no carrier's source is a folder.
- **An Expo module's TypeScript is linked to its native code (`beadloom-wbqd`).** The reindex
  reads every `expo-module.config.json` (`apple.modules`, else `ios.modules`; `android.modules`;
  `platforms` when it is a list) and draws a `uses` edge from the node owning the config to the
  node owning the module's `ios/` and `android/` folders, marked `derived: expo-module` with the
  config, the platform and the native classes. The edges are rebuilt on every reindex, and an
  edit to a config alone is seen by the incremental one. `init` writes each local Expo module as
  a component with `<name>-ios` and `<name>-android` parts, on every preset; before, the JVM walk
  took `android/` as a Gradle module part of the root and the Swift in `ios/` was in no node.
- **Two Feature-Sliced adopter fixtures, and two `site-adopters` legs (`beadloom-chdx`).**
  `tests/fixtures/site/vue-fsd` (Vite, Vue 3, TypeScript, Pinia, `.vue` single-file components,
  tsconfig `@/`, Vite aliases, legacy folders beside the layers) and `tests/fixtures/site/rn-fsd`
  (Expo, React Native, Expo Router, one Expo module with Swift and Kotlin, platform files, Babel
  aliases, `.mjs` and `.cjs`). `init` writes their nodes, tags and rules with no hand edit. The
  workflow's matrix is `[python, go, typescript, java, kotlin, swift, vue-fsd, rn-fsd, projects]`,
  reported as `site-adopters (vue-fsd)` and `site-adopters (rn-fsd)` beside the others; none is a
  required check. Measured with a reference reader per import form: 49 of 49 imports of
  `vue-fsd` and 33 of 33 of `rn-fsd` land on the node owning the file their bundler loads.

### Changed

- **The portal scaffold's theme renames or moves 42 files (`beadloom-7jgr`, `beadloom-af99.8`).**
  Measured against 8.0.0's scaffold: 189 files outside the page folders before and 217 after, 70
  added and 42 removed or renamed. Renamed: `entities/graph-edge/` to `entities/graph-edges/` (5
  files), `entities/graph-node/` to `entities/graph-nodes/` (3) and `entities/layer/` to
  `entities/layers/` (3). Moved: 31 files of `widgets/graph-viewer/lib/` and `model/` into
  `shared/` (`bundling`, `geometry`, `grid-routing`, `map-levels`, `canvas-marks`), `features/`
  (`edge-pills`, `follow-edge`, `overview-map`) and `entities/graph-edges/lib`. They are not
  under *Breaking* because the promise on files `docs site` generates covers the files a
  project uses — `package.json`, the data files and the pages — and not the theme's internal
  paths, which would make every refactoring of the viewer a major release (owner's ruling,
  2026-10-10). `docs site` retires the old files from a portal written by 8.0.0.
- **Counts move on a project nobody edited (`beadloom-cwzc`, `beadloom-wbqd`).** Measured on this repository at
  `v8.0.0`, 8.0.0 against 9.0.0: files scanned 478 → 482, symbols 3952 → 3956, imports resolved
  1757 → 1759, sync pairs 743 → 747; edges, lint findings and the debt score are unchanged. On
  the two Feature-Sliced fixtures initialised by 8.0.0 and reindexed by 9.0.0, edges move
  48 → 50 (`rn-fsd`) and 54 → 55 (`vue-fsd`).
- **Beadloom's mark is the square icon (`beadloom-af99.9`).** The lettered mark is retired, and
  `.github/social-preview.svg` is the square icon's version, approved by the owner on 2026-10-09.
  Beadloom ships no colour brand asset (`beadloom-e1xo`): the sources, the colour icon and the
  traced mark among them, are kept in `.github/brand/`, which nothing ships, with a README that
  names the three files shipped from them byte for byte.
- **Steiger passes on the scaffold, and this repository's CI runs it (`beadloom-af99.8`).** The
  scaffold's `steiger.config.js` switches `fsd/insignificant-slice` off and says why beside the
  switch: the theme is cut so that beads can run in parallel on disjoint graph nodes, not for
  reuse, so a feature that one widget uses is the intended shape. Every other rule of the
  `recommended` set stays on. Three `entities` slices take the plural that
  `fsd/inconsistent-naming` asks for: `graph-edge`, `graph-node` and `layer` become
  `graph-edges`, `graph-nodes` and `layers`, and their graph nodes `site-graph-edges`,
  `site-graph-nodes` and `site-layers`. The next `docs site` retires the old folders' files from
  a portal written by an earlier version. The `site-build` job runs `npm run lint:fsd` after
  `npm ci`, so the Gate lists the FSD linter under `Not run by this gate:`.
- **A `codeberg.org` repository link draws Codeberg's mark (`beadloom-af99.7`).** It drew
  Gitea's, the software Codeberg runs, and a host whose first label is `gitlab` or `gitea` now
  draws that forge's mark rather than git's own. The source links of either are unchanged.
- **Every adopter's portal gains the footer on upgrade (`beadloom-af99.7`).** It is on by
  default, so the next `docs site` adds it to a portal nobody edited; `site.powered_by: false`
  keeps the portal as it was.
- **The legend names the lines drawn on the canvas, and a line of the map keeps its kind's dash
  (`beadloom-bjrw`, `beadloom-af99.13`).** The edge legend was made of the data file's edges, so
  at the overview it listed `consumes` and `produces`, which no line there draws; it now lists the
  styles of the lines drawn at the level on the canvas, the map's aggregated lines among them.
  An aggregated line that carries one kind keeps that kind's dash (`uses` is dotted at the
  overview too), where every aggregated line was solid. One that carries several kinds stays
  solid, in the colour of the kind it carries most, and while one is drawn the legend adds the
  entry "several kinds: solid, in the colour of the kind it carries most" (the owner's ruling of
  2026-10-10); this repository's portal draws 17 such lines at the whole-graph fit.
- **A title on a plate is broken onto two lines where its name breaks (`beadloom-bjrw`,
  `beadloom-af99.13`).** One more node in one box widened this repository's frame, the fit's
  scale stepped, and three lines between other boxes ran under `ai_agents`'s plate; a plate one
  line narrower leaves them room. The overview's plan is made once (the owner's ruling of
  2026-10-10).
- **The `fsd` role overlay maps a slice to a `component` (`beadloom-5wh2`).** It used to map a
  layer to a `domain`, a slice to a `feature` and a segment to a `component`. A slice is now a
  `component` tagged with its layer and `part_of` the frontend service, and `shared` and `app`
  are containers of segment components — the graph `beadloom init` writes. The overlay states
  the slice's public API, its shape and its size signal, drops the deprecated `processes`
  layer from the chain, and puts Steiger in the commands a bead completes with. It is not under
  *Breaking*: the overlay described a graph `init` did not write before this release (owner's
  ruling, 2026-10-10).
- **The `fsd` overlays and the rules `init` writes name Steiger's `no-public-api-sidestep`
  (`beadloom-af99.10`).** They cited `public-api` for an import that lands past another slice's
  `index`. In `@feature-sliced/steiger-plugin` 0.8.0 that import is reported by
  `fsd/no-public-api-sidestep`, while `fsd/public-api` reports a slice that has no `index` at
  all; the dev and review overlays and the comment above `fsd-public-api` in the `rules.yml`
  that `init` writes now name both for what each reports. The same comment cites the largest
  widget of Beadloom's portal as 65 symbols, the number measured, where it said 66.
- **`docs site` retires the folders its retired files leave empty (`beadloom-af99.10`).** A
  portal written by 8.0.0 and rewritten after the `entities` slices were renamed lost the old
  files and kept `entities/graph-edge`, `graph-node` and `layer` as empty trees. A folder a
  retired file sat in, or one above it, is now removed when nothing is left in it; a folder the
  project made, or one that still holds a file beadloom did not write, stays. The scaffold line
  gains the count, `N retired, M empty folders retired`; its full form is under *Fixed*.
- **This repository's portal is judged by `slice_public_api` and `slice_shape`
  (`beadloom-af99.10`).** `.beadloom/_graph/rules.yml` declares `site-fsd-public-api` (error)
  and `site-fsd-slice-shape` (warn) over the four sliced layers, the rules `init` writes for an
  FSD frontend. On this repository they judge 22 slices and 55 imports into a slice from
  outside it, and report nothing.
- **A rule that cannot fire names the matcher field no node carries (`beadloom-af99.10`).** A
  matcher that set both `tag` and `tag_prefix` and was inert because of the prefix was reported
  as "tag '<tag>' is carried by no node" while a node carried it. A `tag`, a `tag_prefix` or a
  `kind` is now named only when no node carries it; fields that some node carries each, and
  none together, read "matches none of the N nodes in the graph".
- **Cohesion is a declared duty of the dev, explore and review roles (`beadloom-5wh2`).** The
  coordinator declares it and each core carries it, so `config-check` reports a role that loses
  it. The `ddd` overlay states it for Python packages, and the explorer writes a size finding
  on the row of the node it names. Role files composed by 8.0.0 drift as a result, which is
  under *Breaking*.

### Fixed

- **`docs site` retires the page a node left for another section (`beadloom-ehts`).** Over a
  portal an earlier version wrote, `docs site` removes a node page it wrote under a section the
  node's page has left: a `kind: site` node's page moved from `other/` to `services/`, and an
  8.0.0 portal rewritten in place kept `other/<ref>.md` beside the new page. Only a page with
  the front matter and heading `docs site` writes on a node page is removed, never a path
  `.beadloom/site/` provides, and the scaffold line counts it: `..., N empty folders retired, M
  moved pages retired, K copied from .beadloom/site/`. Measured on this repository's portal
  written by the released 8.0.0 and rewritten by 9.0.0: `67 written, 142 updated, 0 unchanged,
  42 retired, 9 empty folders retired, 1 moved pages retired`, and `other/vitepress-site.md` is
  the only page removed.
- **A JS/TS specifier names a file by its exact case, on every filesystem (`beadloom-af99.12`).**
  On a filesystem that folds case (macOS) `./app` beside `src/App.vue` and `src/app/index.ts`
  resolved to `App.vue`: `src/app.vue` answered for `App.vue`, and the `.vue` candidate precedes
  the folder index. On Linux the same import resolved to the folder index, so one tree was
  indexed two ways. A candidate now counts only when each part of its path is a name its folder
  lists exactly, which is also what Vite loads, since its default `resolve.extensions` holds no
  `.vue`.
- **`init --project .` names the root service after the folder (`beadloom-af99.12`).** A
  project whose manifest names nothing took its name from the path, and `Path('.').name` is
  empty, so the root service was written as `''` and `init` exited 1 with `domain-needs-parent`
  on every domain. Found on scratch copies of the Java, Kotlin and Swift adopter fixtures
  (`beadloom-hvnv`); an absolute path, or no `--project` at all, was not affected.
- **The `fsd` preset is chosen only for a frontend (`beadloom-af99.14`).** It was chosen from
  folder names alone and tried before every other preset, so a Python tree holding
  `src/app`, `src/entities` and `src/shared` was detected as `fsd`: `init` wrote the frontend
  rules, which ask for `npm run lint:fsd`, and left `src/entities/order.py` without a node.
  Release 8.0.0 read that tree as a monolith, and now does again. Three layer folders count as
  the layout only when they hold JavaScript, TypeScript or Vue code, or when a `package.json`
  sits at the project root or in the FSD root. The two FSD adopter fixtures are still `fsd`,
  and the six others keep their presets.
- **The viewer draws a node's edges into an open box as its own lines (`beadloom-af99.13`).**
  While a node is under the pointer or selected, an edge from it into a box that is open, onto
  the box or to a node inside it, stayed on the pair's line to the box's border; it is now drawn
  to the end it reaches, as an outward edge is. With the other fixes below, the shipped browser
  suite went from 7 failing cases to none on the `vue-fsd` portal and from 17 to none on
  `rn-fsd`, measured locally on Darwin arm64 (not on the Linux CI legs, whose fonts differ).
- **A pill keeps its place when a sibling box opens (`beadloom-bjrw`).** The pills of the lines
  between top-level boxes are placed around each box's closed room, its title's plate included,
  whether the box is open or not, so opening `ai_agents` no longer moves the pills of
  `cli|doc-sync` and `cli|infrastructure`.
- **The overview keeps lines off what no route moves (`beadloom-af99.13`).** A plate keeps off a
  line drawn as itself; a box drawn larger for its title keeps such a line outside it, or the
  title is broken in the laid-out box; the router crosses such a line near its arrowhead only on
  its relaxed pass, priced as eight refusals, where a crossing had shrunk a planned line's head
  to 3.57 px; lines keep below the frame's title band; and a resize alone no longer resizes the
  boxes, which had moved the fit by 0.2 % on `rn-fsd`.
- **A title at the overview is never drawn under 10 px, in any font (`beadloom-af99.17`).**
  The overview's plan sized its titles at the scale of the laid-out boxes' fit, while the viewer
  fits the boxes it draws, and a box the plan drew larger past the project box widened that fit
  a step coarser: the titles then read 0.868 of their size, and two titles of the `vue-fsd`
  portal read 8.57 px under Linux's fonts on CI. A box the plan draws larger now keeps the fit
  on the plan's scale, so a title that does not fit is broken or stands on a plate, and the plan
  is made again at the fit's scale should what it drew still move the fit. The browser suite's
  title-floor case also runs in a wider font (Verdana, or DejaVu Sans on Linux), and this
  portal's viewer reads the same before and after.
- **`init` keeps the indentation of the `package.json` it adds `lint:fsd` to
  (`beadloom-af99.14`).** It rewrote the file with a fixed two-space indent, so on a
  tab-indented file every line changed. It now writes in the indentation the file already has
  (two spaces for a file on one line), the way npm does, so the diff is the one script. The
  write is atomic, and the file keeps its permissions.

### Known limitations

- **CommonJS is not read (owner's ruling, 2026-10-10).** `require()` and `module.exports` yield
  no edge and no symbol, so a `.cjs` or `.js` file written in CommonJS is an import target only
  and its own dependencies draw nothing. In a Feature-Sliced frontend CommonJS lives in
  configuration files, not in layer code.
- **A portal's Source link stands in for an unpublished commit with a branch of `origin` only
  (`beadloom-e1xo`).** `source_ref`'s `pushed` and `linked` are judged by `origin`'s branches,
  even when `site.repo_url` names a repository on another forge, so a commit or an upstream
  that only a fork or another remote holds is linked as the commit. This is a decision of
  BDL-080 that may be revisited.
- **Steiger's `fsd/insignificant-slice` is switched off for the portal's theme
  (`beadloom-af99.8`).** The scaffold's `steiger.config.js` turns it off and says why: the theme
  is cut so that beads can run in parallel on disjoint graph nodes, and a feature one widget
  uses is the intended shape. `npm run lint:fsd` on a portal therefore does not report a slice
  with a single consumer; every other rule of the `recommended` set is on.
- **Not read by the resolver or by `init`:** a folder's `package.json` `main`/`exports`;
  `.mts`, `.cts` and `.d.ts` targets; Babel `module-resolver`'s `root:` and regular-expression
  aliases; tsconfig `references` to another folder, `include`/`exclude` and `rootDirs`; an Expo
  module's `apple.podspecPath` and `android.path`; a repository that is itself one Expo module;
  an FSD tree inside one package of a monorepo, and slice groups.

## [8.0.0] - 2026-10-08

**This release ships the architecture viewer and the portal an adopter generates with
`beadloom docs site`, and it is the first release named against a declared public API.** The
version is major because the activity level vocabulary changed incompatibly: `cold` is never
emitted any more, so a reader that matches it stops matching.

The public API is declared in [`docs/guides/public-api.md`](docs/guides/public-api.md) and in
the *Public API* section of `CONTRIBUTING.md`: the commands, their options and exit codes; the
keys of `.beadloom/config.yml`; the keys and the value vocabularies of the JSON outputs
(`ctx`, `status`, `export`, the debt report); the MCP tools; the portal data file's schema; the
files generated for an adopter. Python import paths are not public API. Every line below is
classified against that list and names the pull request that carried it: #90 and #91 are
BDL-076, #92 is BDL-077, #94 is BDL-078.

### Upgrading — what to check

1. **Reindex.** Activity is measured again, by changed lines, and every node gets a level from
   the new set. Measured on this repository on 2026-10-08, 130 nodes: 11 `hot`, 28 `warm`,
   56 `cool`, 21 `quiet`, 14 `dormant`.
2. **Run `beadloom lint --strict` and `beadloom sync-check` once on the new version**, before
   the Gate runs them for you. Imports 7.0.0 left unresolved or did not read now become
   `depends_on` edges. A `deny` rule judges the imports that resolve to a node, a
   `forbid_import` rule the imports read for the first time, and a `forbid` rule the edges
   unless its `edge_kind` names another kind. A `forbid_cycles` or `layers` rule judges the
   edges only when its `edge_kind` includes `depends_on`. A `layers` rule that sets none reads
   `uses` edges and does not see them. A finding names where the crossing is, and
   `beadloom ctx <ref-id>` lists a node's edges. A crossing you decide to keep is declared on
   the rule that caught it: an `exempt:` entry with a `reason` and an `until` on
   `forbid_import` and on `layers` (for a crossing between peers of one layer), `unless_edge`
   on `deny`, `exclude:` on a node matcher. The
   [rule reference](docs/domains/graph/features/rule-engine/SPEC.md#rulesyml-schema) lists the
   keys of each rule. A crossing you do not mean to keep is what the rule is for. A document
   `sync-check` reports stale after the upgrade can be held to a file 7.0.0 did not pair with
   it: read the document against that file, then attest it with
   `beadloom sync-update <ref-id> --yes --pair <document>`.
3. **If you read an activity level** from `ctx --json`, the MCP `get_context` tool,
   `docs polish --format json` or the portal data file, replace `cold` with `cool` (changed in
   the last 30 days) or `quiet` (changed in 90 days but not in 30). The two are not the same
   condition as `cold`, so the mapping is a decision, not a rename.
4. **If a CI step runs `status --debt-report --fail-if score>N`**, read the report once on the
   new version before you trust the verdict. The `dormant` and `high_fan_out` counts move on a
   project nobody edited.
5. **If `.beadloom/config.yml` holds a `site:` or `activity:` block**, run
   `beadloom config-check`. A key either block does not read, or a value it cannot use, now
   blocks `config-check` and the Gate, where it used to be ignored.
6. **If your CI checks out a shallow history** and you want activity measured there, fetch the
   full history (`fetch-depth: 0` on `actions/checkout`). A shallow clone that does not reach
   back 90 days records no activity, and `reindex` and the Gate say so by name.
7. **If your Python tests sit flat under `tests/`** (`tests/test_*.py`), add
   `tests: {flat_tests: true}` to `.beadloom/config.yml`. `init` writes it when it creates the
   config of a Python project, and does not edit a config that already exists.
8. **If your code imports a module under `beadloom.application`**, the portal's modules moved
   under `beadloom.application.site`. Import paths are not public API, and this release states
   that for the first time.

### Breaking

- **The activity level vocabulary is `hot`, `warm`, `cool`, `quiet`, `dormant`, measured by
  changed lines (#94).** 7.0.0 emitted `hot`, `warm`, `cold`, `dormant` by commit counts with
  fixed thresholds: more than 20 commits in 30 days was `hot`, 5 to 20 `warm`, anything else
  with a commit in 90 days `cold`. 8.0.0 counts added and deleted lines and ranks a node
  against the project: among the nodes changed in the last 30 days the top tenth is `hot`, the
  next three tenths `warm`, the rest `cool`; a node changed in 90 days but not in 30 is `quiet`;
  a node unchanged in 90 days is `dormant`. A box is ranked among boxes and a leaf among
  leaves, and a box's activity rolls up its parts. `cold` is never emitted. The key is
  `activity.level` in `ctx --json`, the MCP `get_context` tool and `docs polish --format json`,
  and `activity` on each node of the portal data file.
- **`lint --strict`, and the Gate's lint step, can fail on a project nobody edited (#90,
  #91).** 8.0.0 resolves imports that 7.0.0 left unresolved or did not read: relative JS/TS
  paths and `.vue` script blocks (#90), and Go, Java, Kotlin and Swift imports through the
  module and package layouts `init` now reads (#91). Each resolved import derives a
  `depends_on` edge. Which rules see the change follows from what each one reads. A `deny`
  rule judges every import that resolves to a node. A `forbid_import` rule judges every import
  read, resolved or not, so it sees the relative JS/TS paths and `.vue` script blocks and not
  the four languages, whose imports 7.0.0 already read. A `forbid` rule judges the new edges
  unless its `edge_kind` names another kind. A `forbid_cycles` or `layers` rule judges them
  only when its `edge_kind` includes `depends_on`, and a `layers` rule that sets none reads
  `uses` edges and does not see them. An import that crosses a boundary one of those rules
  declares is now a violation. Measured on 2026-10-08 on a two-module JavaScript project whose
  one `forbid` rule says `ui` must not depend on `store`, with `ui` importing
  `../store/store.js`: on the same files, 7.0.0 derives no edge and exits 0, and 8.0.0 derives
  `ui` → `store` and exits 1. The exit code can also move the other way: `doc-area-coherence`
  at severity `error` failed with "checked nothing" once a second source tree held two or more
  nodes, and 8.0.0 judges each tree. Measured on a project with two such trees, 7.0.0 exits 1
  and 8.0.0 exits 0.
- **`sync-check` can report a document stale where 7.0.0 reported it fresh (#90).** A node
  whose source holds annotated and unannotated files now keeps a sync pair for every file;
  7.0.0 kept pairs only for the annotated ones, so an edit to an unannotated file went
  unnoticed. Measured on a JavaScript node with one annotated and one unannotated file, after
  an edit to the unannotated one: 7.0.0 exits 0 and 8.0.0 exits 2.
- **The debt report's values move on a project nobody edited (#90, #91, #94).** Its keys are
  unchanged. `dormant` counts the nodes the new rule calls `dormant`, with lock files and
  generated files excluded from the measure. `high_fan_out` and the score move because more
  imports resolve to graph nodes: `.vue` script blocks and relative JS/TS paths are read for
  the first time, and Go, Java, Kotlin and Swift imports, which 7.0.0 already read, now resolve
  through the module and package layouts. A node's out-degree can rise.
  `status --debt-report --fail-if score>N` can change its verdict with no edit, which this
  project lists as breaking since 7.0.0.
- **An unusable `site:` or `activity:` block in `.beadloom/config.yml` is refused (#91, #94).**
  `config-check` and the Gate's `config-check` step block on a key either block does not read
  and on a value it cannot use, and `docs site` stops before it writes anything when the `site:`
  block is unusable. 7.0.0 read neither block, so a configuration it accepted can now fail.

### Added

- **The architecture viewer (#90, #92, #94).** An interactive graph on the portal and on every
  node page: the neighbourhood of a selection at depth 1 to 5 or all, in or out; impact mode
  over `depends_on`, `uses` and `consumes` on the architecture and over contracts on the
  service landscape, with the `beadloom` commands to copy; a node card with the source link,
  documents and their freshness, tests, public symbols, edges and findings; view state in the
  URL. Edges follow orthogonal routes around boxes, share trunks and buses instead of
  staircases, and the zoomed-out view draws top-level boxes with one aggregated edge per pair
  (#92). The look is finished in #94: one line weight, node status as a corner mark, whole
  arrowheads at every zoom, layer colours on every node and a visible project frame.
- **`docs site` writes the portal scaffold (#91).** The VitePress theme, the viewer, the
  browser suite, `package.json`, the lockfile and the VitePress config are package data in the
  wheel, and `docs site` writes them into `--out`: 467 files where 7.0.0 wrote 282, measured
  on this repository. An unedited file follows the shipped version on the next run. A file
  edited by hand or written by someone else is never overwritten and is reported, and
  `.beadloom/site/` is copied last as the project's overrides. The scaffold requires Node 22.
- **`docs site --pages-workflow` (#91, #94)** writes `.github/workflows/beadloom-portal.yml`,
  which regenerates, builds and deploys the portal to GitHub Pages under the declared base, with
  job-level permissions, actions pinned by SHA, a default-branch guard and `fetch-depth: 0`. A
  workflow beadloom did not write, or one edited by hand, is kept.
- **`site:` in `.beadloom/config.yml` (#91):** `title`, `description`, `base`, `repo_url` and
  `forges`, which maps a self-hosted host to a forge kind (`github`, `gitlab`, `gitea`,
  `bitbucket`, `azure`) or to URL templates. Nothing from the git remote is published except
  each node's source link.
- **`activity.exclude` in `.beadloom/config.yml` (#94):** file-name or path patterns left out of
  the activity measure, beside the lock files and the files git attributes mark generated or
  binary, which are left out without being declared.
- **`tests.flat_tests` in `.beadloom/config.yml` (#94)** binds a flat Python test file by its
  name, then by its imports, through two new placements, `named` and `imported`. It is read only
  when declared, and `init` declares it for a Python project.
- **`lines_30d` and `lines_90d` (#94)** beside the commit counts in `activity`, in `ctx --json`,
  the MCP `get_context` tool, `docs polish --format json` and the portal data file.
- **A shallow history is named (#94).** On a shallow clone `reindex` prints an `Activity:` line
  and the Gate's `reindex` step adds the same note, saying whether the clone reaches back over
  the 90-day window. A clone that does not records no activity, and the Gate's step marks it
  as not verified. 7.0.0 measured such a clone anyway, and the portal deployed from one said
  "1 commit in 30 days" on nearly every node.
- **The portal data file is schema 2 (#90).** Every key of schema 1 is kept with its meaning; the
  viewer reads both and refuses an unknown version with a visible message.
- **`init` reads Go, Java, Kotlin and Swift (#91):** Go through `go.mod` and `go.work`, Java and
  Kotlin through Maven and Gradle layouts and `package` declarations, Swift through
  `Package.swift`. An Xcode project is reported, not guessed. A mixed-stack monorepo keeps every
  sibling. Each JVM test tree and Swift test target is written under `tests.mirrors` beside the
  code it tests.
- **`init` keeps the portal out of git (#91).** It adds `/site/` to `.gitignore` when no line
  covers the directory and it holds no files of the project's own, and `init --force` after
  `docs site` no longer takes the generated portal for the project's own files.

### Changed

- **`status` and `prime` counts move on a project nobody edited (#90, #91).** Their keys are
  unchanged. The import count rises where imports are read for the first time: `.vue` script
  blocks and relative JS/TS paths. The edge count rises there and wherever an import now
  resolves to a node: Go, Java, Kotlin and Swift imports, which 7.0.0 already read, resolve
  through the module and package layouts in 8.0.0.
- **Project text on the portal is read as VitePress reads it (#91).** README, published
  documents and node summaries are parsed with markdown-it-py configured as VitePress configures
  markdown-it. A link is rebased or shown as text, and `{{ }}`, raw HTML and attribute braces
  are shown as written rather than compiled.
- **Node pages mount the viewer focused on their node** in place of the static Mermaid diagram
  (#90). The C4 page keeps Mermaid.
- **A drag on a node pans the canvas (#92).** The Arrange gesture that moved a node is removed.
- **New runtime dependency: `markdown-it-py>=4.0,<5` (#91).** It is the port of the markdown-it
  version VitePress 1.6.4 bundles, and `rich` already depends on it.
- **The portal's Python modules moved under `beadloom.application.site` (#90),** owned by the
  `site-generation` node. Import paths are not public API.

### Fixed

- **A non-Python scan path no longer creates false edges (#90).** The imports this release
  newly resolves, relative JS/TS paths and `.vue` script blocks among them, are listed under
  *Breaking*, because they change what `lint --strict` returns.
- **A partly annotated node keeps a sync pair for every one of its files**, and the coverage
  backstop reads every indexed language rather than `*.py` only, so a JS or Vue file no longer
  loses its freshness check without a word (#90, `beadloom-oo4m`). What it does to the exit
  code of `sync-check` is under *Breaking*.
- **`doc-area-coherence` judges each top-level source tree against its own documents.** It
  checked nothing once a second source tree held two or more nodes (#90, `beadloom-5o48`). What
  it does to the exit code of `lint --strict` is under *Breaking*.
- **An import resolves to the same node however the index was built**: an incremental reindex
  and a fresh one agree (#94, `beadloom-nh7h`).
- **The portal loads under the VitePress dev server.** The shipped config pre-bundles mermaid
  and the layout worker's engine (#94, `beadloom-stcx`).
- **A node named `__proto__`, `constructor` or `toString` is drawn** like any other (#94,
  `beadloom-ytcg`).
- **A changed `go.mod`, `go.work` or `Package.swift` alone re-resolves every stored import** on
  an incremental reindex (#94, `beadloom-jcng`).
- **Flat Python tests bind to a node** through `tests.flat_tests`, which `init` writes for a
  Python project (#94, `beadloom-76mk`).

## [7.0.0] - 2026-09-29

**This release binds tests to graph nodes instead of guessing, and so it changes two answers on
a project nobody edited.** 6.0.0 guessed which node a test file belonged to from the file's name.
7.0.0 binds a test file by where it sits: its path mirrors the code it tests, it sits beside that
code, or a node names it under `tests:`. The debt report's untested count and the `tests` object
`ctx` returns for a node now come from that binding. The version is major for the two changes
stated under Breaking: the debt score can move under `status --fail-if score>N` on an unedited
graph, and the values in a node's `tests` object take a wider value set. The Python module the
binding replaces is removed, as stated under Removed.

BDL-074 carries every change below except the PLAN and BRIEF templates, which are BDL-075's.
BDL-072 and BDL-073 change no command, key or verdict. BDL-072 repaired this repository's nightly
mutation job, whose guard tests read mutmut's mutated copy and scored 0 of 7187 mutants for nine
nights. BDL-073 closed five test gaps in the rule loader, turned its twelve-branch dispatch into
one table, and made `init` parse the rules it generates once; it measured 0 differences from the
previous loader over 1904 generated rules files.

### Upgrading — what to check

1. **Reindex.** An index written by 6.0.0 has no test tables. The first incremental `reindex`
   notices that and runs a full one, once. The `Tests:` line `reindex` prints says how many test
   files bind to a node and how many are unplaced. Measured on this repository on 2026-09-29:
   `633 files (287 bound to a node, 167 unplaced, 76 acceptance step, 103 self-check)`.
2. **If a CI step runs `status --debt-report --fail-if score>N`, read `test_population` first.**
   `status --debt-report --json` and the MCP `get_debt_report` tool carry it. While it starts with
   `not counted:`, some test file is unplaced and the untested count is 0, which is also what
   6.0.0 reported on any project with a test file. Once it starts with `counted over`, every test
   file is placed, and each node the binding covers with no bound test file adds its
   `untested_domain` weight (1.0 by default) to `debt_score`. A project that places its last
   unplaced file, or that upgrades with every file already placed, can see its score rise and
   its gate turn red with no graph edit. Bind the missing tests, or raise `N` deliberately.
3. **If you read a node's `tests` object**, accept a `+`-joined `framework` such as
   `go_test+pytest`, and expect `test_files` and `test_count` on a parent node to include every
   descendant's files.
4. **If your tests are not under `tests/`, `test/`, `spec/` or a top-level `__tests__/`, or are
   named outside the default patterns**, declare them under `tests:` in `.beadloom/config.yml`.
   A test file outside every root, test tree and node source is not read at all, so a project
   whose only tests sit there has every covered node counted as untested, where 6.0.0 counted 0.
   An Xcode test target named after the project is the known case: declare it in
   `tests.mirrors`.
5. **If your code imports `beadloom.context_oracle.test_mapper` or `_store_test_mappings`**, the
   import fails. Read the binding through `beadloom ctx --json` or the MCP `get_context` tool.
6. **Rerun `beadloom setup-agentic-flow`** to receive the new `test` role text and the PLAN and
   BRIEF templates. A file you edited by hand is kept and reported, and `--force` adopts the
   composed body over it.

The three new rule types fire only where a rules file declares them, and `init` generates none of
them, so upgrading adds no finding to `beadloom lint` on its own.

### Breaking

- **The debt report's untested count comes from the test binding, and is withheld while any test
  file is unplaced.** 6.0.0 counted a node as untested when the name-guessing mapper estimated
  its coverage as `none`, which the mapper never returned once it detected a test framework
  anywhere in the project, so the count was 0 on any project with a test file. 7.0.0 counts the
  nodes the binding covers that no test file binds to. While any test file is unplaced it
  reports 0 and states why in `test_population`, because an unplaced file binds to no node and
  may still test one. Once every file is placed the count is real, so
  `status --debt-report --fail-if score>N` can change its verdict on a graph nobody edited. On
  this repository the count is withheld: 167 of 633 test files are unplaced, measured
  2026-09-29.
- **A node's `tests` object keeps its four keys, and their values change.** The object
  `beadloom ctx --json` and the MCP `get_context` tool return under `tests`, read from the node's
  `extra.tests`, still carries `framework`, `test_files`, `test_count` and `coverage_estimate`.
  `framework` can now be a `+`-joined name such as `go_test+pytest`, where 6.0.0 held one name or
  `none`. `test_files` and `test_count` are the union over the node and every descendant, where
  6.0.0 aggregated descendants only for a parent with no test file of its own.
  `coverage_estimate` keeps its four labels and its thresholds, now counted over bound files.

### Removed

- **The Python module `beadloom.context_oracle.test_mapper`** (629 lines), the name-guessing
  mapper the binding replaces, **and the `_store_test_mappings` export of
  `beadloom.application.reindex`.** No command, MCP tool or configuration key named either, so
  only code that imports them is affected.

### Added

- **Tests bound to graph nodes, by three routes and nothing guessed.** A test file binds by the
  mirror, kind first and then the path of the code it tests
  (`tests/unit/<path under the source root>/test_<module>.py`, and the same under
  `integration/`); beside the code, inside a node's source; or through `tests:` in a node's graph
  YAML, a list of path prefixes that overrides the mirror. A `tests:` value that is not a list of
  paths, or an entry that binds nothing, is a `reindex` warning. An acceptance scenario binds by
  its `@node:` tag, and a self-check binds to no node by its kind. A file none of these places is
  `unplaced`, and every report that counts tests says how many are.
- **`tests:` in `.beadloom/config.yml`, with defaults per language.** Every key is optional:
  `roots` (default `tests`, `test`, `spec`, `__tests__`, each read only where it exists), `kinds`
  (the folder of `unit`, `integration`, `acceptance` and `self_check`), `patterns` (default
  groups `pytest`, `go_test`, `jest`, `junit` and `xctest`), `mirrors` (default
  `src/test/java`, `src/test/kotlin` and SwiftPM's `Tests`, each onto its code tree) and
  `beside_code` (default `true`). A key that cannot be used is a `reindex` warning, and its
  default stands.
- **Rules over the suite.** Three rule types: `test_binding` (every test file binds to a node,
  or, with `for:`, every node of a kind has a bound test file), `test_import_boundary` (a test
  under a glob, testing a node of a given layer, imports nothing under another glob) and
  `scenario_binding` (a scenario's `@node:` tag names the node folder its feature file sits in).
  Each states on every run how much of the suite it judged, as an advisory line that does not
  trip `--fail-on-warn`. Each takes an `exempt:` list whose entries carry a `reason` and an
  `until`.
- **`beadloom mutation --changed-since <ref>`, `--survivors <path>` and `--sample-of <n>`.**
  `--changed-since` covers the change since the merge base with the ref: the functions it touched
  in the declared scope, by node, with the tests bound to each, and it accepts `--stats` without
  `--target`. `--survivors` lists surviving mutants by node. `--sample-of` reads the counters as
  a random sample drawn from `<n>` mutants, the population the sample was taken from, and prints
  the score's interval. With `--min-score`, the floor is missed only when the whole interval lies
  under it. `--json` gains `change`, `survivors_by_node` and `sample`, each `null` when its flag
  is not given. An unreadable change, survivor list or sample exits 2.
- **Keys and lines that state the test population.** `beadloom ctx --json` and the MCP
  `get_context` tool gain `test_placements`, `test_unplaced` and `test_recognition`; the human
  `ctx` output gains the unplaced share and the patterns and roots a test file is read by.
  `status --debt-report --json` and the MCP `get_debt_report` tool gain `test_population`.
  `reindex` prints a `Tests:` line. No existing key is removed.
- **Three index tables: `test_files`, `test_imports` and `test_overrides`.** Test files live in
  their own tables and never in `code_symbols`, `code_imports` or `file_index`, so a test never
  becomes code, gains symbols or owns a node. No existing table or column changes.
- **`docs/guides/testing.md`**: what a test is, the layout, the three binding routes, the
  `tests:` configuration, the suite rules, exemptions, and per-change and sampled mutation.

### Changed

- **The `test` role is stack-neutral.** The core `test` role states what a test is — one behaviour
  per test, arrange-act-assert, no shared mutable state, named by the behaviour, placed by the
  mirror, shared helpers in one support package, the root found one way, explicit roots — for
  any stack. The Python overlay replaces "Tests live in `tests/` (flat, no subdirs)" with the kind
  and mirror layout. The `review` and `tech-writer` roles say which parts hold in any stack and
  where the stack's overlay follows.
- **The PLAN and BRIEF templates carry the tracker id, and no status column** (`beadloom-10er`,
  `beadloom-3nwz`). PLAN's bead table is `| ID | Tracker | Name | Priority | Depends On |` and
  BRIEF's is `| ID | Tracker | Name | Priority |`. A bead's status lives only in ACTIVE.md, which
  the pre-commit active-sync reconciles from the tracker, and `/task-init` fills the Tracker cell
  when it creates the beads.

### Fixed

- **Bracketed graph and document text is no longer read as Rich markup** in `why`, `diff`,
  `docs audit`, the `init` wizard and the human debt report. An edge printed as `--[part_of]--`
  showed `----`, a path such as `app/[slug]/` lost its folder, and the `init` wizard dropped the
  confidence tag, such as `[high]`, from every node. The fix changes human output only.
- **`layer_populations` is kept in the debt report under MCP `get_debt_report` with `trend`, and
  under the human `status --debt-report --category`.** 6.0.0 rebuilt the report by hand on both
  paths and dropped the field. Both now copy the report and change only the field they set, so
  `test_population` is kept as well.
- **The index cache key of this repository's `ai-techwriter` CI job reads `tests/**` and
  `.beadloom/*.yml`.** The key hashed the graph, `src` and `docs` only, so a pull request that
  changed only tests hit the cache and the tech-writer read the previous tree's test tables. No
  shipped template carries this key. A project that copied it from this repository's
  `.github/workflows/ci.yml` should widen its own.

## [6.0.0] - 2026-09-14

**This release decides `architecture-layers` on the population 5.0.0 reported, and so it changes
verdicts on a graph nobody edited.** 5.0.0 stated how many live `depends_on` edges the rule judged
and kept deciding on a node's own layer tags. This release judges the edges that number left out,
so a project the rule passed on 5.0.0 can fail on 6.0.0, as the upgrade note below states. The
version is major for that verdict change, and because the layer-population record 5.0.0 published
loses three JSON keys and one porcelain field, as stated under Removed.

BDL-070 Release B. `architecture-layers` now decides on the population it reports. An end takes
its layer from the nearest `part_of` container that declares one, and an edge that stays inside
one layer is a finding when no container the declaration gives a layer holds both ends.
**This changes verdicts on a graph nobody edited**, which is what the upgrade note below is for.
It also withdraws the second figure 5.0.0 reported beside the first: the `layer_population`
finding states one population and no longer names what inheritance *would* reach. The 5.0.0
entry under `### Added` that describes two populations is left as it was published, because the
two halves are legible in the order they happened.

### Upgrade note — `architecture-layers` judges edges it used to pass over

**Measured on this repository 2026-09-13**, with one index lineage held across the change: the
rule judged **16 of 365** live `depends_on` edges and now judges **357**. The eight it still
skips have an end in no declared layer at all — neither its own tag nor a `part_of` container's.
A project whose layer tags sit on containers rather than on the nodes that depend will see the
largest move, and a project with no `part_of` edges at all will see none: there is nothing to
inherit from, so it is judged exactly as it was.

Two kinds of finding can appear on a graph nobody changed, and both carry the severity the rule
declares. That is `error` in the rules file this project ships, so **a Gate that was green can
turn red on upgrade**:

- **A direction violation between ends that carry no tag of their own.** `store-db` inside a
  container tagged `tier-store` depending on `web-api` inside one tagged `tier-web` is an edge
  from the bottom layer into the top one. The finding names the container the layer came from
  — `inherited from 'store'` — because the first question it raises is why a node nobody tagged
  is in that layer.
- **A dependency between peers inside one layer.** Two domains in the same layer, neither
  inside the other and with no tagged container holding both, were legal under the predicate
  that passed every same-layer edge. The peer-dependency line most layered architectures state
  was checked by nothing; it is checked now.

What to do with a new finding, in the order that keeps the check honest: remove the dependency,
or move both ends inside one container the declaration gives a layer, or add an `exempt:` entry
to the layer rule naming the pair, why it stands and what would retire it. An entry without a
`reason` is refused when the rules file is read, and an entry that excuses nothing or outlives
its own `until:` is reported.

On this repository the verdict did not move, and that is not a property of the predicate: one
edge was removed and fourteen same-layer crossings were excused by name, each with a reason and
an exit condition, before this shipped. Read the same graph with the `exempt:` block off and the
fourteen are reported.

**A third kind of change appears where a rule was reported inert, and it only ever removes a
line.** Liveness decided on own tags while the rule decided on derived ones, so a rule could
report a finding and be counted in `rules_inert` in the same run — the counter the Gate summary
and the TUI lint panel present as "this check did nothing". It asks the rule's own reading now,
so on a graph whose parts inherit their layers, or whose one inhabited layer holds peers that
cross, the `rule_liveness` warning goes away and `rules_inert` falls. No `error` appears and none
is withdrawn by this (BDL-UX #296, in `### Fixed` below).

**The generated site's architecture view moves, and here it moves a lot.** That picture drew a
dependency arrow red whenever the target's lane was at or above the source's, which is every edge
pointing up AND every edge staying inside one layer — so a dependency between two parts of one
domain was drawn as a layering violation while `beadloom lint` found nothing against it. It asks
the rule now. Measured on this repository on 2026-09-13 over a warm full rebuild of the index: 130
of the 357 edges the picture renders a verdict on go from `"violation": true` to
`"violation": false`, 116 of them dependencies inside one domain and 14 crossings the rules file
excuses. An edge with an end in no declared layer still carries no flag at all, because the rule
does not judge it. Regenerate with `beadloom docs site` to see the new picture, and reindex first:
the view reads its layer rule from the index, and an index written before this release carries the
rule without its `exempt:` entries.

### Changed

- **The architecture view's edge verdict is the layer rule's, asked of the rule** (BDL-070 B4).
  `application/architecture_view.py` held the third of the three disagreeing answers this epic
  set out to remove: it flagged a `depends_on` edge at `dst_rank <= src_rank`, a predicate that
  is true of every upward edge and of every same-layer edge alike. It now calls
  `graph.rules.layer_edges.flagged_layer_edges`, which projects the rule's own findings, so an
  edge is red in the picture exactly when `beadloom lint` reports it — direction, layer skip, the
  same-layer predicate and the project's `exempt:` entries, none of them stated twice. Measured on
  this repository on 2026-09-13, with one index lineage held across the change: the view flagged
  130 edges the rule finds nothing against, and flags none now. A test holds the two sets equal on
  this repository and on fixture graphs whose layers are declared as `tier-*`.
- **`reindex` stores a layer rule's `exempt:` entries in the `rules` table.** The architecture
  view reads its layer rule from that table, so without the entries the generated site would flag
  crossings the Gate excuses. The key is written only when the rule declares entries.

### Fixed

- **A layer rule that reported a finding is no longer counted inert in the same run**
  (BDL-UX #296, BDL-070 B5-fix). Release B moved `architecture-layers` onto the derived layer and
  left `liveness._layer_reasons` deciding on a node's own tags, so on a graph with untagged
  components inside tagged containers one `beadloom lint` run reported an error about an edge,
  said it had judged every edge it was handed, and reported the same rule as `cannot fire … it
  checks nothing`. `rules_inert` is the counter the Gate summary and the TUI lint panel present
  as "this check did nothing", so the run contradicted itself in the release whose subject is
  removing false signals. Liveness now asks
  `graph.rules.layers.can_fire_on` — whether any live edge is one the rule COMPARES, across two
  layers for direction or inside one against the shared-container predicate — which is the same
  reading the rule's verdict rests on.

  **This is a verdict change, and it is the second one Release B carries.** A rule reported inert
  on 5.0.0 can stop being reported, on a graph nobody edited. `rules_inert` falls and a
  `rule_liveness` warning disappears; no `error` appears and none is withdrawn, so a Gate that
  was green stays green and a Gate that was red stays red for the same findings.

  **Measured on two fixture projects that are not this repository**, each written and indexed
  once by the same unchanged reindex and linted: two untagged components in containers in
  different tiers went from `error_count 1, rules_inert 1` to `error_count 1, rules_inert 0`, and
  two containers in ONE tier each holding an untagged part went from `error_count 2,
  rules_inert 1` to `error_count 2, rules_inert 0`. This repository cannot see either shape —
  every node here that is in a layer carries the tag itself — and its own run is unchanged at 55
  findings, 0 errors, 0 inert.

  One report changed hands rather than disappearing. `layer_declaration` stood down whenever
  fewer than two layers held a node, because liveness named the same tags for exactly that graph;
  on the peer fixture liveness is now silent, so the declaration states it instead — `1 of them
  holds a node: no node carries \`tier-web\`, \`tier-store\``, at `warn`, which is the severity the
  liveness line carried.

### Removed

- **Three keys of the layer-population record, and the last field of its porcelain line**
  (BDL-070 Release B). 5.0.0 published two populations per layer rule: the edges the rule's own
  tags reach, and the edges `part_of` inheritance would reach. The rule now judges the second, so
  there is one population to report and the figures that described the gap are gone.
  `summary.layer_populations[]` under `beadloom lint --format json`, and `layer_populations` in
  the MCP `lint` tool's summary, no longer carry `inherited_evaluated`, `inherited_total` or
  `unjudged`. The keys `rule`, `edge_kind`, `evaluated`, `total` and `skipped_untagged` are
  unmoved. The porcelain `# layer_population:` line loses its last field, `inherited`:
  `# layer_population:rule:edge_kind:evaluated:total:skipped:inherited` in 5.0.0 is
  `# layer_population:rule:edge_kind:evaluated:total:skipped` in 6.0.0.

  Measured on the output of `lint --format json` against a fixture project that is not this
  repository: eight keys in a `layer_populations` entry on 5.0.0, five on 6.0.0. The porcelain
  field was read from the formatter in `graph/linter.py` at `7efa4006`, the commit 5.0.0 was cut
  from, and on the commit this release is cut from.

  A consumer that read `inherited_evaluated` or `inherited_total` reads `evaluated` and `total`
  instead, because those now count the population inheritance reaches: on this repository 5.0.0
  reported 357 edges inheritance would reach, and 6.0.0 judges 357, each of 365, measured
  2026-09-13. `unjudged` has no successor, because the gap it counted is what this release closed.

## [5.0.0] - 2026-09-13

**This release reports how far `architecture-layers` reached, and changes none of its
verdicts.** `lint` and the Gate now state how many live `depends_on` edges the rule judged, and
the rule still decides on a node's own layer tags, so a project it passed on 4.0.0 still passes
and one it failed still fails. The same release fixes four defects in which a check reported over
an empty, partial or unnamed population. Two of those fixes do move a verdict, and each is stated
under Fixed: a virgin `init` project no longer fails `beadloom ci`, and a misdeclared
`issue_log:` now blocks instead of passing as undeclared. The version is major because
`issue-number check --json` widens `declared` from `bool` to `bool | null`, as stated under
Changed.

BDL-069. Four defects with one shape — a check reporting over a population that is empty,
partial or unnamed — two of them in the first two commands an outside user runs. Every figure
below was measured, and where the measurement was taken somewhere other than this repository it
says so.

BDL-070 Release A. `architecture-layers` decides whether `main` is mergeable here and in every
project that copied this rules file, and a green run said nothing about how much of the graph it
had looked at — 16 of 365 live `depends_on` edges on this repository, measured 2026-09-13 over a
warm full rebuild of the index, because the rule reads a node's OWN layer tags. Release A makes
that number visible on every surface that reports a lint result. **It changes no verdict**:
inheritance has not shipped, the rule still decides on own tags, and `beadloom-ku26` makes that
move in the release that announces it.

### Upgrade note — one action, and only if you already have an index

Run `beadloom reindex --full` once after upgrading.

An index built before this release keeps **API routes attributed to the wrong node**. A node
whose declared source is a string prefix of a sibling's — `src/ledger/` against
`src/ledger_archive/` — collected the sibling's routes, and a node whose source was empty or
null collected every route in the project. The rule is fixed, and the route store is
authoritative now, so a node that holds no route loses the key on the next reindex that runs the
route step. That step runs on a full reindex, and on an incremental one only when some file
changed: an incremental `reindex` with nothing changed returns before it. So an adopter who
upgrades and changes nothing reads correct code and a stale index — `beadloom ctx`,
`beadloom docs polish` and the MCP `generate_docs` tool keep handing an agent routes from a
different package until a file of that node changes or the full reindex runs.

Nothing else here asks an adopter to do anything. The new Gate leg skips unless it is declared,
and the new report the graph loader emits is a report and not a refusal.

Nothing in BDL-070 Release A asks an adopter to do anything either, and one thing they may SEE is
worth naming. The architecture view reads the layer declaration from the index; a project that
carries `layer-*` tags and declares no layer rule now renders no lanes where it rendered four. It
is the only adopter-visible change of rendered output in Release A. On this repository nothing
moves, because this repository declares the rule — which is exactly why it would not be noticed.
The view logs the case at INFO when it happens, with the number of tagged nodes. The fix is to
declare the layer rule whose tags the graph already carries; the lanes were being drawn from a
table written inside the view, and a picture drawn from a table nobody declared is a picture of
Beadloom's assumptions rather than of the project.

### Added

- **`beadloom version-surface` — every place this project states its own version, derived, with
  the instrument that checks each.** Cutting 4.0.0 met the defect this command answers
  (BDL-UX #281): the list of nine places was written by hand and was wrong by two, and two of
  the nine were checked by nothing. The report names the source of truth and how it was derived,
  each place with its checking instrument, the places **no** instrument reaches with the reason
  each is outside every population, the instruments with the population each holds, and the
  files the sweep read. Exit 0 when a version was derived, including when places are checked by
  nothing; exit 2 when no version could be derived, with the reason on standard output and under
  `unresolved` in `--json`.

  Measured on this repository, 2026-09-12, against `4.0.0`: source of truth
  `src/beadloom/__init__.py:6`, through `pyproject.toml`'s `[tool.hatch.version]` path;
  **10 places in 8 files checked** by five instruments; **58 places in 25 files checked by
  nothing**, each carrying why — outside the docs audit's scan globs, inside a fenced block its
  false-positive filter removed, under `testpaths` but not inside an assert; 1 432 files read,
  and what it did not read counted by suffix.

  **The sweep is by the current literal.** A place that already states an older version is
  invisible to it, so it answers "where will the next bump have to reach" and not "what has gone
  stale" — run it before the bump. Which places have a checker is the other half of that answer,
  and is what the report is for.

- **A `readme-pair` leg in `beadloom ci`, and a `document_pairs:` key that switches it on.** Two
  documents saying the same thing in two languages had nothing holding them together: on
  2026-09-10 this repository's `README.ru.md` carried a paragraph the English file had folded
  into its neighbour, and both files read correctly on their own, which is what makes the class
  invisible to reading. The leg compares a pair by **shape** and never by text — the sequence of
  blocks each document is built from (`heading`, `paragraph`, `code`, `list`, `table`), the
  heading levels, and the row counts of the lists and the tables — because a text comparison over
  a translation reports every line and is therefore a check somebody switches off.

  ```yaml
  # .beadloom/config.yml
  document_pairs:
    - source: README.ru.md
      follower: README.md
  ```

  **A project that declares nothing is not judged**, so no adopter's Gate changes verdict on
  upgrade: the leg skips and prints the reason. Findings are `unpaired-block`, `block-kind` and
  `row-count`. Measured on this repository: `readme-pair PASS: 1 pair(s) held, 109 block(s)
  compared, 0 finding(s)`.

- **A duplicate `ref_id` under `.beadloom/_graph/` is reported instead of being silently
  reduced.** Two nodes sharing one `ref_id` were collapsed into one by whichever reader keyed a
  dictionary first, and the loss was reported by nothing — not `status`, not `doctor`, not
  `beadloom ci`, which exited 0 over the smaller graph (BDL-UX #214). The reduction has one body
  now, `graph.unique_by_ref_id(nodes) -> (kept, duplicates)`, with `DuplicateRefId` and
  `NodeOrigin` beside it; all three are exported from `beadloom.graph`, so a reader that reduces
  by `ref_id` goes through it rather than keying a dictionary of its own. `GraphDiff` gains
  `duplicates` and `diff_to_dict` a `duplicates` key, and `beadloom diff` prints the findings
  before its header on the changed and the unchanged path. **`has_changes` is deliberately
  unaffected**, so no exit code moves because a report was added.

- **`beadloom impact --section` writes a sixth column, `Owns unread`, and `--json` an
  `unread_ownership` field.** An axis row named a node and said nothing about what that node owns
  beyond the Python this derivation reads. Three nodes of this epic were ruled out of scope as
  blast radius and all three turned out to be work sites; one of them, `onboarding`, was
  invisible, because the change it needed lived in the `.md.txt` templates it owns (BDL-UX #284).
  A row now carries the number of files the node owns and the derivation did not read, with the
  first of them named — `49 — src/beadloom/onboarding/templates/agentic_flow/CLAUDE.md.txt` on
  this repository — or `none`, or `unknown — no index`. The same fact is a
  `node-owns-unread-files` entry in `unresolved`.

  **It does not say the change reaches those files.** Whether a function reads a template is a
  runtime fact, and inferring it from string literals would be a confident guess. The row says
  the node owns surface the answer is blind to, which is what a person needs before reading a
  quiet row as "not changed".

- **`architecture-layers` states the population it judged, on every surface that reports a lint
  result** (BDL-070 Release A). One finding per layer rule, `layer_population`, carrying what
  the rule's own tags reach beside what `part_of` inheritance would reach: 16 of 365 live
  `depends_on` edges judged on this repository, against 357 inheritance would reach. It is a
  finding rather than a clause in a summary line because `tui/data_providers.py` and
  `application/debt_report/collect.py` call the evaluators directly and never see a
  `LintResult`. `beadloom lint` states it in each format's own idiom: a clause on the rich
  summary line, GREEN and RED alike; `summary.layer_populations[]` under `--format json`,
  additive, with every existing key unmoved; a leading `::notice::` under `--format github`, a
  notice and not a warning because the fraction is not a finding against anyone's code; and a
  leading `# layer_population:…` line in porcelain, behind the `# ` marker `scope-check` already
  uses. Five surfaces outside that command state it too: the Gate's lint step, `prime`'s
  `Health:` line and `health.layer_populations`, the debt report, the MCP `lint` summary, and
  the TUI's lint panel. Every one that prints the clause as prose builds it from
  `layer_reach.population_phrase` rather than from a string of its own, so the wording cannot
  drift between them. The finding is silent at full reach and when the rule is handed no edge of
  its kind, while the clause is printed at full reach anyway: a finding is triaged in every
  project, and a clause on a line already being read costs nothing.

- **A layer the declaration names and no node is in is reported** (BDL-070 Release A).
  `validate_rules` had no `LayerRule` case, because a layer rule names tags rather than `ref_id`s.
  One predicate now answers both the loader's warning and a `warn` finding from the evaluator, and
  it stands down when fewer than two layers are populated, because rule liveness already names
  that case.

- **`exempt:` on a layer rule, and the bookkeeping that keeps an exemption honest** (BDL-070 B2).
  An entry carries `from`, `to`, `reason` and `until`, all four required; an entry omitting one,
  or matching every edge with `*`/`*`, is a rules-load `ValueError`. Matching is by `ref_id` on
  both ends and by direction. The entries are read in this release only to report one that is DEAD
  (excuses nothing) or EXPIRED (past its own deadline while still excusing), both at `warn`: the
  finding for an un-excused same-layer crossing arrives with the predicate that refuses one.

### Fixed

- **A virgin `init` no longer leaves the Gate red** (BDL-UX #282). On a two-package `src/`
  project, `beadloom init --yes --mode bootstrap` exited 0 and the next `beadloom ci` exited 1
  with `sync-check FAIL: 4 stale doc(s)`, `missing modules`: the skeleton `init` writes named no
  module, while the modules were already in the index the same command had just built. A skeleton
  for a node whose source is a directory now carries a `## Modules` section listing the Python
  files directly inside it, and a `## Public API` table whenever the node's source holds a public
  symbol — read from the code on disk, so `init --yes` and `beadloom docs generate` write the
  table the wizard already wrote. The table's population for a directory source is the files
  under it, walked, rather than every indexed path that starts with the source string, so a node
  outside the configured `scan_paths` gets a table where the index gave it none.

  Measured on a `myapp` project holding `src/ledger/` and `src/billing/`, built for the run and
  existing in no repository, with a wheel built from this branch installed into an interpreter of
  its own: `init --yes --mode bootstrap` exit 0 with `Graph: 3 nodes`, then `beadloom ci` exit 0
  over `6 pair(s) fresh`. The published 4.0.0 wheel on the same project: `init` exit 0, `ci`
  exit 1, `6 stale doc(s)`, `missing modules`. **A document that already exists is never
  rewritten**, and no rule requires the new sections, so no existing Gate verdict moves on
  upgrade.

- **A remediation that is printed can be followed** (BDL-UX #282's other half). The Gate answered
  every stale pair with "run `beadloom sync-update <ref>`". For `missing_modules` that command
  exits 0, reports the pairs it re-attested and leaves the verdict where it was, because
  attesting re-baselines hashes while `missing_modules` is a claim about content — an adopter
  following the printed instruction was told it had succeeded and stayed red. The remediation is
  now chosen by `doc_sync.engine.attestation_clears`: a reason inside the allow-list
  (`hash_changed`, `hash_changed_since_head`, `symbols_changed`) still says re-attest, and a
  reason outside it is told what does clear it. `beadloom sync-update --yes` reports what it did
  NOT clear — `Still stale after this run: N pair(s)`, one line per pair with its reason — rather
  than reporting only what it attested. The `install-hooks` templates derive the same line, which
  reaches an adopter on the next `beadloom install-hooks`.

- **The node holding an adopter's source is no longer dropped, and the Gate was green because of
  the loss** (BDL-UX #214). On the ordinary single-package layout, where the package is named
  after the project, the root node and the package node were both written under `<project>` and
  the second replaced the first: `init` reported `Graph: 2 nodes` and `beadloom status` counted
  `Nodes: 1`. The green was produced by the loss — `domain-needs-parent` reported that its
  pattern `matches none of the 1 nodes in the graph … counted as evaluated but checks nothing`.
  Both node writers allocate through one `RefIdAllocator` now, and the package node is written
  under `<project>-<kind>`. Measured on a `myapp` project holding `src/myapp/`, with a wheel
  built from this branch: `init` reports `Graph: 2 nodes` and `beadloom status` counts
  `Nodes: 2`; the published 4.0.0 wheel reports the same 2 and counts 1. This changes what
  `init` WRITES; a graph bootstrapped by an earlier version is not rewritten.

- **Four ways of misdeclaring `issue_log:` reached the same verdict as declaring none**
  (BDL-UX #270). `issue_log:` and `document_pairs:` are read through one component now,
  `doc_sync.declarations`, with four states: absent, empty, present, unreadable. What tells
  "declared nothing" from "declared badly" is a count and not an adverb — a leg that could not
  use a declaration says `N entr(ies) declared, M unusable`, names the entry and the key it is
  missing, and **blocks**, because a project that opted in and whose check silently did not run
  is the false green this work is named for. A config that could not be *read* is neither case:
  the leg skips, warns, and says that whether the project declares the block is unknown.
  `beadloom issue-number allocate` refuses at exit 2 with the same refusal; `beadloom
  issue-number check` reports the unknown at exit 0 instead of printing `No duplicate, unwritten
  or unclaimed number.` over a log it never opened.

  **Known limit, filed as BDL-UX #287:** on the `beadloom ci` path that answer is not reached. A
  `.beadloom/config.yml` that cannot be read raises out of `resolve_scan_paths` during the
  reindex step, before any leg runs, and the user sees a traceback at exit 1 rather than a
  verdict. Three shapes were reproduced: YAML that does not parse, a document whose top level is
  a list, and a file that is not UTF-8.

- **`docs polish` and the git-activity map match a node's source by path component.** The rule
  "a file lies under a node's source" was implemented three times independently, two of them
  right and one wrong, so `src/ledger/` took `src/ledger_archive/`'s symbols — and `docs polish`
  is what an AI agent is told to describe a node from, so the agent writing `ledger`'s
  documentation was handed a function from a different package. There is one body now,
  `infrastructure.node_source.NodeSource`, called by all three sites. A source written with
  surrounding whitespace or with a leading `./` matches; a null source yields nothing rather than
  raising. The API-route half of the same defect is what the upgrade note above is about.

- **`beadloom waves` compares a plan against the beads already in progress under its work item**
  (BDL-UX #283). A bead in progress is not ready, so a running bead was compared against nothing
  and the plan printed `0 serialisation(s)` beside it — a coordinator that trusted that answer
  launched two agents into a pair that had to be serialised. The first line carries the
  comparison now, `N against N running bead(s)`, and a conflict with running work is printed
  apart from the plan's own serialisations, because it does not order the plan's waves: it holds
  a planned bead back until the running one lands. An in-progress bead the tracker could not show
  is a finding, `running_not_compared`, rather than a silence; `--json` carries the same facts
  under `running`.

### Changed

- **A stale count says `pair(s)`, because a pair is a document AND a code file.** One
  `sync_state` row is one pair, so three code files in a package give three stale pairs over one
  README — and `4 stale doc(s)` over two documents was a wrong noun on a right number. Nineteen
  surfaces read that table under four different populations, and all four were called "stale
  docs". The count and the word for it are produced together now, by
  `infrastructure.repository.StaleCount`, and a population that is not pairs is a differently
  named function rather than an argument to the same one. Nine surfaces print the new spelling:

  1. `beadloom ci` — the `sync-check` step's summary, `N stale pair(s)`.
  2. `beadloom sync-check` — every stale, missing and untracked line names its pair,
     `<doc> <-> <code>`. `--json` always distinguished two pairs over one document by
     `code_path`; the text line dropped that field, so two different pairs rendered identically.
  3. `beadloom sync-check --report` — the heading `### Stale Documents` is `### Stale Pairs`.
  4. `beadloom ctx` — the heading `## Stale Docs` is `## Stale Pairs`.
  5. `beadloom why` — the impact row `Stale docs:` is `Stale pairs:`, in text and in rich.
  6. `beadloom prime` — the health line, the `## Stale Pairs` heading, the cut note, and each
     line now naming the pair's code file: `- <doc> <-> <code> (<ref>)`.
  7. The MCP `get_status` tool description — "stale pair count".
  8. The TUI — the status bar, and the `s` key's notification and last action.
  9. The site dashboard — the stale alert message, and the docs status card
     (`N stale of M tracked pair(s)`).

  **No machine-readable contract moved.** `sync-check --json` and `--porcelain`, `prime --json`,
  the MCP `prime` tool and `why`'s JSON key `stale_count` are unchanged, each pinned by a test.
  One Python caller has to move: `context_oracle.why.ImpactSummary.stale_count: int` is now
  `ImpactSummary.stale: StaleCount`, read as `.stale.count`.

- **`beadloom issue-number check --json` widens `declared` from `bool` to `bool | null`.** `null`
  is the state where the config could not be read, and `undetermined` is carried beside it. A
  consumer testing `payload["declared"] is False` takes neither branch now instead of the wrong
  one: `false` there was a false statement in a machine payload, and a sibling key contradicting
  it would not have removed it. `entries_declared` and `refusals` are carried on both the pair
  report and the issue-number report.

- **`lint --fail-on-warn` no longer exits 1 on a layer rule's population or declaration
  statement** (BDL-070 Release A). Both report how far a rule reached rather than anything it
  found wrong, and both appear on a graph nobody changed, so a pipeline running the flag would
  have turned red on upgrade for a message that cannot be acted on in the run that reddened.
  Measured on a fixture with two tagged edges and one untagged, clean under every rule it
  declares: the flag exits 0 on the code before Release A and would have exited 1 on the code
  after it. Every other warning still exits 1, and so does an advisory emitted at `error`, so
  the flag stays a superset of `--strict` rather than reading softer than it on the same run. A
  pipeline that wants the advisories to block reads the `layer_population` and
  `layer_declaration` records out of `--format json`.

### Removed

- **`load_rules_with_tags`, and with it the reading of a v3 rules file's top-level `tags:`
  block** (BDL-070 Release A). Nothing ever applied the block — an AST scan over every module
  under `src/` found no production reader of the function that parsed it — and a node's own
  `tags:` already declares its tags, so the parser went rather than the block alone. A file
  still carrying the block loads unchanged, and the block assigns nothing.

- **`resolve_document_pairs` and `resolve_issue_log`.** Each returned only the USABLE part of a
  declaration, which is the shape that tells a project which mistyped one key that it declared
  nothing. Callers read `read_pair_declaration(...)` and `read_log_declaration(...)`, which carry
  the refusals beside the entries. There is deliberately no replacement that returns the usable
  entries alone.

- **The TUI's `NodeDetail` widget** (`src/beadloom/tui/widgets/node_detail.py`). Measured: no
  module under `src/` imported it; the live widget is `NodeDetailPanel`, which the explorer
  screen mounts and which this change does not touch.

## [4.0.0] - 2026-09-10

### Added

- **Nine new top-level commands, from BDL-068.** The epic added them one slice at a time and
  this section recorded none of them until its last slice, so they are listed here together
  rather than under the release each landed in. The first three are already on `main` via
  PR #59; this is an omission being repaired epic-wide, not a regression of the final slice.

  - `beadloom impact <ref-id>` -- who else writes a node, who else calls it, and how many
    branches it has (S1).
  - `beadloom scope-check` -- whether a commit stays inside the axes its work item declared (S1).
  - `beadloom axes <work-item>` -- a work item's `## Axes` section read back: what it declares
    and the refs it names (S1).
  - `beadloom rooms` -- the room a run is in and the rooms the project declares, derived from
    packaging metadata and CI workflows rather than a checklist (S2/S3).
  - `beadloom mutation` -- the mutation score a run produced over the declared scope; the scope
    findings alone were already a `config-check` leg, and the SCORE needs counters a runner
    wrote (S2/S3).
  - `beadloom typed-surface` -- the surface the project declares typed, derived from its own
    type-checker configuration (S4).
  - `beadloom bd-calls` -- every place the project reaches `bd`, and what each call form assumes
    about the answer it gets back (S5).
  - `beadloom clean-room <bead-id>` -- a room built from `HEAD` plus the files named, taking its
    directory from the bead so two agents of one wave cannot be handed the same one (S6).
  - `beadloom issue-number` -- an issue-log number allocated by exclusive create rather than read
    off the end of a shared file, plus three legs over the numbers already taken (S6).

- **`beadloom waves --parent <bead-id>`.** Wave membership derived from the tracker rather than
  typed out: the parent-child closure plus one dependency step. Measured on this epic's own S6,
  where the ids were hand-listed across fifteen waves -- all fifteen were subsets of what
  `--parent` derives, and three beads were dropped for eleven waves while sitting in
  `bd ready` the whole time. `parent` alone is not enough and that is why the dependency step
  is in the rule: it finds one of those three.

- **One node per file under `.beadloom/_graph/`, and `graph-layout.yml` reporting how far a
  project is from it.** A graph held in one file is written by every bead that adds, renames or
  moves a node -- 7 of the 8 commits that touched this project's graph on one branch. One file
  per node removes the collision instead of detecting it. **This is not breaking and needs no
  action.** `beadloom init` still writes a single `services.yml`, a single-file graph stays
  valid, and the module reports the number rather than refusing the layout
  (`onboarding/graph_layout.py`). This repository moved to 104 files; an adopter who does
  nothing is unaffected.

- **Two new `beadloom ci` legs, neither of which can turn a green project red on upgrade.**
  `scope-check` compares a branch against the axes its work item declares -- its findings carry
  severity `warning`, and it returns *skipped* when nothing the branch changed belongs to a
  node, rather than passing over an empty population. `issue-log` checks the numbers already
  taken in a declared issue log, and returns *skipped* unless an `issue_log:` block is declared.
  Both are opt-in in effect; the verdict names them as skipped so the skip is visible.

### Removed

- **The vendored role snapshot, and the function that refreshed it** (BDL-UX #177's last leg).
  `src/beadloom/onboarding/templates/agentic_flow/agents/*.md.txt` — five assets, 97 KB — were
  a byte-snapshot of THIS repository's live `.claude/agents/`, refreshed by
  `agentic_flow_setup.sync_agentic_flow()` and asserted byte-identical by two tests. Both are
  gone, along with `vendored_flow_root()`, `_vendored_asset()` and `_scaffold_vendored()`.

  BDL-061 S3 removed this shape for `CLAUDE.md` and the slash commands and left it standing for
  the roles. It was harmless only while this repository declared no `.beadloom/flow/roles/`
  fragment, because the snapshot then happened to equal the pure shipped composition; a
  fragment added here would have been written into the package by the next refresh and shipped
  to every adopter, silently and byte-identically to what the tests asserted. Measured on this
  tree: `sync_agentic_flow()` had no production caller — a grep over `src/` found only its own
  module — so the snapshot was kept current by a manual step nobody was reminded of.

  **No function in `agentic_flow_setup` writes package data now.** That is what makes the
  reversal structural for every artifact the command writes, rather than a convention: there is
  nothing left to run that could carry a local file outward.

### Changed

- **The scaffold's role path composes instead of copying.** `scaffold(include_agents=True)`
  now writes `compose_all_roles(config, project_root)` through `_scaffold_composed()`, the same
  function, manifest recording and hand-edit policy the slash commands use, so a hand-edited
  role file on that path is preserved and reported with the project-layer path the edit belongs
  in instead of being skipped without a remedy. The path is reached from
  `config_sync.refresh_agentic_flow_files()`, which passes `include_agents=not has_flow` — so
  `config-check --fix` on a repository that adopted the flow before `.beadloom/flow.yml`
  existed is what it serves.

  This has a consequence for adopters that needed no snapshot to appear: those bodies were ONE
  composition, this project's `ddd` and `python`, so a project whose flow declared anything else
  received role protocols for an architecture it does not use. It now receives its own.

- **`config-check` compares role files against a composition on every path.** The branch for a
  repository with no `.beadloom/flow.yml` used to byte-compare each `.claude/agents/*.md`
  against the snapshot and report *drifted from the shipped template* with `fixable=False`,
  under a remediation telling the adopter to adopt a `flow.yml`. It now runs through the same
  `_state_drift` projection every other artifact kind reads.

  One narrowing, in the reporting direction and stated rather than hidden: `_adapter_states()`
  offered the snapshot as a second `alternate` beside the shipped-only composition, for a
  repository scaffolded before it declared a `flow.yml`. That case is covered at the write end
  now, because the scaffold path records a digest. A repository scaffolded by a Beadloom older
  than this change, whose `flow.yml` then declares an architecture or stack other than
  `ddd`/`python`, reads `unverified` on its role files instead of clean — reported and left
  exactly as it is, never rewritten.

- **`beadloom guard --liveness --json` emits an object where it emitted a list.** The payload is
  now `{"surface": {...}, "guards": [...]}`; it was the `guards` array alone. The new `surface`
  key carries the binding's enforcement surface -- what the guard is actually wired to, read
  from the harness settings -- because a liveness report that lists guards without saying what
  invokes them cannot distinguish a guard nothing matched from a guard nothing is bound to.
  **This is a breaking change for anything parsing that JSON**; a consumer reading the top-level
  array now reads a mapping.

- **`guard` has a sixth outcome, `unresolved`, and `--json` can emit it.** The enum went from
  five members to six (`application/guards/models.py`). It is the same change as the exit-code
  remap recorded under Fixed, seen from the other side: a case that previously reported
  `error` now reports `unresolved`. **A consumer that matches exhaustively on `outcome` breaks
  on a value that did not exist**, and one that treats `error` as "the guard could not evaluate
  itself" now sees that case under a different name.

### Security

- **`.beadloom/guard-firings.jsonl` no longer stores the command line a shell edit ran.** The
  record held the model-supplied command verbatim, capped at 2 000 characters, in plaintext
  inside the project directory. Measured on this repository before the change: **1 927 command
  lines across 1 999 firings**, 895 481 characters of one session's shell history -- and the
  ignore block Beadloom ships told adopters "a team that wants the audit trail deletes this
  line, once", so the file was written to be committed.

  The line is now reduced to the facts the guard reasons about *before* it is admitted to the
  evaluation context, by `shell_command_context()`: `command_name` (the program -- `sed`, `git`,
  `python3`), `command_writes` (the paths the command was seen to write, a lower bound, one per
  line) and `command_unreadable` (why a line could not be tokenized at all, when it could not).
  `command` remains the spelling a **caller** may supply -- `--context command=...` on the
  command line, `tool_input.command` in a harness event -- and is replaced before anything
  downstream sees it. No verdict and no firing record carries the line itself.

  **This changes the shape of an on-disk record.** Anything reading `guard-firings.jsonl` for a
  `command` key finds none. Existing records written by an earlier version keep their command
  lines until the cap rotates them out; a project that wants them gone sooner can delete the
  file, which costs only the firing history.

### Fixed

- **A guard that cannot evaluate itself no longer blocks the write that would repair it**
  (BDL-UX #254). `beadloom guard` now has a sixth outcome, `unresolved`, and the two outcomes
  that mean "the guard did not answer" are told apart by what it could not answer ABOUT.
  `error` is a target the guard refuses to interpret — an undecodable hook payload, a malformed
  path — where the guard ran and genuinely does not know which file is being written; it still
  exits 2 and still stops that edit. `unresolved` is an inability the guard has about itself —
  its own code will not import, `.beadloom/flow.yml` will not parse, a guard name is not
  registered, the command line could not be used, no project could be located, the evaluation
  crashed, exited or was interrupted — and it **warns and permits**: exit 1 through a `--hook`
  harness, exit 3 from a shell.

  **This is a behaviour change for anyone reading the guard's exit code.** The whole
  self-inability class previously exited 2 through a harness, and its crash and no-project
  members exited 2 from a shell as well.

  The reason is a measurement rather than a position: every repair for that class is a **file
  write**, and the guard is bound to every tool that makes one — `Bash` included since BDL-UX
  #170 was closed. Hit live in this project's own S5 slice, when `git mv` left a package
  without its `__init__.py` and the module the tracker probe imports became unimportable:
  `Bash`, `Write` and `Edit` all returned the same `ImportError` at the blocking code, `Read`
  was the only tool outside the surface, and the remediation printed on every attempt read "fix
  the reported error, then re-run" — the write that verdict had just disabled. It was cleared
  by typing a heredoc in a shell outside the session, because nothing inside one could. A gate
  that blocks on its own inability is not strict, it is unavailable.

  **Permitting is not passing.** The outcome is named on stderr, carries a line stating that
  the edit was not checked and was allowed through, is written to `guard-firings.jsonl`, and
  does not clear `never-fired` in `beadloom guard --liveness` — so a guard nothing can run
  keeps reading as a dead gate. The enforcement surface was **not** narrowed: `EDIT_MATCHER` is
  still `Edit|Write|MultiEdit|NotebookEdit|Bash`.

  The emitted hook adapter (`.claude/hooks/beadloom-guard.sh`) changes with it: its comment now
  enumerates the three codes an invocation through it can return and what each means for the
  edit. Re-run `beadloom setup-agentic-flow` to pick it up.

- **`beadloom init` no longer reports success over a graph that fails the rules it just
  wrote** (BDL-UX #192). Every entry point that writes a file under `.beadloom/_graph/` —
  `--yes` in any mode, `--bootstrap`, `--import` and the default interactive wizard — now
  re-indexes and then runs the Gate's own lint step (`application.gate.lint_step`, the same
  object `beadloom ci` runs, so the two verdicts cannot drift). When the step does not pass,
  `init` withdraws the completion it has already printed, names each error-severity rule with
  its node and the graph file that node was written into, and exits 1. The scaffold is left on
  disk: the exit code reports the state, it does not withdraw the graph. **This is a
  behaviour change for anyone scripting `beadloom init`** — a run that used to exit 0 over a
  failing scaffold now exits 1, which is the point, since the next command was `beadloom ci`
  and it was red.

  Measured on projects that are not this one, across all four entry points and all three
  modes (`bootstrap`, `import`, `both`) — eight (entry point x mode) cells, derived from
  `init`'s own source rather than listed by hand. The original report was a virgin
  `beadloom init --yes --mode bootstrap` on a TypeScript service: rc 0 and `Graph: 2 nodes,
  0 edges`, then `beadloom lint --strict` rc 1 and `beadloom ci` rc 1 on
  `domain-needs-parent`, a rule that same run had written one step earlier.

- **The bootstrap writes no domain without a `part_of` edge.** That was #192's instance: the
  classifier produced a `domain` node and no edges at all while `generate_rules` wrote
  `domain-needs-parent` beside it. Both writers of graph nodes — `bootstrap_project` and
  `import_docs` — now share one post-condition and one function that computes the edges it is
  short of, so a branch that forgets the edge is closed whether or not anyone remembers the
  branch exists.

- **The failure report says whose failure it is.** The two halves of its headline are chosen
  from two facts about the tree, read at the grain each is decided at: whether this run wrote
  the failing NODE, and whether this run wrote the `rules.yml` FILE. Only the corner where
  both are this run's calls the result a defect in Beadloom's bootstrap and asks for a bug
  report; the other three name what was already in `.beadloom/_graph/` and ask for nothing.
  Each rule line names the graph file its node came from, so the advice points at the file
  that holds the node rather than at `services.yml` by habit.

- **A `.beadloom/_graph/rules.yml` the loader refuses is reported as the loader's complaint**,
  not as a rule named `lint`, and the report states that no rule was evaluated — so the graph
  is unchecked rather than wrong.

- **`init --yes --mode both` no longer judges a graph it has not finished writing.** The
  reindex sat inside the bootstrap block, so the import step wrote `imported.yml` after it and
  the verdict read a stale index. The reindex now runs after every block that writes a graph
  file. `--import` re-indexes what it wrote instead of telling you to do it by hand.

- **`init --bootstrap` and the wizard now leave the same tree.** `--bootstrap` passed its own
  node list to the doc-skeleton writer, so on a project that already carried a graph file it
  wrote skeletons for the bootstrap's nodes alone; the parameter is gone and every caller
  reads the tree.

- **One skip policy for every reader of `.beadloom/_graph/` that `init`'s own modules hold**
  (`onboarding/graph_files.py::each_graph_file`): a name that is not a graph file's, a file
  that will not read or parse, and a file that parses to anything other than a mapping are all
  skipped, so a caller may read `data["nodes"]` without asking again whether it can. There
  were four bodies with four policies, two of them with no guard at all.

### Known limitations

- **A graph file `init` cannot handle still ends the command in a Python traceback**
  (BDL-UX #220, open). The consolidation above covers the readers under `onboarding/`; the
  readers `init` reaches in other domains keep their own answers. Measured over `init`'s eight
  cells crossed with three shapes of a hand-edited `.beadloom/_graph/legacy.yml` — a file that
  does not parse, a file whose top level is a list, and a file carrying an unquoted date — 24
  runs, of which the 15 that reach the file traceback: `--bootstrap`, `--import` and all three
  wizard modes, on every shape. The frames are
  `application/reindex/indexing.py::read_declared_docs` and `graph/loader.py::load_graph`.
  `--yes` reaches none of them, and not because a guard works: it returns `skipped` when
  `.beadloom/` already exists, and `--force` deletes the directory first. The measurement is
  pinned by a test that fails the day it is closed, so this cannot be read as fixed.

- **`init` writes two nodes with the same `ref_id` on the classic Python `src/<project>/`
  layout** (BDL-UX #214, open), where the root and the domain are handed the same name. The
  loader keeps one of the two and `domain-needs-parent` goes inert rather than red, so the
  verdict above does not catch it. The fix is a unique `ref_id`, not an edge.

## [3.0.2] - 2026-08-27

**A check whose population was smaller than the fact's, printing the word a complete check prints.**
3.0.1 was released for one reason: the package description on the PyPI page still read the 1.x
sentence. It shipped, the page was correct, and `beadloom --help` still said
`Beadloom - Context Oracle + Doc Sync Engine.` The description was written in four places, BDL-062
`.4` corrected two, and `tests/test_package_description.py` compared **exactly those two**. Nothing
was wrong with what it checked. What was wrong is that it read a smaller population than the fact
had and reported in a shape indistinguishable from having read all of it — the class BDL-062
existed to close, in the release about closing it (BDL-UX #211).

Swept at this release rather than taken on report: the retired sentence stood in **five** live
surfaces, not four. The fifth is this repository's own `.beadloom/README.md`, which `init` had
scaffolded from the same template that carried it.

### Fixed

- **`beadloom --help` states the current description.** The Click group's docstring was a third
  hand-written copy. It is now `help=` derived from the package docstring, so the copy cannot drift
  because it no longer exists. Measured on the published wheel before the change: `importlib.
  metadata` carried the current sentence while line 3 of `--help` carried the 1.x one.

- **The scaffold template no longer states Beadloom's prose at all** — the copy that mattered most,
  because it propagates. `beadloom init` writes `.beadloom/README.md` into the adopter's repository,
  so a sentence written into the template goes stale in every project that ever ran the command.
  Two values are now placeholders the generator fills from the surface that defines them:
  `{{beadloom_description}}` from the package docstring, and `{{mcp_tool_list}}` from
  `MCP_TOOL_CATALOG`. **An adopter who ran `init` on 3.0.0 or 3.0.1 has the stale text in their own
  repository**; `.beadloom/README.md` is written once and never overwritten, so it must be deleted
  and regenerated (`beadloom docs generate`) or edited by hand.

- **The scaffold named 8 of the 18 MCP tools as though that were the list.** Missing:
  `bead_context`, `checkpoint`, `complete_bead`, `diff`, `get_debt_report`, `get_status`, `lint`,
  `prime`, `task_init`, `why`. None of the eight it named was wrong, which is why it read as a list
  rather than as a subset — and it states no number, so the documentation audit's `mcp_tool_count`
  could never have seen it. It is now rendered from the catalogue.

- **Three further staleness items in the same scaffold**, found by reading it end to end because
  nobody had this cycle: the `Directory Contents` tree omitted `AGENTS.md`, which `init` writes and
  which is the file an AI agent reads first; `Essential Commands` omitted `beadloom prime` and
  `beadloom ci`, the two commands the product now leads with; and `AaC Lint` was described as
  enforcing boundaries "via deny/require rules", the 1.x vocabulary, against 12 authoring keys
  today.

### Changed

- **The description check sweeps instead of naming copies.** Three checks with three different
  failures, and the denominator is stated in each message: **372 files swept** across `src/`,
  `docs/`, `.beadloom/`, both READMEs and the manifest.
  1. No shipped surface states a retired description. This is the check whose absence let 3.0.1
     ship; measured, it goes red on the exact commit that missed the three copies.
  2. Every occurrence of the current description agrees with the manifest, matched across line
     breaks and case-insensitively — a line-based, case-sensitive sweep found 1 of the 5 copies,
     including missing one `.4` had already corrected, and a check that cannot see a correct copy
     cannot see an incorrect one either.
  3. **The population is recorded rather than assumed.** The number of live copies is asserted, so
     adding one is a deliberate act that updates the record. Modelled on `sync-check`'s
     "declared surface grew" line, for the same reason. Verified by adding a sixth copy stating the
     **correct** sentence: the check goes red and names the count.

  `.4` wrote a retired-phrase blocklist here and deleted it, correctly — the phrase it guarded
  (`Doc Sync v2 Engine`) lived in the graph root summary and never in a guarded copy, so it could
  not have fired on what it guarded. That reasoning does not carry to this sweep, and the
  difference is measured rather than argued: `Context Oracle + Doc Sync Engine` **was** in the
  guarded copies.

### Known limitations

The six named in 3.0.1 stand unchanged — **#209** (a non-English document yields no facts and is
counted as scanned), **#205** (a correct number binding to a fact that computes something else),
**#206** (SPEC files excluded from the audit outright), **#210** (`active-sync` resolves no row
whose bead id is a Markdown code span), **#194** (`bd merge-slot` is not an exclusion primitive)
and **#192** (a virgin `beadloom init --yes` leaves `beadloom ci` red). One is added:

- **The sweep guards a sentence, not a claim.** It reports a description the product has retired
  and it holds every copy of the current one to the manifest, so a copy that drifts or a phrase
  that was banned is caught. It cannot tell whether the current sentence is *true of the product* —
  that judgement has no test, it belongs to a reader at release time, and `CONTRIBUTING.md`'s
  release process is where it is asked for. Measured, so the limit is not theoretical: setting the
  manifest and the package docstring to `A cloud-hosted spreadsheet for tracking invoices` and
  regenerating the scaffolded `.beadloom/README.md` leaves **all 7** checks in this release green.
  The regeneration is part of the measurement rather than a detail — without it the population
  check goes red, so a false sentence is caught only for as long as one copy has not caught up.

## [3.0.1] - 2026-08-27

**A patch that grew past its scope, and says so.** BDL-062 set out to close one gap — the graph's
own metadata was the last surface nothing checked — and found, on the way, that `beadloom docs
audit` had been reporting facts about *Beadloom* as facts about *the adopter's project* since the
audit existed. Three mechanisms ship, one defect every adopter had is fixed, and two behaviour
changes land that an upgrader has to know about before running the Gate. The version is a
**patch** because no interface moved: every command keeps its flags, every JSON key a 3.0.0
consumer parses is still emitted, and nothing an adopter wrote stops loading. What can change is
the *verdict* a graph gets, and both cases are stated below with their one-key opt-out.

The release exists because of the item that sounds smallest. The package description on the PyPI
project page still read `Context Oracle + Doc Sync Engine for AI-assisted development` — the 1.x
sentence, unchanged across three major releases, on the page that is the first thing anybody
reads. A metadata field is only published by publishing.

### Added

- **`graph_summary_facts` — a number or version stated in a node `summary` is checked against the
  fact the project computes.** A `summary` is the sentence every other surface quotes: `beadloom
  ctx`, `prime`, the generated site, the agent adapters. Until this rule nothing compared it
  against anything, and the measurement that opened the bead is the argument for it — on *this*
  repository the root node claimed `v1.5.0` against a computed `3.0.0` and `mcp-server` claimed
  `14 tools` against a catalogue of 18, both wrong across three major releases with no check going
  red. The rule owns neither the extraction nor the comparison: `DocScanner.scan_line` reads the
  claim and `compare_facts` judges it, so the version pattern, the keyword table, the clause-scoped
  proximity and the per-fact tolerances are the documentation audit's single answer rather than a
  second one. It takes no configuration keys and the loader rejects an unknown one. Four outcomes
  are counted apart: agrees, states no claim, disagrees (a finding at the rule's severity), and
  `unverifiable` — a claim naming a fact the project declined to compute, which reports the reason
  and names its node. Enable it with a `summary_facts: {}` block in `.beadloom/_graph/rules.yml`;
  `beadloom init` does not write it for you. Measured on this repository at release: of 84 node
  summaries, **2 state a checkable fact and both agree, 0 disagree, 0 are unverifiable and 82 state
  no number at all** — which is itself the fact worth knowing, and see **Changed** for what it now
  costs a graph where that last number is all 84.

- **`doc_area_coherence` — a node documents itself where the graph's own convention says it
  should.** The convention is **derived from the graph under test, never hardcoded**: the source
  root is found by descending while exactly one next segment is supported, the source area is the
  segment below it, and the documentation area is the segment at the depth where documentation
  paths name source areas. No directory literal appears anywhere in the rule, and an AST test fails
  the build if one is introduced — which is why it holds on a Feature-Sliced Design tree exactly as
  it holds on a Domain-Driven Design one, without either layout being named in the code. A graph
  with no dominant mapping is reported as having checked nothing rather than passed. `min_support`
  (default 2) exists because without it an area holding one documented node is unanimous at one
  observation, so a six-node graph would report a clean sweep having compared nothing; the loader
  rejects `threshold <= 0.5` and `min_support < 2`, both being configuration that reads as a rule
  and behaves as a silence. It ships `warn`, because a convention check that blocks an adopter's
  first run on their own house style is a rule they switch off. Measured on this repository at
  release: **79 placements compared under 8 dominant mappings, 3 rootless, 3 with no segment at the
  area depth, 0 outside the source root.**

- **`docs audit` reports three populations instead of one.** A declared fact is now *verified*,
  *not applicable to this project*, or *declared and unverified*, and each not-applicable fact
  carries the reason it could not be computed plus the `docs_audit.extra_facts` key that would let
  the project declare its own. `N mention(s) fresh` counts what the audit found and says nothing
  about the facts it found nothing for, which is how a report covering one fact of nine printed as
  a clean bill of health. The `--json` payload gains `verified_facts`, `not_applicable` and
  `summary.not_applicable_count`, and **every top-level key 3.0.0 emitted is still emitted** — a
  test pins the literal 3.0.0 key set, so a lost key fails rather than a changed shape passing.
  Measured on this repository: 9 facts declared, 5 verified, 0 not applicable.

### Fixed

- **`docs audit` declared two facts about Beadloom as facts about the audited project (BDL-062
  `.3`).** `_collect_mcp_tool_count(self, facts)` took no `project_root` at all, and
  `_collect_cli_command_count` counted the commands of the Click group in the *running* process. On
  any project that is not Beadloom, both answered anyway. Captured on the published 3.0.0 wheel in
  a fresh virtual environment, against a Python project created from scratch outside this
  repository and declaring itself `invoice-svc`:

  ```
  3.0.0   facts declared: 9   mcp_tool_count = 18  (source: MCP tool catalog)
                              cli_command_count = 43 (source: CLI)
  ```

  Both surfaces are now gated on identity — the project under audit must declare itself as the
  distribution whose surfaces this process can introspect, read from `pyproject.toml`,
  `package.json` or `Cargo.toml` with **no directory-name fallback**, because a clone in a
  directory called `beadloom` is not Beadloom. Verified on the same project with this release:

  ```
  3.0.1   facts declared: 7   mcp_tool_count, cli_command_count: absent from `facts`,
                              reported as NOT APPLICABLE with the identity clause and the
                              `docs_audit.extra_facts` key that would declare the project's own
  ```

  The denominator moved 9 → 7 and the report says so. On Beadloom itself the human output is
  byte-identical, because the not-applicable population is named only when it is non-empty.

- **`framework_count` is renamed `nodes_with_framework`, and its keywords now mean nodes rather
  than frameworks (BDL-UX #193).** The old name read "12 web frameworks the route extractor parses"
  as a claim about `COUNT(*)` of nodes declaring a test framework — two different quantities under
  one name. **A consumer reading `framework_count` out of the `docs audit --json` payload must read
  `nodes_with_framework` instead**; it is the one fact name that moved. Whether the fact keeps the
  count floor is decided by `scanner.is_count_fact()` rather than by the `_count` suffix, so the
  rename did not silently take it out of the floor.

- **A module docstring that described a function deleted the same morning (BDL-062 `.11`).**
  `graph/rules/doc_area.py` documented `_common_prefix`, which `_source_root` had replaced, while
  `docs/domains/graph/README.md` described the replacement correctly — the project's thesis
  inverted. A docstring lives inside the file whose hash defines its pair's freshness, so **a file
  is always fresh with respect to itself** and `sync-check` cannot see this class by construction.
  All 11 modules under `graph/rules/` were swept and the 32 symbols their docstrings name resolved;
  `tests/test_rules_docstring_references.py` now pins that.

- **A single misplaced node could veto the derived source root (BDL-062 `.9`).** `doc_area`'s first
  derivation took the longest common prefix of every node source, so one node outside the tree
  collapsed the root and the rule reported 7 false errors while comparing 0 and leaving 86 nodes
  unnamed. A threshold-based descent was tried first and discarded, and the reason is worth
  recording: at 0.60 a modal prefix of 6/10 is accepted, so the root deepens by one level and stops
  being a root. A root is the level *above* where the areas start, so the dial is `min_support`, not
  `threshold`.

### Changed

Two changes alter a verdict without altering an interface. Both are stated with the remedy.

- **`graph_summary_facts` ships at `error` severity, so a graph whose summaries state no checkable
  number goes red the first time it is enabled.** The rule is new, so nothing regresses — but a
  total stand-down is a blocking finding rather than a note, and that is deliberate: a summary
  contradicting the project it describes is wrong in every house style, so there is no adopter
  preference to respect, and the value being checked is in the graph the adopter wrote. The cost is
  real and was measured before the change was made rather than argued about. On a two-module Python
  project bootstrapped with `beadloom init --mode bootstrap`, with the rule enabled:

  ```
  Rule 'graph-summary-facts' checked nothing: none of the 3 node summaries in this graph
  states a number or version that the project computes a fact for.
  lint --strict -> rc 1     rules_inert: 1, error_count: 1
  ```

  The condition is narrower than "any bootstrap", and the boundary is worth knowing: the generated
  root summary quotes the README's opening sentence, so a README that states a version gives the
  rule one claim and the run stays green. The same project with `version 0.4.2` in that sentence
  reported 0 violations. **The opt-out is one key** — `severity: warn` in the same `rules.yml`
  entry that enabled the rule, measured to return `rc 0` with the stand-down still printed as a
  warning.

- **A rule that stands down over its *whole* population now carries the severity the project
  declared for it.** `liveness_finding` hardcoded `severity = "warn"`, so a rule a project had
  escalated to `error` could stop checking every one of its 86 pairs while `lint --strict` exited
  0 — a green Gate describing the checker's ignorance rather than the code's health. `total` and
  `partial` are two different facts and now reach the reader at two severities: a total stand-down
  names no node and carries the declared severity, while **partial inertness stays `warn`** and
  names the node it could not check. `beadloom lint`'s summary line reads `N rules evaluated, M of
  them unable to check anything`. For a project whose rules all ship `warn`, nothing changes.

- **Both READMEs are restructured as a landing page.** `README.md` 396 → **283** lines and
  `README.ru.md` 397 → **283**, identical in structure — 18 headings each, section order matching
  line for line, and a "Where to start" paragraph giving the reader one order and one first
  command. The section order is graph → tools → what it solves → federation → Gate → agentic
  workflow → no shadow code.

- **All eleven guides brought to current functionality**, read in full — 4602 lines,
  measured before the edits: 9 changed, 2 judged current without change. Four superseded behaviours were found by reading rather than by
  any check — the pre-push Gate documented as 5 steps when it runs 8, two guides contradicting each
  other on the composed adapter line counts (measured: 401 with the `ddd` and `python` overlays, 371
  with neither), `module-coverage` described as "warn for now" when `rules.yml` sets `error`, and
  the AI tech-writer listed as deferred when it shipped in BDL-047.

- **The package description states what 3.x is.** `Context Oracle + Doc Sync Engine for
  AI-assisted development` → `The architecture graph of your codebase, and the gate that holds
  documentation, boundaries, cross-repo contracts and the agentic workflow to it`, in
  `pyproject.toml` and in the package docstring, with a test pinning the two to agree. **Agreement
  is checkable and currency is not** — the module says so in its own docstring, and reverting both
  copies to the 1.x sentence leaves that test green. That is exactly how the old sentence survived
  three major releases.

### Known limitations

Measured and open at release, listed here rather than left to be discovered. These six are the
ones an adopter or a contributing agent will meet; the last was found by this release's own
housekeeping.

- **`docs audit` extracts zero facts from a non-English document and counts it as scanned anyway
  (BDL-UX #209).** `DocScanner.FACT_KEYWORDS` is English by construction — `["MCP", "tool", "server
  tool"]`, `["rule type", "rule kind", "rule"]` and so on — so a document written in another
  language contains none of those tokens near its numbers and yields no claim. The document is not
  excluded: it matches the `*.md` glob, enters the scan surface and is counted among the files
  scanned. Measured on the two halves of this repository's own translation pair: `README.md` 1 fact
  mention found, `README.ru.md` 0. Every number in the Russian README is therefore unverified, and
  they are correct today because a person kept them correct. **Until it is fixed:** treat
  `N mention(s) fresh` as a statement about the English surface only, and review non-English
  documents by hand.

- **A factually correct number can bind to a fact that computes something else (BDL-UX #205).**
  Keyword-proximity binding has no notion of sense, so `supports 11 languages` binds to
  `language_count` (which counts the languages the *project is written in*, 1 here) and `Rules
  support 12 authoring keys` binds to `rule_type_count` (which is `COUNT(*) FROM rules`, 15). Both
  sentences are true and both make the Gate exit 1, which punishes correcting documentation. The
  edge is fine enough to be surprising: the same phrase is safe 254 lines earlier in
  `architecture.md` because no `rule` token falls inside the five-word proximity window. **The
  working rule is to measure the audit's answer rather than predict it**; the remedy for a genuine
  collision is a `{path, fact, value}` triple under `docs_audit.ignore`, which silences exactly one
  match and is reported when it goes inert.

- **`docs/**/features/*/SPEC.md` is excluded from `docs audit` outright (BDL-UX #206).**
  `scanner._EXCLUDE_PATTERNS` drops it from the audit surface entirely, so a SPEC — the document
  where a node's contract is written — is the one class nothing fact-checks. Measured: three
  forward references to a release that did not exist yet survived in SPEC files while the same
  defect was being removed from a README hours earlier. "Excluded" and "verified" print the same
  way in the coverage report.

- **`bd merge-slot` is not an exclusion primitive (BDL-UX #194 — External, `steveyegge/beads`
  1.0.4).** Two independent defects: the actor chain is `$BEADS_ACTOR` → `git user.name` → `$USER`,
  so every concurrent agent under one git identity resolves to the same actor and `acquire` cannot
  tell a sibling from the holder; and `release` accepts any caller, so one agent can free another's
  hold. Observed again during this cycle — the slot was left held by a stale `coordinator` entry
  with four waiters, three of which had finished hours earlier, and two agents polled it for 18 and
  13 minutes. **Set `BEADS_ACTOR` per agent**, treat `acquire --wait` as capable of enqueuing
  behind a holder that will never release, and do not poll indefinitely. The related gap on the
  Beadloom side is #207: the pre-commit hook re-stages `.beads/issues.jsonl` even against an
  explicit pathspec commit, so "commit only your own files by explicit path" cannot be satisfied by
  an agent following it exactly.

- **`beadloom active-sync` resolves no row when a bead id is written as a Markdown code span
  (BDL-UX #210, filed by this release).** `_reconcile_one` passes the first cell to the resolver
  verbatim, so `` `beadloom-viaj.1` `` matches neither a full id nor the short form and the run
  reconciles nothing — while reporting that the cell *is not a bead id*, which sends the reader to
  the tracker rather than to the formatting. Measured on this repository: of 29 `ACTIVE.md` tables
  carrying rows, **13 resolve none**. The shipped template writes ids bare, so a project that has
  not restyled it is unaffected. Plain `active-sync` — the form the pre-commit hook runs — exits 0
  whether it reconciled every row or none, so at the hook an inert table is indistinguishable from
  a coherent one. **Remedy:** write bead ids bare in the first column, and use `active-sync
  --check`, which exits 1 on drift and names every row it could not resolve.
- **A virgin `beadloom init --yes` still leaves `beadloom ci` red (BDL-UX #192, carried from
  3.0.0).** Re-measured against this release on a scratch TypeScript project with one file under
  `src/`: `beadloom init --yes --mode bootstrap` exits 0 over a graph of **2 nodes and 0 edges**,
  then `beadloom lint --strict` and `beadloom ci` both exit 1 on `domain-needs-parent` — a rule the
  same command wrote one step earlier. The classifier writes a `src` node of kind `domain` and no
  edges at all, while the rule generator writes `domain-needs-parent` whenever any node is a
  domain. **Remedy until it is fixed:** add the edge by hand — an `edges:` entry `{src: <domain>,
  dst: <root ref_id>, kind: part_of}` in `.beadloom/_graph/services.yml` — and run `beadloom
  reindex`. Plain `beadloom lint` without `--strict` exits 0 throughout.

## [3.0.0] - 2026-08-26

**The flow is enforced, and what cannot be checked says so.** BDL-061 ships six slices and a
drift wave: flow guards, the false-green residue S2 measured and left open, a project layer for
the agentic flow, executable scenarios plus document quality, three document spaces, and a wave
shape decided from the architecture graph rather than guessed. The version is **major** for two
reasons. By semver it is breaking — `sync-check` fails where it passed, `sync-update <ref>`
attests less than it did, and the scaffolded required-context set went from seven to nine. And
this is the release of a tool that spent an entire epic on *do not claim more than you did*:
numbering a behaviour-changing release as a minor would be that same failure, in the version
number.

### BREAKING

Three changes can turn a green project red, or make a command that still passes claim less than
it used to. Each is stated with its remedy.

- **A document the graph declares and the tree does not hold is `missing`, and `sync-check`
  exits 2 (BDL-UX #174).** Before this release, deleting a declared document made the check
  *quieter*: the reindex that followed removed that document's pairs, so nothing was left to
  miss and the Gate stayed green. Declarations are now cached from the committed graph YAML in
  a `declared_docs` table and outlive the file they name, so the pair is reported `missing`
  with the reason `declared_doc_missing`, `missing` is a blocking status, and `beadloom ci`
  fails on it. **A project whose graph declares a document it no longer holds goes red on
  upgrade, and that is the intended fix** — the check was passing because it had less to check.
  **The remedy is one of two:** restore the file at the declared path, or delete the `docs:`
  entry naming it from `.beadloom/_graph/*.yml` and run `beadloom reindex`. **Before
  upgrading**, run `beadloom sync-check --json` against 3.0.0 in a scratch clone and read
  `summary.missing`; every such pair is listed by path under `pairs`, and that count is what
  your pipeline will exit 2 on.

- **`sync-update <ref> --yes` attests the STALE pairs of the ref, not all of them (BDL-UX
  #163).** A script calling it keeps working and keeps exiting 0; what changed is how much it
  claims. The command records that somebody read a document and that the document still
  describes the code, and the whole-ref form made that claim for every pair of the ref,
  including pairs the run had no grounds for. That is not bookkeeping: `check_sync`
  corroborates an `index_build` baseline against `HEAD` rather than trusting it, and writing
  `baseline_source = attested` switches that harder check off — so the bulk form was silencing
  the stricter path for documents nobody had opened. The default scope is now the pairs
  `sync-check` reports `stale` or `missing`. `--pair <doc_path>` names one document, `--code
  <file>` narrows a document to one of its code files, and **`--all-pairs` restores the old
  whole-ref scope**, kept because an operator who has read all of it must still be able to say
  so in one command. A fixpoint loop that re-baselines what `sync-check` reports stale needs no
  change. A script that used `sync-update <ref>` to clear an `unverified` row must now read the
  document and name it with `--pair`, or say `--all-pairs` and own the claim. Measured on the
  change that introduced it: 7 pairs revised and 7 attested, against ratios of 1/27, 13/20,
  26/56 and 15/10 recorded earlier in the same epic, with `unverified` falling from 107 to 0.

- **`beadloom setup-branch-protection` declares nine required contexts, up from seven — do not
  re-run it until all nine report green.** The two environment-dimension legs `tests-locale
  (C)` and `tests-locale (en_US.ISO-8859-1)` joined `DEFAULT_STATUS_CHECK_CONTEXTS`. The
  command is a declarative `PUT`, so it always settles the same state — and that is the hazard
  rather than the reassurance, because the state it settles is **the set this version
  declares**, not the set your repository already has. Under `strict: true` a required context
  that no workflow produces makes the branch permanently unmergeable. **The remedy, in order:**
  re-scaffold the pipeline (`beadloom setup-ai-techwriter`) so a `tests-locale` job exists,
  open a pull request and confirm both contexts actually report (`gh pr checks <pr>`), compare
  that against what is live (`gh api repos/:owner/:repo/branches/main/protection --jq
  '.required_status_checks.contexts'`), and only then re-run the command — or pass the set your
  pipeline can satisfy through the repeatable `--check`, which replaces the default entirely.
  `--dry-run` prints the exact `gh api` call and payload without touching GitHub. This is not
  hypothetical: this repository's own `main` requires **seven** contexts against the **nine**
  this version declares, measured on the day of the release.

Three further changes can surprise a script without turning a correct project red. The
freshness baseline moved out of `.beadloom/beadloom.db` into git, so `rm .beadloom/beadloom.db
&& beadloom reindex` no longer reaches a green `sync-check`. The `rules.rule_type` CHECK
constraint was dropped and existing databases are migrated in place, so a consumer that relied
on the database to reject an unknown rule type must rely on `load_rules` instead. And an
installed pre-commit hook keeps its old whole-tree behaviour until you re-run `beadloom
install-hooks`.

### Added
- **`beadloom ctx` carries intent — the reason a node exists, beside what it is (BDL-061
  `.87`).** `beadloom ctx <ref-id>` is step 4 of the start-of-work protocol, so it is the one
  moment an agent is guaranteed to ask about a node, and it returned reality with no intent.
  The bundle now carries an `intent` section: the epics whose planning documents **declared**
  the focus node, with the document and the line to read the reason at. A node nothing declares
  — 69 of this repository's 84, so the common case — reports `none_declared` **with the size of
  what was searched** (`61 epic(s) read, 5 of them declare a node`). That is a measurement, and
  it is deliberately not the status `not_checked`, which `--no-intent`, an empty TO-BE space, a
  population that declares nothing anywhere and an unreadable `doc_roots` each carry with their
  own reason. On by default on measured cost: 306 B on `flow-guards` and 713 B on `why` against
  bundles of 124 KB and 150 KB, a mean of 22 B per bundle (0.015%), and 26 ms on a cold bundle
  against nothing on a cached one. The TO-BE tree is folded into the bundle cache's freshness
  inputs, so an edited `CONTEXT.md` invalidates the bundles that carry it.
- **The guard firing record is bounded, and rotation loses no count (BDL-061 `.56`).** Bounded
  by RECORDS (2000) rather than by bytes or by age: a byte cap truncates mid-record, and an age
  cap loses *how often* on a long-lived project and makes a quiet month read like a dead guard.
  Firings that leave the active file fold into a carried summary holding, per guard, the count,
  how many reached a verdict, and the first and last moment and outcome — every input
  `beadloom guard --liveness` reads — so `fired_count`, `never-fired` and the last outcome are
  unchanged across a rollover. What rotation costs is per-firing `why` text older than one
  generation, and `carried_count` states how much of a count rests on a summary rather than on
  readable lines. The scaffolded ignore pattern widened to `guard-firings*.jsonl` so the
  archive is not left as untracked churn.
- **`beadloom waves` — the wave shape is decided from the graph, not guessed (BDL-061 S6).**
  `beadloom waves BEAD [BEAD ...] [--json]` decides which of the named beads may run at the
  same time from the code-level independence of their declared node scopes, because a tracker
  knows which beads block which while only the architecture graph knows which code they
  occupy. Each serialised pair carries one reason from a closed vocabulary
  (`blocked_by_bead`, `unresolved_scope`, `shared_node`, `shared_file`, `dependency_edge`,
  `override_serial`). The guarantee it keeps, in one sentence: for any two beads placed in
  the same wave, no medium they share can carry one bead's in-progress state into the other's
  result — and where a medium cannot give that guarantee, the wave says so and names the one
  bead (`gate_owner`) that measures the combined outcome. Four media are shared no matter
  what shape is chosen — one working tree, one pre-commit hook, one doc-freshness baseline,
  one tracker id space — and each now carries a **plan-time verdict** that can come back
  `failed`, while a medium nobody observed comes back `unmeasured`, which is a finding
  reaching exit 1 rather than a silent pass. What is checked is a precondition measured
  before the wave runs; the wave's conduct afterwards is checked by nothing here and cannot
  be by anything holding a plan. A human outranks the decision through
  `.beadloom/flow.yml` `waves.overrides[]`, with a mandatory reason and exit condition, and
  an override that changed no decision is reported as inert. Exit 0 clean / 1 findings / 2
  undecidable. See the [Parallel waves guide](docs/guides/parallel-waves.md).
- **`beadloom review-brief` — a reviewer is handed the change and the specification, not the
  author's account of either (BDL-061 S6).** `beadloom review-brief BEAD [--since REF]
  [--release] [--json]` assembles the assignment, the declared scope, the graph's
  specification documents, the bound `@bead:` scenarios and every changed file, and
  **withholds the bead's own comments**, reporting how many it withheld. The measurement
  behind the ordering: in hidden-profile tasks a group that hears one member's conclusion
  first scores 17–36% where a single holder of all the facts scores ~100%. The account is
  released, not destroyed — `--release` prints it once a verdict comment is recorded, so
  deferrals and measured numbers stay available after the reviewer's own judgement is on the
  record. Exit 0 clean / 1 findings / 2 unassemblable / 3 release refused; `3` is distinct
  from `2` so a caller cannot confuse *refused* with *failed*. Enforced for what it can see;
  **documented, not enforced** for two defeats it cannot — a reviewer running `bd comments`
  itself, and a coordinator pasting a summary into the launch prompt, which `coordinator.md`
  now forbids by name.
- **`sync-check --staged` — the pre-commit hook judges the commit, not the tree (BDL-061 S6,
  BDL-UX #118).** The installed hook now runs ruff and mypy over the staged `src/`/`tests/`
  Python files and `sync-check` over the pairs the commit stages either side of, and prints
  how many modified or untracked files outside the commit it did not judge. `--staged` adds
  two summary keys present in that mode only (`not_checked_outside_commit`, `commit_scope`),
  a `scope` record to `--porcelain` in the existing five-column shape, and a leading line to
  the human output. The pre-push Gate is unchanged and still judges the whole tree.
  **Adopters must re-run `beadloom install-hooks`** — an installed hook keeps its old
  behaviour until they do, and `beadloom waves` now reports `commit-gate: failed` instead of
  leaving it to be noticed.

- **Three documentation spaces, and a relation between two of them (BDL-061 S5).** Every
  document a project holds is classified TO-BE (`PRD`, `RFC`, `BRIEF`, `CONTEXT`, `PLAN`),
  AS-IS (`SPEC`, `DOC`, `README`) or WORKING (`ACTIVE`). The names are deliberately not
  TODO/DONE, because **nothing changes status**: a PRD stays the record of what was intended
  while a *different* artifact is updated to describe the new reality, so the checkable claim
  is a relation between two artifacts rather than a flag on one — a flag has nothing to be
  verified against. `beadloom docs spaces [--json] [--strict]` reports an epic that recorded
  intent in its `CONTEXT.md`/`BRIEF.md` *Related Files* section, has at least one closed
  bead, and declared a graph node with **no AS-IS document**. Measured on this repository:
  one finding, and it is true — this epic declares the `cli-commands` node, which carries no
  `docs:` entry at all. No other check could see it: `lint` asks whether modules reach nodes,
  and `sync-check` compares pairs, so an undeclared document has no pair to go stale. Roots,
  kinds and intent documents are configurable under `doc_roots` in `.beadloom/config.yml`
  from the first release, and `beadloom search --kind {to_be,as_is,working}` searches the
  planning tree in place. New `beadloom ci` step `doc-spaces`, warn-only. See the
  [Document Kinds guide](docs/guides/document-kinds.md).
- **`exempt` — a WORKING document is excused from freshness by DECLARATION (BDL-061 S5).** A
  sixth `sync-check` verdict. The exemption is a config declaration carrying a mandatory
  reason, never an inference from a missing pair, because deleting a pair must not make a
  check quieter. A wrong declaration is detectable two ways: `working_exemption_inert` names
  each declared kind and each declared root that matched no document, and
  `working_declaration_contradicted` names a document the config calls ephemeral that the
  graph also declares as a node's documentation. `missing` is decided before any exemption
  applies, so a deleted file is never made quieter by a declaration.
- **`sync-check --json` counts every verdict (BDL-061 S5).** The summary gains `exempt` and
  `incomplete`, so `ok + stale + missing + unverified + exempt + incomplete` sums to `total`;
  a consumer computing `total - ok` no longer reads unexplained pairs. The rich output gains
  an `[exempt]` marker with the declared reason, and the Gate's sync-check line gains
  `, M exempt — <reason>`. The `--since` shape is unchanged.
- **A project layer for the agentic flow — every artifact composes (BDL-061 S3).**
  `compose(kind, name, config, project_root)` assembles the role protocols, the slash
  commands and `CLAUDE.md` from four layers in a fixed order: the shipped stack-neutral
  CORE, one architecture overlay (`ddd` | `fsd`), each stack overlay **sorted**, and the
  adopting repository's own fragment under `.beadloom/flow/{roles,commands,claude}/`. The
  project layer is appended verbatim, cannot delete core text, is never overwritten, and
  **survives every upgrade** — it lives in Beadloom's configuration directory rather than
  inside a vendored file. Measured on the shipped artifact: the core `CLAUDE.md` went from
  **440 to 376 lines**, with every removed line mapped to a replacement (the Quick
  Reference and Agent Checklist sections restated §0 command for command; the Python
  anti-patterns and the `uv run pytest` / `ruff` / `mypy` block moved into the Python stack
  overlay). A `ddd` + `python` project composes 406 lines; a project selecting no stack
  overlay gets 376 and no Python command in its critical rules. Closes BDL-UX #139 and
  #152. See the new [Project Overlays guide](docs/guides/project-overlays.md).
- **`overlays.suppress` — standing a core rule down is a declaration (BDL-061 S3).**
  `.beadloom/flow.yml` gains `overlays.suppress`, each entry carrying a mandatory `rule`,
  `reason` and `until`; an entry missing any of them is a configuration error, and an
  unknown key under `overlays` is rejected with the reminder that project additions are
  files, not keys. Every suppression is appended to **each** composed artifact as a visible
  notice, so the reader about to follow the core rule is told it was stood down, why, and
  what retires it. `config-check` reports one that has expired and one whose `rule` names
  no heading in the project's own composed corpus, both at `warn` — the findings
  `forbid_import` exemptions already made, one layer up, through the same
  `exit_condition_deadline`.
- **`language:` in `flow.yml` (BDL-061 S3).** A BCP-47-ish tag validated for shape rather
  than against a closed list, selecting a `<name>.<lang>.md.txt` fragment in every layer.
  A localisation that has not shipped falls back to the default **and says so** in the
  composition notes. The core's unconditional "documents MUST be written in English" is now
  the `doc-language` auto-region rendered from this key. Closes BDL-UX #136.
- **`.beadloom/flow-manifest.json` — the record of what Beadloom wrote (BDL-061 S3).** Every
  composed write is fingerprinted, so a later run can tell its own output (`stale`,
  recomposable) from a hand edit (`hand_edited`, reported and never rewritten) from a file
  it wrote that is now gone (`missing`) from one nothing accounts for (`unverified`). The
  file is generated state and **belongs in git**: without it in the clone, ownership rests
  on the artifact's provenance stamp alone.
- **An ignore block at `init` (BDL-061 S3).** `beadloom init` and `beadloom
  setup-agentic-flow` append Beadloom's generated working set to the project's `.gitignore`,
  once, each pattern preceded by the reason it is there. Written once and never rewritten,
  so deleting a line is a permanent override rather than a losing fight with the tool.
  Nothing is written outside a git working tree and no pattern the project already declares
  is duplicated.
- **`scenario_coverage` — behaviour bound to an executable claim (BDL-061 S4).** A tenth rule
  type. A behaviour-bearing node with no scenario is reported, a scenario naming no bead is
  reported, and a scenario a PRD or BRIEF references and the suite does not contain is
  reported. The binding rides on ordinary Gherkin tags — `@bead:<id>` and `@node:<ref_id>`,
  with the language's own `Feature:` / `Rule:` inheritance — so every parser, runner and
  editor already reads it. The `.feature` file is the source of truth and the document
  references it: an executable artifact cannot silently lie, and a generator between the two
  becomes a synchronisation problem of its own. `en` and `ru` dialects ship and
  `# language: xx` is honoured; any other declared dialect, a file that is not UTF-8 and a
  file declaring a second `Feature:` are each reported as UNREADABLE rather than counted as a
  file with no scenarios. Work with no observable behaviour declares itself under
  `non_behavioural:` with a mandatory **reason** and deliberately no `until` — a
  classification is not an expiring debt — and a declaration that excuses nothing is itself a
  finding. `for.exclude` is rejected on this rule type, because an exclusion there carries no
  reason and is never reported. Severity `warn`. Measured on this repository: **68** findings
  — 35 feature nodes with no scenario and 33 scenarios our own PRD names that do not exist.
  See the new [BDD guide](docs/guides/bdd-scenarios.md).
- **`beadloom docs quality` — the writing standard is checkable (BDL-061 S4).** Five checks
  over a project's planning documents, all `warn`: a goal with a measurable clause, a
  decision carrying a reason, a risk carrying a mitigation, no `Pending` question inside an
  `Approved` document, and no unfilled template placeholder. The report states, per check,
  how much there was to READ, and — because that count is a global OR that goes silent as
  soon as one document carries one row — also per document KIND. Measured on this
  repository: `measurable-goal` 154 over 235, `pending-in-approved` 2 over 69, and 0 over
  269 / 138 / 243 for the other three, with **56 of 243 documents (23%) in a kind no content
  check enters** (BRIEF, PLAN, SUMMARY) while the global count read clean throughout. A
  seventh `beadloom ci` step, `docs-quality`, runs the same checks and never blocks.
- **`missing_sections` — `sync-check` compares structure, not only content (BDL-061 S4).** A
  fifth verdict, `incomplete`, reports a document that is current and no longer carries the
  sections its kind requires. The check is peer-relative by MAJORITY: a section a minority
  of a kind's documents carry is reported once against the KIND with its ratio
  (`Source (5/39)`) rather than against every document that follows the project's actual
  convention. Section names match case-insensitively, whole-word and at any heading depth.
  `incomplete` never blocks and is never written to `sync_state`.
- **Document templates compose, and a project can extend them (BDL-061 S4).** The five doc
  skeletons `beadloom docs generate` writes moved out of `doc_generator.py`'s string
  literals into `templates/docs/`, composing through the same
  `core → architecture → stack → project` assembly the role files use. A fragment at
  `.beadloom/flow/docs/<kind>.md` appends your own sections, and a section it adds becomes a
  **required** section of that kind by the same act — required sections are derived from the
  composed template rather than declared a second time. The generated bytes are unchanged.
- **The writing standard is shared by all four roles, in your language (BDL-061 S4).** It
  moved out of the `tech-writer` protocol into a shared `core:_writing` layer composed into
  `dev`, `test`, `review` and `tech-writer`, because the roles that produce intent documents
  had no standard at all. It is language-selectable like every other layer (`en` and `ru`
  ship). The role protocols also gain the BDD duty (`dev`), the mutation duty (`test`) and
  the "BDD is not ceremony" review criteria (`review`).
- **A declared mutation target is checked against the project it describes (BDL-061 S4).**
  `.beadloom/flow.yml` gains `mutation.targets`. `config-check` reports a target outside the
  configured source paths, one that is not on disk, and one holding no file in an indexed
  language — all `warn`. Beadloom runs no mutants and ships no runner: the tool is the
  project's choice, and the failure worth catching is a score computed over an empty
  denominator.
- **Flow guards — the enforcement primitive (BDL-061 S1).** `beadloom guard NAME`
  evaluates one named guard and returns a verdict
  `{guard, outcome, why, not_covered[], remediation, context}` where the outcome is
  `pass` / `warn` / `block` / `skip`. **Exit codes carry the outcome** (`0` pass/skip,
  `1` warn, `2` block, `3` usage/config error) so a shell adapter needs no parsing.
  Guards are declared in `.beadloom/flow.yml` with strictness per work kind and path
  exclusions; **an exclusion must carry both `reason` and `until`**, a guard name
  with no implementation is a configuration error rather than a silently dead gate,
  and so is **a key the loader does not read** — `option:` for `options:` used to be
  dropped in silence, leaving `working-branch` comparing against `main` and passing an
  edit made on the project's real trunk.
  Two guards ship: `bead-claimed` (an edit happens under a claimed work item) and
  `working-branch` (work happens off the protected trunk). `beadloom guard --liveness`
  reports which guards have never fired or are excluded everywhere, from an append-only
  firing record — a gate that cannot demonstrate it ran is treated as not having run.
  `beadloom setup-agentic-flow` now emits `.claude/hooks/beadloom-guard.sh`, a hook
  adapter containing **no logic**: it forwards the harness event to the CLI, so a hook
  and a shell cannot produce different verdicts. Defaults are `warn`, and a warning
  always names what it did not check, so no green project turns red on upgrade.
- **`sync-check --record-surface` and the committed surface ledger (BDL-061 S2b).** The
  declared documentation surface — the pair count and the declared-doc count — is recorded
  to `.beadloom/sync-surface.json`, which is committed and rewritten only by that explicit
  flag. A later run whose surface FELL says so by name with both numbers, instead of quietly
  printing the smaller one. `sync-check --json` gains `missing`, `unverified` and
  `declared_docs` counts, a `declared_surface` block, and a `baseline` key on every pair
  (`index` / `git:HEAD` / `none`) so a green result says what it was green against. The
  `--since` JSON shape is unchanged.
- **`docs audit` reports its own coverage (BDL-061 S2b).** Every declared fact carries
  `verified` / `not_covered` / `unreadable` with the reason, printed against the fact in the
  `Ground Truth` block and summarised on the line the Gate prints. `--json` gains `coverage`,
  `unverified_facts`, `scan_surface` and four summary counts; `--fail-if` accepts
  `unverified>N` / `unverified>=N`; `--verbose` names every document the scan did not read
  and the pattern that skipped it. Measured on this repository at the time of writing: 2 of 9
  declared facts verified, the other seven named, over 48 documents scanned and 36 not read.
- **`lint` counts what it could not check and what it excused (BDL-061 S2b).**
  `LintResult.rules_inert` qualifies the summary line (`N rules evaluated, M of them unable
  to check anything`) and `LintResult.suppressed` carries every crossing a `forbid_import`
  exemption excused, printed as `, N crossings suppressed by an exemption` on the rich, piped
  and Gate summaries and as a `suppressed` array under `--format json`. Both clauses are
  absent at zero, so the everyday line keeps its shape.
- **An environment dimension in CI (BDL-061 S2).** The scaffolded pipeline gains a
  `tests-locale` job — the same whole suite under `LC_ALL=C` and under
  `en_US.ISO-8859-1`, with `PYTHONUTF8=0` + `PYTHONCOERCECLOCALE=0` so PEP 538/540
  cannot put it back on UTF-8 — and its two check-runs join
  `DEFAULT_STATUS_CHECK_CONTEXTS`. The value is the difference between this leg and
  the UTF-8 `tests` legs, so pinning a UTF-8 locale to make it green is a change the
  suite itself rejects.

### Changed
- **An attestation covers only the documents a run had grounds for (BDL-061 `.85`, BDL-UX
  #163).** See BREAKING above for what a caller must change. What moved underneath it: a FACT
  and a CLAIM used to be one `UPDATE`. The node-level `symbols_hash` is what the index saw, so
  `attest_ref` carries it forward for every pair of the ref and `.78`'s
  `sibling_symbols_changed` verdict clears once its cause is re-baselined; `baseline_source =
  attested` is a claim about a document somebody read and is written only inside the scope.
  Both axes of the new vocabulary were decided by measurement rather than by taste —
  `domains/doc-sync/README.md` was stale against two agents' files in one run, so naming the
  document alone would have recorded a reading of a change nobody had seen, which is why
  `--code` exists beside `--pair`.
- **`scenario-coverage` states the reach of its own population (BDL-061 `.63`).** The
  population is defined by node kind, and a kind is one line in `services.yml`, so
  reclassifying a node `feature` → `component` removed it from the rule with no finding of any
  sort. Reporting the reclassification was rejected with its reason: an evaluator that
  remembered its own past population would be a writer, which is the BDL-UX #147/#189 shape.
  Widening the rule to components was rejected too — excluding plumbing is the architecture
  model's own definition, and 24 further findings is a decision nobody took. So the
  denominator is printed beside the fraction: measured on this repository at release, `42 of
  84 graph node(s) (kind=feature); the other 42 are outside it … component (30), domain (7),
  service (4), site (1)`.
- **A doc pair whose sibling file moved is `unverified`, not `stale` (BDL-061 S6, BDL-UX
  #182, #133, #105).** `symbols_hash` was stored per pair and computed per **node**, so one
  changed file marked every pair its node owned `stale/symbols_changed` and the followers
  could only be cleared by the bulk re-attestation BDL-UX #163 exists to prevent. `sync_state`
  now also carries `file_symbols_hash`, the symbol surface of a pair's own code file, and
  only that fact can make a pair stale. A follower is reported `unverified` with the new
  reason `sibling_symbols_changed`, **names the file that moved**, and is offered no
  `sync-update`, because nobody can revise it. No fifth verdict word was invented and no
  summary key was added, so `ok + stale + missing + unverified + exempt + incomplete = total`
  is untouched. Behaviour change: a project whose only finding was follower noise now exits 0
  instead of 2. Measured in two clean rooms differing only in this change: appending one
  function to `application/architecture_view.py` gave **69 stale, 67 of them naming an
  untouched file**, and now gives **2 stale plus 67 `unverified`**, each carrying the moved
  file in `details`. A row with an empty `file_symbols_hash` keeps the node-level answer, so
  an un-rebuilt index is never quieter than a rebuilt one. Three filings of one root over
  eleven weeks close together.
- **A verdict must open its comment and carry its colon (BDL-061 S6).** `review-brief
  --release` recognised the marker at a line start and nothing more, so a checkpoint reading
  `REVIEW ISSUES are still open, will fix` released the author's account — the exact string
  the code's own docstring named as the case it prevented. The marker must now be the first
  non-blank line and carry its colon. The verdict comment's author is also compared with the
  bead's assignee, and the answer is **reported, not enforced**: a self-recorded verdict
  still releases, prints why its independence cannot be established before the account rather
  than after it, and exits 1. Refusing was rejected on a measurement — where every role
  writes under one tracker identity a refusal refuses every release, and a gate nobody can
  pass is bypassed rather than obeyed.
- **The wave declaration parser fails toward serialisation (BDL-061 S6).** Every way the
  parser could be defeated widened a wave, which is the dangerous direction for a shape that
  is acted on. The declaration must now **open a line**, its list runs to the end of that line
  and splits on `,` and `;`, and a dropped word the graph confirms is a node is named rather
  than silently lost. Two new unresolved reasons — `declaration_not_at_a_line_start` and
  `declaration_dropped_a_node` — join `no_declared_refs` and `ref_not_in_graph`, each with
  its own remedy, and all four serialise the bead. Measured before the fix: `refs: wave-plan;
  sync-check` beside `refs: sync-check` gave one wave, zero findings and exit 0. One
  `compose_declaration` is now shared by `beadloom waves`, `beadloom review-brief` and the
  MCP `bead_context` tool, so the planner and the tool cannot read one bead differently.

- **`measurable-goal` re-scoped from a numeral detector to a two-leg witness test
  (BDL-061 S5).** As shipped the check looked for a digit and called its absence "no
  measurable clause" — a premise that is false, since an exit code and a named artifact are
  measurable without one. It now reports a goal only when its predicate is an **unbounded
  improvement** (`improve`, `establish`, `clean up`, `make` something *better*) AND it
  **names no witness** — no quantity, no named artifact, no observable outcome. Measured on
  this repository: **154 of 235 goal statements became 4 of 232**, and all four are in
  closed epics, which is why the remaining debt is a historical exclusion rather than a
  rewrite. `doc_quality` gains the public `names_a_witness(statement)` and
  `states_an_unbounded_improvement(statement)`; the check name, the report shapes, the CLI
  and the gate step are unchanged. Stated limit, measured: 27 of the 150 newly-accepted
  statements name no witness either, so the check now decides nothing about them —
  precision was bought with recall, deliberately.
- **`beadloom ci` gained an eighth step (BDL-061 S5).** `doc-spaces` runs between
  `docs-quality` and `config-check` and never blocks. Four states set it to **WARN** rather
  than PASS: no tracker was readable, no epic with closed beads declared a node, some epics
  declare none, and some epics the tracker does not name. Its line states both WORKING
  populations apart — `N WORKING document(s) in the exempt space, M sync pair(s) excused` —
  because one word for two populations is how a reader takes the document count as the
  excused-pair count. Anything asserting the exact step list needs the new name.
- **Every document a declared root matched is in exactly one population (BDL-061 S5).** When
  a document's kind places it in a space whose declared roots exclude it, it is now counted
  in that space and reported as `document_outside_declared_root`; it used to fall out of
  every count in silence. The invariant that holds is
  `sum(populations) == |files any declared root matched|` on any tree. Populations therefore
  grow on a project whose file stems disagree with its roots. Among kinds, and among roots,
  the WORKING space is consulted first, so a project's explicit declaration is honoured over
  a shipped default — the three shipped kind lists are disjoint, so nothing changes for a
  project that declares nothing.
- **An epic the tracker export does not name is not an epic whose beads are open
  (BDL-061 S5).** The two used to be the same empty tuple and both were skipped; only the
  second is an honest skip. Such an epic now has `bead_statuses` of `None`, is counted in
  `epics_without_bead_status`, and — when it declares a node — is reported as an
  `epic_not_in_tracker` warning. `docs spaces --json` gains `tracker_source` and
  `epics_unknown_to_tracker`.
- **`unspecified-encoding` is enforced by ruff, on three settings that travel together
  (BDL-061 S5).** `[tool.ruff.lint]` carries `preview = true`, `explicit-preview-rules =
  true` and `PLW1514` in `select`. The middle one is not optional bookkeeping: selecting a
  preview rule **without** it is not an error — ruff prints "has no effect because preview
  is not enabled" and exits 0, which is a config line that reads as a gate and checks
  nothing. `explicit-preview-rules` keeps every other preview rule out. The rule's reach was
  measured rather than read off its description: it reports `Path.read_text` only where a
  `Path` receiver can be inferred and does not look at `subprocess(text=True)` at all, so
  the receiver-agnostic AST sweep still covers `src/` and `PLW1514` adds `tests/`. This is a
  contributor-facing lint contract; no product API, CLI flag or schema moved.
- **The rules table no longer restates the loader's vocabulary (BDL-061 S4).** The
  `rules.rule_type` CHECK constraint is removed and an existing database is migrated in
  place, row for row. A `rule_type` the loader knows and the database did not used to fail
  at INSERT time with an integrity error naming nothing useful; the vocabulary now lives in
  `load_rules`, where the error message can say what is wrong. A consumer that relied on the
  database rejecting an unknown `rule_type` must rely on `load_rules` instead.
- **`beadloom prime` lists at most 10 findings of a kind (BDL-061 S4).** The COUNT is never
  truncated; only the list is, and the cut line names how many are not shown and the command
  that shows the rest. Measured: opting this repository into `scenario-coverage` (68
  findings) grew `prime`'s output from 2.6 KB to 13.1 KB, which is an agent's context budget
  spent on one rule's backlog.
- **The scaffolded branch protection declares nine required contexts, not ten (BDL-061 S4).**
  A `tests-windows` context was added and withdrawn while this cycle was unreleased, so no
  released version ever carried it. **Windows is unverified by decision**: the leg was
  measured at ~16-28 runner-minutes per pull request and, unlike the two `tests-locale` rows,
  it becomes the pipeline's critical path and roughly triples PR-to-merge latency, for a
  platform outside this project's audience. What the withdrawn leg taught did not leave with
  it — six guard tests that used to skip on `sys.platform == "win32"` now run wherever the
  process can genuinely create a symbolic link, decided by a probe that creates a file link
  AND a directory link and reads both back.
- **`beadloom ci` gained a seventh step (BDL-061 S4).** `docs-quality` runs between
  `docs-audit` and `config-check`. It never blocks. It reports **WARN** rather than PASS when
  a check read nothing anywhere, when a document kind no content check enters, or when a
  document could not be decoded. Anything asserting the exact step list needs the new name.
- **`config-check` carries the mutation-scope findings (BDL-061 S4).** They are computed
  before the step's database guard, because a declaration is checkable against the tree
  whether or not the index was built.
- **`config-check` verifies the composition result, not file bytes (BDL-061 S3).** Byte-guarding
  a generated file against a fixed template makes extension impossible: any project addition is
  drift and `--fix` deletes it. The check now compares each artifact against its composition,
  so a project fragment is part of the expected output while a change to a shipped fragment
  still is not. **Before this, the `CLAUDE.md` body was verified by nothing** — measured on a
  scaffolded project, replacing the whole file with a single line returned zero drifts and the
  Gate printed `config-check PASS: agent-config in sync` (BDL-UX #177). Severity follows the
  state: `stale`, `hand_edited` and `missing` are errors, `unverified` is a warning, and the
  command exits 1 only on error-severity drift. `--fix` runs the scaffold's **non-forcing**
  path for the commands and `CLAUDE.md`, so a hand edit there is no longer deleted (BDL-UX
  #151). Two limits are stated rather than omitted: a project fragment's **prose is not
  judged** — only its presence is reported, at `warn`, with each fragment named — and deleting
  both the manifest and the provenance stamp downgrades the `CLAUDE.md` body from `error` to
  `warn`, because every ownership signal is in band and can therefore be deleted. The
  achievable floor is that the deletion is visible and the file is named, not that it blocks.
- **Nothing an editor deletes makes `config-check` quieter (BDL-061 S3).** Three deletions used
  to reduce the finding count. `rm .beadloom/flow-manifest.json` took a hand-edited `CLAUDE.md`
  from error to warn (exit 1 → 0); deleting the `<!-- beadloom:composed` stamp as well took it
  to zero findings; `rm .claude/agents/dev.md` switched the checks off for every other file,
  silently. All are findings now, and the absent manifest, the missing canonical file and the
  project layer in effect are each reported by name.
- **A composed artifact is a function of its inputs and of nothing else (BDL-061 S3).**
  `FlowSuppression.describe()` no longer stamps `— EXPIRED` into the composed text; expiry is
  a `config-check` finding instead. Measured before the change: one dated suppression took an
  untouched repository from 0 findings / exit 0 to **9 errors / exit 1** three days later, with
  nothing on disk touched, under a reason that named three causes which had not occurred. A
  project with an already-expired dated suppression composes different bytes than before and
  adopts them on one `beadloom setup-agentic-flow`.
- **`sync_agentic_flow` no longer snapshots `CLAUDE.md` or the slash commands (BDL-061 S3).**
  The shipped core is authored package data and the live file is composed from it. Enforcing
  *template equals our file* in one direction made the distributed artifact unable to differ
  from this project's local text — a bead id and a false claim about this repository's branch
  protection reached the shipped template twice, the second time over the correction (BDL-UX
  #177). It also removes BDL-UX #132 by construction: nothing writes the core, so `--force`
  cannot overwrite its project-name placeholder.
- **The freshness baseline moved out of the database (BDL-061 S2b).**
  `.beadloom/beadloom.db` is a derived cache again — git-ignored, per-machine, dropped by
  every rebuild and absent on every fresh CI checkout — so a baseline kept only there is
  destroyed by the act that most needs it. Freshness now rests on **git**: each `sync_state`
  row records a `baseline_source` (`index_build` / `carried` / `attested`) which is carried
  verbatim across a reindex and never promoted, and a baseline fabricated at index-build time
  that would otherwise read `ok` is corroborated against `HEAD`. The declared surface rests on
  the committed ledger above. **If you have scripted `rm .beadloom/beadloom.db && beadloom
  reindex` to reach a green `sync-check`, it no longer works, and that is the point** — the
  instruction to verify on a clean database was retired in S2 for the same reason. A clean
  database is still the right instrument for `lint`.
- **`sync-check` has four verdicts, and `beadloom ci` has four outcomes (BDL-061 S2b).**
  `ok` / `stale` / `missing` / `unverified`. `missing` — a doc file, a code file, or a doc the
  graph DECLARES that is not on disk — exits 2 and fails the Gate, because the Gate is not
  satisfied by having less to check. `unverified` means nothing could be compared: it is
  printed by name, counted separately, never counted as fresh, and the Gate step prints
  `WARN` with the exit code unchanged, so no adopter goes red on upgrade. `min_doc_coverage`
  counts pairs not known to be behind, so an unverified pair cannot turn a green project red.
- **`doctor` counts the checks that ran, not the findings (BDL-061 S2b).** `run_checks`
  returns one entry per finding, so `N check(s) clean` was counting problems — it rose from 20
  to 21 while a file was being deleted, and included nine warnings and one *not verified*. The
  summary now reads `N check(s): E error(s), W warning(s), I info` over distinct check names,
  and the word *clean* appears only when every check is OK (13 checks on this repository).
- **A guard that cannot answer now blocks (BDL-061 S2).** Through `--hook`, the
  configuration/usage class (an unparseable `guards:` block, an exclusion missing
  `reason` or `until`, an unregistered guard name, an unsupported harness) exits `2`
  — the code the harness reads as "stop" — instead of `3`, which the harness read as
  "proceed". From a shell the distinction survives: `3` still means "your declared
  configuration is broken" and is separate from Click's own usage exit.
- **`beadloom lint` says which form writes the index.** The default reindexes first
  and therefore writes `beadloom.db`, by design, so it never lints a stale graph;
  `--no-reindex` is the read-only form and now refuses a missing index at exit `2`
  instead of creating one. Plain `lint` also names on stderr that its exit code stays
  `0` over error-severity violations without `--strict`; the exit code is deliberately
  unchanged so no adopter's pipeline turns red on upgrade.

### Fixed
- **A document that SHOWS the `watches` syntax opted itself into surface drift (BDL-061
  `.86`).** `parse_watches` searched the whole text, so four documents were enrolled in a check
  none of them asked for: a CHANGELOG entry describing the feature, two SPECs mentioning it in
  a sentence, and the code-indexer SPEC's fenced example whose own caption reads *also an
  example: not read*. A declaration must now open a line and sit outside a fenced block, and
  what position cannot decide is stated rather than hidden. `docs/services/cli.md` was enrolled
  the same way and genuinely wants the watch, so it declares one in its header; the other three
  leave the reference population. Measured: reference documents 12 → 9, unattestable
  `surface_drift` entries 1 → 0.
- **The `reference` leg read two forms as claims (BDL-061 `.62`).** `Example:` and `Пример:`
  are Gherkin keywords and ordinary words at the same time, so a bare line opening with one now
  needs the author's own mark — a bullet, a quote or backticks — before it is read as a claim
  that a scenario exists. An indented block is markdown's other code syntax and is skipped like
  a fence, unless the line opens with a list or quote marker. Measured: 33 references before
  the change and 33 after. A document that cannot be DECODED is now reported with its reason
  instead of contributing nothing — `load_references` returns a `ReferenceSet` carrying
  `unreadable` beside `dead_globs`, and `scenario-coverage` reports each one.
- **`beadloom active-sync` was inert on the repository that authored it (BDL-061 `.84`).** Four
  faults kept it that way. The lookup compared a full tracker id against a table written in
  short form, so it matched no row and printed `already coherent` over a comparison of zero.
  The scan gave up at the first `Bead`-headed table, and this epic's own `ACTIVE.md` carries a
  deferral table 480 lines above its status table. `bd list --json` returns open beads capped
  at 50 rows — 41 of this repository's 709, every closed one missing — so `✓ done` could never
  be written; the query now asks for `--all -n 0`. And a short id is resolved against the
  epic's own tracker prefix, because eight beads here are numbered `.17` and the first working
  run resolved this epic's `.17`–`.24` rows onto another epic's beads. A run now states how
  many rows it RESOLVED out of how many it read, names every row it could not resolve with a
  reason, and `--check` exits 1 when it resolved none. `Done`, `✓ done` and `**DONE**
  (a1b2c3d)` are compared as one state, so a first working run corrects drift instead of
  rewriting 78 rows to add a checkmark. The first working run: 191 of 283 rows resolved, **56
  rows corrected across 12 `ACTIVE.md` files**, 92 rows named as resolving to no bead — two of
  the corrections being beads closed in the tracker and still reading `Pending` and `Open` in
  the epic's own table.
- **One undecodable planning document no longer takes the whole `beadloom ci` gate down
  (BDL-061 S4).** `check_documents` caught `OSError` and `read_text(encoding="utf-8")` raises
  `UnicodeDecodeError`, which is a `ValueError`. Measured: a single cp1251 document under the
  default globs took `beadloom docs quality` to exit 1 with a traceback and no JSON, and
  `beadloom ci` with it — losing the reindex, lint, sync-check and docs-audit results of that
  run, because the step list is built eagerly. The handler is now as wide as what the call can
  raise, the document is COUNTED, and it carries a named `unreadable` finding with its reason:
  a document nobody could read is unverified, never silently absent. The same one-line class
  was fixed in `doc_shape` (reported as `unverified` / `unreadable` and left out of the
  majority denominator) and in an unguarded read one phase earlier in `engine.check_sync`.
- **`rules_inert` now counts the tenth rule type (BDL-061 S4).** `13 rules evaluated, 0 inert`
  printed over a `scenario_coverage` rule that had stood all four of its legs down. The count
  asks the rule's own `inert_reason` predicate — one fact, one source — and the generic
  liveness pass skips the type so the same fact is not affirmed twice.
- **The `scenario_coverage` deliberate-silence note said one leg where the code skips four
  (BDL-061 S4).** A `features` glob matching no file stands the whole rule down, not the
  coverage leg alone. Measured: repointing `features:` at a directory that does not exist
  takes this repository's lint from 68 findings to exactly 1, and that 1 is the liveness
  finding naming the dead glob.
- **A live `non_behavioural` declaration was silent (BDL-061 S4).** Excused nodes left the
  population, the coverage fraction improved and nothing said the denominator had moved. A run
  that excuses anything now states `N of M node(s) … are excused …, so every coverage figure
  below is a fraction of M-N`, naming each node and its reason. Silent at zero, always `warn`.
- **A whole document kind no check entered was invisible (BDL-061 S4).**
  `checks_that_read_nothing` is a global OR over the corpus and goes permanently silent the
  moment one document carries one row, so it could detect a check blind everywhere and not one
  blind on an entire shipped document kind. `docs quality` and the gate step now report
  applicability per KIND. Measured on this repository: 56 of 243 documents are in a kind no
  content check enters, while the global count read `()` throughout.
- **Five documentation-only staleness classes carried over from BDL-061 S3 are closed
  (BDL-061 S4).** BDL-UX #183, #186, #187, #188 and #189 were listed as known limitations of
  S3 while this cycle was unreleased and are fixed within this release. (Two entries in the
  issue log carry the number 187; the one closed here is the `setup-agentic-flow` scaffold
  leaving `config-check` red, not the `bd list --json` item under Known limitations below.)
- **Five states that read as a pass because nothing could check them (BDL-061 S2b).** One
  sentence, four fixes: *unverifiable is not clean*. A **deleted declared document** left the
  Gate green — the reindex that followed simply removed its pairs, so there was nothing left to
  miss; declarations are now cached from the committed graph YAML in a `declared_docs` table
  and survive the file they name (#174). A **rebuilt index** stored the current tree as its own
  baseline and reported every pair fresh, which made the CI gate structurally blind on every
  fresh checkout rather than only when someone typed `rm` (#175). A **rule that cannot match
  anything** counted toward `N rules evaluated, 0 violations`; all nine rule types now report
  their own inertness — a matcher selecting no node, an edge kind the graph does not have, a
  `check` with no threshold, a `source_root` with no module (#172). An **exemption whose
  `until:` has passed** kept suppressing in silence; a passed ISO deadline on an entry that is
  still suppressing something is a finding, the same deadline grammar is shared with the flow
  guards' exclusions so `flow.yml` and `rules.yml` cannot promise different things, and expiry
  never changes what is suppressed — a build reddening because a calendar day passed has no
  commit behind it. And a **fact the audit never checked** was invisible behind a count of what
  it did find (#173). Every one of these is reported at `warn` unless something in the tree is
  actually wrong, so a green project stays green on upgrade; `--fail-on-warn` and
  `docs audit --fail-if unverified>N` are the levers for a project that wants them enforced.
- **Three checks that reported green over work they had not done (BDL-061 S2).**
  An incremental `reindex` now re-extracts imports for the code files it touched,
  drops those of files that disappeared and rebuilds the derived `depends_on` set
  (marked `extra.derived='imports'`, so a graph-declared edge is never collateral
  damage) — a boundary violation introduced between two incremental runs is caught
  without a full rebuild. `sync-check` builds pairs for **any** node that declares
  `docs:`, falling back to the files its `source:` owns when annotations yield none,
  and names whatever is still uncovered with a reason instead of printing nothing
  (275 of 279 declared pairs checked on this repository, 4 named). `lint` without a
  reindex opens the index read-only and refuses a missing one, where it used to
  create an empty database and report `0 violations` against it.
- **Two lint rules could never match (#172).** `from:` is compared against the
  indexed source path and `to:` against the dotted import path, so a `to:` written
  `src/pkg/**` matched nothing, ever — and the rules reference taught that form. Both
  vocabularies are now stated in the reference, a `to:` covering a package also covers
  a bare import of it, and a glob matching zero candidates anywhere in the index is
  reported as a `rule_liveness` warning, as is an exemption that suppresses nothing.
  `forbid_import` gains `exempt[]` entries, each of which must carry `reason` and
  `until`.
- **The Gate's own instruments on a non-UTF-8 image.** `sync-check --since`,
  `diff --since`, the contributor activity read and the federation export decoded the
  two sides of a comparison by different rules — the current file explicitly as UTF-8,
  the other side with whatever the image's locale said — so an ambient `latin-1`
  reported drift in an untouched file and an ambient `ascii` raised out of a command
  that runs inside `beadloom ci`. Each site now decodes both sides through one stated
  codec. The digest of a valid UTF-8 file is unchanged, so no stored baseline moves.
- **`bd` and `git` probes.** Both subprocess seams state their codec instead of
  inheriting the ambient locale, and `bd` failing for any reason — missing, not
  executable, wedged past its timeout, undecodable — is now a `skip` that says why
  rather than an error that blocks the edit.
- **`docs audit` read numbers out of identifiers (#169).** A line is tokenized on
  whitespace and only a token whose whole core is a number is a candidate, so
  `BDL-061.33` is no longer an `mcp_tool_count` of 33 and `6,390` is read whole.
- **`config-check --fix` may only rewrite what Beadloom wrote (BDL-UX #186).** The role
  adapters were the one kind left out: `refresh_composed_adapters` rewrote
  `.claude/agents/<role>.md` unconditionally, so doing what the command's own closing line
  said undid what the line above it promised, and the re-check then printed *Agent-config in
  sync — no blocking drift* at exit 0 over the deletion. An adapter Beadloom cannot prove it
  wrote — `hand_edited`, and `unverified` too, which is the worse case because it is only a
  warning — is now **declined**: left byte-identical, named in the output, its finding still
  standing. Every file a `--fix` run creates or rewrites is named, measured against the disk
  rather than taken from each writer's account of itself, and the closing advice stops
  offering `--fix` for a finding it will decline.

### Known limitations

Measured and open at release, listed here rather than left to be discovered. **Seventeen beads of
this epic are open in the tracker** (counted with `bd list --status open --json`, excluding the
epic row and the swarm placeholder); the nine below are the ones an adopter will meet.
Three limitations this section carried while the cycle was unreleased — the `incomplete`
verdict having no `--json` counter, the `measurable-goal` numeral detector, and the reference
leg reading a line rather than a sentence — are fixed above, inside this same cycle.

- **A virgin `beadloom init` leaves `beadloom ci` red (BDL-UX #192, filed by this release's own
  artifact verification).** Measured on the built 3.0.0 wheel in a fresh virtual environment,
  against a scratch TypeScript project with one file under `src/`: `beadloom init --yes --mode
  bootstrap` exits 0 and writes a graph of 2 nodes and **0 edges**, then `beadloom lint
  --strict` exits 1 with `domain-needs-parent:require:error:::src:` and `beadloom ci` exits 1.
  The two halves of one command disagree — the classifier writes a `src` node of kind `domain`
  and no edges at all, while the rule generator writes `domain-needs-parent` whenever any node
  is a domain. It is not new in 3.0.0; it had never been measured, because everything this
  project measures runs on this project, whose graph has been hand-authored since BDL-008.
  **Remedy until it is fixed:** add the edge by hand — an `edges:` entry `{src: <domain>, dst:
  <root ref_id>, kind: part_of}` in `.beadloom/_graph/services.yml` — and run `beadloom
  reindex`. Plain `beadloom lint` (without `--strict`) exits 0 throughout, so a pipeline that
  has not adopted the Gate is unaffected.
- **`bd list --json` returns a filtered view as a bare list, and nothing says it filtered
  (BDL-UX #187 of 2026-08-25 — External, `steveyegge/beads`).** Measured while fixing `beadloom active-sync`:
  the default returns 38 rows of this repository's 709 with zero closed beads, while
  `--status closed` returns 50, and the payload is a bare JSON array with no envelope — so
  there is nowhere for the tool to say a filter was applied, and nothing does. A consumer
  cannot tell a complete answer from a partial one, and the partial one looks complete.
  Beadloom's own reads now ask for `--all -n 0`; **a project scripting `bd list --json` must do
  the same**, and any count computed from the default is a count of the first page.
- **`beadloom setup-agentic-flow` recomposes a hand-edited role adapter without asking (BDL-UX
  #191), which is the command an upgrader runs.** `config-check --fix` learned one rule in this
  release — rewrite only what Beadloom can prove it wrote — and declines a hand-edited
  `.claude/agents/<role>.md`. The scaffold did not learn it: `setup-agentic-flow` calls
  `generate_adapters(config, project_root)` with no `preserve=`, so the same hand edit `--fix`
  declines is overwritten by the command `--fix`'s own remediation points at. It is recorded as
  undecided rather than as a defect with an obvious fix, because the two commands have
  genuinely different contracts — a repair must not destroy, while a scaffold may reasonably
  reinstate the shipped flow — and nothing today states which is intended for the third
  artifact kind. **Until it is decided: copy any hand-edited role adapter aside before you
  re-scaffold**, or keep your additions in the project layer under `.beadloom/flow/roles/`,
  which is appended verbatim and never overwritten.
- **The commit gate cannot see a neighbour's hunk inside a file the committer owns
  (`beadloom-mr2l.81`).** `sync-check --staged` judges the paths a commit stages, so work
  swept in from a shared working tree — inside a file the committer legitimately touches,
  because `git add -p` is not available to an agent — is *inside* the region the gate judges.
  Measured: `not_checked_outside_commit` reads 0 and the file is named as staged, so the hook
  prints a confident "0 file(s) outside this commit were not judged" over a commit carrying
  someone else's work. Nothing the hook can read distinguishes the two, because the index does
  not record who wrote a line. The mechanism that would catch it — comparing the staged paths
  against the scope the committing bead declared — needs four decisions taken first, starting
  with how the hook learns whose bead is committing.
- **The commit-scoped hook type-checks a surface the project never declared typed
  (`beadloom-mr2l.82`).** Its mypy leg runs over the staged `src/` **and** `tests/` files,
  while this project's declared type surface, its `pyproject.toml` strictness and its CI are
  `src/` alone. Measured on the commit that exposed it: eight mypy errors in two files, all
  eight pre-existing and reproducing byte for byte on the previous revision, printed over a
  commit that introduced none of them. So the hook holds `tests/` to a standard the Gate does
  not enforce and will warn on nearly every commit that touches a test — and a warning nobody
  is expected to act on is how the next warning gets read. The leg is `warn` in the default
  mode and blocks nothing; **under `--mode block` it blocks**, which is what raises this for an
  adopter who installed the blocking hook.
- **Windows is unverified by decision (`beadloom-mr2l.60`).** The product carries zero
  `sys.platform` and zero `os.name` branches, so it is either genuinely portable or has never
  been asked, and an all-green Linux pipeline cannot tell those apart. A Windows CI leg was
  built and withdrawn on measured cost (~16-28 runner-minutes per pull request, and the
  pipeline's critical path), so the Windows verdict for the flow guards is composed from
  `ntpath` plus a refusal proved branchless rather than measured on a runner — and the known
  defect it points at, a backslash refusal that would refuse every edit on a Windows harness,
  is pinned as a strict `xfail` rather than fixed. **Nothing here claims Windows support.**
- **`measurable-goal` bought precision with recall, and its historical debt is unpaid
  (`beadloom-mr2l.71`).** The re-scope above took this repository from 154 findings of 235
  goal statements to **4 of 232**, measured. The stated cost: 27 of the 150 newly-accepted
  statements name no witness either, so the check now decides nothing about them. And the four
  that remain are all in closed epics, whose goals cannot be made measurable retroactively —
  the historical exclusion that would resolve them is a design decision that has not been
  taken, so the four stand as findings.
- **56 of 243 planning documents (23%) are in a kind none of the four content checks enters** —
  BRIEF (11), PLAN (42) and SUMMARY (3), measured at release — because the shipped templates
  for those kinds carry no Goal section, no Reason column, no Risks and no Open Questions, and
  BRIEF is the kind every `bug`, `task` and `chore` uses. Whether to give those templates the
  rows or to place those kinds outside the four checks is a product decision with a migration
  behind it, and **it has not been taken**. What changed in this release is that the state is
  printed rather than inferred.
- **`scenario-coverage` checks that a scenario NAMES a bead, never that the bead exists.**
  Reading the tracker from the rule engine would make a domain depend on the application layer.
  The limit travels on the findings that would otherwise imply otherwise. Only structure is
  parsed, so a scenario that binds correctly and asserts nothing counts as coverage — whether
  its assertions would notice a defect is the mutation duty's question, not this rule's.

## [2.2.0] - 2026-08-20

**Interactive architecture + a graph that stops lying.** The portal renders both the
repository's architecture and the cross-service landscape as interactive graphs — and
dogfooding that view exposed four defects in how the graph was built, each of which made
it report something untrue with a straight face. Those are fixed at the root.

**Requires `mcp >= 2.0`** — breaking by dependency, not by API.

### Added
- **Interactive architecture and landscape views (BDL-060 S4).** `beadloom docs site`
  now renders both the repository's own architecture and the cross-service landscape
  as Cytoscape + ELK graphs, each fed by a deterministic `public/*.data.json`
  artifact, with the previous Mermaid versions kept as `*-diagram.md` fallbacks.
  Domains are compound boxes holding their features and components; nodes sit in
  canonical layer lanes, so a healthy dependency points down and one that points up
  or cross-cuts is drawn as a layering concern. Clicking a node opens its card
  (kind, summary, layer, symbol count, doc freshness, lint status, dependency lists,
  documentation links) and highlights its blast radius; clicking a landscape edge
  opens the contract behind it — protocol, routing identity, producer and consumer,
  verdict, and the GraphQL field surface or AMQP JSON-Schema body, rendering
  `undeclared` rather than an empty-looking success when a surface was never
  declared. Filters narrow by kind, domain, layer, protocol and health.
- **Declared runtime coupling reaches the architecture view.** A `uses` edge — a
  component that shells out to the published CLI, or one that reads a file another
  writes — is coupling no import analysis can see, so it is authored in the graph.
  Nodes now carry `uses` / `used_by` beside their import lists, kept separate and
  drawn dotted, and never flagged as a layering concern: crossing a process boundary
  to call a published interface is not the same as binding to a module at import
  time. The view previously discarded these edges entirely, so authored
  architectural intent already in the graph never reached the picture.
- **Atomic graph-YAML writes (BDL-060 S1).** Every write to `.beadloom/_graph/*.yml`
  goes through `write_yaml_atomic`, so an interrupted command can no longer leave a
  half-written graph behind.
- **Typed GraphQL contract surface (BDL-060 S2).** Tier-A extraction of field types,
  nullability/list wrapping, arguments and subscriptions, with a native breaking-change
  verdict. `graphql-core` is optional: without it the scanner falls back to the honest
  name-level surface rather than pretending to type information it does not have.
- **AMQP message-body contracts (BDL-060 S3).** JSON-Schema bodies with a native
  body-diff verdict, plus optional AsyncAPI ingestion.

### Changed
- **Requires `mcp >= 2.0`.** The MCP server was migrated to the 2.0 low-level API:
  handlers are supplied at construction (`Server(on_list_tools=…, on_call_tool=…)`)
  rather than through the 1.x `@server.list_tools()` decorators, results are protocol
  models (`ListToolsResult` / `CallToolResult`), and `Tool.inputSchema` is now
  `input_schema`. Because 2.0 no longer wraps handler exceptions, the server classifies
  dispatch failures itself — an unknown tool or missing `ref_id` comes back as
  `CallToolResult(is_error=True)` with a correctable message instead of a protocol error.
- **The TUI dashboard paints immediately.** The debt score and git activity moved to a
  background worker with their own SQLite connection; the gauge shows `Debt: computing…`
  and the activity panel `Analyzing git history…` until real values arrive, instead of
  holding a blank terminal for seconds on a large repository.
- **Test mapping walks the project once.** `map_tests` replaced a recursive glob per
  framework pattern with a single pruned walk that skips dependency, VCS, cache and build
  trees (`node_modules`, `.venv`, `vendor`, `.git`, `dist`, `build`, …) — those hold no
  first-party tests and could previously be attributed to project nodes.
- **Dependency refresh.** mypy 1.19→2.3, textual 7.5→8.2, rich 14→15, ruff 0.15→0.16,
  pytest 9.0→9.1; site: echarts 5→6 with vue-echarts 7→8, elkjs 0.9→0.12,
  cytoscape 3.30→3.34, mermaid 11.4→11.17.

### Fixed
- **Symbols and dependencies were attributed by raw path prefix (BDL-UX #144, #157).**
  A node's `source` is a prefix and graphs nest, so a child's files counted against
  its parent too — which is why carving a subpackage into its own node never
  relieved the parent, the very remedy a size limit exists to prompt. A source
  naming a package's `__init__.py` was read as a lone file, so five nodes reported
  **0 symbols** while their packages held 228. Both had one root and are fixed once:
  a file belongs to exactly one node — the most specific whose `source` covers it —
  shared by `max_symbols`, `max_files`, the architecture view, node pages and import
  attribution, so no two surfaces can disagree. That unanimity of five wrong readers
  is exactly what kept it invisible. Measured here: `application` 284 → 150, `graph`
  257 → 61. `domain-size-limit` is recalibrated 290 → 180 as a consequence of the
  metric changing meaning, with the signal the new one does not carry (bounded-context
  size by subtree) filed as #158 rather than folded into the threshold.
- **An import resolved to the enclosing directory's node, not the file's owner.**
  Target resolution converted a dotted path to an extension-less directory path, which
  can never match a node whose source is a file — so feature- and component-level
  dependencies were collapsed into their domain.
- **Imports below a file's top level were never extracted (BDL-UX #159).** All nine
  language extractors walked only the module's top-level statements, so an import
  inside a function, a class body, an `if TYPE_CHECKING:` guard or a `try:` block was
  invisible — precisely where an import is placed to defer cost or to break a cycle.
  On this repository that hid **460 nested imports, 231 of them first-party**, about a
  third of the total, leaving `no-dependency-cycles` and `forbid_import` blind to the
  edges they exist to judge. Making them visible surfaced six real boundary violations
  at once, all one pattern: domain and application code reaching up into `services` to
  introspect the live CLI surface. Fixed by inverting that through a new
  `infrastructure/surface_registry` port whose contract is **unknown is not zero** — a
  surface nobody provided reports "not verified", never a plausible count.
- **The architecture view discarded every declared `uses` edge**, so authored
  architectural intent already present in the graph never reached the picture.

  Together these took the dependency graph from 14 to 156 derived edges. Every node
  still reporting no dependency was then audited and cross-checked independently:
  all explained, none unexplained.
- **A fresh install could segfault mid-reindex (BDL-UX #150).** `tree-sitter` carried no
  upper bound, so a new install paired a newer core with grammar wheels built against an
  older ABI — grammar wheels only declare their core requirement under a `core` extra that
  a normal install never activates. The pairing survives loading and small parses and
  crashes partway through a real repo-wide reindex, which is how it reached users without
  tripping a gate. Pinned `tree-sitter>=0.25,<0.26`, and `tests/test_grammar_guard.py` now
  fails both if the pin loses its ceiling and if the environment running the suite falls
  outside the declared range.

## [2.1.0] - 2026-06-15

**Reference-documentation freshness + positioning refresh.** A minor, backward-compatible
release: Beadloom now guards the freshness of overview/reference docs (READMEs, guides)
that aren't paired to a code symbol, and the public docs lead with the data-core positioning.

### Added
- **`docs audit` in the Gate (BDL-057).** `beadloom docs audit` is promoted out of
  `[experimental]` and runs inside `beadloom ci` as a blocking step (fails on `stale>0`):
  stale numeric/version facts in prose (version, node/edge counts, MCP-tool/CLI-command
  counts) are caught before merge.
- **`reference` doc kind with `watches:` (BDL-057).** A doc opts in with
  `<!-- beadloom:watches=cli,graph,flow.yml -->`; `sync-check` computes a coarse aggregate
  hash over the watched surface and reports an advisory `surface_drift` (warn-only — never
  blocks), cleared by `sync-update`. New `reference_state` table; the symbol-pair
  `sync_state` logic and the reason-masking/fixpoint invariant are untouched.
- **`docs_audit.ignore` config key (BDL-057).** Targeted suppression of false-positive fact
  matches in `.beadloom/config.yml` (`{path, fact, value}` triples) plus per-fact tolerances.
- The multi-agent development process is now documented bilingually at
  `docs/guides/multi-agent-development.md` (+ `.ru`), on the VitePress portal.

### Changed
- **Positioning (BDL-056).** README (en/ru) rewritten to "the source of truth about your
  code — its architecture, contracts, and documentation," with a single Gate enforcing it
  the same way for people and agents.
- **Writing-quality standard** added to the CORE tech-writer role, so documentation quality
  is reproducible by the agent rather than ad hoc.
- The 11 remaining skeleton SPECs are filled with code-accurate prose.
- Doc fixes: `getting-started` drops the non-existent `--non-interactive` flag; the
  architecture domain count is corrected; `CONTRIBUTING` gains a release-process section.

### Removed
- The generated VitePress `site/` content tree is **no longer committed** — it is regenerated
  by CI and the deploy workflow (`beadloom docs site`). Only the hand-authored shell
  (`.vitepress/config.mjs`, `.vitepress/theme/**`, `package*.json`) stays tracked.
- The accidentally-committed team presentation deck (`docs/presentations/`).

Backward-compatible (MINOR): repositories without `watches` annotations and with
audit-clean docs are unaffected; `reference_state` ships with a migration guard.

## [2.0.0] - 2026-06-14

**Beadloom 2.0 — the self-governing, configurable, tool-agnostic agentic dev loop.**
A major release consolidating BDL-049/050/051/053/052. Headline: Beadloom now
applies its own architecture-as-code thesis to itself (no shadow code, no stale
docs — enforced by deterministic gates), and the packaged multi-agent flow is
configurable per stack/architecture/tool (Claude Code + Cursor).

**Breaking changes (why MAJOR):**
- The AI tech-writer harness moved `tools.ai_techwriter` → `beadloom.ai_agents.ai_techwriter`
  (invoke `python -m beadloom.ai_agents.ai_techwriter`); the BDL-047/048 Python
  vendoring in `setup-ai-techwriter` is retired (harness ships in the wheel).
- `module-coverage` lint promoted to `severity: error` — a repo with an
  unclassified `src` module now fails `beadloom ci` (previously a warning).
- `setup-agentic-flow` role files are now composer-owned (generated from
  `.beadloom/flow.yml`); hand-edits are recomposed.

Phase "Usable doc-flow + role configurator" (BDL-052): makes the packaged
multi-agent flow **tool- and stack-agnostic** and adds a **local-primary**
enforcement layer. (S1) a blocking **pre-push Beadloom Gate** hook runs the full
`beadloom ci` on every push and blocks on red (`git push --no-verify` is the
documented escape hatch), with the coordinator Gate-loop + explicit parallelism.
(S2) restored + modernized the CORE `dev`/`test`/`review`/`tech-writer` role
protocols. (S3) the **role configurator**: a repo declares `.beadloom/flow.yml`
(`architecture: ddd|fsd` + `stack` + `tools` + `quality`) and Beadloom **composes**
each role from CORE + the selected architecture overlay + stack overlays, then
writes a per-tool **adapter set** — `.claude/agents/*` for Claude Code and
`.cursor/agents/*` (+ a Cursor orchestrator pointer) for Cursor — at parity;
`config-check` byte-guards every composed adapter against `compose_role(...)`.
(S4) **symbol-level scope** for the AI tech-writer: a changed file no longer
fans out to every linked doc — a doc is rewritten only when it references a
symbol whose body changed (unioning new-side edits AND old-side removed/renamed
defs so a doc naming a deleted symbol is still KEPT), conservative when
attribution is unavailable. (S5) the CI `ai-techwriter` job runs per-doc repair
in a **bounded parallel session pool** (`HarnessConfig.max_parallel`, default 3)
with per-session 429/5xx **exponential back-off** and a uv-dependency + Beadloom-
index **cache** (behaviour unchanged vs sequential; folded in stale order so the
verdict is identical). (S6) `beadloom active-sync --stage` (restage the touched
files). Result: local authoring is tool-agnostic and Gate-enforced, CI is the
fallback/true enforcement, and the same canonical flow runs on Claude Code +
Cursor.

### Added (BDL-052)
- **Pre-push Beadloom Gate** — `beadloom install-hooks --pre-push` installs a hook that runs `beadloom ci` (reindex → `lint --strict` → sync-check → config-check → doctor) and blocks the push on red; fail-safe (no-op without `beadloom` on `PATH`); `git push --no-verify` overrides
- **`.beadloom/flow.yml` + `flow_config.py`** — `FlowConfig` (frozen) + `build_flow_config` / `load_flow_config` / `load_flow_config_or_default` / `resolve_flow_config` (flag → flow.yml → default) + `detect_stack`; strict validation naming the bad value + allowed set (`FlowConfigError`). Supported: tools `claude`/`cursor`; architecture `ddd`/`fsd` (exactly one); stack `python`/`fastapi`/`javascript`/`typescript`/`vuejs`
- **`role_composer.py`** — `compose_role(role, *, architecture, stack)` = CORE + one architecture overlay + sorted stack overlays (byte-deterministic); `compose_all_roles`; FSD at parity with DDD
- **`role_adapters.py`** — `generate_adapters(config, project_root)` writes the per-tool adapter set(s) (`claude` → `.claude/agents/*`; `cursor` → `.cursor/agents/*` + `.cursor/rules/beadloom-flow.md`); the single writer the drift-guard verifies against
- **`beadloom setup-agentic-flow --tool/--architecture/--stack`** — compose + write the configured adapters (defaults `claude`/`ddd`/auto-detected); `config-check`/`--fix` validate `flow.yml` and recompose drifted adapters (`_composed_adapter_drifts` / `refresh_composed_adapters`)
- **AI tech-writer symbol scope** (`ai_techwriter/symbol_scope.py`) — narrows the stale set to docs that reference a changed symbol (git hunks ∩ Python `def`/`class` ranges, both diff sides); an empty intersection drops AND baselines the pair so `sync-check` still reaches 0
- **AI tech-writer bounded parallel + back-off** (`ai_techwriter/runner.py` pool keyed on `HarnessConfig.max_parallel` default 3; `ai_techwriter/backoff.py` `RateLimitError`/`retry_with_backoff`) + CI uv-dep + index caches
- **`beadloom active-sync --stage`** — restage the touched `ACTIVE.md` + `.beads/issues.jsonl`

### Known limitations (BDL-052)
- **Orphaned adapters not drift-guarded.** `config-check`'s composed-adapter check iterates only the tools named in `.beadloom/flow.yml`. If a tool is dropped from a narrowed `flow.yml`, the previously-scaffolded adapter set (e.g. `.cursor/agents/*`) is left un-checked and un-recomposed. A follow-up bead tracks an orphaned-adapter lint; until then, remove a dropped tool's adapter directory by hand.

Phase "Tracker / ACTIVE coherence hook" (BDL-053): makes each epic's `ACTIVE.md`
bead-status table **correct by construction** instead of by coordinator
discipline. New `beadloom active-sync` reconciles every epic's table FROM `bd`
(the source of truth) — rewriting each Status cell to match the bead's `bd`
status while preserving a richer coordinator note when its state agrees — and
re-exports the tracked `.beads/issues.jsonl`. It is wired into the pre-commit hook
(both `warn` and `block` templates) as a **guarded auto-fix step** that restages
the touched `ACTIVE.md` + jsonl so every commit is coherent. The reconcile core
(`application/active_table.py`) is the SAME tolerant, fail-safe parser the MCP S4
`checkpoint` / `complete_bead` tools use for single-row updates. **Safe no-op by
construction:** with no `ACTIVE.md` table, no `bd`, or an untracked jsonl, the
command (and the hook step) exits 0 and changes nothing — so it works
out-of-the-box for every adopter and never blocks a commit.

### Added (BDL-053)
- **`beadloom active-sync`** (`services/cli.py`) — reconcile each epic's ACTIVE.md bead-status table from `bd`. `--epic KEY` scopes to one epic; `--check` reports drift on a throwaway copy without writing (exit 1 on drift, 0 clean); `--json` emits `{changed_files, drifted_rows[{path,bead_id,old,new}]}`; `--no-export` skips the jsonl sync. Default (fix) mode rewrites drifted Status cells and best-effort runs `bd export -o .beads/issues.jsonl` (only when that file is git-tracked). No-op contract: no ACTIVE table / no `bd` / untracked jsonl → exit 0, zero behavior change
- **`application/active_table.py` reconcile core** — `reconcile_active_tables(project_root, bd_statuses, *, epic=None)` (pure with respect to `bd`: the caller injects the status map) returns a `ReconcileResult` (`changed_files`, `drifted_rows`); `bd_status_to_cell` documents the `bd`-status → Status-cell map (`closed → ✓ done`, `in_progress → in progress`, `blocked → blocked`, `open`/`ready → ready`; unknown → `None`). Classified as the new `active-table` **component** node with its own DOC.md
- **Pre-commit hook ACTIVE / tracker coherence step** — both `install-hooks` templates (`warn` and `block`) gained a guarded final step that runs `beadloom active-sync` and restages `.claude/development/docs/features/**` + `.beads/issues.jsonl` only when both `bd` and `beadloom` are installed. Never blocks the commit; a complete no-op in any repo without `bd`/ACTIVE

Phase "Beadloom governs itself" (BDL-051): closes the graph-discipline gap so
Beadloom's own architecture is **honest-by-construction**. Three threads land
together: (1) a new **`component` node kind** — an internal/infra building block
that earns a node + a `DOC.md` (the mirror of a `feature`'s `SPEC.md`), attributed
in code with `# beadloom:component=<id>`; (2) a **`module-coverage` lint** promoted
to **`severity: error`** (it supersedes the advisory `unregistered-feature-candidate`
sprawl-lint): every `src/beadloom/**.py` module with ≥1 symbol is either a tracked
node (feature/component, or under a node's `source` — incl. a **directory** source
like `tui/`) or named on a minimal, **visible** `exempt:` list in `rules.yml` —
**no shadow code**, and a new untracked module now **fails `beadloom ci`**; (3) the
AI tech-writer harness moved out of `tools/` into a first-class
**`ai_agents/ai_techwriter` domain** shipped inside the wheel (adopters run
`python -m beadloom.ai_agents.ai_techwriter` — **no Python vendoring**). ALL src
modules were classified (**21 new feature/component nodes** + the seeded exempt
list). The MCP `checkpoint` / `complete_bead` process-tools now **maintain the
`ACTIVE.md` status table** correct-by-construction. **Honest framing:** the lint is
the enforcement; this epic dogfooded the whole model on Beadloom itself.

### Added (BDL-051)
- **`component` node kind** — a tracked internal/infra building block with a `part_of` edge to its domain, a `source: <file>`, and a `docs: <DOC.md>`; attributed via `# beadloom:component=<id>` (the mirror of `# beadloom:feature=`). 10 component nodes: `graph/{loader,contracts,sdl}`, `context-oracle/context-builder`, `doc-sync/doc-indexer`, `infrastructure/{db,health,git-activity,mcp-tools}`, `services/bd-seam` (BDL-051 / S3a/S3b)
- **`ai_agents/ai_techwriter` domain** — the deterministic, seam-isolated PR-triggered doc-refresh harness, moved from the retired `tools/ai_techwriter` repo-tooling package INTO the installed `beadloom` package (graph-tracked, lint-governed, shipped in the wheel). Behaviour is the BDL-049/050 model byte-unchanged; adopters invoke `python -m beadloom.ai_agents.ai_techwriter`. A `core-no-import-ai-agents` / `application-no-import-ai-agents` `forbid_import` pair keeps it a **leaf consumer** (BDL-051 / S2)
- **11 feature `SPEC.md` + 10 component `DOC.md`** filled — the newly-classified capabilities (`site-generation`, `ci-gate`, `code-indexer`, `route-extraction`, `test-mapping`, `sync-check`, `snapshot`, `config-check`, `branch-protection`, `agentic-flow-setup`, `ai-techwriter-setup`, `ai-techwriter`) and the component docs (BDL-051 / S3b + the docs wave)

### Changed (BDL-051)
- **`module-coverage` lint is now `severity: error`** (was `warn`) — with every src module classified, a new untracked module fails `beadloom lint --strict` / `beadloom ci`. It supersedes the older `unregistered-feature-candidate` advisory sprawl-lint with a whole-tree check; a node's `source` may be a **directory** (dir-source coverage — the `tui` service covers all of `src/beadloom/tui/`) (BDL-051 / S3a)
- **No Python vendoring in `setup-ai-techwriter`** — the scaffold no longer copies harness Python into a target repo (the BDL-047/048 `HARNESS_MODULES` / `vendor_harness` / `sync_vendored_harness` drift-guard machinery is retired); it emits only the CI wrapper (invoking the packaged module) + the operator artifacts (`recipe.yaml` / `provision-runner.sh`, copied from package data) (BDL-051 / S2)
- **MCP `checkpoint` / `complete_bead` maintain the `ACTIVE.md` status table** — the process-tools update the bead-status table + progress log in `ACTIVE.md` correct-by-construction, not just `bd` comments (BDL-051 / S4)
- **Docs** — the architecture-model guide gained the directory-`source` coverage note + the corrected feature/component example (`code-indexer` is a feature); domain READMEs now index their features + components; the AI tech-writer guide + `services/cli.md` reference the packaged `beadloom.ai_agents.ai_techwriter` module (no `tools.ai_techwriter`) (BDL-051 docs wave)

Phase "CI consolidation" (BDL-050): replaces the three independent PR workflows
(`beadloom-gate.yml` / `tests.yml` / `ai-techwriter.yml`) with **one
`.github/workflows/ci.yml`** on `pull_request → main`. Jobs `gate` ∥ `tests`
(3.10–3.13 matrix) ∥ `site-build` (VitePress build) run in parallel; `ai-techwriter`
has **`needs: [gate, tests, site-build]`** so it runs only when all three are green —
**a broken PR never spends Qwen tokens**. The AI tech-writer harness now classifies
each run into a **verdict** `{ok, flagged, infra}` (discriminator: `tokens > 0`): a
genuine unresolved doc drift (`flagged`) blocks the PR (exit 1), but an **infra
failure** (`infra` — a dead self-hosted runner, an exhausted `$30` quota, a provider
5xx; `tokens == 0`) PASSES (exit 0) with a loud `::warning::` + a best-effort PR
comment, so dead infra never freezes merges. `tests` dropped its `paths:` filter (so
every leg runs on every PR and is a reliable required check); `site-build` is now a PR
check (a VitePress/mermaid/interpolation break is caught **before** it lands on
`main`); the redundant `push: main` gate/tests runs were removed (`main` is green by
construction under strict trunk-based — `deploy-site.yml` is the only `push: main`
job). All workflow actions are Node24-compatible. Branch protection now requires the
**7 consolidated check-runs**. GitLab mirrors the structure via stages
`verify → docs` with the same `needs`. **Honest framing:** still no auto-merge — a
human merges; CI on the PR is the true enforcement; the agent's refresh is a proposal.

### Added (BDL-050)
- **Consolidated `.github/workflows/ci.yml`** — one `on: pull_request → [main, master]` (+ `workflow_dispatch`) pipeline with jobs `gate` (the `beadloom-gate` composite Action) ∥ `tests` (3.10–3.13 matrix) ∥ `site-build` (`beadloom docs site` + `npm run docs:build`) → `ai-techwriter` (`needs: [gate, tests, site-build]`, self-hosted). `concurrency: ci-${{ github.event.pull_request.number || github.ref }}` with `cancel-in-progress: true`. The `ai-techwriter` job body is the BDL-049 model verbatim (loop-guard, `--since merge-base`, `--target pr-branch`, `AI_TW_PAT` push, PR comment) — only the trigger moved into `ci.yml` and the exit code is now verdict-driven (BDL-050 G1/G7)
- **AI tech-writer verdict `{ok, flagged, infra}`** (`tools/ai_techwriter/runner.py::classify_verdict` + `cli.py::_report`) — the discriminator between a doc problem and an infra failure is whether the model produced output (`input_tokens + output_tokens > 0`). `ok` (no-op / clean) and `infra` (`tokens == 0` — process/provider error, 5xx, exhausted quota) → exit 0; `flagged` (`tokens > 0` but docs still dirty: post-refresh `beadloom ci` red / fixpoint not reached / budget exceeded) → exit 1 (the required check goes red). On `infra` the entrypoint also emits a GitHub `::warning::` annotation + a best-effort PR/MR comment so a skipped check is visible. A dead runner / exhausted `$30` quota never freezes merges; a real unresolved doc drift does (BDL-050 G1 / RFC Q1)

### Changed (BDL-050)
- **Required status checks = the 7 consolidated `ci.yml` check-runs.** `onboarding/branch_protection.py::DEFAULT_STATUS_CHECK_CONTEXTS` is now `("gate", "tests (3.10)", "tests (3.11)", "tests (3.12)", "tests (3.13)", "site-build", "ai-techwriter")` (was the single `beadloom-gate`). `enforce_admins: true` + 0 required reviews kept (strict trunk-based; owner self-merges). Re-apply with `beadloom setup-branch-protection` (BDL-050 G2/G4)
- **`tests` un-filtered + required.** The 3.10–3.13 matrix lost its `paths:` filter and runs on every PR, so each leg can be a strict required check without stalling. `push: main` gate/tests runs were removed — `deploy-site.yml` is the ONLY `push: main` job (BDL-050 G2/G5)
- **`site-build` is a PR check** (closes `beadloom-wozp`) — the VitePress build (the BUILD half of `deploy-site`, no Pages deploy) runs on every PR, catching VitePress/mermaid/dead-link/interpolation breaks before they reach `main` (BDL-050 G3)
- **Node24-compatible actions** (closes `beadloom-t7vn`) — `actions/checkout@v5`, `astral-sh/setup-uv@v6`, `actions/setup-node@v5`, `node-version: 22` across the workflows; `deploy-site.yml` opts the whole workflow into the Node24 runtime via `FORCE_JAVASCRIPT_ACTIONS_TO_NODE24: true` as a documented stopgap until `configure-pages` / `upload-pages-artifact` / `deploy-pages` publish Node24 majors — avoids the 2026-06-16 Node20 deprecation (BDL-050 G6)
- **GitLab mirror** — `.gitlab-ci.yml` now consolidates into stages `verify` (`gate` ∥ `tests` ∥ `site-build`) → `docs` (`ai-techwriter` with `needs: [gate, tests, site-build]`), gated on `$CI_PIPELINE_SOURCE == "merge_request_event"`, with the same `AI_TW_PAT` push + verdict exit handling (no `allow_failure` — the verdict IS the gate). Vendored CI templates re-vendored to match (drift-guard green) (BDL-050 G7)
- **Docs** — the AI tech-writer guide (`docs/guides/ai-techwriter.md`) and the agentic-flow guide (`docs/guides/agentic-flow.md`) now describe the consolidated `ci.yml` (needs-ordering), the verdict semantics, and the 7-check branch protection; the team-facing `BDL-AI-AGENTS-ARCHITECTURE.md` was refreshed end-to-end (PR-triggered consolidated model + diagrams) (BDL-050 G8)

Phase "Trunk-based + PR-triggered AI tech-writer" (BDL-049): moves the AI
tech-writer from an `on: push` to `main` trigger to **`on: pull_request` → `main`**,
and the whole dev flow to **trunk-based development**. The agent now runs **once per
PR** against a clean `--since $(git merge-base origin/<base> HEAD)` baseline and
**commits its doc refresh back onto the PR head branch** (`--target pr-branch`,
message `[skip ai-techwriter] …`) + posts a PR comment — code and its doc updates
review and merge in one PR; no orphan doc-PRs. A **loop-guard** (bot author /
`[skip ai-techwriter]` subject → the workflow's `AI_TW_SKIP` early-skip step) stops
the agent's own push from re-triggering the `synchronize` event, and
`cancel-in-progress: true` cancels a superseded in-flight run. GitLab mirrors the
model via `merge_request_event`. This fixes the redundant 1h/768K-token re-refreshes,
the red-`main` window, and the orphan-doc-PR pile-up seen during BDL-047/048.
**Honest framing (not overclaimed):** no auto-merge — a human merges the PR; CI on
the PR (`beadloom-gate` as a **required check** via the new
`beadloom setup-branch-protection`) is the true enforcement; the agent's refresh is a
proposal in the PR.

### Added (BDL-049)
- **`beadloom setup-branch-protection --repo OWNER/NAME [--branch] [--check] [--dry-run]`** — idempotent `main` (or `--branch`) branch protection via `gh api` (declarative `PUT .../protection`): a PR is required (no direct push), the always-on `beadloom-gate` check is a **required status check** (`strict: true`), `enforce_admins: false` + 0 required reviews + `restrictions: null` so the solo owner is never locked out (can self-merge). `--check` (repeatable) overrides the default required-check context entirely; it must match a **real** GitHub check-run name and must NOT be a path-filtered workflow's check (it would not run on every PR → stuck PRs under `strict`). `--dry-run` prints the exact `gh api` call + JSON payload without touching GitHub. New module `onboarding/branch_protection.py` (`build_protection_payload`, `BranchProtectionRequest`, `apply_branch_protection`; injectable `GhRunner` seam for mockable tests) (BDL-049 G6)
- **`--target {branch-pr,pr-branch}` on the AI tech-writer harness** (`tools/ai_techwriter`) — `pr-branch` (the `on: pull_request` path) commits the refresh **onto the existing PR head branch** + posts a PR/MR comment (`GitHubPRBranchPublisher` / `GitLabPRBranchPublisher`), resolving the PR/MR from the CI env; `branch-pr` (the default, for manual `workflow_dispatch` with no PR context) keeps the original branch-cutting + open-PR behaviour (BDL-049 G4)

### Changed (BDL-049)
- **AI tech-writer triggers on `pull_request` to `main`/`master`, not `push`.** `.github/workflows/ai-techwriter.yml` now fires on `pull_request` (`opened`, `synchronize`, `reopened`); the `push: branches:[main]` trigger is removed. `--since` is `git merge-base origin/$BASE_REF HEAD` (fallback: the PR base SHA) — exactly "what this PR changed" — replacing `--since github.event.before`. A **loop-guard** step skips the run (`AI_TW_SKIP=1`) when the PR head commit's author is `beadloom-ai-techwriter` OR its subject contains `[skip ai-techwriter]`. `concurrency` now sets `cancel-in-progress: true` (a new commit cancels the older in-flight run for that PR). `workflow_dispatch` is kept as a manual fallback and uses the `--target branch-pr` path (BDL-049 G2/G3/G5/G8)
- **GitLab CI mirrors the model** — the `ai-techwriter` job in `.gitlab-ci.yml` now runs on `rules: $CI_PIPELINE_SOURCE == "merge_request_event"`, computes `--since` from `git merge-base origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME HEAD` (fallback `$CI_MERGE_REQUEST_DIFF_BASE_SHA`), publishes `--target pr-branch` onto `$CI_MERGE_REQUEST_SOURCE_BRANCH_NAME`, and applies the same loop-guard. The vendored CI templates (`onboarding/templates/ai_techwriter/{github-workflow,gitlab-ci-job}.yml`) mirror both platforms (BDL-049 G7)
- **Vendored coordinator flow is now trunk-based** — `CLAUDE.md` §6 (Git) and the vendored `.claude/commands/coordinator.md` describe feature-branch + one PR to `main` + merge-when-green, re-vendored so the BDL-048 drift-guard stays green and `setup-agentic-flow` scaffolds the trunk-based flow into any repo (BDL-049 G1)
- **Docs** — the AI tech-writer guide (`docs/guides/ai-techwriter.md`) and the agentic-flow guide (`docs/guides/agentic-flow.md`) now describe the PR-triggered / trunk-based model (merge-base `--since`, `--target pr-branch`, loop-guard, `cancel-in-progress`, `workflow_dispatch` fallback, GitLab MR mirror, `setup-branch-protection`) (BDL-049 G10)

Phase "Agentic-flow packaging" (BDL-048): packages Beadloom's proven solo
multi-agent dev flow into the product. One command (`beadloom setup-agentic-flow`)
scaffolds the flow into any repo — the role subagents + slash skills vendored
**byte-identical** to Beadloom's own live `.claude/` (drift-guarded), with the
`CLAUDE.md` auto-regions generated per-project — and `config-check` now
drift-checks (and `--fix` restores) those scaffolded flow files. Four MCP
**process-tools** (`task_init` / `bead_context` / `complete_bead` / `checkpoint`)
make the flow's deterministic steps callable from ANY MCP client; the MCP catalog
is now **18 tools**. **Honest boundary (not overclaimed):** MCP serves
deterministic process-tools, NOT orchestration — the coordinator + Agent-spawn
stay Claude-Code-native/harness; `complete_bead` is advisory-strong; the single
source of TRUE enforcement remains `beadloom ci` in CI. Additive — no schema bump.

### Added (BDL-048)
- **`beadloom setup-agentic-flow [--project DIR] [--force]`** — one-command, idempotent scaffold of the packaged multi-agent dev flow into a repo (in the `setup-*` family). Drops `.claude/agents/{dev,test,review,tech-writer}.md` + `.claude/commands/{coordinator,task-init,checkpoint,templates}.md` **vendored byte-identical** from package-data assets (drift-guarded against the live `.claude/`), plus a `.claude/CLAUDE.md` whose auto-regions are generated for THIS project (name / stack / version — version from Beadloom's `__version__`) via the existing `refresh_claude_md` machinery. A matching file is left alone, a hand-edited file is skipped (reported as such) unless `--force`; user prose outside the CLAUDE.md auto-regions is never touched. New module `onboarding/agentic_flow_setup.py` (`scaffold()` + `sync_agentic_flow()` drift guard) (BDL-048 G1)
- **`config-check` covers the scaffolded flow** — when a repo has the agentic flow scaffolded, `config-check` byte-compares each vendored `agents/*` + `commands/*` file against the shipped template, and `--fix` re-drops them (`config_sync.refresh_agentic_flow_files`, gated on the flow already being present — never forced onto a repo that did not adopt it) alongside refreshing the CLAUDE.md auto-regions (BDL-048 G1)
- **Four MCP process-tools** on `services/mcp_server.py` (catalog 14 → 18) — deterministic, refusable operations over the substrate, callable from any MCP client (tool-agnostic via `setup-mcp`). They do NOT orchestrate or spawn sub-agents:
  - **`task_init(type, key)`** — scaffold the docs folder + per-type skeletons (PRD/RFC/CONTEXT/PLAN/ACTIVE or BRIEF/ACTIVE) + a valid 4-role bead DAG (dev → test → review → tech-writer) via `bd`.
  - **`bead_context(bead)`** — ONE payload: `ctx` + `why` + a CONTEXT.md/ACTIVE.md excerpt + the active architecture rules for the bead's area (resolves the bead's graph ref from `bd show`); read-only.
  - **`complete_bead(bead, run_tests=true)`** — the **refusing gate**: runs `beadloom ci` (reindex → lint → sync-check → config-check → doctor, via `application/gate.run_ci_gate`) + the test suite; **on PASS** closes the bead (`bd close --suggest-next`), **on FAIL REFUSES to close** and returns the findings. Advisory-strong, not the true enforcement point.
  - **`checkpoint(bead, text)`** — `bd comments add` + a best-effort timestamped ACTIVE.md note.
- **`services/bd_seam.py`** — a thin, mockable wrapper over the `bd` (beads) CLI (`run_bd()` → `BdResult`; `BdUnavailableError` with a clear message when `bd` is absent), so the bead-touching process-tools are testable without a real `bd` binary (BDL-048)
- **Getting-started guide** `docs/guides/agentic-flow.md` — the packaged flow, `setup-agentic-flow` (scaffold / idempotency / `config-check --fix`), the four process-tools (and that `complete_bead` refuses red), the tool-agnostic angle, and the honest boundary (orchestration stays in the harness; CI is the true enforcement) (BDL-048 G7)

Phase F4.1 "AI tech-writer in CI" (BDL-047): closes the DocAsCode loop at the *fix*
step. Beadloom already detects doc drift honestly; F4.1 adds automated remediation —
on push to `main`/`master`, a deterministic, platform-agnostic harness
(`tools/ai_techwriter/`) drives a **Goose** agent + **Qwen3.7-Plus** (external API)
to rewrite ONLY the drifted docs, verifies freshness to a fixpoint, runs
`beadloom ci`, and opens a **PR/MR for human review** (never auto-merges; flagged
"⚠ needs human" if the gate is not green). Runs on a self-hosted VPS runner where
the API key + Goose live; dual-platform (GitHub Actions + GitLab CI), first-class.
Dogfood-proven on the real VPS runner (refresh PR merged). Honesty preserved:
`sync-check → 0` proves *freshness*, the human PR review proves *correctness*. Only
two additive core changes (a non-interactive `sync-update` and a `sync-check --since`
primitive) + one new `setup-*` command; no schema bump.

### Added (BDL-047 / F4.1)
- **`beadloom sync-check --since <git-ref>`** — measures doc-code drift against the code state at a **git ref** (e.g. the push's parent) instead of the stored `sync_state` baseline. Reports pairs whose code drifted since the ref while the doc was not correspondingly updated. Makes drift detection survive a **fresh CI checkout** (a clean clone re-baselines `sync_state` to the just-pushed code, masking per-push drift). Mirrors `diff --since`; rejects invalid/all-zero refs. New engine fn `doc_sync/engine.check_sync_since` (reads `git show <ref>:<path>` + disk only; mutates nothing) (BDL-047 G12)
- **`beadloom sync-update [REF] --yes [--all]`** — a **non-interactive** re-baseline (no editor/prompt): records that the doc(s) match the code now (recompute hashes/symbols, `status='ok'`). `--all` (with `--yes`) re-baselines every currently-stale ref in one call — the primitive a CI fixpoint loop needs. Wraps the existing `mark_synced_by_ref`. Closes UX #106 (BDL-047 W1)
- **`beadloom setup-ai-techwriter --platform {github,gitlab}`** — one-command, idempotent opt-in (in the `setup-*` family). **Vendors** the deterministic harness package + Goose recipe into `tools/ai_techwriter/` (self-contained — the runner needs only `beadloom` + `goose` + python), drops the chosen platform's CI wrapper, a hardened `provision-runner.sh`, and the getting-started guide `docs/guides/ai-techwriter.md`. The harness is shipped as drift-guarded package data (inert `.py.txt` assets kept byte-identical to the live source) (BDL-047 G8/G11)
- **The deterministic harness** (`tools/ai_techwriter/`, repo tooling, not the wheel): discover scope from `sync-check --json --since` → per-doc context packet (`docs polish --format json` + `ctx`/`why`) → Goose rewrite → `sync-update --yes` → fixpoint re-check (per-doc retry ≤2, fixpoint rounds ≤10, hard caps 50 turns / 2M tokens) → `beadloom ci` gate → branch + PR/MR via a per-platform adapter (`gh` / `glab`). Entrypoint `python -m tools.ai_techwriter --platform {github,gitlab} --since <ref> [--dry-run]`. Goose never decides scope, marks synced, or merges (BDL-047 W2/W3)
- **Both CI wrappers trigger on push to main/master** (+ manual dispatch): `.github/workflows/ai-techwriter.yml` and the `ai-techwriter` job in `.gitlab-ci.yml` call the SAME entrypoint; only the trigger, secret naming (`QWEN_API_KEY` repo secret / CI/CD variable; optional `QWEN_BASE_URL`), and `--platform` differ. The push parent (`github.event.before` / `$CI_COMMIT_BEFORE_SHA`, fallback `HEAD~1`) feeds `--since`. Loop-safe: a human-merged refresh PR triggers a 0-stale no-op; `concurrency` serializes (BDL-047 G10)
- **`provision-runner.sh`** — a hardened, idempotent, executable self-hosted-runner provisioner (`--platform/--repo/--token`): guarantees swap **before** apt/build (the OOM lesson), RAM (~2 GB min, ~4 GB recommended) + disk (~5 GB) prechecks, fail-hard on the critical steps (toolchain + runner register/start), best-effort + verified Goose/beadloom/bd installs reported at the end (BDL-047 G11)
- **G9 dashboard widget "AI tech-writer activity"** — the harness appends an honest **run-record** per run to `.beadloom/ai_techwriter_runs.json` (`ts` stored not `now()`, platform, docs_refreshed, input/output tokens, model, gate, pr_url); the VitePress dashboard renders an `AiTechwriterActivity` widget (`site_dashboard.build_dashboard_data` `ai_techwriter` section): docs-refreshed + token spend per-run and cumulative, ONLY real recorded runs (no interpolation). **Tokens are fact** (from the API `usage`); the **dollar figure is a clearly-labeled estimate** ("est. @ $X/1M tokens"), never a hard cost. Absent/empty/corrupt store → empty-but-present section (BDL-047 G9)
- **Getting-started guide** `docs/guides/ai-techwriter.md` — the loop, the 3-step setup, both platforms, the on-push trigger, the honesty model, and the G9 widget (BDL-047 G7)

## [1.10.0] - 2026-06-02

**Federation + a living, navigable public portal.** This release adds cross-repo contract federation and a tool-agnostic CI gate (F1–F3), a generated VitePress knowledge-base portal with an interactive metrics dashboard, interactive architecture + cross-repo landscape map, and the published validated docs (F4/F4.4), and reshapes that portal into a navigable, bilingual (EN/RU) front door with the README as its landing page (BDL-046). Everything is additive — no breaking changes to the CLI/API or the graph schema.

Phase 0 "Foundation / Honesty Gate" (BDL-036): Beadloom now passes its own checks honestly.
Phase F1 "Federation Foundation" (BDL-037): cross-repo federation thin slice — `@repo:ref_id` identity, the `lifecycle` field, `beadloom export`, and `beadloom federate`, dogfooded on the real core-monolith ↔ integration-service RabbitMQ contract.
Phase F2 "Cross-Service Contract Graph" (BDL-038): a first-class cross-service contract graph — AMQP exchange identity + GraphQL SDL contracts, contract-level intent-vs-reality verdicts (incl. presence-based `BREAKING`), the `external`/`unmapped` lifecycle, nested product-vs-company landscapes, and paradigm-agnostic node/edge kinds.
Phase F3 "Tool-Agnostic Enforcement Everywhere" (BDL-039): the detection from F1/F2 gains teeth — a federated landscape gate (`federate --fail-on`), agent-actionable violation output, AgentConfigAsCode (`config-check`), a single `beadloom ci` gate, and a reusable composite GitHub Action + GitLab template, dogfooded on Beadloom's own CI. All additive — no schema/version bump.
Phase F4 "Living Knowledge Base + Visual Landscape" (BDL-040): a `beadloom docs site` VitePress generator with three showcases — an AaC/DocAsCode metrics dashboard, an interactive architecture + 🌟 cross-repo landscape map, and the published validated docs with per-doc `doc_sync` badges. Deterministic, honest-by-construction, and dogfooded by building Beadloom's own site with a real `vitepress build`. No schema bump.
GitHub Pages deploy (BDL-042): the VitePress site is published as a project page at `https://zoologov.github.io/beadloom/` — `base: "/beadloom/"` set, Mermaid `click` targets made base-aware at runtime (`DiagramViewer` prepends `import.meta.env.BASE_URL`; generated Markdown stays base-agnostic), and `.github/workflows/deploy-site.yml` regenerates + builds + deploys on every push to `main` (so the published page never drifts from the code).
Phase F4.4 "Site rendering fixes + dashboard UX" (BDL-041): hardens F4 — fixes the two F4 Mermaid render bugs and adds a generation-time validity guard (a broken diagram fails pytest, not the browser), pan/zoom/fullscreen on every diagram, a real interactive ECharts dashboard (critical-first alert banner + status cards, gauges, category charts, honest trends, recommendations — the verbose text dump removed), and a local contract-graph landscape with safe page-aware clicks. Dogfooded on Beadloom's own site (real `vitepress build` exit 0, render browser-confirmed). **F4 and F4.4 ship together** (a published broken diagram = a published lie). No schema bump.
Portal IA + bilingual About (BDL-046): reshapes the generated VitePress portal — About (the README) becomes the landing page, a single ordered EN sidebar replaces the old nav, the architecture overview moves to `/architecture`, the Documentation group gains a descriptive Overview, the top nav is removed, and About becomes bilingual (EN/RU) via an in-page toggle (VitePress `locales` was evaluated and dropped). Browser-confirmed on the deployed site. No schema bump.

### Added (BDL-046)
- **Portal navigation restructure** — the generated left sidebar is now a single ordered EN tree: About (`/`) · Getting Started (only if its page exists) · Dashboard (flat) · Architecture (collapsed, led by an "Architecture overview" → `/architecture`) · Landscape map (flat) · Documentation (expanded, led by an Overview). Dashboard and Landscape are flattened (the single-child "Metrics" / "Map" groups removed) (`application/site_nav.py` — `render_sidebar()`) (BDL-046 BEAD-02/BEAD-03)
- **About = README landing (EN `/`, RU `/ru/`)** — the home page is generated from `README.md` (and `README.ru.md`) by `application/site_about.render_about()`, which rebases repo-relative links so they resolve on the site (published `docs/<x>.md` → `/docs/<x>`; unpublished internal targets → absolute GitHub URL; external URLs / shields.io badges / anchors untouched; the badge-link `[![alt](img)](target)` idiom handled). The architecture overview that used to be the landing moves to `/architecture` (BDL-046 BEAD-01/BEAD-03)
- **Bilingual About via in-page toggle** — the README's `[Русский](README.ru.md)` / `[English](README.md)` line is rewritten to the counterpart route (`/` ↔ `/ru/`), so the language toggle appears only on About and never 404s elsewhere; the rest of the portal stays EN (`site._CROSS_LINK_ROUTES`) (BDL-046 BEAD-11)
- **Documentation Overview** — `docs/index.md` is now a short descriptive page (intro + a one-sentence description naming each section's members as text) instead of a flat link wall; the expanded Documentation sidebar is the navigable map (`application/site._render_docs_overview()`) (BDL-046 BEAD-03)
- **Top nav removed** — the top `nav` is empty (`render_nav()` → `[]`); the default theme still renders the appearance toggle + built-in search (BDL-046 BEAD-02)
- **Feature-SPEC tracking + neutral reference badge** — per-symbol `# beadloom:feature=<ref>` source annotations bind a file to a graph node (read by `doc_sync`'s `build_sync_state`) so a feature SPEC is freshness-checked rather than badged as untracked; a doc tied to no sync pair now shows the neutral **"📘 reference — overview/guide, not tied to a code symbol"** badge (reworded from "untracked", with no misleading coverage %) (`application/site_published.py`, `doc_sync/engine.py`) (BDL-046 BEAD-14)

### Changed (BDL-046)
- **Badge-link rebasing fix** — `render_about` now rewrites the README's README↔README cross-link to the counterpart About route instead of dropping it, and recurses the inner image of a `[![badge](img)](link)` so an absolute shields.io badge stays untouched while a relative inner target is still rebased (BDL-046 BEAD-01/BEAD-11)
- **VitePress `locales` evaluated and dropped** — the original plan used VitePress i18n for the language switch; live dogfood proved it the wrong tool for curated About-only (its global `/x ↔ /ru/x` mapping translated the whole menu and 404'd off `/ru/`), so `locales` / `navRu` / `sidebarRu` were removed in favour of the in-page About toggle (BDL-046 BEAD-11)

### Added (F4)
- **`beadloom docs site [--out DIR] [--federated FILE]`** — generates a VitePress knowledge-base content tree from the indexed graph (read-only), under `--out` (default `site/`); never writes into the source `docs/`. Emits an architecture overview, one page per node, the three showcases below, and `.vitepress/config.generated.mjs` (nav/sidebar). Output is deterministic (sorted, stable frontmatter, no wall-clock in the diffed tree). **Beadloom produces, VitePress renders** — no live server, no LLM (`application/site.py` + `site_pages.py`) (BDL-040 BEAD-01)
- **Showcase A — AaC/DocAsCode metrics dashboard** (`dashboard.md` + `dashboard.data.json`): lint count + severity, debt score + trend, doc coverage / `sync-check` freshness / stale count, the `doctor` summary, and an optional federated rollup. **Honest by construction** — every figure comes from the SAME code path as its gate (`graph/linter.lint` / `debt_report` / `doc_sync` `sync_state` / `doctor.run_checks` / the `federate` output verbatim); the page never invents a number (`application/site_dashboard.py`) (BDL-040 BEAD-02)
- **Showcase B — 🌟 cross-repo landscape map** (`landscape.md`): the F2 federated contract graph rendered as a clickable **Mermaid** diagram — satellites as nodes, contract edges carrying the hub's verdict verbatim, edges labelled by verdict, a `classDef` health overlay (green/red/grey), broken edges red, nodes clickable to their intra-repo page. With `--federated` it reads a `federate` hub artifact; without it the map degenerates to the local graph. Thin slice = Mermaid only (Cytoscape/D3 is a follow-up; no schema bump) (`application/site_landscape.py`) (BDL-040 BEAD-03)
- **Showcase C — published validated docs** (`docs/**` + `docs/index.md`): the REAL `docs/` tree copied verbatim (the source of truth, rendered as-is) with a per-doc validation badge injected into the COPY only — the source `docs/` is **NEVER mutated** (no AI prose-rewriting; that is the deferred F4.1). The badge status comes from `doc_sync`'s `check_sync` — the SAME path `beadloom sync-check` runs — and shows `fresh` / `stale — <reason>` / `untracked`, the stored `last synced` (deterministic), and the node's source-coverage %; marker-delimited so regeneration overwrites only the badge region (`application/site_published.py`) (BDL-040 BEAD-04)
- **Committed VitePress scaffold** (`site/package.json`, `site/.vitepress/config.mjs`) renders the generated tree; build output + `node_modules` are gitignored. Build with `cd site && npm install && npm run docs:build`; preview with `npm run docs:preview`. See `docs/guides/vitepress-site.md` (BDL-040 BEAD-01/BEAD-05)
- **Dogfood proof (F4)** — built Beadloom's own site end-to-end (`vitepress build` exit 0). The real build surfaced and fixed two genuine generator bugs invisible to unit tests — `.DS_Store` pollution copied into the published tree, and 24 dead intra-site links — validating the honesty principle: only a real build proves the produced tree renders (BDL-040 BEAD-05)
- **F4.1 deferred (next follow-up epic)** — the AI tech-writer in CI (orchestrating an *external* model to refresh drifted docs, scoped by `sync-check` / `docs polish --json`, with team review on a PR) is intentionally NOT in this release. The published-docs showcase computes badges, it does not rewrite prose.

### Added (F4.4)
- **Mermaid render correctness + generation-time guard** — the two F4 diagram bugs that rendered broken in the browser are fixed at the source: landscape node ids are **prefixed** (`n_<sanitized>`) so a node named `graph` can never collide with the `graph LR` keyword (the "got GRAPH" crash), and C4 emits a `Rel(a, b)` only between **declared** diagram nodes (dropping — and logging — Rels to the undrawable `System` root that crashed `drawRels`; the relationship still lives in the graph + the landscape). A new generation-time guard (`application/site_mermaid_guard.validate_mermaid`) runs targeted structural validators over every emitted diagram and raises `MermaidValidationError` at generation/pytest time on a reserved-id/charset or undeclared-C4-Rel issue — **closing the "build green ≠ renders ok" gap** so a broken page fails the build, not the browser (BDL-041 BEAD-01)
- **Pan / zoom / fullscreen diagrams** — a global `DiagramViewer` theme component attaches pan + wheel-zoom + reset (`svg-pan-zoom`) and a Fullscreen toggle to every rendered Mermaid SVG (re-scanning on route change since Mermaid renders async); SSR-safe and gracefully static when JS is off (BDL-041 BEAD-02)
- **Interactive ECharts dashboard** — `dashboard.md` is now a thin page (title + intro + component mounts) backed by `dashboard.data.json`; committed Vue/ECharts widgets render it client-side: a **critical-first** `AlertBanner` + `StatusCards` (severity computed deterministically in Python — BREAKING leads; an empty alert list = all-clear), `HealthGauges`, `CategoryChart`, `TrendCharts`, and a `Recommendations` panel. **Honest trends** come only from real recorded points in an additive `.beadloom/metrics_history.json` append-log (seeded day-one from `graph_snapshots`) — sparse at first, no interpolation, timestamps stored not `now()` — and `recommendations` are built from the EXISTING gate data (lint / BREAKING-DRIFT contracts / stale docs / worst-debt), severity-ordered and deterministic. The verbose per-metric **text dump was removed** (no `<noscript>` fallback) — the widgets are the single presentation surface; data honesty lives in `dashboard.data.json` (`application/site_dashboard.py` + `site_metrics_history.py`) (BDL-041 BEAD-03/BEAD-04/BEAD-12)
- **Local contract-graph landscape + safe clicks** — without `--federated`, `landscape.md` is now the repo's **own contract graph**: it reconciles the local `produces`/`consumes` edges by `contract_key` into `Contract`s, classifies each to a `ContractVerdict`, and renders one verdict-coloured edge per producer→consumer (Beadloom's own site — which now models a real `beadloom --produces--> vitepress-site` / `vitepress-site --consumes--> beadloom` contract in its graph — renders a single `beadloom → vitepress-site` **CONFIRMED** edge; a repo with no contracts → an empty map). Clicks are **page-aware** (`existing_page_urls`): a node links to `/<dir>/<ref>` only when a page was actually generated for it, so a `site` node or a foreign federated repo renders without a click — killing the dead-link 404/MIME bug. `--federated` still renders the cross-repo hub map (BDL-041 BEAD-09)
- **Navigation trees** — the generated `.vitepress/config.generated.mjs` now carries a `collapsed`, `part_of`-nested **Architecture** tree (service → domains → features) with human-readable labels (`context-oracle` → "Context Oracle") and a nested, collapsible **Documentation** tree mirroring the `docs/` directory; both deterministic with no dead links (`application/site_nav.py`) (BDL-041)
- **Dogfood proof (F4.4)** — regenerated and rebuilt Beadloom's own site: the real `vitepress build` exits 0, all diagrams pass the guard, the landscape shows the real CONFIRMED contract edge with no dead clicks, and the ECharts dashboard render was browser-confirmed (BDL-041 BEAD-05)

### Added (F3)
- **Landscape gate** (`federate --fail-on <csv>`) — turns the F2 contract/edge verdicts into a CI gate: exits `1` when any verdict matches the fail-set, but **always writes `.beadloom/federated.json` + the report first** so CI can upload the artifact even on failure. A bare `--fail-on` / `default` arms the safe-default set `breaking,drift,orphaned_consumer,undeclared_producer` (+ edge-level `undeclared`); no-false-gate verdicts (`external`/`expected`/`dead`/`unmapped`/`confirmed`/`ok`/`cleanup_candidate`) can never be armed (rejected, exit `2`). Backed by the pure `gate_failures(fed, fail_on)` + `SAFE_DEFAULT_FAIL_ON` / `NEVER_FAIL_VERDICTS` in `graph/federation.py` (BDL-039 BEAD-01)
- **Agent-actionable output** — every architecture violation carries a `Violation.remediation` ("how to fix"), surfaced by `beadloom lint --format json` (a `remediation` key) and `--format github` (rendered into `::error` annotations so it shows inline on the PR) (BDL-039 BEAD-02)
- **AgentConfigAsCode** (`beadloom config-check [--fix]`) — regenerates `AGENTS.md`, the auto-managed regions of `CLAUDE.md`, and the IDE rules adapters **in memory** (reusing the exact `setup-rules --refresh` generator — no parallel reimplementation) and diffs them against disk; exits `1` on drift. Checks only the `beadloom:auto-start`/`auto-end` regions, never user-authored prose (`onboarding/config_sync.py`) (BDL-039 BEAD-03)
- **Unified gate** (`beadloom ci`) — composes reindex → `lint --strict` → sync-check → config-check → doctor → optional `federate --fail-on` (`--hub`) into one verdict with a single exit code; never short-circuits, names every step with an honest PASS/FAIL/SKIP, and shares one finding shape (`{kind, rule, severity, locations, why, remediation}`) so `--format rich|json|github` applies uniformly (`application/gate.py`) (BDL-039 BEAD-04)
- **Reusable CI integration** — a thin composite GitHub Action (`.github/actions/beadloom-gate`) wrapping `beadloom ci` (all logic in the CLI) + a GitLab template, with a documented pull-based hub pattern for the cross-service landscape (satellites publish commit-SHA-tagged exports; a hub job pulls ≥2 + `federate --fail-on`). Dogfooded on Beadloom's own CI (BDL-039 BEAD-05)
- **Dogfood proof (F3)** — the gate blocks a real boundary violation, a cross-service `BREAKING`, and a drifted agent-config; AgentConfigAsCode caught a genuine `AGENTS.md` drift on Beadloom itself during the dogfood (BDL-039 BEAD-06)

### Added
- **Cross-service contract graph (F2 moat)** — federation reconciles AMQP **and** GraphQL contracts into first-class `Contract`s (`graph/contracts.py`) keyed by a protocol-prefixed, **language-neutral** `contract_key` (AMQP `amqp:<exchange>/<routing>:<message_type>`, GraphQL `graphql:<schema>`), so a cross-language edge (e.g. a TS client ↔ a backend's GraphQL schema) resolves by contract *name*, never by code symbol (BDL-038 U3/G2/G3)
- **GraphQL SDL contract source** (`graph/sdl.py`) — extracts a producer's `exposed` SDL surface and a consumer's `references`; a presence-based **`BREAKING`** verdict fires when `references ⊄ exposed` (a consumer relies on a name the producer no longer exposes — caught before it ships, not a version diff) (BDL-038 U2/G3)
- **Contract-level intent-vs-reality verdicts** (`ContractVerdict`) — `CONFIRMED` / `BREAKING` / `ORPHANED_CONSUMER` / `UNDECLARED_PRODUCER` / `EXTERNAL` / `DEAD` / `EXPECTED`, with declared edge `lifecycle` (`external` > `dead` > `deprecated` > `planned` > `active`) folded onto the contract so intent dominates the shape check. Contract-level `DRIFT` is intentionally subsumed by `ORPHANED_CONSUMER` / `UNDECLARED_PRODUCER`; `DRIFT` stays the edge-level `EdgeVerdict` (BDL-038 G5)
- **`external` / `unmapped` lifecycle** — a node declared present-but-not-ours (`lifecycle: external`, e.g. a native Swift/Kotlin bridge) → `EXTERNAL`; a foreign ref that resolves but is exported without a usable surface → `EdgeVerdict.UNMAPPED`; both suppress DRIFT and stay distinct from a genuinely-absent `unresolved_refs` target (BDL-038 U4/G7)
- **Nested landscapes — product vs company scope** — an optional `landscape` provenance scopes implicit same-key contract matching to `(landscape, contract_key)`, so unrelated products sharing a coincidental message_type/schema name never auto-confirm or cross-pollute verdicts; a genuine cross-product contract is promoted cross-landscape via an explicit `@repo:` consumer edge. `federate` composes one product-landscape or a company-landscape of several (BDL-038 U5)
- **Paradigm-agnostic node/edge kinds** — arbitrary `kind`/`edge_kind` round-trips through `export`/`federate` without loss or rejection (FSD `page`/`feature`/`entity`/`repository` alongside DDD `domain`/`service`); the DDD-only DB `kind` CHECK was dropped (BDL-038 U1)
- **Dogfood proof (F2)** — verified end-to-end on a real landscape: a real GraphQL `BREAKING` mismatch caught before ship (a consumer-referenced field absent from the producer's current SDL), and a separate FSD-architecture product round-tripped through `export`/`federate` with zero kind loss, native bridges classified `EXTERNAL` (not DRIFT), and zero cross-pollution as a contract-less member of a company-landscape run (BDL-038)

### Added (F1)
- **Cross-repo node identity** — a graph ref may name a node in another repo as `@<repo>:<ref_id>` (`FederatedRef` / `parse_ref` in `graph/federation.py`); plain refs stay local. Malformed `@...` refs are surfaced as errors, never silently accepted. Cross-repo edges persist in a new `foreign_edges` table (BDL-037 F1)
- **`lifecycle` field** on every node and edge — `active` (default) | `planned` | `deprecated` | `dead`, as a first-class SQLite column (not `extra`). Only `active` edges count as live for `no-dependency-cycles` / `architecture-layers`; the federation hub reconciles `lifecycle` against reality into a three-valued intent-vs-reality verdict (BDL-037 F1)
- **`beadloom export`** — emit the indexed graph as a deterministic, self-describing federation artifact (schema v1: `repo`, `commit_sha`, `exported_at`, `generator`, `nodes`[lifecycle], `edges`[lifecycle + optional AMQP `contract` meta]). Byte-stable diffs (sorted nodes/edges + sorted keys); `commit_sha` is `null` when it cannot be honestly verified (BDL-037 F1)
- **`beadloom federate`** — hub aggregation of ≥2 satellite exports into one namespaced federated graph: resolve `@repo:` refs, assign an `EdgeVerdict` per edge (`OK` / `DRIFT` / `EXPECTED` / `CLEANUP_CANDIDATE` / `UNDECLARED` / `DEAD`), reconcile AMQP contracts (confirmed both-sides vs one-sided), report per-satellite staleness. Writes `.beadloom/federated.json` + `.beadloom/federated.txt` (BDL-037 F1)
- **Dogfood proof** — F1 verified end-to-end on the real core-monolith ↔ integration-service RabbitMQ contract: all 4 message types confirmed both-sides, 16 edges OK, no unresolved refs (BDL-037, UX #104)

### Migration
- **Schema versions (F2)** — `EXPORT_SCHEMA_VERSION` 1 → 2 (GraphQL SDL `contract` meta on edges), `FEDERATION_SCHEMA_VERSION` 1 → 2 (contract-level `verdict`/`protocol`/`contract_key`/`lifecycle` on hub output, GraphQL `exposed`/`references`/`missing`), and **SQLite schema 3 → 4**. All backward-compatible: `federate` still ingests v1 **and** v2 exports (the two export/federation versions are independent), and an older DB migrates idempotently with no data loss (BDL-038)
- **SQLite schema 3 → 4** — additive, idempotent table-rebuild (SQLite cannot `ALTER` a CHECK in place): adds `external` to the `lifecycle` CHECK on `nodes`/`edges`/`foreign_edges`, and drops the DDD-only `kind` CHECK so paradigm-agnostic kinds (FSD `page`/`feature`/`entity`/`repository`) load without rejection. Composes with the F1 changes; no regression (BDL-038 U1/G6/G7)
- **SQLite schema 2 → 3** — additive, idempotent: `lifecycle` columns on `nodes`/`edges`, a `foreign_edges` table, `produces`/`consumes` added to the `edges.kind` CHECK, and `contract_key` added to the edges primary key so multiple AMQP contracts on one node pair survive. Existing DBs upgrade cleanly (BDL-037)

### Changed
- **New `application` layer** — orchestrators (`reindex`, `doctor`, `debt_report`, `watcher`) moved from `infrastructure/` to a new `src/beadloom/application/` DDD layer. `infrastructure/` is now domain-agnostic (zero domain imports); layer order is `services → application → domains → infrastructure`. Module import paths changed `beadloom.infrastructure.{reindex,doctor,debt_report,watcher}` → `beadloom.application.*` (BDL-036 #91)
- **Architecture rules enforced** — `no-dependency-cycles` and `architecture-layers` restored to `severity: error`; `beadloom lint --strict` now fails on real cycle/layer violations and is genuinely clean on Beadloom itself (BDL-036 #91)
- **Generated bootstrap rule** is now `feature-needs-parent` (`has_edge_to: {}`) so a fresh `beadloom init --bootstrap` passes `lint --strict` out-of-the-box (BDL-036 #71)

### Fixed
- **doctor version drift** — reads in-tree `__version__` instead of stale `importlib.metadata` (BDL-036 #92)
- **AGENTS.md MCP tool count** — driven by a single-source catalog pinned to the live MCP registry; no longer drifts (13→14) (BDL-036 #93)
- **Incremental reindex "Nodes: 0"** — reports true live-DB node/edge totals on the docs/code-only path (BDL-036 #88)
- **Silent YAML failure** — graph loader raises `GraphParseError` with file+line on malformed YAML instead of silently producing 0 nodes (BDL-036 #86)
- **sync-check false `untracked_files`** — file-level `# beadloom:domain=` annotations on symbol-less modules and `<!-- beadloom:track= -->` doc markers now count as tracking signals (BDL-036 #89/#90)
- **Over-broad exception handling** in reindex narrowed to `sqlite3.OperationalError` for missing-table cases (BDL-036 #94)
- **`export` dropped declared cross-repo edges** — `@repo:` edges now persist in a `foreign_edges` table and union into the export artifact, so a satellite's intent-declared cross-repo links reach the hub (BDL-037 #100)
- **`produces`/`consumes` edge kinds rejected** — added to the `edges.kind` CHECK (the edges table is rebuilt, since SQLite cannot `ALTER` a CHECK) so contract edges persist through the real reindex → export path (BDL-037 #101)
- **Multiple contracts on one node pair collapsed** — `contract_key` (derived from `contract.message_type`) is part of the edges primary key, so a producer publishing N message types to one target survives instead of hitting `UNIQUE constraint failed` (BDL-037 #102)
- **`export` `commit_sha` leaked the host repo's HEAD** — `current_commit_sha` returns `null` when the project root is not the git toplevel, instead of an enclosing repo's sha (BDL-037 #103)

### Known
- `beadloom sync-check` still reports pre-existing documentation drift across several domains (accumulated content staleness, not a mechanism bug); a dedicated repo-wide doc-refresh is tracked as BDL-UX #99.

## [1.9.0] - 2026-03-10

Data accuracy, docs audit precision, and sync-check reliability. 6 UX issues resolved, 43 new tests. 2580 tests total.

### Fixed
- **Rules DB completeness** -- `_load_rules_into_db()` now handles all 9 v3 rule types (`ForbidCyclesRule`, `LayerRule`, `CardinalityRule`, `ForbidImportRule`, `ForbidEdgeRule`) instead of silently dropping 5 of 9 (BDL-034, UX #67)
- **Rule type labels** -- `_build_rules_section()` and `_read_rules_data()` detect all 7 YAML rule keys (`require`, `deny`, `forbid_cycles`, `layers`, `check`, `forbid_import`, `forbid_edge`) instead of binary require/deny classification (BDL-034, UX #68)
- **AGENTS.md regeneration** -- replaced `## Custom` marker with `<!-- beadloom:custom-start/end -->` HTML comment markers to prevent content duplication on `setup-rules --refresh` (BDL-034, UX #69)

### Changed
- **Docs audit false positive rate** -- reduced from ~60% to ~11% via three-layer filtering: blocklist modifiers (`>=`, `%`, `up to`), proximity scoring (keyword-distance weighting), and file-type heuristics (lower confidence for SPEC.md, CONTRIBUTING.md) (BDL-034, UX #65)
- **Two-phase sync-check** -- added `doc_hash_at_last_edit` column to `sync_state` table; `sync-check` now detects code changes since last doc edit, preventing `reindex` from masking stale documentation (BDL-034, UX #70)

### Verified
- **Snapshot diffing** -- confirmed `beadloom snapshot save/list/compare` CLI commands and `compare_snapshots()` diff logic already fully functional (BDL-034, UX #66 — closed as already resolved)

## [1.8.0] - 2026-02-21

C4 diagrams, debt reporting, interactive TUI, docs audit, agent instructions freshness, enhanced architecture rules, and 60+ UX fixes. 2537 tests.

### Added
- **C4 architecture diagrams** -- `beadloom graph --format=c4` (Mermaid C4 syntax) and `--format=c4-plantuml` (PlantUML with standard macros) (BDL-023)
- **C4 drill-down levels** -- `--level=context|container|component` for multi-resolution views; `--scope=<ref-id>` for component-level diagrams (BDL-023)
- **C4 external systems** -- `external: true` tag renders as `System_Ext`; database/storage tags render as `ContainerDb` (BDL-023)
- **C4 level mapping** -- automatic level inference from `part_of` depth + kind heuristics (BDL-023)
- **Architecture debt report** -- `beadloom status --debt-report` with aggregated score 0-100 and severity labels (BDL-024)
- **Debt scoring formula** -- weighted: rule violations (errors x3 + warnings x1), doc gaps (undocumented x2 + stale x1), complexity smells (BDL-024)
- **Debt CI gates** -- `--debt-report --json` for CI consumption; `--fail-if=score>N` and `--fail-if=errors>0` (BDL-024)
- **Debt trend tracking** -- delta per category vs last snapshot; top offenders list ranked by debt contribution (BDL-024)
- **MCP tool `get_debt_report`** -- debt report for AI agents (BDL-024)
- **Multi-screen TUI** -- 3-screen architecture workstation with Dashboard, Explorer, and Doc Status screens (`beadloom tui`) (BDL-025)
- **7 data providers** -- thin read-only wrappers over existing infrastructure APIs (Graph, Lint, Sync, Debt, Activity, Why, Context) (BDL-025)
- **GraphTreeWidget** -- interactive architecture hierarchy tree with doc status indicators (fresh/stale/missing) and edge count badges (BDL-025)
- **DebtGaugeWidget** -- debt score display with severity coloring (green/yellow/red) (BDL-025)
- **LintPanelWidget** -- violation counts with severity icons and individual violation details (BDL-025)
- **ActivityWidget** -- per-domain git activity progress bars with color coding (BDL-025)
- **StatusBarWidget** -- health metrics, watcher status indicator, auto-dismissing notifications (BDL-025)
- **NodeDetailPanel** -- node deep-dive with ref_id, kind, summary, source, edges, doc status (BDL-025)
- **DependencyPathWidget** -- upstream/downstream dependency tree visualization with impact summary (BDL-025)
- **ContextPreviewWidget** -- context bundle preview with token estimation (BDL-025)
- **DocHealthTable** -- per-node documentation health table with coverage tracking and row selection (BDL-025)
- **FileWatcherWorker** -- background file watcher with 500ms debounce, extension filtering, `ReindexNeeded` messages (BDL-025)
- **SearchOverlay** -- modal FTS5 search with LIKE fallback and result navigation (BDL-025)
- **HelpOverlay** -- modal keybinding reference organized by context (BDL-025)
- **17 keyboard bindings** -- screen switching (1/2/3), navigation, actions (r/l/s/S), overlays (?//) (BDL-025)
- `beadloom tui` command (primary), `beadloom ui` kept as alias (BDL-025)
- `--no-watch` flag to disable file watcher (BDL-025)
- **Docs audit** -- `beadloom docs audit` zero-config meta-doc staleness detection with fact registry (BDL-026, experimental)
- **Fact registry** -- auto-compute version, node/edge/test counts, CLI commands, MCP tools (BDL-026)
- **Doc scanner** -- keyword-proximity matching for fact verification; Rich color-coded output (stale/fresh/unmatched) (BDL-026)
- **Docs audit CI gates** -- `--json` output, `--fail-if=stale>0` (BDL-026)
- **Agent instructions freshness** -- `beadloom doctor` now checks CLAUDE.md and AGENTS.md for stale facts (BDL-030)
- **6 fact extraction helpers** -- version, packages, CLI commands, MCP tools, stack, test framework (BDL-030)
- **`beadloom setup-rules --refresh`** -- auto-update CLAUDE.md dynamic sections with `--dry-run` preview (BDL-030)
- **`<!-- beadloom:auto-start/auto-end -->` markers** -- safe section regeneration for agent instruction files (BDL-030)
- **NodeMatcher `exclude` filter** -- `exclude` field on NodeMatcher dataclass filters specific nodes from rule evaluation; used in `service-needs-parent` to skip root node (BDL-032)
- **`forbid_import` rules** -- 2 new rules: `tui-no-direct-infra` and `onboarding-no-direct-infra` enforce import boundaries via `code_imports` table (BDL-032)
- **Rules schema v3 tags** -- bulk tag assignments in `rules.yml` v3; `layer-service`, `layer-domain`, `layer-infra` tags for architecture layer enforcement (BDL-032)
- **5 new architecture rules** -- `no-dependency-cycles`, `architecture-layers`, `domain-size-limit`, `tui-no-direct-infra`, `onboarding-no-direct-infra` (9 rules total, 6/7 types exercised) (BDL-032)
- **API CHANGE tracking in agent skills** -- `/dev`, `/review`, `/tech-writer` skills updated with explicit API change handoff protocol to prevent doc staleness (BDL-032)

### Changed
- Textual dependency upgraded from `>=0.50` to `>=0.80` (BDL-025)
- Explorer `e` keybinding opens any node including domain nodes (BDL-029)
- Edge count legend uses `[N edges]` format instead of raw `[N]` (BDL-029)
- Tree icons: fixed triangle display for childless nodes at cold start (BDL-029)
- Doctor promoted undocumented nodes to WARNING severity (BDL-027)
- Untracked file details included in debt report output (BDL-027)
- Init now scans all code directories for React Native projects (BDL-027)
- Rules schema version upgraded from v1 to v3 with backward compatibility (BDL-032)
- `service-needs-parent` rule uses `exclude: [beadloom]` to skip root service node (BDL-032)
- Architecture lint: 9 rules evaluated (was 4), covering 6 of 7 rule types (BDL-032)

### Fixed
- **C4 depth computation** -- correct boundary nesting for deeply nested nodes (BDL-027)
- **C4 label/description separation** -- labels no longer include description text (BDL-027)
- **C4 self-referencing edges** -- filtered out to prevent diagram errors (BDL-027)
- **C4 boundary ordering** -- stable ordering for deterministic diagram output (BDL-027)
- **PlantUML level selection** -- correct C4 level passed to PlantUML output (BDL-027)
- **Debt report oversized false positive** -- parent nodes no longer flagged incorrectly (BDL-027)
- **Docs audit number filter** -- skip numbers <10 to avoid false matches (BDL-027)
- **Docs audit year filter** -- year values excluded from staleness checks (BDL-027)
- **Docs audit SPEC.md exclusion** -- specification files excluded from audit scope (BDL-027)
- **Docs audit dynamic versioning** -- correct version detection for hatch-vcs projects (BDL-027)
- **Docs audit full path display** -- show complete file paths in audit output (BDL-027)
- **TUI aggregate parent test counts** -- parent nodes show sum of child test counts (BDL-027)
- **TUI route extraction self-exclusion** -- node's own routes excluded from dependency view (BDL-027)
- **TUI route formatting** -- consistent route display across widgets (BDL-027)
- **File watcher thread shutdown** -- clean shutdown via `threading.Event` instead of daemon thread (BDL-028)
- **Static widgets not updating** -- `update()` instead of `refresh()` after screen switch (BDL-028)
- **Esc (Back) crash** -- `ScreenStackError` on `switch_screen` navigation fixed (BDL-029)

## [1.7.0] - 2026-02-17

AaC Rules v2, Init Quality, and Architecture Intelligence. 1657 tests.

### Added
- **NodeMatcher** — tag/kind-based node matching for rule definitions; `matches(ref_id, kind, tags=)` method (BDL-021 BEAD-01)
- **Node tags/labels** — tags stored in `extra` JSON column, bulk assignment via `tags:` block in rules.yml v3; `get_node_tags()` API (BDL-021 BEAD-01)
- **ForbidEdgeRule** — deny rules evaluated against `edges` table (vs DenyRule which checks `code_imports`); supports tag-based matching (BDL-021 BEAD-02)
- **LayerRule** — enforce layered architecture: define ordered layers with `allow_skip`, violation on reverse-direction edges (BDL-021 BEAD-03)
- **CycleRule** — circular dependency detection via iterative DFS; configurable `edge_kind` (single or tuple) and `max_depth`; reports full cycle path (BDL-021 BEAD-04)
- **ImportBoundaryRule** — file-level import restrictions using fnmatch glob patterns on `code_imports` file paths (BDL-021 BEAD-05)
- **CardinalityRule** — architectural smell detection: `max_symbols`, `max_files`, `min_doc_coverage` thresholds per node (BDL-021 BEAD-06)
- **Rules schema v3** — top-level `tags:` block for bulk tag assignments; backward compatible with v1/v2 (BDL-021 BEAD-01)
- **`load_rules_with_tags()`** — returns both rules and tag assignments from rules.yml (BDL-021 BEAD-01)
- **Architecture snapshots** — `beadloom snapshot save/list/compare`: save graph state to `graph_snapshots` table, list history, compare any two snapshots (BDL-021 BEAD-12)
- **Enhanced diff** — `NodeChange` now tracks source path changes, tag changes, symbol counts; `compute_diff_from_snapshot()` for snapshot-based comparison (BDL-021 BEAD-13)
- **Non-interactive init** — `beadloom init --mode bootstrap --yes --force` for CI/scripts; `non_interactive_init()` API (BDL-021 BEAD-08)
- **Doc auto-linking** — `auto_link_docs()` fuzzy-matches existing docs to graph nodes by path/ref_id similarity during init (BDL-021 BEAD-11)
- **Docs generate in init** — `beadloom init` offers doc skeleton generation as a final step (BDL-021 BEAD-10)
- **Enhanced `why --reverse`** — `render_why_tree()` for reverse dependency view; `--reverse` and `--format` flags on CLI (BDL-021 BEAD-14)
- **Scan all code directories** — bootstrap now scans all top-level dirs with code files, not just manifest-adjacent ones (BDL-021 BEAD-07)
- **249 new tests** (1657 total)

### Changed
- **Rule engine** — `Rule` type union expanded: `DenyRule | RequireRule | CycleRule | ImportBoundaryRule | ForbidEdgeRule | LayerRule | CardinalityRule`
- **`evaluate_all()`** — dispatches all 7 rule types (was 2)
- **`render_diff()`** — shows source path changes, tag changes, symbol counts for changed nodes
- **4 domain docs refreshed** — context-oracle, graph, onboarding, cli documentation updated

### Fixed
- **Root service rule** — `service-needs-parent` rule no longer fails on root node; root detection uses `part_of` edge presence (BDL-021 BEAD-09)

## [1.6.0] - 2026-02-17

Deep Code Analysis, Honest Doc-Sync, and Agent Infrastructure. 1408 tests.

### Added
- **API route extraction** — tree-sitter + regex detection for 12 frameworks: FastAPI, Flask, Django, Express, NestJS, Spring Boot, Gin, Echo, Fiber, Actix, GraphQL (schema + code-first), gRPC (BDL-017 BEAD-01)
- **Git history analysis** — `analyze_git_activity()` classifies modules as hot/warm/cold/dormant based on 6-month commit history (BDL-017 BEAD-02)
- **Test mapping** — `map_tests()` detects test framework (pytest, jest, go test, JUnit, XCTest) and maps test files to source modules (BDL-017 BEAD-03)
- **Rule severity levels** — rules support `severity: warn` vs `severity: error` (default); `beadloom lint` shows both, `--strict` fails only on errors; backward-compatible v1→v2 migration (BDL-017 BEAD-04)
- **MCP tool `why`** — impact analysis via MCP: upstream dependencies + downstream dependents as structured JSON (BDL-017 BEAD-05)
- **MCP tool `diff`** — graph changes since a git ref via MCP (BDL-017 BEAD-06)
- **MCP tool `lint`** — architecture validation via MCP with severity in JSON output (BDL-017 BEAD-12)
- **Deep config reading** — extracts scripts, workspaces, path aliases from pyproject.toml, package.json, tsconfig.json, Cargo.toml, build.gradle (BDL-017 BEAD-07)
- **Context cost metrics** — `beadloom status` shows average/max bundle sizes in estimated tokens (BDL-017 BEAD-08)
- **Smart `docs polish`** — enriched with routes, activity, tests, config data from deep analysis (BDL-017 BEAD-14)
- **AGENTS.md v3** — now documents 13 MCP tools (was 10) (BDL-017 BEAD-15)
- **3-layer staleness detection** — `check_sync()` now detects: `symbols_changed` (hash mismatch), `untracked_files` (files in source dir not tracked), `missing_modules` (doc doesn't mention module) (BDL-018)
- **Source coverage check** — `check_source_coverage()` finds Python files in node source directories not tracked in sync_state or code_symbols (BDL-018 BEAD-02)
- **Doc coverage check** — `check_doc_coverage()` verifies documentation mentions all modules in source directory (BDL-018 BEAD-03)
- **Hierarchy-aware coverage** — `check_source_coverage()` queries `part_of` edges to recognize files annotated to child feature nodes as tracked under parent domain (BDL-020 BEAD-02)
- **`/tech-writer` role** — new agent skill for systematic documentation updates using sync-check + ctx + sync-update workflow (BDL-019)
- **`/task-init` skill** — unified task initialization for all types (epic, feature, bug, task, chore); replaces `/epic-init` (BDL-021)
- **`BRIEF.md` template** — simplified doc format for bug/task/chore (one-approval flow)
- **255 new tests** (1408 total)

### Changed
- **`sync-check` CLI output** — now shows reason (symbols_changed, untracked_files, missing_modules) and details per stale entry (BDL-018)
- **`sync-check --json`** — structured JSON output with `reason` and `details` fields (BDL-018)
- **Routes/activity/tests integrated into reindex** — stored as JSON in `nodes.extra` during full and incremental reindex (BDL-017 BEAD-09, BEAD-10, BEAD-11)
- **Deep config integrated into bootstrap** — config data in root node `extra.config` (BDL-017 BEAD-13)
- **13 domain/service docs refreshed** — all documentation updated to match current code (BDL-019)
- **`.claude/commands/templates.md`** — stabilized: no numbered sections, strict status lifecycle (Draft/Approved/Done)
- **`.claude/CLAUDE.md`** — added `/task-init`, `/tech-writer`; updated file memory to include BRIEF.md

### Fixed
- **Symbol drift detection E2E** — `incremental_reindex()` now preserves `symbols_hash` baseline across reindexes (BDL-016)
- **`_compute_symbols_hash()` annotation query** — fixed to handle both `"ref_id"` and `["ref_id"]` JSON formats (BDL-018 BEAD-01)
- **Sync baseline preservation** — `_snapshot_sync_baselines()` preserves symbol hashes during full reindex (BDL-018 BEAD-01)
- **4 annotation mismatches** — `why.py` (was `impact-analysis`→`context-oracle`), `doctor.py` (was `doctor`→`infrastructure`), `watcher.py` (was `watcher`→`infrastructure`), `app.py` (was missing→`tui`) (BDL-020 BEAD-01)

## [1.5.0] - 2026-02-16

Smart Bootstrap v2, Doc Sync v2, 5 new languages, and a full documentation overhaul. 1153 tests.

### Changed
- **README.md + README.ru.md** — rewritten with new positioning: "Architecture as Code → Architectural Intelligence"; Agent Prime as flagship feature; real dogfooding examples; research references; full EN/RU parity
- **`docs/architecture.md`** — rewritten: 13 SQLite tables (was 7), 22 CLI commands (was 21), 9 import analysis languages (was 4); new sections: Rules Engine, Cache Architecture, Incremental Reindex, Health Snapshots, Agent Prime, Configuration
- **`.claude/CLAUDE.md`** — Beadloom dogfooding: `beadloom prime` as first session step, `beadloom ctx`/`why` for context discovery, expanded CLI reference (17 commands)
- **`.claude/commands/*`** — all 7 skills updated with Beadloom integration (`prime`, `ctx`, `why`, `search`, `lint --strict`)
- **Social preview** — `.github/social-preview.svg` for GitHub/messenger previews

### Added
- **README/doc ingestion** — `_ingest_readme()` extracts project description, tech stack, and architecture notes from README.md, CONTRIBUTING.md, ARCHITECTURE.md
- **Extended framework detection (18+)** — FastAPI, Flask, Django, Express, NestJS, Angular, Next.js, Vue, Spring Boot, Actix, Gin, SwiftUI, Jetpack Compose, React Native, Expo, and more
- **Entry point discovery** — `_discover_entry_points()` detects CLI tools (Click, Typer, argparse), server entry points, `__main__.py`, and `func main()` across 6 languages
- **Import analysis at bootstrap** — `_quick_import_scan()` infers `depends_on` edges between clusters from import statements (capped at 50)
- **Contextual node summaries** — `_build_contextual_summary()` combines framework, symbols, README excerpt, and entry points into rich summaries like "FastAPI service: auth — JWT auth, 3 classes, 5 fns"
- **Symbol-level drift detection** — `_compute_symbols_hash()` tracks SHA-256 of code symbols per ref_id; `check_sync()` detects semantic drift even when file hashes match
- **Doctor drift warnings** — `_check_symbol_drift()` and `_check_stale_sync()` surface drift/stale entries in `beadloom doctor`
- **Symbol diff in polish** — `_detect_symbol_changes()` shows drift warnings in `beadloom docs polish` output
- **`service-needs-parent` rule** — auto-generated require rule: every service node must have a `part_of` edge
- **Kotlin support** — `_load_kotlin()`, `_extract_kotlin_imports()` with stdlib filtering (kotlin.*, kotlinx.*, java.*, javax.*, android.*)
- **Java support** — `_load_java()`, `_extract_java_imports()` with static/wildcard imports and stdlib filtering
- **Swift support** — `_load_swift()`, `_extract_swift_imports()` with 35 Apple framework filters
- **C/C++ support** — `_load_c()`, `_load_cpp()`, `_extract_c_cpp_imports()` with 80+ system header filters; extended `_get_symbol_name()` for declarator chains
- **Objective-C support** — `_load_objc()`, `_extract_objc_imports()` with #import/#include and @import support; 48 system framework filters
- **306 new tests** (1153 total)

### Fixed
- **Reindex graph YAML detection** — `_graph_yaml_changed()` checks graph files before `_diff_files` to catch changes even with stale `file_index`
- **AGENTS.md template** — added `beadloom ctx <ref-id>` and `beadloom search "<query>"` CLI commands
- **Content-aware `setup_rules_auto()`** — detects beadloom adapter files vs user content; updates adapters, skips user files

## [1.4.0] - 2026-02-14

Agent Prime: cross-IDE context injection for AI agents. Full documentation audit.

### Added
- **`beadloom prime`** — output compact project context (architecture summary, health, rules, domains) for AI agent session start
- **`prime` MCP tool** — 10th tool; returns JSON context for agent sessions
- **`beadloom setup-rules`** — create IDE adapter files (`.cursorrules`, `.windsurfrules`, `.clinerules`) that reference `.beadloom/AGENTS.md`
- **AGENTS.md v2** — `generate_agents_md()` produces `.beadloom/AGENTS.md` with MCP tool list, architecture rules from `rules.yml`, and `## Custom` section preservation
- **`prime_context()`** — three-layer architecture: static config + dynamic DB queries with graceful degradation
- **`setup_rules_auto()`** — auto-detect IDEs by marker files; integrated into `beadloom init --bootstrap`
- **`agent-prime` graph node** — 20th node in architecture graph (feature under onboarding)
- **Architecture lint CI** — `.github/workflows/beadloom-aac-lint.yml` runs `beadloom lint --strict` on PRs
- **Known Issues section** — README.md and README.ru.md link to UX Issues Log
- **36 new tests** (847 total)

### Fixed
- **12 documentation discrepancies** — README/architecture/CLI/MCP docs all said "18 commands, 8 tools" (actual: 21 commands, 10 tools); `docs polish` documented `--ref` flag but code uses `--ref-id`; MCP docs used `ref_ids` (array) but schema is `ref_id` (string); `list_nodes` had undocumented `kind` filter; onboarding README missing 3 exported functions; infrastructure README missing 5 reindex pipeline steps; getting-started.md said "Python only" (supports 4 languages); root graph node said "v1.3.0" (was v1.3.1)
- **`docs/getting-started.md`** — fully rewritten to reflect current bootstrap flow (rules, skeletons, MCP, IDE adapters, sync-check)
- **`.beadloom/README.md`** — added missing `get_status` and `prime` to MCP tools list

## [1.3.1] - 2026-02-13

Onboarding Quality: 10 bug-fixes from dogfooding on real projects (core-monolith, secondary-system).

### Fixed
- **Doctor 0% coverage** — `generate_skeletons()` writes `docs:` field back to services.yml (core-monolith: 0% → 95%, secondary-system: 0% → 83%)
- **Lint false positives** — empty `has_edge_to: {}` matcher (any node), removed `service-needs-parent` rule (core-monolith: 33 → 0 violations)
- **Polish deps empty** — `generate_polish_data()` reads `depends_on` edges from SQLite post-reindex
- **Polish text = 1 line** — new `format_polish_text()` with node details, symbols, deps, doc status
- **Preset misclassifies mobile** — `detect_preset()` checks React Native/Expo/Flutter before `services/` heuristic
- **Missing parser warning** — `check_parser_availability()` warns about missing tree-sitter grammars in bootstrap/reindex
- **Generic summaries** — detects Django apps, React components, Python packages, Dockerized services
- **Parenthesized ref_ids** — strips `()` from Expo router dirs (`(tabs)` → `tabs`)
- **Reindex ignores parsers** — parser fingerprint tracked; new parsers trigger full reindex
- **Skeleton count** — CLI shows "N created, M skipped (pre-existing)"

## [1.3.0] - 2026-02-13

Plug & Play Onboarding: from install to first useful result in one command.

### Added
- **`beadloom docs generate`** — generate doc skeletons (architecture.md, domain READMEs, service pages, feature SPECs) from knowledge graph
- **`beadloom docs polish`** — structured JSON/text output with code symbols, Mermaid diagrams, and AI enrichment prompts for agent-driven doc polish
- **`generate_docs` MCP tool** — 9th tool, returns polish data as JSON for AI agents
- **Auto-rules generation** — `beadloom init --bootstrap` now generates `rules.yml` with structural require rules (domain-needs-parent, feature-needs-domain, service-needs-parent)
- **Auto MCP config** — bootstrap auto-detects editor (Cursor, Windsurf, Claude Code) and creates `.mcp.json`
- **Root node + project name detection** — reads name from pyproject.toml/package.json/go.mod/Cargo.toml with directory fallback
- **Enhanced init output** — summary with Graph/Rules/Docs/MCP/Index counts and Next steps
- **Doc-generator feature** — added to knowledge graph under onboarding domain
- **13 end-to-end integration tests** — full pipeline from bootstrap through docs generate/polish with idempotency checks

## [1.2.0] - 2026-02-13

DDD restructuring: code, docs, and knowledge graph now follow domain-driven design.

### Changed
- **Code → DDD packages** — flat modules reorganized into 5 domain packages (`infrastructure/`, `context_oracle/`, `doc_sync/`, `onboarding/`, `graph/`) with `__init__.py` re-exports
- **Package names aligned to docs** — `context/` → `context_oracle/`, `sync/` → `doc_sync/`, `infra/` → `infrastructure/`
- **Services layer** — `cli.py` and `mcp_server.py` moved into `services/` package
- **Loose files absorbed** — `doctor.py` → `infrastructure/`, `watcher.py` → `infrastructure/`, `why.py` → `context_oracle/`
- **Docs → domain-first layout** — `docs/` restructured into `domains/`, `services/`, `guides/` directories
- **Knowledge graph updated** — 18 nodes (5 domains, 3 services, 9 features, 1 root), 32+ edges reflecting DDD structure; `doctor` and `watcher` reclassified as features under `infrastructure`
- **Architecture lint rules** — 2 rules: `domain-needs-parent`, `feature-needs-domain`
- **CLI reference** — all 18 commands documented
- **MCP docs** — all 8 tools documented
- **Doc coverage 100%** — SPEC.md for all 9 features (cache, search, why, graph-diff, rule-engine, import-resolver, doctor, reindex, watcher) + TUI service doc
- **`guides/ci-setup.md`** — linked to `beadloom` root node in knowledge graph
- **`architecture.md` constraints** — updated for multi-language support and configurable paths
- **`import-resolver` summary** — corrected from "Python import analysis" to "Multi-language import analysis"
- **README.md + README.ru.md** — abstract examples replaced with real Beadloom data (architecture rules, docs tree, context bundle example)

### Fixed
- Circular import in `graph/linter.py` resolved via lazy import of `incremental_reindex`
- Integration tests updated for new graph structure (domain nodes instead of `linter` node)

## [1.1.0] - 2026-02-12

Improved import analysis and broader project support.

### Added
- **Deep import analysis** — `depends_on` edges generated from resolved imports between graph nodes
- **Hierarchical source-prefix resolver** — handles Django-style imports (`apps.core.models`), TypeScript `@/` aliases, and nodes with/without trailing slash
- **Auto-reindex after init** — no more manual `beadloom reindex` needed after `--bootstrap` or interactive setup
- **Noise directory filtering** — `static`, `templates`, `migrations`, `fixtures`, `locale`, `media`, `assets` excluded from architecture node generation

### Fixed
- Source dir discovery expanded (`backend`, `frontend`, `server`, `client`, etc.) with fallback to scanning all non-vendor dirs
- `reindex` and `import_resolver` now read `scan_paths` from `config.yml` instead of hardcoding `src/lib/app`
- `node_modules` and other junk dirs filtered from recursive scans
- `.vue` files recognized as code extensions

## [1.0.0] - 2026-02-11

Architecture as Code: Beadloom evolves from documentation tool to architecture enforcement platform.

### Added
- **`beadloom lint`** — validate code against architecture boundary rules defined in YAML
- **Rule engine** — declarative `rules.yml` with `deny` and `require` directives
- **Import resolver** — static analysis for Python, TypeScript/JavaScript, Go, and Rust
- **Agent-aware constraints** — `get_context` MCP tool returns active rules alongside context
- **CI architecture gate** — `beadloom lint --strict` exits 1 on violations

### Fixed
- `beadloom ui` traceback when textual not installed (lazy import guard)
- TUI shows real data — edges, docs, sync status, proper counts
- `beadloom reindex` shows "up to date" with DB totals when nothing changed
- `beadloom watch` traceback when watchfiles not installed

## [0.7.0] - 2026-02-11

Developer Experience: interactive exploration and real-time feedback.

### Added
- **`beadloom ui`** — interactive terminal dashboard (Textual) for browsing domains, nodes, and edges
- **`beadloom why REF_ID`** — impact analysis showing upstream deps and downstream dependents
- **`beadloom diff`** — show graph changes since a git ref (nodes/edges added, removed, modified)
- **`beadloom watch`** — auto-reindex on file changes during development

## [0.6.0] - 2026-02-10

Performance and agent-native evolution: caching, search, and write operations.

### Added
- **L1 in-memory cache** — ContextCache integrated with MCP server for token savings
- **L2 SQLite cache** — persistent `bundle_cache` table survives MCP restarts
- **Incremental reindex** — `file_index` tracks hashes, only re-processes changed files
- **Auto-reindex in MCP** — detects stale index, triggers incremental reindex before responding
- **FTS5 full-text search** — `beadloom search` command + MCP `search` tool
- **MCP write tools** — `update_node`, `mark_synced` for agent-driven graph updates
- **`beadloom search`** — CLI command for searching nodes, docs, and code symbols

### Removed
- `sync-update --auto` flag and `llm_updater.py` — Beadloom is now fully agent-native with no LLM API dependency

## [0.5.0] - 2026-02-10

Team adoption: CI integration, health metrics, and external linking.

### Added
- **CI integration** — `beadloom sync-check --porcelain` for GitHub Actions / GitLab CI
- **Health dashboard** — `beadloom status` shows doc coverage trends, stale doc counts
- **`beadloom link`** — connect graph nodes to Jira, GitHub Issues, Linear
- **MCP templates** — ready-made `.mcp.json` snippets for Cursor, Claude Code, Windsurf

## [0.4.0] - 2026-02-10

Lower the barrier: from install to useful context in under 5 minutes.

### Added
- **Architecture presets** — `beadloom init --preset {monolith,microservices,monorepo}`
- **Smarter bootstrap** — infers domains from directory structure, detects common patterns
- **Zero-doc mode** — graph-only workflow without any Markdown files
- **Interactive bootstrap review** — confirm/edit generated nodes before committing

## [0.3.0] - 2026-02-10

Foundation and agent-native pivot.

### Added
- **AGENTS.md generation** — `beadloom reindex` produces `.beadloom/AGENTS.md` for AI agents
- **README rewrite** — new positioning, value proposition, comparison table
- **README.ru.md** — Russian translation

### Changed
- Deprecated `sync-update --auto` in favor of agent-native workflow
- Annotation coverage improved to 100% across all modules

## [0.2.0] - 2026-02-09

Extended features: interactive sync, multi-language indexing, PyPI publishing.

### Added
- `sync-update --auto` — LLM-assisted doc update (later removed in v0.6)
- Interactive `sync-update` review mode
- Multi-language tree-sitter indexer
- Init wizard for guided project setup
- PyPI publishing workflow with dynamic versioning
- End-to-end test suite

### Fixed
- Module-level annotation parsing
- Doc ref_map collision on duplicate prefixes
- Heading collision in Mermaid graph output

## [0.1.0] - 2026-02-09

Initial release: Context Oracle + Doc Sync Engine.

### Added
- **Context Oracle** — BFS graph traversal, deterministic context bundles
- **Doc Sync Engine** — code-to-doc relationship tracking, staleness detection
- **Knowledge graph** — YAML-based node/edge definition
- **MCP server** — stdio transport with `get_context`, `get_graph`, `list_nodes`, `sync_check`, `get_status`
- **CLI** — `init`, `reindex`, `ctx`, `graph`, `status`, `doctor`, `sync-check`, `sync-update`
- **Tree-sitter indexer** — Python source code annotation extraction
- **Git hooks** — pre-commit doc sync check
- mypy strict mode, 91% test coverage, MIT license
