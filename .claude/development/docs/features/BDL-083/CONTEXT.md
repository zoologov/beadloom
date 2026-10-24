# CONTEXT: BDL-083 — Debt to zero

> **Status:** Approved
> **Created:** 2026-10-18

---

## Goal

Every recorded issue re-measured and closed or owned; the gates that lie fixed first; a monorepo
on GitLab supported or refused by name; the original debt A–D and the tooling baseline E–I at
their measured zero; the count kept at zero by construction. The owner's P0 of 2026-10-18:
development continues only after this.

## State

Branch `features/BDL-083` from `main` at `0f1cb9a3` (9.0.0 released; BDL-UX #326–#350 filed
by PR #105). The parent bead is `beadloom-ba9w` (P0 since 2026-10-18), with 16 children and the
slices A–I of 2026-10-08 to 2026-10-11 already on it. The owner's eight rulings are in PRD.md;
the decisions D1–D9 in RFC.md; the undecided axes in `axes.md`, ruled in the RFC.

## Key Constraints

- Seven slices in the PRD's order; one PR per slice, never a bag. S1 and S2 are designed to the
  bead here; S3's result designs S4–S7, each as a PLAN section approved on its own (ruling 6),
  so the DAG never holds the whole epic at once.
- The version is MAJOR by three measured exit-code or finding-set moves (D8); each is a test
  that is red first and the CHANGELOG names it with its measurement.
- No new feature: a slice that finds a feature behind a bug files the feature as a bead outside
  this epic (the PRD's non-goal). The adopter's `guard architecture` is the first such bead.
- The adopter's layout is a fixture under `tests/fixtures/`, anonymised; no owner or colleague
  project name in any artifact, the issue log and the archive included.
- `beadloom waves` decides the waves; two-level verification (green in a clean room over N
  files is a different claim from green on the tree); one bead per agent; commits by path under
  the landing lock; documents in English; a user-visible behaviour rule is agreed with the owner
  before code (D1, D4, D5 and D9 are those rules, agreed on 2026-10-18).
- The re-measurement protocol (D9) is the only way an entry leaves the open index: evidence,
  a bead, or the owner's `Won't fix` ruling — never a silent deletion.
- Existing beads are reused where an entry already has one (`beadloom-jwfc`, `beadloom-ba9w.13`,
  `beadloom-tsqz`, `beadloom-ba9w.1`, `beadloom-7pd6`); a duplicate bead is a finding.

## Code Standards

Python >= 3.10 — click, rich, pyyaml, tree-sitter, mcp; ruff (lint + format); mypy --strict;
pytest + pytest-cov; no `Any` or `# type: ignore` without a stated reason, no `print()`, no bare
`except:`, `pathlib` over `os.path`, parameters in SQL, `yaml.safe_load`; documents in English;
commits `[BDL-083] <type>: <description>`; one PR per slice; merge on green CI.

## Architectural Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-10-18 | The order S1 gates → S2 monorepo and GitLab → S3 re-measurement → S4 false-stale → S5 A–D → S6 E–I → S7 the rest and the recurrence; S1 and S2 before the team model's measurements | Owner's ruling 1 |
| 2026-10-18 | Zero means an empty open index, where a close is dated evidence or a `Won't fix` ruling with a reason, both archived; an unmeasured entry is not closed | Owner's ruling 2 |
| 2026-10-18 | The pre-push hook without `beadloom` on PATH fails with a sentence; pre-commit runs `lint --strict` over the nodes of staged paths; the Gate has a per-step `ERROR` status and a pipe-safe writer | Owner's ruling 3; D1 |
| 2026-10-18 | Liveness tells an unmatchable glob from a live rule with nothing to ban, by the matcher on a synthetic path | D2 |
| 2026-10-18 | Ownership by the files a bead's commits changed, the rule printed | D3 |
| 2026-10-18 | The base is the merge-base with the parent branch, then `--base`, then trunk, printed always; CI resolves the branch from the pull or merge request | Owner's ruling 4; D4 |
| 2026-10-18 | The version is MAJOR | Owner's ruling 5; D8 |
| 2026-10-18 | `beadloom-ba9w` stays the feature bead; children per slice as each PLAN section is approved | Owner's ruling 6 |
| 2026-10-18 | Re-measurement after S1 and S2, feeding S4–S7; `measured_on` and an age rule in the issue-log leg ship in this epic | Owner's rulings 7, 8; D9 |
| 2026-10-19 | D3 amended: ownership by the files a bead's commits changed only; `refs:` attributes nothing. D10: a commit is a bead's by its `Bead: <id>` trailer, the composed commit format carries it | Owner's rulings on S1R Minors 1 and 3 |
| 2026-10-19 | D10 clarified: the trailer sits in the message's final paragraph beside the other trailers; the ownership report names a `Bead:` line outside it instead of denying it; git >= 2.22 | S1R second pass, Major 1 |
| 2026-10-19 | The JSON and MCP `claims` entry carries the count and hashes of the commits whose `Bead:` line git reads no trailer from, the same fact the text surfaces print (one shape, as S1c ruled for `ownership`/`owners`); done in S1, folded into the next fix bead or as a bead of its own after S1R pass 3 | Owner's ruling on the fix-5 question |
| 2026-10-19 | #353 taken into this epic as S2f: indexed paths are POSIX on every platform, `source:` normalised before it is matched, the surface ledger names its pairs; the Windows CI leg stays withdrawn, two tests are the measurement | Owner's decision 2026-10-19; D11 |
| 2026-10-19 | #354 taken into this epic as S2g: the lock's release is exported and landed before the push; the pre-push hook refuses a tree whose export holds the slot for the pushed bead; `waves` names the remedy for a closed holder | Owner's decision 2026-10-19; D12 |
| 2026-10-19 | The pipeline files the room census reads are declared in `config.yml` under `rooms.pipelines` (`github`, `gitlab`); unset reads every file present; S2a's GitHub-first ordering withdrawn; this repository declares `[github]` | Owner's ruling 2026-10-19 on S2a; D6 amended |
| 2026-10-19 | #356 measured on this repository (all six claims hold) and taken into this epic: (a), (e), (g) as S2h — Cursor reads the composed core, project layer, overlay and commands; `config-check` names a missing layer; portable MCP command; absolute plan path — (b) kept for S3's placement as a rule to agree first; (c), (d), (f) filed outside as features | Owner's decision 2026-10-19; D13; the PRD's non-goal |
| 2026-10-20 | `doctor` exits 1 on any `ERROR` row (S2e's generalisation accepted); D13 amended: `.beadloom/flow/claude/CLAUDE.md` is the one project layer reaching both tools' composed core, `.beadloom/flow/cursor/` Cursor alone; S2c's `project_name:` calls accepted (key, manifest second, undeclared name kept as not compared, directory for a first composition only) and `init`/`prime` writing and reading the key filed outside the epic | Owner's rulings 2026-10-20 on S2R Minor 2, S2h and S2c |
| 2026-10-20 | The owner accepted all 17 S3 rulings as recommended: #198, #178, #187, #168, #73 Won't fix with their reasons; #160 the five AsyncAPI claims downgraded to an unwired building block (`beadloom-g79p` stays deferred); #219 closed on (b) as shipped (`tm76` outside the epic); #223 a dated cut-off as a declared stand-down; #208 the two docstrings fixed, the class Won't fix; #206 the feature SPECs read after `y3qu` and `6nk6`; #293 closed on 21 clean days; #154/#155 archived as research; #353 closed on the Darwin evidence, the Windows half to be asked of the adopter's teammate; #297 `6rfz` kept outside; #217 option (b); #323 form A, its rule agreed before code; 22 reused beads re-parented under `beadloom-ba9w`. The S4–S7 sections approved as drafted; S5–S7 beads stay deferred until their slice starts | Owner's ruling 2026-10-20 («согласен с рекомендациями, поехали дальше») |
| 2026-10-20 | #362 (`beadloom-r9t5`), the owner's ruling on the four 'stale docs' populations: (1) four names each produced by one reader in `infrastructure/repository.py` — "N stale pair(s)", "N pair(s) not fresh (S stale, M missing)", "N node(s) with a stale pair", "N document(s) with a stale pair" (the last reserved, printed nowhere yet); (2) every surface that prints a stored verdict marks the number as recorded, and `doctor` alone adds the sentence that its verdict is the one the index holds and `beadloom sync-check` computes the current one — `doctor` does not run the computation; (3) `status` prints two rows, "Stale pairs" with the trend arrow and "Missing pairs", so `status --json` `stale_count` drops the missing pairs and `missing_count` appears; (4) the debt report counts pairs as its SPEC says, so the score rises where it undercounted; the viewer's 'stale docs' legend goes to S4W | the same tree read three numbers in three surfaces and `doctor` said 'no stale entries' after a full reindex; a number whose population is unnamed is a false signal, and the release is MAJOR already (S1), so the `status --json` move is declared rather than avoided |
| 2026-10-21 | #338 (`beadloom-rq15` + `beadloom-ba9w.31`), the owner's ruling «максимально качественно, без полумер»: (1) an edge whose importers are all recorded test files carries `from_tests` as a first-class edge attribute in the index schema and in the federation export, written after the test index in both reindex paths; one non-test importer makes it a code edge; (2) layer rules take `test_edges: include | exclude`, any other value a load error; (3) absent, `include` — today's verdict, the entry's second case stays a finding; (4) the population line (edges from tests only, edges excluded) prints whenever a layer rule runs, zero included; (5) every reader shows a test edge apart from a code edge — `ctx` and `why` under their own heading, the Mermaid graph marked, the generated node document with a heading of its own, the viewer with an edge kind and legend entry (the third clause, `beadloom-ba9w.31`, after `rq15`, before S4T); #338 closes only when both landed | a marker in a free-form field, a population line that prints only above zero and readers left unchanged were the half-measures the owner refused; a green that prints its population is a measurement |
| 2026-10-21 | #316 (`beadloom-zuby`), recorded by the coordinator from the bead's judgement calls, landed at `33a7a183`: (1) the `## Axes` section is its heading plus every deeper heading up to the next heading of its own depth, one derivation block per heading with its own Derived by, Seed and Unresolved; (2) a table under a subsection is read as axes only when its header names `Node` plus `Axis` or `In scope`, so a supplement table under the section is not twenty undecided axes, and the section's own body reads as before; (3) a section read as zero rows is an empty-section finding, and the scope-check answers NOT CHECKED with a reason opening `0 axes read:` (exit 0) rather than judging every path against nothing; (4) every scope verdict ends `axes read: N table(s), M row(s), K approved node(s)`, zero included; (5) the subsection tables' placement for decision-reason is #367 (`beadloom-awx4`), a rule the owner agrees before code; the seed rendering per block is #368 (`beadloom-ovc9`); the repeated axis names in a ruled-out finding are #369 (`beadloom-jbbi`) | a check whose population is zero has measured nothing, and a verdict that says so is the honest one; the other reading of (3), a judged run that prints zero counts and keeps every finding, is one line in `scope_of_branch` and stays open for the owner |
| 2026-10-21 | the owner's three rulings of the day, by the coordinator's recommendation: (1) #370 (`beadloom-tvap`): the index and the freshness check hash the same content, the file's bytes as stored, reached from one function, so a line-ending conversion is a content change as it is for git and a freshly indexed tree reads `ok` whatever its line endings; a checkout that switches `core.autocrlf` re-attests once; (2) #367 (`beadloom-awx4`): a table under a heading inside `## Axes` is placed by the nearest declared heading above it, the section's own, and decision-reason judges it as that section's table, the same placement scope-check already applies; a subsection declares nothing of its own; (3) #366 (`beadloom-ba9w.30`, landed `291fdd66`): the surface at 797 stands, the rule as worded takes the 20 helpers and the Playwright configuration with the 33 specs, since a file under a test root serves the tests and the site's document must not go stale from a helper edit any more than from a spec edit | two different hashes of one unchanged file is the Windows class #353 left unmeasured; two readers of one section placing a table differently is the disagreement #316 had just removed; 814 counted the specs alone against a rule that names the root, and narrowing the rule to a test pattern would have been a second rule for one fact |
| 2026-10-21 | #374 (`beadloom-ub74`, landed `0f504a9b`), the owner's ruling by the coordinator's recommendation: the Gate does not block on an instrument mismatch; every verdict names its instrument (`measured by beadloom <version> from <path>`, the JSON key `instrument`), a run measured by a beadloom other than the project's own prints one line before the verdict, exit codes unchanged; blocking is a separate decision after the line has been seen on other projects | the line was never measured on an adopter's machine, and a block that fires on a layout nobody has seen is a gate that lies the other way |
| 2026-10-21 | #375 (`beadloom-m9b6`), the owner's ruling by the coordinator's recommendation: the untracked-file check reads every file the index would read — every configured language's extensions — at any depth under a node's source; whose file it is follows the owner rule of #347, tests are excluded by the rules of #349 and #366; the details and the population line state what it read (files under the source, extensions, depth unlimited) | a check that reads `*.py` directly in the directory and nothing else is a false fresh on every TypeScript project, the first client among them; the Gate hides it only because it reindexes first |
| 2026-10-21 | S4R Minor 8 (`engine.py` 1699 → 1903 lines over S4), the owner's ruling by the coordinator's recommendation: the split is its own S5 bead, `beadloom-zm5a` (deferred beside `ba9w.21` and `ba9w.25`, the two S2 splits), by responsibility after an explore run over the module, byte-identical verdicts before and after; not a cut in the last steps of S4 | a split made under a review's clock is made by line count; the two S2 splits were deferred to S5 for the same reason, and the three belong together |
| 2026-10-21 | S4R Major 1 on #361 (`beadloom-5lnh`), the owner's ruling by the reviewer's rule through the coordinator's recommendation: the code baseline is reset only when the document's current hash differs from the stored one; a document edit the index has already recorded does not excuse a later code edit, which reads stale; two consecutive runs still give one answer; the two tests that pinned the ok are restated | the #361 fix bought two agreeing runs with a false ok, and the index already held the fact that tells the cases apart; a verdict that agrees with itself and not with the tree is the family S4 exists to close |
| 2026-10-24 | The owner's standing directive restated on every S4 tail question: full work only — no half measure, no stub, no temporary solution; every finding a hand-back reports is an entry and a bead, placed in S4 when it is a false verdict or a false word and in S5 otherwise | Owner's words of 2026-10-24 |
| 2026-10-24 | #387 (`beadloom-2hd2`), the owner's ruling by the reviewer's rule through the coordinator's recommendation: a check whose rows are all NOT_RUN is 'not run'; a check with both NOT_RUN and finding rows is counted among the checks that ran and named in a 'partly run' clause of the closing line (`N check(s): …; K check(s) partly run (…)`), so warnings always belong to a check that ran; one shared function beside `checks_not_run` serves `doctor_summary` and the portal's Doctor card; the doctor SPEC, the site-generation SPEC and dashboard-data.md follow | Owner's ruling 2026-10-24 |
| 2026-10-24 | #390 (`beadloom-ky4s`), the owner's ruling by the coordinator's recommendation: the portal's published-docs badge names the row's own verdict — the document's worst recorded verdict in the order missing > stale > incomplete > unverified > ok, `exempt` named as exempt, 'reference' only for a document tied to no code — and reads `check_sync` with the `section_requirements` the CLI passes, so the badge and `sync-check` are one code path; the row-order dependence goes | Owner's ruling 2026-10-24 |
| 2026-10-24 | #388 (`beadloom-qzau`, S5), the owner's ruling for full work over the coordinator's first recommendation of None: a Go import of a package split across nodes is attributed by the identifiers the importer uses — each used identifier's declaring file names the owner, one edge per distinct owner; a package of one owner answers as today; an identifier declared in no file of the package answers the directory's one owner or no edge, and the reindex report names it. None would drop a true edge; file-name order invents one | Owner's ruling 2026-10-24 |
| 2026-10-24 | #392 (`beadloom-597t`), the owner's ruling by the coordinator's recommendation: a pair whose document hash differs from the recorded one while the code's recorded content is unchanged is not stale — its row carries a reason of its own (the document changed after the index), names the reindex, is counted in its own bucket of the summary line, and alone does not move the exit code to 2; one reader serves `sync-check`, `--since`, `sync-update`, the MCP rows and the pre-commit hook; `status`'s stale count excludes those rows. The coordinator had judged the behaviour the process's design and withdrew that: the fact is right, the word is false | Owner's ruling 2026-10-24 |
| 2026-10-24 | `ruff format` (`beadloom-ze7s`, S5): the 160 unformatted files are reformatted in one commit of their own right after the S4 merge, and the same bead adds a `ruff format --check` step to CI (the same job, no new required context) and to the pre-commit hook template, and names the command in the composed STACK checklist — the reformat without the leg is the half measure refused | Owner's ruling 2026-10-24 |
| 2026-10-24 | #392 landed (`5711e41c`) with three judgement calls the coordinator records for the review and the owner: (1) the status token is `doc_changed`, the same as the reason; (2) the index records `ok` for such a row — the check records the observed document hash as attested instead of widening `sync_state.status` (a migration and every reader); (3) the check never moves the code baseline, so 'both edited' reads stale on every run, and 'both edited with no check between' reads ok after a reindex (2 → 0; in the CHANGELOG). #390's verdict order gains `doc_changed` after `unverified`: missing > stale > incomplete > unverified > doc_changed > ok; the badge for it says the document changed after the index and names the reindex — derived from the two rulings, flagged to the owner | Coordinator, from the 597t hand-back; the review `d5i5` weighs (2) and (3) |
| 2026-10-18 | Rooms from `.github/workflows` and `.gitlab-ci.yml`; distributions by `**/pyproject.toml` under `scan_paths`; the room's environment and hint from the found distribution; `config-check` by the declared project name | D6, D7 |

## Related Files

`src/beadloom/services/commands/{docsync.py,issue_number.py,federation.py,clean_room.py}`,
`src/beadloom/graph/rules/{liveness.py,types.py}`, `src/beadloom/application/{gate.py,gate_ownership.py,gate_coverage.py,declared_scope.py,rooms.py}`,
`src/beadloom/application/waves/clean_room.py`, `src/beadloom/onboarding/flow_config.py` (the
composition `config-check` compares), `tests/fixtures/<the adopter's layout>`,
`tests/test_ci_consolidated_structure.py` (the structural-test shape), `.claude/development/BDL-UX-Issues.md`
and `archive/BDL-UX-Issues-closed.md`, `.claude/development/BDL-UX-Issues/` (the ledger),
`docs/guides/public-api.md`, the ci-gate, rule-engine, verdict-room and wave-plan SPECs.

## Current Phase

- **Phase:** Development — S1 merged into `main` as `ab174d34` on 2026-10-19 (PR #106); S2 merged as `41245dc7` on 2026-10-20 (PR #107); S3 merged as `68e8aa8d` on 2026-10-20 (PR #108); the rulings given and S4–S7 approved 2026-10-20; S4 running on `features/BDL-083-S4`
- **Current bead:** see ACTIVE.md
- **Blockers:** none
