# PLAN: BDL-083 — Debt to zero

> **Status:** Approved
> **Created:** 2026-10-18

---

## Epic Description

Seven slices, one PR each, in the order of the PRD's ruling 1. This PLAN designs S1 and S2 to
the bead and S3 to the measurement bead; S4–S7 are designed when S3 closes, each as a section
appended here and approved on its own (ruling 6). Beads are created per slice, after the section
is approved; existing beads that already hold an entry are reused, not duplicated.

## Dependency DAG

```mermaid
graph TD
    S1g[S1g the adopter fixture] --> S1a[S1a hooks: fail-safe, lint, ruff]
    S1g --> S1b[S1b liveness]
    S1g --> S1c[S1c ownership by changed files]
    S1g --> S1d[S1d the base: merge-base, --base, CI branch]
    S1g --> S1e[S1e Gate per-step ERROR]
    S1g --> S1e2[S1e2 the pipe-safe writer]
    S1g --> S1f[S1f issue-number check exit]
    S1a --> S1T[S1 test]
    S1b --> S1T
    S1c --> S1T
    S1d --> S1T
    S1e --> S1T
    S1e2 --> S1T
    S1f --> S1T
    S1T --> S1R[S1 review] --> S1W[S1 docs] --> S1P[S1 PR]
    S1P --> S2a[S2a rooms: two sources, nested distributions]
    S1P --> S2c[S2c config-check by the declared name]
    S1P --> S2d[S2d carry deletions, HEAD-difference report]
    S1P --> S2e[S2e the nested-root refusal]
    S1P --> S2f[S2f POSIX paths in the index, the pair list in the ledger]
    S1P --> S2g[S2g the lock's release landed before the push]
    S2a --> S2b[S2b the room's environment and hint]
    S2a --> S2F1[S2F1 pipeline sources declared]
    S2F1 --> S2T[S2 test]
    S2a --> S2T
    S2b --> S2T
    S2c --> S2T
    S2d --> S2T
    S2e --> S2T
    S2f --> S2T
    S2g --> S2T
    S1P --> S2h[S2h the Cursor composition]
    S2h --> S2T
    S2T --> S2R[S2 review] --> S2W[S2 docs] --> S2P[S2 PR]
    S2R --> S2F2[S2F2 the Cursor rule's rendered section] --> S2W
    S2P --> S3a[S3a Gate and CI entries]
    S2P --> S3b[S3b doc-sync entries]
    S2P --> S3c[S3c rules and lint entries]
    S2P --> S3d[S3d init and scanning entries]
    S2P --> S3e[S3e site and viewer entries]
    S2P --> S3f[S3f the rest]
    S3a --> S3z[S3z the archive, the stubs, the bead lists of S4–S7]
    S3b --> S3z
    S3c --> S3z
    S3d --> S3z
    S3e --> S3z
    S3f --> S3z
    S3z --> S3R[S3 review] --> S3P[S3 PR]
    S3P -.-> S4[S4–S7 designed from S3's result]
```

Parent: `beadloom-ba9w`.

## Beads

| ID | Tracker | Name | Priority | Depends On |
|---|---|---|---|---|
| S1g | `beadloom-483w` | dev: the adopter's layout as an anonymised fixture under `tests/fixtures/` — `backend/pyproject.toml` + `uv.lock`, `frontend/` (FSD, two spec files beside code), `.gitlab-ci.yml`, a domain and a feature sharing a subpackage name, `.beadloom/` initialised; a test that the fixture indexes | P0 | - |
| S1a | `beadloom-7i09` | dev: the composed hooks — pre-push exits non-zero with a sentence without `beadloom` on PATH and prints the verdict line or "the Gate did not run"; pre-commit runs `lint --strict` over the nodes of staged paths; the ruff leg shows stderr, tells exit 127 from 1, reads the owning project's configuration (D1; #326, #327) | P0 | S1g |
| S1b | `beadloom-q8x6` | dev: liveness for `forbid_import` and `test_import_boundary` — unmatchable glob vs live with nothing to ban, by the matcher on the glob's literal prefix; the second at `info` (D2; #328) | P0 | S1g |
| S1c | `beadloom-b23f` | dev: `derive_gate_ownership` attributes by the files a bead's commits changed; `unattributed` otherwise; the surfaces print the rule (D3; #329) | P0 | S1g |
| S1d | `beadloom-fgu8` | dev: `scope_base` — merge-base with the parent branch, `--base`, trunk as fallback; the base and the parent-attributed count in the headers of `scope-check`, the Gate step and `review-brief`; the CI branch from `GITHUB_HEAD_REF` or `CI_MERGE_REQUEST_SOURCE_BRANCH_NAME` (D4; #330, #344; `beadloom-tsqz` #300 closes inside) | P0 | S1g |
| S1e | `beadloom-ba9w.13` | dev: the Gate's per-step exception boundary and `ERROR` status; "N step(s) crashed" in the summary (D1; #318) | P0 | S1g |
| S1e2 | `beadloom-jwfc` | dev: `ci` writes through a writer that survives `EAGAIN` on a non-blocking pipe; the hook tells a Gate that crashed from one that failed; a test that hands it a non-blocking pipe (D1; #226) | P0 | S1g |
| S1f | `beadloom-6xdt` | dev: `issue-number check` and the Gate step share one function and one exit code (D5; #331) | P0 | S1g |
| S1T | `beadloom-rupp` | test: each S1 entry's own `Command` re-run on the fixture or this repository, red first then green; the three MAJOR moves as tests; the full tree once | P0 | S1a–S1f |
| S1R | `beadloom-pohj` | review: S1, bead id only; re-run after the fix beads | P0 | S1T, S1F1–S1F5 |
| S1F1 | `beadloom-4m0w` | dev: S1R Major 1 + Minor 5 — the post-step reports of the Gate inside the exception boundary; the lint summary counts statements at info | P0 | S1R (first pass) |
| S1F2 | `beadloom-ilrn` | dev: S1R Major 2 — the debt report counts `info` as neither an error nor a warning | P0 | S1R (first pass) |
| S1F3 | `beadloom-7kas` | dev: S1R Minors 3, 4, 6 and the nitpick — the printed ownership rule states its binding; the "can match none" sentence hedged; the hook names public; the fixture rule named for its glob | P0 | S1R (first pass) |
| S1F4 | `beadloom-ba9w.17` | dev: S1R — the MCP `complete_bead` gaps of the #318 class: `not_run` when the coverage report raised, the verdict room's census bounded | P0 | S1F3 |
| S1F5 | `beadloom-ba9w.18` | dev: S1R pass 2 — the `Bead:` trailer in the message's final paragraph (format, fragments, checklist); the ownership report names a line git reads no trailer from; the MCP verdict reads the gate's room; the source-root lead-in; two nitpicks | P0 | S1R (second pass) |
| S1F6 | `beadloom-g64s` | dev: the JSON and MCP `claims` entry names the commits whose `Bead:` line git reads no trailer from; the pass-3 nitpicks | P0 | S1R (third pass) |
| S1R6 | `beadloom-sywb` | review: fix 6, bead id only | P0 | S1F6 |
| S1F7 | `beadloom-kdx7` | dev: `placement` a token with the sentence beside it; the `complete_bead` tool description points at the verdict | P0 | S1R6 |
| S1R7 | `beadloom-mnln` | review: fix 7, bead id only | P0 | S1F7 |
| S1F8 | `beadloom-tlgk` | dev: the pipe-safe writer waits for room with `poll`, not `select` (Linux FD_SETSIZE); a test over a descriptor >= 1024 | P0 | S1P (CI) |
| S1R8 | `beadloom-kwc3` | review: fix 8, bead id only | P0 | S1F8 |
| S1W | `beadloom-hfxv` | tech-writer: the ci-gate and rule-engine SPECs, `docs/guides/ci-setup.md` (the hook's new behaviour), `docs/guides/public-api.md` (the MAJOR moves), CHANGELOG | P0 | S1R, S1R6, S1R7 |
| S1P | `beadloom-c5m5` | coordinator: S1 PR, merge on green | P0 | S1W, S1R8 |
| S2a | `beadloom-3618` | dev: `rooms` reads `.github/workflows/*.yml` and `.gitlab-ci.yml` as sources of legs, each room carrying its source; distributions by `**/pyproject.toml` under `scan_paths`; a CI the census cannot read is a named skip in `ci`; `gate-coverage` reads the same sources (D6; #332) | P0 | S1P |
| S2b | `beadloom-cptm` | dev: `clean-room` builds the environment of the distribution that owns the carried files from its `uv.lock` (`uv sync --frozen`), derives the "Measure in the room" hint from it, names the no-`.git` limit (D6; #333; `beadloom-ba9w.1` #311 closes inside) | P0 | S2a |
| S2c | `beadloom-ixbd` | dev: `config-check` composes by the declared project name and names both files; one verdict in a room, a worktree and the checkout (D7; #334) | P0 | S1P |
| S2d | `beadloom-flrc` | dev: `--carry` of a path the tree no longer holds is a deletion in the room; the room reports files where the tree differs from HEAD by more than this bead's commits (D6; #335) | P0 | S1P |
| S2e | `beadloom-7pd6` | dev: a project root below the git root is refused by `init` and `doctor` in words, non-zero (D6; #325) | P0 | S1P |
| S2f | `beadloom-27br` | dev: indexed paths written as POSIX at every write site and `source:` normalised at every match site; `doctor` names a backslash index as one to rebuild; `sync-surface.json` carries the pair list; a backslash test over the three match sites and a simulated-separator index of the fixture (D11; #353) | P0 | S1P |
| S2g | `beadloom-89gm` | dev: the composed landing fragments and the coordinator checklist state acquire → commit → release → export landed → push; the pre-push hook refuses a tree whose export holds the slot for the pushed bead; `waves` names the remedy for a slot held by a closed bead; two tests (D12; #354) | P0 | S1P |
| S2F1 | `beadloom-ba9w.22` | dev: the pipeline files the census reads are declared in `config.yml` under `rooms.pipelines`; unset reads every file present; a present file the key excludes is set aside naming the key; S2a's GitHub-first ordering withdrawn; this repository declares `[github]`; three tests (D6 amended) | P0 | S2a |
| S2h | `beadloom-ybxm` | dev: `setup-agentic-flow --tool cursor` composes the core, the project layer, the STACK overlay and the four commands into `.cursor/rules/` as `alwaysApply` rules; `config-check` names a tool whose composition lacks a layer and stops reporting `.claude/agents/<role>.md` missing on a cursor-only project; `setup-mcp` and `init --bootstrap` write a portable MCP command; the composed `task-init` text names an absolute plan path (D13; #356 a, e, g) | P0 | S1P |
| S2T | `beadloom-w2v6` | test: each S2 entry's own `Command` on the fixture — a named room, a built environment, one `config-check` verdict in a room and the checkout, one pair set under both separators, the lock's release landed before the push; the full tree once | P0 | S2a–S2h, S2F1 |
| S2R | `beadloom-x94h` | review: S2, bead id only; re-run after the fix beads | P0 | S2T, S2F2 |
| S2F2 | `beadloom-ba9w.24` | dev: S2R pass 1 Major 1 — the Cursor core rule's rendered project-info section blanked on both sides of the drift comparison as the CLAUDE.md check does; `setup-rules --refresh` re-renders it in the Cursor rule (D13) | P0 | S2R (first pass) |
| S2W | `beadloom-sc9d` | tech-writer: the verdict-room and wave-plan SPECs, `docs/guides/parallel-waves.md` (the room's environment and hint), the monorepo paragraph of `docs/getting-started.md`, CHANGELOG | P0 | S2R, S2F2 |
| S2P | `beadloom-6svu` | coordinator: S2 PR, merge on green | P0 | S2W |
| S3a | `beadloom-k6f1` | measure: the open entries of the Gate, CI, hooks and rooms area, each re-run by its `Command` on the S2 version; closed with evidence, filed as a bead under `beadloom-ba9w`, or put to the owner for a `Won't fix` ruling (D9) | P0 | S2P |
| S3b | `beadloom-wvcc` | measure: the doc-sync and docs-audit entries, the same protocol | P0 | S2P |
| S3c | `beadloom-al1i` | measure: the rules, lint and liveness entries | P0 | S2P |
| S3d | `beadloom-d9te` | measure: the `init`, scanning and `doctor` entries | P0 | S2P |
| S3e | `beadloom-8pzg` | measure: the site, viewer and portal entries | P0 | S2P |
| S3f | `beadloom-3jlv` | measure: every remaining entry (TUI, MCP, federation, release, process) | P0 | S2P |
| S3z | `beadloom-mhi2` | dev: the archive and the stubs written, #196 and #288 accounted for, `measured_on` stamped on every surviving entry, the bead lists of S4–S7 drafted as PLAN sections for the owner | P0 | S3a–S3f |
| S3R | `beadloom-rrz5` | review: S3 — every close carries evidence, every live entry a bead, every ruling a reason; bead id only | P0 | S3z |
| S3P | `beadloom-3me7` | coordinator: S3 PR, merge on green; the S4–S7 sections put to the owner | P0 | S3R |

S4–S7 are not in this table yet: their beads are drawn from S3z's result and appended here as
sections, each approved before its beads are created. S3z drafted the four sections at the end
of this document on 2026-10-20, with the rulings the re-measurement puts to the owner; the beads
it created for live entries are children of `beadloom-ba9w` so that every live entry names one,
and a section the owner rejects closes its beads as not planned.

### S3 — the assignment of the open index (132 entries on 2026-10-20)

Each measure bead re-runs its entries by their own `Command` on the S2 version (`main` at `41245dc7`), in a git worktree or a fixture copy under the scratchpad and never on the main checkout's index, and writes one evidence file `s3/<key>.md` in this folder: one section per entry — the command, where it ran, what it printed, the outcome (closed / live / Won't-fix candidate), the bead reused or proposed. S3z writes the archive, the index and `measured_on` from the six files. An entry measured under the wrong area is named in the file under "not this area" and S3z routes it.

| Bead | Area | Entries |
|---|---|---|
| S3a | the Gate, CI, hooks, rooms, scope-check, ownership, the issue-log leg | #357, #354, #353, #335, #334, #333, #332, #331, #330, #329, #327, #326, #325, #321, #318, #311, #310, #301, #300, #287, #280, #276, #273, #246, #226, #199, #198, #178 |
| S3b | doc-sync, docs-audit, doc shape, the README pair | #349, #348, #347, #346, #345, #342, #322, #315, #279, #223, #209, #208, #206, #205, #203, #202, #200, #190, #179, #167, #166, #163, #161, #140, #138, #134 |
| S3c | rules, lint, liveness, the debt report, FSD | #352, #341, #340, #328, #323, #312, #295, #294, #292, #291, #222, #221, #201, #197, #158, #148, #147 |
| S3d | `init`, scanning, the index, `doctor`, `ctx`, `impact`, flow setup | #356, #351, #350, #339, #338, #337, #324, #320, #319, #317, #314, #293, #290, #278, #277, #263, #225, #220, #218, #217, #215, #184, #176, #162, #145, #95, #73 |
| S3e | the site, graph output, snapshot, federation, AsyncAPI | #343, #160, #149 |
| S3f | waves, review-brief, active-sync, the branch binding, the test suite, external, research | #355, #344, #336, #316, #309, #308, #302, #299, #297, #286, #275, #272, #271, #269, #268, #260, #257, #242, #232, #230, #229, #224, #219, #210, #187, #185, #168, #156, #155, #154, #96 |

## Bead Details

Each dev bead's "what to do" is its RFC decision; "done when" is the PRD goal's *Done when*
plus: the entry's own `Command` red first on the fixture or this repository and green after;
the MAJOR moves as tests; two-level verification; the full tree once per slice by its test bead;
commits by path under the landing lock; the entry's text in the issue log untouched until S3
closes it with the evidence the test bead recorded. `beadloom waves` derives the waves from the
beads' scopes: S1d, S1e, S1e2 and S1f share `application/gate.py` and `services/commands/federation.py`,
so the derivation, not this table, says which of them run together. Measurement beads of S3
write no code; their output is the archive text, the bead list and the rulings list, each line
with the date, the version and the command that was run.

## S3 — rulings put to the owner

Measured by the six S3 beads on 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`); the
evidence of each row is the entry's section in `s3/S3<x>.md`. A Won't-fix candidate stays open
in the issue log, with `measured_on`, until the owner rules; a ruling the owner gives is
archived with its reason. The owner accepted every recommendation on 2026-10-20, with one
addition on #353, and `beadloom-ba9w.28` applied the rulings the same day: the Ruling column
records each.

| Entry | The question | The measurer's recommendation | Bead | Ruling |
|---|---|---|---|---|
| #198 | Over a tree that is not a git work tree, `ci` exits 0 with `sync-check WARN: 0 pair(s) fresh, 845 NOT VERIFIED`. Keep the WARN at exit 0, or block? | S3a: Won't-fix candidate. For keeping WARN: a tree without git cannot be verified, and blocking punishes a checkout style. Against: the clean room has no `.git` by construction and is where verdicts are taken. #273 holds the reporting half (`beadloom-3bzw`). | none | accepted 2026-10-20 |
| #178 | An `infra` verdict of the `ai-techwriter` job exits 0 with a warning annotation, so a required check reports success over documents it did not check. Exit 1 on `infra`, drop the job from the required set, or keep it? | S3a: Won't-fix candidate, read in the code and not run. The exit 0 is a recorded decision, and no exit code gives an Actions job a neutral conclusion. | none | accepted 2026-10-20 |
| #187 | `bd list --json` still returns a filtered view as a bare list (bd 1.0.4); every Beadloom call site of `bd list` is secured (`bd-calls`: 0 unsecured). | S3f: Won't fix as External, like #97: archive this project's half as closed and move the upstream half to Excluded Issues. | none | accepted 2026-10-20 |
| #168 | No seed is pinned in CI or `addopts`, and every run prints its seed. Pin a seed? | S3f: Won't fix. A red run is replayable from the seed it prints, the shared live index that made seeds not reproduce is gone since BDL-074, and a pinned seed removes the order-dependence search the plugin was added for (BDL-059 S1). | none | accepted 2026-10-20 |
| #73 | `doctor` warns on version and package claims in a hand-written `CLAUDE.md`. Limit the check to the generated regions? | S3d: Won't fix. The warning now compares the claims with this project's declared version and packages, is true and at `warn`; limiting it to the generated regions would stop it catching a `CLAUDE.md` carried over from another project. If the owner prefers the entry's Expected, the bead is "doctor reads version and package claims only inside the auto regions". | none | accepted 2026-10-20 |
| #160 | Nothing under `src/` calls the AsyncAPI adapter, five documents describe it as ingestion, and a contract pointing at an AsyncAPI document federates CONFIRMED over a body nobody read (#365). Wire it, or downgrade the claims? | S3e: either re-parent `beadloom-g79p` under `beadloom-ba9w` and wire the adapter, or downgrade the five claims to "unwired building block" now; the second costs a document edit, and while it waits the claim stays false. | `beadloom-g79p` (deferred, P2, no parent) | accepted 2026-10-20 |
| #219 | The brief reports 52 of 52 commit bodies as reachable and withholds none: option (b) shipped, and no decision between (a), (b) and (c) is recorded. | S3f: (b) as shipped is a candidate for closing the bead. The bead is one the PRD keeps outside this epic (the flow-lesson organ). | `beadloom-tm76` | accepted 2026-10-20 |
| #223 | `docs quality` reports `missing-section: 146 finding(s) over 328 read` (102 of 256 on 2026-09-02), at `warn`, so the Gate's `docs-quality` step reads WARN and `ci` exits 0. A dated cut-off: documents before the date are exempt by a dated stand-down with its reason, and the Gate's count falls to the documents written since, where a new departure is visible. A computed count: the 146 stay in every run, stated as a standing fact the Gate compares against, so growth shows and the old departures never leave. Won't fix with a stand-down: the entry closes, the warn stays at 146 and nobody watches it. | S3F1: the dated cut-off, recorded as a stand-down in the flow-suppression shape, because the archive describes closed work with nothing to revise it against and PRD goal 8 needs a count where growth shows; it differs from the owner's 2026-09-02 decision not to scope the corpus only in that the exemption is declared and dated rather than a silent path exclusion, so the owner rules whether that decision still holds. | `beadloom-l27n` | accepted 2026-10-20 |
| #208 | Two docstrings in `graph/rules` are false; prose that names no dead symbol is a class nothing mechanical can find. Rule the class? | S3b: fix the two docstrings by the bead, and rule the class a Won't fix: no check finds prose that names nothing. | `beadloom-aiha` | accepted 2026-10-20 |
| #206 | Every `docs/**/features/*/SPEC.md` (52 files) is excluded from `docs audit` by a built-in pattern; the audit names them under Documents Not Read. Reading them catches what drifted there (the 2026-08-26 sweep found three references to a release that never existed and stale gate step lists in eight files) and lets #179's type count be checked in the rule-engine SPEC; it costs a first run of findings to triage, many of them the misreads #301, #205 and #190 hold, because SPECs are full of dated and historical numbers. Keeping the exclusion costs nothing and leaves 52 contracts unchecked. | S3F1: read the SPECs, after `beadloom-y3qu` (#301, #205) and `beadloom-6nk6` (#190) land, because those are the extractor misreads that would flood the first run with false stale facts; until then keep the exclusion, as now named in the audit's output. | `beadloom-ik18` | accepted 2026-10-20 |
| #293 | The entry's own rule is one month without the signature (about 2026-10-29); 21 days measured clean (the suite under `--cov`, the 5 failed CI runs since 2026-09-29). The S3 review read the 10 cancelled runs S3d left unread: 8 finished all six test jobs green, and 2 were cancelled before any test ran. Waive the remaining 9 days, or hold the month? | S3d: closed on the evidence. The S3 review returned the entry to the open index, where it stays until the owner rules: waiving closes it now on the 21 days measured; holding closes it on about 2026-10-29 if no run between now and then prints the signature, at the cost of one more open entry for nine days. | none (`beadloom-qq6m`, closed) | accepted 2026-10-20 |
| #154, #155 | The two research notes are partly shipped: #154 C and the rule half of I; #155 A (`waves`) and C (`review-brief`). Archive them as research, carrying the open items as beads? | S3f: archive both as research with the shipped items named; carry #154 F (`beadloom-vom5`) and #154 H with #155 B (`beadloom-wvf3`). | `beadloom-vom5`, `beadloom-wvf3` | accepted 2026-10-20 |
| #353 | The Windows half cannot be measured without a Windows room (the leg was withdrawn); the platform-free half holds (`sync-surface.json` lists its 845 pairs, the simulated-separator tests pass, 104 tests). Close on that evidence, or keep the entry open until a Windows room exists? | S3a: not reproducible here; the separator half stays unmeasured until a Windows room exists. | none (`beadloom-27br`, S2f, closed) | accepted 2026-10-20; #353: closed on the Darwin evidence, the Windows half asked of the adopter's teammate separately |
| #297 | The live entry's bead `beadloom-6rfz` is a flow-lesson organ bead the PRD keeps outside this epic, while D9 asks for a bead under `beadloom-ba9w`. Keep it outside, or adopt it into S7? | S3z: the PRD's non-goal decides unless the owner adopts it; the same question holds for `beadloom-tm76` (#219). | `beadloom-6rfz` | accepted 2026-10-20 |
| #217 | After `init --mode import`, `init --bootstrap` names both orphaned domains and parents neither. The bead's three options: (a) parent the orphans on a later run, which leaves a complete graph and edits a graph file the adopter may have authored; (b) report them and stop, which is honest and leaves a manual repair with no reminder; (c) parent only nodes carrying provenance that Beadloom wrote them, which needs provenance the graph does not record today. | S3F1: (b), with #363's fix as the reminder, because every other BDL-067 fix kept Beadloom from editing a graph the adopter owns, and (c) is a feature (recorded provenance) this epic's non-goal excludes. Under (b), `init --bootstrap` exits non-zero while the graph it leaves fails its rules (#363, `beadloom-dw74`), so the repair is no longer silent; (a) stays available if the owner prefers completeness over that line. | `beadloom-gv0z` | accepted 2026-10-20 |
| #323 | No naming of a grouped slice's `@x` API passes both Beadloom and Steiger 0.7.0: Steiger accepts only `invoice/@x/payment/receipt/index.ts`, Beadloom only `invoice/@x/receipt.ts`. Form A: Beadloom also reads `@x/<group>/<slice>` (a folder with its index, Steiger's form) as the grouped importer's API, a change to `graph/rules/cross_imports.py` and its tests. Form B: a row in the rule-engine SPEC table "Where Beadloom and Steiger differ" and a sentence in the dev and review FSD overlays, documents only. | S3F1: A, because B documents a state in which a project that groups its slices as the specification shows and runs the two linters `init` installs is red on one of them whatever it names the file, and A is the only measured form that makes both green. A changes what `fsd-public-api` accepts, so its rule is agreed with the owner before code; B costs one document edit and fixes nothing. | `beadloom-ben1` | accepted 2026-10-20 |
| D9 placement | 26 of the 36 reused beads have no parent; D9 asks for a live entry's bead under `beadloom-ba9w`. | S3z: re-parent each with its slice's approval, except the beads the PRD keeps outside (`beadloom-tm76`, `beadloom-6rfz`), the CI trust boundary `beadloom-dlb6` (its own ROADMAP item) and `beadloom-g79p` until #160 is ruled. | the reused rows below | accepted 2026-10-20; done 2026-10-20 by `beadloom-ba9w.28`: the 22 re-parented under `beadloom-ba9w`, the four exceptions left without a parent |

## S4 — the false-stale family (Approved 2026-10-20)

PRD goal 4: a file owned by another node is not an untracked file of the directory's node,
incremental `reindex` opens pairs for new files, `symbols_changed` names what clears it, the
test mirror requires the module file, a test file's import is a test edge, an annotation
decides ownership, and the four populations called "stale docs" are named per surface
(`beadloom-r9t5`). Done when each entry's own command is re-run green and `sync-check` on this
repository reports the same population it did before, in words.

| Tracker | BDL-UX | Priority | Bead | What |
|---|---|---|---|---|
| `beadloom-zl7e` | #361 | P2 | created by S3z | sync-check is not idempotent after a code and document edit: the first run records the document edit and judges before it (false stale), the second reads ok |
| `beadloom-fvi6` | #349 | P3 | created by S3z | a spec file beside the code does not pair with the node's document as code, and sync-update --pair names the pairs it attests |
| `beadloom-js85` | #348 | P2 | created by S3z | incremental reindex opens the pair for a new file under a node's source, and the untracked_files hint names reindex --full first |
| `beadloom-su66` | #347 | P2 | created by S3z | a file owned by another node's source or annotation is not an untracked file of the directory's node, and details name the owner |
| `beadloom-ba9w.30` | #366 | P2 | created by the coordinator 2026-10-20 after the #349 hand-back, by the owner's ruling | a file under a declared test root stays a test wherever the root lies: the site scaffold's e2e specs leave the pair surface (847 → 814), and a node whose only files are tests reads no false reason; after `su66`, before S4T |
| `beadloom-ba9w.31` | #338 clause 3 | P2 | created by the coordinator 2026-10-21 by the owner's ruling | the test edge visible in every reader: `ctx`, `why`, the Mermaid graph, the generated node document's own heading, the viewer's edge kind; after `rq15`, before S4T |
| `beadloom-zuby` | #316 | P2 | created by S3z; pulled from S7 into S4 on 2026-10-21 (the reader read zero rows of this RFC for the whole epic; S4T/S4R rely on it) | a ## Axes section reads the tables of its ### subsections, and a section read as zero rows is an empty-section finding and a '0 axes read' line beside the scope-check verdict |
| `beadloom-awx4` | #367 | P2 | created by the coordinator 2026-10-21 from the hand-back of `zuby` (#316) | a table under a `## Axes` subsection is placed by the nearest heading that places against the declared sections, so decision-reason judges it as the section's own table; the rule waits for the owner's word before code; before S4T |
| `beadloom-ovc9` | #368 | P2 | created by the coordinator 2026-10-21 from the hand-back of `zuby` (#316) | `waves` renders the declared axes' seed and unreached counts per derivation block; after `rq15` by the wave plan (`wave-plan` → `rule-engine`), before S4T |
| `beadloom-jbbi` | #369 | P2 | created by the coordinator 2026-10-21 from the hand-back of `zuby` (#316) | a ruled-out scope-check finding names each axis once and the number of tables that ruled the node out; beside `rq15` by the wave plan, before S4T |
| `beadloom-tvap` | #370 | P2 | created by the coordinator 2026-10-21 from the hand-off of `zl7e` (#361) | a CRLF code file reads ok on a freshly indexed tree: the index and sync-check hash one content from one function; the rule (bytes or normalised text) waits for the owner's word before code; after `rq15` (`engine.py`), before S4T |
| `beadloom-1mpi` | #371 | P2 | created by the coordinator 2026-10-21 from the hand-back of `ba9w.31` (#338 clause 3) | the TUI shows a test edge apart from a code edge, as every other reader does; the rule is the #338 ruling; before S4T |
| `beadloom-e8ds` | #372 | P2 | created by the coordinator 2026-10-21 from the hand-backs of `ba9w.31` and `su66` | `sync-update --pair --code` attests exactly the pair it names and states the pairs it attested; the entry's Expected, no new rule; before S4T |
| `beadloom-gri6` | #373 | P2 | created by the coordinator 2026-10-21 from the hand-back of `ba9w.30` | the first `sync-check` judges an edit made since the index was built as a second run would: no false ok without a prior check; the entry's Expected, no new rule; after `ba9w.30`; before S4T |
| `beadloom-ub74` | #374 | P1 | created by the coordinator 2026-10-21 from the hand-back of `e8ds` | every verdict names the beadloom that produced it (version, import path) and says when the project's own environment resolves another; exit code unchanged; the entry's Expected; before S4T |
| `beadloom-m9b6` | #375 | P1 | created by the coordinator 2026-10-21 from the S4T hand-back | the untracked check reads every file the index reads at any depth under the source and states what it read; rule for the owner; after S4T, reviewed by `pbi2` before S4W |
| `beadloom-pbi2` | review | P1 | created by the coordinator 2026-10-21 beside `m9b6` | the S4 review follow-up over the #375 bead, bead id only; S4W depends on it |
| `beadloom-5lnh` | S4R fix 1 | P1 | created by the coordinator 2026-10-21 from the S4R verdict | #361: a code edit after the reindex that recorded a document edit reads stale; rule for the owner; `law7` re-runs after it |
| `beadloom-evgb` | S4R fix 2 | P1 | created by the coordinator 2026-10-21 from the S4R verdict | #338 + #366: one reader answers whether a file is a test, a database error is not 'no tests'; `law7` re-runs after it |
| `beadloom-swov` | S4R fix 3 | P2 | created by the coordinator 2026-10-21 from the S4R verdict | #342: owner claims read once per run, doctor's two-nodes row for a `part_of` child's helpers; `law7` re-runs after it |
| `beadloom-gzla` | #376 | P2 | created by the coordinator 2026-10-21 from the hand-back of `m9b6` | one extension list and one walk for the scanner, the watchers and the reindex walk; the scanner's set change measured; before the `law7` re-run |
| `beadloom-j93v` | pbi2 fix | P1 | created by the coordinator 2026-10-21 from the pbi2 verdict | the MCP `sync_check` tool returns the documented keys only, one walk per sync-check, the read sentence once per node; `pbi2` re-runs after it |
| `beadloom-vc0c` | evgb follow-up | P2 | created by the coordinator 2026-10-21 from the hand-back of `evgb` | every remaining broad database catch narrows to the missing-table case, a locked index raises; `law7` re-runs after it |
| `beadloom-ywff` | #377 | P2 | created by the coordinator 2026-10-21 from the hand-back of `gzla` | the watchers watch the scan paths through one filter and name them, the audit's language fact reads the index's mapping; before the `law7` re-run |
| `beadloom-idzq` | #378 | P3 | created by the coordinator 2026-10-22 from the hand-back of `swov`, deferred to S5 | a full reindex reads the git-activity map and the test mirror once per run; verdicts byte-identical; timings stated |
| `beadloom-8rc9` | vc0c follow-up | P2 | created by the coordinator 2026-10-22 from the hand-back of `vc0c` | the TUI's sync panel reads a locked index as an error it shows, not as zero stale pairs; the pin widened to tuple handlers; `law7` re-runs after it |
| `beadloom-j8cx` | #379 | P3 | created by the coordinator 2026-10-22 from the hand-back of `8rc9`, deferred to S5 | `status` names the node it could not read, the TUI asks once per refresh, the app opens over a locked index in read mode; the pin widened to superclass handlers |
| `beadloom-mgux` | S4R fix 2nd round | P1 | created by the coordinator 2026-10-22 from the law7 re-run | the graph README's resolver passages after swov, doctor's catch-all handlers read a lock as not run, the reindex alias; `law7` runs a third time after it |
| `beadloom-vvxy` | #380 | P1 | created by the coordinator 2026-10-23 from the hand-back of `mgux`; `law7` (third run) depends on it | `doctor`'s source-coverage handlers and the separator check answer a lock as a `NOT_RUN` row named in the population line; the pin's count follows; `reindex/full.py` and `incremental.py` formatted |
| `beadloom-xn6k` | #381 | P3 | created by the coordinator 2026-10-23 from the hand-back of `mgux`, deferred to S5 | `has_fts5` reads only a missing module or table as 'no FTS5' and otherwise names the index it could not read |
| `beadloom-sx7i` | #382 | P3 | created by the coordinator 2026-10-24 from the hand-back of `vvxy`, deferred to S5 | a lock met by any doctor check reads as that check not run, exit 0 when nothing that ran failed; source coverage judges the root it is given |
| `beadloom-4epc` | #383 | P1 | created by the coordinator 2026-10-24 from the `law7` third run (major); `law7` (fourth run) depends on it | `resolve_go_import` answers through the run's `FileOwnership.owner_of`; one owner on the Go fixture; the README sentence narrowed to Swift and the JVM |
| `beadloom-zw6d` | #384 | P1 | created by the coordinator 2026-10-24 from the `law7` third run (minor + nitpick); `law7` (fourth run) depends on it | the portal's Doctor card carries the not-run count and is not PASS over it; the separator check keeps earlier tables' findings beside the NOT_RUN row |
| `beadloom-nmoy` | #385 | P3 | created by the coordinator 2026-10-24 from the `law7` third run, deferred to S5 | `room_extras.feature` asserts about the room it runs in |
| `beadloom-up9a` | #386 | P3 | created by the coordinator 2026-10-24 from the hand-back of `zw6d`, deferred to S5 | a site build over an index of an older shape names the shape and `reindex --full` as a row, not a traceback |
| `beadloom-2hd2` | #387 | P1 | created by the coordinator 2026-10-24 from the `law7` fourth run (minor 1); rule-first, the owner's word awaited; after `n2io`; reviewed by `d5i5` | a partly run check is counted among the checks that ran and named in a 'partly run' clause by `doctor_summary` and the card through one function |
| `beadloom-d5i5` | S4R′ | P1 | created by the coordinator 2026-10-24; one scoped review of the ten S4 tail beads; pass 1 2026-10-24 ISSUES (→ `ndzb`, `3z7d`); re-run after them and after `qi3l`, `tnyn`, `p6d4`, `rrx9`, `7sdl`; pass 2 2026-10-25 ISSUES (→ `i72n` S4, `11i1`, `81s8` S5); pass 3 after `i72n` (landed `9b11e922`), `f4ij` (#445, landed `e0ded298`), `m0eg` (#447, landed `f89629e9`), `3x0f` (#449, landed `8d46c1de`), `tek4` (#450, landed `f82c16e8`) `dgaq` (#453, landed `cd553f2a`), `b4ql` (#461, landed `26a87656`) and `btyv` (#458, landed `7de551c8` and `237caccb`); pass 3 2026-10-26 ISSUES (→ `x1dl` S4 rule-first, `voo5` S4 tech-writer, `jleh` S5; folds into `nyrq`, `gy2n`, `i12i`, `s5kx`, `nlop`); pass 4 after `voo5`, `x1dl`; `7bi4` depends on it | REVIEW OK over every S4 tail bead |
| `beadloom-qzau` | #388 | P2 | created by the coordinator 2026-10-24 from the `law7` fourth run (minor 2), S5; the owner's rule of 2026-10-24: attribution by the identifiers the importer uses | a Go import of a package split across nodes gives one edge per owner of the files that declare the identifiers used; an identifier declared nowhere in the package is named in the reindex report |
| `beadloom-3tnn` | #389 | P2 | created by the coordinator 2026-10-24 from the `n2io` hand-back (three hand-offs that live in code, which the tech-writer does not edit); reviewed by `d5i5`; `7bi4` depends on it | the two `--since` docstrings name `git cat-file --filters`, the viewer legend uses the overview line's pair wording, the published-docs docstring states the current reason |
| `beadloom-ky4s` | #390 | P1 | created by the coordinator 2026-10-24 from the `3tnn` hand-back; rule-first, the owner's rule given 2026-10-24, the order amended with `doc_changed` after `597t`; reviewed by `d5i5`; `7bi4` depends on it | the published-docs badge names the row's own verdict (missing > stale > incomplete > unverified > ok, exempt as exempt, reference only for a document tied to no code) and reads `check_sync` with the CLI's `section_requirements` |
| `beadloom-wthf` | #391 | P3 | created by the coordinator 2026-10-24 from the `3tnn` hand-back; deferred to S5 | the AlertBanner's text and six scaffold comments/titles use the pair wording |
| `beadloom-597t` | #392 | P1 | created by the coordinator 2026-10-24 from the `n2io` and `3tnn` observations; the owner's rule of 2026-10-24; S4, reviewed by `d5i5`; `7bi4` depends on it | a document edited after the index over unchanged code is not `stale`: its row names the document as changed after the index and the reindex, the summary counts it in its own bucket, the exit code does not move to 2 for it alone |
| `beadloom-ze7s` | — | P2 | created by the coordinator 2026-10-24 by the owner's ruling; S5, the first bead after the S4 merge, runs alone | `ruff format` over the tree in one commit, a `ruff format --check` leg in CI and in the pre-commit hook, the command in the STACK checklist |
| `beadloom-2w8u` | #393 | P1 | created by the coordinator 2026-10-24 from the `2hd2` hand-back; the rule derived from the owner's #387 ruling; S4, reviewed by `d5i5`; `7bi4` depends on it | a doctor check that read something states what it read in an OK row beside its NOT_RUN rows, so a separator check that read three tables clean reads partly run; every NOT_RUN-capable check audited |
| `beadloom-9r6o` | #394 | P1 | created by the coordinator 2026-10-24 from the `597t` hand-back; the family's standing rule applied; S4, reviewed by `d5i5`; `7bi4` depends on it | `sync-update --check` prints each pair's own verdict in `sync-check`'s vocabulary through the same formatter; the other modes audited |
| `beadloom-pnpr` | #395 | P1 | created by the coordinator 2026-10-24 from the `9r6o` hand-back; rule-first, the owner's rule given 2026-10-24; S4, reviewed by `d5i5`; `7bi4`, `y1ew` (BDL-076, the `--yes` crash, #399) and `s5kx` depend on it | every `sync-update` mode names each pair's own verdict through `sync-check`'s formatter and attests only stale and unverified pairs; missing, exempt, doc_changed and incomplete are named and left; `--all` selects by any such pair; 'up to date' only over all-ok |
| `beadloom-xr2i` | #396 | P1 | created by the coordinator 2026-10-24 from the `9r6o` hand-back; the rule derived from the owner's #390 ruling; S4, landed `9d5110f4` 2026-10-24, reviewed by `d5i5`; `7bi4` depends on it | every `check_sync` caller passes the project's section requirements (`waves` first) or is named in one list with its reason, and a test holds the list |
| `beadloom-nuoc` | #397 | P3 | created by the coordinator 2026-10-24 from the `9r6o` hand-back; S5; the owner chooses which side moves | the documents' 'never writes' and `sync-update --check`'s recorded check agree |
| `beadloom-s5kx` | #398 | P3 | created by the coordinator 2026-10-24 from the `9r6o` hand-back; S5, after `pnpr` and `ze7s` | the row formatter and the attesting logic leave `services/commands/docsync.py`; no output changes |
| `beadloom-0abo` | S4W2 | P1 | created by the coordinator 2026-10-24 from the `ky4s` hand-back; tech-writer, docs and the README pair only; reviewed by `d5i5`; `7bi4` depends on it | the seven documents that watch the graph surface read against `ky4s`'s two `depends_on` edges: edited where they state the dependency, attested where they do not |
| `beadloom-5hp4` | #400 | P3 | created by the coordinator 2026-10-24 from the `ky4s` hand-back; S5, rule-first | the Gate's ownership report compares a finding against the base or states 'present before this commit' |
| `beadloom-0qkv` | #401 | P3 | created by the coordinator 2026-10-24 from the `ky4s` hand-back; S5, rule-first | the watched surfaces' baseline travels with the repository, or the sync-check leg states it had no baseline and did not judge drift |
| `beadloom-nlop` | #402 | P3 | created by the coordinator 2026-10-24 from the `ky4s` hand-back; S5 | `build_published_docs` finds the documentation folder through the engine's `resolve_docs_dir` |
| `beadloom-9xb1` | #403 | P1 | created by the coordinator 2026-10-24 from the `pnpr` hand-back; the #395 ruling applied to the MCP surface; S4, reviewed by `d5i5`; `7bi4` depends on it | the MCP `mark_synced` tool reads and attests through the CLI's reader and attesting function: stale and unverified attested, the rest named, no row for a missing pair |
| `beadloom-6zpt` | #404 | P3 | created by the coordinator 2026-10-24 from the `9xb1` hand-back; S5 | the MCP listing's `mark_synced` sentence states the #395 rule and is held to the handler by test; every tool description audited |
| `beadloom-gjo0` | #405 | P3 | created by the coordinator 2026-10-24 from the `9xb1` hand-back; S5, rule-first | `mark_synced_by_ref` retired, or refuses a missing pair by name with a test |
| `beadloom-du14` | #406 | P3 | created by the coordinator 2026-10-24 from the `9xb1` hand-back; S5 | the scenario-binding self-check names same-named scenarios with both feature files |
| `beadloom-hd94` | #407 | P3 | created by the coordinator 2026-10-24 from the `xr2i` hand-back; S5, rule-first (S4 re-rank flagged); depends on `xr2i` | the wave plan's doc-baseline check fails on a `missing` pair as the Gate does, or its line states it judges stale only — the owner's word, held by a scenario |
| `beadloom-i8r7` | #408 | P3 | created by the coordinator 2026-10-24 from the `xr2i` hand-back; S5, rule-first; depends on `xr2i` | `sync-check --since` reads the section requirements, or its summary line states it did not — the owner's word, held by a scenario |
| `beadloom-ndzb` | #409 | P1 | created by the coordinator 2026-10-24 from the `d5i5` review (Major 1); S4, the #390 ruling; after `ky4s`; landed `5f0e9d65` 2026-10-24; reviewed by `d5i5`'s re-run; `7bi4` depends on it | the badge names a 'not checked' document in sync-check's words, read from `find_unchecked_doc_nodes`; held by a scenario over the every-verdict fixture after a reindex |
| `beadloom-3z7d` | #410 | P1 | created by the coordinator 2026-10-24 from the `d5i5` review (Minor 2); S4, the wording rule; after `9xb1`; landed `95552230` 2026-10-24; reviewed by `d5i5`'s re-run; `7bi4` depends on it | the per-ref closing line labels the untracked-check reach as the project's; the MCP summary follows through the same function |
| `beadloom-5odo` | #411 | P3 | created by the coordinator 2026-10-24 from the `d5i5` review (Nitpick 5); S5; after `ndzb` | the published docs are built once per site build; the site's files byte-identical, the index written once |
| `beadloom-vb4b` | #412 | P1 | created by the coordinator 2026-10-24 from the `3z7d` hand-back; S4, the #410 class; after `3z7d`; landed `4c78afcc` 2026-10-24; reviewed by `d5i5`'s re-run; `7bi4` depends on it | `sync-check --ref`/`--staged` name their population in the lead and label the reach as the project's through one function; `--json` names its scope; the whole-project line byte-identical |
| `beadloom-qi3l` | #419 | P1 | created by the coordinator 2026-10-25 from the `vb4b` hand-back; S4, a false verdict (the #395 ruling on the report); after `vb4b`; landed `a39a555b` 2026-10-25; reviewed by `d5i5`'s re-run; `7bi4` depends on it | `sync-check --report` carries one row per verdict in sync-check's order, says 'up to date' only over ok and exempt rows, and names its population in the heading |
| `beadloom-p6d4` | #424 | P1 | created by the coordinator 2026-10-25 from the `qi3l` hand-back; S4W4 tech-writer, docs only; after `qi3l`; landed `28554b5b` 2026-10-25; reviewed by `d5i5`'s re-run; `7bi4` depends on it | the CI guide's exit-code bullets state what each `sync-check` code covers in sync-check's words |
| `beadloom-7sdl` | #426 | P1 | created by the coordinator 2026-10-25 from the `p6d4` hand-back; S4, a false word on the shipped CI surface, measured by the coordinator; after `p6d4`; landed `775441b4` 2026-10-25; reviewed by `d5i5`'s re-run; `7bi4` depends on it | the action's sync-check step records its exit code on every exit, the comment posts the report on every run, the fail step reads the recorded code, and a test runs the step's text under GitHub's bash flags |
| `beadloom-229x` | #428 | P2 | created by the coordinator 2026-10-25 from the `7sdl` hand-back; S5; after `7sdl` | a graph node declares `ci-templates/` with a document; the #426 test binds to it |
| `beadloom-y0yb` | #429 | P2 | created by the coordinator 2026-10-25 from the `7sdl` hand-back; S5, measure the image first; after `7sdl` | the GitLab comment line names a missing tool and the check runs regardless |
| `beadloom-uiwv` | #430 | P2 | created by the coordinator 2026-10-25 from the `7sdl` hand-back; S5, rule-first; after `7sdl`; serialised with `uxpr` on the guide | the two templates state one exit-1 policy — `allow_failure: exit_codes: [2]` or advisory-both, the owner's word |
| `beadloom-rzpw` | #431 | P2 | created by the coordinator 2026-10-25 from the `7sdl` hand-back; S5 | the p07 flake's shared state found and removed; the collateral list untruncated |
| `beadloom-fnoc` | #432 | P2 | created by the coordinator 2026-10-25 from the `rrx9` hand-back; S5, re-measured by the coordinator; after `rrx9` | the room-distribution hint test's assertion reads the hint's words apart from the paths it was given; green under a basetemp that names the tool |
| `beadloom-22i0` | #433 | P2 | created by the coordinator 2026-10-25 from the `tnyn` hand-back; S5, rule-first, re-measured; after `tnyn` | the empty attesting runs of `sync-update` close with the counted line over zero rows, or keep the sentence with the instrument and the SPEC names the exception — the owner's word |
| `beadloom-18hp` | #434 | P2 | created by the coordinator 2026-10-25 from the `tnyn` hand-back; S5, re-measured; after `tnyn` | `sync-update <reference document> --check` closes with a line naming what it read and the instrument |
| `beadloom-iy7i` | #435 | P2 | created by the coordinator 2026-10-25 on the owner's ruling; S5, after the S4 merge | `clean-room <bead> --remove` removes only a directory carrying its own record for the bead; `clean-room prune` removes the rooms of closed beads and counts what it read; the dev hand-off step names the removal |
| `beadloom-uoyf` | #438 | P1 | created by the coordinator 2026-10-25 on the owner's ruling (#409 call 5); S4-ranked, after `ze7s` — the first S5-queue bead after it | the badge prints sync-check's not-checked sentence for a node with no source path, one code path |
| `beadloom-5umo` | #436 | P2 | created by the coordinator 2026-10-25 on the owner's ruling (Q1); S5, measure first | the reindex keeps the code baseline when the code moved; the pair stays stale until attested |
| `beadloom-5x5o` | #437 | P2 | created by the coordinator 2026-10-25 on the owner's ruling (Q2); S5, measure first | `sync-update --check` returns sync-check's exit codes |
| `beadloom-hux5` | #439 | P2 | created by the coordinator 2026-10-25 on the owner's ruling (#412 calls 1–2); S5, before any release bead | `--json` `scope` is an object `{ref, staged}` rendered by one method |
| `beadloom-ea6c` | #440 | P2 → folded | created by the coordinator 2026-10-25 on the owner's ruling (#419 call 6); S5 | every zero-row report ends with an explicit 'No pair read … nothing judged' line; closed 2026-10-25, folded into #450 `tek4` |
| `beadloom-ngt9` | #441 | P2 | created by the coordinator 2026-10-25 on the owner's ruling (0abo's README call); S5 tech-writer, after `uoyf` | README.ru.md names the badge's verdicts, README.md follows, `readme-pair` green |
| `beadloom-i72n` | #442 | P1 | created by the coordinator 2026-10-25 from `d5i5` pass 2 Major 1; S4, re-measured; after `qi3l`, `rrx9`; landed `9b11e922` 2026-10-25; reviewed by `d5i5` pass 3; `7bi4` depends on it | the narrowed report's closing sentence names its population from `CheckPopulation` and is judged over the rows it names; the project's reference drift stated or applied to the whole-project sentence only |
| `beadloom-f4ij` | #445 | P1 | created by the coordinator 2026-10-25 from the `i72n` hand-off F1; S4, measured; after `i72n`; landed `e0ded298` 2026-10-25; reviewed by `d5i5` pass 3; `7bi4` depends on it | a reference row whose document the ref declares withholds the ref's narrowed 'up to date' sentence, in true words, by one rule in one place |
| `beadloom-8rth` | #446 | P2 | created by the coordinator 2026-10-25 from the `i72n` hand-off F2; S5, bisected | the project layer and the pre-commit hook name bd's staging of the export; the hook says when a commit carries the export beside other paths |
| `beadloom-m0eg` | #447 | P1 | created by the coordinator 2026-10-25 from the `f4ij` hand-off F2; S4, measured; after `f4ij`; landed `f89629e9` 2026-10-25; reviewed by `d5i5` pass 3; `7bi4` depends on it | `sync-update <ref>` prints the ref's own reference rows and withholds its sentence while one is not ok, by `references_of` |
| `beadloom-z79o` | #448 | P2 | created by the coordinator 2026-10-25 from the `f4ij` hand-off F1; S5, re-measured | zero duplicate Scenario names across the tree; the count recorded on `du14` |
| `beadloom-3x0f` | #449 | P1 | created by the coordinator 2026-10-25 from the `f4ij` hand-off F3; measured; the owner ruled 2026-10-25 (documents inside `docs_dir`, outside refused by name); S4; reviewed by `d5i5` pass 3; `7bi4` depends on it | a `docs:` entry outside `docs_dir` is refused by name at reindex, doctor and lint; `declared_docs` equals rows plus refusals; doctor's `no doc linked` true; landed `8d46c1de` 2026-10-25 |
| `beadloom-tek4` | #450 | P1 | created by the coordinator 2026-10-25 on the owner's ruling of i72n call 3; S4, re-measured; #440 folded in; after `m0eg`; reviewed by `d5i5` pass 3; `7bi4` depends on it | 'up to date' said of judged rows only, exempt rows named, an explicit line over zero judged rows; one object, one rule with `sync-update`; wave 2 after `dgaq` by `waves` at `8d46c1de`; claimed 2026-10-26 after `dgaq` landed; landed `f82c16e8` 2026-10-26 |
| `beadloom-q2oh` | #451 | P2 | created by the coordinator 2026-10-25 from the `waves` run; S5 | `waves` has a `changelog` medium with the row-per-bead or coordinator-lands rule |
| `beadloom-nu03` | #452 | P2 | created by the coordinator 2026-10-25 from the `m0eg` hand-off F1; S5, measured | the hook's reconciliation reaches the real index under `--only`, or the state is named |
| `beadloom-dgaq` | #453 | P1 | created by the coordinator 2026-10-25; S4, measured twice; after `3x0f`, `tek4`; reviewed by `d5i5` pass 3; `7bi4` depends on it | `waves` compares a plan bead against a running bead with the same derivation and comparison as against a plan bead; `waves tek4 dgaq` at `8d46c1de`: wave 1 (`shared_node: cli` with `tek4`); claimed 2026-10-25; landed `cd553f2a` 2026-10-26 |
| `beadloom-3ypm` | #454 | P2 | created by the coordinator 2026-10-25 from the `m0eg` hand-off F2; S5, read from the code | the MCP `mark_synced` result carries the ref's reference rows from `references_of` |
| `beadloom-11i1` | #443 | P2 | created by the coordinator 2026-10-25 from `d5i5` pass 2 Minor 2; S5, re-measured; after `tnyn` | `sync-update <ref> --check` prints the ref's unchecked rows through `_unchecked_line` |
| `beadloom-81s8` | #444 | P2 | created by the coordinator 2026-10-25 from `d5i5` pass 2 Minor 3 + Nitpick 5; S5; after `qi3l` | one verdict tuple derived from the other with a set-equality test; `why_not_checked` imported at module level |
| `beadloom-uxpr` | #427 | P2 | created by the coordinator 2026-10-25 from the `p6d4` hand-back; S5 tech-writer, docs only; after `7sdl` | the CI guide's `fail-on-stale` row, `allow_failure` sentence and step table name every blocking verdict, read against the action and the Gate leg |
| `beadloom-rrx9` | #425 | P1 | created by the coordinator 2026-10-25 from the `qi3l` hand-back; S4, a false verdict read from the code — measured first and confirmed; after `qi3l`; landed `73564924` 2026-10-25; reviewed by `d5i5`'s re-run; `7bi4` depends on it | the report counts and lists the reference-document rows and says 'up to date' only when they are clean too |
| `beadloom-i12i` | #423 | P2 | created by the coordinator 2026-10-25 from the `qi3l` hand-back; S5, rule-first (S4 re-rank flagged), beside `hd94`/`i8r7`; after `qi3l` | the since mode reports a missing pair's own verdict, or names the verdicts it does not read — the owner's word |
| `beadloom-tnyn` | #420 | P1 | created by the coordinator 2026-10-25 from the `vb4b` hand-back; S4, the #412 class; after `vb4b`; reviewed by `d5i5`'s re-run; landed `cd214c6d` 2026-10-25; `7bi4` depends on it | a narrowed run that matches no pair prints its lead from the same `CheckPopulation`, whether or not the project declares reference documents |
| `beadloom-zmty` | #421 | P2 | created by the coordinator 2026-10-25 from the `vb4b` hand-back; S5, rule-first (S4 re-rank flagged); after `vb4b` | a narrowed run narrows its reference and unchecked rows, or labels them as the project's — the owner's word; `--ref` and `--staged` agree |
| `beadloom-te4y` | #422 | P3 | created by the coordinator 2026-10-25 from the `vb4b` hand-back; S5 tech-writer, docs only; after `vb4b` | the doc-sync README's flag table gains the `--staged` row, read against the hook template |
| `beadloom-ect0` | #413 | P1 | created by the coordinator 2026-10-24 from the `ndzb` hand-back; S4, a false number; after `ndzb`; landed `c4695920` 2026-10-24; reviewed by `d5i5`'s re-run; `7bi4` depends on it | the badge's coverage figure counts the indexed files of the node, names its population, and is omitted with the reason when the index holds none |
| `beadloom-mtmh` | #416 | P1 | created by the coordinator 2026-10-24 from the `ndzb` hand-back; S4W3 tech-writer, CHANGELOG.md only; after `ndzb`; landed `42cfdbcb` 2026-10-24; reviewed by `d5i5`'s re-run; `7bi4` depends on it | the #390 CHANGELOG entry states the badge order as shipped and names the #409 entry |
| `beadloom-03ba` | #414 | P3 | created by the coordinator 2026-10-24 from the `ndzb` hand-back; S5; after `ze7s` and `ndzb` | the not-checked family is a module of its own in doc-sync; no output change |
| `beadloom-s39m` | #415 | P3 | created by the coordinator 2026-10-24 from the `ndzb` hand-back; S5 | the installed-extras scenario is independent of the host's extras, or skips by name |
| `beadloom-enyd` | #417 | P2 | created by the coordinator 2026-10-24 from the `ect0` hand-back; S5, rule-first (S4 re-rank flagged); after `ect0` | a node's declared source file is paired with its document, or the silence is named by lint/doctor — the owner's word; the three SPECs read stale after an edit to their file |
| `beadloom-2o6m` | #418 | P3 | created by the coordinator 2026-10-24 from the `mtmh` hand-back; S5 | the Gate's room line states how it derived the extras it names, or names only those it can tell apart |
| `beadloom-zm5a` | S5 split | P2 | created by the coordinator 2026-10-21 from the S4R verdict (Minor 8), deferred by the owner's word | `doc_sync/engine.py` split by responsibility after an explore run; byte-identical verdicts before and after; beside the S2 splits `ba9w.21` and `ba9w.25` |
| `beadloom-qvmp` | #346 | P2 | created by S3z | symbols_changed names the symbols that moved and the clearing action in the plain output, and an unchanged file reads sibling, not stale |
| `beadloom-kela` | #342 | P2 | created by S3z | one owner per file: the annotation decides pairs and edges alike, and doctor names a file two nodes claim |
| `beadloom-5xrz` | #339 | P1 | created by S3z | test-mirror resolution lets a deeper root win on a directory that holds code: the module file must exist, or two resolutions are reported and none is bound |
| `beadloom-rq15` | #338 | P2 | created by S3z | an import from a spec file beside the code becomes an unmarked depends_on edge: edges carry whether their source is a test, and layer rules include or exclude them explicitly |
| `beadloom-r9t5` | #362 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | Four populations are called 'stale docs': decide what each surface should count |
| `beadloom-ba9w.29` | #160 | P2 | created by S4 step 0 (the #160 ruling) | the five documents describing AsyncAPI ingestion say it is an unwired building block; `beadloom-g79p`, the wiring, stays deferred and outside the epic |
| `beadloom-gy2n` | #455 | P2 | created by the coordinator 2026-10-25 from the `3x0f` hand-off F1 and its unmeasured item, measured at `8d46c1de`; S5 (S4 re-rank flagged for the owner): `sync-check`'s `declared_docs` exceeds its rows and names none of the entries it holds no row for; `summary.refused_docs` and a named line per entry, one rule with #449's table |
| `beadloom-flt2` | #456 | P3 | created by the coordinator 2026-10-25 from the `3x0f` hand-off F2 (read from the code); S5: the debt report and the TUI rule panel call `evaluate_all` directly, so lint's built-in `docs-inside-docs-dir` finding reaches neither; measure first |
| `beadloom-x5jx` | #457 | P3 | created by the coordinator 2026-10-25 from the `3x0f` hand-off F3, measured; S5, rule first: the Gate's ownership line attributes to a bead a finding that holds on the commits' base too; a finding on the base named `pre-existing on the base` apart from the bead's own — closed 2026-10-26, folded into `beadloom-5hp4` (#400, the same class) |
| `beadloom-btyv` | #458 | P1 | created by the coordinator 2026-10-26 from the `dgaq` hand-off F2, re-measured on the live tracker; S4 (a false sentence in the plan); after `tek4` (shared `cli`); reviewed by `d5i5` pass 3; `7bi4` depends on it; wave 2 after `b4ql` (`waves btyv b4ql` at `f82c16e8`, shared `cli`); claimed 2026-10-26 after `waves beadloom-btyv` at `26a87656` (one wave, alone); landed `7de551c8` and `237caccb` 2026-10-26 — the cause was the typed short ids kept unresolved and every census bead a candidate (#275's class, `jd2g` closed as fixed), not `parent_id` | `waves` reaches the candidate work items by the parent-child edges `--parent` reads; a bead with no closure of its own is never a work item; the running work compared on every plan of an epic |
| `beadloom-otgz` | #459 | P3 | created by the coordinator 2026-10-26 from the `dgaq` hand-off F3; S5, docs | the core and the coordinator skill name the merge-slot bead and the open work item as the two `bd ready` rows that are never work |
| `beadloom-5l72` | #460 | P3 | created by the coordinator 2026-10-26 from the `dgaq` hand-off F1, measured; S5, rule first on the second half | the surface-drift row and the JSON name the surface that moved beside the watched set, in `sync-check` and `sync-update` |
| `beadloom-b4ql` | #461 | P1 | created by the coordinator 2026-10-26 from the `tek4` hand-off F1, reproduced; S4 (a false word in the report); wave 1 before `btyv` (shared `cli`); reviewed by `d5i5` pass 3; `7bi4` depends on it; claimed 2026-10-26; landed `26a87656` 2026-10-26 | the report's note under the status table counts the rows the check read and names the exempt rows apart, one vocabulary with the closing sentence |
| `beadloom-ukt3` | #462 | P3 | created by the coordinator 2026-10-26 from the `tek4` hand-off F2; S5 | `clean-room --carry` resolves an absolute path under the project root and refuses one outside it by name; the help names the form |
| `beadloom-k4tw` | #463 | P3 | created by the coordinator 2026-10-26 from the `btyv` hand-off F4; S5, tests only; after `btyv` | the `waves` CLI tests model the tracker shape bd writes (the `parent` field plus the child's `parent-child` edge) through one shared fixture |
| `beadloom-nyrq` | #464 | P3 | created by the coordinator 2026-10-26 from the `btyv` hand-off F5; S5; rule first on the leg (doctor, lint or docs audit) | a check names each code span wrapped across two lines in `docs/**/*.md` with its population; the existing spans joined |
| `beadloom-x1dl` | #465 | P1 | created by the coordinator 2026-10-26 from `d5i5` pass 3 Major 1, reproduced; S4 (a false word); rule first, the owner's word awaited; after `b4ql`; reviewed by `d5i5` pass 4; `7bi4` depends on it; wave 3 at `d22c1517` after `28xs` and `8xcv`; wave 3 at `7ebcfa5f` after `8xcv` and `k2zt` | the report note and the sentences count 'judged' by the owner's rule from one `ClosingSentence`, the unverified rows named apart; the SPEC states the rule once; the owner ruled (a) on 2026-10-26; after `anic` by `waves` |
| `beadloom-voo5` | #466 | P1 | created by the coordinator 2026-10-26 from `d5i5` pass 3 Minor 2, the lines read; S4 (a false number); tech-writer, docs and CHANGELOG only; reviewed by `d5i5` pass 4; `7bi4` depends on it; claimed 2026-10-26; landed `1e3ca6df`; closed 2026-10-26 after the suites ran green in a fresh gate worktree (the first run died on a full disk) | every quoted doctor closing line reads as measured at HEAD |
| `beadloom-anic` | #470 | P1 | created by the coordinator 2026-10-26 from `voo5`'s hand-off; S4 (false numbers in the doctor SPEC's prose); tech-writer, docs only; after `voo5`; reviewed by `d5i5` pass 4; `7bi4` depends on it; claimed 2026-10-26 | every count in the doctor SPEC's prose matches its list or names the commit measured; landed `9df6f33e`, closed 2026-10-26 |
| `beadloom-gw8l` | #472 | P1 | created by the coordinator 2026-10-26 from `anic`'s hand-off F1; S4 (false words in the doctor SPEC's sub-check paragraphs); tech-writer, docs only; before `x1dl` by `waves`; reviewed by `d5i5` pass 4; `7bi4` depends on it; claimed 2026-10-26 | every sentence under the agent-instructions check describes the code at the commit measured; landed `cb408541`, closed 2026-10-26 |
| `beadloom-geso` | #473 | P1 | created by the coordinator 2026-10-26 from `gw8l`'s F1; S4 (a false verdict: substring match reads OK); dev, red first; wave 1 before `x1dl` by `waves`; reviewed by `d5i5` pass 4; `7bi4` and `28xs` depend on it; claimed 2026-10-26; landed `d22c1517` 2026-10-26, closed | a claim matches by the declared fact as a whole word; the rows name what they compared |
| `beadloom-28xs` | #474 | P1 | created by the coordinator 2026-10-26 from `gw8l`'s F2 and F3; S4 (false words); tech-writer, docs only; after `geso` and `x1dl` by `waves`; reviewed by `d5i5` pass 4; `7bi4` depends on it; re-derived at `d22c1517`: wave 1 before `8xcv` and `x1dl`; claimed 2026-10-26; landed `7ebcfa5f` 2026-10-26, closed | both sentences state the severity the code returns, dated |
| `beadloom-w251` | #471 | P2 | created by the coordinator 2026-10-26 after the `voo5` gate run died on ENOSPC; S5, after the S4 merge; owner's word 2026-10-26: right after `ze7s` in the S5 queue (dep), scope extended to `clean-room --remove` and `beadloom reclaim <bead>` (rooms, gate worktrees, basetemps a bead's runs recorded), basetemps under the bead's scratch directory | a full run costs megabytes, reclaiming is a command, the skill names a pre-flight, COMPLETED posted before the gate suites |
| `beadloom-8xcv` | #475 | P1 | created by the coordinator 2026-10-26 from `geso`'s F1; S4 (a false verdict and a false word: a quoted string in a TOML comment is a dependency for both readers); dev, red first; closes `beadloom-xx30`; wave 2 after `28xs` by `waves`; reviewed by `d5i5` pass 4; `7bi4` and `cjwe` depend on it; wave 1 at `7ebcfa5f`; claimed 2026-10-26; landed `26929dd4`, closed with `xx30` | one reader over comment-free tables, used by both functions; 17 manifests judged in a population table, 11 fixed |
| `beadloom-cjwe` | #476 | P1 | created by the coordinator 2026-10-26 from `geso`'s F2; S5 at filing (the renderer's substring rule; no false line measured); re-ranked S4 on 2026-10-27 when `fn16`'s F1 measured one (a false word in CLAUDE.md); dev, red first; after `8xcv`; wave 1 by `waves` at `cb78e04f`; reviewed by `d5i5` pass 4; `7bi4` depends on it; claimed 2026-10-27; landed `227eab43` | the renderer reads declared names through the one reader doctor uses |
| `beadloom-k2zt` | #477 | P1 | created by the coordinator 2026-10-26 from `28xs`'s F1–F3; S4 (false words: three Invariants/Constraints sentences of the doctor SPEC); tech-writer, docs only; wave 2 after `8xcv` by `waves`, wave 2 after `atvb` at `26929dd4`; wave 1 at `2d718aa6`; reviewed by `d5i5` pass 4; `7bi4` depends on it; claimed 2026-10-27; landed `77b97d1d` | each sentence states what the code does, dated and measured; the two sections judged in a population table |
| `beadloom-atvb` | #478 | P1 | created by the coordinator 2026-10-26 from `8xcv`'s F2; S4 (a false word: a manifest that does not parse reads as one that declares no dependency); dev, red first; wave 1 by `waves` at `26929dd4`; reviewed by `d5i5` pass 4; `7bi4` depends on it; claimed 2026-10-26; landed `6edafb7f` | a parse failure told apart from an empty declaration; doctor's INFO not-verified row names the file and the reason; 32 manifests judged in a population table |
| `beadloom-k33s` | #479 | P1 | created by the coordinator 2026-10-27 from `atvb`'s F1; S4 (a false word: the version check's `declares none` over a manifest that does not parse); dev, red first; wave 3 by `waves` at `6edafb7f`; reviewed by `d5i5` pass 4; `7bi4` depends on it | the version reader names an unread manifest as the dependency reader does; the three version manifests judged for parse failures |
| `beadloom-jdin` | #480 | P1 | created by the coordinator 2026-10-27 from `atvb`'s F3; S4 (a false word and a false verdict: an indented TOML table header is not found); dev, red first; wave 1 by `waves` at `6edafb7f`; reviewed by `d5i5` pass 4; `7bi4` depends on it; claimed 2026-10-27; landed `1dbb6666` | one header rule for the dependency and version readers, after spaces and tabs, outside strings and arrays; every line-anchored reader judged in a population table |
| `beadloom-t6bi` | #481 | P3 | created by the coordinator 2026-10-27 from `atvb`'s F2; S5 pending the owner's rank (a false verdict only over a file Gradle or Maven refuses); dev; the S5 queue after the S4 merge | an unclosed block comment runs to the end of the file, or the manifest is named unread |
| `beadloom-v3os` | #482 | P1 | created by the coordinator 2026-10-27 from `jdin`'s F1; S4 (a false word: the project name from the first `name =` of any table); dev, red first; wave 4 by `waves` at `1dbb6666`; reviewed by `d5i5` pass 4; `7bi4` depends on it | the name from the project table only, through #480's header reader; every manifest the name reader reads judged |
| `beadloom-tiqr` | #483 | P3 | created by the coordinator 2026-10-27 from `jdin`'s F2; S5 (a crash: `UnicodeDecodeError` in the name reader); dev; the S5 queue after the S4 merge | the name reader goes through #478's walk and never raises |
| `beadloom-fn16` | #484 | P1 | created by the coordinator 2026-10-27 from `jdin`'s F3; S4 (a false word and a false verdict: go.mod `exclude`/`replace` blocks read as requirements); dev, red first; wave 1 by `waves` at `1dbb6666`; reviewed by `d5i5` pass 4; `7bi4` depends on it; claimed 2026-10-27; landed `cb78e04f` | only `require` declares; the go.mod directive population judged |
| `beadloom-ujhc` | #485 | P3 | created by the coordinator 2026-10-27 from `jdin`'s F4; S5 (mypy 3.14: `importlib.abc.Traversable` gone; 3.14 not a room); dev; the S5 queue after the S4 merge | `importlib.resources.abc` in both site modules; 3.14 as a room put to the owner |
| `beadloom-o9te` | #486 | P3 | created by the coordinator 2026-10-27 from `jdin`'s F5; S5 (the room's default location unstated; TMPDIR with `--project`); the S5 queue after the S4 merge | the rule for the room's parent directory stated and measured; the command names the absolute path it built |
| `beadloom-y06r` | #487 | P1 | created by the coordinator 2026-10-27 from `cjwe`'s F1; S4 (a false word: "found no pyproject.toml" over a pyproject that was read); dev, red first; after `cjwe`; reviewed by `d5i5` pass 4; `7bi4` depends on it; wave 6 by `waves` at `227eab43` | three true fallback sentences: read with no fact, unread, absent |
| `beadloom-b0jl` | #488 | P1 | created by the coordinator 2026-10-27 from `cjwe`'s F2; S4 (a false word: `mypy --strict` over `strict = false`, `ruff (lint + format)` over a project that only lints; the class of #183); dev, red first; after `cjwe`; reviewed by `d5i5` pass 4; `7bi4` depends on it; wave 1 by `waves` at `227eab43`; claimed 2026-10-27; landed `4ddb5944` | every qualifier read from the project or dropped; the section swept for facts about Beadloom |
| `beadloom-byad` | #489 | P1 | created by the coordinator 2026-10-27 from `b0jl`'s F1; S4 (a false word: the `doc-language` region names `language: en` as set in a `flow.yml` that carries no `language:` key); dev, red first; after `b0jl`; reviewed by `d5i5` pass 4; `7bi4` depends on it; wave 1 by `waves` at `4ddb5944`; claimed 2026-10-27; paused and resumed; landed `2d718aa6` | the region states the source of the language it renders; the other auto-regions swept for a rendered default named as a setting |
| `beadloom-w2dq` | #490 | P2 | created by the coordinator 2026-10-27 from `b0jl`'s F2; S5 rule first (owner question 16: the Python STACK overlay's fixed rows as facts read from the project, or as prescriptions said in words); re-ranked S4 if the owner reads them as facts; dev; the S5 queue after the S4 merge | the overlay rows read from the project or worded as the flow's prescription; the other stack overlays swept |
| `beadloom-dx3h` | #491 | P1 | created by the coordinator 2026-10-27 from `byad`'s F1; S4 (a false word: the project layer's README-pair paragraph says the flow documents are English set by `language: en` in a `flow.yml` that carries no `language:` key — hand-written prose outside every auto-region); rule first (owner question 17: reword the sentence, or write the key into this repository's `flow.yml`); dev; reviewed by `d5i5` pass 4; `7bi4` depends on it; wave 1 by priority in `waves` at `2d718aa6`, unclaimed while blocked | the sentence true; the composed adapters regenerated and quoted before and after; `git grep` for the shape clean outside the tracker export and CHANGELOG |
| `beadloom-n4fe` | #492 | P2 | created by the coordinator 2026-10-27 from `k2zt`'s F1; S5 (`beadloom doctor` rewrites a rollback-journal index through `open_db` while reporting it clean; the class of #147); dev; the S5 queue after the S4 merge | doctor reads the index through the read-only opener and the file is byte-identical, measured by sha256 under both journal modes; the other read-only verbs swept |
| `beadloom-pult` | #493 | P2 | created by the coordinator 2026-10-27 from `k2zt`'s F2; S5 (raw tracebacks out of `open_db` over a locked, empty or old-schema index; no row, no closing line); dev; the S5 queue after the S4 merge | one verdict line naming the index and the reason, with the suffix, rc 1, no traceback; red first with the three fixtures |
| `beadloom-4hwm` | #494 | P2 | created by the coordinator 2026-10-27 from `k2zt`'s F3; S5 (the missing-index refusal carries no `measured by` suffix; the class of #374); dev; the S5 queue after the S4 merge | the refusal names the instrument; the other index-reading commands' early refusals swept as a table |
| `beadloom-jleh` | #467 | P3 | created by the coordinator 2026-10-26 from `d5i5` pass 3 Nitpick 7; S5; after `7sdl` | the action's PR comment carries the report alone; stderr to the job log |
| `beadloom-v57i` | #468 | P3 | created by the coordinator 2026-10-26 from `waves beadloom-voo5`; S5 pending the owner's rank; after `btyv` | a plan bead the running bead depends on takes wave 1; the row names the anomaly |
| `beadloom-doqm` | #469 | P3 | created by the coordinator 2026-10-26 from its own mistake; S5 | the skill names the empty-id hazard, `run_bd` refuses an empty id, the measurement reported upstream |

| `beadloom-7hlj` | — | P0 | S4T | test: each S4 entry's own Command before (the S3 version, `main` at `68e8aa8d`) and after; every finding-set move red first; `sync-check` on this repository reports the same population in words; the full tree once |
| `beadloom-law7` | — | P0 | S4R | review: S4, bead id only; re-run after the fix beads |
| `beadloom-n2io` | — | P0 | S4W | tech-writer: the doc-sync, sync-check and code-indexer SPECs, the freshness and test-mirror guides, CHANGELOG, `public-api.md` |
| `beadloom-7bi4` | — | P0 | S4P | coordinator: the S4 PR, merge on green |

Waves decided by `beadloom waves` on 2026-10-20 over the ten dev beads (37 serialisations, `sync-check`, the indexer and the test mapping shared): 1 — `5xrz`, `ba9w.29`, `qvmp` (gate owner `qvmp`); 2 — `fvi6`; 3 — `js85`; 4 — `kela`; 5 — `r9t5`; 6 — `rq15`, `zl7e` (gate owner `zl7e`); 7 — `su66`; 8 — `ba9w.30` (#366, added 2026-10-20 by the owner's ruling, after `su66` by dependency) and `ba9w.31` (#338 clause 3, added 2026-10-21, after `rq15` by dependency; `beadloom waves` decides whether the two share wave 8); `zuby` (#316, pulled from S7 on 2026-10-21) runs beside wave 6 by its own plan and lands as its own gate owner (landed `33a7a183`). Three beads from its hand-back (2026-10-21), placed by `beadloom waves` over `rq15`, `su66`, `awx4`, `ovc9`, `jbbi`: `jbbi` (#369) beside `rq15` as its own gate owner; `ovc9` (#368) after `rq15` (`wave-plan` → `rule-engine`); `awx4` (#367) after the owner's ruling, serialised against `jbbi` (`scope-check` → `axes-section`); `tvap` (#370, from the `zl7e` hand-off) after `rq15` and the owner's ruling. `e8ds` (#372, from the `ba9w.31` and `su66` hand-backs) after `ba9w.30` (`cli-commands` shared); `gri6` (#373, from the `ba9w.30` hand-back) after `e8ds` (`sync-check` shared). `ub74` (#374, from the `e8ds` hand-back, P1) placed by `beadloom waves` after wave 12 (`awx4` + `gri6`). `m9b6` (#375, from the S4T hand-back, P1) lands after S4T under its own review `pbi2`, which S4W waits for. The S4R verdict of 2026-10-21 (ISSUES) opened `5lnh`, `evgb`, `swov`; `law7` re-runs after them (the review → fix → re-review loop of the coordinator protocol). Then S4T → S4R → S4W → S4P.

## S5 — the original debt A–D (Approved 2026-10-20)

PRD goal 5: 0 unplaced test files (A), 0 features without a scenario or a ruled population
change (B), every document without a `ref_id` linked, retired or declared out (C), every
complexity smell answered by a split, a seam or a ruling (D). A, B and C are measured by their
own counts and get their beads when this section is approved; the rows below are the beads that
already exist for D and A, and the one entry the re-measurement placed here.

| Tracker | BDL-UX | Priority | Bead | What |
|---|---|---|---|---|
| `beadloom-slxk` | #96 | P2 | created by S3z | the tests assert through public surfaces: the 410 private imports and 202 private-attribute accesses are replaced or ruled, and the 6,053-line TUI test is reassessed |
| `beadloom-ba9w.21` | none | P2 | S3 leftover (under `beadloom-ba9w`, retitled [S5] 2026-10-20) | application/rooms.py at about 1520 lines after S2a (D6): split into a package by responsibility (pipeline sources, distributions, the census, the not-derived verdict); the room count and labels unchanged on this repository |
| `beadloom-ba9w.25` | none | P2 | S3 leftover (under `beadloom-ba9w`, retitled [S5] 2026-10-20) | onboarding/config_sync.py at about 1517 lines after S2c and S2h (D7, D13): split into a package by responsibility (the CLAUDE.md comparison, the Cursor rule comparison, the role files, the verdict); the config-check verdict unchanged on this repository and the monorepo fixture |
| `beadloom-ba9w.5` | none | P2 | S3 leftover (under `beadloom-ba9w`) | [Debt] bootstrap_project reads every layout inline: pull the layout-reading phase out (381 lines on main, 446 on BDL-080) |
| `beadloom-k6ou` | none | P2 | S3 leftover (no parent) | Split the remaining mixed test files by node |

## S6 — the tooling baseline E–I (Approved 2026-10-20)

PRD goal 6: bd upgraded and its claims re-measured (E), Claude Code and Cursor capabilities
checked against their current documentation (F), dependencies by major verified on the full
tree (G), the composed core split with an output-size contract per role (H, #156), and `ctx`
with one applicability derivation, a token budget and a defined subgraph contract (I, #317,
#319, #320). E, F and G get their beads when this section is approved; the rows below are the
entries the re-measurement placed here.

| Tracker | BDL-UX | Priority | Bead | What |
|---|---|---|---|---|
| `beadloom-vom5` | #154 | P1 | created by S3z | config-check flags and setup-agentic-flow refuses a role file that grants bypass-style permissions (#154 F) |
| `beadloom-pprp` | #145 | P2 | created by S3z | ctx --json code_symbols is the subgraph's, not the focus node's: name the field for what it holds and add the focus node's own symbols |
| `beadloom-ay6b` | #95 | P2 | created by S3z | a ctx cache miss scans every code_symbols row and parses its JSON: filter by the subgraph's ref_ids in SQL |
| `beadloom-ba9w.15` | #320 | P3 | reused (under `beadloom-ba9w`) | bfs_subgraph records an edge before the max_nodes check, so a bundle's edges can name a node absent from its nodes - the subgraph contract (induced, or boundary edges marked) is undefined |
| `beadloom-ba9w.14` | #319 | P2 | reused (under `beadloom-ba9w`) | ctx has no token budget and its chunk order is neither focus-first nor deterministic: max_chunks caps the count, estimate_tokens is never called in the builder, ties under LIMIT cut arbitrarily |
| `beadloom-ba9w.12` | #317 | P1 | reused (under `beadloom-ba9w`) | ctx shows 2 of the 17 rule types and the Markdown output none; its matcher reads ref_id and kind while the linter's reads exclude, tag and tag_prefix - one applicability derivation for lint and ctx, and ctx names the rules it could not localise |
| `beadloom-ba9w.3` | #309 | P2 | reused (under `beadloom-ba9w`) | the reference-parser self-check passes a path to gherkin's TokenScanner where gherkin >= 30 takes text |
| `beadloom-ba9w.8` | #156 | P1 | reused (under `beadloom-ba9w`) | Context rot (BDL-UX #156): the composed CLAUDE.md and the role files are split by function - a short imperative core that survives a long session, narrative rationale in referenced companions; every role carries an output-size contract; measured before/after on the composed files' length |

## S7 — the remaining entries and the recurrence (Approved 2026-10-20)

PRD goals 7 and 8: every open bead outside the deferred federation set closed or ruled, and the
count kept at zero by construction (`measured_on` read by the issue-log leg with an age rule,
the open count by severity in its summary, a tooling-baseline duty in the release role). The
recurrence beads are designed when this section is approved; the rows below are every live
entry the re-measurement placed here.

| Tracker | BDL-UX | Priority | Bead | What |
|---|---|---|---|---|
| `beadloom-xvjf` | #365 | P2 | created by S3z | a contract's unknown key (body_from) is indexed and exported without a word, so a producer that points at an AsyncAPI document federates CONFIRMED over a body nobody read |
| `beadloom-ix7o` | #364 | P3 | created by S3z | init --mode import names the domains it imports after the document file (readme, readme-domain) instead of the directory the document describes |
| `beadloom-dw74` | #363 | P2 | created by S3z | init --bootstrap exits 0 while it prints that ci will fail its lint step on the graph it leaves |
| `beadloom-q2kh` | #360 | P2 | created by S3z | after the Gate's reindex step crashes, sync-check reads PASS over 0 pairs: a step whose input a crashed step did not produce reports a verdict over nothing |
| `beadloom-q5sg` | #359 | P2 | created by S3z | clean-room --at inside a foreign git work tree builds the room without a warning, and its 'carries no .git' line is false of what git sees there |
| `beadloom-of49` | #358 | P2 | created by S3z | ci's ownership block lists the merge-slot bead among the claimed beads while a neighbour holds the landing lock: a slot is not work |
| `beadloom-cn29` | #351 | P2 | created by S3z | init --yes on a monorepo writes nodes for the frontend only: a pyproject.toml below the root is not read as a project, and the summary does not name the project that got no node |
| `beadloom-ogku` | #350 | P3 | created by S3z | ctx --json names jest for a vitest spec file: the framework comes from the file pattern and not from its imports or the project's dependencies |
| `beadloom-2ryw` | #345 | P3 | created by S3z | the required-section match accepts a heading that ends in punctuation, and section-not-in-use names the heading and the files it read |
| `beadloom-rehc` | #344 | P2 | created by S3z | review-brief for a bead that declares no scope falls back to the work item's axes and documents and names the fallback in its header |
| `beadloom-nbsf` | #343 | P3 | created by S3z | snapshot compare accepts the label snapshot list prints, as well as the number |
| `beadloom-rhfo` | #341 | P3 | created by S3z | forbid_import.from accepts the matcher forms test_import_boundary.of accepts, a tag among them |
| `beadloom-5v10` | #340 | P2 | created by S3z | the node matcher's kind accepts a list (any-of), or the loader refuses a list by saying lists are not accepted |
| `beadloom-wk6l` | #337 | P2 | created by S3z | a @node: tag in a .feature file outside the scenario rules' glob is read by nobody: ctx lists the node's scenarios, or doctor names the file no glob reaches |
| `beadloom-xe1f` | #336 | P3 | created by S3z | scope-check names the heading it read and the tables it ignored, and the templates say how a node the work item creates is declared in scope |
| `beadloom-o71o` | #325 | P1 | created by S3z | diff --since, install-hooks and review-brief refuse a project root below the git root by name, as init, doctor and sync-check --since do |
| `beadloom-1vy3` | #324 | P3 | created by S3z | the init wizard cancelled at the graph review re-indexes and does not print the line naming the code no installed parser read |
| `beadloom-ben1` | #323 | P2 | created by S3z | a grouped slice's @x API has a form both Beadloom and Steiger accept, or the difference is a row of the rule-engine SPEC table and a sentence of the FSD overlays |
| `beadloom-ohu6` | #302 | P2 | created by S3z | review-brief takes a head ref and waves takes a work-item key, and each prints the subject it used and where it came from |
| `beadloom-y3qu` | #301, #205 | P2 | created by S3z | docs audit reads a number beside a dated or attributed measurement, or a count of another sense, as a fact of this project: a bump to 10.0.0 flags 66 mentions, most of them past-tense 9.0.0 sentences, and 'supports 11 languages' or '12 authoring keys' bind to the wrong fact |
| `beadloom-f016` | #287 | P2 | created by S3z | an unreadable .beadloom/config.yml is one finding against the file (line, column, the repair), not a checker ERROR in up to four steps naming <unicode string> |
| `beadloom-wrkj` | #280 | P2 | created by S3z | the room census reports the filesystem codec beside the text codec (Darwin under LC_ALL=C: locale ascii, fs utf-8) |
| `beadloom-4wps` | #279, #166, #134 | P2 | created by S3z | sync-update --all re-records reference documents only under its own flag, names each one, and counts only the drifted |
| `beadloom-nxiy` | #278 | P2 | created by S3z | setup-agentic-flow on a cursor-only flow writes .claude/CLAUDE.md, the four commands, the guard hook and settings.json: gate them on tools:, or state the reason in the output and the SPEC |
| `beadloom-94ow` | #277 | P3 | created by S3z | the orphaned-adapter check takes its tool population from TOOL_AGENT_DIRS: derive the tool from the manifest row's directory, or state the constant as the population |
| `beadloom-jd2g` | #275 | P2 | created by S3z; closed 2026-10-26 — fixed by `beadloom-btyv` at `7de551c8` under #458, the same class | a candidate work item has children: a one-bead plan is held against its epic, not against the bead that blocks on it |
| `beadloom-3bzw` | #273 | P2 | created by S3z | clean-room states the population its freshness check cannot enter (0 of N pairs), not only the cause |
| `beadloom-v0z5` | #272 | P2 | created by S3z | the focus-document medium reads the bead table through active-sync's locator and reports a document with no bead table as a population it could not enter |
| `beadloom-jkiy` | #271 | P1 | created by S3z | a ledger claim is the number at the start of the file name, and a ledger file that states no number is reported, never dropped |
| `beadloom-5e8r` | #268, #269 | P2 | created by S3z | one markdown table-row reader: active_table spends doc_sync.tables, whose separator accepts one hyphen |
| `beadloom-262q` | #263 | P2 | created by S3z | the codec sweep recognises decoding calls by name: tests/support/decoding_calls.py states how many calls it did not classify, and both instruments report that count (three os.fdopen sites today) |
| `beadloom-76fp` | #260 | P2 | created by S3z | ACTIVE.md has one writer: role agents record progress on their bead and the coordinator writes the document |
| `beadloom-velh` | #257, #232 | P1 | created by S3z | waves names the documents two beads share through a common ancestor node, as a medium line, without widening refs |
| `beadloom-58yp` | #246 | P2 | created by S3z | a declared mutation target no run has measured: record the last measured run per target and let the Gate report one absent or older than a stated age |
| `beadloom-f3gl` | #242 | P3 | created by S3z | the role protocol carries a duty: a tree fact is derived when it is stated, never read from the launch context |
| `beadloom-weh1` | #210 | P2 | created by S3z | an active-sync run that resolved none of N rows reaches the pre-commit hook instead of exiting 0 unseen |
| `beadloom-ajyq` | #209 | P1 | created by S3z | docs audit names each scanned document from which no count claim was extracted, so a non-English page is not read as verified |
| `beadloom-aiha` | #208 | P3 | created by S3z | the two stale docstrings in graph/rules corrected (evaluators.py, the package __init__); the unchecked class, prose that names no dead symbol, is the owner's ruling |
| `beadloom-ik18` | #206 | P2 | created by S3z | docs audit reads feature SPECs, or the exclusion is ruled with its reason |
| `beadloom-oqo4` | #203 | P3 | created by S3z | a test observes doc_area's shallower tie-break and its hyphen/underscore fold |
| `beadloom-sgxz` | #202 | P2 | created by S3z | doctor's top-level command count and docs audit's recursive cli_command_count carry different names |
| `beadloom-ksub` | #201 | P2 | created by S3z | lint's porcelain record carries the finding's message, so a stand-down and a per-claim finding are not byte-identical |
| `beadloom-jogg` | #200 | P3 | created by S3z | docs audit reports a docs_audit.ignore triple that suppresses nothing |
| `beadloom-i3d5` | #199 | P3 | created by S3z | the Gate's lint line counts the rules that cannot fire apart from the warnings found |
| `beadloom-cdgn` | #197 | P2 | created by S3z | scenario_coverage, module_coverage and unregistered_feature_candidate report a total stand-down at the rule's declared severity |
| `beadloom-6nk6` | #190 | P3 | created by S3z | a version behind a preposition or in a past-tense sentence can be quoted without reading as this project's version |
| `beadloom-leio` | #184 | P2 | created by S3z | config-check on a project with no index answers with a raw sqlite traceback, or creates an empty index and reports in sync: an absent index is an answer with its own exit code |
| `beadloom-i7m2` | #179 | P2 | created by S3z | rule_type_count is renamed rule_count, and the type count is a fact of its own |
| `beadloom-e5g0` | #176 | P3 | created by S3z | an incremental reindex prints Imports: 0 and Rules: 0: backfill both from the index as Symbols: is, or omit them on that path |
| `beadloom-7qo4` | #167, #140 | P3 | created by S3z | sync-check and the Gate group stale pairs per document with a count and a total, the pairs behind --verbose |
| `beadloom-wvf3` | #154, #155 | P1 | created by S3z | a wave report states what it did not do and why, as a required field (#154 H, #155 B) |
| `beadloom-qxp2` | #149 | P3 | created by S3z | graph --format c4 --level component --scope <leaf> names the node as having no internals and exits non-zero, instead of printing an empty diagram |
| `beadloom-i8k1` | #148 | P2 | created by S3z | lint keeps one output shape by default whether or not stdout is a terminal, or prints its summary line in both |
| `beadloom-tlzl` | #147 | P1 | created by S3z | lint --no-reindex says when the index is older than the tree, and leaves no -wal or -shm beside a WAL index; ci --no-reindex no longer prints lint PASS over a live forbid_import error |
| `beadloom-uh5u` | #138 | P2 | created by S3z | docs generate writes a DOC.md for a component, and the granularity and the monolith document are reported |
| `beadloom-ba9w.23` | #357 | P1 | reused (under `beadloom-ba9w`) | the hooks install-hooks writes never run on a repository bd initialised: bd init sets core.hooksPath=.beads/hooks while install-hooks writes .git/hooks, so the pre-commit checks and the pre-push Gate are silent there; install-hooks reads core.hooksPath and installs where git looks, or refuses by name; doctor names the mismatch |
| `beadloom-ujm0` | #356 | P1 | reused (under `beadloom-ba9w`) | [after S3] a bead closed past the gate is named: complete_bead and beadloom ci refuse a closing bead with no COMPLETED comment carrying a measurement and a review bead with no verdict naming a tree measurement; a closed bead with no started_at or no comment is named (#356 b; rule to agree with the owner before code) |
| `beadloom-bdnv` | #355, #230 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | a branch whose name carries a suffix after the work-item key names no work item, and the channel goes silent |
| `beadloom-dlb6` | #321 | P1 | reused (no parent) | CI trust boundary: read-only token by default with elevation on one job, the tech-writer job limited to same-repository PRs, fork runs approved for every outside contributor; the stale 'not yet in live branch protection' comment corrected |
| `beadloom-ba9w.6` | #314 | P2 | reused (under `beadloom-ba9w`) | the atomic writers leave every file at mode 0600 - an existing target must keep its mode, a new file gets 0666 & ~umask |
| `beadloom-ba9w.4` | #312 | P2 | reused (under `beadloom-ba9w`) | a rule-level scope: is read only by layers rules and accepted without a word on every other rule type |
| `beadloom-ba9w.2` | #310 | P2 | reused (under `beadloom-ba9w`) | the verdict-room scenario 'a leg installing different extras is not entered' assumes the run lacks the search extra; --all-extras turns 8 tests red |
| `beadloom-cnty` | #308 | P2 | reused (under `beadloom-ba9w` since 2026-10-20) | active-sync reconciles the bead table and leaves ACTIVE.md's header, 'Current bead' and checklist stale when the work item ships |
| `beadloom-l5jb` | #299 | P2 | reused (under `beadloom-ba9w` since 2026-10-20) | issue-number allocate accepts an empty holder and writes a claim that names nobody |
| `beadloom-6rfz` | #297 | P2 | reused (no parent) | beadloom review-brief --release keeps withholding when the verdict lives on a separate review bead |
| `beadloom-efcb` | #295 | P2 | reused (under `beadloom-ba9w` since 2026-10-20) | node_tags raises TypeError on a node whose extra.tags is a truthy non-iterable, failing every tag question in the run |
| `beadloom-ui47` | #294 | P2 | reused (under `beadloom-ba9w` since 2026-10-20) | loader.get_node_tags raises a bare AttributeError on a malformed nodes.extra, not an error this project owns |
| `beadloom-vu0a` | #292 | P2 | reused (under `beadloom-ba9w` since 2026-10-20) | the TUI lint panel branches on a severity the vocabulary does not contain |
| `beadloom-is2z` | #291 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | the debt report reads rules.yml from two paths, neither of which the product writes |
| `beadloom-qil0` | #229 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | the brief sends the reviewer to the tracker export and does not name it as a channel |
| `beadloom-f7kb` | #225 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | impact under-reports on `src/<one package>` beside code outside src/ — the commonest Python layout |
| `beadloom-hdky` | #224 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | a new test file landing on an existing path deletes its scenarios and the suite goes GREEN over the wreckage |
| `beadloom-l27n` | #223 | P2 | reused (under `beadloom-ba9w` since 2026-10-20) | 102 planning documents depart from the shape their peers keep — the archive, reported rather than suppressed |
| `beadloom-tgo8` | #222 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | the independent cross-check states and computes the attribution rule the implementation stopped using |
| `beadloom-0mb5` | #221 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | attribution should key on a rule-relevant projection of the node, not on the whole node |
| `beadloom-l22o` | #220 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | `init` still tracebacks on an unparseable graph file — N readers across four domains, each with its own policy |
| `beadloom-tm76` | #219 | P1 | reused (no parent; closed 2026-10-20 on the #219 ruling) | the review's withholding does not cover commit messages, which is where this project writes its accounts |
| `beadloom-6i5q` | #218 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | `init` holds three hand-written step sequences and no artifact states what the sequence is |
| `beadloom-gv0z` | #217 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | an earlier `init --mode import` leaves domains that no later run will parent |
| `beadloom-uz8x` | #215 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | the Gate reports an index problem as a rules configuration error |
| `beadloom-9glj` | #163 | P2 | reused (under `beadloom-ba9w` since 2026-10-20) | sync-update can re-attest a doc nobody read — re-baselining silences sync-check without evidence |
| `beadloom-uxqc` | #162 | P1 | reused (under `beadloom-ba9w` since 2026-10-20) | doctor: audit the PRODUCED graph, not just the code — island / unexplained-leaf / claim-without-evidence checks |
| `beadloom-431c` | #161 | P2 | reused (under `beadloom-ba9w` since 2026-10-20) | docs audit checks numeric facts but never that a documented identifier still exists |
| `beadloom-g79p` | #160 | P2 | reused (no parent) | AsyncAPI ingestion is documented as a capability but wired to nothing — extract_payload_body is called by no code path in src/ |
| `beadloom-1d70` | #158 | P2 | reused (under `beadloom-ba9w` since 2026-10-20) | No signal for a bounded context too large by SUBTREE — max_symbols now measures a node's own code only |
| `beadloom-ba9w.26` | none | P2 | S3 leftover (under `beadloom-ba9w`, retitled [S7] 2026-10-20) | a .cursor/rules/ file left on disk after tools: stops naming cursor is reported by config-check as a rule of a tool the project no longer declares, instead of silence first and a red on the next version bump that setup-rules --refresh then rewrites |
| `beadloom-ba9w.19` | none | P2 | S3 leftover (under `beadloom-ba9w`) | S3a candidate: the Linux test worker hands the pipe-safe writer descriptor 4066 (a descriptor leak in the suite); the writer's tests tell waiting from spinning and name a skip under a low RLIMIT_NOFILE |
| `beadloom-ba9w.20` | none | P1 | S3 leftover (under `beadloom-ba9w`) | [CI] site-e2e: 5 layout assertions over this project's own architecture graph fail deterministically (edge channels on application, aggregate arrowhead sizes, merged arrowheads into markdown-tables, the ai_agents and onboarding box, a routed edge through a box) — green on PR #99, unmeasured since (cancelled runs), red on PR #106 twice |
| `beadloom-ba9w.11` | none | P1 | S3 leftover (under `beadloom-ba9w`) | [CI] site-e2e exceeds its 45-minute job limit on the GitHub runner since BDL-080 S4f/S4i (369 cases incl. the wide-font layouts): the advisory leg is cancelled on every run - shard the suite across jobs or workers, or raise the limit with a measured need; the job summary names what it did not reach |
| `beadloom-ba9w.7` | none | P2 | S3 leftover (under `beadloom-ba9w`) | the fsd preset's evidence rule is stricter: a package.json counts only when the layer folders hold no other language's code (a Python tree with a tooling package.json stays monolith) |
| `beadloom-ba9w.9` | none | P2 | S3 leftover (under `beadloom-ba9w`) | mutation-per-change under its budget measures the largest functions first, so a PR's NEW code can go unmeasured while old evaluators are; order by changed lines (new code first); and the product's score report says 'Judged by this run: the functions above' under a cap - name the unmeasured remainder at the source |
| `beadloom-ba9w.16` | none | P2 | S3 leftover (under `beadloom-ba9w`) | [Debt] a declared fact docs audit cannot bind: the README pair's authoring-key count (17) is declared in .beadloom/config.yml and reported unreadable because no scanner keyword matches its name, so nothing checks the number |
