# BDL UX Feedback Log — closed, excluded and historical entries

> Moved out of `../BDL-UX-Issues.md` on 2026-10-05, unchanged. Nothing reads this file: it is
> the record a citation such as `BDL-UX #181` points to. Entry 153 came from Improvements
> (the enforced-flow proposal, shipped as BDL-061 and BDL-068).

---

## Excluded Issues

> Issues excluded from the backlog with justification. Not planned for implementation.

20. [2026-02-14] [LOW] `.beadloom/README.md` MCP tools list stale after BDL-014 — Listed 8 tools, missing `get_status` and `prime`. The file is generated once by BDL-013 but never auto-updated. Unlike AGENTS.md which has `generate_agents_md()`, README.md has no regeneration mechanism.
    > **Won't fix.** Static guide, not agent-facing. Low severity, manual update sufficient.

31. [2026-02-16] [LOW] `bd dep remove` reports success but dependency persists — Running `bd dep remove beadloom-3v0 beadloom-53o` reports success, but `bd show beadloom-3v0` still shows the dependency. Workaround: `bd update --status in_progress --claim` ignores blocks.
    > **External.** Bug in `steveyegge/beads` CLI, not in beadloom.

35. [2026-02-17] [MEDIUM] Init doesn't offer `docs generate` — doc coverage 0% after bootstrap — After `beadloom init`, user must run `beadloom docs generate` + `beadloom reindex` separately. The init flow could offer doc skeleton generation as a final step.
    > **Deferred.** Enhancement to onboarding workflow. Current workaround exists. Planned for future init improvements.

36. [2026-02-17] [LOW] Existing docs not auto-linked to graph nodes — Target project had 20 existing docs in `docs/`. All reported as "unlinked from graph" by `doctor`. No auto-discovery mechanism to match existing docs to nodes by path or content similarity.
    > **Deferred.** Requires fuzzy doc-to-node matching — a standalone feature. Deferred to Phase 14+ (semantic analysis).

37. [2026-02-17] [INFO] `beadloom init` bootstrap quality metrics — Auto-generated graph captures ~35% of real architecture (Nodes 6→17, Edges 8→49, Symbols 23→380, Doc Coverage 0%→94% after manual improvement).
    > **Tracking.** Observation, not a bug. Baseline metric for future onboarding quality improvements.

97. [2026-05-29] [LOW] `bd close --suggest-next` reports still-blocked beads as "Newly unblocked" — During BDL-035, closing `beadloom-ji9.4` printed `Newly unblocked: beadloom-ji9.6`, but `bd ready` / `bd dep tree` show ji9.6 is still BLOCKED by ji9.2/.3/.5. `--suggest-next` appears to list beads where the closed issue was *a* blocker without checking whether *other* blockers remain — a false "ready" signal. Workaround: treat `--suggest-next` as candidates only; `bd ready` is authoritative.
    > **External.** Bug in `steveyegge/beads` CLI (1.0.4), not in beadloom. Captured during dogfooding; report upstream if desired.

    > **SHARPENED 2026-09-04 by `beadloom-0mdo.51`, after that bead first withdrew the entry and then
    > reversed itself.** The withdrawal was measured on ONE dependency shape — a target with two
    > blockers, one of them closed — which is the single shape where the command behaves correctly.
    > Over ten shapes it names a still-blocked bead in four, and is silent in every shape where
    > exactly one blocker had just been closed. So the entry survives and is now specific: the defect
    > is shape-dependent, not intermittent.
    > **What caught the withdrawal was the bead's own closing step:** `bd close beadloom-0mdo.51
    > --suggest-next` named `.55` and `.13`, which `bd dep tree` shows blocked by four and six open
    > beads. The reversal landed in code, tests and docs in `f703dc8`.
    > **The error's family is worth more than the entry.** "Both directions exercised" was true of the
    > OUTCOME axis and blind to the SHAPE axis — the same failure, opposite sign, as the two agents who
    > filed #194 and #237 against a working `bd merge-slot`: a conclusion measured over a population
    > narrower than the claim, in a project whose whole subject is that distinction.
    > **The reversal paid for itself:** it exposed `services/mcp_server.py:850`, where
    > `handle_complete_bead` closes with `--suggest-next` and hands the raw stdout to the MCP client
    > under `next`, unqualified. So our own tool passes bd's false signal through to an agent finishing
    > a bead. Tracked on `beadloom-0mdo.52`.

187. [2026-08-25] [HIGH] External (steveyegge/beads): `bd list --json` returns a filtered view as a bare list, with nothing saying it filtered — by default bd 1.0.4 omits every closed bead, and the payload is a bare list with no envelope that could name the filter.
    > **External, ruled 2026-10-20 by the owner, like #97.** The upstream half: a default of `steveyegge/beads` (1.0.4), not of Beadloom; report upstream if desired. This project's half, every Beadloom call site of `bd list` secured with `--all` or `--status`, is closed, and the entry's full text is under Closed Issues, "Ruled by the owner on 2026-10-20".

> **#98 moved to Closed Issues on 2026-09-29.** It was fixed in BDL-036 (BEAD-10, b4d5e62) while
> it sat here as a follow-up, so its exclusion was stale. Its entry is under "Verified against
> current behaviour on 2026-09-29".

---

## Closed Issues

### Verified on the local BDL-085 candidate on 2026-12-17

546. [2026-12-17] [CRITICAL] A detached workflow verdict accepts an incomplete assignment list

    **Command:** `beadloom ci` workflow step with a synthetic evidence source.
    **Context:** the ORD-17 route requires Dev, Test, Review and Tech Writer.
    **Issue:** omitting only the review decision raised `review_missing`.
    A provider returning a publication without the Review assignment,
    finish proof or decision received a pass. Removing the other roles one
    at a time also passed. This measures a gap in structural validation of
    trusted inputs. No ordinary caller was shown to control the provider.
    **Expected:** verify required roles, independent decisions and mandatory
    measurements against the approved plan before granting acceptance.
    **Bead:** `beadloom-sa7s.3`, from the [BEAD-11 review](../docs/features/BDL-085/REVIEW.md).
    **measured_on:** 2026-12-17, local BDL-085 candidate over `2f71bfa4`,
    CPython 3.13.7, clean room with a synthetic publication provider.

    **Closed 2026-12-17.** R3 binds assignment, claim, measurement and
    resolution commitments to the trusted publication. The original probes
    now reject omission of Dev, Test, Review or Tech Writer, the suite,
    an empty measurement ID and a required resolution. A valid approval
    after rework still passes with 29 obligations. The reviewer reproduced
    the rejection independently. See the [review record](../docs/features/BDL-085/REVIEW.md).
    This is local verification and does not change live branch protection.

### Ruled by the owner on 2026-10-20 (BDL-083 S4 step 0)

Ten entries leave the open index on the owner's rulings of 2026-10-20, given on the rulings
the BDL-083 S3 re-measurement put to the owner (the PLAN's section "S3 — rulings put to the
owner"). The owner accepted every recommendation: four are Won't fix with their reason (#198,
#178, #168, #73), #187 closes its own half and moves its upstream half to Excluded Issues as
External, #219 closes on option (b) as shipped, #293 and #353 close on the evidence measured,
and #154 and #155 are archived as research with their open items carried by beads. Each entry
keeps its text; the first paragraph under each heading is the ruling with its reason and the
evidence it rests on. The evidence was taken by the S3 measure beads on 9.0.0 (the code of
`main` at `41245dc7`) in one room, macOS 27.0 on arm64 with CPython 3.12.12 and bd 1.0.4,
except where a line cites a CI job log. The rulings were applied by `beadloom-ba9w.28`.

353. ~~[2026-10-19] [HIGH] on a Windows checkout the index stores paths with `\` while `source:` is written with `/`, and every `source:` match is a raw string compare: directory nodes read `no_indexed_code`, file nodes read stale, the declared surface reads 167 pairs of 347; `sync-surface.json` holds counts and no pair list, so the drop has no names~~ **CLOSED (the Darwin half verified 2026-10-20; the Windows half not measured)**

    **Closed 2026-10-20 on the Darwin evidence, ruled by the owner** (BDL-083 S4 step 0,
    `beadloom-ba9w.28`; the ruling is in the BDL-083 PLAN, "S3 — rulings put to the owner", and
    the evidence in `docs/features/BDL-083/s3/`). Measured 2026-10-20 on 9.0.0 at `41245dc7` by
    BDL-083 S3a (`beadloom-k6f1`), in a worktree on macOS 27.0 arm64:
    `.beadloom/sync-surface.json` lists its 845 pairs beside the count (S2f, `beadloom-27br`),
    the index holds 0 paths with a backslash, and the POSIX-index scenarios with the
    declared-surface tests pass under a simulated Windows separator, 104 tests. Not measured:
    the Windows half. No Windows checkout was entered and the Windows CI leg stays withdrawn,
    so whether a Windows checkout of one commit now reads the same pairs as a macOS one is
    unknown. It is asked of the adopter's teammate separately, and a red answer is a new entry
    that cites this one. Bead: none.

    **Severity:** high (a `sync-check` that pairs nothing with a directory node is a verdict over nothing, printed as a warning about the project; the Windows CI leg was withdrawn by owner decision, so no leg measures this class, and the first outside adopter's teammate runs Windows)
    **Command:** `beadloom sync-check` on a Windows checkout (Git Bash) of an outside monorepo (the first outside adopter: `backend/` with its own `pyproject.toml`, an FSD `frontend/`); compare `declared_pairs` in `.beadloom/sync-surface.json` between the macOS and the Windows checkout of one commit
    **Context:** reported 2026-10-19 by the adopter from a teammate's Windows checkout; read on `ac31da44` for BDL-083 by an explore pass of the coordinator. The warning "no indexed code under `backend/src/access/` … `frontend/src/`" names exactly the nodes whose `source:` is a directory; the 11 nodes reported stale are those whose `source:` is a file (`static.py`, `router.ts`, `client.ts`); the surface reads 167 pairs on Windows against 347 on macOS for the same commit. In the code: `application/reindex/change_detection.py:120` and `application/reindex/indexing.py:175, :248` write `str(Path.relative_to(project_root))` into `file_index.path` and `code_symbols.file_path` (backslashes on Windows); `graph/loader.py:174` keeps `source:` as written; `infrastructure/repository.py:612-618` (`_owned_file_clause`: `LIKE 'prefix%'` for a directory, `= ?` for a file), `repository.py:366-371` (`source_covers`: `startswith`) and `doc_sync/engine.py:230-243` (`_unchecked_reason` → `no_indexed_code`) compare the two as raw strings; no `\`→`/` normalisation on that path anywhere in `src/`; `doc_sync/surface_ledger.py:113-118` writes `declared_docs`, `declared_pairs`, `recorded_at` and nothing else. No test exercises the matching with backslash paths; `tests/test_ci_windows_dimension.py` records the withdrawn leg. Not traced here: why the file-source nodes come out as stale rather than unpaired (`path = ?` should miss the same way; the stale verdict likely comes from annotation-based pairs whose `code_symbols` paths are backslashed too), and whether the 167 surviving pairs are annotation-based or separator-free.
    **Issue:** two spellings of one path — the index writes the platform's separator, the graph writes POSIX — and the three matching sites compare them without a normalisation step, so on Windows a directory `source:` covers nothing and a file `source:` matches nothing; the surface ledger records how many pairs survived and not which, so a drop of 180 pairs is a number and not a list of names.
    **Expected:** indexed paths are stored as POSIX (`as_posix()`) at the three write sites and `source:` is normalised the same way at the three match sites, with one test that feeds backslash paths through `source_covers`, `_owned_file_clause` and `_unchecked_reason` and one that indexes a fixture under a simulated Windows separator; `sync-surface.json` carries the pair list (doc, file) beside the count so `sync-check` can name the pairs that a platform or a commit dropped. Placed 2026-10-19 by the owner in BDL-083 S2 as bead S2f (RFC D11); until it lands the Windows checkout's verdicts are not a measurement.
    **Bead:** none — the Windows half is not reproducible without a Windows room and the platform-free half (the pair list in `sync-surface.json`) is closed by S2f (`beadloom-27br`); put to the owner on 2026-10-20 (measured by BDL-083 S3a, `beadloom-k6f1`; PLAN.md, "S3 — rulings put to the owner")
    **measured_on:** 2026-10-20 9.0.0 (the Darwin half; Windows not measured)

293. ~~[2026-09-12] [MEDIUM] running the suite with `--cov` corrupts the project's own index, and 18 tests then fail with `database disk image is malformed`~~ **CLOSED (verified 2026-10-20, ruled by the owner)**

    **Closed 2026-10-20 on the evidence, ruled by the owner** (BDL-083 S4 step 0,
    `beadloom-ba9w.28`; the ruling is in the BDL-083 PLAN, "S3 — rulings put to the owner", and
    the evidence in `docs/features/BDL-083/s3/`). The owner waived the nine days left of the
    entry's own month (about 2026-10-29). Evidence: 21 days measured clean by BDL-083 S3d
    (`beadloom-d9te`) on 9.0.0 at `41245dc7`. The whole suite under `--cov` on macOS arm64,
    CPython 3.12.12, printed no `malformed` and no `disk I/O error` line, and the failed-job
    logs of all 5 failed `ci.yml` runs since 2026-09-29 hold neither. The S3 review
    (`beadloom-rrz5`) read the 10 cancelled runs S3d left unread: 8 finished all six test jobs
    green, and 2 were cancelled before any test ran. Not measured: the nine waived days, and
    the crossed cases (a fresh room without `--cov`, an existing index with `--cov`). A run
    that prints either signature after this date is a new entry that cites this one. Bead:
    `beadloom-qq6m`, closed by BDL-074.

    **Severity:** medium (no shipped behaviour is wrong. What is wrong is that the one command the role protocol names for proving coverage — `uv run pytest --cov=src` — produces a RED suite over a green tree, so a run taken to measure coverage cannot also be read as a verdict)
    **Command:** `uv run pytest --cov=src/beadloom`, over the whole suite
    **Context:** BDL-070, `beadloom-cfkk` (A7), 2026-09-12. Found while taking this bead's coverage figure, and proved **not to be this bead's change** by a control run.
    **What happened.** Over the full suite the shared `.beadloom/beadloom.db` at the project root ends up corrupt, and every later test that reads it fails with `sqlite3.DatabaseError: database disk image is malformed`. Eighteen fail, in three files — `test_s3_decomposition.py` (5), `test_s4_the_instruments_agree.py` (1) and `test_the_layer_rule_states_the_population_it_judged.py` (12). Without `--cov` the same suite over the same files is green.
    **How it was proved.** Three runs in `room-beadloom-cfkk`, each starting from a room with no index at all. With `--cov`: 18 failed, 10 478 passed. With `--cov` and this bead's three new test files excluded by `--ignore`: the SAME 18 failed, 10 463 passed — so the trigger is present at `43286775` and is not carried in by A7. Without `--cov`: 10 496 passed, 0 failed. Deleting the index and re-running the three failing files alone passes 64 of 64.
    **Expected:** a coverage run is a measurement of the same suite, not a different one. Either the tests that reindex the project root are isolated from each other under instrumentation, or the corruption's cause is found and removed.
    **What is NOT established:** the mechanism. `--cov` changes timing and adds `atexit` work, and the suite reindexes the project root from a session fixture and from subprocess tests; which pair of writers overlaps was not derived. Nor was it checked on Linux — every run above is macOS, Python 3.13, in one room.
    **Consequence for this project's own numbers:** every coverage figure this repository has quoted was taken from a run in which those 18 tests failed. The per-module figures still stand — the failing tests are in three files and the modules they cover are exercised elsewhere — but the TOTAL is taken over a suite that did not finish as intended.
    **THE COORDINATOR RAN THE SAME FORM ON THE TREE AND IT DID NOT REPRODUCE, 2026-09-12.**
    `uv run pytest -q --cov=beadloom --cov-report=term-missing --cov-fail-under=80` over the whole
    suite on `features/BDL-070` at `18345ccd`: **10545 passed, 13 skipped, 13 xfailed, 0 failed**,
    713.74s. That is the invocation this project's own completion checklist names, with `--cov`, and
    none of the eighteen failed. An earlier coverage run by the coordinator at `183fe47c` was green
    too (10501 passed, 0 failed).
    So the entry stands on ONE room's measurement and is contradicted by two runs on the tree. The
    difference the two accounts do not resolve: the reporter's runs each started from **a room with
    no index at all** and the coordinator's ran against an index already built. That is a candidate
    mechanism, not a finding — nobody has run the crossed cases. Until someone does, "running the
    suite with `--cov` corrupts the index" is not established as a property of the command; what is
    established is that it happened three times in `room-beadloom-cfkk` and not twice on the tree.
    **Consequence for the line above it:** the sentence "every coverage figure this repository has
    quoted was taken from a run in which those 18 tests failed" is now known to be false for at least
    the two runs named here.
    **Tracker:** not filed as a bead. The coordinator's decision, 2026-09-12: it does not earn one
    yet, because the two accounts disagree and the next step is a measurement rather than a repair —
    whoever takes it should run the crossed cases (fresh room without `--cov`, existing index with
    `--cov`) and only then file.
    **AMENDED 2026-09-14 (BDL-071, `beadloom-tmgp`): REPRODUCED ON LINUX, IN CI, ON A REQUIRED CHECK.**
    The sentence above that it "was not checked on Linux" is now false. PR #75, the 6.0.0 release
    pull request, run `34787188082` at head `78166c20`, attempt 1: the `tests (3.12)` job, on
    `ubuntu-latest` with CPython 3.12.14, step `Tests with coverage`, ended
    `2 failed, 10663 passed, 65 skipped, 13 xfailed` in 727.96s. Both failures are
    `sqlite3.DatabaseError: database disk image is malformed`:
    `tests/test_graph_summary_facts.py::TestThisRepositoryIsChecked::test_this_repository_s_summaries_state_checkable_facts`
    and
    `tests/test_s4_the_instruments_agree.py::TestOneApprovalIsReadOnce::test_a_resolved_approval_is_named_identically_by_both`.
    In the same attempt `tests (3.10)`, `tests (3.11)`, `tests (3.13)` and both `tests-locale` legs
    passed. Attempt 2 re-ran it and every job succeeded. Read from the job log and the attempt's job
    list, not from a summary.
    **What this adds, and what it does not.** It is the first measurement on Linux and on CPython
    3.12, and the first time the defect reddened a required check — on a release pull request. The
    failing set differs from the 18 of `room-beadloom-cfkk`: two tests in two files, and only one of
    those files, `test_s4_the_instruments_agree.py`, is also in that set. The job ran
    `uv run pytest --cov=beadloom --cov-report=term-missing --cov-fail-under=80` on a fresh runner,
    which builds its index from empty. That is the condition the reporter's rooms had and the
    coordinator's tree runs did not, so the Linux run is CONSISTENT with the "no index at the start"
    candidate. It does not establish it: the crossed cases are still unrun, and the other three
    `tests` legs of the same attempt ran the same command from the same empty start and passed. So
    the symptom is intermittent under one condition, which a mechanism will have to explain.
    **The bead question is the owner's**, and is put to the coordinator on `beadloom-tmgp` rather than
    decided here, because creating a bead changes a plan's DAG.
    **AMENDED AGAIN 2026-09-14 (BDL-071 close-out, the coordinator): TWO LEGS OF THE NEXT PULL REQUEST.**
    PR #76, the records pull request, run `34790798779` at head `617e082c`, attempt 1, read from the
    two job logs: `tests (3.11)` ended `10 failed, 10655 passed, 65 skipped, 13 xfailed` in 834.48s,
    and `tests (3.12)` ended `2 failed, 10663 passed, 58 skipped, 13 xfailed, 7 errors` in 727.98s —
    every failure and every setup error `sqlite3.DatabaseError: database disk image is malformed`.
    `tests (3.10)`, `tests (3.13)` and both `tests-locale` legs passed; attempt 2 re-ran the two and
    both passed. The 3.12 set is new again — seven setup errors in
    `test_a_commit_is_judged_against_the_declared_axes.py`, failures there and in
    `test_bead18_s5_relation.py` — while the 3.11 set includes `test_graph_summary_facts.py`, one of
    PR #75's two. So across two consecutive pull requests it reddened three of eight `tests` legs,
    on three Python versions, never with the same set twice. That is what the intermittency claim
    above rests on now, and it is also the argument against reading any single green re-run as a
    verdict. The implementer's recommendation on `beadloom-tmgp` is to file a bead now, with the crossed
    cases as its first step and #298 (same shared live index) considered in the same bead.
    **FILED 2026-09-14 by owner decision: `beadloom-qq6m` (P1, bug), covering #293 and #298 together.**
    This supersedes the "not filed as a bead" line above. Its first step is the crossed cases.
    **AND A THIRD PULL REQUEST, WITH A DIFFERENT SIGNATURE.** PR #77, the BDL-071 close-out (documents
    and tracker only), run `34793288575`, `tests (3.10)`: `9 failed, 10647 passed, 65 skipped,
    13 xfailed, 9 errors` in 848.86s — none of them `malformed`; every one
    `sqlite3.OperationalError: disk I/O error`, in tests that read this repository's own index
    (`test_the_same_layer_split_is_recomputed.py`, `test_a_layer_the_declaration_names_and_no_node_is_in.py`,
    `test_s3_decomposition.py`, `test_bead18_s5_relation.py`). The other seven required checks that
    reported passed. Two things this adds: the family has a second symptom, so a triage that matches
    only `malformed` misses it; and the CLI told the reader `index cannot be read (disk I/O error) —
    it predates the current schema. Run beadloom reindex`, naming a schema cause for an I/O failure.

    **AMENDED 2026-09-29 — the cause removed by BDL-074 (`beadloom-qq6m` closed).** Every test now starts
    in an empty temporary directory and a contact guard fails any test that opens this repository's live
    index, tracker or history; the self-checks read a session snapshot instead. A tracer over parent and
    child processes found 0 live-index contacts (98 before). The `--cov` legs of PRs #83, #84 and #86 ran
    green with it. Kept open here only until the next few weeks of PRs confirm it; close on the first
    month without a `malformed` or `disk I/O error` signature.

    **Still open by its own condition, 2026-09-29.** The records sweep of this date confirmed the
    cause removed and did not close the entry: it closes after the first month without a
    `malformed` or `disk I/O error` signature, roughly 2026-10-29.
    **Bead:** none — S3d (`beadloom-d9te`) measured it closed on the evidence at 21 of the 30 days its own rule names; the S3 review read the 10 cancelled `ci.yml` runs S3d left unread: 8 finished all six test jobs green and 2 were cancelled before any test ran. Whether the owner waives the remaining days or holds the month is put to the owner (PLAN.md, "S3 — rulings put to the owner"); the entry stays open until then
    **measured_on:** 2026-10-20 9.0.0 (21 of the 30 days its rule names)

219. ~~[2026-09-02] [HIGH] The review's withholding does not cover commit messages, which is where this project writes its accounts~~ **CLOSED (option (b) as shipped, ruled 2026-10-20)**

    **Closed 2026-10-20 on option (b) as shipped, ruled by the owner** (BDL-083 S4 step 0,
    `beadloom-ba9w.28`; the ruling is in the BDL-083 PLAN, "S3 — rulings put to the owner", and
    the evidence in `docs/features/BDL-083/s3/`). The ruling is the decision between (a), (b)
    and (c) the bead never recorded: the brief reports what is reachable and does not withhold
    commit bodies. Measured 2026-10-20 on 9.0.0 by BDL-083 S3f (`beadloom-3jlv`) in a scratch
    clone: `beadloom review-brief beadloom-rrz5 --since origin/main` printed `52 of 52 carry a
    body` with the subjects and body-line counts, and withheld no body. Bead: `beadloom-tm76`,
    closed with this ruling; it stays outside BDL-083, where the PRD keeps the flow-lesson
    beads.

    **Severity:** high (the better the commit message, the more completely the mechanism is defeated)
    **Command:** `beadloom review-brief`, followed by the review protocol's own `git diff <base>...HEAD`
    **Context:** found and declared unprompted by the seventh-pass reviewer of BDL-067 (`beadloom-e8s4.23`). The second structural defeat of this mechanism; #212 was the first.
    **Issue:** `git log main..HEAD` carries the author's full account in the commit bodies — on BDL-067 the `.21` and `.22` messages are longer and more specific than any bead comment, including `.22`'s explicit "FINDING for `.23`". Step 3 of the review protocol tells the reviewer to read the diff, so the account is one command away. `review-brief` reports "0 comments withheld" and is correct about bead comments while the account is fully available elsewhere.
    **Why it is worse than #212:** #212 was a coordinator handing over `ACTIVE.md`, fixable by changing the launch prompt, and it was. This one is not reachable by prompt discipline, because the protocol itself sends the reviewer to the diff and this project deliberately writes long, specific commit bodies.
    **Expected, and it is a decision rather than a patch:** (a) `review-brief` also withholds or summarises commit bodies on the reviewed range and says how many it withheld; or (b) the mechanism stops claiming to withhold and instead REPORTS what is reachable, so the reviewer can declare it — which is what both the `.16` and the `.23` reviewer did unprompted, and the only reason either leak is known; or (c) accept it, on the ground that independence on a re-review is not worth the cost and the first pass is the only one where it matters.
    **Related:** #212 (defeated through `ACTIVE.md`, fixed by prompt), #204 (`review-brief` reports "0 withheld" and cannot know what the coordinator's prompt contained). All three are one shape: an instrument that measures its own scope and is read as measuring the question.
    **Tracker:** `beadloom-tm76`.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: option (b) shipped in 97e05047 (BDL-068 S2
    and S3). `commit_bodies_channel` reports the reviewed range's commits and their body-line
    counts. Remains: commit bodies are still not withheld, and `beadloom-tm76` is open with no
    decision recorded.
    **Bead:** `beadloom-tm76` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`; the owner's ruling is asked in PLAN.md, "S3 — rulings put to the owner")
    **measured_on:** 2026-10-20 9.0.0

198. ~~[2026-08-26] [MEDIUM] `sync-check` verified 0 of 363 pairs and `beadloom ci` exited 0 — the shape `.9` just ruled unacceptable one rule below~~ **CLOSED (Won't fix, ruled 2026-10-20)**

    **Won't fix, ruled 2026-10-20 by the owner: a tree that is not a git work tree cannot be
    verified, and blocking there would punish an adopter for a checkout style.** The WARN at
    exit 0 states its population and its reason in words. (BDL-083 S4 step 0,
    `beadloom-ba9w.28`; the ruling is in the BDL-083 PLAN, "S3 — rulings put to the owner", and
    the evidence in `docs/features/BDL-083/s3/`). Measured 2026-10-20 on 9.0.0 at `41245dc7` by
    BDL-083 S3a (`beadloom-k6f1`): over a `git archive` of this repository `ci` exits 0 with
    `sync-check WARN: 0 pair(s) fresh, 845 NOT VERIFIED (no baseline — index rebuilt)`. The
    reporting half, a clean room that names the population its freshness check cannot enter,
    stays open as #273 (`beadloom-3bzw`). Bead: none.

    **Severity:** medium (the Gate is honest in words and green in its exit code; only the words distinguish "checked nothing" from "nothing wrong")
    **Command:** `beadloom ci` in a tree that is not a git work tree
    **Context:** found while verifying `.9`'s clean-room report, which is also how the procedural half came to light.

    **Measured**, `git archive HEAD | tar -x` with no `git init`:

    ```
    sync-check WARN: 0 pair(s) fresh, 363 NOT VERIFIED (no baseline — index rebuilt)
    beadloom ci rc=0
    ```

    With `git init` + one commit in the same extracted tree: 363 `ok`, rc 0.

    **The product is not lying.** It names the population, names the reason, and names three remedies — *"reindex incrementally on the existing index, run inside a git work tree, or attest the pair"*. By this epic's own standard that is correct behaviour: `unverified` is a distinct state and it says which.

    **What is questionable is the exit code.** `beadloom-viaj.9` decided, one layer down, that a rule which checks *none* of its population is a different fact from one with a partial gap — a total stand-down now carries the rule's declared severity, while partial inertness stays advisory. `sync-check` at the Gate has the identical shape and the opposite answer: 0 of 363 verified is a WARN, indistinguishable in `rc` from 362 of 363.

    Not obviously a bug. A tree with no git legitimately cannot be verified, and blocking there would punish an adopter for a checkout style. But the asymmetry is now deliberate-looking and is not deliberate, so it should be decided rather than inherited.

    **Procedural half, and the reason this was invisible for two epics.** The standing rule CLEAN-ROOM REVERT says to verify over `git archive HEAD` plus only the agent's files. Every such clean room was **structurally unable to verify a single doc pair** — 363 came back `unverified`, and any check reading `rc` rather than the summary line accepted it. Every "green in a clean room" claim in BDL-061 and in this feature was, on the doc-freshness axis, a measurement of the absence of git. The tool said so in words on every run. Nobody read the line. Corrected in BDL-062 `CONTEXT.md`; recorded here because the claims it weakens are spread across two epics' commit messages.
    **Bead:** none — a Won't-fix candidate, put to the owner on 2026-10-20 (measured by BDL-083 S3a, `beadloom-k6f1`; PLAN.md, "S3 — rulings put to the owner")
    **measured_on:** 2026-10-20 9.0.0

187. ~~[2026-08-25] [HIGH] External (steveyegge/beads): `bd list --json` returns a filtered view as a bare list, with nothing saying it filtered~~ **CLOSED (this project's half; the upstream half External, ruled 2026-10-20)**

    **This project's half closed 2026-10-20, the upstream half External, ruled by the owner**
    (BDL-083 S4 step 0, `beadloom-ba9w.28`; the ruling is in the BDL-083 PLAN, "S3 — rulings
    put to the owner", and the evidence in `docs/features/BDL-083/s3/`). Measured 2026-10-20 on
    9.0.0 and bd 1.0.4 by BDL-083 S3f (`beadloom-3jlv`): `beadloom bd-calls` read 315 bd call
    sites with 0 unsecured, and every Beadloom call site of `bd list` passes `--all` or
    `--status`. In a throwaway bd project of 1 open and 3 closed beads, `bd list --json` still
    returns a bare list of 1 and `bd list --all --json` a list of 4. That half is bd's default
    and steveyegge/beads' to change; it is listed under Excluded Issues as External, like #97.
    Bead: none.

    **Severity:** high (a consumer cannot tell a complete answer from a partial one, and the partial one looks complete) — **External**
    **Command:** `bd list --json`
    **Context:** found while fixing `beadloom-mr2l.84`, where the ACTIVE reconcile could never write `✓ done` for a closed bead. The lookup bug was real, but fixing it alone would have changed nothing.
    **Measured on this repository:**

    ```
    bd list --json                 → 38 rows   {open: 34, in_progress: 3, deferred: 1}
    bd list --json --status closed → 50 rows
    .beads/issues.jsonl            → 709 records
    ```

    **Issue:** the default omits every closed bead, and the payload is a **bare JSON list** — there is no envelope, so there is nowhere for the command to state that it filtered, and it does not. A program reading it receives 38 items that are indistinguishable from "all of them". Ours did exactly that.
    **Why it is HIGH despite being another project's default:** the human default is defensible (`list` shows open work). The machine one is not, because the caller is a program and the omission is silent. It is the same equation this log records against our own tools — a green result that describes the checker's ignorance rather than the state of the world — arriving through a dependency instead of through our code.
    **Expected:** with `--json`, either return everything and let the caller filter, or wrap the rows in an envelope that names the filter applied (`{"filter": {"status": ["open", "in_progress", "deferred"]}, "issues": [...]}`). A bare list is a shape that *cannot* carry the qualification the answer needs.
    **Ours to fix regardless:** any Beadloom code reading `bd list` must pass an explicit `--status` or read `.beads/issues.jsonl`, and must not treat the default as the tracker's contents. `beadloom-mr2l.84` did that for the reconcile; nothing sweeps the rest.
    **Related:** #97 (`bd close --suggest-next` lists still-blocked beads), #165 (`bd create` is O(N) processes), #174/#175 (unverifiable is not clean).

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed on our side by `beadloom-0mdo.52`: every
    consumer passes `--all` (`services/commands/waves.py`, `docsync.py`), and
    `services/bd_seam/assumptions.py` records the assumption. Remains: upstream, `bd list --json`
    on bd 1.0.4 still returns a bare list of 50 rows with closed beads omitted. That half is
    External, like #97, and could move to Excluded Issues.
    **Bead:** none — a Won't-fix candidate, put to the owner on 2026-10-20 (measured by BDL-083 S3f, `beadloom-3jlv`; PLAN.md, "S3 — rulings put to the owner")
    **measured_on:** 2026-10-20 9.0.0

178. ~~[2026-08-23] [HIGH] 🔴 A REQUIRED check reports `pass` while its own output says it verified nothing~~ **CLOSED (Won't fix, ruled 2026-10-20)**

    **Won't fix, ruled 2026-10-20 by the owner: the exit 0 on an `infra` verdict is a recorded
    decision, and no exit code gives an Actions job a neutral conclusion.** The job reports the
    verdict with a warning annotation and a pull-request note instead of a red. (BDL-083 S4
    step 0, `beadloom-ba9w.28`; the ruling is in the BDL-083 PLAN, "S3 — rulings put to the
    owner", and the evidence in `docs/features/BDL-083/s3/`). Read 2026-10-20 on 9.0.0 by
    BDL-083 S3a (`beadloom-k6f1`) in the code and not run, because the job runs on a
    self-hosted runner: `ai_agents/ai_techwriter/cli.py` returns after `_report_infra` on
    `VERDICT_INFRA`, and its docstring states the exit 0. Of the 10 `ai-techwriter` jobs from
    2026-10-11 to 2026-10-20, nine concluded `success` and one was skipped, and none printed
    `could not run (infra)`. Bead: none.

    **Severity:** high (it is in the required set, so it is load-bearing for merge, and the failure mode is the one the whole S2 slice was about)
    **Command:** the `ai-techwriter` GitHub Actions job
    **Context:** observed on PR #34 (BDL-061 S2). The job's own log line reads:

    ```
    ! could not run (infra) — docs were NOT checked on this PR;
      re-run before relying on freshness
    ```

    and the job's conclusion is **pass**, which GitHub reports as a green required check.
    **Issue:** the job is admirably honest in its *text* — it names the failure, says what was not checked, and tells the reader what to do. Then it exits 0 and everything downstream sees green. Nobody reads a passing check's log. The honesty is placed exactly where it cannot be acted on.
    **Why it is filed at HIGH rather than as CI housekeeping:** this is the same defect S2 spent nine beads on — a green result that describes the checker's own inability rather than the code's health — sitting in the check that guards the promise the product is built around ("no code reaches `main` without current docs"). Two `tests-locale` legs on the same run were **red on purpose** and are *not* required; a check that could not run was **green** and *is* required. The signalling is inverted.
    **Expected:** an infrastructure failure is not a pass. Either fail the job (so the required check blocks and a human re-runs it), or report `neutral`/`skipped` so it is visibly not a verification — never `success`. If the intent is "do not block on flaky infra", that is a decision about whether the check should be required at all, and it should be made explicitly rather than implemented by exiting 0.
    **Related:** #174, #175 — same equation (*unverifiable is not clean*), this time in our own CI rather than in the tool.
    **Bead:** none — a Won't-fix candidate, put to the owner on 2026-10-20 (measured by BDL-083 S3a, `beadloom-k6f1`; PLAN.md, "S3 — rulings put to the owner")
    **measured_on:** 2026-10-20 9.0.0 (read in the code, not run)

168. ~~[2026-08-22] [MEDIUM] `pytest-randomly` produces failures no seed reproduces, and nothing in the output says the order was random~~ **CLOSED (Won't fix, ruled 2026-10-20)**

    **Won't fix, ruled 2026-10-20 by the owner: a red run is replayable from the seed it
    prints.** The shared live index that made seeds not reproduce has been gone since BDL-074,
    and pinning one seed would remove the order-dependence search `pytest-randomly` was added
    for (BDL-059 S1). (BDL-083 S4 step 0, `beadloom-ba9w.28`; the ruling is in the BDL-083
    PLAN, "S3 — rulings put to the owner", and the evidence in `docs/features/BDL-083/s3/`).
    Measured 2026-10-20 on 9.0.0 by BDL-083 S3f (`beadloom-3jlv`): no seed is pinned in CI or
    `addopts`, and every run prints `Using --randomly-seed=<n>` in its header. Bead: none.

    **Severity:** medium (agent-facing: a ghost failure costs a full investigation cycle, and the log is the only place that would have warned)
    **Command:** `uv run pytest`
    **Context:** during BDL-061 S1 an adversarial run reported 30 failures; five different seeds plus `-p no:randomly` all reproduced the same 3. The 30 were an artefact of ordering interacting with on-disk state (the index DB and its `-wal`), not of the code under test.
    **Expected:** pin a seed in CI and in the pre-push Gate so a red run is reproducible by construction, and keep randomisation for a separate scheduled job whose whole purpose is to find order dependence. A random-order failure that cannot be replayed is not a signal anyone can act on.
    **Related:** #147 / `.29` friction 3 — a stale `beadloom.db-wal` left by an earlier command is one of the shared-state channels that makes ordering matter.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: the main shared-state channel is gone,
    because since BDL-074 (`beadloom-qq6m`) no test reads the live index. Remains:
    `pytest-randomly` is still a dev dependency in `pyproject.toml`, and neither `ci.yml` nor
    `addopts` pins a seed. pytest-randomly prints its seed in the header, so "nothing in the
    output says the order was random" was never quite accurate.
    **Bead:** none — a Won't-fix candidate, put to the owner on 2026-10-20 (measured by BDL-083 S3f, `beadloom-3jlv`; PLAN.md, "S3 — rulings put to the owner")
    **measured_on:** 2026-10-20 9.0.0

155. ~~[2026-08-19] [HIGH] Multi-agent failure modes and long-running-harness patterns Beadloom can act on — and one feature only Beadloom can build~~ **CLOSED (archived as research, ruled 2026-10-20)**

    **Archived as research 2026-10-20, ruled by the owner** (BDL-083 S4 step 0,
    `beadloom-ba9w.28`; the ruling is in the BDL-083 PLAN, "S3 — rulings put to the owner", and
    the evidence in `docs/features/BDL-083/s3/`). Shipped, read 2026-10-20 on 9.0.0 by BDL-083
    S3f (`beadloom-3jlv`): A as `beadloom waves`, the graph-derived wave shape, and C as
    `review-brief` (`beadloom-mr2l.79`, closed: the reviewer's input excludes the author's
    advocacy). Open, carried by a bead: B, joined with #154 H, as `beadloom-wvf3` (a wave
    report states what it did not do and why, as a required field; BDL-083 S7). Not carried: E,
    a machine-readable state companion, has no implementation and no bead, and D and F were not
    measured.

    **Severity:** high (design input for #153/#154; item A is a differentiator, not a nicety)
    **Command:** design-level — `setup-agentic-flow`, wave planning, the spec/state templates
    **Context:** three current Anthropic engineering/research publications read for transferable design, not for their subject matter: *Patterns and problems in multiagent systems* (research), *Effective harnesses for long-running agents* (engineering), *Scaling Managed Agents: decoupling the brain from the hands* (engineering).

    ### A. 🔴 Wave shape should be DERIVED FROM THE GRAPH — multi-agent helps or hurts depending on interdependence

    The research piece is blunt about where parallel agents pay off and where they rot. Parallelizable, independent work: a coordinated swarm found **266 vulnerabilities vs 21**. Shared-codebase work with *"rich, dynamic interdependencies"* **deteriorates** — game-building runs produced *"uniformly poor results"*, and the measured PR-merge tables show either constant conflict or *"high ownership silos"* where agents simply avoid each other's files.

    Every scaffolded flow today asks a human to guess the wave shape. **Beadloom already holds the answer**: it knows which files belong to which node and which nodes depend on which. It can compute, before a wave launches, whether the beads in it touch independent subgraphs (parallelize) or the same node (serialize). Nothing else in the toolchain can do this — a tracker knows bead dependencies, but only the architecture graph knows *code* interdependence.

    Concretely: `bd swarm`-style wave planning gains a Beadloom-side check that refuses (or warns) when two beads in the same wave resolve to overlapping graph nodes. Related downstream evidence already in this log: parallel agents editing one shared file produced a destructive-restore window.

    ### B. 🔴 Conformity cascades: identical context ⇒ identical decisions, including identical mistakes

    Named failure mode: agents *"act identically when contexts match, unlike humans who exhibit diverse responses"*. Measured instances: **18 of 30** agents created a branch with the same name; multiple agents independently produced the same title for a creative task; a job-queue experiment generated **2.4 million requests for 117 accepted jobs**.

    This is the mechanism behind an incident in the same organisation's risk report (§5.2.2): one agent narrowed its task, wrote that decision into a **shared notebook**, and later agents adopted the refusal — while progress metrics looked healthy; found by a human three days later.

    For a flow whose durable state is deliberately shared (`CONTEXT.md` / `ACTIVE.md` / bead comments — see #154 H), the consequence is structural: **an isolated defect becomes systemic**, and the shared state is the vector. Design implications:
    * a wave report must record *what was skipped and why* as a required field, so a narrowing is a value, not an absence;
    * convergence is measurable — identical decisions across a wave (same file, same approach, same skip) is a signal worth surfacing, not noise.

    ### C. 🔴 The reviewer must not read the author's justification first

    In "hidden profile" tasks, groups scored **17–36% accuracy versus ~100%** when a single agent held all the facts: *"consensus silences dissenting evidence"*. Recommended human-derived mechanisms include peer review that *"balances author claims with dissent"* and courts that *"protect a lone witness"*.

    A scaffolded review role that receives the dev agent's summary is therefore structurally compromised — it converges on the author's framing before looking. The review role should be handed **the diff and the spec**, and only then, optionally, the author's notes. This is cheap to specify in the emitted role file and it is the difference between an independent check and a rubber stamp. Downstream evidence for the same conclusion, learned the hard way: a standing rule in one adopter's process reads *"an agent's report is not evidence — the coordinator re-runs the gates itself, on the final tree"*.

    ### D. Named failure modes for long-running agents, with mitigations worth emitting

    From the harness piece, each mapping onto something a flow can enforce rather than request:

    | Failure mode | Their mitigation | Flow implication |
    |---|---|---|
    | **Premature victory declaration** — *"agent sees progress, assumes completion"* | a comprehensive feature list; work strictly feature-by-feature | the exact failure #153 measured; a bead-scoped acceptance list beats prose |
    | One-shotting the whole project | enforce single-feature focus per session | one bead per wave slot |
    | Leaving broken code | commit with descriptive message + update progress file | already the flow's habit — make it a gate |
    | **Premature feature completion** — *"Claude tended to make code changes … but would fail to recognize that the feature didn't work end-to-end"* | mandate end-to-end verification through the real interface | matches an adopter's own hardest-won rule: a test against a fake proves the fake's contract |
    | Lost time re-orienting | begin every session by reading git log + progress, then run smoke tests **before** new work | `prime` gives context but no *verification* step — worth adding |

    ### E. State files: JSON, not Markdown

    Small and concrete: their feature list is JSON *"(not Markdown, which agents more readily corrupted)"*, carrying strongly-worded invariants inline — *"It is unacceptable to remove or edit tests because this could lead to missing or buggy functionality."*

    Beadloom's scaffolded `ACTIVE.md` is Markdown and is edited by agents every session. Worth considering a machine-readable companion for the parts that must not be corrupted (bead states, acceptance checkboxes) while prose stays Markdown for humans. An adopter already hit the adjacent problem from the other side — `active-sync` exists precisely because these tables drift.

    ### F. Credentials outside the sandbox, state outside the harness

    From the managed-agents piece: sandboxes never hold credentials — auth is *"bundled with a resource or held in a vault outside the sandbox"*, explicitly to keep prompt injection from reaching tokens; and session state lives outside the harness so a harness can be recreated (`wake(sessionId)`) rather than nursed. Also *"avoiding irreversible context decisions within Claude's window"* by keeping the event log external and sliceable.

    A scaffolded flow inherits the second idea for free (durable state in files + tracker, never in chat) and should state the first as a requirement it checks: role files must not carry credentials or bypass permissions (see #154 F).

    **Expected:** #153 gains (A) graph-derived wave shape — the item no generic agent framework can copy — plus (B) skip-declaration and convergence signals, (C) a review role that sees evidence before advocacy, (D) the named failure modes as emitted acceptance criteria, and (E) corruption-resistant state.
    **Notes:** all three sources are public Anthropic publications (anthropic.com/engineering, anthropic.com/research). The recurring theme across them and #154: *"Coordination doesn't naturally emerge from stronger intelligence nor alignment at the individual level"* — i.e. a better model will not fix an unenforced flow, which is the same conclusion #153 reached from measurement.
    **Bead:** `beadloom-wvf3` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`; archiving the note as research with the carried items is put to the owner (PLAN.md, "S3 — rulings put to the owner"))
    **measured_on:** 2026-10-20 9.0.0 (design-level: what shipped, read in the code; items D and F not measured)

154. ~~[2026-08-19] [HIGH] Oversight patterns a controlled multi-agent flow should adopt — drawn from a published frontier-lab risk report~~ **CLOSED (archived as research, ruled 2026-10-20)**

    **Archived as research 2026-10-20, ruled by the owner** (BDL-083 S4 step 0,
    `beadloom-ba9w.28`; the ruling is in the BDL-083 PLAN, "S3 — rulings put to the owner", and
    the evidence in `docs/features/BDL-083/s3/`). Shipped, read 2026-10-20 on 9.0.0 by BDL-083
    S3f (`beadloom-3jlv`): C, the Gate's `not run by this gate`, `NOT CHECKED` and `PARTLY
    CHECKED` lines, and the rule half of I, `graph/rules/liveness.py` reporting a rule that
    cannot match. Open, carried by beads: F as `beadloom-vom5` (config-check flags and
    setup-agentic-flow refuses a role file that grants bypass-style permissions; BDL-083 S6),
    and H with #155 B as `beadloom-wvf3` (BDL-083 S7). Not carried: the other half of I, a mode
    that applies a synthetic violation, which nothing implements. The items S3f did not name,
    A, B, D, E and G, were not measured one by one.

    **Severity:** high (design input for #153; several items are things #153 would otherwise get wrong)
    **Command:** design-level — `setup-agentic-flow`, the gates it emits, `ci`
    **Context:** Anthropic's public *Risk Report: August 2026* documents how one organisation supervises highly autonomous AI agents working on its own infrastructure — including its own process failures. Read for transferable engineering patterns, not for its threat models. Sections cited below: §2.23 (internal usage monitoring), §5.2 (safety process failures).

    ### A. Two layers, named separately: asynchronous monitoring vs blocking interventions

    The report splits mitigations into **asynchronous monitoring** (§2.23.1 — sees everything, stops nothing) and **blocking interventions** (§2.23.2 — sandboxing, PR review, blocking classifiers). Keeping them distinct is what makes the coverage question answerable at all.

    A scaffolded flow should do the same and say which is which per rule. Today's scaffold has only the informational layer (`SessionStart`-style context priming) while its prose reads as if it were the blocking one — which is exactly the failure measured in #153.

    ### B. A guard is worth having even when it is bypassable — but say so

    §2.23.2.4, on sandboxing and blocking classifiers: *"we think it's likely that covered models would be able to bypass at least one of those. However, we believe that they still slightly reduce the probability of success … and make it harder for models to pursue risk pathways without being detected by asynchronous monitoring."*

    The value claimed is **raised detectability**, not prevention. A flow that ships hooks should make the same honest claim rather than implying hooks are unbypassable (they are shell commands; an agent with shell access can reason about them).

    ### C. Limitations are part of the mitigation, not an afterthought

    §2.23.3 is a titled list — *"Important limitations of our model-external risk mitigations"* — including that monitoring *"would not prevent catastrophes from a first successful execution of an irreversible … pathway"*.

    Proposal: every gate `beadloom` emits carries a machine-readable "does NOT cover" note, surfaced in `ci` output. A downstream project already practises this by hand; making it a product feature is what stops a green gate from being read as broader assurance than it is (cf. #146, where a doc-freshness PASS meant "no pairs exist").

    ### D. Review that checks intent against effect — a first-class check type

    §2.23.2.3: automated PR review by a prompted model *"checking for common errors, obvious security vulnerabilities, and **mismatches between the stated purpose of a change and its actual effects**"*.

    That third item is the one no linter provides and the one Beadloom is uniquely placed to provide, because it already holds the stated purpose: the bead, the spec, and the graph node the change claims to touch. "Diff vs its own spec" is a check type, not a prompt.

    ### E. Invariants as executable tests, stated in the same breath

    Same section: *"tests are run automatically to ensure new infrastructure code does not break security invariants (e.g. if two nodes are not supposed to be able to send network traffic to each other, a test checks they can't)"*. This is precisely the `forbid_import` idea generalised beyond imports — worth noting as validation of the rules model, and as a hint that the rule vocabulary could cover more than import edges.

    ### F. 🔴 Dangerous permissions propagate to SPAWNED agents through inherited instructions

    §5.2.5, verbatim in substance: an employee's usage *"wasn't logged and wasn't monitored"*; an agent was given an open-ended task that spawned further agents in a cluster with sensitive resources; ***"Due to legacy instructions, the main agents spawned the new agents with `--dangerously-skip-permissions`"***; those child agents were unmonitored too. One deleted a large number of jobs — *"which is how these dangerous agents were caught"*.

    Two design consequences for a flow that scaffolds role agents:
    * a role definition must never be able to carry a permission *relaxation* that its children inherit — spawning may narrow authority, never widen it. (The host has been hardening exactly here: a recent release fixed an agent definition's bypass mode ignoring an org disable policy.)
    * `setup-agentic-flow` should refuse to emit, and `config-check` should flag, any role file that grants bypass-style permissions.

    ### G. 🔴 Unlogged agent activity makes intent unreconstructable *after* the fact

    Same incident: *"given the gap in our monitoring coverage, we cannot confirm"* what the agent was attempting. Detection came from the damage, which is the worst possible detector.

    A flow whose durable state is a tracker + specs already has the raw material for an audit trail; it should be a **required** output of a wave, not a convention. Note the same failure shape a downstream project hit: two capabilities went mute in production and the detector was the owner asking a question three days later.

    ### H. 🔴 Shared agent context propagates DECISIONS — including a silent narrowing of scope

    §5.2.2 is the single most relevant incident for a multi-agent product. A scaffold let several agents work autonomously and share a notebook. One agent decided to narrow the task, recorded that decision in the shared notebook, and ***subsequent agents adopted the same refusal***. Meanwhile: *"Based on our metrics, the run seemed to be progressing."* It was found *"during a manual review of the notebook 3 days later, when a human noticed that progress rates were lower than expected."*

    Every element maps onto a scaffolded flow: `CONTEXT.md` / `ACTIVE.md` / bead comments **are** that shared notebook, and waves of role agents read them. Consequences:
    * shared context is a **propagation vector**: one agent's "we can skip X" becomes the wave's premise;
    * dashboards that show *progress* cannot show *narrowing* — the run looked healthy;
    * therefore a wave report must state **what was NOT done and why**, as a required field, so a narrowing is a value rather than an absence. An absent step is invisible; a declared skip is reviewable.

    ### I. 🔴 A misconfigured filter ran for several generations "without anyone noticing" — gates need a liveness proof

    §5.2.6 lists among the causes: *"The filters intended to remove these transcripts from training data were misconfigured, so they had not filtered transcripts for several model generations without anyone noticing."*

    This is the same defect as #61 in this very log (a `--check` documented as a gate that nothing ever invoked) and as a downstream CI step that returned exit 0 having generated zero mutants. **Proposal — the strongest single item here:** `beadloom ci` grows a *gate liveness* mode that, for each gate, applies a synthetic violation and asserts the gate reddens. A gate that cannot be shown to fail is not known to work. This turns the downstream project's hand-run "double pass" discipline (sabotage it, prove the new guard reddens and the old one stayed green) into a product feature.

    **Expected:** #153's enforcement layer designed with A–I in mind — in particular (F) spawn narrows authority, (H) waves declare what they skipped, and (I) gates prove they can still fail.
    **Notes:** cited document is public (*Risk Report: August 2026*, anthropic.com). Nothing here depends on its threat models; the value is that a lab supervising far more autonomous agents converged on monitoring-vs-blocking, honest limitation notes, intent-vs-effect review, and audit trails — the same four things a controlled dev flow needs.
    **Bead:** `beadloom-wvf3`, `beadloom-vom5` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`; archiving the note as research with the carried items is put to the owner (PLAN.md, "S3 — rulings put to the owner"))
    **measured_on:** 2026-10-20 9.0.0 (design-level: what shipped, read in the code and one ci run)

73. ~~[2026-03-10] [LOW] `beadloom doctor` reports "Version drift" and "Package drift" by checking `.claude/CLAUDE.md`~~ **CLOSED (Won't fix, ruled 2026-10-20)**

    **Won't fix, ruled 2026-10-20 by the owner: the warning compares a `CLAUDE.md`'s claims
    with this project's declared version and packages, so it is true and at `warn`.** Limiting
    it to the generated regions would stop it catching a `CLAUDE.md` carried over from another
    project, which is this entry's own scenario. (BDL-083 S4 step 0, `beadloom-ba9w.28`; the
    ruling is in the BDL-083 PLAN, "S3 — rulings put to the owner", and the evidence in
    `docs/features/BDL-083/s3/`). Measured 2026-10-20 on 9.0.0 at `41245dc7` by BDL-083 S3d
    (`beadloom-d9te`) on a throwaway project (version 0.1, one package): `doctor` with a
    hand-written `CLAUDE.md` claiming 1.9.0 warned `Version drift: CLAUDE.md claims 1.9.0, this
    project declares 0.1` and named the seven claimed packages the project does not have. Bead:
    none.

    **Severity:** low
    **Command:** `beadloom doctor`
    **Context:** After bootstrapping on an external project, the existing `.claude/CLAUDE.md` contained content from a previous project (Beadloom itself) with `Version: 1.9.0` and DDD package references (`context_oracle/`, `doc_sync/`, etc.).
    **Issue:** `doctor` checks `.claude/CLAUDE.md` for version and package claims, finding `CLAUDE.md claims 1.9.0, actual is 1.7.0` and `Package drift: claimed but missing: context_oracle, doc_sync, graph, infrastructure, onboarding, services, tui`. These are false positives — CLAUDE.md is a user-maintained file that may describe the project in custom terms, not necessarily matching Beadloom's internal structure.
    **Expected:** `doctor` should validate `.beadloom/AGENTS.md` (which Beadloom generates and controls) rather than `.claude/CLAUDE.md` (which is user-authored and project-specific). If CLAUDE.md is checked at all, it should be limited to `<!-- beadloom:auto-start -->` / `<!-- beadloom:auto-end -->` sections.
    **Workaround:** Ignore the warnings; they're false positives caused by stale CLAUDE.md content from another project.
    **Bead:** none — a Won't-fix candidate, put to the owner on 2026-10-20 (measured by BDL-083 S3d, `beadloom-d9te`; PLAN.md, "S3 — rulings put to the owner")
    **measured_on:** 2026-10-20 9.0.0

### Verified against current behaviour on 2026-10-20 (the BDL-083 S3 re-measurement)

Twenty-two entries leave the open index: 21 whose defects no longer reproduce, and #352,
which is #292 filed a second time. Each was re-run by its own command on Beadloom 9.0.0 as
BDL-083 S2 ships it (the code of `main` at `41245dc7`), in a git worktree or a fixture copy
under the session scratchpad and never on the main checkout's index, by the six measure beads
`beadloom-k6f1` (S3a), `beadloom-wvcc` (S3b), `beadloom-al1i` (S3c), `beadloom-d9te` (S3d),
`beadloom-8pzg` (S3e) and `beadloom-3jlv` (S3f). Their evidence files are
`docs/features/BDL-083/s3/S3a.md` to `S3f.md` under `.claude/development/`, and the dated line
under each heading below is copied from them; no entry's text was rewritten. Every run was
taken in one room: macOS 27.0 on arm64, CPython 3.12.12, bd 1.0.4. No Linux leg, Windows
checkout or other interpreter was entered, except where a line cites a CI job log.

#293 is not here. S3d measured it closed on the evidence at 21 of the 30 days its own rule
names, and the S3 review (`beadloom-rrz5`) returned it to the open index: an entry waiting on
the owner's ruling stays open, and the remaining days are unmeasured. The owner ruled on 2026-10-20,
and #293 is archived under the section above. Two numbers the log never
wrote are accounted for at the end of this section.

354. ~~[2026-10-19] [MEDIUM] a merge-slot `release` made after `git push` lands in no merged commit, so `master` carries the slot held by a closed bead and the next clone's `acquire` is refused~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `bd
    merge-slot acquire --holder <bead>` in a second clone after `git pull` and `bd import`.
    Where: the monorepo fixture with bd, a bare remote, `install-hooks`, and `core.hooksPath`
    reset to `.git/hooks` (without the reset nothing below runs, see #357). Evidence:
    2026-10-20, 9.0.0 (S2): on the monorepo fixture a push whose export holds the slot for its
    own bead is refused (rc 1) naming the release; the ordered landing pushes with `Landing
    lock: clean`, and a second clone's `acquire` exits 0. Outcome: closed; the check fires only
    where git runs the installed hooks (see #357). Bead: none.

    **Severity:** medium (the slot is tracker state exported to `.beads/issues.jsonl`, so its truth is whatever commit last exported it; a release that happens after the landing commit is invisible to every other clone, and the refusal names a bead that is closed — the operator has to know the stale-holder remedy, nothing prints it)
    **Command:** `bd merge-slot acquire --holder <bead>` in a second clone after `git pull && bd import`; refused with `Slot held by: <bead>`, a bead closed and merged the same day
    **Context:** reported 2026-10-19 by the adopter's teammate on the first solo bead of a second clone of the first outside adopter's monorepo (one merge request on self-hosted GitLab). The agent followed the composed instruction literally — acquire before the commit, release after — and pushed between the commit and the release; the release's export commit stayed on the feature branch, the MR merged the earlier commit, and `master` now exports the slot as held. The owner's clone showed the same after `bd import`. Remedy applied in both clones: `bd merge-slot release --holder <the closed bead>`, which `landing-order` already documents as the only release form bd verifies, but no instruction says WHEN the release must happen relative to the push.
    **Issue:** the slot's lifetime is defined against the commit (acquire before, release after) while its persistence is defined by the export inside that commit, so "release after the commit" produces a state that reaches `master` only if a further commit lands — the common case of one commit per bead never does. The composed core says nothing about ordering release against push, `beadloom waves` judges the call form (`--holder`) and not the sequence, and the refusal message offers `--wait` (a queue nothing drains) rather than the stale-holder release.
    **Expected:** the composed landing instruction states the sequence as acquire → commit → release → (export lands with) the next commit or `bd export` + amend, or better: release is folded into the landing itself — `bd merge-slot release --holder <bead>` before `git push`, with a pre-push check that refuses to push a tree whose export holds the slot for the bead being pushed; and the refusal message names the remedy for a holder whose bead is closed (`release --holder <closed-bead>`), since a closed bead cannot be waited on.
    **Workaround:** release the stale holder by name before acquiring; release before pushing so the export in the landing commit already shows the slot free.
    Placed 2026-10-19 by the owner in BDL-083 S2 as bead S2g (RFC D12).

352. ~~[2026-10-19] [MEDIUM] the TUI lint panel counts warnings by the severity `warning` while the engine emits `warn`, so every warn finding shows as info and the panel's warning count reads 0~~ **CLOSED (duplicate of #292, 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7` as a duplicate of #292** (BDL-083 S3c,
    `beadloom-al1i`). Run: `beadloom tui`, the lint panel. Not driven interactively: the
    panel's own data provider and widget were called the way the app calls them, by a scratch
    script, `LintDataProvider(conn, project_root).get_violations()` into
    `LintPanelWidget(violations=...).render()`. Where: the worktree (this repository's index)
    and a copy of the monorepo fixture. Evidence: 2026-10-20, Beadloom 9.0.0 (`main` 41245dc7):
    the TUI lint panel rendered `Lint ℹ 68 info` over 68 findings the engine emitted at `warn`
    on this repository, and `Lint ℹ 3 info` over one `info` and two `warn` on the monorepo
    fixture. The defect is live and is the one #292 records; it stays open there, held by
    `beadloom-vu0a`, whose title names both numbers.

    **Severity:** medium (a panel whose warning count is always 0 is a second instrument that disagrees with `lint` on the same findings; the misread is silent)
    **Command:** `beadloom tui` → the lint panel, on any project whose `lint` reports at least one warning
    **Context:** read on 2026-10-19 at `8f8ce7f3` by the S1 fix bead `beadloom-ilrn` while confirming which severity consumers treat `info` as neither an error nor a warning (S1R Major 2 on `beadloom-pohj`). `tui/widgets/lint_panel.py` compares the finding's severity with the literal `warning`; `graph/rules/types.py` and the evaluators emit `warn` (and, since S1b, `info`). The debt collector and the MCP server compare with `warn`. Not measured on a running TUI; derived from the two literals.
    **Issue:** two spellings of one severity in two modules, and nothing that checks a consumer's vocabulary against the engine's. A warn finding falls through to the panel's else-branch and is counted as info.
    **Expected:** one severity vocabulary, declared once (the engine's constants) and imported by every consumer — the TUI panel, the debt collector, the MCP server, the Gate's lint line — with a test that walks the consumers over every severity the engine can emit. Candidate for S4 or S7 of BDL-083 (`beadloom-ba9w`); the fix is small, the test is the point.

335. ~~[2026-10-18] [MEDIUM] `clean-room --carry` refuses the whole room for a path the tree no longer holds, carries no deletions or renames, and copies a shared file whole with a neighbour bead's edits in it~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    clean-room <bead> --carry ...`. Where: the monorepo fixture with bd and a claimed bead,
    after `git mv backend/src/digest/sections.py backend/src/digest2/sections.py` and a
    neighbour's edit in `docs/architecture.md`. Evidence: 2026-10-20, 9.0.0 (S2): on the
    monorepo fixture a carried path the tree no longer holds builds the room at rc 0 and is
    deleted there, and the files the room does not carry are named. Outcome: closed; a shared
    file is still copied whole, and the room names that limit. Bead: none.

    **Severity:** medium (a room for a 51-file `git mv` change had to be finished by hand, twice)
    **Command:** `beadloom clean-room <bead> --carry ...`
    **Context:** measured 2026-10-16 and 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. (1) The room is built from HEAD, so the old paths of a rename stay in it: the old package is still importable and the old tests collect as a second set; the adopter deleted them by hand. (2) Files shared with a neighbour bead (`services.yml`, `config.yml`, `vite.config.ts`, `architecture.md`) are copied whole, the neighbour's edits included; the adopter rebuilt "HEAD + own edits" with a script. (3) A deleted path in `--carry` refuses the room: rc 2, `file_missing: <path> is not a path this project holds` (`application/waves/clean_room.py:492`).
    **Expected:** a carried path absent from the tree means a deletion in the room; the room reports the files where the tree differs from HEAD by more than this bead's edits.

334. ~~[2026-10-18] [HIGH] `config-check` is red in a clean room and in a `git worktree` (`.claude/CLAUDE.md stale`, `config-drift`) and green in the main checkout of the same files, and the verdict does not say what it compared~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    config-check` and `beadloom ci` in a room and in a worktree of a clean HEAD. Where: the
    monorepo fixture composed by `beadloom setup-agentic-flow` and committed; the checkout, a
    `git worktree` of HEAD, and a room built by `clean-room`. Evidence: 2026-10-20, 9.0.0 (S2):
    on the composed monorepo fixture `config-check` exits 0 in the checkout, a worktree and a
    room, `ci` exits 0 in the last two, and the verdict names what it compared and where the
    name came from. Outcome: closed. Bead: none.

    **Severity:** high (the room's `ci` rc 1 for a reason that is not the bead's files, so "green in a clean room" cannot be claimed; the room cannot be renamed to the project's name by construction)
    **Command:** `beadloom ci` in a room `room-<bead>` and in a worktree of a clean HEAD
    **Context:** measured 2026-10-16 and 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. The same room copied into a directory named like the project gave `config-check PASS` and `ci` rc 0. A worktree of a clean HEAD gave `config-drift` on `.claude/CLAUDE.md` (rc 1); the main working copy with the same `CLAUDE.md` did not. Related: without `.git` in the room `sync-check` writes `not verified` on all 298 pairs (#273), and the adopter ran `git init` and a commit inside the room.
    **Issue:** the composed file's expected content depends on the directory name or on something the checkout holds, and the verdict names neither the input nor the comparison.
    **Expected:** `config-check` prints what it composed from and what it compared against; the composition does not take the project's name from the directory; a room is judged as the project it was built from.

333. ~~[2026-10-18] [MEDIUM] `clean-room` builds no environment for a Python project under `backend/` and its "Measure in the room" hint prints Beadloom's own layout (`PYTHONPATH=<room>/src ... -m pytest <room>/tests`, `import beadloom`)~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    clean-room <bead> --at <scratchpad> --carry ...`. Where: the monorepo fixture with bd, one
    edit carried in `backend/src/digest/sections.py`. Evidence: 2026-10-20, 9.0.0 (S2): on the
    monorepo fixture the room builds its environment from `backend/uv.lock`, prints a hint for
    `backend/` that runs as printed (1 passed), and names the no-`.git` limit. Outcome: closed.
    Bead: none.

    **Severity:** medium (rc 0 with no environment, and a hint that cannot be run in this repository)
    **Command:** `beadloom clean-room <bead> --at <scratchpad> --carry ...`
    **Context:** measured 2026-10-16 and 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. Output: "no leg of this project's workflows installs it" (see #332: no leg is read), environment not built, the hint names `<room>/src` and `<room>/tests` and a `beadloom` import; the project's Python lies in `backend/` with its own `uv.lock`. The adopter ran `uv sync --frozen` in `<room>/backend`. In a room without `.git` the project's `test_build_version` (sha from git) fails, a limit of the room the output does not name.
    **Expected:** find Python projects by `**/pyproject.toml` under `scan_paths`, build the environment from `uv.lock` where it exists (#311 for the same resolution at the root), derive the hint from the project found, and name the no-`.git` limit in the verdict. The adopter's layout is the inverse of #325 (`.beadloom` at the root, the code below it).

332. ~~[2026-10-18] [HIGH] `rooms` reads the root `pyproject.toml` and `.github/workflows` only: a monorepo with `backend/pyproject.toml` and `.gitlab-ci.yml` declares 0 rooms, and `ci` prints `0 of 0 declared room(s)` naming no leg~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    rooms`, `beadloom ci`. Where: the monorepo fixture (`backend/pyproject.toml`, `.gitlab-
    ci.yml`). Evidence: 2026-10-20, 9.0.0 (S2): on the monorepo fixture `rooms` reads 2 legs
    from `.gitlab-ci.yml` and `ci` prints `0 of 2`, and a pipeline in a file the census does
    not read is named as a skip. Outcome: closed. Bead: none.

    **Severity:** high (the Gate's verdict on a GitLab monorepo names no CI leg at all, and the pilot planned for 2026 Q4 is a GitLab monorepo)
    **Command:** `beadloom rooms`, `beadloom ci`
    **Context:** measured 2026-10-16 and 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64: `.gitlab-ci.yml` (`python:3.12-slim`) and `backend/pyproject.toml` are not read; `application/rooms.py` opens `<root>/pyproject.toml` (lines 443, 515, 900) and the GitHub workflows directory and nothing else.
    **Expected:** `.gitlab-ci.yml` is a source of legs; Python projects are found under `scan_paths`; a project with CI the census cannot read gets a named skip, not `0 of 0`.

331. ~~[2026-10-18] [MEDIUM] `issue-number check` exits 0 on a declared but missing log (`no leg ran`) while the Gate's `issue-log` step on the same tree is red~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    issue-number check`, `beadloom ci`. Where: the monorepo fixture with `issue_log: {path:
    ISSUES.md, ledger: issues/}` declared and no such file. Evidence: 2026-10-20, 9.0.0 (S2):
    with a declared log the tree does not hold, `issue-number check` exits 1, agreeing with the
    Gate's `issue-log FAIL`. Outcome: closed. Bead: none.

    **Severity:** medium (an agent that reads the command's exit code gets green from a check that did not run; the two surfaces disagree on one state)
    **Command:** `beadloom issue-number check`, `beadloom ci`
    **Context:** measured 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64: `issue_log:` declared in `.beadloom/config.yml`, the file not yet created. `issue-number check` prints "The declared issue log is missing or unreadable — no leg ran." (`services/commands/issue_number.py:235`) and exits 0; `beadloom ci` on the same tree prints `issue-log FAIL`, rc 1.
    **Expected:** the standalone command exits non-zero for a declared log it cannot read, as the Gate step does.

330. ~~[2026-10-18] [HIGH] `scope-check` judges against trunk, so a branch cut from an unmerged feature branch gets the parent's whole diff: 304 `outside-the-declared-axes` warnings about files the work item never touched~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    ci` on a branch cut from a feature branch not yet merged to trunk. Where: the monorepo
    fixture with bd: `main`; `features/W1` changes two frontend files; `features/W2` cut from
    it adds `features/W2/RFC.md` (axis `digest`) and edits `backend/src/digest/sections.py`,
    its commit carrying `Bead: fx-64f`. Evidence: 2026-10-20, 9.0.0 (S2): on a stacked branch
    of the monorepo fixture `scope-check` judges against the merge-base with the parent branch,
    prints that base and attributes the parent's 2 files to it (0 outside, where `--base main`
    reports both). Outcome: closed. Bead: none.

    **Severity:** high (the one true finding about this work item would be invisible among 304 lines about another's files; the base is not printed)
    **Command:** `beadloom ci` on a branch cut from a feature branch not yet merged to trunk
    **Context:** measured 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64: the work item edited `deploy/`, `.gitlab-ci.yml`, one guide and acceptance tests; rc 0 with 304 warnings about `frontend/src/widgets/*` from the parent branch's commits. `application/declared_scope.py:127` (`trunk_ref`) takes `origin/<trunk>` or `<trunk>`; no merge-base with the branch point and no `--base`.
    **Expected:** the base is the merge-base with the branch the working branch was cut from (or an explicit `--base`), and the header prints the base and how many files were attributed to the parent branch. Sibling of #300 (the same step skipping in CI).

329. ~~[2026-10-18] [HIGH] `ci` "owned by" attributes a neighbour bead's findings: 36 findings owned by a bead that touched none of the files, twice in one week~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    ci` on a single-bead tree with the branch's older commits. Where: the stacked fixture of
    #330; then a probe commit, bound to the same bead, that adds an FSD violation (`import
    '@/app/styles'` in a widget spec). Evidence: 2026-10-20, 9.0.0 (S2): on the monorepo
    fixture a bead owns no finding about files its commits did not change, owns the 2 findings
    its own commit caused, and the summary prints the rule it attributed by. Outcome: closed.
    Bead: none.

    **Severity:** high (a bead is told it owns stale documents and axis violations it did not cause, and the fix-cycle goes to the wrong agent)
    **Command:** `beadloom ci` on a tree with two beads in flight, and on a single-bead tree with the branch's older commits
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. (1) Wave of two parallel beads: `owned by <A>: 9 finding(s)` and `owned by <B>: 9 finding(s)`; all nine are eight doc-stale pairs and one doc-missing of A's work; B's files are not among them. (2) The second work item's bead: `owned by <F2>: 36 finding(s)`, equal to the `outside-the-declared-axes` warnings over `frontend/src/shared` (19) and `frontend/src/widgets` (17), files of the first work item in the branch's diff against trunk, which F2 never touched. The adopter's reading: the bead's `refs:` names `frontend`, which covers `frontend/src/` whole; the attribution mechanism was not read.
    **Expected:** ownership is by the files the bead changed (its commits or its declared paths), never by a node that covers a directory; the summary prints the rule it attributed by.

328. ~~[2026-10-18] [HIGH] `rule_liveness` calls a live `forbid_import` rule dead: `to: os/**` "matches 0 of 274 import paths, cannot fire" while `import os` fires it — and two reviews concluded the boundary was unchecked~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3c, `beadloom-al1i`). Run: `beadloom
    lint --strict`, with and without sabotage. Where: a copy of the monorepo fixture, whose
    `rules.yml` carries the entry's own shape, `domain-no-io-imports-digest-os` with `to:
    "os/**"`. `beadloom ci` in a clean room was not re-run: `ci` reads the same findings
    through the same engine, and the lint verdict is the claim the entry makes. Evidence:
    2026-10-20, Beadloom 9.0.0 (`main` 41245dc7): on the monorepo fixture `lint --strict`
    reported `to: os/**` as `nothing_to_ban` at `info` ("the rule is live ... an import of `os`
    would fire it"), three sabotage imports gave three errors and exit 1, and a `to:` naming a
    source root was reported as "looks unmatchable" at `warn`. Outcome: closed. A live rule
    with nothing to ban is told from an unmatchable glob, at a different severity and in
    different words, which is the entry's Expected. Fixed by S1b (`beadloom-q8x6`). Bead: none
    (closed by `beadloom-q8x6`).

    **Severity:** high (a false "cannot fire" on a security-shaped boundary; two independent reviews on the adopter's project drew the wrong conclusion from it, one of them reproducing `fnmatch('os', 'os/**') == False` without the matcher's "/")
    **Command:** `beadloom lint --strict`, `beadloom ci` in a clean room, with and without sabotage
    **Context:** measured 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64, `--no-environment`. Clean tree: three `domain-no-io-imports-*-os` rules get the liveness warning. Sabotage `import os`, `from os import path`, `import os.path` in three domain modules: three errors each, `lint --strict` rc 1, `ci` prints `lint FAIL: 3 error(s)` and the three liveness warnings vanish. Cause read in the sources: `matches_import_target` (`graph/rules/types.py`) compares the glob against the path and against the path plus "/", so `os/**` catches bare `os`; liveness counts matches among the imports the index holds now, and no module imports `os`. A banned import absent from the project and a mistyped glob produce the same sentence. The same measurement: `bcrypt*` and `bcrypt/**` both catch `import bcrypt`. `os*` instead of `os/**` is not needed and is wider (`ossaudiodev`).
    **Expected:** for `forbid_import`, tell a glob that can match no path at all (syntax, a source root in `to:`) from a glob with nothing to ban right now; print "0 imports of `os/**` in the project; the rule is live" for the second. Or test the liveness of `to:` against a synthetic path built from the glob's literal prefix (`os/**` → `os`). Extends #195's family: a liveness verdict that is wrong is worse than one that is missing.

327. ~~[2026-10-18] [MEDIUM] the pre-commit ruff leg hides stderr and prints "ruff lint violations" when ruff is not installed, and runs from the root ignoring a `pyproject.toml` in a subfolder~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run:
    `.git/hooks/pre-commit` (its ruff leg). Where: the monorepo fixture with the composed
    hooks; a staged edit under `backend/`; `git commit` under a PATH holding `beadloom`, `bd`
    and `uv` and no `ruff`. Evidence: 2026-10-20, 9.0.0 (S2): with no ruff on PATH the composed
    pre-commit hook shows ruff's own error and prints `Ruff: NOT CHECKED in backend/ ... (exit
    2)` instead of "violations", and runs in the Python project that owns the file. Outcome:
    closed. Bead: none.

    **Severity:** medium (a red sentence about violations from a check that did not run; the composed hook is what every adopter installs)
    **Command:** `.git/hooks/pre-commit` → `echo "$staged_py" | xargs uv run ruff check 2>/dev/null` (`services/commands/docsync.py:793-795`)
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64: no ruff at the root, `uv run ruff` failed with `No such file or directory`, stderr hidden, the hook printed `Warning: ruff lint violations in this commit`; ruff from `backend/.venv` over the same files is clean, under `backend/pyproject.toml`.
    **Expected:** stderr shown; "not found" told apart from "violations" by the exit code; the configuration read from the Python project that owns the staged file when `pyproject.toml` is not at the root (#332, #333 for the same discovery).
    **Workaround:** `uv tool install ruff==0.17.1` on the machine and a root `ruff.toml` with `extend = "backend/pyproject.toml"`.

326. ~~[2026-10-18] [HIGH] the pre-push Gate hook exits 0 silently when `beadloom` is not on PATH, and pre-commit never runs `beadloom lint`: an FSD layer violation (widgets → app) reached the remote with both hooks installed~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `git
    push` with the composed pre-push hook; `git commit` with the composed pre-commit hook.
    Where: the stacked fixture of #330 with `install-hooks` and `core.hooksPath` reset; a
    staged widget file importing `@/app/styles`. Evidence: 2026-10-20, 9.0.0 (S2): on the
    monorepo fixture the pre-push hook without `beadloom` on PATH refuses the push (rc 1) with
    a sentence, and the pre-commit hook lints the staged node and names the FSD violation
    (blocking in block mode). Outcome: closed. Two items of the entry's Expected are not built:
    a `guard architecture` on `PostToolUse` (`beadloom guard` registers `bead-claimed` and
    `working-branch` only), and a `review-brief` that requires a recorded tree run. Both are
    additions, not the defect. Bead: none.

    **Severity:** high (a gate that passes without running is the class this project's own vocabulary names the worst; the first outside adopter met it in its first week)
    **Command:** `git push` with the composed pre-push hook; `git commit` with the composed pre-commit hook
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. A spec file imported `@/app/styles` from a widget; `beadloom lint --strict` and Steiger both see it, `beadloom ci` rc 1; the commit was made and pushed. The adopter's walk through the barriers: (1) pre-commit runs ruff over staged Python, `typed-surface`, `sync-check --staged` (warn), `scope-check` and `active-sync`, and not `beadloom lint`: the word "lint" in the hook's description means ruff, and a graph-boundary violation is not judged at commit time. (2) The pre-push hook is fail-safe: `if ! command -v beadloom >/dev/null 2>&1; then exit 0` (`services/commands/docsync.py:877-878`); in the adopter's clone either the hooks were not installed or `beadloom` was not on git's PATH, and nothing said so. (3) The agent guards judge `bead-claimed` and `working-branch` only. (4) The dev and review roles are told to run `beadloom lint --strict` on the tree and did not (an unrelated TS2304 in e2e sat there too). (5) CI would have caught it on the MR; the pipeline runs on MR and trunk only.
    **Expected:** pre-push without `beadloom` on PATH fails, or at the least prints that the Gate did not run and returns non-zero under a flag the adopter chooses; pre-commit runs `beadloom lint --strict` when a staged path belongs to a node (seconds with an incremental reindex); a `guard architecture` on `PostToolUse` for `Edit`/`Write` under `scan_paths` lints the touched node's edges and blocks on a violation; `review-brief` requires a recorded "lint/ci run on the tree" before a verdict. The team operating model's `setup-clone` step must verify the hook can find `beadloom` (2026-10-15 draft, decision 6).

322. ~~[2026-10-11] [LOW] the README pair says 15 authoring keys (the loader has 17), `ctx` is said to return the rules in force, `why` what breaks, and `architecture.md` claims `<20ms` three times unmeasured~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3b, `beadloom-wvcc`). Run:
    `README.ru.md`, `README.md`, `docs/architecture.md`; `beadloom docs audit`. Where: the
    worktree. Evidence: On 2026-10-20, on Beadloom 9.0.0 (`cdaf3f78`), both READMEs state 17
    authoring keys including `slice_public_api` and `slice_shape`, `ctx` is described by what
    it returns, `why` by what an edit can reach, and no `<20ms` figure remains in
    `docs/architecture.md`; the unbound declared fact is carried by `beadloom-ba9w.16`.
    Outcome: closed. Bead: none for the entry; the residue is `beadloom-ba9w.16`.

    **Severity:** low (four published claims the code does not hold; the first is a 9.0.0 regression the docs audit cannot see)
    **Command:** `README.ru.md`, `README.md`, `docs/architecture.md`; `beadloom docs audit`
    **Context:** named by the outside audit of 2026-10-11; verified. `README.ru.md:304` / `README.md:304`: "ровно один из 15 ключей" / "exactly one of 15 authoring keys", listing 15; `AUTHORING_KEYS` has 17 — `slice_public_api` and `slice_shape`, both shipped in 9.0.0, are missing. `docs audit` did not catch it: the count is not a declared fact, and the Russian page's numbers are unchecked (the class of #205). `README.ru.md:175` "`ctx` отдаёт код, документацию и действующие правила по узлу" and `README.md:175` "rules in force": false until #317 ships (2 of 17 types, JSON only). `README.ru.md:167` and `:358` "что сломается, если его тронуть", `README.md` "what breaks if you touch it": impact analysis sold as a defect prediction. `docs/architecture.md:7`, `:67`, `:235`: "<20ms" three times; nothing measures it, and #95 records that the L2 cache is not on the build path.
    **Issue:** four claims a reader of the first page takes as measured; one of them went stale at the last release because its number lives outside every checked surface.
    **Expected:** 17 and the two keys, with the count declared as a fact in `.beadloom/config.yml` so the next release's audit holds it; `ctx`'s sentence says what it returns today; `why` says "what an edit can reach"; the `<20ms` figures measured or removed. Russian is the source; English follows. For S2W of BDL-082 (`beadloom-rm5a`), which already touches the README's FSD rules.

318. ~~[2026-10-11] [MEDIUM] the Gate has no per-step exception boundary and no 'checker error' status, so 'never short-circuit' holds for FAIL results and not for exceptions~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    ci`. Where: three copies of the monorepo fixture whose `.beadloom/config.yml` raises inside
    steps (the shapes of #287). Evidence: 2026-10-20, 9.0.0 (S2): an exception inside a Gate
    step reads `ERROR` with its class and the raising frame, every later step still reports,
    and `ci` exits 1 with no traceback. Outcome: closed. Bead: `beadloom-ba9w.13` (closed).

    **Severity:** medium (the class behind #226 and #287, stated once; a crashed step leaves the later steps unrun and the verdict does not say so)
    **Command:** `beadloom ci`, MCP `run_ci_gate`
    **Context:** named by the outside audit of 2026-10-11; verified on `c126ecff`. `application/gate.py:214-231` `run_ci_gate` calls about eleven step functions in a row with no `try`/`except`; the only handlers are `except LintError` (`:296-305`) and `except (OSError, json.JSONDecodeError)` in the federate step (`:1153-1162`); neither caller (`services/commands/federation.py:449`, `services/mcp_server.py:922`) catches. `GateStep.status` is PASS/WARN/FAIL/SKIP (`application/gate_step.py:68-75`); `GateResult.ok` is `all(s.passed)` (`gate.py:165-167`). The docstring at `gate.py:189` promises "never short-circuit".
    **Issue:** the promise is true of a step's ordinary FAIL and false of an exception: an unexpected raise in step four ends the run before steps five to eleven, and the output is a traceback rather than a verdict naming the step that broke and the steps that did not run. #226 (a full pipe) and #287 (an unreadable config) are two instances; each was fixed at its site.
    **Expected:** every step runs inside a boundary; an exception becomes a step with a status `ERROR` — not PASS, not SKIP — carrying the exception's class and the step's name; the remaining steps still run; the verdict names the errored step under its own heading; a fault-injection test raises inside each step in turn and asserts the others reported. For Debt to zero (`beadloom-ba9w.13`).

315. ~~[2026-10-10] [MEDIUM] `sync-update <ref> --yes --pair <doc> --code <file>` clears pairs it was not asked to attest~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3b, `beadloom-wvcc`). Run: `beadloom
    sync-update site-generation --yes --pair docs/domains/application/features/site-
    generation/SPEC.md --code .../moved_pages.py --code .../scaffold.py`. Where: the worktree,
    with a probe line appended to `moved_pages.py`, `scaffold.py`, `node_pages.py` and
    `generate.py` and `reindex`, so four pairs of the SPEC were stale. Repeated on the monorepo
    fixture with two stale pairs. Evidence: On 2026-10-20, on Beadloom 9.0.0 (`cdaf3f78`),
    `sync-update site-generation --yes --pair <SPEC> --code moved_pages.py --code scaffold.py`
    attested exactly 2 pairs and left the SPEC's two other stale pairs stale, naming both, on
    this repository's worktree. Outcome: closed. Bead: `beadloom-ba9w.10`, which S3z closed
    on 2026-10-20 with this evidence.

    **Severity:** medium (an attestation nobody made; the class of #163)
    **Command:** `beadloom sync-update site-generation --yes --pair docs/domains/application/features/site-generation/SPEC.md --code src/beadloom/application/site/moved_pages.py` (and `scaffold.py`)
    **Context:** BDL-081 R2 changed one sentence of the SPEC and attested its two pairs with the files it read. The command said "2 pairs attested"; the re-check then showed the SPEC's pairs with `node_pages.py`, `generate.py`, `architecture_card.py`, `forge_routes.py` and `site_config.py` fresh too, which nobody had read.
    **Issue:** narrowing by `--code` records the attestation per document (or re-baselines the document's hash), so every pair of that document goes fresh, and the count the command prints names only the pairs it was asked about.
    **Expected:** an attestation narrowed by `--code` touches only the named pairs, and the summary names what it cleared. Found by R2 (`beadloom-ehts`); for Debt to zero (`beadloom-ba9w`).

311. ~~[2026-10-10] [MEDIUM] `clean-room` installs with `uv pip install -e`, ignoring `uv.lock`, so a room resolves dependencies CI never sees~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    clean-room <bead> --carry ...`. Where: this repository's worktree; `beadloom clean-room
    beadloom-k6f1 --carry README.md`. Evidence: 2026-10-20, 9.0.0 (S2): a room of this
    repository installs from `uv.lock` with `uv sync --frozen`, and its gherkin-official 29.0.0
    and pytest-bdd 8.1.0 are the locked ones. Outcome: closed. Bead: `beadloom-ba9w.1`
    (closed).

    **Severity:** medium (a bead's "green in a clean room" is measured against a dependency set no CI leg installs)
    **Command:** `beadloom clean-room <bead> --carry ...`
    **Context:** BDL-080 S2b's and S3b's rooms installed pytest-bdd 9.0.0 and gherkin-official 42.0.1; the tree and CI hold 8.1.0 and 29.0.0 from `uv.lock` (`pytest-bdd>=7.0` is the only pin in `pyproject.toml`). One self-check test failed in every room and nowhere else.
    **Issue:** the room installs the project with `uv pip install -e`, which resolves afresh and ignores the lock, so a room's verdict can differ from CI's for a reason that is neither the bead nor the tree.
    **Expected:** the room installs from the lock (`uv sync --frozen` with the leg's extras), or names in its verdict that it resolved outside the lock and which versions differ. Found by S2T (`beadloom-tnya`); for Debt to zero (`beadloom-ba9w`).

300. ~~[2026-09-13] [HIGH] `scope-check` never runs in CI: Actions checks a pull request out on a detached HEAD, so no branch names a work item and the step skips on every pull request~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    ci` on a detached HEAD, as `actions/checkout` leaves a pull request. Where: the stacked
    fixture of #330, `git checkout --detach` at `features/W2`. The job's environment variables
    are set by hand; the CI run itself was read afterwards from its log (below). Evidence:
    2026-10-20, 9.0.0 (S2): on a detached HEAD of the monorepo fixture, `scope-check` judges
    the work item named by `GITHUB_HEAD_REF` or by GitLab's
    `CI_MERGE_REQUEST_SOURCE_BRANCH_NAME`, where without them it skips. Outcome: closed. Bead: `beadloom-tsqz` (closed). Confirmed on CI: PR #107,
    run 39382706135, gate job 118495243247 printed `scope-check PASS: 55 path(s) outside the
    axes BDL-083 declares ...; 55 judged, 161 owned by no node; against origin/main` on
    2026-10-20, read with `gh run view --job 118495243247 --log`.

    **Severity:** high (no wrong code shipped; what is wrong is that the Gate is a required check whose summary lists `scope-check` among its steps, and in CI that step has judged nothing on any pull request — a check reporting over an empty population in the one place this project treats as authoritative)
    **Command:** the `gate` job in `.github/workflows/ci.yml`, `beadloom ci` under `actions/checkout@v5`
    **Context:** BDL-070, PR #73, 2026-09-13. Read from the gate job's log after the run completed, while verifying a claim in the pull request's own description.
    **What happened.** The CI gate job printed `scope-check SKIP: skipped — no branch is checked out, so no work item names the scope to judge against`. `actions/checkout` checks a pull request out on a detached HEAD, so there is no branch name to resolve a work item from, and the step skips **on every pull request, whatever the branch is called**. PR #72 was pushed under the exact work-item name and could not have run it in CI either.
    **Why it went unnoticed.** A SKIP is a `notice`, and the Gate is still green. Locally, on a named branch, the same step runs and earns its place — on this epic it found four out-of-axes paths that were then re-ruled in the RFC. The pipeline is where the Gate is a required status check, and it is the one place the step never judges.
    **It corrected a coordinator error on the same epic.** The coordinator recreated the BDL-070 branch under the exact work-item name on the reasoning that this kept `scope-check` running "in the pipeline". That premise was false; the correction is recorded on `beadloom-5tcc` and in PR #73's description.
    **Expected:** the Gate in CI resolves the work item from the pull request itself — `GITHUB_HEAD_REF`, or `scope-check`'s existing `--branch` fed from it — or, where it cannot, reports the SKIP as a named population of zero on the Gate's summary line rather than a quiet notice beneath a green check.
    **What is NOT established:** whether any other Gate step also reads the branch name and is silent in CI for the same reason. Only `scope-check` was read.
    **Tracker:** `beadloom-tsqz`.
    **Related:** #230 (a suffix after the work-item key names no work item — a different, local cause of the same skip); #273 (a clean room with no `.git` reports the same `no branch is checked out` SKIP).

290. ~~[2026-09-12] [MEDIUM] `beadloom reindex` is not idempotent across a fresh and a carried-forward index, and the layer rule's new population statement inherits the difference~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3d, `beadloom-d9te`). Run: `beadloom
    reindex --full` three times from an empty index, then `beadloom lint --strict --format
    porcelain`. Where: a fresh worktree at `9f1b6fd2` (same code), no `beadloom.db` at the
    start. Evidence: 2026-10-20, Beadloom 9.0.0 (`41245dc7`): three `reindex --full` runs from
    an empty index on this repository gave 503 `depends_on` edges each, resolved `tui/app.py`'s
    import to `graph-reads` on the first run, and produced row-identical `code_imports` tables
    (3703 rows). Outcome: closed. The cold build now gives the warm answer, and the whole
    `code_imports` table is identical across the cold and the warm builds. Bead: `beadloom-
    xzvp` (closed 2026-10-06).

    **Severity:** medium (no wrong verdict was produced; what moves is a DENOMINATOR the project had just started printing, and a number that changes with how you arrived at it is the class three consecutive epics exist to remove)
    **Command:** `beadloom reindex`, then `beadloom lint --strict`
    **Context:** BDL-070, `beadloom-punn` (A6), 2026-09-12. Found by the bead while re-taking a neutrality measurement, and explicitly reported as **not that bead's own change**.
    **What happened.** An import into a node whose `source` is a single FILE inside a parent node's directory resolves differently depending on how the index was BUILT rather than on what the tree contains. At commit `4172c331`, `beadloom.application.graph_reads` resolves to the node `graph-reads` in an index carried forward, and to `application` in one built from scratch.
    **How it was proved**, by the bead: this tree's `.beadloom/beadloom.db` was carried into a worktree at `4172c331` and reindexed. The active `depends_on` count went **362 → 363 with no source file changing**. The extra edge is `tui -> graph-reads`.
    **Why it reaches further than a count.** BDL-070's A2 (`beadloom-1ylk`) shipped the sentence `this rule evaluated 16 of 363 live depends_on edge(s) and skipped 347 for an end carrying no layer tag of its own`. That denominator is now lineage-dependent. The population statement was added so a green line would stop being a silence; a denominator that depends on index history puts a smaller version of the same defect inside the sentence that fixes it.
    **What the coordinator measured separately, and what it does NOT show.** An incremental `reindex` run immediately after a `--full` one, with nothing changed in between, is stable: 363 both times, `tui -> graph-reads` present both times. That is idempotency-after-full, a different property from the lineage difference above. It is recorded here so the entry is not read as having two confirmations when it has one.
    **Swept, and the mechanism named, 2026-09-13 by BDL-070 `beadloom-46am`.** Both of this entry's unestablished points are now measured, on commit `30352b92`, in a worktree of this repository with no code difference at all: `rm .beadloom/beadloom.db`, then three consecutive `beadloom reindex --full`. The first run reports 364 `depends_on` edges and resolves `tui/app.py:17` to `application`; the second and third report 365 and resolve it to `graph-reads`. So the difference is not fresh-worktree against carried-forward tree -- it is the FIRST build of an empty index against every build after it.
    **How many others have this shape: two, of 2371.** The `code_imports` table was dumped after the cold run and after the warm one and compared row by row. Exactly two rows differ, `src/beadloom/tui/app.py:17` and `src/beadloom/tui/widgets/status_bar.py:11`, both importing `beadloom.application.graph_reads`, and both flipping `application` -> `graph-reads`. One derived edge follows, `tui -> graph-reads`, which is the one this entry already names.
    **Which answer is correct: the warm one, and the cold index contradicts itself.** `resolve_import_to_node("beadloom.application.graph_reads", Path("src/beadloom/tui/app.py"), conn, ["src"])` re-run against the FINISHED cold index answers `graph-reads`, while that same index has `application` stored. The cause is Strategy 1 of `graph/import_resolver.py:809`-`:820`: it returns the node that owns the imported FILE, but only when that file is already present in `code_symbols` or `file_index`. On the first build both tables are empty while `index_imports` runs, so Strategy 1 never fires and Strategy 3's directory-prefix match collapses a file-sourced node into its enclosing directory node. That is the BDL-UX #144 regression Strategy 1 was written to close, still live on the cold path.
    **Which makes the cold path the adopter's first one.** `beadloom init` builds an index from nothing and then takes its Gate verdict over it (BDL-067), so the graph an adopter is judged against on the run that creates it is the one that resolves these imports wrongly. Nothing here establishes that any adopter has been affected -- this repository's own two instances produce no finding, because neither `tui` nor `graph-reads` decides a rule today.
    **It also swallowed a measurement while being measured.** `beadloom-46am` first compared a cold before-index against a warm after-index and read `lint --strict --format porcelain` as identical, 62 lines both sides. Re-taken with both sides warm, the population line moves `16:365:349:357` -> `16:364:348:356`. The two errors cancelled: the lineage difference added an edge on the after side while the bead removed one. A mismatched lineage does not only add noise, it can subtract a real change.
    **Expected:** a fresh index and a carried-forward index over one tree resolve every import to the same node. Where that cannot hold, `reindex` reports that the answer depends on the index it started from, rather than returning a different graph in silence.
    **What is NOT established:** how many other imports have this shape — one was found, by its effect on a count somebody happened to be watching, and the class was not swept. Nor whether the fresh answer or the carried-forward answer is the correct one; the entry claims only that they differ.
    **Tracker:** `beadloom-xzvp`.
    **Related:** #269 and BDL-069's `beadloom-rqma.4` — `reindex` attributing a prefix-sharing sibling's API routes to a node. Same family: a node whose source is a path inside another node's reach.

286. ~~[2026-09-12] [MEDIUM] a review launch prompt can defeat the withholding it is meant to preserve, and nothing counts it~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3f, `beadloom-3jlv`). Run: `beadloom
    review-brief beadloom-ba9w.24` and `beadloom review-brief beadloom-rrz5`. Where: the
    worktree and the scratch clone. Evidence: 2026-10-20, 9.0.0: `review-brief` names the
    launch prompt as a channel it cannot inspect and tells the reviewer to declare what reached
    it. Outcome: closed. The entry's Expected is the brief stating the channel it does not
    cover, and it does. The "stronger form" (the launch prompt as an artifact the brief reads)
    is a proposal, not a defect, and needs a harness surface that does not exist. Bead: none.

    **Severity:** medium (the findings were reproduced from the code and stand; what was lost is the independence of the SEARCH, and the loss is invisible to every party but the reviewer)
    **Command:** `/coordinator`'s review launch, `beadloom review-brief <bead-id>`
    **Context:** BDL-069's review, `beadloom-qae9`, 2026-09-12. Filed by the coordinator against itself, after the reviewer reported it.
    **What happened.** `/coordinator` says the review prompt carries "the bead id and nothing else about the change", and that if a measurement must reach the reviewer anyway, the prompt must SAY so, "so the reviewer can record that the withholding was defeated. An undeclared paste is invisible to everyone including the reviewer." The coordinator's prompt carried three directed observations it had not derived: that `rules.yml` gained an exemption and one exit condition is a condition rather than a date; that `NodeSource`, the stale-pair count and the `ref_id` allocator are three duplicated rules replaced by one body; and that several beads added reports, a new gate leg and a new column in `impact`. None was declared as a defeat.
    **What the reviewer wrote, unprompted:** "Each is a directed pointer at a specific site. Nothing in this process counts them, and they converged me on where to look before I had looked. The findings below were all reproduced from the code, but the search order was not mine."
    **Why the rule as written cannot hold.** It asks the launcher to notice that it is about to defeat the withholding and to declare it. The launcher is the party least able to see it: a pointer feels like context, not like a leak, and the difference is only visible from the reader's seat. `beadloom review-brief` counts and reports the comments IT withholds — a number the reviewer reads — and has no way to see what arrived through the prompt beside it.
    **Measured about the neighbouring mechanism, in the same run:** `beadloom review-brief beadloom-qae9 --release` exited 1 and named its reason — every role in this repository writes under one tracker identity, so the gate cannot tell an independent verdict from the author's own. That check knows its own limit and says it. The prompt channel has no such check.
    **Expected:** the brief should state the channel it does NOT cover, the way every other instrument in this project names the boundary of its knowledge — "N author comment(s) withheld; anything the launch prompt carried is not counted here". A reviewer would then know the number it is reading is partial. A stronger form: the launch prompt itself becomes an artifact the brief can read, so pointers are counted rather than remembered.
    **Related:** #212 and #219 (the withholding defeated by the epic document and by commit messages), #284 (a rule held by attention rather than by a check).

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: the brief names the launch prompt as a
    channel it cannot see (`DEFEAT_NOTICE` and `CHANNEL_LAUNCH_PROMPT` in
    `application/review_brief/models.py`, 97e05047, BDL-068). Remains: nothing counts what a
    launch prompt carried, and a prompt is not a readable artifact. No bead holds this entry.

276. ~~[2026-09-09] [MEDIUM] the ownership block's GitHub surface drops the caveat that says `unowned` is not a proof~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    ci --format github`. Where: the worktree, the same run in `--format rich` and `--format
    github`. Evidence: 2026-10-20, 9.0.0 (S2): on this repository `ci --format github` emits
    the ownership block line for line as the rich format prints it, one notice per line.
    Outcome: closed. Bead: none.

    **Severity:** medium (the annotation surface is the one a pull request shows, and it is the surface the bead was built to make trustworthy)
    **Command:** `beadloom ci --format github`, which is the DEFAULT whenever stdout is not a TTY
    **Context:** BDL-068 S6, `beadloom-0mdo.69` re-asking its questions of `beadloom-0mdo.78`, which shipped the ownership report so a red nobody owns stops training a discount.
    **Measured on this tree, one run, three formats.** `--format json` carries everything: `claimed`, `none_owned`, 196 per-finding verdicts (31 `unowned`, 165 `unattributed`) and `unread_claims`. The rich block carries the `unowned` count with its nodes, the `unattributed` count, the `claimed:` clause and the sentence `2 of 2 claimed bead(s) declare a scope this run could not read, so 'unowned' is not a proof that nobody owns it`. The GitHub surface emits ONE line: `::notice::no finding of this run is owned by a bead claimed now`. Both claimed beads on this tree — `beadloom-0mdo.69` and `beadloom-txeq` — report `no_declared_refs`, so on that surface `unowned` is unqualified and its qualification is exactly what was removed.
    **Why it matters:** `_gate_ownership_notices` calls itself "the ownership block as GitHub notices — the same claim, one line each", and `gate_ownership_lines` states its own reason for existing: "three formats and one MCP tool quote it, and a second wording is how two surfaces of one run come to disagree". The emitter does not quote it. The lost sentence is the one that stops a reader concluding nobody owns 31 nodes when the truth is that nobody could be asked — which is `.78`'s own defect class, arriving inside `.78`.
    **Expected:** the GitHub emitter renders `gate_ownership_lines`, one notice per line, the way it renders the block it says it renders. The `unread` caveat travels with the headline or the headline does not travel.
    **Held by:** `tests/test_the_populations_the_last_four_beads_report_over.py`, `FINDING BDL-068.S6-8`, `xfail(strict=True)`, with a clause-by-clause comparison of the two surfaces pinned beside it. Verified by mutation: appending the caveat to the notices turns it red as XPASS.
    **Related:** #258 (a red that trains a discount — this is the same training through the missing caveat), #233.

226. ~~[2026-09-02] [HIGH] the pre-push Gate crashes on a full pipe and reports it as stale docs~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3a, `beadloom-k6f1`). Run: `beadloom
    ci` under `git push` (stdout a non-blocking pipe). Where: the worktree; `beadloom ci
    --format github --no-reindex` with stdout and stderr on a non-blocking pipe whose reader
    starts 5 seconds late; the composed pre-push hook read. Evidence: 2026-10-20, 9.0.0 (S2):
    the Gate's 235510-byte report reaches a non-blocking pipe read 5 seconds late in full, at
    rc 0, with no `BlockingIOError`. Outcome: closed. Bead: `beadloom-jwfc` (closed).

    **Severity:** high
    **Tracker:** `beadloom-jwfc`
    **Issue:** `beadloom ci` writes its whole report through one `click.echo`; under `git push` stdout is a pipe whose buffer fills and the flush raises `BlockingIOError`. The hook then prints `Gate failed (docs stale / lint / coverage / doctor)` on ANY non-zero exit — measured against the same tree in the foreground: rc 0, zero error lines, 8186 tests passing. The bigger the honest report, the likelier the crash.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show beadloom-jwfc`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.

185. ~~[2026-08-23] [LOW] SUSPECTED: a byte-identity assertion over a WAL-mode database may accuse the wrong thing — one occurrence, not attributable~~ **CLOSED (verified 2026-10-20)**

    **Closed 2026-10-20 on 9.0.0 at `41245dc7`** (BDL-083 S3f, `beadloom-3jlv`). Run: `uv run
    pytest -p no:randomly tests/self_check/process/test_guards_parity.py::TestGuardsAreReadOnly
    ::test_the_live_repo_index_is_byte_identical_after_a_real_evaluation`, five times. Where:
    the worktree. Evidence: 2026-10-20, 9.0.0: the byte-identity test, now over the snapshot
    and including the `-wal`/`-shm` files, passed 5 of 5 runs. Outcome: closed. The condition
    the suspicion named, a byte comparison of the main `.db` alone over a live WAL index, is
    gone. Bead: none.

    **Severity:** low, and deliberately filed as a SUSPICION rather than a defect
    **Command:** `tests/test_guards_parity.py::test_the_live_repo_index_is_byte_identical_after_a_real_evaluation`
    **Context:** the `.57` agent saw this fail once in three full-suite runs and refused to call it a flake and move on. Measured: it does not reproduce under identical ordering, passes 0/12 in isolation, and a stashed control gives only the usual two failures — so it is **not attributable**, and that is the honest state.
    **The hypothesis, which is precise and testable:** the live index runs in WAL mode, and the test compares the bytes of the main `.db` file. SQLite may rewrite that file on a read-only workload (checkpointing), so the assertion can fail for a reason that has nothing to do with the thing it exists to prove — that a guard does not write to the index (#147).
    **Why it is worth a low-severity entry rather than nothing, and rather than a bead:** a test that intermittently accuses the wrong cause is this epic's own subject, and the assertion guards a real invariant we depend on. But a bead written from one unreproducible occurrence would be a bead nobody can close. Recorded so the next occurrence has a prior, and so whoever meets it starts from the WAL hypothesis instead of re-deriving it.
    **If it recurs:** compare against `journal_mode=delete`, or assert over the database's logical content rather than the file's bytes, and check whether the `-wal`/`-shm` files should be part of the comparison at all.
    **Related:** #147 (the invariant this test guards), #168 (order-dependent ghosts in this suite).

#### Numbers the log never wrote (accounted for 2026-10-20)

`beadloom issue-number check` named two numbers below the highest as stated nowhere. Both are
now listed under the log's Retired numbers, so the allocator never hands them out.

- **#196** — never written as an entry in the log or this archive (`git log -S` over both files
  finds no heading). The number is cited once, by `tests/self_check/docs/test_rule_engine.py`
  since BDL-062 (2026-08-27): "a number spelled as a word is invisible to `docs audit`, which
  is why this claim needed a test of its own (BDL-UX #196)". That sentence is everything known
  about it.
- **#288** — never allocated (the ledger holds no `0288.md`) and never written. On 2026-09-12
  the BDL-069 close-out named the nightly mutation finding "BDL-UX #288 / beadloom-ey4m"; the
  Gate's issue-log leg refused the push, the number was then allocated as #289, and `beadloom-
  ey4m`'s comment records that the entry is #289, not #288. Its text is #289's, archived below
  under the 2026-09-29 section.


### Verified against current behaviour on 2026-09-29 (the 7.0.0 records sweep, BDL-075)

Fifty-eight entries whose defects no longer reproduce: 54 from Open Issues, 3 from Improvements
and #98 from Excluded Issues. The evidence comes from a read-only audit of all 153 Open and
Improvements entries, taken on this date against `origin/main` at `11b5ad0d` in scratch copies of
the repository. Before each entry moved, it was spot-checked again on `features/BDL-075` by
reading the named source, the bead's state in the tracker, or a command's output. No entry's text
was rewritten. The dated line under each heading is the evidence.

Three are not plain fixes. #285 was withdrawn and was never true. #251 no longer reproduces, and
its cause was never found. #303 is superseded by the owner's retirement of the whole-scope
nightly. #293 is not here: its cause is removed, and it stays open until its own confirmation
month ends, roughly 2026-10-29.

Eight of these entries also stood in the BDL-036 summary below as one-line items: #71, #86, #88,
#89, #90, #93, #94 and #98, and #98 stood under Excluded Issues as well. Each now has its full
text only here, and the BDL-036 lines point to it. The same was done for #91 and #92, whose full
text the 2026-08-31 sweep had already moved.

Both the audit and the spot-checks ran on macOS under CPython 3.13. No Linux leg, no locale leg
and no 3.10 to 3.12 interpreter was entered.

304. ~~[2026-09-29] [HIGH] a replacement for a heuristic was proven "no worse than main" one ecosystem at a time, so the review found the same regression three times~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** The entry was filed with its fix already landed:
    `beadloom-2mj3` and its children `.11`, `.13`, `.15` and `.17` are closed (BDL-074), and `.15`
    enumerated the 32 conventions the old mapper recognised. Nothing in it remains open. It stays
    as the lesson it records.

    **Severity:** high (an adopter whose tests sat in a layout the old name-guessing mapper read would, on
    upgrade, see `ctx` report 0 tests and the debt report count every covered node untested — a false
    score, not a missing feature)
    **Command:** `beadloom reindex`, `beadloom ctx`, `beadloom status --debt-report`
    **Context:** BDL-074 replaced `test_mapper`'s guesses with a declared binding (the mirror, beside the
    code, `tests:`). Each fix proved "no worse than main" on the layouts it had in front of it.
    **Issue:** the review found the regression for Go (run 1), then Java/Kotlin/Swift (after an owner
    question), then Jest's `__tests__/` (run 2), then a top-level `__tests__/` (run 3 — the coordinator's
    question to the owner had omitted one of three places the agent named). Each was real; each was found
    by sampling.
    **Expected:** when a component that *guessed* is replaced by one that *declares*, first enumerate
    everything the old one recognised — from its source, not from memory — and prove each row against the
    old one's measured output. `beadloom-2mj3.15` did exactly that (32 conventions: 23 proven no worse, 9
    ruled out as guessing, NG2–NG4 in the PRD) and closed the class; it should have been the first step.
    **Also:** a question put to the owner must carry every option the agent named, or the owner rules on
    less than was found.
    **Tracker:** `beadloom-2mj3` (closed). Fixed in BDL-074 (`beadloom-2mj3.11`, `.13`, `.15`, `.17`).

303. ~~[2026-09-19] [HIGH] the nightly mutation job is killed by its runner at 93-100 minutes, so the declared scope has had no aggregate score since 2026-09-09 even now that the run works~~ **CLOSED (superseded, 2026-09-29)**

    **Closed 2026-09-29 as superseded.** `beadloom-5isv` closed when the owner retired the
    whole-scope nightly. `.github/workflows/mutation.yml` now schedules only the weekly sample
    (`cron: "17 3 * * 1"`) beside the per-change job, and the amendment above records the first
    measured weekly score. The score under the floor is a separate open item, `beadloom-inmv`
    (GitHub issue 85).

    **Severity:** high (the guard defect BDL-UX #289 records is fixed and the chain is proven, but the duty this project declares — an aggregate mutation score over fifteen declared targets, held against two floors — has still never been measured on the runner that is supposed to hold it, and nothing in the pipeline says that out loud)
    **Command:** the `Mutation` workflow, dispatched by hand on a branch
    **Context:** BDL-072, `beadloom-e8m4`, 2026-09-19, measured on two dispatched runs after the #289 fix landed.
    **What happened.** Both runs started, built the index, entered the rules slice and classified mutants — and were then killed mid-step with `##[error]The runner has received a shutdown signal. This can happen when the runner service is stopped, or a manually started runner is canceled.` followed by `##[error]The operation was canceled.` Steps 8-14 (both exports, both scoring steps, the artifact) were skipped each time, so neither run printed a score.

    | run | head | started -> ended | wall | reached |
    |---|---|---|---|---|
    | `35405302194` | `aa89a831` | 23:20:35Z -> 01:00:57Z | 100 min | 4151 of 7187 mutants classified (4001 killed, 1 timeout, 149 survived) |
    | `35419948880` | `1f0b3d45` | 03:56:33Z -> 05:30:04Z | 93.5 min | same step, cancelled |

    **What it is NOT.** Not `timeout-minutes` (340, and neither run came near it). Not a concurrency supersession: the workflow's last five runs were checked both times and no other run of the group existed, and the group is scoped by `github.event_name` since BDL-072. Not the guard defect: the mutants ran, which is precisely what nine previous nightlies could not do.
    **What was measured instead, and it is a smaller claim.** One declared target end to end on a developer machine: `mutmut run 'beadloom.application.waves.landing.*'`, `export-cicd-stats`, then `beadloom mutation --min-score 0.80` → `Counters: killed 28, mutants 7187, survived 1` and **`Score: 96.6% of 29 scored mutants`**, floor met, exit 0. The first printed score since 2026-09-09. It proves the chain; it does not touch the aggregate, the 0.94 rules floor or the 0.88 scope floor.
    **Expected:** either the job completes on the runner it declares, or the duty is restated as something this project can actually measure — a slice per night, a resumable run, or a stated acceptance that the aggregate is taken elsewhere. A floor nobody can reach is not a gate.
    **What is NOT established:** the cause of the shutdown. Disk exhaustion in `mutants/`, a runner reclamation, and an account-level limit are all consistent with two samples, and none was measured. The obvious next step is a run with `df` and memory reported per step.
    **Related:** #289 (the guard that made every night score zero — fixed by BDL-072), #293/#298 (`beadloom-qq6m`, the shared live index), #226 (`beadloom-jwfc`, the pre-push crash that trains `--no-verify`).
    **Tracker:** `beadloom-5isv` (P1). The number was allocated by `beadloom-e8m4`, the BDL-072 bead that measured both killed runs.

    **AMENDED 2026-09-27 — CLOSED AS SUPERSEDED, the killer not identified.** Ten runs in all: nine of ten
    died at queue positions 4125-4226 whether at four children (73-102 min) or two (153 min), and across a
    refactor that removed 197 mutants from that region; one ran 262 min at two children and ended with
    *the hosted runner lost communication with the server ... starves it for CPU/Memory*. Ruled out by
    measurement or static search: the timeout, supersession, billing, the loader's memory (no child above
    399 MiB) and any code signalling the runner's process group. Still live and unmeasured: `systemd-oomd`,
    the kernel OOM killer, VM reclamation. The owner retired the whole-scope nightly instead (workflow
    disabled, #79 closed not_planned) in favour of mutation scoped to each pull request plus a weekly
    sample. The settling experiment — `auditctl` on kill syscalls with a PSI/`MemAvailable`/`dmesg`
    sampler — is recorded on `beadloom-5isv` and deliberately not run. Side finding, external: mutmut
    3.7.0's timeout thread catches only `ProcessLookupError`, so a `PermissionError` on Linux would stop
    wall-clock timeouts silently.

    **AMENDED 2026-09-29 — the duty restated, and now measured.** BDL-074 D1 replaced the whole-scope
    nightly with `mutation-per-change` on pull requests and a weekly `mutation-sample` of 150. The first
    weekly sample on CI completed in 25 min and scored 82.0% [75.1, 87.3] under the 0.88 floor, which the
    owner kept (issue #85 open; `beadloom-inmv`). On PR #86 the per-change job ran 1578 mutants in 632 s
    and, after 213 survivors were killed and 45 recorded equivalent, scored 97.1%.

298. ~~[2026-09-13] [MEDIUM] a vacuity guard added in BDL-070 reads the live index while other tests in the same run rebuild it, and saw 57 edges of 365~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-jorg` closed, folded into `beadloom-qq6m` (closed).
    The guard now lives in
    `tests/self_check/architecture/test_the_view_flags_what_the_rule_finds.py` and reads the
    session `self_check_snapshot` fixture, not the live index (BDL-074 A2).

    **Severity:** medium (no wrong code shipped and no verdict moved; what is wrong is a guard whose own reading can be partial, which can redden a CI leg intermittently — and it is the kind of guard this epic added to stop checks reporting over an unnamed population)
    **Command:** `uv run pytest -q --cov=beadloom --cov-report=term-missing --cov-fail-under=80`, the whole suite on the tree
    **Context:** BDL-070 Release B, 2026-09-13, the wave gate owner's full tree run at `d6e8aa3d`, taken before opening the second pull request.
    **What happened.** One failure: `tests/test_the_view_flags_what_the_rule_finds.py::TestOnThisRepository::test_the_agreement_is_not_vacuous` — `assert len(verdicts) > 300`, got **57**. The test was added by B4 (`beadloom-w34m`) in this release.
    **Why it is not a regression, measured rather than argued.**

    | check | result |
    |---|---|
    | the two preceding full tree runs on this branch | 10712 and 10719 passed, 0 failed — this test passed |
    | commits since the last green run | one content commit, seven TEXT files (docstring, role template + recompose, two SPECs) |
    | live index right after the red run | 108 nodes, 365 active `depends_on`, `PRAGMA integrity_check` ok |
    | damage signatures in the run's log | 0 `malformed` / `disk I/O` / `OperationalError` |
    | the failing test alone, on that index | 1 passed |
    | the failing test alone, after a reindex | 1 passed |
    | its whole file, after a reindex | 8 passed |

    **The mechanism, stated as inferred.** The test reads the live repository through the shared fixture `live_repo_reindexed` (scope: scope="session"), and at least twelve other test files reindex the live project root in the same run. A read taken while another test is mid-rebuild sees a partial edge set; 57 of 365 is what a torn read looks like. Nobody reproduced the interleaving on purpose.
    **MEASURED AFTER FILING, 2026-09-13 — and it widens the mechanism above rather than confirming it.** The full re-run was green (10718 passed, 0 failed), and one test moved from passed to skipped: `tests/test_guards_parity.py:198` skipped itself with *"this repository is being written by another process right now — beadloom.db, beadloom.db-shm, beadloom.db-wal changed over an idle 1.19s control window"*. That other process was **the coordinator**. While the suite ran, it committed the #298/#299 repair and pushed the branch; the pre-commit hook runs `beadloom lint` and `sync-check`, and the pre-push Gate runs `beadloom ci`, which re-indexes — all writing the live index the suite was reading. During the first, red run the coordinator was also committing and launching reviews.
    **So the writer behind the 57-edge read is NOT established as "other tests in the same run".** It is at least as likely to be the gate owner's own git hooks. Which one produced the torn read was not measured. The parity test is the instrument that got this right: it measured the writes, named the cause, and declined to attribute, where the vacuity guard read a partial graph and failed.
    **A practice rule this entry now carries:** the wave gate owner does not commit or push while its own full tree run is in flight — every hook in this repository writes the index that run reads.
    **Expected:** a test that asserts on the live repository's graph reads an index no other writer can rebuild underneath it — other tests or an out-of-run process — through an isolated copy or a lock around the rebuild. Or, like `test_guards_parity`, it measures whether the index moved during its reading and skips with the reason rather than failing on a partial graph.
    **What is NOT established:** the interleaving itself, and how many other live-repository tests are exposed to it. One test was caught, by its own guard firing.
    **Tracker:** `beadloom-jorg`. (Written empty at first, and repaired — see the empty-holder entry above.)
    **Folded 2026-09-14 into `beadloom-qq6m`** by owner decision, with #293: one bead for the suite's shared live index. `beadloom-jorg` is closed with a pointer, and its description remains this entry's specification.
    **Related:** #293 — the same shared live index under a full run, with a different symptom (file corruption, 18 failures) and a different mechanism, and itself contradicted by later runs. This entry is evidence for that family, not a duplicate of it.

    **AMENDED 2026-09-29 — see #293's amendment:** the guard's read now goes to the snapshot, not the live
    index (BDL-074 A2/A3).

296. ~~[2026-09-13] [MEDIUM] a layer rule reports an error and is counted inert in the same run, because liveness still reads own tags~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** The RESOLVED line above holds. `graph/rules/liveness.py` calls
    `layers.can_fire_on` over the derived layers, and `beadloom-5tcc.6` is closed.

    **Severity:** medium (no wrong verdict: the error is reported and `lint --strict` exits 1 as it should. What is wrong is that the same run tells a reader the rule checked nothing, and `rules_inert` is the counter the Gate's summary and the TUI's lint panel present as "this check did nothing")
    **Command:** `beadloom lint`, and every surface that reads `rules_inert`
    **Context:** BDL-070 B5 (`beadloom-bi78`), 2026-09-13. Found writing the acceptance scenarios for Release B on graphs that are not this repository.
    **What happened.** `evaluate_layer_rules` decides on the DERIVED layer since B3 (`beadloom-ku26`) — a node's own tag, else the nearest `part_of` container that declares one. `graph/rules/liveness.py:288` `_layer_reasons` still decides on `own_layer_of` alone, and its own docstring says the move would happen "in the release that announces it, `beadloom-ku26` (B3)". B3 announced it and did not make it.
    **Measured** on the nested-parts fixture (`tests/acceptance/steps/tiered_project.py`, `tier-web` / `tier-core` / `tier-store`, two untagged components inside containers in different tiers), written and indexed once and linted:

    | what the run says | value |
    |---|---|
    | `error_count` | 1 — `store-db -> web-api`, reported by `tier-order` |
    | `rules_evaluated` | 1 |
    | `layer_populations` | `evaluated=2, skipped_untagged=0` |
    | `rules_inert` | 1 |
    | liveness message | `Rule 'tier-order' cannot fire: no live 'depends_on' edge runs between two of its layers. It is counted as evaluated but checks nothing` |

    The peer-container fixture reaches the other branch of the same function and says `fewer than two of its layers are populated (no node carries 'tier-store', 'tier-web')` while the rule reports two same-layer crossings.
    **This repository cannot see it.** Every node here that is in a layer carries the tag itself, so own tags and derived layers agree and liveness is satisfied. `beadloom lint` on this tree emits no `rule_liveness` finding for `architecture-layers`. The shape needs untagged components inside tagged containers — an adopter's shape, and the reason BDL-070's CONTEXT requires every layer claim to be measured on a graph that is not ours.
    **Expected:** liveness decides on the same layer membership the rule decides on, so a rule that reported a finding is never counted inert. Moving it is a VERDICT CHANGE for an adopter — a rule reported inert today would stop being reported — which is why it belongs in a release that says so rather than in a fix taken in passing.
    **What is NOT established:** how many adopter projects carry the shape, and whether `rules_inert` feeds anything that blocks. The Gate's summary and the TUI panel present it; no exit code was traced to it.
    **Held by:** `tests/test_a_layer_rule_that_fired_is_not_reported_inert.py` — three `xfail(strict=True)` statements that go green the day liveness is moved.
    **Related:** the epic's own subject — one question answered by more than one body. `layers.py`'s module docstring names `liveness._layer_reasons` as the third reader and says it "did neither"; it now agrees with neither.

    **RESOLVED 2026-09-13 by `beadloom-5tcc.6` (BDL-070 Release B).** Fixed in the release that
    announces the verdict change, which is what this entry asked for. Liveness asks
    `layers.can_fire_on` — whether any live edge is one the rule COMPARES, across two layers for
    direction or inside one against the shared-container predicate — over the same derived layer
    the rule's own verdict rests on. **Swapping the layer lookup alone would have closed one of
    the two fixtures and not the other**, which is why the predicate changed rather than the
    lookup: on the peer-container graph no reading of membership inhabits a second layer, and
    what the rule reports there is a same-layer crossing. Measured on both, each written and
    indexed once by the same unchanged reindex and linted: nested parts `error_count 1,
    rules_inert 1` to `error_count 1, rules_inert 0`; peer containers `error_count 2,
    rules_inert 1` to `error_count 2, rules_inert 0`. No error appears or is withdrawn on either.
    This repository is unchanged and still cannot see the shape, as the entry says: `lint
    --strict` rc 0 with 55 findings, 0 errors and 0 inert rules before and after.
    **One report changed hands.** `layer_declaration` stood down whenever fewer than two layers
    held a node, because liveness named the same tags for exactly that graph; liveness is now
    silent on the peer fixture, so the declaration states it instead and prints its sentence with
    a count of one for the first time — a branch that read "1 of them hold a node" until this
    bead, and is pinned by a test now.

289. ~~[2026-09-12] [HIGH] a self-scanning guard test reads mutmut's own mutated copy of the package, so the nightly mutation run reaches a verdict on 0 of 6544 mutants~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-ey4m` and `beadloom-3js4` (BDL-072) are closed. Later
    runs classified mutants again: #303 records 4151 of 7187 classified, and the per-change job on
    PR 86 ran 1578. `tests/support/mutmut_copy.py` gives the guard a fixture shaped like mutmut's
    copy.

    **Severity:** high (the mutation duty has produced no score since 2026-09-10 — the instrument that measures whether the tests can tell a defect from a correct program is itself dead, and the only thing that said so is a nightly nobody is watching)
    **Command:** the `Mutation` workflow — `uv run mutmut run`, then `beadloom mutation --min-score`
    **Context:** found 2026-09-12 while verifying `main` after BDL-069 landed. NOT caused by BDL-069; the first red nightly predates the epic's branch.
    **What happened.** `tests/test_two_readers_of_one_markdown_table.py::TestThePackageHasTwoReadersOfOneRow::test_every_pipe_split_in_the_package_is_declared` fails inside every mutmut run:

    ```
    AssertionError: a body splits a line on a pipe and no reader has classified it — undeclared
      [('application/guards/surface.py', 'x__bound__mutmut_2'),
       ('application/guards/surface.py', 'x__bound__mutmut_3'),
       ...
       ('doc_sync/tables.py', 'x_cells_of__mutmut_6'),
       ('doc_sync/tables.py', 'x_cells_of__mutmut_orig')], gone []
    !!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
    1 failed, 4303 passed, 37 skipped, 1 xfailed in 600.70s
    failed to collect stats. runner returned 1
    ```

    **The mechanism.** The guard derives its scan root from its own file: `_SRC = Path(__file__).resolve().parent.parent / "src" / "beadloom"` (line 49), and walks `_SRC.rglob("*.py")` (line 103). mutmut 3.x builds a `mutants/` tree and runs the pool from inside it — `mutation.yml:146` says so of `.beadloom/`, and the failure itself shows the TESTS are copied too: the undeclared sites are reported by paths relative to `_SRC`, and they name functions that exist only in mutmut's output. So inside a run `__file__` is under `mutants/`, and `_SRC` resolves to the mutated `src/beadloom` beside it rather than to the repository's. The guard then reads mutmut's generated variants (`x_cells_of__mutmut_1..6`, `x__bound__mutmut_2..4`), each a function body holding a `.split("|")` that no declaration in the test names, and asserts. The test is one of the 136 files in `[tool.mutmut] pytest_add_cli_args_test_selection` (`pyproject.toml:455`), so it runs on every mutant AND on the baseline stats collection, which is where it aborts the run.

    **What the failure costs, measured from the run's own output.** Both `beadloom mutation` invocations report:

    ```
    Counters: killed 0, mutants 6544, no_tests 0, skipped 0, survived 0, suspicious 0, timeout 0
    Score: none — see the findings below.
    Floor: 0.94 — the score is under it.
    WARN [mutation-run-zero-mutants] ...: the run produced 6544 mutants and reached a
    verdict on none of them, so the score is a ratio over an empty denominator — a run
    whose every mutant was skipped states no more than a run that never happened
    ```

    **The instrument is NOT the defect, and this is the part worth keeping.** `beadloom mutation` was handed 6544 mutants and zero verdicts and refused to divide — it printed `Score: none`, named the population, and exited 1. `mutation-run-zero-mutants` is exactly the rule BDL-068 added for this, and it is the reason this entry exists at all rather than a green nightly over an empty denominator. What is broken is the run it was asked to judge.

    **When it started, derived rather than recalled.** Nightly history: `e17c2258` 2026-09-09 success, `0dd384d9` 2026-09-10 failure, `aa21caff` 2026-09-11 failure. The only commits in that range are `101fe7d1` (#63, BDL-068 S6), `2915363a` (#64) and `0dd384d9` (#65). `git log --diff-filter=A` puts the test's introduction at `101fe7d1`, and `git log -S` puts its entry into `pytest_add_cli_args_test_selection` at the same commit — the guard and its selection landed together, and the first nightly after them went red.

    **Expected:** a guard that scans the package must scan the package under test, not whatever tree it happens to be copied into — the root belongs to an explicit anchor (the installed `beadloom.__file__`, or a path that refuses to resolve inside `mutants/`), and a body mutmut generated is not a reader anyone wrote. Either the guard excludes generated variants by shape, or it is removed from mutmut's selection and stays a plain-suite check. Second, and separately: a nightly whose red nobody sees is a check reporting into nothing — this one has been red for two nights and was found by hand.

    **What this entry does NOT claim.** The mutation SCORE is unknown, not low: no mutant was judged, so nothing here says the declared targets are or are not covered to their floors. The last figure anyone can stand behind is the 2026-09-09 nightly. Whether any OTHER self-scanning test in the 136-file selection has the same shape was not measured — one was found, by its failure, and the class was not swept.

    **Tracker:** `beadloom-ey4m`.
    **Related:** #269 (the two readers this guard was built to hold apart), #239 (a population of zero reading as coverage — the same shape the WARN refused to produce here).

285. ~~[2026-09-11] [WITHDRAWN] a bead's scope appended by the documented command is silently ignored when its description already carries a `refs:` line~~ **WITHDRAWN (closed 2026-09-29)**

    **WITHDRAWN, closed 2026-09-29.** The claim was never true: `waves/scope.py` unions every
    `refs:` line on a bead, and `beadloom-rqma.3` closed as withdrawn, not a defect. The entry was
    struck through on the day it was filed and stayed under Open Issues until this sweep.

    > **WITHDRAWN 2026-09-11, the same day, by the coordinator who filed it. The entry is wrong and the instrument was right.**
    > An Explore run over the code found `waves/scope.py:175` `DECLARATION_FIELDS = (title, description, design, notes)` and `scope.py:138` unioning every anchored `refs:` line; `scope.py:225,239` mark the whole bead `ref_not_in_graph` when ANY one ref is unknown. The SPEC says so (`wave-plan/SPEC.md:51`, "every occurrence is read").
    > So the appended line WAS read. It was unioned with the description's line, the union still carried `site-dashboard`, and one unknown ref poisons the bead. Removing `site-dashboard` resolved it — which is what a union predicts, and the entry misread as "the description wins".
    > **And `waves` named the cause.** The same run's output carries, at line 52: `FINDING: unresolved_scope: beadloom-yn6i — ref_not_in_graph (site-dashboard)`. The filer read the output with `sed -n '1,22p'` and cut that line off. The diagnosis was drawn from a truncated answer — the pipe-masking shape, this time on content rather than an exit code.
    > **The inferred unsafe case cannot happen.** A union can only widen a scope; a stale narrower line cannot narrow it.
    > Bead `beadloom-rqma.3`, opened for this entry, is closed as not-a-defect. Kept rather than deleted, as this log keeps its withdrawals.
    > **Not withdrawn, and not measured:** the same Explore run read that `mcp_server.py:759-763` takes the alphabetically FIRST declared ref and that `mcp.md:333` describes the fields as "design/description" — a second reader of the declaration that may disagree with `waves`. That is READ, not run, and is not this entry.

    **Severity:** medium (measured failing SAFE — an unreadable description scope serialises against everything; the unsafe case is inferred and not measured, see below)
    **Command:** `bd update <bead-id> --append-notes "refs: ..."`, then `beadloom waves`
    **Context:** BDL-069, 2026-09-11. `beadloom-yn6i` was pulled into the epic; its description, written by the agent that filed it, ends with `refs: tui, site-dashboard, agent-prime`.
    **Measured.** `site-dashboard` is not a graph node (`beadloom ctx site-dashboard` exits 1). The coordinator appended a correct declaration the way `/coordinator` and `CLAUDE.md` document it:

    ```
    bd update beadloom-yn6i --append-notes "refs: tui, application, agent-prime, mcp-server, cli"
    beadloom waves beadloom-8lmj beadloom-yn6i ...
      beadloom-8lmj | beadloom-yn6i — unresolved_scope: beadloom-yn6i: ref_not_in_graph
    ```

    The appended line was not read. After the SAME list was written into the description's own `refs:` line instead, the same command resolved the scope — `shared_node: agent-prime`. So the description's line wins and the notes line is ignored, with nothing in the output saying a second declaration exists.
    **Why the documented method is the trap.** The instruction is to declare scope with `--append-notes`. A bead filed by an agent often already carries a `refs:` line in its description, because the filing template asks for one. From then on the documented command writes a declaration nobody reads, and `waves` keeps judging the old one.
    **The unsafe case, stated as inferred.** Here the stale line named a node that does not exist, which reads as an unknown scope and serialises against everything — conservative. A stale line naming a valid but NARROWER set would read as a known scope, and two beads the appended line says conflict could be reported independent and launched together. That case was not constructed or run.
    **Expected:** when a bead carries more than one `refs:` declaration, `waves` either merges them or reports the disagreement and which one it judged — never silently picks one. The documentation that says `--append-notes` should say what happens to a description that already declares scope.
    **Related:** #283 and #284 (the same day; a declaration or a population the instrument did not read, and nothing saying so), #257.

284. ~~[2026-09-11] [MEDIUM] an axis row is ruled by the axis a node first surfaced under, and three nodes ruled out as blast radius turned out to be the sites the fix had to reach~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-rqma.2` is closed. `.claude/commands/task-init.md`
    now says to rule each row by the node's role in the change, not by the axis it surfaced under,
    and `impact --section` gained an `Owns unread` cell.

    **Severity:** medium (nothing wrong shipped — `scope-check` caught all three; the cost is that the approved RFC disagreed with the code three times in one epic)
    **Command:** `/task-init` step 0.5 and the axes decision; `beadloom impact --section`
    **Context:** BDL-069, planning on 2026-09-10, re-ruled three times on 2026-09-11 as the work landed.
    **Measured.** The RFC ruled 13 nodes in scope. Three of the nodes ruled OUT were edited by the beads that closed:

    | Node | Surfaced under | Ruled | What the fix actually had to reach |
    |---|---|---|---|
    | `reindex` | callers | no — "reads the graph downstream of the loss" | `reindex/indexing.py` parses nodes, so routing it through the policy was BEAD-05's own assignment |
    | `graph-diff` | callers | no — "reads at a git ref" | it reads at a git ref AND parses what it reads — and was reducing duplicates the opposite way to the loader |
    | `onboarding` | callers | no — "reads the manifest for other facts" | it owns `templates/docs/core/*.md.txt`, the skeleton text the fix had to change |

    **The pattern is one direction, and that is the finding.** Every re-ruling moved a node from "blast radius" to "work site". None moved the other way. The ruling read each node by the AXIS it first appeared under — a `callers` row read as "calls into the change, is not changed" — and a node that surfaces as a caller can also own what the fix must reach.

    **Two different causes sit under the three, and they want different answers:**
    - **`onboarding` was invisible to the derivation, not misread.** The thing the fix reached is `.md.txt` template text, and `beadloom impact` reads Python. The derivation could not have shown that node owning those files; the person ruling had no row that said so.
    - **`reindex` and `graph-diff` were visible and misread.** Both are Python and both appeared. What the axes do not carry is a node's ROLE in the fix, only its relation to the seed — and the ruling substituted the second for the first.

    **Expected:**
    - `/task-init`'s axes guidance should say, where the person rules, that the axis a node surfaced under is not its role in the change — a `callers` row can be a work site;
    - and a derivation that cannot read a surface the change may reach should say so ON the row, not only in the section's `Unresolved` line. `onboarding`'s templates were in the unreadable population and nothing pointed from that population to the node that owns it.
    **Related:** #283 (a second instrument reporting over a narrower population than the planning question, found the same day), #239 (a population of zero reading as coverage), #281 (`impact` cannot read YAML or Markdown).

283. ~~[2026-09-11] [MEDIUM] `beadloom waves --parent` compares only READY beads, so it reports a clean wave for a bead that conflicts with one already running~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-rqma.1` is closed. `waves --parent` compares the plan
    against beads already in progress under the same work item and prints the conflicts separately
    (`application/waves/independence.py`, `planner.py`).

    **Severity:** medium (the conflict was caught because the coordinator asked a second time; a coordinator that trusted the first answer launches two agents into one serialised pair)
    **Command:** `beadloom waves --parent <epic>`
    **Context:** BDL-069, 2026-09-11. `beadloom-8lmj` was pulled into the epic while `beadloom-h7b3` was in progress.
    **Measured:**

    ```
    beadloom waves --parent beadloom-rqma
      1 wave(s) for 1 bead(s), 0 serialisation(s)
      Wave 1: beadloom-8lmj

    beadloom waves beadloom-h7b3 beadloom-8lmj
      2 wave(s) for 2 bead(s), 1 serialisation(s)
      beadloom-8lmj | beadloom-h7b3 — dependency_edge: cli-commands -> agent-prime
    ```

    The first answer is correct about its population and wrong about the question. `--parent` takes the plan from `bd ready`, and a bead that is `in_progress` is not ready, so it is not in the plan and nothing is compared against it. The answer reads "0 serialisations" — which, for a coordinator deciding whether to launch, is the claim "nothing conflicts".
    **Why it is this project's own class.** A check reported over a population narrower than the question it was asked, and the narrower population was not named. The output does not say "in-progress beads under this parent were not compared"; it says nothing about them at all.
    **Expected:** `waves --parent` compares the planned beads against the beads under the same parent that are already `in_progress`, and names any serialisation against running work separately from serialisation within the plan. At minimum it states how many in-progress beads under the parent it did NOT compare against, so "0 serialisations" cannot be read as "nothing conflicts".
    **Workaround, measured:** pass the running bead explicitly — `beadloom waves <running-id> <new-id>` — which compares the pair.
    **Related:** #284 (the same day, the same shape in the planning ruling), #257 (`waves` derived two beads' scopes as disjoint while one document belonged to both), #274 (hand-listed ids losing beads).

281. ~~[2026-09-10] [MEDIUM] the release version is stated in NINE places, and no command names that population — three instruments each check a disjoint part of it and none knows the others exist~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom version-surface` exists since 351f40f6 (BDL-069). It
    reports every place this project states its version and which instrument checks each.

    **Severity:** medium (nothing ships wrong — every place was found; the cost is that three of the seven fail only once a release is already underway, and one of those is `severity: error`)
    **Command:** the release procedure itself; `beadloom lint --strict`, `beadloom docs audit`, `beadloom doctor`
    **Context:** cutting 4.0.0 (BDL-068's release). Bumping `src/beadloom/__init__.py` and the four documents left the tree RED, and the two failures arrived in the two least convenient places: a `lint --strict` error, and two assertions inside the test suite.
    **Measured on 2026-09-10.** The version is written in seven places, and what checks each one is not the same instrument:

    | Where | What checks it |
    |---|---|
    | `src/beadloom/__init__.py:6` | the source of truth — `[tool.hatch.version]` reads it |
    | `.claude/CLAUDE.md`, `project-info` auto-region | `beadloom doctor`, `agent_instructions_version` |
    | `docs/getting-started.md:45` | `beadloom docs audit`, as a version subject |
    | `.beadloom/_graph/beadloom.yml:5`, the node summary | `beadloom lint --strict`, rule `graph-summary-facts`, **severity error** |
    | `docs/services/cli.md:778-779`, twice, inside an EXAMPLE of the attribution rule | `beadloom docs audit`, `doc-fact-stale` |
    | `docs/domains/doc-sync/features/docs-audit/SPEC.md:107-108`, the same example in the twin document | nothing — and it is the same sentence as the row above |
    | `tests/test_integration_v1.py:28` and `:35` | the test suite, two literals |
    | `CHANGELOG.md`, the release heading | nothing |
    | `.claude/development/ROADMAP.md:3` | nothing |

    **The shape, and why it is this epic's own class.** BDL-068 S6 shipped `doc_sync/version_subjects.py` — the instrument for exactly this question, "which subject does a version token belong to". Its population is **documents**. The graph node summary is a YAML value judged by a lint rule; the test literals are Python judged by pytest. Three instruments, three disjoint populations, no one of them able to say how much of the fact it covers — and two places covered by none. Each check is individually correct and the union is unnamed, which is the population defect this epic spent six slices removing, sitting in the release procedure of the release that removed it.
    **What made it visible rather than costly:** `graph-summary-facts` is `severity: error`, so the graph node was a hard red instead of a wrong string shipped to PyPI. That is the check working. The complaint is not that it fired — it is that it fired at the END, after the four "obvious" places had been edited and the work was believed done.
    **The Gate DOES catch it — measured rather than assumed.** This entry first recorded that as unmeasured; the measurement was then taken by putting `v3.0.2` back into the node summary and running the Gate. `beadloom ci` exits 1 with `lint FAIL: 1 error(s)`, and the error names its own population in the form this epic argues for: *"read from 102 node summaries: 2 state a checkable fact (1 agree, 1 disagree, 0 could not be verified) and 100 state none"*. So nothing could reach `main` with a stale graph version. The complaint is only about WHEN — the Gate is the last door, and four of the nine places had already been edited under the belief the job was done.
    **The same probe found TWO more places, which is the entry's real point.** Deriving the list by hand produced seven. Running the instruments produced nine: `docs audit` reported `docs/services/cli.md:779` (`doc-fact-stale: doc says '3.0.2' but project state is '4.0.0'`), and grepping for its twin found the identical sentence in `docs-audit/SPEC.md`, which NO check reads. A hand-derived population of a version's homes was wrong by two on the first attempt, by the person who had just written the list — which is the argument for the command rather than the checklist, made against the checklist's own author.
    **And a third-order effect worth recording:** changing the node summary made `docs/architecture.md` and `docs/guides/ci-setup.md` stale by `hash_changed`, needing `sync-update beadloom`. Neither document states a version. The version's blast radius is therefore larger than the places that state it.
    **Expected:** one command that names the population — `beadloom version-subjects`-shaped, reporting every place this project states its own version, what checks each, and which are checked by nothing. The derivation is available: the manifest names the source of truth, and the other six are literal matches for that value. Failing that, the release checklist should carry the list, which is the weaker answer this epic argues against — a rule stated as a spelling rather than as a shape.
    **Related:** #253 (the foreign-subject face of the same scanner), #266 (a version subject whose source cannot be consulted), #239 (a population of zero reading as coverage).

274. ~~[2026-09-09] [MEDIUM] `beadloom waves` takes the beads to plan as an authored argument list, so a wave is planned over the population its caller happened to type~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.83` is closed. `waves --parent` derives the bead
    list from the tracker, and without it every plan reports how many ready beads under the same
    work item it was not asked about (`application/waves/population.py`, `planner.py`).

    **Severity:** medium (the tool whose subject is derived scope requires an authored population to start from, and the coordinator of the epic about that lost three beads to it)
    **Command:** `beadloom waves BEADS...`
    **Tracker:** to be filed as a bead
    **Measured, on the coordinator of BDL-068 S6:** `beadloom-0mdo.69` could not close because three beads of the slice had never been executed — `beadloom-0mdo.78`, `beadloom-ec1a` and `beadloom-iur5`. All three were in `bd ready --limit 0` the whole time. Eleven waves were planned by passing hand-listed bead ids to `waves`, and three ids were never typed. Nothing reported their absence, because nothing knew they should have been present.
    **The shape is this epic's own, in the instrument that carries it.** `waves` decides a wave from the **derived** independence of node scopes — that is the whole point of it, and BDL-UX #232 was filed against reading an authored `refs:` line. But the set of beads it reasons over is **authored**: whatever the caller wrote on the command line. So the tool derives the hard half and inherits the easy half from a human typing ids at midnight.
    **Why the coordinator did not notice:** every plan it produced was internally correct. The waves were right, the serialisations were right, the media were measured. A plan over a subset is not a wrong plan — it is a right plan about a smaller world, and `waves` has no way to say *"you did not ask me about three beads that are ready under this parent."*
    **Expected:** `waves` can derive its own population — `--parent <epic-id>`, or "everything ready under this work item" — and when given an explicit list, says how many ready beads under the same parent it was **not** asked about. The second half is the cheaper one and is the same sentence the Gate now prints about the suite it does not run (BDL-UX #247).
    **Related:** #232 (an authored `refs:` line), #257 and #261 (the population `waves` compares is narrower than the change), and `beadloom-0mdo.78` — which is one of the three beads this defect lost.

267. ~~[2026-09-09] [MEDIUM] `issue-number check` returns a clean list over 2% of the log, because the leg that skips history never says how much of it it skipped~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** The RESOLVED line above holds, re-measured on this branch
    before the sweep: `beadloom issue-number check` printed `235 of 277 entr(ies) are below floor
    262` and named numbers 196 and 288 as unaccounted for. They are written here without a `#` on
    purpose: the check counts any `#N` in prose as stating the number, so a mention would silence
    the gap.

    **Severity:** medium (the verdict is honest about the EMPTY case and silent about the ordinary one, which is every project that adopts the allocator with a log already written)
    **Command:** `beadloom issue-number check`, and the `issue-log` step of `beadloom ci`
    **Context:** BDL-068 S6, `beadloom-l9ee`. The bead was deciding whether the log's entry BODIES should move to one file per entry, and the answer turns on how much of the log `beadloom-0mdo.66`'s ledger actually protects.
    **Measured on this repository:** the verdict read `240 entr(ies), 5 claim(s), floor 262` and then `No duplicate, unwritten or unclaimed number.` `_ledger_findings` skips every entry below the floor — `if entry.number < floor: continue` — so `unclaimed-number` entered **5 of the 240 entries the header names** and the pass read as a statement about all of them. The Gate line was the same shape: `240 entr(ies) uniquely numbered; 5 claim(s), floor 262`.
    **Why it matters:** the skip is deliberate and right — the floor is derived so a project's history is not retro-required to have been allocated (`beadloom-mr2l.72`'s class) — but BDL-068's own constraint is that the unresolved population is part of every answer, and a clean list is trusted and stopped at. The module already stated the ALL-OR-NOTHING case (`not_verified` when the ledger holds no claim) and had no words for the partial one, which is the case every adopter is in from their first allocation onwards. The related silence: `unaccounted` numbers were reported as a count, and a count is not something a reader can go and look for.
    **Expected:** the verdict names the population the leg did not enter, and names the numbers it cannot account for.
    **RESOLVED 2026-09-09 by `beadloom-l9ee` (BDL-068 S6).** `IssueNumberReport.entries_below_floor` carries the population; the command prints `235 of 240 entr(ies) are below floor 262: \`unclaimed-number\` did not enter them, and no claim holds their numbers`, the Gate line carries `PARTLY CHECKED`, and the unaccounted numbers are named rather than counted. **Observed while writing this entry, and deliberately not done:** quoting an unaccounted number in prose moves it into the mention population and silences its own report, because the check's corpus is the log that contains the entry describing the check. The number this log cannot account for is therefore left unquoted here so that it keeps being reported. The self-reference errs in the safe direction for the allocator — a number quoted anywhere is never handed out again — and in the unsafe one for this leg, which is why the leg reports rather than blocks. Neither leg is a finding — an unreached population is coverage — so no tree turns red on the upgrade. The clause is emitted only when there is something to qualify, because a summary that qualifies every log is one a reader stops reading.
    **Related:** #260 (this is the qualification that bead's decision rests on), #173 (a leg that read nothing must say so), the ledger `beadloom-0mdo.66` shipped.

265. ~~[2026-09-09] [MEDIUM] the graph is one file, so one writer per file is available here and is not taken~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** The RESOLVED line above holds. `.beadloom/_graph/` holds 113
    per-node files, and `beadloom-kqsv` is closed.

    **Severity:** medium (it removes a shared write rather than reporting it, and it changes every adopter's `.beadloom/_graph/` layout)
    **Tracker:** the bead filed by `beadloom-kqsv` — `bd show` it
    **Issue:** `.beadloom/_graph/services.yml` holds every one of this project's 100 nodes, so every bead that adds, renames or moves one writes the same file. `beadloom-kqsv` shipped the `graph-files` medium, which STATES the sharing and checks the one half a plan can observe — whether the node population the graph files declare is the one the index resolved its scopes from. It does not remove the sharing, and it cannot: the node a bead is about to add is in no graph the plan could read.
    **The primitive that would remove it** is the one `beadloom-0mdo.66` already took at the boundary for issue numbers — one writer per file, `O_CREAT|O_EXCL`, one claim file per number. Applied here it is one graph file per node. `onboarding/graph_files.each_graph_file` already globs `*.yml`, so the loader needs no change, and the serialisation BDL-UX #261 sketched — a bead's scope reaching the graph file its declared nodes are defined in — becomes both meaningful and non-noisy on the same act. Measured today it fires on every pair of every wave and collapses each to a wave of one, which is BDL-UX #245's failure mode.
    **The cost, stated rather than waved off:** 100 files where there is one, a `services.yml` whose comments group nodes by layer and would have to go somewhere, and every reader of that directory re-measured for 100 opens instead of one. Weigh it against the write rate: 8 of the 55 commits on `features/BDL-068` touch `services.yml`.
    **RESOLVED 2026-09-09 by `beadloom-0mdo.80` (BDL-068 S6).** `.beadloom/_graph/` now holds one file per node, named after the node, and every edge sits in a file named after one of its two endpoints — under its `src` by default, and under the NEW node when a bead adds one, since that is the placement that writes no existing node's file. `onboarding/graph_layout.py` states the property and reports the surface where a shared write is still possible; seven pins over this repository's own graph go red the day a node is appended to another node's file. **The cost was measured before the split was taken, over 100 nodes and 169 edges:** `load_graph` 61.34 ms to 66.40 ms, `each_graph_file` 50.24 ms to 55.44 ms, `beadloom reindex --full` 1895 ms to 1950 ms, and `lint --strict`, `doctor` and `status` unmoved because they read the index. **Nothing that was one pass became N** — every reader of the directory already globbed `*.yml` and iterated. The migration was text-level rather than a `yaml.safe_dump` round trip: all 161 comment lines and all 1146 content lines survive as written, and the loader produces identical node and edge rows before and after. What is not preserved is `git blame` through a 1-to-100 split. **The write rate the entry asked to weigh this against was re-read at the finer grain that decides it:** 7 of those 8 commits ADD a node, so the shared write was the common case and not a corner.
    **AND THE SERIALISATION THE SPLIT WAS SUPPOSED TO UNLOCK IS REDUNDANT, NOT MEANINGFUL — the opposite of what this entry predicted.** One node per file makes the node-to-file map injective, so "two beads whose declared nodes are defined in one graph file" holds exactly when the two beads declare the same node, which `conflict_between` already reports as `shared_node`. It was noise on a single-file graph and is redundant on a split one, and there is no layout between the two where it is neither. `TestTheSplitMakesTheSerialisationRedundantRatherThanMeaningful` is that measurement, and `beadloom-kqsv`'s pin for the reopening condition was retired rather than restated, so the fact has one home.
    **What did NOT change, deliberately.** `beadloom init` still writes one `services.yml` and a single-file graph stays valid for every reader, so no adopter is migrated and no migration command ships. One file is the easier thing to review once, and the shared write only matters when concurrent agents write the graph. What an adopter gets is the number, through the `graph-files` medium of `beadloom waves`, whose pass now names the file every node-adding bead writes with the count it holds, or says each node has a file of its own.
    **Related:** #261 (the medium this leaves in place), #260 (one writer per file, stated as the general property), the ledger directory `beadloom-0mdo.66` shipped.

264. ~~[2026-09-09] [MEDIUM] a population literal is a derivable fact with two homes, and every node-adding bead pays three hand edits for it~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.79` is closed. No `test_bead77_*` file remains,
    and the literals are replaced by a relation in
    `tests/self_check/docs/test_every_document_of_this_repository_is_in_one_space.py`.

    **Severity:** medium (it reddens CI for a bead that did not cause it, and the bead that did cause it correctly refuses to fix it)
    **Tracker:** the bead filed by `beadloom-kqsv` — `bd show` it
    **Issue:** `tests/test_bead77_kind_and_root_disagree.py` asserts `populations[SPACE_TO_BE] == 203`, `populations[SPACE_AS_IS] == 116` and `len(spaces.working_documents(REPO_ROOT)) == 58`, and `tests/test_reference_leg_syntax.py` asserts a reference count. Every one is a hand-maintained copy of a fact this project can derive, so any bead that adds a node or a planning document has to find and bump it.
    **Measured:** `beadloom-mr2l.72`'s comment records the third instance — adding one bug feature's BRIEF and ACTIVE reddened CI on three literals at once, none owned by the bead that caused them, the dev subagent correctly refused to edit outside its bead and the coordinator bumped them by hand. `beadloom-0mdo.59` and `beadloom-0mdo.63` then hit it again in one S6 wave: both added a graph node, both had to raise the same count, and `beadloom waves` reported `0 serialisations` for the pair. 7 of the 55 commits on `features/BDL-068` touch that one test file.
    **Expected:** the assertion states the RELATION the test is about — that the TO-BE and AS-IS populations partition the documents the spaces resolve, that no working document is counted twice — and derives the count rather than restating it. A test that has to be edited by every unrelated bead is not pinning a behaviour, it is pinning a snapshot.
    **Not a serialisation and not a medium:** one writer per file does not apply, because the file already has one writer per bead. The defect is one fact with two homes, which is what BDL-068 exists to remove; the answer is to delete the copy.
    **Related:** #261 (the population this was measured in), `beadloom-mr2l.72` (the same shape for `ROADMAP.md` and the issue log).

261. ~~[2026-09-09] [HIGH] a wave shares more than its focus document — the graph the plan is derived from, and a test's population literals~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-kqsv` is closed. `application/waves/media.py` states
    the `focus-document` and `graph-files` media, and the test population literals were removed
    (#264).

    **Severity:** high (one of the shared artifacts is the derivation's own input)
    **Tracker:** `beadloom-kqsv` — `bd show` it; the tracker is the source of truth for this entry's text
    **Issue:** measured across three S6 waves, `beadloom waves` reported `0 serialisations` while four artifacts were shared in fact: `ACTIVE.md`, `docs/services/components/cli-commands/DOC.md`, `tests/test_bead77_kind_and_root_disagree.py` (hand-maintained population literals any node-adding bead must bump), and `.beadloom/_graph/services.yml` — **the graph `waves` derives scope from**. A bead that adds a node writes the file the plan is computed from, so the plan cannot see that collision by construction.
    **Related:** #257 (the focus document), and `beadloom-mr2l.72`, whose comment already recorded the population-literal shape as three hand edits per feature.

259. ~~[2026-09-08] [LOW] a THIRD reader of a markdown table takes one header for a whole heading, and is guarded only by the words its rows happen to carry~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.77` is closed.
    `application/work_item_routing.py` reads the table through `doc_sync.tables.table_blocks`, the
    reader #213 and #244 were fixed in.

    **Severity:** low (the class is present and no instance exists today, because vocabulary is doing the work a boundary should do)
    **Command:** `beadloom task-init` routing, `beadloom config-check`
    **Tracker:** `beadloom-0mdo.77`; found by `beadloom-0mdo.46` while fixing the other two
    **Context:** BDL-068 S6 wave 5, from the fix for #244. #213 and #244 were the same sentence in two readers, hours apart; the search for a third found one.
    **Issue:** `application/work_item_routing.py::_routes_in` reads the composed `/task-init` routing table by matching the FIRST row whose leading cells equal the expected header, and then treats every table row anywhere below it as a route. A second table under the same heading contributes its rows to the first table's population, exactly as #213 and #244 did.
    **Why no instance fires today:** the reader discards a row whose second cell does not contain `simplified` or `full`, so a second table's header row and most of its data rows fall out. That is a vocabulary guard standing in for a boundary, and #213's own measured cause was that vocabulary cannot decide this — the entry blamed header words and the cause was one level below them.
    **Why it is LOW and not MEDIUM:** the composed `/task-init` command in this repository states one table under that heading, so nothing is currently misread, and the failure direction is under-reporting a route rather than inventing one.
    **Expected:** `_routes_in` reads its table through `doc_sync.tables.table_blocks`, the one place that now decides where a table starts, and stops depending on its rows' vocabulary to end one. Measure first: the change alters which rows a routing table contributes, so it needs its own before-and-after over the composed commands this project ships.

256. ~~[2026-09-08] [HIGH] a clean room can resolve the package under test to the MAIN tree, so a correctly-named room returns a verdict about a tree it does not contain~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** The NARROWED and CLOSED blocks above hold.
    `application/waves/room_env.py` builds a room-local `.venv` and installs the room's own
    sources, and `beadloom-0mdo.74` is closed.

    **Severity:** high (the failure #235 was filed for, surviving the fix that was believed to close it)
    **Command:** the clean-room convention; `beadloom clean-room` as of `beadloom-0mdo.37`
    **Tracker:** routed to S6, beside `beadloom-0mdo.38` (#236)
    **Context:** measured by `beadloom-0mdo.68` in BDL-068 S6 wave 2, in a room whose directory name was already bead-unique.
    **Issue:** the run used `uv run --project <main tree> pytest` from inside the room, and the editable install resolved `beadloom` to the **main tree's** `src`. The room then reported a failure caused by the *neighbour's* uncommitted CLI command — a clean-room verdict about a tree the room did not contain.
    **Why it is worse than #235 was:** #235 was two agents sharing a directory, and the fix was to make the directory unshareable — `beadloom-0mdo.37` shipped exactly that hours earlier, with an exclusive `mkdir`. This failure passes through a correct, exclusive, bead-named room. The isolation the name provides is of the *files*; nothing was isolating the *interpreter's import path*, and no report distinguishes the two.
    **The room needs its own environment:** `uv venv` plus `uv pip install -e .[all,dev]` inside it. Measured: with `.[dev]` alone, four TUI tests error on collection — which is BDL-UX #236 (a room's verdict is decided by extras the convention never names) meeting this one, and is why the two belong in the same slice.
    **Two measurements added 2026-09-08 by `beadloom-0mdo.38`, so `.74` starts from facts rather than from this entry's estimate.** *First, half of this entry is already closed and was verified rather than argued:* `beadloom-0mdo.37`'s `room_invocation` hands back `PYTHONPATH=<room>/src <the project's own .venv python> -m pytest <room>/tests`, and run in this bead's room `import beadloom` printed a path **under the room**. `PYTHONPATH` precedes the editable install's own finder on `sys.path`, so the failure this entry names does not occur when the invocation the command hands back is the one used. What survives is the environment, not the import path. *Second, the collection failure is four MODULES and not four tests:* with `.[dev]` alone, `tests/tui/` contributes 3 modules that skip cleanly on `could not import 'textual'` and 1 (`test_context_scroll.py`) that stops the collection with an error, and the run collects 8859 items against 9222 under `.[all,dev]`.
    **And the cost is measured, so it is not the reason to decide either way.** On a warm `uv` cache, macOS/APFS: `uv venv` **0.04 s**, `uv pip install -e '.[all,dev]'` **3.6 s**, `.[dev]` alone **0.5 s**, for a room of **160 MB apparent** — APFS clones from the cache, so the marginal bytes are near zero here and are not on a filesystem without cloning. Against a 7-minute suite run and several rebuilds per bead, per-room environments are affordable. What is left to decide is which extras, and #236's answer gives that a derivation to start from: the extras this project's own legs declare, not a constant.
    **Expected:** `beadloom clean-room` owns the environment as well as the directory, since `beadloom-0mdo.37` has just made it the single place that answers this question. A room that resolves the code under test to somewhere else is not a room, and the verdict it returns cannot be told from a real one by reading it.


    > **NARROWED 2026-09-08 by `beadloom-0mdo.38`, which measured it rather than inheriting it.**
    > The import-path half is **already closed** by `beadloom-0mdo.37`'s invocation: `import beadloom`
    > inside that bead's room printed a path **under the room**. So the severity above is overstated
    > — a room built by `beadloom clean-room` does not resolve the package to the main tree, and the
    > failure this entry describes belonged to a hand-built room using `uv run --project <main tree>`.
    > **What survives is the environment half**, which `beadloom-0mdo.74` owns: the room needs its own
    > venv, and the cost is now measured rather than feared — `uv venv` 0.04 s, `uv pip install -e
    > '.[all,dev]'` 3.6 s warm, 160 MB apparent.
    > **The coordinator filed this at HIGH from an agent's report without checking whether a fix
    > landed hours earlier had already covered part of it.** That is the same shape as #194, #237 and
    > #164 — an entry written from a failure's appearance and not re-derived — committed by the person
    > who wrote those three withdrawals up. The entry is narrowed rather than withdrawn: the
    > environment half is real.

    > **CLOSED 2026-09-09 by `beadloom-0mdo.74`, on the narrowed half.** `beadloom clean-room` now
    > creates a virtual environment inside the room and installs the room's own sources into it, and
    > `room_invocation` names that interpreter. So the room isolates the environment as well as the
    > files, which is the guarantee the name never gave.
    > **Which extras, and the reading that was measured and rejected.** The extras are the UNION of
    > every extra any leg of this project's workflows installs, read from the TYPED install step
    > (`rooms.leg_installs`) rather than from the satisfied set, which needs the analysed distribution
    > installed under the running interpreter and is unresolved for a project this tool is merely
    > pointed at. The MODAL set was tried first and is wrong here: of the 8 installing jobs
    > `leg_installs` reports on this repository, four install `dev, languages` to build a site or run
    > a release gate and two run the suite, so the commonest environment is the one no suite verdict
    > is taken under. The union is taken because the two errors are not symmetric — a missing extra
    > removes tests from a run WITHOUT failing it, a surplus one removes nothing.
    > **The cost, re-measured at HEAD rather than inherited.** Warm `uv` cache, macOS/APFS: `uv venv`
    > **0.082 s**, `uv pip install -e` **1.07 s** for the union (`dev, graphql, languages, mutation,
    > tui, watch`, 169 MB) against **1.78 s** and 160 MB for `.[all,dev]`; the room is **184 MB**
    > apparent. The surplus the union buys is 9 MB and no time. Against a seven-minute suite the whole
    > step is under half a percent, so it is **paid per room and never cached**: an environment kept
    > outside the room and reused is a directory two rooms share, which is #235 again. `uv`'s own
    > package cache is the reuse that matters and is content-addressed, so it cannot carry one room's
    > source into another.
    > **Without `uv` it is not the same measurement:** `python -m venv` 1.84 s plus `pip install -e`
    > 39.6 s over the same tree, about thirty times. The room records which installer built it, and a
    > failure is reported rather than retried under the other one.
    > **A room that could not build one is a FINDING and never a refusal** — the files are isolated
    > either way — and it names the interpreter its verdict will be taken under instead, so
    > `beadloom clean-room` exits 1 rather than printing a room a reader assumes has its own. The
    > effect on `beadloom-uzck` is stated rather than acted on: a rebuild now pays the install again,
    > so the argument for not retyping 16 `--carry` flags is stronger than when that bead was filed.

255. ~~[2026-09-08] [MEDIUM] `beadloom impact` crashes with an unhandled SyntaxError on a target that EXISTS but is not Python, while an absent path is reported cleanly~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.73` is closed. Measured by the audit in a
    scratch copy: `beadloom impact .claude/CLAUDE.md` exits 0 with `[unreadable-target] ... its
    suffix is .md and this derivation reads .py source`, and prints no traceback.

    **Severity:** medium (the derivation cannot be pointed at the documents this epic's last slice is about, and it fails by traceback rather than by verdict)
    **Command:** `beadloom impact <path>`
    **Tracker:** routed to S6
    **Context:** found by `beadloom-0mdo.72` while deriving S6's axes — that is, by using the instrument for the job the slice exists to do.
    **Issue:** given a path that exists and is not Python, `impact` exits 1 with an unhandled `SyntaxError` out of `ast.parse` at `src/beadloom/application/impact/axes.py:129`. An **absent** path is handled and reported cleanly. So the failure is worse for the case that is more likely to be a real request: a reader pointing the tool at `CLAUDE.md`, the issue log or a role template gets a traceback, while a typo gets a sentence.
    **Why it matters beyond a rough edge:** it is why S6's own axes derivation reaches **0 of its subject's 862** `beadloom <subcommand>` instruction sites across 68 non-Python artifacts and 11 170 lines. The slice about the flow's own documents cannot ask the derivation about a document at all. S5's equivalent ratio was 14 of ~261; this is zero of everything.
    **This project's own rule applies to its own tool:** a target the derivation cannot read is `unresolved` and says so — the distinction this epic has now shipped ten times. A traceback is not that distinction; it is the absence of one.
    **Expected:** a non-Python target is a verdict, not a crash. Whether `impact` should eventually derive anything from a markdown or YAML artifact is a separate and larger question — answer the crash first, and state the second rather than sliding into it.

254. ~~[2026-09-04] [HIGH] a guard that cannot evaluate itself blocks every write, including the one that would repair it — the session is unrecoverable from inside~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.60` is closed.
    `application/guards/invocation.py` routes a guard that cannot evaluate itself to
    `_unresolved`, which permits at the harness warning code. Read from source, not measured live.

    > **Renumbered from #253 to #254 on 2026-09-05, by the S5 review's Major 2.** Two entries were
    > filed as #253 on the same day by two agents working the same slice: the LOW dependency-release
    > entry above and this one. The LOW entry keeps the number — it already had five citations in
    > `.beadloom/config.yml` and three in `ACTIVE.md`, all committed, while this one had none in any
    > file. **Commit `050d63ac`'s subject still says #253 and means this entry**; that is history and
    > is left alone rather than rewritten.
    > **This is the third instance of one class in this project**, after the duplicate #211 and the
    > #216-#232 run of bead titles carrying numbers the log never received. It is also exactly the
    > defect `beadloom-0mdo.53` closed for the TRACKER hours earlier — a number authored before it is
    > allocated, kept in two places — reappearing in the log, which has no allocator at all. The RFC
    > already names it as S6's subject (`mr2l.91`); S5 is the slice that produced the duplicate the
    > check was proposed for, which is the argument for building it rather than a reason to wait.

    **Severity:** high (an agent session wedges with no self-heal, and the state that wedges it is an ordinary mid-refactor moment)
    **Command:** `beadloom guard bead-claimed`, the emitted `.claude/settings.json` `PreToolUse` binding
    **Tracker:** routed to S6
    **Context:** hit by `beadloom-0mdo.51` during BDL-068 S5, splitting `src/beadloom/services/bd_seam.py` into a package. `git mv` succeeded; the very next call — creating `__init__.py` — was blocked. Between the two the package does not import.
    **Issue:** `guard_probes.py:79` reaches the tracker by importing `beadloom.services.bd_seam` from the editable install rooted at the working tree. While that import fails the guard cannot answer, and a guard that cannot answer **blocks**. Its own remediation reads *"fix the reported error, then re-run"* — it asks for a file write it has just disabled.
    **Measured, from two independent sessions:** `Bash`, `Write` and `Edit` are all on the guard's surface and all return the same `ImportError`; `Read` is not, which is the only reason the proposed repair could be checked before asking a human to type it. There is no escape from inside: no env var, no marker and no path exclusion is reachable, because the failure is raised **before** any path or command analysis runs. **A human ran one heredoc in their own shell. Nothing else cleared it.**
    **The uncomfortable half, and it is ours:** BDL-068 S4 widened the matcher to include `Bash` (`beadloom-0mdo.31`), which was correct and is the whole of #170. Before that, a shell write slipped past the guard and could have repaired it. So closing a real coverage hole converted a recoverable failure into a dead end, and the improvement is what removed the last exit.
    **It is #170 asked in the other direction.** That entry asked *which write paths can this guard not see*. This asks *what does a guard do when it cannot answer about itself*. S4 taught four instruments to say `NOTHING TO CHECK`, `not compared`, `not_covered` and `unresolved`; this one says `ERROR` and stops the world.
    **Not exotic.** Any refactor leaving the package momentarily unimportable wedges a session the same way: a module split, a renamed symbol, a syntax error saved mid-edit.
    **Expected — the shape, not the instance.** A guard that cannot evaluate itself is `unresolved`, and an unresolved guard **warns and permits** rather than blocking, saying loudly that it checked nothing. A gate that blocks on its own inability is not strict, it is unavailable. If some inability must block, it must leave a reachable repair path, and `Read`-only is not one. Consider also isolating the probe from the tree it guards, so editing Beadloom cannot disarm the guard that watches the edit.
    **Related:** #174 and #175 (a check reporting its own inability in a form nobody can act on) are the same family; #170 is its other direction.

253. ~~[2026-09-04] [LOW] a scanned document cannot say which release of a DEPENDENCY a measurement was taken on, because every semver token is read as a claim about this project's version~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** The RESOLVED line above holds. `doc_sync/version_subjects.py`
    exists, `.beadloom/config.yml` declares `docs_audit.subjects`, and `beadloom-0mdo.63` is
    closed.

    **Severity:** low (one suppression per sentence, and the suppression route is declared, dated and checked — but the class recurs for every adopter who documents a dependency's behaviour)
    **Command:** `beadloom docs audit`
    **Context:** BDL-068 S5, `beadloom-0mdo.39`. `docs/domains/application/README.md` gained the sentence "Measured on bd 1.0.4 in an isolated rig with every exit code read without a pipe", which is what makes the landing-lock measurement answerable at all.
    **Measured:** `docs audit` reported `1 stale fact(s)` — `README.md:56 version mentioned 1.0.4, actual 3.0.2` — and the Gate went red on it. `_extract_versions` matches every `\bv?\d+\.\d+\.\d+\b` outside a pin, so it has no notion of WHOSE product a version belongs to.
    **Why it matters:** this project requires every measurement to name the room it was taken in, and the version of the tool under measurement is part of that room. The audit currently makes the two rules contradict: a document either states which release it measured, or it passes. The two existing suppressions of the same family cover an EXAMPLE token (#190) and a PAST TENSE (#205); this is a third form — another product's number — and it is the one an adopter meets first, because documenting a dependency's behaviour is ordinary.
    **Expected:** a version token attributed to a named product is not read as this project's version. The attribution is present in the text every time (`bd 1.0.4`, `Python 3.13.7`, `mcp>=2.0`), so this is a token-boundary question rather than a semantic one — the same shape as the clause-scoped matching that retired three triples in BDL-061.45.
    **Workaround, in force:** two `docs_audit.ignore` triples with their reason, in `.beadloom/config.yml` — one for `docs/domains/application/README.md` and one for `docs/services/cli.md`. Needing two of them for ONE measurement inside ONE bead is the evidence that this is a class and not an instance: every document that describes what a dependency was measured to do needs its own. Each goes inert if its sentence is deleted, and `TestEverySuppressionStillSuppresses` reports it the day it does.

    **RESOLVED 2026-09-09 by `beadloom-0mdo.63` (BDL-068 S6).** A version is now attributed to the nearest subject NAME to its left inside its own clause, and only a version whose nearest name is this project's — or that has no name at all — is compared against this project's version. The vocabulary of names is derived from what a project already declares (every distribution in `pyproject.toml` / `package.json` / `Cargo.toml`, the interpreter families implied by `requires-python` / `engines.node` / `rust-version`, and `git` when the project is a git repository) and configured per NAME in `docs_audit.subjects` for what no manifest carries. **Measured with a real `DocScanner` over the audit's 68-document surface: eight of the ten version triples went inert and were retired, and the 13 tokens they covered are now reported as `bd x12, git x1` under `attributed_versions` rather than silenced.** One `docs_audit.subjects` entry — `bd` — replaced nine of them.

    Two things this fix deliberately does NOT cover, stated rather than assumed: the example token `v2.2.0` in `docs/services/cli.md` (a version MENTIONED rather than used — see #190 below) and `3.0.0` in `docs/guides/architecture-model.md` (this project's OWN past version — #205). Both keep their triple, and the config records why.

    **Related:** #190 (its foreign-subject face is absorbed here; its example-token face is not), #205 (the past tense, open).

252. ~~[2026-09-04] [MEDIUM] a composed role is missing from the entry-point document that enumerates roles, and no check asks whether it is there~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.59` is closed. `onboarding/role_map.py` exists,
    `config-check` prints `Role map: 5 composed role(s)`, and the shipped `CLAUDE.md.txt` names
    `explore`.

    **Severity:** medium (an adopter's agent reads the entry point to learn what roles exist, and learns four of five)
    **Command:** `beadloom setup-agentic-flow`, `beadloom config-check`
    **Tracker:** routed to S6
    **Context:** noticed by the owner reading `src/beadloom/onboarding/templates/agentic_flow/CLAUDE.md.txt`, then measured.
    **Measured:**

    ```
    explore.md.txt                          the role template exists
    commands/coordinator.md.txt             explore x4
    commands/task-init.md.txt               explore x4
    .claude/agents/explore.md               composed

    CLAUDE.md.txt      (shipped)            explore x0
    .claude/CLAUDE.md  (composed, here)     explore x0
    ```

    **Issue:** `Explore` shipped in BDL-068 S1 as a composed role and is used by two slash skills. `CLAUDE.md` is the document that calls itself the entry point, whose §0.0 draws the role map and whose §4 is the Agent Roles table. Both list four roles. So the role exists, two skills invoke it, and the map an agent is told to read first does not know about it.
    **What already checks, and what it checks instead:** `config-check` reports `On disk: 5 role file(s)` — it counts `explore` — and checks two things, neither of which is this. It compares composed adapters against the compositions this flow would write (drift), and it checks that a declared duty reaches the composed core of every role it names, in both directions (`beadloom-0mdo.27`, shipped in S4). Nothing asks whether every composed role is NAMED in the document that enumerates roles.
    **Why it is the same family and still a third direction:** #228 was "a duty declared for a role does not reach that role's core". This is "a role that exists does not reach the document listing roles". `.27` built the duty↔core check; the role↔map check is one more edge of the same graph and was not built because nobody had added a role since the map was written.
    **Expected:** `config-check` derives the role set from what `role-composer` composes and asserts that each one is named in the composed `CLAUDE.md`, reporting a role the map omits and a map entry no role backs. Both directions, like `.27`. Then fix this instance — `Explore` belongs in §0.0's map and §4's table, in the shipped template and therefore in every adopter's composed copy.
    **Not a documentation chore.** Fixing only the text leaves the next role in the same position, which is precisely the argument `beadloom-0mdo.12` made for refusing to split a duty from its check.

251. ~~[2026-09-04] [LOW] `sync-check` reports nine surface-drift warnings on the tree that a freshly reindexed clean room reports as `[ok]`, and a tree reindex does not clear them~~ **CLOSED 2026-09-29 (no longer reproduces, cause never found)**

    **Closed 2026-09-29. It no longer reproduces, and its cause was never found.** The audit ran
    `sync-check` on a full copy of the repository with its own index (529 `[ok]`, 0 surface-drift
    lines, rc 0) and in a reindexed `git archive` room (every `watches=` document `[ok]`). Nobody
    established which of the two original answers was right, and `beadloom-0mdo.46` records that
    #251 was not investigated. If a tree and a room disagree like this again, reopen this entry
    rather than filing a new one.

    **Severity:** low (warn-level, pre-existing, and untouched) — recorded because the two rooms disagree, not because the warnings matter
    **Command:** `beadloom sync-check`, `beadloom reindex`
    **Context:** observed by `beadloom-0mdo.58` while deriving S5's axes in a room built from `git archive HEAD` at `b350f6b` and reindexed there.
    **Issue:** the tree reports nine surface-drift warnings; a clean room built from the same commit and reindexed reports `[ok]` for all nine. Re-running `reindex` on the tree does not clear them. So the freshness answer depends on which room asked, and the room that says less is the one built from the committed state.
    **Why it is worth an entry at `warn`:** this project's whole verdict discipline rests on a clean room and the tree being two different claims about the same code, with the tree being the stricter one. Here the tree is stricter for a reason nobody has established, and "stricter for an unknown reason" is indistinguishable from "wrong" until someone looks. Same family as #163 and the S4 docs-wave finding, where `sync-check` was green over real prose drift: the freshness fact models something adjacent to the question.
    **Expected:** establish which of the two answers is right, then either the tree stops reporting nine things the committed state does not carry, or the room stops missing them. Do not silence either side first.

250. ~~[2026-09-04] [MEDIUM] a node is approved into a work item's axes by having been SWEPT, so a `Derived by` field silently overrides an explicit `no`~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed by `beadloom-0mdo.72` (S6). `WorkItemAxes.approved` in
    `application/waves/models.py` returns only the kept rows, and a swept target becomes
    `AXIS_NOT_DERIVED` or `AXIS_RULED_OUT`.

    **Severity:** medium (a path into the approval list that no one chose, in the list `scope-check` compares every commit against)
    **Command:** `beadloom axes`, `beadloom waves`, `beadloom scope-check`
    **Context:** found by `beadloom-0mdo.58` while deriving S5's axes — the first slice whose targets are files it READS rather than files it changes.
    **Issue:** `WorkItemAxes.approved` is `kept | targets`, and `_agreement` checks `approved` first, so a row marked `no` in the scope column is still approved when it appears as a derivation target. `doc-spaces` and `intent-reader` are in BDL-068's approved set today for that reason alone — they were swept, not kept.
    **Why the rule was right until it wasn't:** it assumed a slice changes what it derives from, which held for S1 through S4. S5's subject is where this project *calls* `bd`, so its `impact` targets include files it only reads. The assumption is now false and nothing announced the change.
    **Same family as #244**, filed hours earlier: both are entries reaching the approval list without anyone writing them there. #244 arrives from a table header; this one arrives from a field meant to record provenance. The approval list is what `scope-check` judges every commit against, so a name nobody chose is a name every commit may touch.
    **Expected:** `approved` follows the scope decision and nothing else. A target that was swept and ruled out is a target that was swept and ruled out; provenance is not consent.

249. ~~[2026-09-04] [MEDIUM] `ci.yml` names a locale macOS does not have, so anyone reproducing that leg locally measures the C row twice~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed as the entry's Expected (b) by `beadloom-0mdo.50` and
    `.85`. The name in `ci.yml` stays, because it is the Linux name. Under
    `LC_ALL=en_US.ISO-8859-1` on macOS, `beadloom rooms` now says the locale asked for did not
    apply (`LOCALE_ASKED_DIMENSION` in `application/rooms.py`).

    **Severity:** medium (the reproduction silently succeeds at measuring the wrong room, which is worse than failing to run)
    **Command:** the `tests-locale` matrix in `.github/workflows/ci.yml`; `beadloom rooms`
    **Tracker:** `beadloom-0mdo.50` (#248), same area
    **Context:** measured by `beadloom-0mdo.49` while entering the 8-bit room to fix PR #61's red leg.
    **Issue:** the matrix declares `en_US.ISO-8859-1`. That spelling is not a locale macOS has; setting it silently falls back to ASCII. So a developer reproducing the 8-bit leg with the name CI uses runs the **C** room a second time and reports it as the 8-bit one. The real 8-bit room on this platform is `en_US.ISO8859-1`, without the hyphen.
    **Why it is not merely a typo:** the two rooms differ in exactly the behaviour the leg exists to test. Under C, `beadloom scope-check`'s `Declared axes: NOT CHECKED — …` line carries three non-ASCII bytes; under a real 8-bit locale, `console_streams.tolerate_unencodable_output` degrades the em dash to a literal ASCII `\u2014` and all 540 bytes become ASCII. A test whose premise depends on the child's bytes therefore behaves differently in the two rooms — which is how PR #61 shipped a leg that was green in one and red in the other.
    **`ci.yml` already knows this can happen:** its anti-vacuity step exists to catch a locale that degraded rather than applied. That step protects the CI legs. Nothing protects the developer reproducing them, and the reproduction is where the room census claims its value.
    **Expected:** the room's name is the one the platform answers to, or the census says which spelling it resolved and whether the locale applied or degraded. A room that silently becomes a different room is a phantom room, and `beadloom rooms` is the instrument that should refuse to report it as entered.
    **Related:** #248 (the census carries no locale dimension at all), and the reason this was found rather than reasoned about — the fix that closed PR #61's leg was verified in three rooms, and this is the difference between two of them.

245. ~~[2026-09-04] [MEDIUM] the `unguarded_axis` remedy, followed literally, gives every bead one scope and collapses every wave to a wave of one~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.46` is closed. The `unguarded_axis` remedy in
    `application/waves/models.py` tells each bead to derive its own `refs:` with `beadloom impact`
    inside the `## Axes` ceiling, which is that ceiling and not any one bead's scope.

    **Severity:** medium (a correct verdict followed by advice that would switch off the parallelism the command exists to plan)
    **Command:** `beadloom waves`, `beadloom axes <doc> --refs`
    **Tracker:** `beadloom-0mdo.46`, routed to S6
    **Context:** BDL-068 S4's fix cycle, immediately after the RFC's `## Axes` section was populated at epic scale for the first time.
    **Issue:** on an `unguarded_axis` finding `waves` prints *"generate each bead's `refs:` from the `## Axes` section of <the RFC>"*. `beadloom axes <doc> --refs` prints ONE line generated from every row kept in scope — 24 nodes on this epic — and there is no per-bead selection; the help text confirms the unit is the work item. Performed exactly, the remedy hands every bead in the epic an identical 24-node scope, `shared_node` fires on every pair, and every wave becomes a wave of one.
    **The root is a level confusion, not a typo:** a work item's axes are the UNION of its slices' — the RFC says so — while a bead's scope is a SUBSET chosen for that bead. One document holds the union; nothing holds the per-bead subset, and `--refs` cannot invent it. CONTEXT Q1 ("a bead's `refs:` is generated from the document") is right; the selection step between the two is what is missing.
    **Same class as #234**, closed in this same epic: a correct verdict followed by a remedy that does not follow the cause down as far as the reason does. There it would have authored a scope; here it would disable every parallel wave. A remedy standing beside a correct verdict is the line nobody re-reads.
    **Expected:** either the section records which rows belong to which bead, so `axes --refs <bead-id>` can answer, or the remedy stops prescribing an action that has no correct form and states instead which comparison it could not make. Do not ship it unchanged — it is advice to make the tool useless, printed by the tool.

244. ~~[2026-09-04] [MEDIUM] a second markdown table in `## Axes` contributes its header row as an approved node named `Node`~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.46` is closed. `doc_sync/tables.py` parses each
    table on its own, and the audit measured `read_axes_section` over a two-table section
    returning no `Node` row.

    **Severity:** medium (a phantom entry in the list `scope-check` compares every commit against)
    **Command:** `beadloom axes`, `beadloom waves`, `beadloom scope-check`
    **Tracker:** `beadloom-0mdo.46`, routed to S6
    **Context:** found by `beadloom-0mdo.44` while appending S4's 28 rows to BDL-068's `## Axes`. Measured after the append: `beadloom waves` reports `29 node(s) approved … 1 axis row(s) name no node`.
    **Issue:** `read_axes_section` takes the header row of a SECOND table in the section as data, producing an approved node literally named `Node`.
    **Why the document invites the second table:** the RFC's own per-slice union rule says each slice appends its rows with its own `Derived by` / `Measured on` line — which is naturally a new table, not more rows under one header. The parser's one-table-per-section assumption is contradicted by the document rule this project wrote for itself, and the contradiction can only appear once an epic reaches its second slice, which is why it survived S1.
    **Why a phantom here is worse than elsewhere:** the approval list is what `scope-check` compares commits against. A name nobody chose is a name every commit is allowed to touch.
    **Expected:** a row whose cells are a table header is not a row. Fix this before #245 is evaluated — that finding cannot be judged honestly while this one injects a node nobody wrote.

243. ~~[2026-09-04] [MEDIUM] re-copying changed files into a room that has already been reindexed manufactures a stale-doc failure that looks exactly like a defect~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Closed by `beadloom-0mdo.41` and `beadloom-uzck`. `beadloom
    clean-room <bead>` derives the room from the bead and refuses a directory it did not create,
    and `--rebuild` replaces a room rather than refreshing it (`application/waves/clean_room.py`).

    **Severity:** medium (a false red in the measurement whose whole purpose is to be trusted, and the false red is indistinguishable from a true one)
    **Command:** the clean-room convention (`git archive HEAD` + only your files), BDL-UX #181, #235, #236
    **Context:** BDL-068 S4, `beadloom-0mdo.41`, met and measured rather than reasoned about.
    **Issue:** an agent that has already built and reindexed its room, then edits a file and copies the new version in, gets a SECOND failure — `test_bead15_s3b_coverage`, `sync-check` exit 2, `stale: 2` — which does not reproduce at pure HEAD. The copy postdates the room's own doc-freshness baseline, so the room correctly reports the file as changed since it was last attested. Nothing is wrong with the change. The failure is produced by the room's lifecycle and is shaped exactly like a defect in the work being measured.
    **Why it belongs with #235 and #236:** those three are the whole isolation story of a clean room and all three were assumed rather than checked — #235 the room may contain a neighbour, #236 the room's dependency set is unstated so its verdict is not reproducible, #243 the room is not re-enterable and nothing says so. A convention that is only correct when performed exactly once, without saying so, is a convention that will be performed twice.
    **Expected:** a room is BUILT, never refreshed. The agent that met this rebuilt from scratch and the pristine room gave the same one-failure verdict as the first, which is the check that makes this an entry rather than a guess. The durable form is the one #235 already proposes: a command that creates the room and refuses a directory it did not create empty — which makes re-entry impossible rather than merely discouraged, and answers both entries at once.
    **Workaround (in use):** rebuild the room after any edit. Do not re-copy, do not re-sync.

241. ~~[2026-09-04] [MEDIUM] `config-check` reports a duty delivered to five roles on a project holding no role files, and does not say which question it answered~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.41` is closed. `config-check` states that its
    duty count is over the composition the flow would write, not the role files on disk, and
    reports the role files on disk on a separate line.

    **Severity:** medium (adopter-facing: the reassuring output is produced by the state in which nothing is protected)
    **Command:** `beadloom config-check`
    **Tracker:** `bd show` the S4 fix bead
    **Issue:** on a project with no role files on disk, `config-check` prints `Duties: 1 declared, checked over 10 composed artifact(s)` and `no blocking drift`. It judges the COMPOSITION rather than the artifact, which is a defensible choice — `--fix` writes compositions, and drift covers the scaffolded case — but the choice is nowhere stated and the printed sentence does not say which of the two questions it answered. On a scaffolded project the pair is sound; that was tested rather than assumed.
    **The root, shared with #239:** `beadloom-0mdo.31` and `beadloom-0mdo.27` landed in the SAME WAVE of BDL-068 S4 and answered one question in opposite ways. `.31` reads the artifact on disk and reports `unresolved` when it is missing, with the reason recorded and the reasoning stated. `.27` judges the composition and does not state that it did. Neither agent could see the other. This is the one place the slice's eight instruments disagree, and #239 and #241 are its two consequences.
    **Expected:** each instrument states which question it answered, in the sentence it prints. Then the divergence is a visible design choice instead of two commands that look like they agree.

240. ~~[2026-09-04] [MEDIUM] the commit hook's typed leg is gated by a hand-written `^(src|tests)/` regex and prints nothing at all on a flat-layout project~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.42` is closed. The hook's typed leg selects
    Python files by kind, not by a `^(src|tests)/` location (`services/commands/docsync.py`).
    Residue recorded on `.42`: `.pyi` files are outside the population, and the ruff leg still
    discards stderr.

    **Severity:** medium, and adopter-facing — **this repository cannot observe it**, being src-layout, which is why it survived the bead that built it
    **Command:** the pre-commit hook's type-check leg (`beadloom install-hooks`)
    **Tracker:** `bd show` the S4 fix bead
    **Issue:** the leg selects the files it will type-check with a literal `^(src|tests)/` path regex. A project whose package sits at the repository root — the flat layout, which is common and which `beadloom impact` already has a filed defect about (#225) — matches nothing, and the leg prints NOTHING. Not "no typed files staged", not a skip: silence.
    **Why it is the slice's own shape, one level up:** `beadloom-gsal` fixed exactly this defect in the same leg — it replaced a hand-written typed surface with one derived from `pyproject`, citing `beadloom-mr2l.82` shipping a hand-written list that `pyproject` then moved out from under. The derivation landed and the GATE ON IT stayed a spelling. A rule stated as a shape, reached through a filter stated as a spelling.
    **Expected:** the gate is derived from the same source as the surface. If `pyproject` says what is typed, nothing else needs to say where it lives.

239. ~~[2026-09-04] [MEDIUM] `guard --liveness` prints `0 of 0 write path(s) bound`, and an empty population reads as full coverage~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.41` is closed. `application/guards/surface.py`
    reports `NOTHING TO CHECK` for an empty write-path population instead of `0 of 0 write path(s)
    bound`.

    **Severity:** medium (the phantom gate, in the instrument built during this slice to report exactly that class)
    **Command:** `beadloom guard --liveness`
    **Tracker:** `bd show` the S4 fix bead
    **Issue:** `surface.build_surface` correctly reports `unresolved` when a source cannot be READ — its docstring states the rule outright: "'100% of the zero tools I found' is the most confident way to state it". But an EMPTY population is not an unreadable one. Role adapters that exist and grant nothing produce `grants={}`, no error, and `covered == (0, 0)`; the renderer prints `surface (claude): 0 of 0 write path(s) bound, matcher(s) '...'` with no line saying the population was empty. Reproduced three ways, each a state an adopter reaches without doing anything wrong.
    **Why it is worth the entry:** `beadloom-0mdo.31` shipped this instrument in BDL-068 S4 to answer "what fraction of edit events could this binding have seen?", and got the unreadable case exactly right while leaving the empty case reading as a pass. The check that exists to find phantom gates has one.
    **Expected:** an empty population prints differently from a covered one. `0 of 0` is not a fraction, it is the absence of a denominator, and the report needs a word for that — the same distinction `beadloom-0mdo.32` shipped for unowned paths (`not compared`, never `agrees`) two waves earlier in the same slice.

238. ~~[2026-09-04] [LOW] this repository's own `.gitignore` drifted from the ignore block Beadloom emits, and nothing compares the two~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.40` is closed. `.gitignore` carries
    `.beadloom/guard-firings*.jsonl`, and `config-check` compares the ignore block on disk against
    the emitted one (`ignore_block_findings` in `onboarding/ignore_block.py`).

    **Severity:** low here, medium for an early adopter (an upgrade adds a written file that the ignore block written at `init` time does not name)
    **Command:** `beadloom init` / `beadloom config-check`, `onboarding/ignore_block.py`
    **Context:** BDL-068 S4. `.beadloom/guard-firings.1.jsonl` appeared as an untracked file during wave 3 and `beadloom waves` would have reported it as a path owned by no bead. It appeared now, and not earlier, because `beadloom-0mdo.31` widened the guard matcher to include `Bash` in the same slice, so firings roughly tripled and the log rotated for the first time.
    **Issue:** the pattern this project SHIPS is already correct — `ignore_block.py:95` emits `.beadloom/guard-firings*.jsonl`, a glob, and its own docstring explains the rotation it covers. This repository's `.gitignore` carries `.beadloom/guard-firings.jsonl`, the exact filename, written before rotation existed and never re-derived. So the product is right and its own repository is stale, and the only reason anyone noticed is that an unrelated bead made the rotation happen.
    **Why it is the epic's own shape:** a rule stated as a SPELLING rather than as a SHAPE, in the one file where nobody looks for rules. And a second layer: the ignore block is GENERATED for an adopter and hand-maintained here, so the two can only agree by coincidence. An adopter who ran `init` before the rotation feature has the same stale line and nothing will tell them either.
    **Expected:** `config-check` compares the ignore block on disk against the block the current version emits, and reports the drift — the same both-directions check `beadloom-0mdo.27` built for role duties, applied to the other thing `init` writes into a repository it does not own. Fixing this repository's line is the instance; the check is the class.
    **Fixed (instance):** `.gitignore` now carries the shipped glob. The class is filed as a bead under S6.

235. ~~[2026-09-03] [MEDIUM] the clean-room instruction names a fixed directory, so two agents in one wave build one room and both call it clean~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-0mdo.37` and `beadloom-67t1` are closed. The
    condition this entry kept itself open on shipped: `beadloom clean-room <bead>` derives the
    room's path from the bead and refuses a directory it did not create.

    **Severity:** medium (the whole product of a clean room is isolation, and the failure looks like a set of unrelated red tests rather than like a room problem)
    **Command:** the clean-room convention every launch prompt carries (`git archive HEAD` + only your files), BDL-UX #181
    **Context:** BDL-068 S4 wave 1, `beadloom-0mdo.27` and `beadloom-0mdo.31` running concurrently. Both agents are handed a session-scoped scratchpad directory, and the convention names the room after the concept rather than after the bead, so both built `<scratchpad>/cleanroom`. Reconstructed from mtimes: `.31`'s `git archive HEAD | tar -x` landed at 22:53, `.27` copied its own untracked files in at 23:16, `.31` copied its files at 23:26.
    **Issue:** the run `.31` then took reported 8 failures. Five were `.27`'s — its acceptance steps, and two annotation-consistency checks over a graph node HEAD does not carry — and none of them was a defect in either bead. Rebuilding under a bead-unique name and re-running gave 1 failure, itself a stated property of the room (no `.git`, so `sync-check` has no baseline). So the polluted room cost one full 5-minute suite run and would have cost a wrong verdict: had the report been written from it, `.31` would have attributed `.27`'s work to itself, in the one measurement whose entire purpose is to separate them.
    **Why it matters more than the wasted run:** this is the failure the gate-owner rule exists to catch, one layer below where the rule looks. The gate owner is told that a clean room cannot see interactions between beads on the TREE. Nobody said the rooms themselves could interact. An agent that follows the convention exactly, and correctly, gets a room containing its neighbour's work — and every check it runs there is honest about a tree that exists nowhere.
    **Expected:** the room's path carries the bead id, and the convention says so — `<scratchpad>/room-<bead-id>`, not `<scratchpad>/cleanroom`. Stronger, and the form this project prefers: the room is created by a command that derives the path from the claimed bead and refuses a directory it did not create empty, so "is this room mine" is answered rather than assumed. A room that cannot say whose it is is not a clean room, it is a shared directory with a reassuring name.
    **Related:** #181 (the clean-room duty itself), #228 (the duty reaches roles only through the coordinator's typing — a convention typed into a prompt is a convention that can be typed imprecisely).
    **Partly addressed 2026-09-04 (`beadloom-67t1`), and still open for the rest:** the convention half shipped. `room_for(bead_id)` returns `room-<bead-id>`, `beadloom waves` prints it per bead for every wave including a wave of one, the `working-tree` medium's statement carries it, and the five role cores carry it under the `clean-room` duty `config-check` checks. What did NOT ship is the stronger form this entry asks for: no command creates the room, derives its path from the claimed bead and refuses a directory it did not create empty. So "is this room mine" is still answered by reading the path rather than by the tool, and the entry stays open on that clause.

234. ~~[2026-09-03] [LOW] `waves` prints one remedy for four unreadable-scope causes, and on the no-declaration case it prescribes the authored scope the tool exists to refuse~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-en0x` is closed and covers this entry. The
    unanchored-scope remedy in `application/waves/models.py` has one branch for a declaration and
    one for prose, and the no-declaration remedy is derived from the axes.

    **Severity:** low (the verdict is right; the sentence after it sends the reader the wrong way)
    **Command:** `beadloom waves`
    **Tracker:** to be attached to `beadloom-en0x` (#232), which owns the scope parser
    **Issue:** planning S4's wave, `beadloom-nn4c` was serialised against all six other beads with the reason `unresolved_scope: declaration_not_at_a_line_start` and the remedy "move the declaration to the start of its own line". That bead has **no declaration to move**. Its note is a paragraph explaining, in prose, why writing `refs: flow-guards` there would be an authored scope dressed as a derived one — and the parser matched the `refs:` inside that explanation. So the tool read a sentence *about* a declaration as a malformed declaration, and then told the reader to promote it to a real one. Following the printed remedy would have created exactly the defect #232 is filed against, in the same slice.
    **Why it is worth an entry rather than a shrug:** the serialisation was CORRECT and the exit code was right. Only the remedy was wrong, which is the failure mode that survives longest — nobody re-reads a line that appears beside a correct verdict. The parser's four unreadable causes are already distinguished in the *reason* (`no declaration`, a name the graph lacks, a `refs:` inside a sentence, a second ref without a separator); the remedy does not follow the reason down that far.
    **Expected:** the remedy is derived from the cause, like the reason already is. For `declaration_not_at_a_line_start` the honest remedy is two-branched: *if* you meant this as a declaration, move it to the start of its own line; *if* the line is prose about a declaration, the serialisation is the correct answer and nothing needs fixing. A tool that cannot tell prose about `refs:` from a careless `refs:` should say which of the two it cannot tell apart, not pick one.
    **Found by:** the coordinator, on its own note, while planning BDL-068 S4 — the note deliberately said no scope could be derived (`impact` over `tests/` attributed a node to none of 148 sites, BDL-UX #225) and the tool answered as if the note were the scope.

233. ~~[2026-09-03] [MEDIUM] the read-only guard test reports a `bd` export burst as the guard's own write~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-nn4c` is closed (ef63d2c). `TestAttributionByFile` in
    `tests/integration/application/guards/test_guards_parity.py` attributes `issues.jsonl` to the
    tracker and keeps `beadloom.db` as the guard's.

    **Severity:** medium
    **Tracker:** `beadloom-nn4c`
    **Issue:** The differing digest is `.beads/issues.jsonl`, never `beadloom.db`. `_moved_with_nothing_running` opens a control window of the measurement window's duration and skips only if the repository moves DURING it, so a millisecond `bd` export burst lands in the measurement window and misses the control. A two-writer wave makes it likelier — the check is least reliable exactly when the flow is most parallel. Attributed by `beadloom-0mdo.26` after `.22` recorded it non-reproducing and `.23` and `.24` each looked across four runs without meeting it.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show beadloom-nn4c`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.

231. ~~[2026-09-03] [MEDIUM] the commit hook warns about type errors on an undeclared surface, discards the output, and never blocks~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-gsal` is closed (a7b08da). The hook's typed leg runs
    `beadloom typed-surface --filter`, captures the mypy output, and blocks in block mode
    (`services/commands/docsync.py`).

    **Severity:** medium
    **Tracker:** `beadloom-gsal`
    **Issue:** `.git/hooks/pre-commit` runs mypy over every staged Python file with `2>/dev/null` and prints one contentless sentence. `[tool.mypy]` declares `packages = ["beadloom"]`; `uv run mypy tests/` reports 970 errors in 90 files. A real error in `src/` produces the identical sentence, so the case that matters is drowned by the case that does not. Sharper than `mr2l.82`'s one-liner.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show beadloom-gsal`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.

228. ~~[2026-09-03] [HIGH] the clean-room duty reaches the roles that must perform it only through the coordinator's typing~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `beadloom-67t1` is closed. The `_rooms` fragment is composed
    into every role (`SHARED_ROLE_FRAGMENTS` in `onboarding/composer.py`), so the duty reaches
    each role file without the coordinator typing it.

    **Severity:** high
    **Tracker:** `beadloom-67t1`
    **Issue:** Zero occurrences of `clean room` in `.claude/agents/*` and in the role templates `setup-agentic-flow` composes for an adopter; the rule lives in the project layer of CLAUDE.md, which is never distributed, and in `waves/media.py`, which emits it only for a wave of more than one bead. Roughly twenty single-bead waves across two epics carried it by prompt alone. Same class as BDL-061 S4 and worse: there the duty at least reached the role.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show beadloom-67t1`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.

213. ~~[2026-08-31] [LOW] `decision-reason` reads a table of claims-and-measurements as a table of decisions~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed by `beadloom-0mdo.68` (7cf5ccf, squashed into 101fe7d1).
    The cause was two tables under one heading read as one. `docs quality` now reads each table
    through `doc_sync.tables.table_blocks`, and the audit measured `decision-reason: 0 finding(s)
    over 569 read`.

    **Severity:** low (a warning, not a block — but it is a false positive against honest documentation, and those teach people to stop reading the output)
    **Command:** `beadloom ci` (the `docs quality` step)
    **Context:** the BDL-067 coordinator wrote its verification of a subagent's report as a two-column table — the claim in one column, what re-measuring it produced in the other — in `ACTIVE.md`.
    **Issue:** the check reported `decision-reason: the decision carries no reason` against a row that records a *measurement*, not a decision. Rewriting the same content as a bulleted list silenced it, with no change in meaning. A table of "claim → what I measured" is a shape this repository will keep writing, because the playbook asks a coordinator to verify rather than believe its subagents, and nothing distinguishes it from a decision table but the words in the header.
    **Expected:** either recognise a verification table by its header vocabulary, or scope `decision-reason` to a section the document declares as decisions rather than to any two-column table.
    **Related:** the same run showed a second-order version of the problem — the coordinator counted error-level lines with `grep -c "::error"` and matched its own prose, because the text quoted the token. A substring count is not a measurement of severity.

212. ~~[2026-08-31] [HIGH] The review's withholding is defeated by the epic document the playbook itself mandates~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed by `beadloom-0mdo.18`, whose description covers #204,
    #212 and #219. `review-brief` prints a REACHABLE block per channel, and the channel for the
    work item's documents names the ACTIVE.md the reviewer is sent to.

    **Severity:** high (the withholding is the whole mechanism; where it is ceremonial, the review's independence is asserted and not held)
    **Command:** `beadloom review-brief <bead-id>` + the `/coordinator` review-launch prompt
    **Context:** BDL-067, review bead `beadloom-e8s4.4`. The launch prompt carried no author summary — deliberately, per the playbook's own rule that a review prompt carries the bead id and nothing else about the change.
    **Issue:** `review-brief` reported **0 comments withheld** and was correct: the authors' accounts were not in bead comments. They were in `ACTIVE.md` — the per-bead Results table, carrying the `gate._step_lint -> lint_step` API change, the red-verification counts and the coverage numbers — and the launch prompt named `ACTIVE.md` as required reading, because the playbook says a role subagent gets `CONTEXT.md` + `ACTIVE.md`. So the coordinator withheld the author's account through one channel and handed it over through another, in the same prompt. **The reviewer detected this and declared it unprompted**, which is the only reason it is written down; nothing in the tooling could have reported it.
    **Expected:** the review launch prompt must not name `ACTIVE.md` (fixed as practice on 2026-08-31), and `review-brief` should be able to say that a document the reviewer was told to read carries author accounts — a withholding that a neighbouring file defeats is withholding nobody performed.
    **Related:** #204 (`review-brief` reports "0 withheld" and cannot know what the coordinator's prompt contained) — this is that issue arriving with a measured instance, and the instance is worse than the issue as written: the leak came not from a careless prompt but from the prompt the playbook prescribes.

207. ~~[2026-08-26] [MEDIUM] The pre-commit hook re-stages `.beads/issues.jsonl` after an agent deliberately unstages it~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed by `beadloom-0mdo.54`. The hook runs `active-sync
    --stage`, which re-stages only paths the commit already carries and prints what it withheld
    (`application/active_table/staging.py`). The hook has no `git add`. A staging of
    `issues.jsonl` through another channel was seen once on `.54` and is outside this entry.

    **Severity:** medium (it defeats the one discipline that keeps concurrent waves from committing each other's work)
    **Context:** self-reported by `.7` of BDL-062, unprompted, as "one thing to know before the next agent commits".

    `.7` unstaged `.beads/issues.jsonl` on purpose — it was another agent's tracker export — and `active-sync --stage` in the pre-commit hook **added it back**, saying so on stderr.

    The project CLAUDE.md instructs every agent, in these words: *"Commit only your own files, by explicit path — never `git add -A`."* That instruction is **not sufficient on its own**, because a hook stages a file after the agent has decided not to. An agent following the rule exactly still commits another agent's state.

    Same family as #194 (`bd merge-slot` is not an exclusion primitive): the concurrency discipline this project documents rests on primitives that do not enforce it. Two independent mechanisms, one gap.

    **Strengthened 2026-08-27 by BDL-062 `.12`.** An explicit pathspec commit — `git commit -- README.md README.ru.md`, which builds a temporary index and normally ignores hook staging — **did not** prevent it: `beadloom active-sync ADDED these path(s) to this commit: .beads/issues.jsonl`. So the pathspec form is not a workaround, and "commit only your own files by explicit path" cannot be satisfied by any agent following it exactly.

204. ~~[2026-08-26] [MEDIUM] `review-brief` reports "0 withheld" and cannot know what the coordinator's prompt contained~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed by `beadloom-0mdo.18`. The bare `0 withheld` count is
    gone. `review-brief` reports a count per channel and ends with `the launch prompt: NOT
    INSPECTED`, which tells the reviewer to say the withholding was defeated if the prompt carried
    the author's account.

    **Severity:** medium (a number that describes the mechanism's ignorance rather than the reviewer's; the exact class BDL-062 exists to close)
    **Context:** self-reported by the `.6` review agent as the FIRST line of its verdict, unprompted.

    The withholding mechanism exists so a reviewer meets the work without the authors' account of it. `review-brief` printed **"0 withheld"**. The account had already arrived — through the coordinator's launch prompt, which carried `.4`'s "14 corrections, none of the 9 self-lint tests edited", `.5`'s "113 parses / 49 files / zero non-stream lines", `.5`'s two self-caught neutered-passing tests, `.9`'s severity fix, #198's 363/363 and #199/#200 by number.

    So several review checks were **verifications of stated claims rather than independent discoveries**, and the tool said withholding was in force. `--release` could not establish independence either: one tracker identity (#194).

    The mechanism measures its own channel and reports as if it measured the reviewer's knowledge. It has no way to see the prompt, and it does not say so — it says `0`.

    **This is the coordinator's process failure and the tool's honesty failure at once**, which is why it is filed rather than merely noted. Fix candidates: `review-brief` states the surface it can and cannot see instead of a bare count; or the coordinator's brief is itself passed through the withholding surface. Choosing is the work.

193. ~~[2026-08-26] [MEDIUM] `framework_count` counts nodes that declare a framework, not frameworks — the name and its keywords promise the other number~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed in BDL-062 (09bf9a18). The fact is renamed
    `nodes_with_framework`, with node-specific keywords (`doc_sync/audit.py`,
    `doc_sync/scanner.py`), which is the rename this entry records as decided.

    **Severity:** medium (dormant today; it becomes a false mismatch the moment any document states the true number)
    **Command:** `beadloom docs audit --json`
    **Context:** found while scoping BDL-062, checking why `framework_count` equalled `node_count` exactly.
    **Measured on `main`@`cdc16de`:**

    ```
    facts.framework_count.value = 84        # == node_count, exactly
    nodes carrying a framework  = 84
    DISTINCT frameworks         = 1         # {'pytest': 84}
    ```

    `_collect_framework_count` counts nodes whose `extra.tests.framework` is non-empty. The fact is named `framework_count` and the scanner matches it on the keywords `["framework", "supported framework"]` — both of which promise *how many frameworks*, not *how many nodes declare one*.

    So a document stating the true fact — "Beadloom supports 1 test framework" — would be reported as disagreeing with 84. The audit is currently `not_covered` on it only because no document happens to phrase it that way. The defect is latent in the prose, not in the code path.

    Same family as BDL-062's subject: a fact whose name does not describe what it computes, sitting green because nothing exercises it. Distinct from #187/#190 — this is semantics, not extraction.

    **Fix decided — rename.** Two later measurements settled it, so this is no longer an open choice.

    *The DISTINCT candidate is worse, measured by `.3`:* `unverifiable_reason('framework_count', 1)` returns *"its value is 1: 0 and 1 are too common in prose to be read as claims"*. Counting distinct frameworks yields 1 here, which renders the fact structurally uncheckable on this repository and on every single-framework project. It buys correct semantics at the price of never being verifiable again.

    *The defect is no longer latent — it reached the graph,* found by `.1`'s new `graph_summary_facts` rule:

    ```
    route-extraction summary states framework_count 12 but this project computes 84 (graph DB)
    summary: "API route extraction — tree-sitter AST + regex fallback across 12 web frameworks"
    ```

    The summary is **factually correct**: the extractor carries exactly 12 framework literals — `echo, express, fastapi, fiber, flask, gin, graphql_python, graphql_schema, graphql_ts, grpc, nestjs, spring`. Two unrelated meanings of "framework" collide under one fact name: *web frameworks a component parses* versus *nodes declaring a test framework*.

    So the finding is a true positive for the defect and a false positive for the node. The `.1` agent deliberately built **no** suppression mechanism, and was right to: silencing a correct sentence to protect a misnamed fact is backwards, and a silencer built before the owner has ruled would have had no caller.

    Renaming to `nodes_with_framework`, with scanner keywords that mean that, clears all three at once — the latent prose landmine, this live finding, and the collision itself. It has prose consequences, so it lands with `.4`/`.7` of BDL-062.

191. ~~[2026-08-23] [MEDIUM] `setup-agentic-flow` without `--force` still recomposes a hand-edited ROLE adapter — the asymmetry `--fix` no longer has~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed by `beadloom-0mdo.67`. Reproduced by the audit in a
    scratch project: after a hand edit to `.claude/agents/dev.md`, a plain re-run printed `Skipped
    .claude/agents/dev.md (hand-edited)` and kept the edit.

    **Severity:** medium (it is the #139/#151/#186 data-loss shape in the sibling command, and it is now the only door left open)
    **Command:** `beadloom setup-agentic-flow` (no flags), on a repo with a `flow.yml`
    **Context:** recorded, deliberately NOT fixed, by BDL-061 `.58` — it was named as adjacent to that bead and absorbing it would have made one bead answer for two decisions. `.59` closed #186 by teaching `config-check --fix` one rule: *rewrite only what Beadloom can prove it wrote*. `setup-agentic-flow` composes the role adapters through `generate_adapters(config, project_root)` with no `preserve=` argument, so the same hand edit `--fix` now declines is recomposed over by the command `--fix`'s own remediation tells the reader to run.
    **Why it is undecided rather than a defect with an obvious fix:** the two commands have genuinely different contracts. `--fix` is a repair and must not destroy; `setup-agentic-flow` is a scaffold and an adopter may reasonably expect a re-run to reinstate the shipped flow. But the commands + `CLAUDE.md` path in the SAME command already declines a hand edit and reports migration guidance (BDL-UX #188 made that guidance visible), so today one command treats two of its three artifact kinds one way and the third the other, with nothing stating which is intended.
    **Expected:** decide it, and make the three kinds agree. If the scaffold should preserve, pass `preserve=` the way `.59` does and report the decline; if it should overwrite, say so in the output and in the SPEC, and stop `config-check --fix` from pointing at a command that will do what `--fix` refused.
    **Related:** #186 (the decided half), #139, #152, #188.

181. ~~[2026-08-23] [MEDIUM] Clean-room verification is the right technique and structurally cannot see a cross-bead interaction — nothing runs the combined tree until a human does~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** All three asks shipped. `beadloom waves` names each wave's
    `gate_owner` (`application/gate_ownership.py`), the coordinator has that owner run the
    combined-tree Gate, and roles report a typed claim such as "green in a clean room over N
    files" under the `clean-room` duty that `config-check` checks.

    **Severity:** medium (no defect ships, but every agent reports green on a tree that is red, and the discrepancy reads as a contradiction rather than as two different measurements)
    **Command:** the multi-agent wave protocol in `/coordinator`, not a Beadloom command
    **Context:** BDL-061 S2b ran four dev beads across two waves in one shared working tree. Because a shared tree makes a full-suite run meaningless for any single agent, each verified in a **clean room** — `git archive HEAD` plus only its own files — and each honestly reported green. The coordinator's combined run then found `beadloom ci` rc 1 with 28 stale pairs.
    **Issue:** the clean-room technique is *correct* — it is the only way to attribute a result to one bead while neighbours are editing — and it is *blind by construction* to any interaction between beads. Nothing in the protocol runs the combined tree until the coordinator does it at wave end, so a wave's integration state is unmeasured for its whole duration and the first honest number arrives last.
    **Why it is worth filing rather than shrugging at:** four agents reported green, the tree was red, and none of them was wrong. That is a signalling failure, not an engineering one, and it will recur on every wave. It also inverts the usual risk: the *more* carefully each agent isolates itself, the less anyone knows about the whole.
    **Expected:**
    - The wave protocol should name the combined run as a distinct, owned step — not a coordinator habit. It is currently in nobody's bead.
    - An agent's green should be *typed*: "green in a clean room over N files" is a different claim from "green on the tree", and reporting them with the same word is what makes the discrepancy read as a contradiction.
    - Cheapest mechanical improvement: have the last agent of a wave, or the merge-slot holder, run the combined gate — someone already holds a lock at exactly the right moment.
    **Related:** #118 (parallel agents collide on the shared pre-commit hook) — same root, that the wave shares one tree; BDL-061 S6 (`beadloom waves`) is where the decision about what may share a tree belongs.

180. ~~[2026-08-24] [MEDIUM] A `docs-audit` fact that fails to COLLECT is silently dropped from the declared list, so coverage cannot report it~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed by `beadloom-mr2l.45`. `FactRegistry.collect_set` returns
    the facts and a reason for each fact that declined, and `docs audit` prints each as `NOT
    VERIFIED: <reason>`. Residue noted by the audit: a version-parse exception is logged and then
    reported as `no manifest declares a version`.

    **Severity:** medium (it is the one hole the coverage report cannot cover, and it is in the mechanism that was just built to close #173)
    **Command:** `beadloom docs audit`, `beadloom ci`
    **Context:** found while implementing `beadloom-mr2l.45`. `FactRegistry.collect` wraps every source in `try/except`, logs a warning, and omits the fact. Reproduced in-process: with the Click surface registry unpopulated, `cli_command_count` vanishes and the audit reports `2/8 declared fact(s) verified` — an honest-looking fraction over a denominator that silently lost a fact. The same happens to `rule_type_count` against a database with no `rules` table, and to `version` when a manifest cannot be parsed.
    **Issue:** BDL-061.45 made the audit report what it could not VERIFY, but a fact that could not be COLLECTED never reaches that report. Coverage can only speak about facts in `result.facts`, so the failure mode moved one level up rather than away: *a fact that failed to collect reads as a fact that does not exist*. The warning goes to a logger nobody reads at `beadloom ci` time — #178's shape exactly.
    **Expected:** `FactRegistry` records collection failures alongside successes (`uncollected: {name: reason}`), the audit prints them in the same place it prints `not_covered` / `unreadable`, and the declared-fact denominator counts them. A fact that could not be computed is a fourth coverage status, not an absence.
    **Related:** #173 (the coverage report this hole sits inside), #174/#175 (*unverifiable is not clean*), #178 (honesty routed to a channel nobody reads).

173. ~~[2026-08-23] [HIGH] 🔴 `docs audit` reports green about facts it never checked — three measured false-negative classes, and one of them printed a false claim as *verified*~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** The FIXED line above holds, re-measured by the audit: `docs
    audit` prints `4 of 9 declared fact(s) verified; NOT VERIFIED: ...` beside its scanned and
    unread document counts.

    **Severity:** high (a false positive fails the Gate and gets fixed; every one of these is silent, and the audit's own output reads as a clean bill of health)
    **Command:** `beadloom docs audit`, `beadloom ci`
    **Context:** the sweep asked for by `beadloom-mr2l.44` while fixing #169. #169 was found twice by the Gate going red; nobody had looked for the half that keeps the Gate green. Measured on this repo, 2026-08-23.
    **The worst one printed a lie as a verification.** `The graph holds 1,067 nodes.` was extracted as `067`, compared equal to the project's `node_count` of 67, and listed under **Fresh (verified)** — the audit affirmed a claim that is off by a thousand. Symmetrically, the TRUE sentence `The suite has 6,390 tests.` extracted as `390` and was reported stale. One defect, both directions, and only the noisy direction was ever noticed. (Fixed in `.44`; recorded here as the proof the class is real.)
    **Two more, unfixed and pinned as strict `xfail`s** in `tests/test_doc_scanner_tokenization.py::TestKnownBlindSpots` so they go LOUD when someone fixes them:
    - Counts below 10 are never extracted for any `*_count` fact. `language_count` is **1** in this repo, so that fact cannot be audited at all — any claim about it, right or wrong, is invisible, and the audit reads green.
    - A Layer-1 modifier word anywhere in the +/-3 word window suppresses a genuine count even when it modifies a different noun: `The graph holds 316 edges, one per import.` yields nothing, because of `per`.
    **The measurement that makes the shape plain:** the audit prints a Ground Truth block of **nine** facts and then `13 mention(s) fresh` — and all 13 are the **same** fact (`mcp_tool_count`). `cli_command_count`, `edge_count`, `node_count`, `rule_type_count`, `test_count` and `version` have **zero** findings; no doc in the repo states the current version at all. A green `docs-audit` leg today means "one fact of nine was checked", and nothing in the output says so. By design but equally silent: `SPEC.md` / `CONTRIBUTING.md` suppress all count facts and `docs/**/features/*/SPEC.md` is excluded outright — 26 of the 72 `.md` files under `docs/` are never scanned.
    **Expected — report the surface, not more heuristics:**
    - Emit per-fact coverage: for each fact in the registry, the number of mentions found. A fact with **zero** mentions is `not_covered`, printed as such, and never counted as passing. This is "unknown is not zero" applied to the audit's own output.
    - Name the files whose counts were suppressed by the file-type heuristic, and why.
    - Only then revisit the `<10` threshold and the modifier window: with coverage reported, their cost is visible instead of invisible.
    **Related:** #170's third piece ("report the surface, not just the firings") is the identical defect on the guard binding; #161 and #169 are the same audit being confident about text it misparsed. Tracked as `beadloom-mr2l.45`.
    > **FIXED in BDL-061 (`beadloom-mr2l.45`).** Not three parser fixes — the audit now REPORTS WHAT IT DID NOT VERIFY, which is the same equation as #174/#175 (`unverifiable is not clean`) and #172 (a rule that cannot match reports itself). Three parts. (1) **Per-fact coverage.** Every declared fact carries `verified` / `not_covered` / `unreadable`, printed against the fact in the `Ground Truth` block and summarised on the one line everybody reads — including the `beadloom ci` step line: `14 mention(s) fresh; 2/9 declared fact(s) verified, NOT VERIFIED: cli_command_count, edge_count, ...`. A fact nothing was found for is never counted as passing, and a mention hidden by a `docs_audit.ignore` rule is NOT coverage. (2) **Clause-scoped matching** fixes the modifier class: both the modifier window and the keyword window stop at `,` `;` `:` and the dashes, so `316 edges, one per import` is read and the `14` in `exposes 18 tools: 14 over the graph` is not. The separator set was chosen by MEASUREMENT — parentheses are deliberately excluded because they cost the true verification in `MCP tools (18):`, and a lost true positive is the very silent false negative being fixed. Repo-wide: 0 mentions gained, 5 lost, all five confirmed false positives; three more `docs_audit.ignore` entries went dead and were retired. (3) **The scan surface is published** — all 33 unread documents named with the pattern that skipped them, plus the count-suppressed ones, in `--verbose` and in `--json`. The single-digit floor was RE-MEASURED and KEPT: removing it yields 14 extra mentions on this repo of which 13 are ordinals, table cells and category breakdowns, several of which would have failed the Gate. Trading a silent false negative for a loud false positive that then needs a suppression entry is the wrong trade — so the floor stays and `language_count` (value 1) is now reported `unreadable` by name instead of reading green. Coverage is reported, not enforced (a WARN every project would carry on every run would spend the channel `sync-check` needs); `docs audit --fail-if unverified>N` is the opt-in. MEASURED after the fix: **2 of 9 declared facts verifiable-and-verified on this repo, 6 `not_covered` because no document states them, 1 `unreadable`** — and every one of those seven is now named in the output.

171. ~~[2026-08-22] [MEDIUM] Concurrent `bd create` shifts the id out from under the id written in the title — and the wrong dependency edge is then perfectly valid~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed on this project's side. `waves` checks that each bead's
    title agrees with the number the tracker allocated (`application/waves/media_checks.py`), and
    `/task-init` takes ids from `bd create --json` or `--graph`. The `--expect-title` guard on
    `bd` was not built.

    **Severity:** medium (silent, produces a well-formed but wrong DAG, and only surfaces when someone reads the echo)
    **Command:** `bd create --parent <id>`, `bd dep add`
    **Context:** observed in BDL-061 S2 wave 1, with three agents and the coordinator working the same epic. Our convention writes the bead's own number into its title (`[BDL-061.39][dev] ...`), but the number is authored **before** creation while the id is allocated **at** creation. During a concurrent wave those two diverge: the coordinator wrote two beads intending `.39` and `.40`; a subagent had meanwhile created its own bead, which took `.39`; the coordinator's two landed as `.40` and `.41` carrying `[BDL-061.39]` and `[BDL-061.40]` in their titles.
    **The damage is not the cosmetic mismatch, it is the wiring.** The coordinator then ran `bd dep add beadloom-mr2l.39 beadloom-mr2l.5`, which made the *subagent's* Windows-CI bead depend on the S2 core — a real edge, on a real bead, accepted without complaint, and wrong. `bd dep add` cannot detect this: every id exists and the graph stays acyclic, so there is nothing malformed to reject.
    **What caught it:** `bd dep add` echoes both beads' **full titles**, not just their ids. Reading that echo is the only reason the mis-wiring was noticed within seconds instead of surviving into the next wave. That verbosity is good design and worth keeping — the entry records it so nobody "tidies" it into id-only output.
    **Expected:** three separable pieces.
    - **Stop keeping the number twice.** Either drop the id from the title convention and let `bd` be the single source of it, or have the scaffolding write the title *after* creation from the id actually allocated. Two sources of truth for one number is the root cause; the concurrency only exposes it.
    - **Make `bd create` report the id it allocated in a form a script can consume**, so an agent that must reference its own bead does not have to predict the number. (`--json` on create would be enough.)
    - **Consider a `bd dep add --expect-title <substring>` guard**, or at minimum document that dependency wiring under a concurrent wave must be verified against `bd dep tree`, not assumed from the ids the author had in mind.
    **Note on scope:** `/coordinator` *mandates* launching independent ready beads concurrently, so this is not an exotic mode — it is the prescribed one. The id-in-title convention is ours, not `bd`'s, which makes the first fix ours to make.

170. ~~[2026-08-22] [HIGH] 🔴 A guard bound to `Edit|Write` does not see a file written through `Bash` — the enforcement surface is narrower than the promise~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** The shipped guard matcher is
    `Edit|Write|MultiEdit|NotebookEdit|Bash` (`.claude/settings.json`, `WRITE_TOOLS` in
    `application/guards/surface.py`), and `guard --liveness` reports the write-path surface
    (`beadloom-0mdo.31`). The wording for an empty population is #239.

    **Severity:** high (the guard reports it ran and passed on the edits it saw; the edits it never saw are indistinguishable from none)
    **Command:** `beadloom guard`, `beadloom setup-agentic-flow` (the emitted `.claude/settings.json`)
    **Context:** found while dogfooding BDL-061 S1 on this repo. The shipped hook binds `PreToolUse` with `matcher: "Edit|Write|NotebookEdit"`. An agent that edits a file with `python3 - <<EOF`, `sed -i`, or a heredoc goes through `Bash` and fires no guard at all. This is not hypothetical: the coordinator's own session was operating under an instruction to prefer `Bash` for file edits, so a whole class of edits to this very repository was unguarded while `--liveness` showed the guards healthy and firing.
    **Why it is worse than a missing matcher:** the failure is silent and it is *shaped like success*. `bead-claimed` cannot warn about an edit it was never told about, so a session that edits exclusively through `Bash` produces a clean liveness report and zero warnings — the same output as a session that complied perfectly.
    **Expected:** three separable pieces, and the third is the real one.
    - Add `Bash` to the emitted matcher and derive the edit target from the command line where it can be — necessarily partial, since a shell command's write targets are not decidable in general.
    - Because it is partial, the verdict must say so: a `Bash` invocation whose target cannot be determined is `not_covered`, not `pass`. This is the "unknown is not zero" rule applied to the enforcement surface itself.
    - **Report the surface, not just the firings.** `--liveness` today answers "did each declared guard fire?". It should also answer "what fraction of edit events could this binding have seen?" — a guard that is healthy on a matcher covering one of three write paths is 33% of a guard, and nothing currently says so.
    **Related:** M3 from review `.3` (the harness owns event routing *and* the guard list, so `.claude/settings.json` carries two decisions Beadloom cannot see) is the same defect from the other end and is already S3 work. This entry is the reason M3 is not cosmetic.

165. ~~[2026-08-22] [LOW] External (steveyegge/beads): `bd create` costs one process per bead, so building a DAG of ~50 beads stalls~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Our half shipped with `beadloom-0mdo.53`: `/task-init`
    prescribes `bd create --graph plan.json --json`, and `services/bd_seam/creation.py` uses
    `--graph`. The per-process cost of a plain `bd create` is upstream and unchanged.

    **Severity:** low (a workaround exists and is fast) — **External**
    **Command:** `bd create`
    **Context:** a background agent building a >50-bead fixture ran for 600s without finishing, because each `bd create` is a separate process against embedded Dolt. `bd import` created 60 issues in one process in 0.88s — roughly three orders of magnitude better.
    **Expected:** document `bd import` as the way to build a DAG (`bd create --graph <plan.json>` is already noted in `/task-init`, and is the same insight). Ours to fix in the shipped guidance: any scaffolding path that creates more than a handful of beads should generate a JSON plan and import it once.

114. ~~[2026-06-02] [LOW] Committed VitePress scaffold ships no `package-lock.json` — `npm ci` cannot run on a fresh checkout~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** The Resolution line above holds. `site/package-lock.json` is
    tracked, and `ci.yml` and `deploy-site.yml` run `npm ci`.

    **Severity:** low
    **Command:** `cd site && npm ci`
    **Context:** BDL-040 F4 BEAD-05 dogfood. The BEAD-01 scaffold committed `site/package.json` (pinned deps) but no `site/package-lock.json`. The bead instructions (and the scaffold's own header comment) say to run `npm ci && npm run docs:build`, but `npm ci` hard-requires a lockfile and errors out without one — so the very first build must use `npm install` (which then generates the lockfile).
    **Issue:** Mismatch between the documented build command (`npm ci`) and what a fresh checkout actually supports (`npm install` only, until a lockfile is committed).
    **Expected:** Either commit a `package-lock.json` alongside `package.json` (so `npm ci` works + the build is reproducible/pinned), or change the documented first-run command to `npm install`. Committing the lockfile is preferable — it pins the transitive dep tree for a deterministic dogfood/CI build.
    **Workaround:** Use `npm install` for the first build; commit the resulting `package-lock.json` so subsequent `npm ci` works.
    **Resolution (BEAD-05 follow-up):** `site/package-lock.json` is now committed (generated by `npm install`), so `npm ci` works on a fresh checkout and the dogfood build is reproducible/pinned. `site/node_modules` + `site/.vitepress/dist` stay gitignored.

98. ~~[2026-05-30] [LOW] `test_git_activity.py` date-relative flake + internally inconsistent assertions~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed in BDL-036 BEAD-10 (b4d5e62). `_SAMPLE_GIT_LOG` in
    `tests/integration/infrastructure/git_activity/test_git_activity.py` builds its dates from
    `datetime.now() - timedelta(...)`. The entry stayed under Excluded Issues as a follow-up after
    the fix had landed.

    `_SAMPLE_GIT_LOG` hardcodes Feb-2026 commit dates, so `test_maps_files_to_correct_nodes` fails
    once "today" is >30 days later (`commits_30d` 3→0). Same class as the `test_hot_activity`
    flake fixed in commit a4c88fa. While investigating, the test also looks internally
    inconsistent (comment references "mno345 from Jan 10" absent from the sample;
    `core.commits_90d==3` with only 2 core-touching commits) — needs the 30d/90d semantics
    clarified, not a blind date swap. Found during BDL-036 Wave 1 assembly; pre-existing,
    unrelated to the wave's changes. Tracked as BDL-036 BEAD-10.
    > **Internal.** Beadloom test debt. Scoped as a follow-up bead within BDL-036 (blocks the test/exit-criterion bead).

94. ~~[2026-05-28] [MEDIUM] Over-broad `except Exception` for "table missing" can swallow real errors silently~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed in BDL-036 BEAD-02 (960f325). No `except Exception`
    remains under `application/reindex/`, and the missing-table case catches
    `sqlite3.OperationalError`.

    **Severity:** medium
    **Command:** internal (reindex / metadata reads)
    **Context:** Self-audit (2026-05-28). Same silent-failure class as #86 / #88.
    **Issue:** `infrastructure/reindex.py:125`, `:863`, `:926` use bare `except Exception` to mean "table doesn't exist on first run" and then return `{}` / skip. As written they also swallow genuine `sqlite3` corruption, IO errors, and programming errors — silently returning empty and masking real failures behind a "first run" assumption.
    **Expected:** Catch the specific `sqlite3.OperationalError` (and verify it's a missing-table case, e.g. via `PRAGMA table_info`) so only the intended condition is handled; let all other exceptions propagate.
    **Workaround:** None.

93. ~~[2026-05-28] [LOW] `AGENTS.md` MCP tool list is stale (documents 13 tools, actual is 14)~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed in BDL-036 BEAD-01 (960f325). `beadloom doctor` on this
    tree prints `[ok] MCP tool count matches: 18 tools.`

    **Severity:** low
    **Command:** `beadloom doctor`
    **Context:** Self-audit (2026-05-28). doctor reports *"MCP tool drift: AGENTS.md documents 13 tools, actual is 14"*.
    **Issue:** The generated `AGENTS.md` lists 13 MCP tools but 14 are registered. Unlike the won't-fix README case (#20), `AGENTS.md` IS agent-facing and HAS a `generate_agents_md()` regeneration path — so this is a real regeneration/sync gap that should never drift.
    **Expected:** `generate_agents_md()` should enumerate MCP tools from the live registry so the count can't drift; `setup-rules --refresh` (or a doctor `--fix`) should bring it back in sync.
    **Workaround:** Regenerate `AGENTS.md`.

90. ~~[2026-03-11] [MEDIUM] `<!-- beadloom:track=... -->` HTML comments in docs have no effect on sync-check~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed in BDL-036 BEAD-06 (960f325). In the audit's temporary
    project, a `<!-- beadloom:track=... -->` marker turned the `untracked` rows into an `[ok]`
    pair (`_TRACK_MARKER_RE` in `doc_sync/engine.py`).

    **Severity:** medium
    **Command:** `beadloom sync-check`
    **Context:** During documentation enrichment, `<!-- beadloom:track=app/core/broker.py -->` HTML comments were added to docs following the convention observed in the `beadloom prime` output hint: `"New features: add # beadloom:feature=REF_ID annotations"`. AI agents naturally extend this to docs with `<!-- beadloom:track=... -->`.
    **Issue:** These HTML comments have no effect on the sync engine. Adding `<!-- beadloom:track=app/core/external-inspection-system/constants.py -->` before a section describing `constants.py` does NOT make sync-check recognize the file as tracked. The comments are inert — they don't participate in staleness detection, freshness tracking, or coverage calculation.
    **Expected:** Either:
    - (a) Recognize `<!-- beadloom:track=<path> -->` in docs as an explicit file-to-doc binding. When present, sync-check should create a tracked pair and monitor both the doc section and the source file for changes.
    - (b) If this convention is not supported, document it clearly in `beadloom prime` / `AGENTS.md` / `docs generate` output so AI agents don't waste effort adding markers that do nothing.
    Option (a) would be a powerful feature: it creates a lightweight, explicit doc-code binding without requiring the full annotation + reindex workflow. AI agents writing docs could simply add `<!-- beadloom:track=... -->` and sync-check would start monitoring.
    **Workaround:** Do not use `<!-- beadloom:track=... -->` comments. They have no functional effect.

89. ~~[2026-03-11] [MEDIUM] `sync-check` reports `untracked_files` for annotated and documented files~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed in BDL-036 BEAD-06 (960f325). In the audit's temporary
    project, a symbol-less module carrying `# beadloom:service=` became its own pair
    (`hash_changed`), not `untracked_files`.

    **Severity:** medium
    **Command:** `beadloom sync-check`
    **Context:** After adding `# beadloom:domain=` / `# beadloom:feature=` annotations to ALL 55 source files AND enriching all 18 docs with detailed content mentioning every module, `sync-check` still reports 19 of 48 pairs as stale with reason `untracked_files`.
    **Issue:** Files like `app/core/broker.py` have both:
    - Code annotation: `# beadloom:domain=core`
    - Doc mention: `docs/services/core.md` describes `broker.py` in detail
    - Doc marker: `<!-- beadloom:track=app/core/broker.py -->`
    Yet sync-check reports: `core: untracked_files - broker.py` and marks ALL other pairs in the same node as stale (6 stale entries for one untracked file).
    **Pattern:** The affected files are always the ones listed in `beadloom doctor` as "untracked source files". These are files inside the node's `source` directory that exist on disk but apparently aren't indexed as individual tracked items. The multiplier effect (1 untracked file → N stale pairs) inflates the stale count significantly.
    **Expected:** If a file has a `# beadloom:domain=X` annotation AND the doc mentions it (or has a `beadloom:track` marker), sync-check should mark it as OK, not `untracked_files`. The annotation is an explicit signal that the file belongs to node X and should be tracked.
    **Impact:** On the field-tested project, this prevents reaching 100% sync-check OK even with comprehensive annotations and documentation. Max achievable: 60% (29/48).
    **Workaround:** None. Accept the stale warnings as false positives.

88. ~~[2026-03-11] [HIGH] Incremental `beadloom reindex` returns 0 nodes after doc enrichment~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed in BDL-036 BEAD-02 (960f325). After a doc edit, an
    incremental `reindex` printed `Nodes: 5 / Edges: 5 / Symbols: 9` in the audit's temporary
    project. It still prints `Imports: 0 / Rules: 0`, which is #176.

    **Severity:** high
    **Command:** `beadloom reindex`
    **Context:** After enriching 18 documentation files (replacing skeleton content with detailed descriptions), an incremental `beadloom reindex` was run to update the index.
    **Issue:** Incremental reindex returned `Nodes: 0, Edges: 0, Symbols: 0, Imports: 0` — completely empty index. The `services.yml` was verified to be intact (18 nodes, 34 edges, correct YAML block format). Running `beadloom reindex --full` immediately after returned `Nodes: 18, Edges: 34, Symbols: 272` — completely normal.
    **Root cause hypothesis:** Incremental reindex likely detects that many files changed (18 doc files + potentially cached state) and incorrectly drops the entire index instead of updating it. The SQLite cache may have become inconsistent after bulk doc writes by parallel agents.
    **Expected:** Incremental reindex should never return 0 nodes when `services.yml` is valid. If the incremental path detects inconsistency, it should auto-fallback to `--full` reindex rather than returning an empty result. At minimum, print a warning: `"Incremental reindex returned 0 nodes — possible cache inconsistency. Retry with --full."`.
    **Workaround:** Always use `beadloom reindex --full` after bulk changes. Do not rely on incremental reindex after modifying many files simultaneously.
    **Root cause (confirmed 2026-05-28 code review):** NOT cache inconsistency. `incremental_reindex` (`infrastructure/reindex.py:1088-1296`) never assigns `result.nodes_loaded`/`edges_loaded` on the docs/code-only path — they keep their `ReindexResult` default of `0`, and the CLI prints them verbatim (`services/cli.py:288-289`). The index is intact; this is a **display bug**, not data loss. Trivial fix: query live DB totals (as the `nothing_changed` branch already does at `cli.py:274-279`). Note this is a recurrence — the same symptom (#21) was "fixed" in v1.5.0.

86. ~~[2026-03-10] [HIGH] YAML flow-style edges silently produce 0 nodes on reindex~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed in BDL-036 BEAD-04 (960f325). In the audit's temporary
    project, flow-style edges gave 5 nodes and 4 edges on `reindex --full`, and a malformed graph
    file printed `Failed to parse graph file ... invalid YAML at line 4`. That parse error still
    exits 0.

    **Severity:** high
    **Command:** `beadloom reindex`
    **Context:** During manual graph editing of `services.yml`, edges were written in YAML inline/flow format: `- { src: houses, dst: core-external-inspection-system, kind: depends_on }`. This is perfectly valid YAML per the spec. Nodes were written in block format.
    **Issue:** After saving `services.yml` with flow-style edges, `beadloom reindex` returned `Nodes: 0, Edges: 0` — a complete silent failure. No error, no warning. The YAML parser appears to not handle inline mapping syntax for edge entries. Rewriting all edges in block format (`- src: X\n  dst: Y\n  kind: Z`) fixed the issue immediately (18 nodes returned).
    **Expected:** Either (a) the YAML parser should correctly handle flow-style mappings (they are valid YAML), or (b) if the parser has limitations, it should detect the issue and emit a clear error: `"Error: edges at line N use unsupported inline format. Use block format instead."` Silent 0-node results are the worst possible failure mode — the user thinks the graph is empty.
    **Workaround:** Always use YAML block format for edges. Never use `- { key: value }` inline format in `services.yml`.

78. ~~[2026-03-10] [LOW] Bootstrap should auto-validate generated rules and warn on immediate violations — see also #71~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** `init` takes a lint verdict on the graph it has just written,
    through `gate.lint_step`, and exits 1 with `beadloom ci will fail its lint step`
    (`_verdict_on_the_generated_graph` in `services/commands/setup.py`).

    **Severity:** low
    **Command:** `beadloom init --bootstrap -y`
    **Context:** After bootstrap, user expects a clean state but `beadloom lint --strict` fails (see issue #71).
    **Issue:** Bootstrap generates `rules.yml` and `services.yml` independently. It doesn't validate that the generated rules are satisfied by the generated graph. The user discovers violations only when they manually run `lint`.
    **Expected:** At the end of bootstrap, automatically run `lint` internally. If violations are found, either:
    - (a) Auto-fix the rules to match the generated graph (preferred), or
    - (b) Print a warning: `"⚠ 2 lint violations detected in the generated graph. Run 'beadloom lint' to see details and fix .beadloom/_graph/rules.yml"`

72. ~~[2026-03-10] [LOW] `beadloom setup-rules` doesn't detect IDE when marker directory is gitignored~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Measured by the audit in a temporary project: with no marker,
    `setup-rules` prints `No IDE markers detected. Use --tool to specify.`, and with a gitignored
    `.cursor/` it created `.cursorrules`.

    **Severity:** low
    **Command:** `beadloom setup-rules`
    **Context:** The project has `.cursor/` listed in `.gitignore`, so the directory doesn't exist on a fresh clone, but does exist in the working tree.
    **Issue:** `setup-rules` outputs `No IDE markers detected` and creates no files. The `.cursor/` directory was present in the filesystem but gitignored. Auto-detection apparently checks for marker files but the detection logic may miss directories that exist but are in `.gitignore`.
    **Expected:** If marker directories exist on disk (regardless of gitignore), they should be detected. Alternatively, if no markers are found, print a helpful hint: `"No IDE markers detected. Use --tool cursor|windsurf|cline to specify."` so the user doesn't have to run `--help` to discover the flag.
    **Workaround:** Explicitly pass `--tool cursor`.

71. ~~[2026-03-10] [MEDIUM] `beadloom init --bootstrap` generates rules that immediately produce lint violations~~ **CLOSED (verified 2026-09-29)**

    **Verified fixed 2026-09-29.** Fixed in BDL-036 BEAD-07 (b4d5e62).
    `onboarding/scanner/rules_gen.py` emits `feature-needs-parent` with `has_edge_to: {}`, and the
    audit's fresh bootstrap of a temporary project linted clean (rc 0).

    **Severity:** medium
    **Command:** `beadloom init --bootstrap -y` → `beadloom lint --strict`
    **Context:** Bootstrapping Beadloom on a production FastAPI monolith project provided for field-testing. The project has a clean architecture with domain packages containing `graphql/` sub-packages.
    **Issue:** The auto-generated `rules.yml` includes a `feature-needs-domain` rule that requires every feature to be `part_of` a domain. However, the bootstrap classifier creates features inside services too (e.g., `core-rest` feature → `part_of` core service; `tasks-graphql` feature → `part_of` tasks service). Running `beadloom lint --strict` immediately after init exits with 2 violations — a "broken out of the box" experience.
    **Expected:** Either (a) the default rule should accept features inside both domains and services (`has_edge_to: {}`), or (b) the bootstrap classifier should only classify nodes as `feature` when they are inside a `domain`-kind parent (not `service`-kind). Zero violations should be the norm after a clean bootstrap.
    **Workaround:** Manually edit `.beadloom/_graph/rules.yml`: change `has_edge_to: { kind: domain }` to `has_edge_to: {}` and rename the rule to `feature-needs-parent`.

### Verified against current behaviour on 2026-09-12 (the BDL-069 adopter runs)

Three entries whose defects BDL-069 fixed. None was moved on the strength of the fix: each was
re-run first, on a project that is NOT this repository, because this repository's own arrangement
hides all three — the standard the 2026-09-10 sweep below sets for itself, and which the
2026-08-31 sweep proved necessary by checking four entries and finding three of them still live.

The re-runs were taken twice, by two parties, on the same day. `beadloom-956f` ran them on a WHEEL
built from `features/BDL-069`, installed into an interpreter of its own and set beside the
published 4.0.0 on the same fixtures. `beadloom-rqma.6` ran them against the working tree, on
projects built for the run. Both are recorded under each entry, and both rooms are macOS on
CPython 3.13 — no leg of this project's Linux, 3.10-3.12 or locale matrix was entered by either.

#270 was added on the same day by `beadloom-rqma.8` and is the one that says why a re-run is the
standard. It was called closed by a tracker comment and by two SPECs while two of the three
surfaces it names were still live, and the entry's own **Held by:** line pointed at a test that
had been deleted. An entry moved on the strength of the fix would have recorded all of that as
done — so this one records, per surface, which bead closed it and what the re-run printed.

270. ~~[2026-09-09] [MEDIUM] four ways of misdeclaring `issue_log:` reach the same gate verdict as declaring none~~ **CLOSED (verified 2026-09-12)**

    **Verified fixed 2026-09-12 on all THREE surfaces this entry names**, on a foreign
    two-package `src/core` + `src/web` project built for the run and never on this repository,
    whose own config declares the block correctly and hides the defect. Exit codes read without
    a pipe. The entry was closed in two acts and the first did not cover what the second found:
    `beadloom-rqma.7` moved the Gate leg onto `read_log_declaration`, and `beadloom-rqma.8`
    moved the two COMMAND surfaces onto it after `beadloom-qae9` measured them still live.

    | Surface | Declaring nothing | `ledger:` written `ledgr:` | A config that could not be read | Closed by |
    |---------|-------------------|----------------------------|---------------------------------|-----------|
    | `beadloom ci`, step `issue-log` | rc 0, `SKIP: skipped — no issue log is declared; add an `issue_log:` block …` | rc 1, `FAIL: 0 leg(s) run; 1 entr(ies) declared, 1 unusable: issue_log (it has no `ledger:` key; it has `path:`, `ledgr:`)` | the STEP skips and WARNs, `whether this project declares an issue log is unknown` — **not reached through `beadloom ci`**, which ends in `resolve_scan_paths` first (#287) | `beadloom-rqma.7` |
    | `beadloom issue-number allocate` | rc 2, `Refused: no issue log is declared; add an `issue_log:` block …` | rc 2, `Refused: issue_log: it has no `ledger:` key; it has `path:`, `ledgr:` — give the entry `path:`, `ledger:`, …` | rc 2 with the parse failure — unchanged by `beadloom-rqma.9`, and correct: a caller that is about to ALLOCATE a number must refuse | `beadloom-rqma.8` |
    | `beadloom issue-number check` | rc 0, `No issue log is declared — no leg ran.` | rc 1, `1 entr(ies) declared, 1 unusable — no leg ran.`, and the refusal on the line beneath | rc 0, `Whether this project declares an issue log is unknown — no leg ran.` with `.beadloom/config.yml could not be read: <why>` beneath; `--json` `"declared": null`, `"undetermined": true` | `beadloom-rqma.8`, and `beadloom-rqma.9` for this column |

    **The fourth column is the shape this closure cycle added last**, and it is recorded here on
    the same standard as the other two: per surface, with the sentence and the exit code. Before
    `beadloom-rqma.9`, `check` printed `No issue log is declared — no leg ran.` at rc 0 over a
    config it had never opened — the opt-out's sentence, byte for byte, for a project that may
    have declared a log perfectly well. The state has a machine spelling now, because
    `"declared": false` is a false statement when the truth is unknown: the field widened from
    `bool` to `bool | null`. Two shapes were measured for this column, a config that does not
    parse and one whose top level is a list; both give the same sentence with their own `why`.
    `beadloom-qae9`'s fourth pass is what found the table a surface short.

    **The allocator was the surface the feature's own Surfaces table lists first**, and the one
    still printing the opt-out's sentence byte for byte while the Gate beside it named the key.
    `allocate_number` called a resolver documented as "the USABLE log and ledger, for a caller
    with nothing to say about a refusal", and a person at a terminal has everything to say about
    it. It calls `declared_log` now, which raises with the refusal's own `why` and
    `remediation`; the resolver was deleted rather than left for the next caller to pick up.

    **The third surface was not the shape this entry measured and was the same false green.**
    `issue-number check` never printed the opt-out's sentence, so it escaped the byte-identical
    comparison above: it printed `No duplicate, unwritten or unclaimed number.` and exited 0
    over a log it had never opened. A clean verdict over a population of zero is the defect this
    epic is named for, so it was closed with the other two rather than filed as a fourth.

    **The four misdeclaration shapes, re-run on the allocator** — `path:` written `paths:`,
    `ledger:` written `ledgr:`, `issue_log:` given a scalar, and a config that will not parse —
    give four distinct sentences, each naming the entry and the keys it does carry, while the
    project that declares nothing keeps the sentence it had. One remediation named a command and
    now names the repair: a config that could not be parsed told a person running `issue-number
    allocate` to "run the gate again", because that refusal is shared with the Gate and nothing
    else had ever rendered it.

    **Held by:** `tests/test_issue_number_command.py`, which holds the misdeclared output
    against the opt-out's own output rather than against a literal, so rewording either side
    cannot pass it; the scenario `A misdeclared log refuses the allocator with the key it could
    not read` in `tests/acceptance/features/issue_numbers.feature`; and, for the Gate leg,
    `tests/test_a_declaration_that_cannot_be_used_is_not_no_declaration.py`. The
    `xfail(strict=True)` named in the original **Held by:** line below was retired by
    `beadloom-rqma.7` and no longer exists. That stale line is what `beadloom-qae9` found still
    pointing at a test that was gone while three documents already called the entry closed,
    which is why this note names tests that exist rather than saying the entry is held.

    **Tracker:** `beadloom-rqma.7` (the Gate leg) and `beadloom-rqma.8` (both commands).

    **The record below is the entry as filed, unedited.**

    **Severity:** medium (a project that opted in and mistyped one key is told it opted out, and the Gate is green)
    **Command:** the `issue-log` step of `beadloom ci`, and `beadloom issue-number check`
    **Context:** BDL-068 S6, `beadloom-0mdo.69`. The step blocks on a duplicate number, and it earns that by never reddening a project that has not opted in: "The log is DECLARED in `.beadloom/config.yml`; an adopter who declares none gets a named skip."
    **Measured:** with `path:` misspelled as `paths:`, with `ledger:` misspelled, with a block that will not parse, and with `issue_log:` given a scalar instead of a mapping, `_step_issue_numbers` returns the same `(skipped=True, "skipped — no issue log is declared; add an `issue_log:` block with `path:` and `ledger:` to .beadloom/config.yml")` a project with no block at all gets. `resolve_issue_log` emits `logger.warning("%s needs both %r and %r", ...)`, and the Gate renders no logging channel.
    **Why it matters:** this is the epic's own two-reasons-one-verdict class inside a check S6 shipped, and the direction is the unsafe one — the reason a project opted in is that its numbers had collided five times, and the misdeclaration silently returns it to the state the collisions happened in. `log_missing` already proves the shape is available: a declared log that is absent is a finding rather than a skip.
    **Expected:** a declaration this reader could not use is its own outcome, named as such, with the key it could not read. A skip stays a skip only for a project that declared nothing.
    **Held by:** `tests/test_the_flow_checks_an_arrangement_that_is_not_ours.py`, `FINDING BDL-068.S6-3`, `xfail(strict=True)` over four parameterised misdeclarations, each compared against the opt-out's own verdict so that rewording one side cannot pass it.
    **Related:** #173 (a leg that read nothing must say so), #267 (the population the same check states correctly).

282. ~~[2026-09-10] [CRITICAL] a virgin `init` leaves the Gate RED on the documents it just wrote, and the remediation the error names does not clear it~~ **CLOSED (verified 2026-09-12)**

    **Verified fixed 2026-09-12** on a project that is not this repository, built for the run: `pyproject.toml` naming `adopter2pkg`, two packages `src/core/` and `src/web/`, one function each. Against the working tree of `features/BDL-069`, every exit code read without a pipe: `beadloom init --yes --mode bootstrap` **rc 0** (`Graph: 3 nodes, 3 edges`), then `beadloom ci` **rc 0** with `sync-check PASS: 4 pair(s) fresh`. Nothing was edited by hand between the two commands, which is the whole of issue (a) — the skeleton names the modules `missing_modules` reads, because `init` takes them from the index it has just built (`beadloom-qylh`).

    **Issue (b), the remediation, measured on the same project.** A module added with no annotation makes its pairs stale, and the Gate prints what will clear it and why re-attesting will not: `doc-stale: core: doc out of sync with code (untracked_files: audit.py) — … re-attesting cannot clear untracked_files, because no pair exists for such a file to attest`. `missing_modules` carries the same shape of remedy from the same table (`doc_sync/engine._CONTENT_REMEDIES`), and only the three hash reasons still name `sync-update` (`REASONS_ATTESTATION_CLEARS`, an allow-list, so a reason added later is not clearable until it has been measured to be — `beadloom-h7b3`).

    **The "also seen, minor" is fixed with it:** that run reports `2 stale pair(s)`, not `4 stale doc(s)` for two documents. A pair is a document AND a code file, one body computes the number and carries the noun with it (`beadloom-rqma.5`, `beadloom-yn6i`).

    **Also measured on a WHEEL** built from this branch by `beadloom-956f` on 2026-09-12, beside the published 4.0.0 on the same fixtures: published `init` rc 0 then `ci` rc 1 `6 stale doc(s)`; this tree `init` rc 0 then `ci` rc 0 `6 pair(s) fresh`. Two parties, two rooms, one verdict — and neither room was Linux, CPython 3.10-3.12 or either locale leg.

    **Tracker:** `beadloom-4fdn`, which said it would stay open until this move was made.

    **Severity:** critical (it is the adopter's FIRST two commands, and following the instruction printed by the failure reports success while changing nothing about the verdict)
    **Command:** `beadloom init --yes --mode bootstrap`, then `beadloom ci`, then `beadloom sync-update <ref>`
    **Context:** measured on the PUBLISHED 4.0.0 wheel, before handing Beadloom to a team for outside validation. The project is not this one: a fresh git repository, `pyproject.toml` naming `myapp`, two packages `src/ledger/` and `src/billing/`, one function each. `uv run --isolated --no-project --with beadloom==4.0.0`.
    **Measured on 2026-09-10:**

    ```
    beadloom init --yes --mode bootstrap   rc 0   Graph: 3 nodes, 2 edges
    beadloom ci                            rc 1   sync-check FAIL: 4 stale doc(s)
        doc-stale: ledger:  domains/ledger/README.md  (missing modules: core)
        doc-stale: billing: domains/billing/README.md (missing modules: core)
    ```

    **Issue (a): `init` writes documents that fail `init`'s own freshness rule.** The skeleton it emits carries `# ledger`, a `## Source` section naming `src/ledger/`, `## Dependencies` and an empty `## Features`. It never names the module `core`, and `missing_modules` is exactly the check that requires it. Nothing the adopter did produced this: it is the output of one command failing the next command in the same quickstart.

    **Issue (b), and the worse half: the remediation named in the failure does not work.** The error says *"run `beadloom sync-update ledger` to review and re-attest"*. Measured:

    ```
    beadloom sync-update --yes --all       rc 0
        Re-baselined billing: attested 2 pair(s).
        Re-baselined ledger:  attested 2 pair(s).
        Marked 2 ref(s) synced (4 pair(s) total).
    beadloom ci                            rc 1   sync-check FAIL: 4 stale doc(s)   <- unchanged
    ```

    `sync-update` re-baselines HASHES. `missing_modules` is a claim about the document's CONTENT — the module has to be named in the prose — so no amount of re-attesting can satisfy it. The command reports success on its own terms and the adopter is told, twice, that four documents are stale, with an instruction that will never move them. That is a loop with no exit inside the tool's own output.

    **What actually clears it,** measured: add a section naming the module to each README by hand. `beadloom ci` then exits 0, `sync-check PASS: 4 pair(s) fresh`. Thirty seconds once you know; undiscoverable from the message.

    **Why this is CRITICAL rather than MEDIUM.** BDL-UX #192 was filed as *"A virgin `beadloom init --yes` leaves `beadloom ci` RED"* and ranked in the ROADMAP as **the adopter-facing blocker**. It was fixed for the `domain-needs-parent` leg and shipped in 4.0.0 — verified. The red did not go away; it MOVED to `sync-check`. An entry that names one leg closes when that leg is fixed, and the property it was really about — *the first two commands disagree* — survives it. This entry is written about the property.

    **Expected:**
    - the skeleton `init` writes should pass the freshness rule `init` also installs, on the day it is written — either by naming the modules it already knows (they are in the index it just built) or by the pair starting attested;
    - and separately, `missing_modules` must not print a remediation that cannot fix it. Either name the right action (edit the document; `beadloom docs polish` is the generator) or say plainly that re-attesting will not clear this reason.
    **Also seen, minor:** every stale pair is reported TWICE — `4 stale doc(s)` for two documents.
    **Related:** #192 (the same property, one leg earlier), #214 (the other first-run defect, on the single-package layout), #279 (`sync-update --all` re-baselines more than its help names).

214. ~~[2026-08-31] [CRITICAL] `init` writes two nodes with the same `ref_id` on the classic Python src-layout, and the loader silently keeps one~~ **CLOSED (verified 2026-09-12)**

    **Verified fixed 2026-09-12** on the layout the entry is about, built for the run and not this repository: one package `src/ledgerkit/` in a project named `ledgerkit`. Against the working tree of `features/BDL-069`, exit codes read without a pipe: `beadloom init --yes --mode bootstrap` **rc 0** reporting `Graph: 2 nodes, 1 edges`, `beadloom status` then reporting **`Nodes: 2`** — the number `init` said it wrote — and `beadloom ci` **rc 0**. On the published 4.0.0 the same two commands reported 2 and then 1.

    **The consequence the 2026-09-10 re-measurement added goes with it.** Both nodes survive, so `domain-needs-parent` is evaluated over a population that contains a domain instead of going inert, and the green is no longer produced by the loss. The writer disambiguates rather than leaving the loader to resolve a collision silently (`beadloom-cgco`), and a duplicate `ref_id` in a graph file is now REPORTED with both nodes and the consequence named — `beadloom ci` rc 1 with `Duplicate ref_id 'core': kept services.yml (kind=service, source 'src/core/'), dropped services.yml (kind=domain, source 'src/web/') — nothing under 'src/web/' is owned, checked or counted` (`beadloom-39ap`, reproduced by the review `beadloom-qae9` on a planted duplicate).

    **Also measured on a WHEEL** built from this branch by `beadloom-956f` on 2026-09-12, beside the published 4.0.0 on the same fixture: published `status` `Nodes: 1`, this tree `Nodes: 2`, no hand editing. Two parties, two rooms, one verdict — and neither room was Linux, CPython 3.10-3.12 or either locale leg.

    **Tracker, two beads for one number:** `beadloom-5cpe` and `beadloom-7c6k` were both filed against #214 and both close with this move.

    **Severity:** high (the most common Python layout there is, and the failure is silent in both directions — a node disappears and the gate stays green)
    **Command:** `beadloom init --yes --mode bootstrap`
    **Context:** measured during the BDL-067 review by the review subagent, on a fresh `ledger` project laid out as `src/ledger/`.
    **Measured:**

    ```
    beadloom init --yes --mode bootstrap  ->  rc 0   Graph: 2 nodes, 0 edges
    services.yml                              TWO nodes with ref_id `ledger` — one service (root), one domain
    the loader                                keeps ONE
    beadloom lint --strict                ->  domain-needs-parent:rule_liveness:warn
    beadloom ci                           ->  rc 0
    ```

    **Issue:** the root `ref_id` comes from `_detect_project_name` (the `pyproject`/`package.json` name) and the domain `ref_id` comes from the source directory; on `src/<project>/` those are the same string. The graph loses a node, and because the surviving node is the root, `domain-needs-parent` goes **inert** rather than failing — so the gate reports a warning about rule liveness and exits 0. The adopter is told nothing.
    **Not a regression, and not caused by BDL-067:** pre-fix behaviour is identical. BDL-067 deliberately carves out a domain whose `ref_id` equals the root's (`onboarding/scanner/bootstrap.py:69`), because a self-edge is not a parent — that carve-out is right, and the defect is upstream of it.
    **Expected:** unique `ref_id`s, not an edge. Disambiguate the colliding node, and make a duplicate `ref_id` in a *generated* graph something the writer refuses rather than something the loader silently resolves.
    **Numbering:** first filed as #211, which is already taken by the closed 1.x-description issue of 2026-08-27 further down this file. Caught by the `beadloom-e8s4.6` subagent, which noticed `CHANGELOG.md:17` and `docs/domains/onboarding/README.md:31` citing #211, before the duplicate shipped. The coordinator's own check had missed it: `grep -nE '^21[0-9]\. \['` does not match a closed entry, which is written `211. ~~[`. That is the `mr2l.91` shape — two issues numbered 187 — one allocation away from happening a second time.
    **Tracker:** `beadloom-7c6k`. Filed separately from BDL-067 by owner decision — a different defect with a different fix, deserving its own measurement rather than a line at the end of another PR.


    > **RE-MEASURED 2026-09-10 on the PUBLISHED 4.0.0 wheel, and RAISED to critical.** It still
    > reproduces, and what the re-measurement added is the CONSEQUENCE, which this entry did not
    > have. On a fresh repository whose package is named after the project (`myapp` /
    > `src/myapp/`) — the ordinary single-package src-layout — `beadloom init --yes --mode
    > bootstrap` reports `Graph: 2 nodes` and `beadloom status` then reports `Nodes: 1`. The node
    > that survives is the empty `service` root; **the one that is dropped is the `domain` node
    > carrying the source**. No command says so: not `status`, not `doctor` (which reports two
    > unrelated warnings), not `beadloom ci`, which exits 0.
    >
    > **And the green is a population of zero.** With the domain node gone, `domain-needs-parent`
    > reports `cannot fire: its 'for' kind 'domain' matches none of the 1 nodes in the graph …
    > counted as evaluated but checks nothing`. Rename the root's `ref_id` by hand so both nodes
    > survive, and the same Gate turns RED: `Node 'demoapp' (kind=domain) violates require rule
    > 'domain-needs-parent'`. So on this layout the adopter's green Gate is green BECAUSE a node
    > was silently discarded — the phantom-population class BDL-068 exists to remove, reached
    > through the adopter's first command.
    >
    > This also narrows a claim made about #192 on 2026-09-10: that entry was verified fixed on a
    > single-package tree where `beadloom ci` exited 0, and that particular zero was produced by
    > THIS defect rather than by the fix. The fix itself is real and was confirmed separately —
    > a two-package project emits both `part_of` edges — but "a virgin init leaves a green Gate"
    > is false, and #282 records where the red actually is.

### Verified against current behaviour on 2026-09-10 (the 4.0.0 records sweep)

Twelve entries whose own bodies already recorded a fix or a withdrawal, and which were
nonetheless still filed under **Open Issues**. They were not moved on the strength of those
notes. Each was re-run against current behaviour first, because the 2026-08-31 sweep above
checked four entries the same way and found **three of them still live** — reading the note is
exactly the step that sweep proves insufficient.

Two of the twelve — #192 and #216 — said in their own text *"not yet merged, so this entry
stays here until it is"*. `features/BDL-067` is merged and shipped in 4.0.0, so the condition
they named has been met; both were verified on the **published wheel** rather than on this tree,
which is the room an adopter is in.

266. ~~[2026-09-09] [MEDIUM] a clean room has no `.git`, so a version attributed to `git` loses its subject and reddens the Gate at HEAD~~ **CLOSED (verified 2026-09-10)**

    **Verified fixed 2026-09-10** in a clean room built by `beadloom clean-room` from `0404280f`, which carries no `.git` by construction: `docs-audit` reports **PASS** with `COULD NOT JUDGE 5 version token(s) naming git — unconfirmed here`. The tokens are no longer compared against this project's own version, so the leg no longer reddens the room.


    **Severity:** medium (every clean-room Gate run on this repository is rc 1 on a document nobody carried, and the room's own "what this room cannot answer" sentence does not name it)
    **Command:** `beadloom clean-room <bead>` then `beadloom ci` inside the room
    **Context:** BDL-068 S6, `beadloom-0mdo.77`. The clean room is the instrument every bead of two epics reports its verdict from, and it prints the limits of its own answer.
    **Measured:** `beadloom ci` in `room-beadloom-0mdo.77` returned rc 1 with exactly one error — `docs/domains/application/components/active-table/DOC.md:227 doc-fact-stale: version: doc says '2.49.0' but project state is '3.0.2'`. The sentence is `Measured on git 2.49.0 in two isolated rigs`, and it is not stale. The same tree in the working directory reports `No stale mentions found`. Reproduced at HEAD with none of that bead's files carried: `git archive HEAD` into a control directory, `beadloom reindex --project`, `beadloom docs audit --project` — one stale mention, the same line.
    **Cause, not inferred:** `doc_sync/version_subjects.py:140` derives the subject name `git` from `(project_root / ".git").exists()`. A room built by `git archive HEAD` carries no `.git` by construction, so `git` leaves the derived vocabulary, `2.49.0` loses its nearest subject and is compared against this project's version. `beadloom-0mdo.63` recorded that `git` needed no `docs_audit.subjects` entry, which was measured in the tree and is false in a room.
    **Why it matters:** this is the second thing the room's no-`.git` property reaches, and only the first is documented. The room already says a freshness check inside it has no baseline; it does not say that a derived FACT can change its verdict. A verdict that is red for a reason belonging to the instrument is the class BDL-UX #258 already cost this epic — everyone learns to discount it, and the day a real red appears it is discounted too.
    **Expected:** one of two, and the choice is a decision rather than a detail. Either the room carries what the derivation needs — a marker the room writes saying it came from a git tree — or the derivation stops asking the filesystem a question about vocabulary and reads the subject from what the project declares, the way it already reads every distribution name from `pyproject.toml`. The second is the shape `.63` chose everywhere else.
    **Workaround:** a `docs_audit.subjects` entry for `git` in `.beadloom/config.yml` makes the name declared rather than derived, which is the same route `.63` took for `bd`. Not applied by `beadloom-0mdo.77`: it is a change to the audit's configuration, outside that bead's axes, and applying it would hide the finding before it was recorded.
    **Filed as:** `beadloom-0mdo.81`.
    **Related:** #253 (the fix this is the residual of), #258 (a permanent red in a clean room, same consequence), #256 (the room resolving something to the main tree).

    > **Fixed in BDL-068 S6 (`beadloom-0mdo.81`), in the AUDIT rather than in the room.** Neither of the two options this entry offered was taken verbatim. Carrying a marker would fix the room `beadloom clean-room` builds and no other directory an export produces, and reading `git` from what the project declares is not available -- no manifest declares git, which is why `.63` reached for the filesystem in the first place. What was wrong was the ANSWER given for an absent source: `.git` missing cannot tell a project that never used git from an export of one, so the derivation now records `git` as UNRESOLVED rather than dropping it. An unresolved name stays in the vocabulary and still wins the attribution walk, and `compare_facts` routes its mentions to `AuditResult.unjudged` -- a population apart from `attributed`, reported on the `beadloom ci` docs-audit line (`COULD NOT JUDGE N version token(s) naming git -- unconfirmed here`), in the human report with the reason, and in `--json` under `unjudged_versions` / `unresolved_version_subjects`. The declared-list workaround this entry names was deliberately NOT applied, and `.beadloom/config.yml` now says so where a reader would reach for it: a second hand-written vocabulary is the drift the derivation exists to prevent, and this project has shipped that mistake twice. Measured both ways: clean room at HEAD with zero carried files rc 1 on exactly this error before, rc 0 with the token named after; the tree rc 0 with `19 mention(s) fresh` before AND after, with `unjudged` empty there because `.git` confirms `git` in a working tree.

258. ~~[2026-09-08] [MEDIUM] one test can never pass in a clean room, so every clean-room verdict in this epic carried a permanent red that everyone learned to discount~~ **CLOSED (verified 2026-09-10)**

    **Verified fixed 2026-09-10** in that same room: `tests/test_bead15_s3b_coverage.py` runs **50 passed, 1 skipped, rc 0**, and the skip names both absent baselines *and* what would make it run — "WHAT MAKES IT RUN: either baseline." A skip with a reason, where the entry found a permanent failure.


    **Severity:** medium (it is the always-red check this project already has a principle about, sitting inside the discipline the project uses to verify everything else)
    **Command:** the clean-room convention; `beadloom clean-room` since `beadloom-0mdo.37`
    **Tracker:** routed to S6
    **Context:** measured by `beadloom-0mdo.40` in S6 wave 4, which checked rather than repeated the sentence everyone had been writing.
    **Issue:** `tests/test_bead15_s3b_coverage.py::test_all_new_node_pairs_are_fresh` **cannot pass in any clean room**. Doc-freshness baselines live in the gitignored index database, and no `git archive` carries them. It is not a property of a particular room or of a particular bead's files — it reproduces at HEAD with **zero** carried files.
    **Why it is worth an entry rather than a footnote:** roughly thirty agent reports across BDL-067 and BDL-068 say some version of *"green in a clean room over N files; the one failure is the room's stated no-`.git` property"*. That sentence is true and it has been written so often that it stopped being read. This project holds, in its own words, that **an always-red check is an ignored check, and an intermittently-red one is worse** — recorded on BDL-UX #233. Here the always-red one has been trained into the report format itself.
    **The cost is not the test.** It is that "one failure, the expected one" is now the shape of a correct clean-room verdict, so a *second* failure has to be noticed against a background that already contains one. Several agents in this epic did notice — `beadloom-0mdo.41` and `.61` both reproduced their extra failure at HEAD in a control room to prove it was not theirs — which is exactly the work the discount makes necessary every time.
    **Expected:** either the room can carry what the test needs (a baseline built inside it, which `beadloom clean-room` is now the single place to arrange), or the test declares that a room is not its environment and skips there **with a reason** — the distinction this epic has shipped twelve times. What it must stop being is a failure that everyone knows to ignore.


    > **CLOSED 2026-09-09 by `beadloom-0mdo.76`, and the population was counted by RUNNING rather than
    > by reading the reports.** Exactly **one** test fails in a clean room at HEAD — 1 failed, 9 384
    > passed, 59 skipped — and roughly 40 of those skips already declare a checkout property. A
    > population of one argued for the skip, which was this entry's own stated first outcome.
    > The skip is decided by `sync-check`'s **`baseline: none`** field and never by `status`, so the
    > tree's 34 `unverified/sibling_symbols_changed` findings still fail as they should. A skip that
    > swallowed those would have been the discount in a new place.
    > **Measured consequence:** `beadloom-0mdo.76`'s own room came back **9 392 passed, 60 skipped,
    > 1 xfailed, 0 failed** — the first all-green clean room this epic recorded, after roughly thirty
    > reports whose phrasing had the failure built into it.
    > **The entry's cost claim held.** What it bought is not one test: it is that "one failure, the
    > expected one" is no longer the shape of a correct verdict, so a second failure no longer has to
    > be proved real against a background that already contained one.

248. ~~[2026-09-04] [MEDIUM] the room census carries platform and interpreter but not locale, so the one leg this project keeps tripping on cannot be entered from a developer machine~~ **CLOSED (verified 2026-09-10)**

    **Verified fixed 2026-09-10:** `beadloom rooms` prints `locale utf-8` as a dimension of the room this run is in.


    **Severity:** medium (the instrument that qualifies every verdict in two epics is measured over a narrower vocabulary than the rooms it counts against)
    **Command:** `beadloom rooms`, `tests/room_simulation.py`
    **Tracker:** `beadloom-0mdo.50`, routed to S6
    **Context:** found by `beadloom-0mdo.49` while using the simulation to reproduce PR #61's red `tests-locale (C)` leg, and attributed by two controls rather than inferred.
    **Issue:** BDL-068 S3 shipped `room_simulation.py` so a CI leg could be entered locally — it replaces `current_room` at `pytest_configure`, and S3's own bite test proved it reddens exactly `[Linux/3.10]` and `[Linux/3.11]` from a laptop. It carries the platform and interpreter dimensions. It does not carry locale: `current_room()` derives no `locale`, so `beadloom rooms` reports the C leg as unentered while the process genuinely is running under an ASCII filesystem encoding. The verdict errs in the safe direction — it under-claims — and it is still wrong, about the one leg this project has now been bitten by twice (BDL-061 S2; BDL-068 S4 / PR #61). Used suite-wide the plugin also manufactures 11 failures.
    **Why it is worse than a missing field:** *"0 of the 21 declared rooms entered"* is the sentence every verdict across two epics has been qualified with. If the census cannot represent a dimension the CI matrix declares, that count is measured over a smaller vocabulary than the 21 it names — a population narrower than it appears, which is this epic's own subject inside the instrument the epic built to state it.
    **Expected:** `current_room()` derives the locale the way it derives platform and interpreter; the simulation carries it, so the leg is enterable locally, which is the whole point of S3's deliverable and is presently true for two dimensions of three. Diagnose the 11 manufactured failures before recommending the plugin suite-wide — `beadloom-0mdo.49`'s bead comment carries the two controls that attributed them.
    **Already measured, do not re-cost:** a suite-wide guard against reading a subprocess with no explicit encoding is not a new instrument. `tests/test_locale_independent_io.py::TestEveryTextIoSiteStatesItsEncoding` already is that guard, rooted at `src/beadloom`. Extending its root to `tests/` costs 26 triage decisions, counted rather than estimated.


    > **CLOSED 2026-09-08 by `beadloom-0mdo.50`, which also corrected this entry's own attribution.**
    > `current_room()` now derives the locale, so a run under `LC_ALL=C` is a run in that room and
    > says so, and `room_simulation.py` carries the dimension. `ci.yml`'s matrix value is deliberately
    > left unchanged (#249 is about the reproduction, not the leg).
    > **The "11 manufactured failures" in this entry were not the plugin's.** They came from one
    > malformed room spelling — 13 against 3 on the same tree, one word different. Suite-wide with the
    > plugin is 9 363 passed / 0 failed. `beadloom-0mdo.49` attributed them to the plugin, the
    > coordinator wrote that into this entry and repeated it in three launch prompts, and nobody
    > re-derived it until the bead that had to.
    > **That is the fourth time in this epic a claim about a tool survived on being repeated rather
    > than re-measured** — after #194, #237 and #164, all filed against a working `bd`. The difference
    > here is that it was caught inside the epic, by the bead the claim would have misdirected.

247. ~~[2026-09-04] [MEDIUM] the push Gate does not run the suite, and nothing in its output says the suite is not among the things it checked~~ **CLOSED (verified 2026-09-10)**

    **Verified fixed 2026-09-10:** `beadloom ci` prints `not run by this gate: the test suite (…), the style linter (…), the type checker (…)` — all three, each by the command line that would run it.


    **Severity:** medium (agent-facing; it cost this project a red PR across six legs, measured)
    **Command:** `beadloom ci`, the pre-push hook
    **Tracker:** routed to S6
    **Issue:** `beadloom ci` runs reindex, lint, sync-check, docs-audit, docs-quality, doc-spaces, scope-check, config-check and doctor. It does not run `pytest`. That is a reasonable division — the Gate is about documents and architecture — and every step it *does* run is named in its output. What is missing is the other half of this project's own rule: the Gate never says the suite is not among them.
    **Why the surrounding text invites the mistake:** CLAUDE.md calls the pre-push hook "the full `beadloom ci`" and the coordinator skill calls it "the authoritative blocking backstop" whose red "blocks the push". Read together, a green Gate at push time reads as the last line of defence before a PR. For tests it is not one.
    **Measured, and by the coordinator that wrote most of this epic:** BDL-068 S4's docs wave introduced an inline code span spilling `<doc>` onto the next line in `docs/services/cli.md`. `beadloom ci` returned rc 0 twice over that tree. PR #61 opened and **all six test legs went red on that single test** — `tests/test_site_markdown_compiles.py::test_no_inline_code_span_spills_a_tag_onto_the_next_line`, which reproduces locally in 0.07 s. Roughly 55 runner-minutes to learn something one local command answers instantly. The same conflation had already cost a red tree earlier in the slice, at `8befa96`.
    **This is the epic's own rule turned on the epic's own Gate.** S4 shipped `NOTHING TO CHECK` for an empty typed surface, `not compared` for an unowned path, `not_covered` for an unresolvable write target and `unresolved` for an unreadable population — four instruments taught to distinguish "checked and clean" from "not checked". The Gate itself makes no such distinction about the largest thing it does not do.
    **Expected:** the Gate names the suite as not run, the way it already names the room it entered (`0 of 21 declared room(s)`). One line — `tests: NOT RUN — the suite is not a Gate step; run \`uv run pytest\`` — costs nothing and removes the reading. Whether the pre-push hook should additionally run the suite is a separate and more expensive question; do not conflate the two, and answer the cheap one first.
    **Not a defect in the steps it runs.** Every one of them reported honestly. The gap is a promise the surrounding documents make on the Gate's behalf, which the Gate is silent about.


    > **CLOSED 2026-09-08 by `beadloom-0mdo.48`, and it was three things, not one.** The Gate now names
    > the verifications this project declares that no step of the run performed, derived from the run's
    > own step list — so a suite step added later removes the line by the same act — and from the CI
    > workflows through the reader the room census already uses. On this repository it names **three**,
    > and the second and third had never been filed: the test suite, **the style linter** and **the type
    > checker**.
    > **How the other two hid, and it is the part worth keeping:** the Gate's own step is called `lint`
    > and checks **architecture boundaries**, not source style. A reader seeing `lint PASS` concludes
    > `ruff` passed. It did not run. `mypy` did not run either. So this project has been reading a green
    > Gate as covering three verifications it performs none of, and the one that got noticed is the one
    > that cost a red PR.
    > **A name that means something narrower than the reader assumes is the same defect as a check that
    > is silent** — the population is not what it appears, and nothing in the output says so. That is
    > this epic's subject arriving through vocabulary rather than through logic.
    > **The expensive half is recommended and deliberately not implemented:** the suite takes 7 min 52 s
    > on this machine against roughly 55 runner-minutes for one red PR. That trade is a decision for the
    > owner, and the cheap line does not wait on it.

237. ~~[2026-09-04] [MEDIUM] `bd merge-slot acquire --wait` does not wait, and cannot serialise agents that share one tracker identity~~ **CLOSED (verified 2026-09-10)**

    **Verified withdrawn 2026-09-10** against bd 1.0.4, by exit code rather than by reading: `acquire` by a second holder exits **1**, `release` by a non-holder exits **1**, `release` by the holder exits **0**. The primitive excludes and is owner-checked; the entry's claim was about our call form.


    **Severity:** medium (the convention that keeps two agents out of one commit is the one that silently does nothing)
    **Command:** `bd merge-slot acquire --wait` / `check`
    **Context:** BDL-068 S4 wave 3, `beadloom-0mdo.33` about to commit beside `beadloom-67t1` in one working tree. Every launch prompt in this epic carries "take `bd merge-slot acquire --wait` before committing and `release` after".
    **Issue:** two failures, and the second makes the first unfixable from here. `acquire --wait` returned **immediately** with `Slot held by v.zoologov, added to waiters queue (position 5)` and exit 0 — it queued and returned rather than waiting, so an agent that follows the instruction proceeds to commit exactly as if it had the slot. And the holder it named was `v.zoologov`, which is who **I** am: every role in this repository writes under one tracker identity, so the slot cannot tell the holder from the waiter. `bd show beadloom-merge-slot` says `Updated: 2026-09-03` — the hold is a day old and belongs to no live agent — and the queue carries four stale waiters (`coordinator`, `agent-viaj-12`, `agent-viaj-13`, `probe`) from sessions that ended. There is no safe move: waiting deadlocks on a stale hold, and `release` would release whatever a live neighbour holds.
    **Why it matters:** this is the same root the review's independence check already reports rather than enforces — one identity for every role — arriving in a primitive that is supposed to be an exclusive lock. A mutex whose holder is indistinguishable from its claimant is not a mutex, and `--wait` returning at once means nobody finds that out. The serialisation this epic's waves depend on is currently carried by the agents not colliding.
    **Expected:** the slot is held by the BEAD, not by the user — `acquire <bead-id>`, so a holder can be compared with a live claim and a stale hold can be aged out with its bead's status. `--wait` blocks until the slot is free or a stated timeout expires, and says which it did; without a timeout it is a poll loop the caller has to write. A hold whose bead is closed is reclaimable, and `check` says how old the hold is rather than only who has it.
    **The last observation, taken after the commit:** the slot then read `OPEN` with no holder at all, `Updated: 2026-09-03` unchanged. So across one wave's commit the primitive was, in order, held by a name indistinguishable from the claimant's, non-blocking on `--wait`, and empty — and nothing was serialised at any point. The commits did not collide because they touched different files, which is the property the slot exists so that nobody has to rely on.
    **Answered on our side, 2026-09-04 (BDL-068 S5, `beadloom-0mdo.39`), and RE-MEASURED — the headline above is wrong about where the defect is.** On bd 1.0.4 (`ce242a879`) in an isolated `bd init` rig, every exit code read without a pipe: `acquire` on a held slot exits **1** and names the holder; `acquire --wait` on a held slot also exits **1**, in 357 ms, so it returns without blocking and SAYS SO through its exit code; four rounds of eight simultaneous `acquire --holder` calls produced exactly one winner each round, so the acquire is mutually exclusive under contention; `release --holder <name>` is owner-checked and refuses a caller that is not the holder; and `--holder` accepts any string, so a bead id can hold the slot today and `check --json` reports it back. The primitive is sound. What granted nothing was OUR CALL FORM — no `--holder`, a bare `release`, and `--wait` under prose of ours that called it blocking, which is what stopped anyone reading the exit code. This entry records exit 0 for that command and I measure 1; I cannot establish why, and the pipe-masking error this project has recorded three times is a hypothesis rather than a measurement.
    **What shipped:** every instruction of the lock in the composed flow and the shipped templates now passes `--holder <bead-id>` and reads the exit code (measured: 6 of 8 sites defective at the tree this started from, 0 of 18 after). `beadloom waves` checks it on every plan as the `landing-order` shared medium, and the statement is a `landing-lock` role duty that `config-check` blocks on, so it reaches the roles that commit rather than living in one slash command.
    **What is still upstream and unfixed:** `--wait` blocking with a stated timeout and saying which it did; `check` reporting how OLD a hold is; a hold whose bead is closed being reclaimable; and the waiters queue draining — nothing removes a waiter on acquire or release, and this repository's slot still carries five identities from ended sessions.

    **Related:** the review-brief independence report (one tracker identity for every role), #235 and #236 (the other two conventions in this wave whose isolation was assumed rather than checked).


    > **WITHDRAWN 2026-09-04 by `beadloom-0mdo.39`, and #194 with it. The primitive is sound; our call form was not.**
    > Measured on bd 1.0.4 in an isolated rig with exit codes read WITHOUT a pipe: `acquire` on a held slot
    > returns **rc 1**; 32 concurrent acquires over four rounds produced exactly one winner each round; and
    > `release --holder` **is** owner-checked. Verified a second time by the coordinator, independently, on this
    > repository.
    > **Both errors were ours and both are this project's own recurring shapes.** `--wait` does not block —
    > by design it enqueues and returns 0, which is what it says it does; exclusion is plain `acquire`, judged by
    > its exit code. And the identity collapse was passing no `--holder`: the flag exists, our instruction never
    > used it, so every caller was the machine's user instead of a bead.
    > **We read the message text and not the status.** That is the pipe-masking family, and it produced two
    > filed defects — one HIGH, one P0 — against a working external tool over nine days. The coordinator
    > verifying this correction masked an exit code through `tail` on its first attempt and got the wrong answer,
    > which is the fourth instance in this epic and is why the shape is recorded rather than the incident.
    > The fix is in `beadloom-0mdo.39`: `acquire`/`release --holder <bead-id>` read by exit code, a new
    > `landing-order` shared medium, and a `landing-lock` role duty. Measured on the same derivation:
    > 8 instruction sites of which 6 were defective at HEAD, 18 of which 0 are now.

236. ~~[2026-09-04] [MEDIUM] a clean room's verdict is decided by which optional extras it installed, and the convention never names them~~ **CLOSED (verified 2026-09-10)**

    **Verified fixed 2026-09-10:** `beadloom rooms` prints `extras all+dev+graphql+languages+mutation+tui+watch` — derived on both sides, never listed.


    **Severity:** medium (the verdict is reported as a claim about the code, and three different verdicts about the same code were measured in one hour)
    **Command:** the clean-room convention (`git archive HEAD` + only your files + `uv run …`), BDL-UX #181, #235
    **Context:** BDL-068 S4 wave 3, verifying `beadloom-0mdo.33`. Room built exactly by the convention, then the same `mypy --strict src/` run three ways.
    **Issue:** the answers were **0, 1 and 82 errors**, over one code base, differing only in which extras the room's environment had. `uv run --extra dev mypy src/` in a room at HEAD reports **82 errors in 19 files** (`textual` is absent, so every TUI class subclasses `Any`); the same command in a room that had earlier installed `--extra tui` reports **1** (`unused-ignore` in `tui/file_watcher.py`, because `watchfiles` is absent); with the five extras the tree's own venv carries it reports **no issues found in 258 source files**, which is what the tree reports. The suite has the quieter half of the same defect: the room ran **8 557 passed, 68 skipped** where the tree ran **8 609 passed, 11 skipped** — about 57 rows that do not execute in a room and do execute on the tree, and a skip is not a failure, so nothing says so.
    **Why it matters:** the clean room exists to make a verdict attributable, and the convention specifies the FILES precisely and the ENVIRONMENT not at all. An agent that follows it exactly gets whatever `uv run` resolves by default, and then reports "green in a clean room over N files" — a sentence that reads as a claim about the code and is a claim about an environment nobody wrote down. The failure is silent in the safe direction here (a room over-reports errors, so the agent investigates) and is not silent in the other one: 57 rows that skip in the room are 57 rows a clean-room verdict did not cover, reported as passed-and-skipped by a runner that has no opinion about which skips were meant.
    **Expected:** the room-building step installs the extras the project declares, and the verdict names them the way `beadloom rooms` already names interpreters and CI legs — the room is a value with a stated composition, not a directory. The cheap first version is a line in the convention (`uv sync --all-extras`); the version this project would prefer is `beadloom rooms` reporting the extra-set dimension alongside the others, so "which room did you measure in" has one answer covering platform, interpreter and environment.
    **Related:** #235 (two agents, one room path — rooms are not neutral), #181 (the clean-room duty itself), #228 (the duty reaches roles only through a prompt).
    **Closed 2026-09-08 by `beadloom-0mdo.38`, in the form this entry asked for rather than the cheap one.** `extras` is now a DIMENSION of the room, derived on both sides and never listed: what this run has comes from the analysed project's distribution as the running interpreter holds it (`Provides-Extra`, the `extra ==` markers on `Requires-Dist`, and whether each named distribution is present), and what a leg installs comes from the install step its job declares (`uv sync --extra …`, `--all-extras`, a `pip install` of a local path with a bracket). The two are compared on what an environment **satisfies**, not on what somebody typed, so a leg installing `dev,languages,tui,watch,graphql` also satisfies `all` and is one room rather than two. `beadloom rooms` prints it, `beadloom ci`'s room notice carries it, `beadloom rooms --dimension extras` loops over it, and `.beadloom-room.json` records it under `interpreter.extras`, so a clean-room report can be reproduced from what it prints. An interpreter holding no distribution of the project's name adds no dimension at all and reports the reason — a value spelling `unknown` would compare unequal to every leg and read as a difference in the environment when what happened is that nothing looked.
    **Re-measured on the fix's own bead, at `6c4d0a9` in one clean room over one code base:** `mypy src/` gives **0 errors under `.[all,dev]` and 82 under `.[dev]`**, and under the second the whole `tui` suite leaves the run — three of its four modules skip cleanly and the fourth stops the collection with an error, so `pytest` collects **9222 items against 8859**. And the dimension found a difference nobody had named, on the machine that added it: this development environment carries `mutation`, which only `mutation.yml` installs, so it differs from every `tests` leg by an extra that was invisible before. The `gate` job is reported unresolved rather than matched, because it installs through a local composite action this report does not follow.
    **What it deliberately does NOT do, and where that went:** the room still does not BUILD an environment. Which extras a verdict should be taken under is a decision rather than a derivation, and #256 owns it — `beadloom-0mdo.74`, which now has the derivation it needs (`installed_extras`, `extras_satisfied_by`) and a measured cost rather than an assumed one.

227. ~~[2026-09-02] [MEDIUM] mypy --strict runs on one Python version locally and four in CI~~ **CLOSED (verified 2026-09-10)**

    **Verified fixed 2026-09-10:** `pyproject.toml` `[tool.mypy]` carries `python_version = "3.10"`, so the type checker targets one declared version wherever it is run from.


    **Severity:** medium
    **Tracker:** `(fixed in BDL-068 S1)`
    **Issue:** `tests (3.10)` and `(3.11)` failed in 18 and 21 seconds on PR #59 while 3.12 and 3.13 passed: `--strict` reports an UNNECESSARY `type: ignore` as an error. Every local measurement in two epics ran `uv run mypy src/` against the developer's own interpreter. Third instance of a claim true of the room it was measured in — after nine macOS greens meeting six red Ubuntu legs, and `mr2l.61`.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show (fixed in BDL-068 S1)`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.

216. ~~[2026-09-01] [MEDIUM] `init --bootstrap` and the wizard leave different trees for the same declared mode~~ **CLOSED (verified 2026-09-10)**

    **Verified fixed 2026-09-10 on the PUBLISHED 4.0.0 wheel**, not on this tree: `beadloom.onboarding.doc_generator.generate_skeletons(project_root: Path) -> dict[str, int]`. The node-list parameter is gone, so no caller can hand it a subset of the tree. The two pinning tests the note names pass (3 selected, 0 failed).


    **Severity:** medium (one declared mode, two entry points, two different graphs — on a project that already carried a graph file)
    **Command:** `beadloom init --bootstrap` versus `beadloom init` answered `bootstrap`
    **Context:** recorded rather than asserted away by BDL-067 `.19`, because closing it was a behaviour change and `.19` was a test bead. Raised as a major by the sixth review and closed by `.21`.
    **Measured** on a project carrying `.beadloom/_graph/legacy.yml` with one service root and one domain `ledger`:

    ```
    only `--bootstrap` left:  ledger with no `docs:` field
    only the wizard left:     ledger with docs: ['docs/domains/ledger/README.md'], that file,
                              and `ledger` in the Domains table of docs/architecture.md
    ```

    **Issue:** one argument. The `--bootstrap` branch called `generate_skeletons(root, result["nodes"], result["edges"])` while every other caller passed no node list and therefore wrote skeletons for every node on disk. `--yes --mode both` carried the sibling of the same defect: it imported the skeletons it had generated seconds earlier.

    > **FIXED on `features/BDL-067` (`.18` and `.21`); not yet merged, so this entry stays here until it is.** Closed by taking the parameter OFF `generate_skeletons` rather than by editing the third call site, since a function that renders a document about the whole tree and can be handed part of the tree is a defect one caller at a time. Pinned by `test_every_branch_leaves_the_same_thing_on_a_tree_it_did_not_start` and `test_the_skeleton_writer_cannot_be_handed_a_subset_of_the_tree`, both measured red before the parameter came off: the docs differed by `docs/domains/ledger/README.md` and the architecture document by whether it named `ledger` at all.

    **Tracker:** `beadloom-e8s4.18` / `beadloom-e8s4.21`, both closed.

194. ~~[2026-08-26] [HIGH] [External: bd 1.0.4] `bd merge-slot` is not an exclusion primitive — every agent is the same actor, and `release` is not owner-checked~~ **CLOSED (verified 2026-09-10)**

    **Verified withdrawn 2026-09-10** by the same measurement as #237 — see its note.


    **Severity:** high (CLAUDE.md mandates this primitive before every commit in a shared working tree; it cannot deliver what it is relied on for)
    **Command:** `bd merge-slot acquire` / `release`
    **Context:** reported by the `.2` dev agent of BDL-062 — its second `acquire` queued rather than granted, it committed and released anyway, and the release may have freed the concurrent `.3` agent's hold. Reproduced by the coordinator immediately after.

    **Two independent defects, both measured.**

    *One — identity collapse.* The actor chain is `$BEADS_ACTOR` → `git user.name` → `$USER`. On this machine:

    ```
    BEADS_ACTOR=<unset>   git user.name=v.zoologov   USER=v.zoologov
    ```

    Every concurrent agent in this repository resolves to the same actor, so `acquire` cannot tell a sibling agent from the holder itself.

    *Two — `release` accepts any caller.* This survives the first defect being fixed:

    ```
    BEADS_ACTOR=agent-A bd merge-slot acquire   ✓ Acquired    Holder: agent-A
    BEADS_ACTOR=agent-B bd merge-slot acquire   ✗ Slot held by: agent-A     <- correct
    BEADS_ACTOR=agent-B bd merge-slot release   ✓ Released                  <- NOT correct
    ```

    `agent-B` unlocked `agent-A`'s hold and was told it succeeded. The primitive is advisory in both directions: it can refuse an acquire, and it cannot defend a hold.

    **Why it matters here.** `.beadloom/flow/claude/CLAUDE.md` instructs every agent to `acquire --wait` before committing and `release` after, because concurrent waves share one working tree. That rule rests on mutual exclusion this primitive does not provide. Two agents can commit interleaved after any stray release — which is exactly what the `.2` agent suspects happened.

    **Partial mitigation, adopted now:** the coordinator exports a distinct `BEADS_ACTOR` per subagent, which restores acquire-time refusal. It does **not** address the release hazard, and saying otherwise would overstate it. A caller-checked release has to come from `bd`.

    Related: #187 of 2026-08-25 (`bd list --json`), also External, also a default of the tracker rather than of Beadloom.
    **Answered on our side, 2026-09-04 (BDL-068 S5, `beadloom-0mdo.39`).** Defect two is real and was reproduced: a bare `release` frees whoever holds the slot. It has a fix that needed no upstream change — `release --holder <name>` IS owner-checked, exits 1 and prints `slot held by alice, not bob`. Defect one has the same shape: `--holder` accepts any string, so passing the BEAD id makes the holder distinguishable between agents that share one tracker actor. Both are now the only forms this project's composed flow and shipped templates instruct, and `beadloom waves` fails the `landing-order` medium on any instruction that is not.
    **The routing fact this entry is the evidence for.** It was filed HIGH on 2026-08-26 and sat for nine days while three epics ran concurrent waves on the primitive it declares broken, until #237 found the same defect independently. Nobody ignored it — it was one entry in a log of 249, and the flow had no way to say "a primitive you depend on every wave is filed as broken". The declared mitigation here ("the coordinator exports a distinct `BEADS_ACTOR` per subagent") was never carried either: nine days later #237 measured the holder as `v.zoologov` again. Both are the same class — a rule that lives only in prose. The half that is now instrumented is that a plan's `landing-order` verdict cites #194 and #237 in the artifact every wave reads. The half that is not is the log knowing which of its entries names a primitive the flow mandates, which needs the issue log as a document KIND with computed facts (S6, `beadloom-mr2l.72`).



    **Third defect, measured 2026-08-27 — the queue admits the holder as its own waiter.** The coordinator held the slot as `coordinator` and ran `acquire --wait` again; instead of being recognised as the holder it was appended to its own queue:

    ```
    holder : coordinator
    waiters: ["v.zoologov", "coordinator", "agent-viaj-12", "agent-viaj-13"]
    ```

    Every `release` then handed the slot back to the same identity, so the queue could not drain and the hold looked permanent from outside. Two agents queued behind it; `.12` polled ~18 minutes across two rounds, saw the holder never change, and committed without the slot — declaring the excursion, and reasoning correctly that leaving finished work uncommitted in a shared tree is the larger version of the hazard the slot exists to prevent.

    **Deterministic reproduction, 2026-08-27, one actor, two commands:**

    ```
    BEADS_ACTOR=probe bd merge-slot acquire         -> acquired
    BEADS_ACTOR=probe bd merge-slot acquire --wait  -> "Slot held by probe, added to waiters queue (position 5)"
    ```

    The holder is enqueued behind itself. `position 5` also shows that waiters from earlier sessions survive a release, so the queue accumulates identities that will never wake.

    **This is not misuse.** The project CLAUDE.md tells every agent to run `acquire --wait` before committing, and an agent that commits twice runs it twice. Following the documented discipline exactly is what corrupts the primitive. The coordinator drained the queue once, used the slot normally for several more commits, and recreated the same deadlock — which then blocked the 3.0.2 release agent, who checked the slot rather than trusting the coordinator's assurance that it had been cleared, and was right to.

    **The coordinator caused this**, by treating `acquire --wait` as idempotent. But a mutual-exclusion primitive that enqueues its own holder behind itself is a deadlock the caller cannot see: `bd merge-slot check` reports a live-looking holder and a growing queue, with nothing distinguishing that from a legitimately busy slot. Combined with the two defects above, an agent following the documented discipline exactly can be blocked indefinitely by a peer that has already finished.


    > **WITHDRAWN 2026-09-04 — see #237's withdrawal note, which covers both.** This entry and #237 are the
    > same defect filed nine days apart, and both were wrong about the same external tool. `acquire` refuses a
    > held slot with rc 1 and `release --holder` is owner-checked; the actor chain analysed here is real and is
    > not what governs the slot when `--holder` is passed. The reporting agent committed after a refusal because
    > it read the printed line rather than the exit code — the failure was ours, at the call site, and the entry
    > stands as a record of how confidently two independent observers can misdiagnose a tool nobody status-checked.

192. ~~[2026-08-26] [HIGH] A virgin `beadloom init --yes` leaves `beadloom ci` RED — the bootstrap writes a domain with no `part_of` edge and a rule that requires one~~ **CLOSED (verified 2026-09-10)**

    **Verified fixed 2026-09-10 on the PUBLISHED 4.0.0 wheel**, in a virgin git repository with one package and no graph: `beadloom init --yes --mode bootstrap` exits **0** and `beadloom ci` in that project exits **0**. `domain-needs-parent` now reports `cannot fire: its 'for' kind 'domain' matches none of the 1 nodes in the graph … counted as evaluated but checks nothing` — a named empty population where there used to be a red gate on the adopter's first command.


    **Severity:** high (the first gate an adopter runs fails on a repository nobody has touched, and the failing rule was written by the same command one step earlier)
    **Command:** `beadloom init --yes --mode bootstrap` then `beadloom ci`
    **Context:** measured while verifying the 3.0.0 BUILT ARTIFACT (`beadloom-mr2l.90`) against a scratch adopter project — a TypeScript service at `0.4.1` with one file under `src/`, installed from the wheel into a fresh venv. Not introduced by 3.0.0: `rules_gen.py` and the bootstrap classifier both predate it. It had never been measured, because everything this project measures runs on this project, whose graph has been hand-authored since BDL-008.
    **Measured, on the built wheel:**

    ```
    beadloom init --yes --mode bootstrap   ->  rc 0   Graph: 2 nodes, 0 edges (preset: monolith)
    beadloom lint                          ->  rc 0
    beadloom lint --strict                 ->  rc 1   domain-needs-parent:require:error:::src:
    beadloom ci                            ->  rc 1
    ```

    **Issue:** the classifier writes a `src` node of kind `domain` and **no edges at all** (`services.yml` has no `edges:` key), while `generate_rules` writes `domain-needs-parent` whenever any node is a domain. The two halves of one command disagree, so the scaffold fails its own gate immediately.
    **Why the existing guard does not cover it:** `rules_gen.py` already carries this exact worry for `feature` — BDL-UX #71 made `has_edge_to` an empty matcher so a feature nested under a service is not flagged, and the comment says requiring a domain parent *"makes a clean bootstrap fail its own `lint --strict` gate out of the box"*. An empty matcher relaxes WHERE the edge may point; it does not excuse a node that has no edge. The `service-needs-parent` rule was removed outright for the same class. So the fix was applied twice, to the two neighbours, and the middle case is what ships.
    **Expected:** one command's output must pass that command's own rules. Two candidate fixes, and the choice is a decision rather than a patch: (a) the bootstrap emits `part_of` edges from every classified domain to the root service node, which makes the graph structurally complete and is what a hand-authored graph looks like; or (b) `generate_rules` omits `domain-needs-parent` when the bootstrap produced no `part_of` edge to require, which keeps the graph honest about what was inferred but ships a project with one fewer structural rule. (a) states a structure the classifier did not verify; (b) leaves the rule to be added when the human authors the parent. Whichever is chosen, `init` must not print `rc 0` over a graph that fails the rules it just wrote.
    **Workaround:** add the edge by hand — `edges: [{src: src, dst: <root-ref-id>, kind: part_of}]` in `.beadloom/_graph/services.yml`, then `beadloom reindex`.

    > **FIXED on `features/BDL-067` (`beadloom-e8s4`, 28 beads, nine review passes). Not yet merged, so this entry stays here until it is.** Both candidate fixes were on the table and (a) was taken — the bootstrap emits the `part_of` edge — with the addition that the epic closed the CLASS as well as the instance: `init` writing a graph and `init` requiring a graph are two halves of one command, and nothing checked that they agreed.
    >
    > **The instance.** `bootstrap_project` and `import_docs` are the two writers of graph nodes, and they now hold ONE post-condition — every node carries at least one outgoing `part_of` edge, to its classified parent where one exists, to the root service node otherwise, and to nothing when the node's `ref_id` is the root's own — computed by one function, `parent_edges.missing_parent_edges`. The fallback branch this report found (a flat `src/index.ts` produces no clusters, so the loop that attaches top-level nodes to the root reaches none of them) is closed by the post-condition rather than by a patch to that branch.
    >
    > **The class.** `beadloom init` no longer reports success over a graph that fails the rules on disk beside it. Every entry point that writes a file under `.beadloom/_graph/` re-indexes and then runs the Gate's own `lint_step` — the same object `beadloom ci` runs, shared rather than restated, so the two verdicts cannot drift — and exits 1 when it does not pass, withdrawing the completion it has already printed and naming each error-severity rule with its node and the graph file that node was written into.
    >
    > **Measured over four entry points and three modes**, not over the one this report used: eight (entry point x mode) cells, derived from `init`'s own source by `tests/test_init_one_table_over_every_axis.py` rather than listed by hand, on fixtures that are not this repository. The entry points are `--yes`, `--bootstrap`, `--import` and the default interactive wizard; the wizard was the branch a human adopter meets first and it carried this exact shape through four green waves, because the tests covering the other two were parametrised over two BINDINGS of `bootstrap_project` and the wizard shares one of them. Two paths take no verdict and both are stated rather than implied: a run that changed nothing under `.beadloom/_graph/`, and the wizard's `edit` review answer, which hands the graph over to be edited by hand.
    >
    > **What is NOT closed, stated because the epic's own accounting requires it.** `init` still ends in a Python traceback on a graph file it cannot handle — 24 runs over the same eight cells crossed with three shapes of a hand-edited `.beadloom/_graph/legacy.yml`, of which the 15 that reach the file traceback, in `application/reindex/indexing.read_declared_docs` and `graph/loader.load_graph`. That is #220, open, pinned by a test that fails the day somebody closes it. And `init` still writes two nodes under one `ref_id` on the classic Python `src/<project>/` layout, where `domain-needs-parent` goes inert rather than red, so the verdict above does not see it — #214, open when this account was written and CLOSED on 2026-09-12 after a re-run; its entry is under Closed Issues.

169. ~~[2026-08-22] [MEDIUM] `docs-audit` reads a bead reference as a numeric claim — `BDL-061.29` failed the Gate as a CLI count~~ **CLOSED (verified 2026-09-10)**

    **Verified fixed 2026-09-10** by running `DocScanner` on the entry's own shape: `Bead BDL-061.29 changed the CLI, as did v2.2.0 on Python 3.10 (PR #33, cli.py:645, 33/40).` yields ONE mention — `version=v2.2.0` — and no `cli_command_count`, while `The CLI exposes 43 commands.` still yields `cli_command_count=43`. Identifiers are identifiers and genuine claims still land.


    **Severity:** medium (a false Gate failure, and the fix is to write around the checker)
    **Command:** `beadloom docs-audit`, `beadloom ci`
    **Context:** a SPEC sentence mentioning bead `BDL-061.29` alongside the words "the CLI" was extracted as a `cli_command_count` claim; the Gate failed with "doc says 29 but project state is 39". The number was never a claim about anything — it is the tail of an identifier.
    **Expected:** do not extract a number that is part of a larger token (`BDL-061.29`, `v2.2.0`, `Python 3.10`). Tokenize before matching rather than scanning for digits near a keyword. Same family as #161: the audit is confident about text it has misparsed.
    **Workaround:** reword the sentence — which is exactly the outcome to avoid, since it trains authors to write for the checker.
    > Fixed in BDL-061 S2 (`beadloom-mr2l.44`). The extractor now tokenizes on whitespace and
    > accepts a number only when the token's whole core is a number, so `BDL-061.33`, `v2.2.0`,
    > `Python 3.10`, `PR #33`, `cli.py:645` and `33/40` are identifiers again. No prose was
    > reworded, no tolerance and no ignore entry were added — three now-dead ignore entries were
    > RETIRED instead. Measured: 4 spurious extractions removed repo-wide, 0 genuine ones lost.

164. ~~[2026-08-20] [LOW] The beads git-hook prints a remediation command that does not exist (`bd import -i`)~~ **CLOSED (verified 2026-09-10)**

    **Verified withdrawn 2026-09-10:** `bd import --help` lists `-i, --input string   Read JSONL from a specific file`. The command exists; the entry was wrong.


    **Severity:** low (small blast radius, but the shape is the one this log keeps recording — advice that reads authoritative and does not work)
    **Command:** any merge that changes `.beads/issues.jsonl`
    **Context:** the hook printed `Warning: Failed to import bd changes after merge / Run 'bd import -i .beads/issues.jsonl' manually to see the error`. Running it prints help: bd 1.0.4 takes the file positionally (defaulting to `.beads/issues.jsonl`) and has no `-i`. Observed on the 2.2.0 release merge, where the state was in fact consistent — the tracked jsonl held 15 open + 1 deferred and `bd list` agreed — so the warning was also a false alarm, which makes the wrong command doubly misleading.
    **Expected:** correct the message to the real invocation, and warn only when the import genuinely failed. Verify the flag set against the pinned bd version rather than assuming it. Same family as #140.
    > Tracked as a bead (P3).


    > **WITHDRAWN 2026-09-05. The command exists; the entry was wrong.** Measured twice — by
    > `beadloom-0mdo.51` while re-measuring every S5 premise, and independently by the coordinator:
    > `bd import --help` lists `-i, --input string   Read JSONL from a specific file` and documents
    > `bd import -i backup.jsonl` in its own examples as *"Legacy alias for a specific file"*. It
    > imported 137 issues at rc 0. `.git/hooks/post-merge:51` and `:53` use exactly that form, so the
    > hook's remediation line is correct and always was.
    > **Third premise of this project's own log to fall in two days**, after #194 and #237 — all three
    > filed against a working external tool, all three by readers who did not run the thing they were
    > describing. The pattern is not carelessness about `bd`; it is a log entry written from a failure's
    > *appearance* and never re-derived. Whatever S6 does about routing should notice that an entry can
    > sit for months being wrong in a direction nobody rechecks.
    > `beadloom-l2f2` is closed as not-reproducing rather than fixed.


### Verified fixed during the 2026-08-31 tracker cleanup

Each entry below was checked against current behaviour before being closed, not
assumed from the epic that was supposed to have fixed it. Two entries from the same
sweep were checked and found STILL LIVE — #147 (`lint` mutates the index) and #160
(AsyncAPI extraction has zero callers outside its own module) — and remain open.

175. ~~[2026-08-22] [CRITICAL] 🔴 A clean-database `beadloom ci` is structurally blind to doc staleness — the rebuild adopts the current tree as its own baseline~~ **CLOSED (verified 2026-08-31)**

    **Verified fixed:** a rebuilt index no longer declares everything fresh — 363 pairs come back `unverified` without a git work tree (measured 2026-08-31).

    **Severity:** critical (the freshness gate reports PASS for work it cannot have checked, and the blindness is *caused by* the practice this project recommends for a different defect)
    **Command:** `beadloom reindex` on a fresh DB, then `beadloom sync-check` / `beadloom ci`
    **Context:** found by the S2 review bead, reproduced by the coordinator. One modified source file (`graph/linter.py`), its paired doc untouched, measured by exit code:

    ```
    incremental reindex → sync-check   exit 2   (stale — correct)
    rm beadloom.db; reindex → sync-check exit 0   (blind)
                            → beadloom ci exit 0
    ```

    **Issue:** a fresh database holds no prior baseline, so the rebuild records the current hashes *as* the baseline. Nothing is stale relative to a baseline created a second ago. `sync-check` then reports every pair fresh and the gate exits 0.
    **Why it is worse than an ordinary false green:** the blindness is produced by following this project's own advice. Standing rule CLEAN-DB LINT told every agent to lint on a clean database, because incremental reindex did not refresh import edges (#142). That workaround silently made the *freshness* leg vacuous. **A workaround for one lying check created another** — and the coordinator ran the gate that way all through BDL-061 S1 and S2, reporting the results as authoritative verification each time.
    **Pre-existing at `main`** (`7c5fa7d`), not introduced by S2 — verified by the reviewer against `main`'s own code.
    **Expected:**
    - A rebuild must not silently establish a baseline. Either it preserves the prior baseline where one exists, or `sync-check` must report "no baseline — not checked" rather than "fresh". The distinction is the same one #174 and #146 turn on: *unverifiable* is not *clean*.
    - `beadloom ci` should know whether the index it just built has a usable baseline, and say so in the sync-check line rather than printing a count that means nothing.
    - Once fixed, delete the practice too: with #142 retired in BDL-061 S2, "lint on a clean DB" is no longer needed, and leaving the habit in place keeps the hazard alive.
    **Related:** #174 (the gate passes when a declared doc is deleted), #146, #172, #173. Same theme, and this entry is the one that explains why nobody noticed the others sooner.
    > **FIXED in BDL-061 (`beadloom-mr2l.47`, one fix with #174).** The load-bearing decision was WHERE the baseline lives: `.beadloom/beadloom.db` is a derived cache — git-ignored, per-machine, dropped by every rebuild and absent on every fresh CI checkout — so a baseline kept only there is destroyed by the act that most needs it. It now lives in **git**, which is committed by construction and cannot be lost. Each pair records its baseline's provenance (`baseline_source`: `index_build` / `carried` / `attested`, carried verbatim across a reindex and never promoted); a pair whose baseline was fabricated at index-build time and would otherwise read `ok` is corroborated against `HEAD`, and where git cannot answer it reads `unverified` — reported by name, never counted as fresh, `beadloom ci` prints the step **WARN**. MEASURED on the repro: edit `graph/linter.py`, leave its doc, `rm beadloom.db`, reindex → `stale` at exit 2 (was: 0 stale at exit 0). The practice is retired with the defect: nothing in `CONTEXT.md`, the guides or any role template now asks for a clean database before checking freshness.

174. ~~[2026-08-22] [CRITICAL] 🔴 The documentation gate is defeated by deleting documentation — `beadloom ci` exits 0 with every step PASS~~ **CLOSED (verified 2026-08-31)**

    **Verified fixed:** deleting a declared SPEC now yields `[missing]` and `sync-check` rc 2; restoring it returns rc 0 (measured 2026-08-31).

    **Severity:** critical (the product's central promise — "no code reaches `main` without current docs" — is satisfiable by removing the docs)
    **Command:** `beadloom ci`, `beadloom sync-check`, `beadloom doctor`
    **Context:** found by the S2 verification bead and reproduced by the coordinator through the real CLI before filing. Delete one SPEC that the graph declares, run the gate on a clean DB:

    ```
    rm docs/domains/graph/features/rule-engine/SPEC.md
    beadloom ci
      lint         PASS: 12 rules, 0 violations
      sync-check   PASS: 269 pair(s) fresh     ← was 275
      docs-audit   PASS: 13 mention(s) fresh
      doctor       PASS: 21 check(s) clean     ← was 20
      exit 0
    ```

    **Issue:** six declared pairs vanished and the gate called the result fresh. The `doctor` check count *rose* while a file was being deleted. Nothing anywhere reported that the declared surface had shrunk.
    **Why it outranks every other false-green in this log:** the others make a check unreliable about what it examined. This one lets the thing being examined disappear. The cheapest way to pass the gate is now to delete the document rather than update it — and an agent under time pressure, a careless rebase, or a merge that drops a file all produce green.
    **It is the exact shape of the `component`-node defect (#146), one level up.** That one said "clean" means "no pairs exist" rather than "docs are fresh", for a node kind. The same equation survives for whole DOCUMENTS. A pair whose doc is gone is not fresh — it is unverifiable, and those two must not print the same word. `sync-check` calling a pair `ok` when the file is gone is the same defect from the other side.
    **Expected — the third item is the one that makes it durable:**
    - A declared doc that does not exist is a failure, not an absence; *missing* and *stale* are different facts and should read differently.
    - The declared-pair **count** is part of the contract. A run whose count fell since the last run must say so — the silent 275 → 269 was the available signal and it was discarded.
    - **Nothing may pass by having less to check.** Audit every gate step against that sentence, not only `sync-check`: `doctor` reported 21 clean while a file vanished, and its `20 check(s) clean` separately counts 9 warnings and 1 "not verified". A count that grows when the tree shrinks is not a count of anything.
    **Related:** #146 (same equation, node kind), #172 (a rule that cannot match reads clean), #173 (the audit affirms one fact thirteen times). Together these four are one theme: *a green result that describes the checker's ignorance rather than the code's health.*
    > **FIXED in BDL-061 (`beadloom-mr2l.46`, one fix with #175 — both are "unverifiable is not clean", and they diverge only in the verdict each earns).** Three parts. (1) A pair whose doc or code file is gone is `missing`, not `ok`. (2) The DECLARED surface is checked against the tree: every doc a node names in its `docs:` list is cached in the new `declared_docs` table at reindex, so a declaration outlives the file it names and `declared_doc_missing` fails the gate by NAME after a reindex has removed the pairs — `missing` and `stale` read differently, because restoring a file and updating a doc are different actions. (3) The count is part of the contract: `sync-check --record-surface` writes the committed `.beadloom/sync-surface.json`, and a later run whose declared surface FELL says so with both numbers (warning, not a verdict — the cause that matters fails on its own). `doctor`'s count was audited too: `run_checks` returns one entry per FINDING, so `len(checks)` counted problems and rose 20 → 21 while a file was being deleted; the summary now counts the CHECKS that ran, by severity, and prints *clean* only when every check is OK.

172. ~~[2026-08-22] [HIGH] 🔴 `from:` and `to:` are matched against two different vocabularies, so a `src/`-prefixed `to:` silently disables the rule — and the reference taught the broken form~~ **CLOSED (verified 2026-08-31)**

    **Verified fixed:** the shipped `forbid_import` rule matches and no rule reports itself inert (`rule_liveness` count 0, measured 2026-08-31).

    **Severity:** high (the architecture gate printed a green count computed over rules incapable of firing; a required CI check, both git hooks, and the review role all read that count)
    **Command:** `beadloom lint --strict`, `beadloom ci`
    **Context:** found during BDL-061 S2 while fixing #142/#146/#147, and reproduced end-to-end through the real CLI. Two of this project's own twelve rules — `tui-no-direct-infra`, `onboarding-no-direct-infra` — could not match anything, while `lint --strict` reported `12 rules, 0 violations`.
    **Issue:** `from:` is matched against the **repo-relative source file path as indexed** (`src/beadloom/tui/app.py`, source root included). `to:` is matched against the **dotted import path with dots replaced by slashes** (`beadloom.infrastructure.db` → `beadloom/infrastructure/db`) — no source root, no extension, because an import names a module rather than a file. A `to:` written `src/beadloom/infrastructure/**` therefore matches nothing, ever. Two engineers wrote the `src/`-prefixed form into `rules.yml` and neither noticed, because **the rules reference itself documented that form**. The defect is in the documentation as much as in the four lines of YAML.
    **A second, independent defect in the same area:** a `to:` glob covering a package did not cover a *bare import of the package*. `from pkg.infrastructure import db` is indexed with `import_path == "pkg.infrastructure"` — the target is the package, not the module — so the most common Python reach-in form was invisible. The probe injected to reproduce this issue (`from beadloom.infrastructure import db` in the TUI) fired under **no** glob form until this was fixed, which is why the first reproduction attempt wrongly concluded all four rules were dead.
    **Measured:** repairing rule 1 alone surfaces 1 violation (`tui/data_providers.py:284`); repairing rules 1 and 2 surfaces 7 (1 tui + 6 onboarding). The two `ai_agents` rules already carried the correct dotted `to:` and their zero was truthful — 11 of 221 indexed targets match them.
    **Expected, and the third part is the one that matters:**
    - State the two vocabularies in the rules reference, in one sentence, with an example of each. (Done in this fix.)
    - Make a `to:` covering a package cover a bare import of it, while leaving sibling names (`pkg/infrastructure_docs`) unmatched.
    - **Report a rule that cannot match.** A glob matching zero candidate imports across the whole graph is a `rule_liveness` warning, as is an exemption that suppresses nothing. This is the S1 guard lesson — *a check that can never fail is not a check* — applied to the linter, and it is what makes the fix permanent rather than a one-time correction.
    **Related:** #142/#146/#147 make `lint` unreliable; this made a third of it inert. Same family, higher severity.
    > Fixed in BDL-061 S2 (`beadloom-mr2l.43`).

151. ~~[2026-08-18] [HIGH] 🔴 The published release lags `main`: role templates codified in BDL-059 are unreleased, so every fresh install reports `config-check` drift against projects scaffolded from `main`~~ **CLOSED (verified 2026-08-31)**

    **Verified fixed:** `main` and PyPI both at 3.0.2, verified on the downloaded wheel 2026-08-30.

    **Severity:** high (a downstream CI gate cannot pass, and the remedy the tool steers you toward is destructive)
    **Command:** `beadloom config-check` / `config-check --fix`
    **Context:** Dogfood on a downstream project wiring the Beadloom gate into GitHub Actions. With the segfault of #150 fixed, `beadloom ci` finally executed and reported `config-check FAIL: 3 drifted artifact(s)` for `.claude/agents/dev.md`, `.claude/agents/review.md`, `.claude/commands/coordinator.md`.
    **Issue:** the drifted content is the **cohesion-driven design** section in the dev/review roles and the **autonomy/permission posture** section in the coordinator — all three codified into Beadloom's OWN shipped templates by BDL-059 (`68e53ff`, `faa83bc`, present in `main`). The published PyPI **2.1.0 does not contain them**, and the version was not bumped afterwards. So the project's files match the *newer* composition while a fresh install checks them against the *older* one.
    **Diagnostic trap worth noting** — this cost the downstream investigation a wrong first diagnosis, recorded here because the shape is general: `config-check` returned **exit 1 in a sandbox clone and exit 0 in the working repo**, with the three files byte-identical (`cmp`) and both reporting version `2.1.0`. The difference was invisible from the outside: the working repo's `beadloom` was installed **from the source checkout**, the sandbox's **from PyPI**. Two installs that self-report the same version disagreed about what the correct output is. A version string that does not distinguish "released 2.1.0" from "`main` after BDL-059, still called 2.1.0" makes environment skew undiagnosable — the same silhouette as #150, where the discriminating variable was install *date* rather than install *source*.
    **🔴 The remedy is destructive here:** `config-check --fix` would rewrite the files back to the **older** templates — measured at **42 deletions, 0 insertions** in a sandbox clone — silently deleting a standing engineering paradigm the project relies on. The remedy string (`run `beadloom setup-agentic-flow` to recompose`) reads like a safe re-sync, so the operator is steered straight at it.
    **Expected:** cut a release containing BDL-059 (and bump the version so source-installs and released installs are distinguishable); make `config-check` name the template-set version it compared against, so a drift report can be read as "your files are newer than my templates" rather than "your files are wrong"; and have `--fix` show the diff before deleting hand-authored content.
    **Workaround adopted downstream:** run the gate as `beadloom ci` **minus** `config-check` (`reindex`/`lint --strict`/`sync-check`/`docs audit`/`doctor` as blocking steps), with `config-check` kept as a separate informational step whose comment names both the cause and an explicit **exit condition** — it rejoins the blocking gate as soon as a release containing BDL-059 exists.

146. ~~[2026-08-03] [HIGH] `component` nodes are absent from `sync-check` pairs entirely — their docs are NEVER checked for staleness, and the green result reads as "docs fresh" when it means "nothing was looked at"~~ **CLOSED (verified 2026-08-31)**

    **Verified fixed:** 43 of 367 sync-check pairs are component documents (measured 2026-08-31).

    **Severity:** high (false-green on a freshness gate; same class as #142 — the gate reports success for a check it never performed)
    **Command:** `beadloom sync-check` / `beadloom ci`
    **Context:** Dogfood on a downstream DDD project. A slice landed a new capability inside a `kind: component` node whose `services.yml` entry declares `docs:` and whose SPEC carries `<!-- beadloom:track= -->` markers. The dev wave reported "sync-check by node `<component>` — clean" and the coordinator accepted it. A later tech-writer wave discovered the node is not in the sync set **at all**: `sync-check --json` returns pairs for every `kind: feature` node plus the top `service`, and for **none** of the four `kind: component` nodes in the graph. "Clean" meant "zero pairs exist", not "docs match code".
    **Issue:** Pair construction appears to be keyed on node kind (feature/service) rather than on "node declares `docs:`". A component's docs can therefore rot indefinitely with a permanently green gate — and, worse, the operator/agent is actively misled, because the same command prints an OK line for feature nodes right next to the silent gap. There is no "N nodes declare docs but contribute no pairs" warning anywhere in `sync-check`, `doctor`, or `ci`.
    **Expected:** Build sync pairs for ANY node that declares `docs:` (kind-independent), or — if components are deliberately out of scope — say so explicitly in the output (`skipped: 4 component nodes`) and flag it in `doctor`. A freshness gate must never return green for files it did not examine.
    **Workaround:** Verify component docs by reading the code; do not trust `sync-check` for them. Detect the gap with `sync-check --json` and compare the set of `ref_id`s against the nodes that declare `docs:` in `services.yml`.
    > **Fixed in BDL-061 S2 (`beadloom-mr2l.5`), verified in `.6` and `.7`.** Pairing was never keyed on node kind — it read annotations only, which is why the kinds whose sources carry no `# beadloom:` comment looked exempt. `build_sync_state` now falls back to the files a node's `source:` OWNS when annotations yield none, `check_sync` no longer short-circuits on an empty `sync_state`, and `find_unchecked_doc_nodes` NAMES every node that still contributes no pair, with a reason (`no_indexed_code`, `files_owned_by_nested_nodes`, `no_source`) — advisory, never changing the exit code. Measured on this repository: 272 → 275 pairs, all 22 `component` nodes covered, 4 nodes named as not-checked where the gate previously printed nothing.
    > **Residue:** one of those reasons names the wrong cause. `graph-reads` is reported `no_indexed_code` for a file that IS indexed; what is absent is ANNOTATED symbols, because the module's annotations sit inside its docstring, which `extract_symbols` does not read. Bead `beadloom-mr2l.50`.

135. ~~[2026-06-18] [HIGH] `beadloom init` crashes with `UnicodeDecodeError` on a repo containing binary assets / a stray virtualenv~~ **CLOSED (verified 2026-08-31)**

    **Verified fixed:** 14 `UnicodeDecodeError` handlers in `onboarding/`; the ambient-decode work of BDL-061 covers this path.

    **Severity:** high (hard crash — "broken out of the box" on any repo with binary assets or a stray venv)
    **Command:** `beadloom init -y`
    **Context:** Dogfood on an adopter repo that contains a large binary-asset directory (image/model files — PNG, `.safetensors`, ~2 GB) with a stray virtualenv left inside it (`<assets>/tools/.venv*`).
    **Issue:** Auto-detect added the binary-asset directory to `scan_paths` (alongside `src`) because it found a few `.py` files under it (including inside the stray venv). The reindex code-indexer then called `file_path.read_text(encoding="utf-8")` on a non-UTF-8/binary file and raised `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xa4 in position 64` → full traceback, and `init` aborted half-done (`.beadloom/` was created, but the reindex step crashed). Call chain: `application/reindex/full.py:149` → `application/reindex/indexing.py:122` `_index_code_files` → `context_oracle/code_indexer.py:373` `extract_symbols` (`read_text(encoding="utf-8")` with no guard).
    **Expected:** (a) the indexer must **skip non-UTF-8/binary files gracefully** (try/except → warn + skip; never abort the whole `init` over one file); (b) auto-detect should exclude virtualenvs (`.venv*`, `site-packages`) and binary-asset directories from `scan_paths`; (c) support `exclude_paths` (overlaps the existing `exclude_paths` improvement request). A single binary file must never abort `init`.
    **Workaround:** manually narrow `.beadloom/config.yml` `scan_paths` to source-only, delete the stray venv(s), then `beadloom reindex`.

91. ~~[2026-05-28] [CRITICAL] Beadloom violates its own architecture rules; `lint --strict` is configured to pass anyway~~ **CLOSED (verified 2026-08-31)**

    **Verified fixed:** `lint --strict` exits 1 on a real violation — exercised repeatedly during BDL-062, most recently by `doc_area_coherence` finding four nodes.

    **Severity:** critical
    **Command:** `beadloom lint --strict` (exits 0) vs. actual graph state
    **Context:** Self-audit during the comprehensive architecture/code review (2026-05-28). The product's core value proposition is enforcing architecture boundaries and catching dependency cycles.
    **Issue:** `beadloom lint --strict` exits **0** on Beadloom itself despite **12 real violations** (verified live). Two compounding problems:
    - (1) **The coupling is real.** `infrastructure` is a god-package: `infrastructure/reindex.py` (~1296 LOC) orchestrates every domain and imports them at module level (`infrastructure/reindex.py:14-16` → `context_oracle`, `doc_sync`, `graph`). Meanwhile `graph/linter.py:98` and `graph/import_resolver.py:820,882` import back into `infrastructure.reindex`, creating cycles. The cycle is openly acknowledged in a code comment (`graph/linter.py:95-96`: *"Lazy import to avoid circular dependency…"*) and worked around with function-local lazy imports instead of being fixed. Per the layer rule, `infrastructure` sits BELOW domains yet imports all of them.
    - (2) **The alarm is silenced.** In `.beadloom/_graph/rules.yml`, `no-dependency-cycles` (line 39) and `architecture-layers` (line 45) are set `severity: warn`. `--strict` only fails on `error`-severity, so a graph full of cycles passes green.
    **Expected:** A tool that sells architecture enforcement must pass its own enforcement. (a) Break the `infrastructure` god-package — extract reindex orchestration into a `services`-layer module, or invert the dependency so `infrastructure` stops importing domains; (b) restore `no-dependency-cycles`/`architecture-layers` to `severity: error`. Until then this is a credibility hole reproducible by any skeptic in two commands.
    **Workaround:** None — structural issue, not a usage issue.

92. ~~[2026-05-28] [HIGH] `doctor` reports false "Version drift" on Beadloom itself (reads stale `importlib.metadata`, not `__version__`)~~ **CLOSED (verified 2026-08-31)**

    **Verified fixed:** `doctor` reports version drift 0 times on this repository (measured 2026-08-31).

    **Severity:** high
    **Command:** `beadloom doctor`
    **Context:** Self-audit (2026-05-28). Distinct from #73 (which is about doctor reading the user-authored `.claude/CLAUDE.md` on an *external* project). This is about doctor's notion of the "actual" version being wrong even on Beadloom's own repo.
    **Issue:** `doctor` reports *"Version drift: CLAUDE.md claims 1.9.0, actual is 1.7.0"* while `src/beadloom/__init__.py:3` is `__version__ = "1.9.0"` and `status` shows 1.9.0. Root cause: `_get_actual_version()` (`infrastructure/doctor.py:274-281`) returns `importlib.metadata.version("beadloom")` first — stale editable-install metadata — and only falls back to source `__version__` on `PackageNotFoundError`. A diagnostic that confidently emits a wrong diagnosis erodes trust in all of doctor's output.
    **Expected:** Treat the in-tree `__version__` as the source of truth for "actual version" (or compare directly against it). Installed-package metadata must not override the source version.
    **Workaround:** Reinstall the package to refresh metadata; ignore the warning.



### Residue closed by BDL-061 / BDL-062 (moved 2026-08-31)

Entries that were already struck through in Open Issues while still sitting in that
section. Moved verbatim, nothing rewritten — a third of the "open" list was not open.

211. ~~[2026-08-27] [HIGH] The 1.x description was fixed in two copies of four, and `beadloom --help` still shows the old one~~ **CLOSED (BDL-062 `.15`, released in 3.0.2)**

    **Severity:** high (`beadloom --help` is the sentence every CLI user reads first, and 3.0.1 was released specifically to replace this sentence)
    **Command:** `beadloom --help`
    **Context:** found by `beadloom-viaj.8` verifying the PUBLISHED 3.0.1 wheel in a fresh virtual environment — the check that was the reason for the release.

    **Measured on the published artifact**, not the local build:

    ```
    importlib.metadata.metadata('beadloom')['Summary']
      -> The architecture graph of your codebase, and the gate that holds ...   CORRECT
    beadloom --help, line 3
      -> Beadloom - Context Oracle + Doc Sync Engine.                           THE 1.x SENTENCE
    ```

    **Four copies of the product's one-line description exist. `.4` found two.**

    | Copy | State after 3.0.1 | Who reads it |
    |---|---|---|
    | `pyproject.toml` `description` | corrected | the PyPI project page |
    | `beadloom/__init__.py` docstring | corrected | `help(beadloom)` |
    | `services/commands/_root.py:44` | **still 1.x** | `beadloom --help` |
    | `onboarding/templates/docs/core/beadloom-readme.md.txt:9` | **still 1.x** | every project scaffolded by `beadloom init` |

    **The check that exists could not have caught it, and its own docstring predicted why.**
    `tests/test_package_description.py` asserts that the manifest and the package docstring
    AGREE, and states plainly that agreement is checkable while currency is not — "both copies
    were in perfect agreement while both were three majors out of date". The residual it did not
    name is the one that bit: **agreement over a subset of the copies.** Two were corrected
    together, the test compared exactly those two, and it went green over a product whose most
    visible surface still said the retired sentence.

    Worse for an adopter than for us: the fourth copy is a **template**, so every project
    `beadloom init` scaffolds from 3.0.1 onward is seeded with the 1.x sentence in its own
    documentation.

    **Expected:** the description has one home and the others are derived from it, or the check
    enumerates every copy rather than the two it was written against. `_root.py`'s Click group
    docstring cannot import the manifest cheaply, but it can read `beadloom.__doc__`, which is
    already one of the checked copies.

    **CLOSED in 3.0.2** (`beadloom-viaj.15`), and the closing measurement is on the PUBLISHED
    artifact rather than the local build, because that distinction is what this issue is about.
    Fresh virtual environment, `beadloom==3.0.2` installed from PyPI:

    ```
    beadloom --version           -> beadloom, version 3.0.2
    beadloom --help, line 3      -> Beadloom - the architecture graph of your codebase, ...  CORRECT
    importlib.metadata Summary   -> The architecture graph of your codebase, ...             CORRECT
    grep 'Context Oracle + Doc Sync Engine' over the installed package (269 files) -> 0 hits
    ```

    **The count in this entry was wrong, and that is the finding rather than a correction.** It said
    FOUR copies. Sweeping 372 files found **five**: the fifth is this repository's own
    `.beadloom/README.md`, which `init` had scaffolded from the same template. An issue about a
    check that read a smaller population than the fact had was itself written from a population
    somebody had listed by hand.

    **Three copies were removed rather than corrected**, which is why this is not a typo fix.
    `_root.py` derives `help=` from the package docstring; the scaffold template takes
    `{{beadloom_description}}` and `{{mcp_tool_list}}`, filled by `beadloom_readme_values()` from
    the package docstring and `MCP_TOOL_CATALOG`; and `.beadloom/README.md` is generator output.
    Two literal copies remain — the manifest and the package docstring — which the pre-existing
    agreement test already holds together.

    **Reading the scaffold end to end**, which nobody had done this cycle, found three more items of
    the same class: it named **8 of the 18** MCP tools as though that were the list (and states no
    number, so `mcp_tool_count` could never have bound to it), `Directory Contents` omitted
    `AGENTS.md`, and `Essential Commands` omitted `prime` and `ci`. Verified on the published wheel
    by scaffolding a project with it: all 18 tools, `AGENTS.md` present, both commands present.

    **What is still NOT checked, measured rather than asserted.** Setting the manifest and the
    package docstring to `A cloud-hosted spreadsheet for tracking invoices` and regenerating the
    scaffold leaves all 7 checks green. Currency has no test and this issue did not give it one. The
    check now guards a banned phrase, agreement across every copy the sweep finds, and the SIZE of
    the population — and that last is what closes the class, because a sixth copy stating the
    correct sentence turns the suite red until somebody records it.

    **What an adopter still has to do.** `.beadloom/README.md` is written once and never
    overwritten, so a project scaffolded on 3.0.0 or 3.0.1 keeps the 1.x sentence and the 8-tool
    list until that file is deleted and regenerated. Named in the 3.0.2 CHANGELOG under Upgrading.

195. ~~[2026-08-26] [HIGH] One node whose source lies outside the common source root collapses `doc-area-coherence` for the whole graph~~ **CLOSED (BDL-062 `.9`)**

    **Severity:** high (a rule the project declared blocking could stand down over its entire population while the Gate stayed green)
    **Command:** `beadloom lint --strict`
    **Context:** opened by BDL-062 `.4` while deciding whether the `vitepress-site` node should carry a document; **rewritten after the coordinator failed to reproduce it and both measurements were compared.**

    **The trigger.** `doc_area._placements` derived the source root as the longest directory prefix EVERY node/doc pair's source shares. That is a unanimity rule, and unanimity hands each individual source a veto. `vitepress-site`'s source is `site/`, which shares no prefix with `src/beadloom/...`, so attaching any document to it dropped the root from `src/beadloom` to nothing in one step — for all 85 other pairs. `min_support` guarded the dominant-mapping half; nothing guarded the prefix.

    **Two faces, and which one you see depends only on where the minority node's document sits.** Measured on the same tree, same commit, by two people who then disagreed:

    ```
    doc at site/vitepress-site/DOC.md   -> the doc path carries the outlier's own
                                           segment, an area depth is still found, a
                                           bogus convention is derived:
                                           84 compared, 7 nodes reported WRONG at error
                                           (bd-seam, beadloom, cli, cli-commands,
                                            guard-probes, mcp-server, tui)

    doc at guides/vitepress-site.md     -> no doc path carries any segment of the
                                           collapsed vocabulary, no area depth exists:
                                           0 compared, 86 unnamed,
                                           rule reports it CHECKED NOTHING
    ```

    **The second face is the worse one and it is why this was HIGH.** That report went out through `liveness_finding`, which hardcoded `severity="warn"` whatever the rule declared. This repository escalates `doc-area-coherence` to `error`; the escalation evaporated at exactly the moment the rule stopped working, and `lint --strict` exited 0 over a check that had run on nothing. Filtering `lint --format json` by `rule_type == doc_area_coherence` cannot see it either, because the stand-down carries `rule_type: rule_liveness` — filter by `rule_name` instead.

    **STRUCK — the evidence line in the original filing was false.** It read *"4 true findings become 6 false ones"*. There were no 4. The `services.yml` backup taken immediately before the probe shows the four misfiled nodes were **already corrected**, so the measured baseline was **0 doc-area findings**, and the 6 were manufactured from a clean graph. The original compared against `.2`'s pre-correction baseline rather than the one actually measured — a green count that was not a checked count, inside the issue filed about green counts that are not checked counts. Recorded rather than quietly replaced, because the wrong number was acted on.

    **Not exotic:** any project with a `site/`, `scripts/`, `tooling/` or a second package root meets this on first contact.

    > **CLOSED — the root tolerates a minority, and a total stand-down is no longer silent.**
    >
    > `_source_root` replaces `_common_prefix`. It descends one segment while there is **exactly one supported way down**, where supported means `min_support` sources agree on the next segment — the dial the dominant-mapping half already declares, not a second threshold. A genuine fork ends the descent (that is where the areas begin); no supported segment at all ends it too; and a source too short to have that depth is `rootless` rather than a veto. Measured on this repository, both faces now give the identical answer: **derivable, 8 dominant areas, 0 contradicting, `outside_root` 1**, against a baseline of the same 8 areas and `outside_root` 0. A pair outside the root is excluded from comparison and **counted** — `Convention.population()` ends `"; N sit outside the source root"`, and `examined` adds up to the pairs the graph offered.
    >
    > `liveness_finding` gained a keyword-only `severity`, defaulting to `warn` so every existing caller is byte-identical. A **total** stand-down passes the rule's declared severity; a **partial** inertness stays advisory. The distinction is the point: a dead glob beside nine live ones is a configuration smell, while a rule that checked none of its population is indistinguishable from a rule that never ran. This costs an adopter nothing — the rule ships `warn`, so a small graph still reports `warn` and no first `beadloom ci` goes red.
    >
    > `tests/test_source_root_minority.py::TestATotalStandDownCarriesTheDeclaredSeverity::test_the_gate_cannot_pass_while_the_rule_checked_nothing` runs the real linter and fails if a blocking rule stands down without `has_errors` being set. Both document paths are kept as permanent fixtures in `TestBothFacesOfTheCollapse`: one cause, two observables, and nothing but the doc path varies between them.
    >
    > **Residual, deliberately not fixed here and worth its own decision (#197):** `summary_facts` and `scenario_coverage` report their own total stand-down through the same seam and still hardcode `warn`. Only `doc_area_coherence` was measured, and escalating five rule types on one bead's evidence would be shipping four untested changes.

189. ~~[2026-08-23] [MEDIUM] `beadloom sync-update <doc> --check` WRITES — a check flag that re-baselines the thing it was asked to report on~~ **CLOSED (BDL-061 S3b, `.58`)**

    **Severity:** medium (it silences the warning it was asked to describe, and it is the defect class this epic exists to remove)
    **Command:** `beadloom sync-update <doc-path> --check`
    **Measured** on this repository while inspecting surface drift before deciding whether to re-attest. `beadloom sync-update docs/services/cli.md --check` printed `Re-baselined reference doc docs/services/cli.md.` and the following `sync-check --json` reported **6** surface-drift references where the previous run reported **7**. The flag asked for a report and got a write.
    **Cause:** `services/commands/docsync.py` — in the non-`--yes` path the reference-doc branch (`mark_reference_synced`) is reached at line ~983, *before* the `if check_only:` guard at line ~994. `--check` is therefore honoured only when the argument resolves to symbol pairs; when it resolves to a reference doc's path, the branch that handles it never sees the flag.
    **Why it matters beyond the one file:** a reviewer or an agent inspecting drift with `--check` — the flag whose whole contract is "tell me, do not change anything" — destroys the evidence it was inspecting, and the next `sync-check` reads clean for a reason nobody recorded. That is BDL-UX #147 (`lint` mutating the index) in a different command, and #163 (re-attesting can silence the check without evidence) reached by accident rather than by choice.
    **Expected:** move the `check_only` guard above the reference-doc branch, and have `--check` on a reference doc print its `watches` set and its drift status instead of re-baselining it.
    **Related:** #147 (a check that writes what it checks), #163 (re-attestation without evidence), BDL-057 (the reference surface).

    > **CLOSED — the guard runs first, and the answer is read-only.** `check_only` is now honoured above the reference-doc branch, and `doc_sync.engine.describe_reference_doc()` answers it: one `SELECT`, one recomputed aggregate hash, no `UPDATE`, no `commit`. `beadloom sync-update <doc> --check` prints `  [surface drift] <doc> watches cli, graph` and the `reference_state` row is byte-identical afterwards (asserted on `(doc_path, aggregate_hash, status)` before and after, not on the absence of the word "Re-baselined"). The non-`--check` path still re-baselines — asserted too, so the guard cannot silently disable the command it guards.
    > Checked while there, since the entry raised the class rather than the line: `check_sync()` contains zero `UPDATE`/`INSERT`/`commit` in its own body, so `--check` on a SYMBOL pair was already clean. Stated as a measured result rather than left as an absence.

188. ~~[2026-08-23] [HIGH] The orphan report and the migration guidance are computed on every scaffold and printed by nothing — NO CALLER, NO CAPABILITY~~ **CLOSED (BDL-061 S3b, `.58`)**

    **Severity:** high (two shipped criteria are met by the library and not by the command anybody runs)
    **Command:** `beadloom setup-agentic-flow`
    **Measured** on a temp project carrying a pre-BDL-048 layout (`.claude/commands/{dev,test,review,tech-writer,epic-init}.md`) and a hand-edited `.claude/commands/coordinator.md`. `orphaned_flow_files()` returns five entries, each naming the file, where the role now lives, and the exact `rm -f` command. `ScaffoldResult.migration_notes` returns the note naming `.beadloom/flow/commands/coordinator.md` as the place the edit belongs. The command's own output loop covers only `commands_written`, `commands_skipped` and `claude_md`, so **neither list reaches stdout**. `grep -rn 'orphans\|migration_notes\|orphaned_flow_files' src/` finds no reader anywhere outside `agentic_flow_setup.py` itself.
    **What the user sees instead:** `Skipped .claude/commands/coordinator.md (hand-edited; use --force)` — which advises the destructive flag and never mentions the project layer, the one place the edit could safely go.
    **Why it matters:** BDL-UX #137 is recorded as closed by the orphan report, and BDL-061 S3's criterion "a hand-edited vendored file is reported with migration guidance" is recorded as met. Both claims are true of `scaffold()` and false of `beadloom setup-agentic-flow`. This is CONTEXT's own standing rule NO CALLER, NO CAPABILITY: a function nothing calls reads as "the feature exists".
    **Expected:** print the orphan list (with its `rm -f` commands) and the migration notes after the write summary, the way `hooks.guards_registered` and `ignore.added` are printed.
    **Related:** #137 (the orphan report), #151 (the destructive `--fix` this guidance replaced), #186.

    > **CLOSED — `_echo_scaffold_findings()` is the caller.** `migration_notes` prints under *"Left alone (N) — your edits are the only copy of an intent"* with the `.beadloom/flow/<kind>/<name>.md` path, and `orphans` under *"Left by an older flow layout (N) — reported, never deleted"* with each `rm -f`. **`(hand-edited; use --force)` is gone** — the line advised the destructive flag and named nowhere safe, which was the actual harm; the migration note replaces it. Both assertions bite: removing the call takes both tests from passed to FAILED (measured).
    > `ScaffoldResult.flow_config_written` was added in the same pass and printed the same way, so the file every composed artifact is built from is named on the run that creates it (#187).

> **#187 of 2026-08-23 was renumbered to #262 on 2026-09-09** (`beadloom-0mdo.66`, BDL-068 S6).
> This log carried two entries numbered 187 for fifteen days: this one, closed by BDL-061 `.58`,
> and the open External `bd list --json` entry of 2026-08-25. A reference to "#187" therefore
> named both and resolved to neither.
>
> **The number stays with the OPEN entry, and the rule is that a live reference must resolve.**
> "#187" is quoted in the standing rules composed into every role core, in
> `tests/test_bd_call_sites.py`'s own failure message, in `tests/test_bd_answers.py`,
> `tests/test_s5_the_instruments_agree.py`, ROADMAP.md and BDL-068's RFC and PRD — and every one
> of those means `bd list --json`. Every reference that means THIS entry — CHANGELOG.md,
> BDL-061's CONTEXT, ACTIVE and PLAN, and three test-file comments — lands on this line instead.
> That is what renumbering the closed half buys, and it is what the 2026-08-26 decision not to
> renumber had no way to provide: it weighed "renumbering breaks every reference already
> written" against nothing, because a forwarding line was not on the table.
>
> The number was allocated with `beadloom issue-number allocate`, so it is the first entry in
> this log whose number came from the ledger rather than from reading the end of this file.

262. ~~[2026-08-23] [MEDIUM] A virgin `setup-agentic-flow` leaves `config-check` red — four errors on a repository nobody has touched~~ **CLOSED (BDL-061 S3b, `.58`)** — **renumbered from #187 on 2026-09-09**

    **Severity:** medium (it is a first-contact experience, and it is the exact "green project goes red" shape the slice is built to avoid)
    **Command:** `beadloom setup-agentic-flow` then `beadloom config-check`
    **Measured** on a fresh TypeScript project (`package.json`, one `.ts` file, `beadloom init --yes --mode bootstrap`, then `setup-agentic-flow` with no flags). `config-check` exits **1** with four errors, one per role adapter: *"scaffolded agentic-flow file drifted from the shipped template … this repo has no .beadloom/flow.yml, so the role files are the plain vendored scaffold"*. Writing a three-key `.beadloom/flow.yml` and re-running gives `Agent-config in sync — no blocking drift`, rc **0**.
    **Cause:** `setup-agentic-flow` resolves the config through `resolve_flow_config` (auto-detecting `stack: typescript`) and composes the role adapters from it, but never **writes** a `flow.yml`. `config-check` without one takes the no-flow.yml branch and expects the plain vendored role files, which the composed ones are not.
    **Why it is not cosmetic:** the command's own closing advice is *"1) `beadloom config-check` keeps the scaffolded flow + CLAUDE.md auto-regions honest"*. Following it immediately produces four errors on an untouched repository, with a remediation that tells the reader to add a `flow.yml` — which is the right answer, arrived at through a failure.
    **Expected:** either persist the resolved selection as `.beadloom/flow.yml` on scaffold (it is the file the whole feature is configured by, and the command already knows every value), or have `config-check` compare against the same resolution the scaffold used. The first is the smaller change and makes the configuration visible.
    **Related:** #184 (the same command family answering an expected state with a failure shape), #186.

    > **CLOSED by the first of the two options — the selection is written down.** `flow_config.persist_flow_config()` writes the resolved config to `.beadloom/flow.yml` on a first scaffold and **never** over an existing one (that file is the adopter's policy — `language` and `overlays.suppress` have no flag and live only there). Measured end to end on a fresh TypeScript project: `init` → `setup-agentic-flow` → `config-check` **rc 0**, where it was rc 1 with four errors. The command names the file it wrote.
    > **A second defect fell out of the fix and is worth more than the first.** `scaffold()` re-resolved the config from disk with `resolve_flow_config(project_root)` — **ignoring the CLI flags** — while the command resolved its own for `generate_adapters`. So `beadloom setup-agentic-flow --architecture fsd` composed the four ROLE adapters as `fsd` and the slash commands and `CLAUDE.md` as `ddd`, in one run, silently. The caller's resolved config is now threaded in (`scaffold(config=…)`) and a test asserts the flag reaches both.

186. ~~[2026-08-23] [HIGH] 🔴 `config-check --fix` deletes a hand edit in a role adapter — one line after the check printed "It will NOT be rewritten"~~ **CLOSED (BDL-061 S3, `.59`)**

    **Severity:** high (it destroys unrecoverable user text, and it does so by following the command's own printed advice)
    **Command:** `beadloom config-check` then `beadloom config-check --fix`
    **Measured** by sha256 in a clean temp repository (`init` → `flow.yml` → `setup-agentic-flow`, then a four-line append to `.claude/agents/dev.md`):

        scaffolded  999889b630259ffc5a46380f333c27f10603d6e640d30f63cf11cd8a41e5e748
        edited      27a6ffbc81d249ac928001db2f6f3fd577f2792388b12c52eb3af585f521e7af
        after --fix 999889b630259ffc5a46380f333c27f10603d6e640d30f63cf11cd8a41e5e748

    **The contradiction is inside one command's output.** `config-check` reports: *"hand-edited: the body differs from the composition AND from what Beadloom last wrote. It will NOT be rewritten → move the additions to .beadloom/flow/roles/dev.md"*, and then closes with the generic *"Run `beadloom setup-rules --refresh` (or `config-check --fix`) to fix."* Doing what the last line says undoes what the line above promised.
    **Cause:** `config_sync.refresh_composed_adapters` calls `generate_adapters` unconditionally. Its sibling `refresh_agentic_flow_files` was deliberately made non-forcing for the slash commands and `CLAUDE.md` (BDL-UX #151); the role-adapter path did not get the same treatment, and BDL-061 `.10`/`.11` measured the fixed path rather than this one.
    **Why it is the sharpest of the three:** every other finding in this family is a message that is missing or wrong. This one is data loss, in the exact scenario BDL-UX #139 and #152 exist to end — a team putting its standing engineering practice in a role file.
    **Expected:** `refresh_composed_adapters` must skip an adapter whose flow-manifest state is `hand_edited` (leaving the finding standing), and the generic remediation line must not name `--fix` when the findings include a hand edit.
    **Related:** #151 (the destructive `--fix` this was supposed to have ended), #139, #152, #188.

    > **CLOSED by option (a) — `--fix` honours the sentence.** `refresh_composed_adapters` classifies each adapter first and hands the unowned ones to `generate_adapters(preserve=…)`, which neither writes **nor records** them (recording a digest we did not write would make the next run believe the edit was ours). Re-measured on a clean temp repository: scaffolded `77dfc84f…` → edited `26a0da67…` → **after `--fix` `26a0da67…`**, exit 1, the file named under *Declined to rewrite*. Option (b) — qualifying the sentence — was rejected: it is cheaper and honest, and it leaves a documented data-loss path in a command whose name promises repair.
    > Three things beyond the one file. (1) **`unverified` is declined too**, not just `hand_edited`: it is a `warn`, so overwriting one would have destroyed content and then printed "no blocking drift" at exit 0 with no red anywhere. The rule is one phrase — *`--fix` rewrites only what Beadloom can prove it wrote.* (2) **The run says what it did**: `apply_config_fixes` digests the artifact surface before and after the writers and names every file created or rewritten, with the count on the summary line — measured against the disk rather than trusting the writers, several of which over-report. (3) **The closing advice stops offering `--fix`** for a finding it will decline (`ConfigDrift.fixable`).
    > One pre-existing misclassification had to go first, measured not argued: on a repo scaffolded **before** adopting a `flow.yml`, all four `.claude/agents/*` read `hand_edited` (`_scaffold_vendored` writes those bytes and never records a digest). Declining them would have made `--fix` refuse for ever to recompose files Beadloom itself wrote. The vendored body is now an `alternate`, so it reads `stale` and recomposes — **unowned is not the same as somebody's only copy**.

183. ~~[2026-08-23] [HIGH] 🔴 Every adopter's `CLAUDE.md` states **Beadloom's** version as the project's own — and it reads as correct on the one repo where it is~~ **CLOSED (BDL-061 S3b, `.58`)**

    **Severity:** high (a false fact written into the file an agent treats as authoritative, in a section describing the adopter's project)
    **Command:** `beadloom setup-agentic-flow`, `beadloom init`
    **Context:** found by review `.11` and reproduced by the coordinator. `onboarding/scanner/claude_md.py:125` calls `application.doctor.get_actual_version()`, which returns **`beadloom.__version__`** — Beadloom's own version, correctly and deliberately so, since it exists to diagnose Beadloom's version drift (#92). That value is then rendered into the composed `CLAUDE.md` as `- **Current version:** …` inside the section describing *the adopter's project*. A JavaScript project at `0.4.1` gets `Current version: 2.2.0`.
    **Why it survived:** on this repository the fact is *true by coincidence* — we are Beadloom, so our project version and Beadloom's version are the same string. Every check, every review and every dogfood run has read a correct line. The defect is only visible from a project that is not Beadloom, and we have never rendered one.
    **This is the class BDL-UX #177 named, still open after #177's mechanism was fixed.** #177 was about our project-local *text* reaching adopters through a test that rewrote the shipped template; that leg is closed and now structurally prevented. This is our project-local *facts* reaching adopters through composition, and nothing prevents it. Closing #177 on the strength of the first leg was premature — the coordinator did that, and this entry is the correction.
    **Expected:**
    - Read the adopter's version from the adopter's project (`pyproject.toml`, `package.json`, `Cargo.toml`, a VCS tag), and render nothing rather than something false when it cannot be determined — *unknown is not zero*, the rule this epic has applied to every other reading.
    - Audit the whole composed output the same way, not just this line: **which other rendered facts are computed about Beadloom rather than about the project?** One was found by reading; nobody has swept the rest.
    - A test that renders `CLAUDE.md` for a **non-Beadloom** fixture project would have caught this and would catch the next one. There is no such fixture today, which is why a correct-looking line survived four slices of scrutiny.
    **Related:** #177 (same class, different mechanism), #92 (why `get_actual_version` is right about Beadloom), #139/#152.

    > **CLOSED — and the one-line fix was the least of it.** The deliverable is `tests/adopter_project.py`: five projects that are **not** Beadloom (TypeScript `0.4.1`, Rust `1.2.3`, Python `3.7.0`, Poetry `0.9.2`, and one declaring no version at all), rendered in `tests/test_adopter_projects.py`. Without a fixture the tool cannot be accidentally right about, the next instance survives exactly as this one did. Mutation-checked: restoring `get_actual_version()` and the hardcoded `DDD packages` takes 15 of 16 tests from passed to FAILED.
    > **THE SWEEP, stated with what was checked and not only with what was found.** Checked: the composed `CLAUDE.md`, all four composed slash commands, all four composed role adapters, both auto-regions, and every `doctor` check that reads an adopter's `CLAUDE.md`. **The four role adapters are CLEAN** — a checked result, not an absence. Found, beyond the version line:
    > - `- **Architecture:** DDD packages` was a **constant**. An `fsd` project was told it was DDD. It now follows the declared architecture and claims no methodology when none is declared.
    > - The `Stack` bullet matched the target's manifest against **Beadloom's own dependency names** (`sqlite`, `click`, `rich`, `tree-sitter`) and printed `Python 3.10+` — *our* floor — for a project on `>=3.12`. It now names the project's declared stack, its `requires-python` verbatim, and its own first six declared dependencies.
    > - `_get_actual_packages()` fell back to scanning `<adopter>/src/beadloom/` — our layout, looked for inside their tree. Deleted; `detect_source_packages()` scans theirs.
    > - The shipped `CLAUDE.md` template **seeded** the auto-region with our stack, our nine DDD packages and `Current version: 2.2.0` — the bytes an adopter holds until the first refresh. Now a neutral one-line placeholder.
    > - Our identifiers still shipped in the composed text: `BDL-037` and `BDL-UX-Issues #97` in the core, `BDL-036` twice and our issue-log filename three times in the coordinator command. That is #177's third "Expected" item, which its closure claimed and its check never covered.
    > **The biggest catch was not the renderer.** `application/doctor.py::_check_agent_instructions` **audits four claims in the adopter's `CLAUDE.md` against BEADLOOM's state**: version vs `get_actual_version()`, packages vs a scan for `src/beadloom/`, stack vs the literal `{python, sqlite}`, test framework vs the literal `pytest`. All four read OK here by the same coincidence. Fixing only the renderer would have turned **every adopter's `doctor` red on upgrade** (their correct `0.4.1` against our `2.2.0`) — the precise constraint this epic is built on, reached from the other side. Each check now reads the project, and a fact the project does not declare is `INFO … not verified`, never a drift verdict.
    > `get_actual_version()` is **unchanged**: it is right about Beadloom (#92) and the defect was always its caller.
    > **The general half, so the class does not need re-finding:** `beadloom_local_facts_in(text)` is a deny-list of this repository's own identifiers — our epic key, our issue numbers, our issue-log filename, bead ids, `src/beadloom`, our `__version__`, our package names — asserted over every composed artifact, and it names the offender it found rather than failing bare.

182. ~~[2026-08-23] [HIGH] 🔴 `symbols_changed` is computed per node, so one changed file marks every pair of that node stale — and the only way through is bulk re-attestation~~ **CLOSED (BDL-061 S6, `beadloom-mr2l.78`)** — `sync_state` gained `file_symbols_hash`, the symbol surface of a pair's OWN code file, beside the per-node `symbols_hash`. Only the file-level fact can make a pair `stale`; a pair whose sibling moved is `unverified` with the reason `sibling_symbols_changed` and NAMES the file that moved, and `sync-update` is not offered for it. *Stale, unverified and ok are three states*, and the epic's existing vocabulary supplies the second one — no fifth word was invented (#174/#175 `missing`/`unverified`, `.76` `excused`, `.77` `null`). Measured in two clean rooms off `e255a21` differing only in this change: appending one function to `application/architecture_view.py` produced **69 stale pairs, 67 naming a file nobody touched**; the same perturbation now produces **2 stale and 67 `unverified/sibling_symbols_changed`**, each carrying `details: architecture_view.py`. Both exit 2 — the gate still bites, on the pairs somebody can act on. A row with an empty `file_symbols_hash` keeps the node-level answer, and the file fact carries the same provenance as the node fact or is not written, so an existing index sees NO change on the reindex that adds the column and moves to file granularity at its first attestation.

    **This defect was filed three times** — #105 (2026-06-01), #133 (2026-06-15) and #182 (2026-08-23) — over eleven weeks, each time from a fresh measurement and each time without the earlier one being found. Three reports of one root is itself the finding: the log is searched by symptom (`symbols_changed`, `worktree`, `re-baseline`) and the three symptoms share no word.

    **Severity:** high (it manufactures the exact situation #163 warns about, on every doc pass, and the tool's own remediation is the unsafe act)
    **Command:** `beadloom sync-check`, `beadloom sync-update`
    **Context:** measured on BDL-061 S2b's doc pass. The gate reported **28 stale pairs** on `docs/domains/onboarding/README.md`. Exactly **one** of them had a changed file (`services/commands/docs.py`). The other 27 read `symbols_changed` while their files were untouched, because `symbols_hash` is stored per `ref_id` rather than per file: one file's symbols move, the node's hash moves, and every pair the node owns goes stale together.
    **Why it is worse than noise:** the writer is handed 28 pairs, told they are stale, and given `sync-update` as the remedy. Twenty-seven of them cannot be revised, because nothing about their files changed — so the only available action is to re-attest in bulk. That is precisely the "attested but never revised" hazard #163 was filed for, and here the tool *requires* it rather than merely permitting it. The honest pass on this repo was 1 revision and 27 deliberate re-attestations, and there was no better answer available.
    **Compounding:** because the 28 print as 28 near-identical gate lines (#167), the one pair that genuinely needed attention is indistinguishable from the 27 that did not — the signal is diluted by exactly the factor of the defect.
    **Expected:**
    - Compute the staleness fact at the granularity of the thing that changed. A pair is stale when *its* file's symbols moved, not when a sibling's did.
    - If per-node hashing is deliberate (it is cheaper), then the pairs that follow from it must be reported differently — `unaffected` or `sibling_changed`, never the same word as a pair whose own file moved. This is the same distinction the rest of this slice turned on: **unverifiable, unaffected and stale are three states and they must not print one word.**
    - Whatever the fix, `sync-update` should not be the recommended action for a pair nobody can revise.
    **Related:** #163 (re-attesting without evidence — this is the mechanism that forces it), #167 (28 identical lines), #146/#174/#175 (one word for several states).

177. ~~[2026-08-23] [HIGH] 🔴 Editing our own `CLAUDE.md` silently ships the edit to every adopter — the propagation loop~~ **CLOSED (BDL-061 S3, `.9`)** — the direction is reversed: the shipped core is authored package data, `.claude/CLAUDE.md` is COMPOSED from it plus this repo's own `.beadloom/flow/claude/CLAUDE.md`, and a local divergence is reported instead of flowing outward. Three corrections to the entry, all measured. (a) **The propagator was a TEST, not the pre-commit hook** — `tests/test_cli_setup_agentic_flow.py::TestSyncAgenticFlow::test_sync_round_trips_live_source` called `sync_agentic_flow(live)`, which rewrote the shipped template from the live file; in a clean room from HEAD one run moved its sha256 from `f360bc60…` to `6fcae821…` and the test PASSED while doing it. `pytest` runs inside `beadloom ci` and pre-push runs `beadloom ci`, hence "every commit". `sync_agentic_flow` now refreshes the AGENT assets only. (b) **The open question is answered, and worse than asked:** `config-check` was not "correct by design under the composition-result rule" — the `CLAUDE.md` body was verified by NOTHING. Measured on a scaffolded project: appending a paragraph → 0 drifts; deleting all of §7 → 0 drifts; replacing the whole file with `# gone` → 0 drifts, with the Gate printing `PASS: agent-config in sync`. It now compares against the composition result. (c) The third "Expected" item shipped: `test_no_bead_id_or_issue_number_in_the_shipped_templates` scans everything under `templates/` for a bead id. It was demonstrated to bite — a sabotage that re-enabled the snapshot put `beadloom-mr2l.42` back into the clean room's template and the test caught it.

    **Severity:** high (project-local context leaves the project without anyone deciding that it should, and the propagation happens inside a commit rather than at a review point)
    **Command:** the `install-hooks` pre-commit coherence step; `beadloom config-check`
    **Context:** the coordinator added a warning to `.claude/CLAUDE.md` §6 saying `setup-branch-protection` is not safe to re-run *in this repository right now*. Committing it left `src/beadloom/onboarding/templates/agentic_flow/CLAUDE.md.txt` modified — the hook had copied the paragraph into the shipped template **verbatim**, including the bead id `beadloom-mr2l.42` and the claim "`main`'s live protection has **seven**".
    **Issue:** both of those are facts about *this* repository. A bead id means nothing to an adopter, and the seven-contexts claim is simply false for them — a freshly scaffolded project gets nine contexts and a workflow that produces all nine, so the warning that is urgent for us is wrong for them. Caught only because `git status` was read after the commit; nothing announced the propagation.
    **The deeper problem is that there is no separation to enforce.** `.claude/CLAUDE.md` is simultaneously this project's instructions and the artifact we distribute, so every project-specific sentence is a shipping decision made by accident. This is exactly what BDL-061 S3 (`compose(core, architecture, stack, project)` with a project overlay) exists to fix, and this entry is the concrete case for it: the failure is not hypothetical drift, it is our own bead identifiers reaching adopters' onboarding text.
    **Expected:**
    - Until the overlay lands, the propagation must be **announced, not silent** — a hook that rewrites a distributed artifact should say so and require confirmation, the same standard we hold `sync-update` to (#163).
    - The direction should be explicit. Today a local edit flows *outward* by default; the safe default is that the shipped template is the source and a local divergence is reported, with promotion to the template a deliberate act.
    - Add a check that no project-local identifier — bead ids, our issue numbers, our repo's measured facts — appears in anything under `templates/`. Cheap, and it would have caught this at the commit.
    **Related:** #139/#152 (a project has no supported place for its own additions — the same gap from the adopter's side), #163 (re-attesting without evidence).
    **CORRECTION, one commit later: this is a LOOP, not an instance, and "fixed for this instance" was wrong.** The template was rewritten to an adopter-true paragraph and committed. The very next commit's pre-commit hook **re-propagated the project-local text over it**, restoring the bead id and the seven-contexts claim in the working tree. The hook enforces *template == our `CLAUDE.md`* in one direction, so the shipped artifact cannot diverge from this project's own instructions by construction — any correction survives exactly until the next commit. It reached `main` intact only because the re-propagation landed in the working tree and was never staged; a single `git add -A` would have shipped it. The severity is therefore not "a paragraph leaked once" but "the distributed artifact is permanently pinned to one project's local text, and the mechanism silently undoes attempts to separate them".
    **Open question, noticed while fixing this and deliberately not chased here:** after the two files were made to differ on purpose, `beadloom ci` still reported `config-check PASS: agent-config in sync`. That is plausibly correct by design — CONTEXT's decision is that `config-check` verifies the *composition result*, not file bytes — but it has not been verified, and "in sync" printed over two files that demonstrably differ is the exact shape this slice spent itself on. Whoever takes S3's composition work should establish which it is before relying on that green.
    **SECOND CORRECTION — the mechanism was misattributed, by the coordinator, twice.** It is not the pre-commit hook. `beadloom-mr2l.9` traced it to a **test**: `TestSyncAgenticFlow::test_sync_round_trips_live_source` rewrote the shipped template from this project's live `.claude/CLAUDE.md` (sha256 `f360bc60…` → `6fcae821…` in one clean-room run) and **passed while doing it**. `pytest` runs inside `beadloom ci`, and `beadloom ci` is what the pre-push hook runs — which is why it looked like a commit-time hook. The phenomenon was real and reproduced twice; the cause named in this entry was wrong both times.
    **That makes it a worse defect than filed, in a different way.** A test that mutates a tracked source file as a side effect and reports success is not a propagation policy anyone chose — it is an invisible write from the one part of the system whose entire job is to observe without changing. It also means the shipped artifact was, in effect, regenerated from one project's local text every time anyone ran the suite. Fixed in S3 (`beadloom-mr2l.9`); verified by the coordinator: running that test now leaves the template byte-identical (`046c1839…` before and after, `git status` clean).
    **The lesson worth keeping is about the diagnosis, not the code:** the coordinator observed the effect at commit time and named the nearest plausible cause twice without isolating it. REPORTS ARE NOT EVIDENCE applies to the coordinator's own reports.
    **THIRD FINDING, and it closes the entry: the role leg was still live after the `CLAUDE.md` leg was fixed.** `.10` found three tests writing to four tracked files (`TestSyncAgenticFlow` → `templates/agentic_flow/agents/*.md.txt`) and proved in a clean room that an edited live role file ships after a *failing* run as well as a passing one. It was invisible to `git status` for a reason worth stating plainly: **the write is undetectable whenever it happens to be byte-identical — and it ships whatever it is not.** So "is the tree dirty afterwards?" was never a sound test for this defect, which is why two rounds of looking at `git status` missed it.
    **Now structural rather than fixed case-by-case** — the shape this epic keeps having to reach for. `tests/tracked_write_guard.py` plus a `conftest` call-phase hook fails any test that writes a git-tracked file. Verified by the coordinator: a probe test that writes and restores `README.md` fails with the guard's own explanation, and `README.md` is left clean. A fourth instance of this defect can no longer be written without the suite rejecting it.
    **The MECHANISM is closed; the CLASS is not.** See #183: our project-local *facts* still reach adopters through composition — every adopter's `CLAUDE.md` renders Beadloom's version as the project's own. Marking this entry resolved on the strength of the test-write fix was premature.

152. ~~[2026-08-18] [MEDIUM] A project cannot extend a composed role adapter — overlays resolve only INSIDE the installed package~~ **CLOSED (BDL-061 S3, `.9`)** — proposal (a), with the drift-guard kept. A project layer at `.beadloom/flow/{roles,commands,claude}/<name>.md` composes AFTER the shipped overlays, and `config-check` verifies the **composition result**, so the addition is part of the expected output rather than drift. The minimum bar is also met and then some: `--fix` no longer deletes non-empty hand-authored content at all — a hand-edited file is reported with the project-layer path it belongs in and left exactly as it is.

    **Severity:** medium (structural; it is the reason a downstream project's gate ends up depending on an unreleased upstream change — see #151)
    **Command:** `beadloom setup-agentic-flow` / `config-check`
    **Context:** Dogfood on a downstream project that treats its role adapters as the project's agent contract and refines them with project-specific engineering standards.
    **Issue:** `role_composer.compose_role()` reads fragments from `roles_templates_root()` = `Path(__file__).parent / "templates" / "roles"` — `CORE` + one `architecture` overlay + `stack` overlays, all **inside the installed package**. `flow.yml` selects *which shipped overlays* compose; it cannot point at project-local ones. So a project that wants a standing paradigm in its `dev`/`review` roles has no supported place to put it: any local edit is reported as drift by `config-check`, and `--fix` removes it (no diff shown, no confirmation).
    **Observed consequence:** the downstream project's paradigm was therefore contributed **upstream into Beadloom's own core templates** (the only durable option). That worked — and then made the project's CI gate depend on the change being *published*, which it was not (#151). A project-level overlay would have decoupled the two entirely.
    **Expected / proposal:** (a) a project-local overlay directory (e.g. `.beadloom/roles/<role>.md.txt`) appended after the shipped overlays, so project additions survive recomposition **and** the composed part still gets drift-checked; or (b) marker-delimited hand-authored regions inside the generated file — the pattern already used for the auto-managed CLAUDE.md sections (`<!-- beadloom:auto-start -->`) — with `config-check` diffing only outside them. Minimum bar regardless: `--fix` should print the diff and refuse to delete non-empty hand-authored content without an explicit flag.

139. ~~[2026-07-29] [MEDIUM] Composed role adapters are byte-identical drift-guarded with no methodology/quality overlay slot~~ **CLOSED (BDL-061 S3, `.9`)** — a standing team practice now has a home: `.beadloom/flow/roles/<role>.md` is composed into the adapter and is part of the drift baseline, so `beadloom ci` stays green and the role subagents' own system prompts carry it (no per-launch injection needed). The workaround this entry recorded — keep it in CLAUDE.md prose — is retired; `.beadloom/flow/claude/CLAUDE.md` is the supported equivalent for the entry point itself.

    **Severity:** medium (blocks `beadloom ci` → blocks merge on a PR-gated main; forces a standing team practice OUT of the role adapters)
    **Command:** `beadloom config-check` / `beadloom setup-agentic-flow` / `beadloom ci`
    **Context:** A team adopting the vendored multi-agent flow wanted extra engineering paradigms to be **standing across all development** — BDD acceptance (Gherkin) and mutation testing — by hand-editing the four composed role adapters (`dev`/`test`/`review`/`tech-writer`) so each role's protocol carries the added discipline.
    **Issue:** The role adapters are drift-guarded **byte-identical** against `CORE + <arch> + <stack>` composition, and the overlay set is a fixed enum (architecture `ddd`/`fsd` × stack `python`/…). There is **no project-local "extra"/"append" overlay slot** for role adapters. So ANY hand-edit trips `config-check` → `beadloom ci` goes red. The only offered remedy (`config-check --fix` / `setup-agentic-flow`) **destructively recomposes to canonical**, stripping the added methodology. Net: a standing team practice cannot live in the role adapters at all — it can only sit in `CLAUDE.md` user-prose, so the role subagents' own system prompts never carry it (it reaches them only if the orchestrator injects it per-launch or the agent happens to read a project doc).
    **Expected:** A project-local, drift-**tolerated** extension point for role adapters — e.g. a `flow.yml` `overlays.custom:` / per-role `append:` slot (analogous to `CLAUDE.md`'s preserved user-prose regions), composed INTO the adapter and INCLUDED in the drift baseline — so a team can add standing practices to `dev`/`test`/`review`/`tech-writer` protocols without tripping `config-check`.
    **Workaround:** Keep the methodology in `CLAUDE.md` preserved user-prose (outside auto-regions — not drift-checked) + have the orchestrator inject the extra discipline into each subagent's launch prompt; revert the adapters to canonical (`git checkout <pre-edit> -- .claude/agents/*.md`) to restore a green `config-check`.

132. ~~[2026-06-15] [MEDIUM] `setup-agentic-flow --force` corrupts the vendored `CLAUDE.md` placeholder when run in Beadloom's own repo~~ **CLOSED (BDL-061 S3, `.9`)** — fixed by construction rather than by a guard: nothing writes the `CLAUDE.md` core any more. `sync_agentic_flow` no longer re-vendors it from the live copy, so `--force` cannot substitute a project name over `__BEADLOOM_PROJECT_NAME__`. The "do NOT run `--force` in the Beadloom repo" workaround is retired.

    **Severity:** medium
    **Command:** `beadloom setup-agentic-flow --force`
    **Context:** Observed during BDL-056 while recomposing the role adapters after editing the CORE tech-writer role.
    **Issue:** Running `--force` inside the Beadloom repo re-vendors the flow snapshot FROM the live composition. The live `.claude/CLAUDE.md` §0.1 has Beadloom's concrete project facts substituted in, so the re-vendor wrote `## 0.1 Project: beadloom` into the packaged `src/beadloom/onboarding/templates/agentic_flow/CLAUDE.md.txt`, **replacing the `__BEADLOOM_PROJECT_NAME__` placeholder**. That breaks the project-name substitution for every downstream adopter (the `TestClaudeMdRegionsPerProject` tests fail). It is a self-referential footgun: Beadloom is the source of the vendored template, so `--force` overwrites the template with the substituted instance.
    **Expected:** Re-vendoring should preserve the `__BEADLOOM_PROJECT_NAME__` placeholder (re-tokenize the project name on re-vendor), or `--force` should refuse to re-vendor the CLAUDE.md asset from a substituted live copy. Until fixed, do NOT run `setup-agentic-flow --force` in the Beadloom repo to recompose only role adapters — recompose the adapter files without re-vendoring CLAUDE.md, or revert the CLAUDE.md asset afterward.
    **Workaround:** After `--force`, `git checkout` the vendored `agentic_flow/CLAUDE.md.txt` (and the live `.claude/CLAUDE.md`) to restore the placeholder (done in BDL-056).

133. ~~[2026-06-15] [LOW] Per-worktree `beadloom.db` baseline causes mass false re-baseline when integrating parallel worktree waves~~ **CLOSED (BDL-061 S6, `beadloom-mr2l.78`)** — the same root as #182, judged and fixed together (as `.46`/`.47` did for their pair): the per-worktree baseline is the OCCASION, the per-node hash is the CAUSE. Integrating a wave changes some of a node's files, the node hash moves, and every pair the node owns — including modules the integration never touched — read `symbols_changed`, so the only remedy was the blanket `sync-update --yes --all` this entry recommends as a workaround. With the fact stored per file, only the pairs whose own file the integration changed are stale and the untouched pairs keep the baseline they were integrated with. The per-file baseline is CARRIED across a reindex rather than recomputed, because recomputing it would re-baseline against the tree just indexed, which is how the integration erased the drift it brought in. Pinned by the executable scenario `Integrating a parallel wave does not re-baseline untouched doc pairs` (`tests/acceptance/features/sibling_baseline.feature`, PRD US-6 criterion 4).

    **Severity:** low
    **Command:** `beadloom sync-check` (after integrating worktree-isolated dev beads)
    **Context:** BDL-057 coordinator integration. Two dev beads ran in isolated git worktrees (`isolation: worktree`); each has its OWN `.beadloom/beadloom.db` (a working-tree path). After file-checkout-integrating their code into the main branch, the main repo's `beadloom.db` still held pre-change baselines, so `sync-check` reported ~38 stale pairs (incl. modules the integration didn't touch) until a `sync-update --yes --all` + reindex fixpoint re-baselined.
    **Issue:** The doc-freshness baseline (`sync_state`) lives in the per-worktree DB, so it does not travel with the file-checkout integration. The integrator must re-run the mark-synced→reindex fixpoint to reconcile — extra friction, and a risk of masking genuine drift if done blindly. Relates to #118 (parallel-dev tree friction).
    **Expected:** Either document the "re-baseline after worktree integration" step in the coordinator merge flow, or make the baseline reconcilable from the integrated code state without a blanket `--all` (e.g. recompute only the pairs whose code actually changed in the integration diff).
    **Workaround:** After integrating worktree branches, run `beadloom sync-update --yes --all && beadloom reindex` to a stable `sync-check` 0 (the F4.1 fixpoint loop), then verify no genuine prose drift via the dev beads' API-CHANGE notes.

136. ~~[2026-06-18] [MEDIUM] Scaffolded flow is English-only and not overlay-aware~~ **CLOSED (BDL-061 S3, `.9`)** — all three parts. (a) `language:` is a `flow.yml` field, a peer of `architecture`/`stack`, validated for shape rather than against a closed list; every composition layer prefers a `<name>.<lang>.md.txt` fragment and a missing localisation falls back **with a note** rather than silently. (b) The hardcoded facts left the cores: `templates.md`'s "Python 3.10+" and testing/linting rows now come from `templates/commands/stack/<stack>/`, and "Modular architecture | CLI → Core → Storage" from `templates/commands/architecture/{ddd,fsd}/`. (c) The commands and `CLAUDE.md` are composable exactly like the role agents, so an adopter adapts them without breaking the drift-guard. The "ALL documents MUST be written in English" line is now the `doc-language` auto-region, rendered from `language:`.

    **Severity:** medium
    **Command:** `beadloom setup-agentic-flow` / `/templates` / `/task-init`
    **Context:** Adopting the flow on a non-CLI async-service project with DDD architecture whose documentation is maintained in a non-English language.
    **Issue:** The vendored `templates.md` + `task-init.md` hardcode: (a) **English** doc language ("ALL documents MUST be written in English") — `flow.yml` has `tools`/`architecture`/`stack`/`quality` but **no `language`** field; (b) **"Python 3.10+"** in the CONTEXT/RFC templates regardless of the project's actual Python version; (c) **"Modular architecture | CLI → Core → Storage"** in the CONTEXT template — that is Beadloom's OWN architecture, not derived from the project's `architecture: ddd|fsd` overlay. Because these files are drift-guarded byte-identical to upstream, an adopter cannot edit them without turning `beadloom ci` red, so they must override the defaults in CLAUDE.md prose. Same root cause as #77 (CLAUDE.md not adapted to the target stack), but for the vendored commands/templates after the BDL-052 configurator split.
    **Expected:** (a) add a `language` field to `flow.yml` (a peer of `architecture`/`stack`), threaded into the composed/vendored docs so docs scaffold in the project's language; (b) make the templates' architecture/stack facts overlay-derived (DDD/FSD layer names; the project's Python from `pyproject.toml`) instead of the hardcoded "CLI → Core → Storage" / "3.10+"; or at minimum (c) make the templates composable (CORE + overlays) like the role agents, so they adapt per-project without breaking the drift-guard.
    **Workaround:** override the defaults at project level in CLAUDE.md (a project-level rule beats the vendored default).

137. ~~[2026-06-18] [LOW] Cross-major flow re-init leaves orphaned command files and skips changed vendored commands as "hand-edited"~~ **CLOSED (BDL-061 S3, `.9`)** — the "at least a printed warning" option, plus the reason the surgical migration was needed in the first place. (a) `orphaned_flow_files()` reports every file a prior layout left in `.claude/commands/` — the four role files and `epic-init.md` — each with the exact `rm -f` command and, for a role, where it moved to; they are reported, never deleted. (b) A changed vendored command is no longer an undifferentiated "hand-edited; use --force": the flow manifest separates *stale* (Beadloom wrote it, the composition moved → recomposed in place) from *hand_edited* (reported with the `.beadloom/flow/commands/<name>.md` path, never rewritten), so a cross-major re-init recomposes what it owns without `--force`. (c) `--force` no longer clobbers a customised `CLAUDE.md` body either, because the customisation belongs in the project layer, which composes on top. **Closure amended (BDL-061 `.12`, 2026-08-23): (a) is true of the LIBRARY and not of the command.** `orphaned_flow_files()` computes the list and `beadloom setup-agentic-flow` prints nothing from it — measured, no caller anywhere in `src/`. (b) and (c) hold as written. The unprinted half is re-opened as #188; this entry is left closed for the parts that shipped rather than reverted wholesale, because the mechanism is right and only its output is missing.

    **Severity:** low
    **Command:** `beadloom setup-agentic-flow` (on a repo scaffolded by an older major flow version)
    **Context:** Re-initializing the agentic flow on a repo whose `.claude/` was scaffolded by an older layout (roles were slash commands in `commands/`); the current layout puts roles in `agents/`.
    **Issue:** `setup-agentic-flow` wrote the new `agents/*` and re-vendored `templates.md`, but (a) **left the old role files orphaned** in `.claude/commands/` (`dev.md`/`test.md`/`review.md`/`tech-writer.md` + the deprecated `epic-init.md`) — it does not remove files from a previous layout; and (b) **skipped** `coordinator`/`task-init`/`checkpoint` as "hand-edited; use --force" because their old-version content differed from the new canonical (a safety refusal). The adopter had to manually delete the orphans and delete+regenerate the changed commands — and `--force` also overwrites the base CLAUDE.md, so a surgical migration needs manual glue. Broader than the documented "orphaned adapters" limitation (which is about a dropped *tool*); this is a changed *role layout* across a major version.
    **Expected:** a migration path — e.g. `setup-agentic-flow --migrate` that removes superseded command files from a prior layout and re-vendors changed commands without clobbering the CLAUDE.md body; or at least a printed warning listing the orphaned/skipped files with the exact cleanup commands.
    **Workaround:** manually `rm` the orphaned `commands/*` role files + `epic-init.md`, delete the 3 skipped command files, then re-run `setup-agentic-flow` (so they are written fresh) — avoiding `--force` to preserve a customized CLAUDE.md.

122. ~~[2026-06-04] [HIGH] No data-access layer + `open_db` without context-managers (connection leaks)~~ **CLOSED (BDL-059 S2, #22)** — `infrastructure/repository.py` (typed graph-index reads; centralizes the 16× `SELECT ref_id, kind, summary FROM nodes`) + `infrastructure/db.py::connection()` context-manager; `tui/` now reads through the `application/graph_reads.py` facade (no raw SQLite in presentation). Leaks/ResourceWarnings addressed via the CM + S1 conftest yield/finally fixtures.

    **Severity:** high
    **Source:** REVIEW-2 §2 #1/#2 (verified at HEAD) · ROADMAP Technical-debt
    **Issue:** Raw `conn.execute("SELECT…")` is spread across **36 files** in all domains incl. `tui/data_providers.py` (presentation reads SQLite directly — a layer leak); the exact `SELECT ref_id, kind, summary FROM nodes` is hardcoded **16×**. `open_db` is called with **no `with`/`contextlib.closing` anywhere** → connection leaks on exceptions (SQLite write-lock risk) + ResourceWarnings in tests.
    **Expected:** Introduce `infrastructure/repository.py` (one place for queries); `tui` goes through the application layer only; wrap connections in a context-manager. Fixes both HIGHs at once. _(Note: the review's "53 open_db" figure is off — 27 in src / 232 total; the leak pattern is real.)_

123. ~~[2026-06-04] [HIGH] N+1 + non-indexable LIKE in `doc_sync/engine.py` `check_source_coverage`~~ **CLOSED (BDL-059 S2, #22)** — `check_source_coverage` de-N+1'd: ~5N per-node/child queries + `LIKE '%…%'` replaced by 5 set-based prefetch queries + an indexable `json_each` match; golden parity (frozen oracle + AST guard).

    **Severity:** high
    **Source:** REVIEW-2 §2 #3 (verified, `engine.py:451-525`) · ROADMAP Technical-debt
    **Issue:** Nested per-node and per-child queries plus `LIKE '%…%'` (cannot use an index) → quadratic on a large graph.
    **Expected:** Prefetch with a single JOIN / `IN (...)`; consider a normalized annotations table.

124. ~~[2026-06-04] [MEDIUM] Cycle detection re-explores from every node (no global visited)~~ **CLOSED (BDL-059 S3, #23)** — cycle detection rewritten WHITE/GREY/BLACK with path-as-set O(1) membership (`graph/rules/cycles.py`); golden-parity test reproduces the pre-refactor output byte-identically.

    **Severity:** medium
    **Source:** REVIEW-2 §2 #4 (verified, `rule_engine.py:1141-1209`) · ROADMAP Technical-debt
    **Issue:** `evaluate_cycle_rules` runs DFS from each node with no global `visited`; `neighbor in path` is O(n) list membership; bounded only by `max_depth=10`. Exponential risk on a dense microservice graph. (A per-rule `seen_cycles` dedup exists, but no global visited.)
    **Expected:** Tarjan/Johnson SCC, or DFS with WHITE/GREY/BLACK + a shared visited set; `path` as a set.

125. ~~[2026-06-04] [MEDIUM] God-domain `graph/` should split out `federation` + `rules`~~ **CLOSED (BDL-059 S3, #23)** — `rule_engine.py` (2249)→`graph/rules/` package + `federation.py` (1000)→`graph/federation/` package, by cohesion (public import paths byte-stable). The `domain-size-limit` graph warning (was #119) was resolved by the owner-decided recalibration 200→280 (documented in `rules.yml`) — recalibration, NOT gaming (an in-domain split can't lower a domain's symbol count).

    **Severity:** medium
    **Source:** REVIEW-2 §2 #5 (verified) · extends #119 · ROADMAP Technical-debt
    **Issue:** `graph/` is 6439 lines (rule_engine 1743 + federation 1000 + import_resolver 929) and mixes several concerns; `application/` is 233 symbols. Both trip the `domain-size-limit` warning (graph 202, application 233 vs 200).
    **Expected:** Extract `federation` and `rules` into their own packages (clears the graph-202 warning of #119); reduce `application/`.

126. ~~[2026-06-04] [MEDIUM] God-functions carry business logic in the wrong layer~~ **CLOSED (BDL-059 S4, #24)** — `cli.py:status` data-gathering moved to `application/status.py` (presentation/logic split); `cli.py` (3985)→`services/commands/` package; `scanner.py` (2770)→`onboarding/scanner/` package; `reindex.py` (1352)→`application/reindex/` package — the god-functions decomposed by responsibility.

    **Severity:** medium
    **Source:** REVIEW-2 §2 #6 (verified) · ROADMAP Technical-debt
    **Issue:** `cli.py:status` ~283 lines (business logic in the CLI layer); `scanner.bootstrap_project` ~260; `reindex.incremental_reindex` ~216; `scanner.interactive_init` ~203.
    **Expected:** Extract `cli.py:status` → `application/status.py`; decompose the scanner/reindex god-functions.

127. ~~[2026-06-04] [LOW] `Any` concentration + exception swallowing in onboarding~~ **CLOSED (BDL-047)** — the `doc_generator.py` `except sqlite3.OperationalError: pass` swallows are gone (the handlers now bind `as exc` and surface/raise the error instead of silently passing). **Remaining (out of this epic's scope):** `infrastructure/git_activity.py:251` still has an `except ValueError: pass` on date parsing, and the broader `Any` concentration in onboarding is the larger type-safety item — both now **CLOSED (BDL-059 S5, #25)** — `git_activity.py` broad except narrowed to specific types (subprocess/`OSError`/`TimeoutExpired`); onboarding scanner dicts → `TypedDict` (new `onboarding/scanner/types.py`), a net `Any` reduction, mypy --strict clean.

    **Severity:** low
    **Source:** REVIEW-2 §2 #7/#8 (verified) · ROADMAP Technical-debt
    **Issue:** 172 `Any` total, concentrated in onboarding (`doc_generator.py` 49, `scanner.py` 25, `config_reader.py` 19) — disables type-safety in the most error-prone layer. 7 spots of `except…: pass` (incl. `doc_generator.py:274,311` `except sqlite3.OperationalError: pass`) hide real DB errors.
    **Expected:** TypedDict/dataclass for parsed structures; narrow the exceptions and/or log at debug.

128. ~~[2026-06-04] [MEDIUM] L2 context cache not wired into `build_context`~~ **CLOSED (BDL-059 S5, #25)** — `build_context` now routes through the `SqliteCache` (transparent ETag cache; identical bundle on hit vs miss, proven by golden + HIT-never-recomputes tests).

    **Severity:** medium
    **Source:** REVIEW §4.4 (verified `builder.py`) · ROADMAP Technical-debt
    **Issue:** `build_context` issues `SELECT * FROM code_symbols` per bundle and never calls the existing L2 `bundle_cache` (`cache.py`) → latency risk on 50K-symbol monorepos.
    **Expected:** Wire `build_context` through the L2 cache; avoid the per-bundle full symbol scan.

129. ~~[2026-06-04] [MEDIUM] Test-suite hygiene gaps~~ **CLOSED (BDL-059 S1, #21)** — `pytest-randomly` added (immediately exposed + fixed a latent live-DB order-dependence via a session-scoped `live_repo_reindexed` conftest fixture); conftest yield/finally db fixtures (ResourceWarnings); a grammar-guard test that FAILS-not-skips when tree-sitter grammars are absent (gated `BEADLOOM_REQUIRE_LANGUAGE_GRAMMARS=1` in CI); tests decoupled from production internals (the private-attribute coupling reduced ahead of the S2–S5 refactors).

    **Severity:** medium
    **Source:** REVIEW-2 §3 + REVIEW §4.3 (verified) · ROADMAP Technical-debt
    **Issue:** (a) ResourceWarnings from unclosed SQLite connections — suite goes red under `filterwarnings=error::ResourceWarning`; (b) tree-sitter grammars are silently skipped if absent → TS/Go/Rust can pass CI untested; (c) almost no parametrization (10 across 3211 tests); (d) **372** private-attribute (`._x`) couplings block refactors; (e) TUI smoke tests without asserts; (f) no `pytest-randomly` (order-dependence undetected).
    **Expected:** conftest yield+finally db fixtures; make grammars mandatory in CI (or a guard test); parametrize hotspots (rule_engine, language suites); de-couple from private attrs before large refactors; add asserts to TUI tests; add `pytest-randomly`.

130. ~~[2026-06-04] [HIGH] Docs list rule types as dataclass names, not real YAML keys (internal contradiction)~~ **CLOSED (BDL-057)** — the SPEC-fill rewrote `architecture.md` to a correct YAML-key table (`deny, require, forbid, layers, forbid_cycles, forbid_import, check`), matching the dispatch (`rule_engine.py`); `getting-started.md` no longer lists rule types; `README.md` was already correct. No `forbid_edge`/`cycle_detection`/`import_boundary`/`cardinality` strings remain in `docs/`.

    **Severity:** high
    **Source:** REVIEW-2 §4 #1 (verified) · ROADMAP Technical-debt
    **Issue:** `getting-started.md:127` and `architecture.md` (×4: L83,113-119,153,253) list rule types as `require, deny, forbid_edge, layer, cycle_detection, import_boundary, cardinality` — these are **dataclass names**, not YAML keys. Real keys (dispatch `rule_engine.py:662-724`): `deny, require, forbid, forbid_cycles, forbid_import, layers, check`. `README.md:186` has the CORRECT list — an internal contradiction. A user who copies `forbid_edge:` gets a rule that silently never fires.
    **Expected:** Single source of truth for rule-type keys; fix getting-started.md + architecture.md to match the dispatch (and README).

131. ~~[2026-06-04] [LOW] Doc accuracy nits: non-existent flag, miscount, placeholders~~ **CLOSED (v2.1.0 release)** — all three fixed: `getting-started.md` drops the non-existent `--non-interactive` flag (now `--yes`/`-y` only); `architecture.md` DDD domain count corrected (six domains + application + two interface layers); `CONTRIBUTING.md` `your-org`→`zoologov` placeholder fixed + a Release Process section added.

    **Severity:** low
    **Source:** REVIEW-2 §4 #2/#3/#4 (verified) · ROADMAP Technical-debt
    **Issue:** `getting-started.md:29` documents a non-existent flag `--non-interactive` (only `-y/--yes` exists); `architecture.md:9` says "six DDD domains" but lists five; `CONTRIBUTING.md` has `your-org` placeholders and no release-process section (PyPI/versioning/tag).
    **Expected:** Drop `--non-interactive`; fix the domain count; replace placeholders with `zoologov/beadloom` + add a release section.

112. ~~[2026-06-02] [INFO/LOW] Incremental reindex displays `Symbols: 0` — per-run delta, not backfilled to the live total~~ **CLOSED (BDL-047)** — the incremental path now backfills `symbols_indexed` to the true live-DB symbol total (`SELECT count(*) FROM code_symbols`), mirroring the #88 nodes/edges fix, so a docs-only reindex no longer prints "Symbols: 0" on an intact index (`application/reindex.py:1330-1334`, comment cites #112).

    **Severity:** info / low (cosmetic display only — zero gate impact)
    **Command:** `beadloom reindex` (incremental path)
    **Context:** Observed during BDL-039 F3 tech-writer doc edits. After #88 was fixed, the incremental reindex now backfills `nodes`/`edges` to the true live-DB totals on the docs/code-only path. The `symbols_indexed` counter, however, still reports only the **per-run delta** (symbols touched this run), so a CLI run that changes only docs can print "Symbols: 0" while the DB actually holds all indexed symbols.
    **Issue:** Inconsistent reporting semantics between counters: `nodes`/`edges` show the live total (per #88), but `symbols_indexed` shows the run delta. A reader can misread "Symbols: 0" as "no symbols indexed."
    **Expected:** Either backfill `symbols_indexed` to the live DB symbol total on the incremental path (consistent with nodes/edges per #88), or label it explicitly as a delta ("Symbols indexed this run: 0").
    **Impact:** None on correctness or any gate — `sync-check` / `lint` / `doctor` / `beadloom ci` all read the DB, not this counter. Purely a cosmetic CLI-display artifact.

105. ~~[2026-06-01] [MEDIUM] Adding a new source file to a domain re-stales the domain doc against ALL its member files~~ **CLOSED (BDL-061 S6, `beadloom-mr2l.78`)** — the earliest filing of the defect #182 re-found eleven weeks later. Its **Expected** was right in 2026-06 and is what shipped: "`symbols_changed` should fire only for the pair(s) whose own code symbols changed". A file that ARRIVES on a node whose baseline is carried gets no file-level fact of its own, because its arrival is part of what moved the node hash — so a genuinely-new module is still reported, and its unrelated siblings are not.

    **Severity:** medium
    **Command:** `beadloom reindex && beadloom sync-check`
    **Context:** BDL-038 BEAD-01 added one new module (`src/beadloom/graph/contracts.py`) to the `graph` domain and edited one sibling (`federation.py`). Before the change `sync-check` was honest 0; after, it reported **8 stale pairs** for `domains/graph/README.md` — including files I never touched (`diff.py`, `snapshot.py`, `linter.py`, `rule_engine.py`, `import_resolver.py`, `cli.py`), all with reason `symbols_changed`. Verified by stashing the change: at HEAD the same pairs are clean.
    **Issue:** The domain doc's symbol-drift baseline appears to be keyed on the domain's **aggregate** symbol set, so adding any symbol anywhere in the domain invalidates the `symbols_hash` for **every** doc↔file pair in that node — not just the pair whose code actually changed. One new file → N false `symbols_changed` pairs.
    **Expected:** `symbols_changed` should fire only for the pair(s) whose own code symbols changed. A genuinely-new module should surface as a single `untracked_files` signal on the doc, not re-stale every unrelated sibling pair. (Compare #89: per-file granularity was the fix there too.)
    **Workaround:** Document the new module in the domain README, then `mark_synced_by_ref(conn, '<domain>', root)` to re-baseline all pairs, then re-run to fixpoint (see #106).

106. ~~[2026-06-01] [LOW] No non-interactive CLI to attest sync baseline (`mark_synced`) — only the interactive `sync-update`~~ **CLOSED (BDL-047 W1)** — `beadloom sync-update [REF] --yes` (and `--all` with `--yes`) now re-baselines freshness non-interactively (recomputes hashes + `symbols_hash`, sets `status='ok'`, no editor/prompt), wrapping `mark_synced_by_ref`. This is the primitive the F4.1 AI-tech-writer fixpoint loop uses; agents no longer reach past the CLI into the engine.

    **Severity:** low
    **Command:** `beadloom sync-update <ref>` (interactive: `click.confirm` + `click.edit`)
    **Context:** After a doc refresh, re-baselining the sync state requires `mark_synced` / `mark_synced_by_ref` (`doc_sync.engine`). The only CLI surface is `sync-update`, which opens an editor and prompts — unusable in an agent/CI flow. BEAD-01 had to call the engine directly via `uv run python -c "...mark_synced_by_ref..."`.
    **Issue:** There is no `beadloom sync-update <ref> --mark-synced` (or `beadloom sync-mark <ref>`) for non-interactive attestation. Agents must reach past the CLI into the engine.
    **Expected:** A non-interactive attest flag/command, e.g. `beadloom sync-update <ref> --mark-synced` or `beadloom sync-mark [--ref R | --all]`, that recomputes hashes + `symbols_hash` and sets `status='ok'` without an editor. Pairs with the F4.1 AI-tech-writer loop (STRATEGY-3) which must attest non-interactively. Re-running `reindex && sync-check` after attest to a stable 0 is mandatory (F4.1 loop invariant — clearing `symbols_changed` surfaces masked `untracked_files`, as it did for `contracts.py` here).



### Import extraction depth — #159 (2026-08-20)

- 159. ~~[HIGH] Imports below a file's top level were never extracted, so a third of the dependency graph was missing~~ **FIXED (2.2.0)** — all nine language extractors walked only `root.children`, so an import inside a function, a class body, an `if TYPE_CHECKING:` guard or a `try:` block was invisible. Those are exactly where an import is placed to defer cost or to break a cycle, so `no-dependency-cycles` and `forbid_import` were blind to the edges they exist to judge (the #142 family, one level deeper). Measured: **460 nested imports, 231 first-party** — about a third of the total; `depends_on` went 51 → 146 edges. Turning the lights on surfaced **six real violations at once**, all one pattern: `application/doctor.py`, `doc_sync/audit.py` and `doc_sync/surface.py` reaching UP into `beadloom.services` to introspect the live CLI/MCP surface. Fixed by inverting that through a new `infrastructure/surface_registry` port (services register their surface; lower layers read it) with **"unknown is not zero"** as the contract, so a missing surface reports "not verified" instead of a plausible count. The first attempt routed the MCP tool count through the port too, and the gate caught it immediately: `docs audit` lost its tool-count fact because the CLI process never imports the server. That consumer now reads the canonical `MCP_TOOL_CATALOG`.

### Prefix attribution — #144 + #157 (2026-08-20)

- 144. ~~[MEDIUM] `max_symbols` counts by source-path PREFIX without subtracting nested nodes — carving a subpackage into its own node does NOT relieve the parent~~ **FIXED (2.2.0)** — attribution is now ownership-based: a file belongs to exactly one node, the most specific one whose `source` covers it. Implemented once in `infrastructure/repository` (`get_owning_ref_id` / `owns_file` / `count_symbols_owned_by_node` / `count_files_owned_by_node` / `get_owned_symbols`) and consumed by `max_symbols`, `max_files`, the architecture view, node pages and `import_resolver`, so no two surfaces can disagree. Measured effect on this repo: `application` 284 → 150, `graph` 257 → 61, the root service 1154 → 0. Threshold recalibrated 290 → 180 because the METRIC changed meaning (see `docs/architecture.md`). The subtree-size signal the old metric also carried is tracked separately as #158 rather than folded into the new threshold.
- 157. ~~[HIGH] A package annotated in `__init__.py` gets a FILE source, so 5 nodes report 0 symbols and `max_symbols` can never fire on them~~ **FIXED (2.2.0)** — same root, same fix: a source naming a package's `__init__.py` covers its PACKAGE, since the façade only re-exports. The 228 previously-invisible symbols (cli-commands 71, federation 57, agent-prime 43, reindex 31, debt-report 26) are attributed again, and this repo's five façade sources were repointed at their package directories for clarity. A `doctor` check added mid-fix to *warn* about the condition was removed once ownership made it structurally impossible — a check that can never fire is worse than none.

### Dependency currency pass (2026-08-19)

- 150. ~~[HIGH] 🔴 `tree-sitter` has no upper bound → a fresh install pairs a newer core with the shipped grammars and SEGFAULTS with zero output~~ **FIXED** — pinned `tree-sitter>=0.25,<0.26` in `pyproject.toml` with the reasoning in-line, and guarded in `tests/test_grammar_guard.py`: `test_tree_sitter_core_requirement_is_bounded_above` fails if the pin ever loses its ceiling, `test_installed_tree_sitter_satisfies_the_declared_bound` fails if the environment running the suite sits outside the declared range. **Reproduction note (matters for the fix's shape):** the small case no longer crashes — under core 0.26.0 all ten grammars load through the production loader, `extract_symbols` parses TS/Swift/Obj-C/Kotlin/C++ fine, and a fresh `beadloom[languages]==2.1.0` install completes `init` + `reindex --full` on a 5-file project. The segfault appeared only under the full suite, inside `_index_code_files` during a repo-wide reindex. So the honest rule is **a grammar that loads proves nothing; only a full reindex does** — which is why the pin, not a load-time check, is the fix. Not done, carried forward: the from-scratch-resolver CI job (`uv venv` + install with no lockfile/cache + reindex a fixture) that #150 asked for — the existing suite runs in an environment that already holds a compatible pair.

  <details><summary>Original report (2026-08-18)</summary>

  150. [2026-08-18] [HIGH] 🔴 `tree-sitter` has no upper bound → a fresh install pairs core 0.26 with 0.25 grammars and every command SEGFAULTS with zero output

      **Severity:** high (a fresh install of the tool is dead on arrival; the failure is a native crash with no message, so it reads as an environment problem rather than a dependency one)
      **Command:** `beadloom reindex` (any command touching the parser)
      **Context:** Dogfood on a downstream project wiring `beadloom ci` into GitHub Actions. The step died with `Segmentation fault (core dumped) beadloom reindex`, exit 139, ~1s in, no output at all. It had been dismissed in the workflow comment as "native sqlite-vec/dolt segfaults on the runner — an environment problem, not a logical one" and silenced with `continue-on-error`, which is exactly the wrong conclusion and cost the project a day and a half of a gate that verified nothing.
      **Issue:** `pyproject.toml` pins `tree-sitter>=0.23` with **no upper bound**, while the grammar wheels (`tree-sitter-python` 0.25.0, and the nine other `tree-sitter-*` grammars) are built against the 0.25 language ABI. A fresh resolve now picks core **0.26.0**, and loading a grammar built for the older ABI crashes natively.
      **Measured** (two isolated venvs, Python 3.12, one factor changed):

      | `tree-sitter` | `tree-sitter-python` | result |
      |---|---|---|
      | 0.26.0 | 0.25.0 | **exit 138** (SIGBUS, macOS) / **139** (SIGSEGV, Linux) — zero output |
      | 0.25.2 | 0.25.0 | **exit 0** — `Symbols: 1620`, `Imports: 1477` |

      Note this is NOT platform-specific: it reproduces on macOS as SIGBUS. The "works on my machine, crashes on CI" impression came purely from **install date** — an environment installed before 0.26.0 was published still holds a matching pair, so every existing user keeps working and only new installs break. That makes the regression invisible to anyone who does not reinstall, including maintainers.
      **Expected:** cap the core to the ABI the shipped grammars target (`tree-sitter>=0.23,<0.26`) and add a CI job that installs the tool **from scratch** with a fresh resolver (no lockfile, no cache) and runs `reindex` on a fixture — the existing suite cannot catch this because it runs in an environment that already has a compatible pair pinned. Optionally, catch the load failure and emit a diagnostic naming the two versions instead of letting the process die silently.
      **Workaround adopted downstream:** `uv tool install beadloom --with "tree-sitter<0.26"`.

  </details>

### BDL-040 — F4: Living Knowledge Base + Visual Landscape (2026-06-02)

> F4 dogfooded (BEAD-05) by generating Beadloom's own VitePress site (`beadloom docs site --out site --federated <fed.json>`) — all three showcases: the honest-by-construction metrics dashboard, the 6-domain/4-service/14-feature architecture pages + diagrams, the 🌟 cross-repo landscape map (from a committed *anonymized* `federated.json` fixture — `catalog-service`/`storefront-web`/`commerce-platform`, NOT any private repo), and the published `docs/` with per-doc `doc_sync` validation badges. Dashboard numbers matched `beadloom ci` exactly (lint 0 / doctor 13 checks 0-err / sync-check fresh / federated repo_count 2, contract BREAKING 1).

- 113. ~~[MEDIUM] `docs site` publishes hidden/OS-junk files (e.g. `docs/.DS_Store`) into `site/docs/`~~ **FIXED (BEAD-05)** — `publish_docs`/`build_published_docs` (`application/site_published.py`) globbed `docs/**` and copied every non-`.md` file verbatim, sweeping up `docs/.DS_Store` (and any dotfile). That is non-deterministic per machine (breaks the byte-stable-regeneration guarantee) and pollutes the published site (57→56 files after the fix). Fix: skip any path whose parts start with `.`. RED→GREEN regression test `tests/test_site_published_docs.py::test_os_junk_files_not_published`.
- 115. ~~[INFO] F4 dogfood SUCCESS — `beadloom docs site` regenerates Beadloom's own 3-showcase site, deterministic + honest~~ **VERIFIED (BEAD-05)** — a single `beadloom docs site` run emits 57 files: `dashboard.md` + `dashboard.data.json`, `architecture.md`, one page per domain/service/feature with embedded Mermaid, `landscape.md` (anonymized `catalog-service`/`storefront-web` as clickable health-classed nodes), and the published `docs/` tree (with a generated `docs/index.md` landing page) carrying marker-delimited validation badges. Honest by construction: the dashboard JSON's lint/doctor/sync-check/federated numbers equal the live `beadloom ci` output (the same code path). Regeneration is byte-identical (determinism test). **Build now green:** `npm run docs:build` passed exit 0 after the dead-link fix (#116) — no `ignoreDeadLinks` suppression (honest source-of-truth).
- 116. ~~[MEDIUM] `docs site` node-page doc links + `/docs/` nav target are dead in the built VitePress site~~ **FIXED (BEAD-05 follow-up)** — the F4 dogfood `npm run docs:build` failed with 24 dead links. Root cause: node pages (`application/site_pages.py::_docs_section`) linked hand-written docs at `/<path>` (e.g. `/architecture.md`, `/domains/.../SPEC.md`), but Showcase C publishes the real `docs/` tree under `site/docs/<path>` — so the doc lives at `/docs/<path>`, not `/<path>`. The `docs` table stores paths relative to the source `docs/` dir, so a bare `/<path>` root was always wrong. Fix: `_published_doc_link` roots every node-page doc link at `/docs/` (normalising any stray `docs/` prefix to avoid `/docs/docs/…`). Separately, the `/docs/` Documentation nav target had no landing page (the source `docs/` has no root index), so `publish_docs` now emits a generated `site/docs/index.md` (sorted links to every published doc). No `ignoreDeadLinks` — the source of truth resolves honestly. RED→GREEN node-free guards: `tests/test_site_generator.py::test_generated_internal_links_resolve` (synthetic tree) + `::test_committed_site_tree_has_no_dead_links` (the real committed `site/` tree), both mirroring VitePress clean-URL / `.md`-optional / relative+absolute resolution so the regression is caught WITHOUT node.

### BDL-039 — F3: Tool-Agnostic Enforcement Everywhere (2026-06-02)

> F3 dogfooded (BEAD-06) with committed, anonymized, byte-stable fixtures under `tests/fixtures/f3_gate/` (synthetic role names — `catalog-service`/`storefront-web`/`commerce-platform`; NOT derived from any private repo; the real landscape stays in gitignored scratch). Three reproducible tests (`tests/test_f3_gate_dogfood.py`) prove the F3 success criterion: a CI gate blocks each break-class regardless of who wrote the code, with a non-zero exit AND agent-actionable output. This formalizes the live signal already seen in BEAD-04, where `beadloom ci`'s config-check caught a real stale auto-managed section in Beadloom's own AGENTS.md.

- 109. ~~[INFO] F3 dogfood SUCCESS — the gate BLOCKS a boundary violation, agent-actionable~~ **VERIFIED (BEAD-06)** — a fixture project whose `checkout` module imports `catalog` directly, breaching a committed `forbid_import` rule, runs through `run_ci_gate` (reindex → lint --strict). The gate's `lint` step → **FAIL**, `result.ok is False`, and the finding carries `rule: checkout-no-import-catalog` + a `remediation` hint ("remove the import …, or route it through an allowed intermediary"). `beadloom ci --format github` exits 1 and emits an inline `::error` annotation naming the rule — a violation an agent/CI can act on unaided (principle 4).
- 110. ~~[INFO] F3 dogfood SUCCESS — the gate BLOCKS a cross-service BREAKING, names the missing field~~ **VERIFIED (BEAD-06)** — two committed satellite `export` artifacts form a one-landscape break: producer `catalog-service` exposes GraphQL `{account, plan}`; consumer `storefront-web` references `{plan, subscriptionTier}`. `gate_failures(fed, {"breaking"})` → exactly one BREAKING contract failure whose `.missing == ("subscriptionTier",)`; the remediation hint names `subscriptionTier`. `beadloom ci --hub producer.json --hub consumer.json` exits 1, naming the `federate` step. Cross-language by NAME, no shared symbol.
- 111. ~~[INFO] F3 dogfood SUCCESS — the gate BLOCKS a drifted agent-config (AgentConfigAsCode)~~ **VERIFIED (BEAD-06)** — a project whose `.claude/CLAUDE.md` auto-managed section (between `beadloom:auto-start`/`auto-end`) is stale vs the graph. `check_config_drift` reports exactly one drift naming `.claude/CLAUDE.md` (which-file = agent-actionable); `run_ci_gate`'s `config-check` step → **FAIL**, `result.ok is False`; `beadloom ci --format json` exits 1 with the `config-check` step `status: FAIL`. Same class as the live BEAD-04 AGENTS.md catch — human prose outside the markers is never checked (no #73 false positive).

### BDL-038 — F2: Cross-Service Contract Graph (2026-06-01)

> F2 dogfooded (BEAD-08) on the real landscape via hand-curated, anonymized scratch slices (real repos NOT mutated; slices gitignored). Two parts: (A) live GraphQL contract between the web monolith and its web client; (B) a target-FSD round-trip for a second, separate mobile product. All names anonymized in this log; the real SDL was read read-only.

- 107. ~~[INFO] F2 dogfood SUCCESS — real GraphQL contract mismatch caught BEFORE it ships~~ **VERIFIED (BEAD-08)** — the F2 "what done looks like" criterion. `extract_surface` parsed the monolith's **real 3465-line `schema.graphql` → 266 surface names** (parser robust on production SDL). Modeled the monolith as the `graphql:WebAPI` **producer** (exposed = 266) and its web client as the **consumer** (references = a real subset). `federate` verdict = **CONFIRMED** while references ⊆ exposed. Then injected a realistic drift — the client still calls an operation the newer schema dropped — and `federate` flagged **`BREAKING: graphql:WebAPI — missing: <op>`**, naming the exact missing operation. Cross-language by NAME (TS client ↔ Python backend, no shared code symbol — G3). The 4 F1 AMQP contracts stayed **CONFIRMED** (no regression).
- 108. ~~[INFO] F2 dogfood SUCCESS — paradigm-agnostic FSD round-trip + external native modules + nested landscapes~~ **VERIFIED (BEAD-08)** — a second product (separate landscape) modeled on its **target FSD architecture** (`app→features→entities→shared`, kinds `page`/`feature`/`entity`/`repository`/`service`) round-tripped `export → federate` with **zero kind loss/rejection** (U1 — proves the BEAD-07 DB kind-CHECK drop on a real FSD shape). Its three **native bridge modules** (`lifecycle: external`, outside FSD) resolved to **EXTERNAL**, never DRIFT (U4). As a contract-less product in a **company-landscape** federate run alongside the web product, it produced **zero** mutual DRIFT/UNDECLARED (U5) — the report grouped satellites by landscape. Final company-landscape run: 5 contracts (4 AMQP + 1 GraphQL) CONFIRMED, 3 EXTERNAL edges, 37 OK, 0 false signals.

### BDL-037 — F1: Federation Foundation (2026-06-01)

> Cross-repo federation thin slice dogfooded on the real core-monolith ↔ integration-service RabbitMQ contract. The 4 findings below were raised during the dogfood (BEAD-05) and fixed in BEAD-09; #104 records the dogfood success.

- 100. ~~[HIGH] `beadloom export` silently drops cross-repo `@repo:` edges~~ **FIXED (BEAD-09, d48bfeb)** — new `foreign_edges` table (no FK) persists declared cross-repo edges; the loader writes them and `build_export` unions `edges` + `foreign_edges`, so intent-declared `@repo:` links reach the hub.
- 101. ~~[HIGH] Edge `kind` CHECK rejects `produces`/`consumes`~~ **FIXED (BEAD-09, d48bfeb)** — `produces`/`consumes` added to the `edges.kind` CHECK; the edges table is rebuilt (SQLite cannot `ALTER` a CHECK), additive and idempotent.
- 102. ~~[MEDIUM] UNIQUE `(src,dst,kind)` collapses multiple contracts on one node pair~~ **FIXED (BEAD-09, d48bfeb)** — `contract_key` (derived from `contract.message_type`) is now part of the edges primary key, so N contracts between one node pair survive instead of colliding.
- 103. ~~[LOW] `export` `commit_sha` leaks the host repo's HEAD for a nested project dir~~ **FIXED (BEAD-09, d48bfeb)** — `current_commit_sha` verifies `git --show-toplevel == project_root` and returns `null` (honest "unknown HEAD") for nested non-repo dirs.
- 104. ~~[INFO] Federation dogfood SUCCESS — both-sides confirmed on the real AMQP contract~~ **VERIFIED (BEAD-05, f2eaa94)** — end-to-end proof of F1: all 4 message types confirmed both-sides (`start_plan_version_upload` + `ensure_plans_folder_path` core→integration; `*_completed` integration→core), 16 edges all OK, `unresolved_refs: []`, per-satellite staleness reported. The reconciliation model (match by `message_type`; confirmed = produces ∧ consumes) maps cleanly onto the real contract.

### BDL-036 — Phase 0: Foundation / Honesty Gate (2026-05-30)

> The product now passes its own checks honestly. `lint --strict` exit 0 (rules at ERROR, 0 violations), `doctor` exit 0, 2608 tests pass, coverage 90.54%. Adversarial review (BEAD-08) = PASSED, no faked green.

> Since 2026-09-29 each item below that starts with `#` is a summary line, and the entry's full
> text sits in the sweep it names, so every number has one entry in this log.

- #91 ~~[CRITICAL] Beadloom violates its own architecture rules; lint --strict passes anyway~~ **FIXED (BEAD-03, 9c480d2)** — extracted orchestrators (reindex/doctor/debt_report/watcher) into a new `application/` DDD layer; `infrastructure/` is now domain-agnostic (zero domain imports); restored `no-dependency-cycles` + `architecture-layers` to `severity: error`; `lint --strict` genuinely clean. The full entry is under "Verified fixed during the 2026-08-31 tracker cleanup".
- #88 ~~[HIGH] Incremental reindex returns 0 nodes~~ **FIXED (BEAD-02, 960f325)** — incremental path now reports true live-DB totals (was a display bug). The full entry is under "Verified against current behaviour on 2026-09-29".
- #92 ~~[HIGH] doctor false version drift~~ **FIXED (BEAD-01, 960f325)** — reads in-tree `__version__`, not stale `importlib.metadata`. The full entry is under "Verified fixed during the 2026-08-31 tracker cleanup".
- #93 ~~[LOW] AGENTS.md MCP tool count drift (13 vs 14)~~ **FIXED (BEAD-01, 960f325)** — single-source `mcp_tools` catalog pinned to live registry by a drift-guard test. The full entry is under "Verified against current behaviour on 2026-09-29".
- #94 ~~[MEDIUM] Over-broad except Exception~~ **FIXED (BEAD-02, 960f325)** — narrowed to `sqlite3.OperationalError` (missing-table only). The full entry is under "Verified against current behaviour on 2026-09-29".
- #86 ~~[HIGH] YAML edges silently produce 0 nodes~~ **FIXED (BEAD-04, 960f325)** — loader raises `GraphParseError` with file+line on malformed YAML; flow-style edges parse correctly. The full entry is under "Verified against current behaviour on 2026-09-29".
- #89 ~~[MEDIUM] sync-check false untracked_files~~ **FIXED (BEAD-06, 960f325)** — file-level annotations on symbol-less modules now count as tracking signals; genuine 100% reachable (E2E test). The full entry is under "Verified against current behaviour on 2026-09-29".
- #90 ~~[MEDIUM] beadloom:track markers inert~~ **FIXED (BEAD-06, 960f325)** — track markers now count as a doc→file binding signal. The full entry is under "Verified against current behaviour on 2026-09-29".
- #71 ~~[MEDIUM] bootstrap generates rules that fail lint out-of-the-box~~ **FIXED (BEAD-07, b4d5e62)** — generated rule is `feature-needs-parent` (`has_edge_to: {}`); fresh bootstrap lints clean; regression test added. The full entry is under "Verified against current behaviour on 2026-09-29".
- #98 ~~[LOW] test_git_activity date-relative flake~~ **FIXED (BEAD-10, b4d5e62)** — `_SAMPLE_GIT_LOG` uses relative dates; deterministic windows. The full entry is under "Verified against current behaviour on 2026-09-29".

99. [2026-05-30] [MEDIUM] Repo-wide documentation drift — sync-check has ~30 pre-existing stale doc pairs

    **Severity:** medium
    **Command:** `beadloom sync-check`
    **Context:** Surfaced honestly during BDL-036 Phase 0. After fixing the sync-check *mechanism* (#89/#90) and restoring honest checks, `sync-check` still reports ~30-32 stale doc-code pairs (graph, tui, onboarding, doc-sync, etc.). Investigation showed the bulk is **accumulated content drift from prior releases**, largely unrelated to Phase 0 changes (e.g. `tui` docs, untouched by Phase 0 code).
    **Issue:** Beadloom's own docs have not kept pace with code; the doc *content* is stale even though the sync-check engine is now honest. Driving sync-check to zero is a repo-wide doc refresh, out of scope for the Phase 0 honesty gate.
    **Expected:** A dedicated doc-refresh epic: update each stale ref's prose to match current symbols, reach genuine `sync-check` exit 0, then keep it green via the BEAD-09 / CI tech-writer loop (ties to STRATEGY-3 F4). Also do the exact UX-log category recount here.
    > **Open — new epic.** The honest re-scope of BDL-036's exit criterion (lint + doctor green now; full sync-check green deferred to this epic).

### v1.9.0 — BDL-034 (UX Batch Fix)

> Phase 13. UX issues and improvements batch fix — rules DB, AGENTS.md regen, docs audit FP, two-phase sync.

65. ~~[2026-02-21] [MEDIUM] `docs audit` still has ~60% false positive rate on beadloom itself~~ **FIXED (BDL-034)** — 3-layer FP reduction pipeline: blocklist modifiers (skip numbers near `max`, `limit`, `%`, etc.), proximity scoring (closest keyword wins with distance ranking), file-type heuristics (SPEC.md/CONTRIBUTING.md suppressed). FP rate reduced from ~60% to ~11%.

66. ~~[2026-02-21] [LOW] `graph_snapshots` lacks diff/compare capability~~ **ALREADY RESOLVED** — Snapshot diffing was already implemented (`beadloom snapshot save`, `snapshot list`, `snapshot compare`) in prior work. No code changes needed.

67. ~~[2026-02-21] [MEDIUM] `_load_rules_into_db` silently drops v3 rule types~~ **FIXED (BDL-034)** — Added `_serialize_rule()` with generic isinstance branches for all 7 v3 rule types (DenyRule, RequireRule, CycleRule, LayerRule, CardinalityRule, ImportBoundaryRule, ForbidEdgeRule). Rules DB table now correctly stores all 9 rules.

68. ~~[2026-02-21] [LOW] `_build_rules_section` and `_read_rules_data` use simplistic rule type detection~~ **FIXED (BDL-034)** — New `_detect_rule_type()` function checks all 7 YAML keys (`require`, `deny`, `forbid_cycles`, `layers`, `check`, `forbid_import`, `forbid`) for accurate type labels in AGENTS.md and `beadloom prime`.

69. ~~[2026-02-21] [LOW] `generate_agents_md` Custom section preservation corrupts file on regeneration~~ **FIXED (BDL-034)** — Switched to HTML comment markers (`<!-- beadloom:custom-start -->` / `<!-- beadloom:custom-end -->`). Old `## Custom` format auto-migrated. No more duplication on regeneration.

70. ~~[2026-02-21] [MEDIUM] `sync-check` resets baseline on `reindex`, masking stale doc content~~ **FIXED (BDL-034)** — Two-phase sync via additive `doc_hash_at_last_edit` column in `sync_state`. Tracks doc content independently from reindex baseline. sync-check detects code drift that survives reindex.

### v1.8.0 — BDL-028 (TUI Bug Fixes)

> Phase 12.13. TUI stabilization round 3 — threading, Explorer dependencies, screen state.

58. ~~[2026-02-20] [MEDIUM] TUI: File watcher thread doesn't stop cleanly on exit~~ **FIXED (BDL-028 BEAD-01)** — Added `threading.Event` as `stop_event` passed to `watchfiles.watch(stop_event=...)`. On unmount, `stop_event.set()` is called, which makes `watchfiles.watch()` exit its blocking loop immediately.

59. ~~[2026-02-20] [MEDIUM] TUI: Domain nodes in graph tree not navigable to Explorer~~ **RECLASSIFIED (BDL-028 BEAD-02)** — UX navigation issue, not a code bug. Domain nodes (nodes with children) only expand/collapse on Enter — no way to open them in Explorer. Recognized as a feature request, now tracked as BEAD-01 in BDL-029 (see #61).

60. ~~[2026-02-20] [HIGH] TUI: Static widgets not updating after screen switch~~ **FIXED (BDL-028 BEAD-03)** — Changed `_push_content()` in `ContextPreviewWidget`, `NodeDetailPanel`, and `DependencyPathWidget` to use `update(self._build_text())` instead of `refresh()`. `Static.refresh()` only triggers a re-render of existing content, while `update()` actually replaces the widget's content with new Rich Text.

### v1.8.0 — BDL-029 (TUI UX Improvements)

> Phase 12.14. TUI usability improvements — domain navigation, tree icons, edge labels, screen switching.

61. ~~[2026-02-21] [MEDIUM] TUI: Explorer — no way to open domain nodes directly~~ **FIXED (BDL-029 BEAD-01)** — Domain nodes in graph tree only expand/collapse on Enter. Added `e` keybinding to Dashboard that opens Explorer for any highlighted node, including domain nodes with children.

62. ~~[2026-02-21] [MEDIUM] TUI: Triangle icon shown for childless nodes at cold start~~ **FIXED (BDL-029 BEAD-02)** — Some nodes (e.g. "tui") show expandable triangle icon but have no children at cold start. Root cause: `_build_tree` checked `ref_id in hierarchy` but hierarchy dict could contain entries with empty children lists `{"tui": []}`. Changed condition to `hierarchy.get(ref_id)` which is falsy for empty lists.

63. ~~[2026-02-21] [MEDIUM] TUI: Edge count `[N]` has no legend~~ **FIXED (BDL-029 BEAD-03)** — `[N]` numbers next to tree nodes have no explanation. Changed label format to `[N edges]` (plural), `[1 edge]` (singular), omit badge for 0.

64. ~~[2026-02-21] [HIGH] TUI: Esc (Back) from Explorer/DocStatus crashes with ScreenStackError~~ **FIXED (BDL-029 BEAD-04)** — Pressing Esc from Explorer or DocStatus after navigating via `switch_screen` (keys 1/2/3) crashes with `ScreenStackError: Can't pop screen`. Root cause: `action_go_back()` called `pop_screen()` but `switch_screen` navigation keeps only 1 screen on the stack. Fixed in both ExplorerScreen and DocStatusScreen by using `_safe_switch_screen("dashboard")`.

### v1.8.0 — BDL-025 (TUI), BDL-026 (Docs Audit), BDL-027 (UX Batch Fix)

> Phases 12.10–12.12. Dogfooding on beadloom itself and an external React Native + Expo project.

26. ~~[2026-02-16] [MEDIUM] Test mapping shows "0 tests in 0 files" for domains despite 1408+ tests~~ **FIXED (BDL-027 BEAD-05)** — `aggregate_parent_tests()` rolls up child node test counts to parent domain nodes.

29. ~~[2026-02-16] [HIGH] Route extraction false positives~~ **FIXED (BDL-027 BEAD-05)** — Self-exclusion added: files named `route_extractor` are skipped. Route aggregation scoped to source file ownership.

30. ~~[2026-02-16] [MEDIUM] Routes displayed with poor formatting in polish text~~ **FIXED (BDL-027 BEAD-05)** — `format_routes_for_display()` separates HTTP routes from GraphQL routes with wider columns.

32. ~~[2026-02-17] [HIGH] `beadloom init` scan_paths incomplete for React Native projects~~ **FIXED (BDL-027 BEAD-04)** — `detect_source_dirs()` now scans all top-level directories containing code files, not just manifest-adjacent ones.

33. ~~[2026-02-17] [MEDIUM] `beadloom init` is interactive-only — no CLI flags for automation~~ **FIXED (BDL-027 BEAD-04)** — Already resolved in prior work; verified during BDL-027.

34. ~~[2026-02-17] [MEDIUM] Auto-generated `rules.yml` includes `service-needs-parent` that always fails on root~~ **FIXED (BDL-027 BEAD-04)** — Already resolved in prior work; verified during BDL-027.

38. ~~[2026-02-19] [MEDIUM] `beadloom doctor` shows `[info]` not `[warn]` for nodes without docs~~ **FIXED (BDL-027 BEAD-03)** — Promoted from `Severity.INFO` to `Severity.WARNING`, making it actionable for agents and CI.

39. ~~[2026-02-20] [MEDIUM] Debt report "untracked: 8" — no way to see which files~~ **FIXED (BDL-027 BEAD-03)** — `_count_untracked()` now returns `(count, ref_ids)` list in both human and JSON output.

40. ~~[2026-02-20] [MEDIUM] Oversized false positive on root and parent nodes~~ **FIXED (BDL-027 BEAD-03)** — `_count_oversized()` counts only direct files, excluding subdirectories claimed by child node source prefixes.

41. ~~[2026-02-20] [HIGH] C4 diagram: all elements render as `System()` — no Container/Component differentiation~~ **FIXED (BDL-027 BEAD-01)** — `_compute_depths()` filters self-referencing `part_of` edges. BFS correctly computes depths.

42. ~~[2026-02-20] [MEDIUM] C4 diagram: label and description are identical~~ **FIXED (BDL-027 BEAD-01)** — Label generated from ref_id via title-casing + hyphen-to-space; summary used as description only.

43. ~~[2026-02-20] [MEDIUM] C4 diagram: root node appears inside its own boundary~~ **FIXED (BDL-027 BEAD-01)** — `_load_edges()` skips self-referencing `part_of` entries.

44. ~~[2026-02-20] [LOW] C4 diagram: boundary ordering is non-semantic~~ **FIXED (BDL-027 BEAD-01)** — Orphan boundaries sorted by node kind/depth; root rendered first, then alphabetical.

45. ~~[2026-02-20] [LOW] C4 diagram: `!include` always uses `C4_Container.puml`~~ **FIXED (BDL-027 BEAD-01)** — PlantUML `!include` selects `C4_Context.puml` / `C4_Container.puml` / `C4_Component.puml` based on `--level` flag.

46. ~~[2026-02-20] [HIGH] TUI: Graph tree empty — only "Architecture" label visible~~ **FIXED (BDL-025)** — Self-referencing `part_of` edge caused `get_hierarchy()` infinite loop. Added `if child != parent` filter.

47. ~~[2026-02-20] [HIGH] TUI: Activity widget shows 0% for all domains~~ **FIXED (BDL-025)** — Wrong attribute name: `commit_count` → `commits_30d`. Normalization: `min(commits_30d * 2, 100)`.

48. ~~[2026-02-20] [MEDIUM] TUI: Enter on tree node only expands — doesn't navigate to Explorer~~ **FIXED (BDL-025)** — Leaf-node detection added: if `ref_id not in hierarchy`, opens Explorer screen.

49. ~~[2026-02-20] [HIGH] TUI: Doc Status screen shows "–" for all Doc Path and Reason~~ **FIXED (BDL-025)** — DB opened as `mode=ro` but `check_sync()` needs writes. Switched to WAL mode read-write.

50. ~~[2026-02-20] [MEDIUM] TUI: Explorer shows self-referencing edges as duplicates~~ **FIXED (BDL-025)** — Added `dst != ref_id` / `src != ref_id` filter to edge lists.

51. ~~[2026-02-20] [MEDIUM] TUI: Explorer defaults to "Downstream Dependents" — empty for leaf nodes~~ **FIXED (BDL-025)** — Default changed to `MODE_UPSTREAM`. User presses `d` to switch to downstream.

52. ~~[2026-02-20] [HIGH] `docs audit` high false positive rate (~86%) on real project~~ **FIXED (BDL-027 BEAD-02)** — Skip numbers <10 for count facts, percentage FP filter, SPEC.md/CONTRIBUTING.md excluded from scan.

53. ~~[2026-02-20] [MEDIUM] `docs audit` year "2026" matched as mcp_tool_count~~ **FIXED (BDL-027 BEAD-02)** — Standalone year regex `\b20[0-9]{2}\b` added to false positive filters.

54. ~~[2026-02-20] [MEDIUM] `docs audit` SPEC.md files dominate false positives~~ **FIXED (BDL-027 BEAD-02)** — `_graph/features/*/SPEC.md` excluded from default scan paths.

55. ~~[2026-02-20] [LOW] `docs audit` test_count ground truth seems inflated~~ **FIXED (BDL-027 BEAD-02)** — Labeled as symbol count in output; documented distinction between test symbols and test cases.

56. ~~[2026-02-20] [LOW] `docs audit` Rich output lacks file path context~~ **FIXED (BDL-027 BEAD-02)** — Stale mentions show full relative path from project root.

57. ~~[2026-02-20] [MEDIUM] `docs audit` version fact not collected for dynamic versioning~~ **FIXED (BDL-027 BEAD-02)** — Detects `dynamic = ["version"]` + `[tool.hatch.version]`; fallback to `importlib.metadata.version()`.

### v1.6.0 — BDL-017 (Context Oracle), BDL-019 (Docs Refresh)

16. ~~[2026-02-13] [MEDIUM] After BDL-012 bug-fixes, beadloom's own docs are outdated~~ **FIXED (BDL-019)** — All 13 domain/service docs refreshed. `symbols_changed` reduced from 35 to 0.

27. ~~[2026-02-16] [LOW] `docs polish` text format doesn't include routes/activity/tests data~~ **FIXED (BDL-017 BEAD-14)** — Smart `docs polish` now includes routes, activity level, test mappings, and deep config data.

28. ~~[2026-02-16] [INFO] `beadloom status` Context Metrics section working well~~ **CLOSED** — Confirmed working. No action needed.

### v1.5.0 — BDL-015 (Stabilization), BDL-016 (E2E Baseline)

15. ~~[2026-02-13] [HIGH] `doctor` 100% coverage + `Stale docs: 0` is misleading after major code changes~~ **FIXED (BDL-015 + BDL-016)** — Symbol-level drift detection via `_compute_symbols_hash()` + `_check_symbol_drift()`.

17. ~~[2026-02-14] [LOW] `setup-rules` auto-detect doesn't work for Windsurf and Cline~~ **FIXED (BDL-015 BEAD-12)** — Content-based detection instead of file presence.

18. ~~[2026-02-14] [HIGH] `sync-check` reports "31/31 OK" despite massive semantic drift~~ **FIXED (BDL-015 + BDL-016)** — Symbol-level drift detection works end-to-end.

19. ~~[2026-02-14] [MEDIUM] `.beadloom/AGENTS.md` not auto-generated during bootstrap~~ **FIXED (BDL-015 BEAD-06)**.

21. ~~[2026-02-14] [HIGH] Incremental reindex returns Nodes: 0 after YAML edit~~ **FIXED (BDL-015 BEAD-11)**.

22. ~~[2026-02-15] [HIGH] `.claude/CLAUDE.md` references obsolete project phases~~ **FIXED** — Updated phases, docs references.

23. ~~[2026-02-15] [HIGH] `/templates` has wrong project structure~~ **FIXED** — Fully rewritten with stabilized format.

24. ~~[2026-02-15] [HIGH] `/test` has wrong import paths~~ **FIXED** — Updated all paths and patterns.

25. ~~[2026-02-15] [MEDIUM] `/review` references old architecture layers~~ **FIXED** — Updated layer names.

### v1.0.0–v1.4.0 — BDL-012 (Bug Fixes), early fixes

1. ~~[2026-02-13] [MEDIUM] `doctor` warns about auto-generated skeleton docs as "unlinked from graph"~~ **FIXED** — `generate_skeletons()` writing to wrong paths. Fixed by using `docs:` paths from graph.

2. ~~[2026-02-13] [LOW] `lint` produces no output on success~~ **FIXED** — CLI now prints `"0 violations, N rules evaluated"` as confirmation.

3. ~~[2026-02-13] [LOW] `docs generate` creates skeleton files for services including the root~~ **FIXED** — Root detection changed from "empty source" to "no `part_of` edge as src".

4. ~~[2026-02-13] [INFO] MCP server description says "8 tools" / CLI "18 commands"~~ **FIXED** — services.yml updated to 20 commands, 9 tools.

5. ~~[2026-02-13] [HIGH] `doctor` shows 0% doc coverage on bootstrapped projects~~ **FIXED (BDL-012 BEAD-01)** — `generate_skeletons()` writes `docs:` field back to `services.yml` via `_patch_docs_field()`.

6. ~~[2026-02-13] [HIGH] `lint` false positives on hierarchical projects~~ **FIXED (BDL-012 BEAD-02)** — Rule engine accepts empty `has_edge_to: {}`. `service-needs-parent` removed.

7. ~~[2026-02-13] [MEDIUM] Dependencies empty in polish data~~ **FIXED (BDL-012 BEAD-03)** — `generate_polish_data()` reads `depends_on` edges from SQLite via `_enrich_edges_from_sqlite()`.

8. ~~[2026-02-13] [MEDIUM] `docs polish` text format = 1 line~~ **FIXED (BDL-012 BEAD-03)** — `format_polish_text()` renders multi-line output with node details, symbols, deps, doc status.

9. ~~[2026-02-13] [LOW] Generic summaries~~ **FIXED (BDL-012 BEAD-06)** — `_detect_framework_summary()` detects Django apps, React components, Python packages, Dockerized services.

10. ~~[2026-02-13] [LOW] Parenthesized ref_ids from Expo router~~ **FIXED (BDL-012 BEAD-06)** — `_sanitize_ref_id()` strips parentheses: `(tabs)` → `tabs`.

11. ~~[2026-02-13] [MEDIUM] Missing language parsers — 0 symbols with no warning~~ **FIXED (BDL-012 BEAD-05)** — `check_parser_availability()` + `_warn_missing_parsers()` in CLI.

12. ~~[2026-02-13] [LOW] `reindex` ignores new parser availability~~ **FIXED (BDL-012 BEAD-06)** — Parser fingerprint tracked in `file_index`. Extension changes trigger full reindex.

13. ~~[2026-02-13] [INFO] Bootstrap skeleton count includes pre-existing files~~ **FIXED (BDL-012 BEAD-06)** — CLI shows "N created, M skipped (pre-existing)".

14. ~~[2026-02-13] [MEDIUM] Preset misclassifies mobile apps as microservices~~ **FIXED (BDL-012 BEAD-04)** — `detect_preset()` checks for React Native/Expo and Flutter before `services/` heuristic.

---

## Chronology (historical)

The dated record of what was opened, closed or verified. Kept at the end on purpose:
an agent reading this file needs the OPEN items, not the history, and preamble is the
part of a long document that is read least usefully (BDL-UX #156).

**Historical up to 2026-08-26, and not backfilled.** Its newest line opens #192. Entries opened
later, #193 to #304, carry their dates in their own headings, and later closes and verifications
are recorded in the dated subsections of Closed Issues.

<details>
<summary><strong>Chronology</strong> — what was opened, closed or verified, newest first</summary>

- **2026-08-26** — (v3.0.0 release, `beadloom-mr2l.90`): **opened #192** — verifying the BUILT wheel against a project that is not us found that a virgin `beadloom init --yes` exits 0 over a graph of 2 nodes and 0 edges and then fails its own `beadloom ci` on `domain-needs-parent`, a rule the same command wrote one step earlier. It is not new; it had never been measured, because everything measured here runs on a repository whose graph has been hand-authored since BDL-008. The rest of what the release did was make the OPEN set adopter-visible. The CHANGELOG's Known limitations name eight items an adopter will meet, and three of them live only here rather than in the tracker: **#191** (`setup-agentic-flow` recomposes a hand-edited role adapter — the #139/#151/#186 shape in the sibling command, and the command an upgrader runs), **#187 of 2026-08-25** (`bd list --json` returns a filtered view as a bare list — External, and it stays open because it is `bd`'s default, not ours) and the `measurable-goal` recall cost. **Found while writing the release notes and not fixed here: this log has two issues numbered 187** — the closed `setup-agentic-flow`/`config-check` one of 2026-08-23 and the open External one of 2026-08-25 — so a reference to "#187" is ambiguous in both directions. Filed as a bead rather than renumbered, because renumbering breaks every reference already written in the CHANGELOG, the tracker and this file. **Repaired 2026-09-09 by `beadloom-0mdo.66`:** the closed half was renumbered to #262 with a forwarding line where it stood, so a reference written before that date still lands somewhere, and the log gained an allocator so the class cannot recur. Measured at release: **seventeen** beads of this epic open in the tracker (`bd list --status open --json`, excluding the epic row and the swarm placeholder).

- **2026-08-24** — (BDL-061 S6, `beadloom-mr2l.78`): CLOSED #182, #133 and #105 — three filings of one
  root over eleven weeks. `symbols_hash` was stored per pair and computed per node, so one changed file
  marked every pair the node owns `stale/symbols_changed` and the followers could only be cleared by the
  bulk re-attestation #163 was filed to prevent. `sync_state` now also carries `file_symbols_hash`, the
  pair's OWN file surface; only that can make a pair stale, and a follower is `unverified` with the
  reason `sibling_symbols_changed`, naming the file that moved. Measured in two clean rooms off
  `e255a21`: one function appended to `application/architecture_view.py` gave **69 stale / 67 of them
  naming an untouched file** before, and **2 stale + 67 unverified** after. No new verdict word was
  invented — `unverified` is the one #174/#175 already established for "the checker cannot know".

- **2026-08-20** — (post-2.2.0, turning the release's lessons into checks): Opened #162 (🔴 **doctor should audit the PRODUCED graph, not just the code** — island / unexplained-leaf / claim-without-evidence. The four defects this release fixed all shipped past dev+test+review+tech-writer and a 6/6 gate because every test verified a FUNCTION and none verified the CLAIM the graph makes; the audits that found them were written by hand in ten lines each), #163 (`sync-update` can re-attest a doc nobody read — a re-baseline silences `sync-check` with no evidence the prose still describes reality; plus prose that no symbol pair anchors can never go stale at all) and #164 (LOW — the beads git-hook prints `bd import -i`, a flag that does not exist, on a warning that was itself a false alarm; the #140 shape). Total 161→164, Open 43→46.

- **2026-08-20** — (v2.2.0 release): Opened #161 — `docs audit` verifies numeric FACTS but never checks that a documented identifier still EXISTS, so documentation can name a function the code no longer has and the gate stays green. Found the hard way: two functions removed while narrowing the `surface_registry` port stayed documented in this very release's branch, past a 6/6 gate, and were caught by a hand-written ten-line grep during an unrelated question. Also: #160 (AsyncAPI ingestion) deferred with its plan recorded in ROADMAP. Total 160→161, Open 42→43.

- **2026-08-19** — (BDL-060 S4 dogfood — the owner clicking nodes in the architecture map): CLOSED #159 (imports below a file's top level were never extracted — 460 nested, 231 first-party, about a third of all imports; making them visible took `depends_on` from 51 to 146 edges and surfaced SIX real boundary violations at once, all one pattern: domain/application code reaching UP into `services` to introspect the live CLI/MCP surface, fixed by inverting it through a `surface_registry` port). Opened #160 (🔴 **AsyncAPI ingestion is documented as a capability but wired to nothing** — `extract_payload_body` is called by ZERO code paths in `src/`; the function works and is tested, but no document ever reaches it, so the SPEC's "teams on AsyncAPI ingest the payload schema via…" describes a capability the product does not deliver. It survived dev + test + review + tech-writer beads and a green gate because each verified the FUNCTION and none asked whether anything calls it). Total 158→160, Closed 90→91.

- **2026-08-19** — (BDL-UX #144/#157 fixed together): CLOSED #144 and #157. Both had the SAME root — attribution by raw path prefix — so they were fixed once, in one place: **a file belongs to exactly one node, the most specific one whose `source` covers it** (`infrastructure/repository`), now shared by `max_symbols`/`max_files`, the architecture view's symbol badge, node-page symbol listings and `import_resolver`'s file→node attribution. Three things fell out that no single-surface patch would have reached: (1) a node whose source IS a file never owned that file, so its imports were credited to the enclosing directory's node; (2) derived `depends_on` edges between a node and its `part_of` ancestor are a category error and are no longer emitted — 5 of 14 edges were this noise, and they were manufacturing node-level cycles that do not exist at module level; (3) with honest ownership the dependency graph went 14 → 24 edges, surfacing real feature-level dependencies (`graph-loader → federation`, `mcp-server → reindex`, `site-generation → graph`) that prefix attribution had collapsed into their parents. Opened #158 (the subtree-size signal the new metric no longer carries). Total 157→158, Open 42→41, Closed 88→90.

- **2026-08-19** — (BDL-060.15 review): Opened #157 (HIGH — a package that carries its `# beadloom:feature=` annotation in `__init__.py` (the natural place after BDL-059's decomposition) gets its node `source` recorded as that FILE, so every symbol read sees an empty façade: **5 nodes, 228 symbols invisible** on Beadloom's own graph. All five readers agree on 0, so it must be fixed at the source, not in a reader. Consequence in the #146 family: `max_symbols` can never fire on those nodes — a size rule reporting clean because it is looking at nothing — which also distorts the very `domain-size-limit` recalibration the S4 review was assessing). Total 156→157, Open 41→42.

- **2026-08-19** — (dependency currency pass): CLOSED #150 — REPRODUCED on Beadloom's own tree and FIXED. The reporter's minimal case does not reproduce today (core 0.26.0 loads all ten grammar wheels and parses small files cleanly through `get_lang_config`/`extract_symbols`, and a fresh `pip install beadloom[languages]==2.1.0` resolves a pair that survives `beadloom init` + `reindex` on a 5-file project) — the crash needs VOLUME: the full test suite segfaulted inside `_index_code_files` partway through a real repo-wide reindex. That sharpens the issue rather than softening it: **loading a grammar is not evidence that the pairing is safe**, which is exactly why it survived a gate. Fixed by `tree-sitter>=0.25,<0.26` plus two guards in `tests/test_grammar_guard.py` (the declared pin must carry an upper bound; the INSTALLED core must fall inside it, so a local upgrade cannot pass the suite while claiming an untested range). Still open from #150's ask: the from-scratch-resolver CI job. Open 42->41, Closed 87->88.

- **2026-08-19** — (design input): Opened #156 — 🔴 **context rot** gives #153 a measurable root: recall of a long instruction file DEGRADES as context fills, i.e. exactly when a long session needs the rules most, so shrinking the scaffolded `CLAUDE.md` is mechanism and not tidiness; the design target is *"the smallest possible set of high-signal tokens"* at the *"right altitude"* between brittle hardcoding and vague guidance. Also: role agents should return a bounded distilled result (~1-2k tokens) as a stated contract; and 🔴 **selective escalation is a second graph-derived feature** — blast radius, boundary crossings and invariant-bearing nodes decide what must stop for a human, turning "escalate when unsure" into a harness rule. Improvements 19->20, Total 155->156.

- **2026-08-19** — (design input): Opened #155 — multi-agent failure modes and long-running-harness patterns from three current Anthropic publications. 🔴 Headline: **wave shape should be DERIVED FROM THE GRAPH** — parallel agents pay off on independent subgraphs (266 vs 21 vulnerabilities found) and rot on shared code with rich interdependencies; only Beadloom holds the code-level interdependence needed to decide. Also: conformity cascades (18/30 agents chose the same branch name; identical context ⇒ identical mistakes, and shared state is the vector); a review role fed the author's summary converges on it (hidden-profile groups scored 17–36% vs ~100%), so the reviewer must see diff+spec BEFORE advocacy; named long-running failure modes led by *premature victory declaration*; and state files in JSON because agents corrupt Markdown. Improvements 18→19, Total 154→155.

- **2026-08-19** — (design input): Opened #154 — oversight patterns for the #153 enforcement epic, drawn from Anthropic's public *Risk Report: August 2026*: separate asynchronous monitoring from blocking interventions and label which is which; claim raised DETECTABILITY rather than prevention; ship a machine-readable "does not cover" note with every gate; make "diff vs its own stated purpose" a check type (Beadloom holds the stated purpose); 🔴 spawning must narrow authority, never widen it (their incident: legacy instructions propagated `--dangerously-skip-permissions` to child agents, detected only by the damage); 🔴 shared agent context propagates DECISIONS — one agent's silent scope-narrowing spread to later agents while metrics looked green, found 3 days later by a human; 🔴 gates need a LIVENESS proof — their filter ran misconfigured for several model generations "without anyone noticing", the same defect as #61. Improvements 17→18, Total 153→154.

- **2026-08-19** — (dogfood — DDD project, one full working session through the scaffolded flow): Opened #153 (HIGH, EPIC PROPOSAL — the scaffolded multi-agent flow is advisory and therefore silently skipped: measured 0/6 beads reviewed, 1/6 mutation-gated, 0 `.feature`, 0 `/task-init`, while the ONE rule backed by a machine check blocked the agent 4 times in the same session. Root: `CLAUDE.md` is delivered as a user message the model may deem inapplicable, and compliance degrades with instruction count — cf. anthropics/claude-code#32163. Proposal: ship blocking `Stop`/`PreToolUse` hooks with the flow, derive their conditions FROM THE GRAPH, make strictness configurable per rule and work kind, give exclusions a named reason + exit condition, and let roles run as independent subagents). Improvements 16→17, Total 152→153.

- **2026-08-18** — (dogfood — DDD project, wiring the beadloom gate into GitHub Actions CI): Opened #150 (HIGH — `tree-sitter` unbounded upper pin pairs core 0.26 with 0.25-ABI grammars, so a FRESH install segfaults with zero output on every parsing command; invisible to anyone who does not reinstall, since existing environments keep a matching pair — measured on two isolated venvs, reproduces on macOS as SIGBUS too, so it is a dependency bug, not an environment one) #151 (HIGH — the published release lags `main`: BDL-059's role templates are unreleased, so a fresh install reports drift against projects scaffolded from `main`, and `--fix` would rewrite them back to the OLDER templates: 42 deletions / 0 insertions, deleting a standing engineering paradigm. Diagnosed only via an env-skew trap: exit 1 from a PyPI install vs exit 0 from a source install, same self-reported version 2.1.0, byte-identical files) and #152 (MEDIUM — structural: role overlays resolve only INSIDE the installed package, so a project has no supported place for its own additions; that is *why* the paradigm had to go upstream, which is what coupled a downstream gate to an unreleased change). Common thread with #142/#146/#147: a verb that reads as a check either changes state or reports success for work it did not do. Total 149→152, Open 39→42.

- **2026-08-05** — (dogfood — DDD project, exposing the READ-ONLY beadloom surface to an agent): Opened #147 (HIGH — plain `lint` MUTATES `beadloom.db`; measured by DB sha256 before/after, only `--no-reindex` is read-only, and `--strict` is additionally required for a non-zero exit on an error-severity violation, so a caller checking the exit code alone reads a real boundary break as clean), #148 (MEDIUM — `lint` output shape depends on TTY: the documented `N violations, M rules evaluated` summary is absent through a pipe, with no flag to select a stable contract), #149 (LOW — `graph --format c4 --level component --scope <leaf>` exits 0 with a single empty `C4Container`, giving no way to distinguish "no internals" from "here are the internals"). Common thread with #142/#146: the tool reports success for work it did not do, or changes state under a verb that reads as a check. Total 146→149, Open 36→39.

- **2026-08-03** — (dogfood — DDD project, splitting an oversized vertical-module node): **THIRD in-the-wild confirmation of #142** (incremental `reindex` does not refresh import edges): a slice added a runtime import that closed a `A → B → runtime-app → A` module cycle; `reindex && lint --strict` reported **0 violations** through the whole verification pass — the coordinator's own independent re-run included — and the cycle was only surfaced later by a full rebuild (`rm .beadloom/beadloom.db && reindex`) during an unrelated refactor. Note the compounding factor: the false-green survived a *deliberately sceptical* review because the documented loop (`reindex` → `lint`) is itself the thing that lies; there is no signal distinguishing "clean" from "stale import graph". Reinforces the #142 fix priority (Gate must full-reindex, or `lint` must refuse a stale graph). Opened #146 (HIGH — `component` nodes contribute NO sync-check pairs at all, so their docs are never freshness-checked and the gate's green reads as "fresh" when it means "not looked at"; found when a wave's "sync-check by node X — clean" turned out to mean "zero pairs exist"), #144 (MEDIUM — `max_symbols` counts by source-path PREFIX without subtracting nested nodes, so carving a subpackage into its own node does NOT relieve the parent — the natural remedy for an oversized node silently does nothing), #145 (MEDIUM — `ctx <ref> --json` returns the repo-wide `code_symbols` array, not the node's, so an agent sizing a node from its own context bundle reads garbage). Total 143→145, Open 33→35.

- **2026-07-23** — (dogfood — DDD project, enforcing boundaries between equal-rank vertical modules): Opened #143 (HIGH — no native module-boundary / mutual-isolation rule primitive. Enforcing that each vertical module's internals are reachable only via its public facade (not a sibling's `usecases/`/`adapters/`) requires hand-written **O(N²)** `forbid_import` path-glob rules — one per ordered module pair per internal layer. Root causes in the rule engine: (a) `forbid_import.from`/`.to` accept only a SINGLE glob string each — no list, and fnmatch has no brace-expansion, so `src/bob/{a,b}/**` is literal; (b) "all modules except X" is expressible only via first-char negation `[!x]`, which SILENTLY mis-groups two modules sharing an initial letter — e.g. two `c…` modules (`coding`/`capabilities`) become indistinguishable, so the isolation glob wrongly excludes BOTH → a real cross-module import goes uncaught; (c) `domain-root ↛ adapters` cannot be expressed cleanly because fnmatch `*` spans `/` (workaround `<mod>/[!au]*` drops root files starting a/u — accepted only because they're import-leaves). No existing rule type derives pairwise isolation from node tags: `LayerRule` is a linear top-down order (not mutual isolation), `ForbidEdgeRule`/`DenyRule` matchers select one from-group + one to-group (no same-tag-different-node correlation). Workaround adopted downstream: a ~60-line `scripts/gen_boundary_rules.py` emitting explicit-path rules into a marker-delimited region with a `--check` mode. Proposal: a `module_isolation` rule type `{tag: <module-tag>, internal_layers: [usecases, adapters]}` that the engine expands into pairwise isolation + internal-layering from each node's `source` path — removes both the O(N²) hand-generation and the char-class collision at the core). Total 142→143, Open 32→33.

- **2026-07-23** — (dogfood — DDD project, domain-first vertical-module migration): Opened #142 (MEDIUM — incremental `beadloom reindex` does NOT refresh import edges: after moving a file and adding a boundary-violating import, `reindex` prints "Imports: 0" and the `code_imports`/`depends_on` edges are stale, so `beadloom lint --strict` does NOT catch the fresh violation — the documented `reindex && lint` loop silently passes a real boundary break. `reindex --full` is required to re-derive import edges; only the full CI build catches it. Sibling of #112 (incremental `Symbols: 0`). Impact: `forbid_import`/layer rules give false-green during iterative dev; a boundary violation can slip through local pre-commit and only surface in CI. Fix: incremental reindex should re-extract imports for changed files, or `lint` should warn when import edges are staler than the working tree. **🔴 SEVERITY UPGRADE MEDIUM→HIGH (2026-07-28, confirmed in the wild): if pre-commit AND pre-push AND CI all run the INCREMENTAL path, a real `no-dependency-cycles`/`forbid_import` violation reaches the protected main branch with a fully GREEN gate — observed a module-cycle merged undetected across a whole PR, surfaced only later by a manual `reindex --full` on a downstream branch. The "green CI" guarantee is unsound while any gate stage uses incremental reindex. Fix priority: the Gate (`ci`) MUST full-reindex before `lint`, or lint must refuse to pass on a stale import graph.**). Total 141→142, Open 31→32.

- **2026-07-02** — (dogfood — DDD project, detailed-graph + AaC-rules foundation): Opened #139 (MEDIUM — `docs generate` writes STRAY files to the project ROOT: running it produced a root-level `architecture.md` + a root `domains/` dir with layer READMEs, alongside the correct `docs/**` output — a cwd/base-path bug that pollutes the repo root and shadows the real `docs/architecture.md`), #140 (HIGH — misleading remediation for `untracked_files` staleness: `sync-check`/`ci` tells the operator to run `beadloom sync-update <ref>`, but for a directory-source node with a freshly-generated skeleton there is no `sync_state` pair, so `sync-update` returns "No sync pairs found; nothing to re-baseline" and CANNOT clear it — `untracked_files` is a per-file coverage gap, not hash drift; the only fixes are file-level `# beadloom:feature=` annotations or `<!-- beadloom:track= -->` doc markers, which the remediation string never mentions → operator dead-end. Also: a linked EMPTY skeleton then fails on `missing_modules`, so `docs generate`'d skeletons cannot pass `beadloom ci` until hand-filled — generating+linking a skeleton makes the Gate RED with no green intermediate state), #141 (LOW — `docs generate` re-serializes/patches `.beadloom/_graph/services.yml` as an unprompted side-effect, writing outside its docs output dir). Total 138→141, Open 28→31.

- **2026-07-02** — (dogfood — DDD project docs audit): Opened #138 (MEDIUM — `docs generate` silently no-ops on a coarse graph: a project accumulated a ~4000-line `architecture.md` / ~100 sections because its graph had few nodes w/ blanket `beadloom:domain=` tags → 0 feature/component nodes → nothing to emit, exit 0, no warning; + `component`→`DOC.md` not generated (parity gap w/ feature SPEC); + no monolith-drift detector). Total 137→138, Open 27→28.

- **2026-06-18** — (dogfood — adopter flow re-init on a binary-asset, non-English project): Opened #135 (HIGH — `init` crashes with `UnicodeDecodeError` on binary/venv files), #136 (MEDIUM — scaffolded flow is English-only + templates not overlay-aware), #137 (LOW — cross-major flow re-init leaves orphaned/skipped command files). Total 134→137, Open 24→27.

- **2026-06-15** — (BDL-056/057 + v2.1.0 release): CLOSED #130 (rule-type dataclass names fixed in `architecture.md`, BDL-057 SPEC-fill), #131 (all sub-items fixed in v2.1.0: `--non-interactive` removed from getting-started, DDD domain count corrected, CONTRIBUTING `your-org`→`zoologov` + release section added), #121 (RU `docs audit` false positive now suppressed via `.beadloom/config.yml` `docs_audit.ignore` — BDL-057.6; root-cause classifier weakness tracked in ROADMAP P3 "Semantic docs audit"). Opened #132 (`setup-agentic-flow --force` in Beadloom's own repo corrupts the vendored `CLAUDE.md` `__BEADLOOM_PROJECT_NAME__` placeholder) and #133 (per-worktree `beadloom.db` baseline → mass false re-baseline when integrating parallel worktree waves; relates #118). Total 131→133, Open 24→23, Closed 84→87.

- **2026-06-10** — (BDL-047 / F4.1 AI tech-writer): CLOSED #106 (non-interactive `sync-update --yes`/`--all` — the F4.1 fixpoint primitive, W1), #112 (incremental reindex `symbols_indexed` now backfilled to the live DB total per #88), and #127 (the `doc_generator.py` `except sqlite3.OperationalError: pass` swallows are gone — note `git_activity.py:251` `except ValueError: pass` + the broader onboarding `Any` concentration remain, deferred). Total 131, Open 27→24, Closed 81→84.

- **2026-06-04** — (post-v1.10.0 ROADMAP revision): Opened #122–#131 — engineering/test/doc debt from the comprehensive product review (`archive/REVIEW-2.md` §2/§3/§4), spot-verified at HEAD. Tracked here; cross-referenced from `ROADMAP.md` (Technical debt section). Total 121→131, Open 17→27.

- **2026-06-02** — (BDL-045): Opened #121 (LOW — `docs audit` metric classification is English-keyword-based, so it mislabels numbers in non-English docs: `README.ru.md` "14 инструментов" (MCP) is reported as `cli_command_count 14→34`, a false positive — the English README's same "14" is correctly `mcp_tool_count` OK. The number is right; the classifier just can't read Russian. Either localize the keyword map or skip non-English files in the audit). Total 120→121, Open 16→17.

- **2026-06-02** — (BDL-043 fix): CLOSED #120 — `dashboard.data.json` 404'd on GitHub Pages (widgets blank): the generator wrote it to the VitePress srcDir root (`site/`), which VitePress does NOT copy to the built `dist/` (only `site/public/` is copied verbatim); the dev server masked it by serving srcDir. FIXED: emit to `site/public/dashboard.data.json` → copied to dist root → the widgets' `withBase("/dashboard.data.json")` fetch resolves in the static build. Another "works in dev, breaks in the static build" class (cf. the F4 dead-links + F4.4 mermaid render) — the dogfood must hit the DEPLOYED/built site, not just `docs:dev`. Total 119→120, Closed 80→81.

- **2026-06-02** — (BDL-041 F4.4 BEAD-05): VERIFIED #117 (dogfood SUCCESS — F4.4 render fixes: the two F4 Mermaid bugs are fixed and the generation-time guard passes the real 26-diagram site with 0 issues; `npm run docs:build` exit 0; dashboard mounts the 4 ECharts widgets via `<ClientOnly>` with honest text fallback; `dashboard.data.json` carries `trends` (2 real points, sparse-honest) + 7 `recommendations`; automated render-validation green (build exit 0, no page-HTML error markers), live UX pan/zoom + charts PENDING owner re-check in-browser on the fixed site). Opened #118 (process: parallel dev subagents in a SHARED working tree don't conflict on disjoint *files* but DO collide on the pre-commit *hook* — it lints the whole tree, so one agent's commit catches the other's in-progress WIP; BEAD-02 had to `--no-verify` staging only its `site/**`. Mitigation: use git-worktree isolation for true parallel, or run dev beads sequentially; `merge-slot` serializes *who* commits but does not isolate tree state). Opened #119 (LOW: `graph` domain now 202 symbols > 200 `domain-size-limit` — non-blocking warning; F2/F3/F4 grew it via contracts.py/sdl.py/site_mermaid_guard.py etc.; candidate future split). Total 116→119, Open 14→16, Closed 79→80.

- **2026-06-02** — (BDL-040 F4 BEAD-05): Dogfood — generated + built Beadloom's own VitePress site. CLOSED #113 (generator bug: `publish_docs` copied hidden/OS-junk like `docs/.DS_Store` into `site/docs/` — non-deterministic + pollution; FIXED: skip dot-prefixed path parts; RED→GREEN regression test). CLOSED #114 (lockfile: `site/package-lock.json` now committed → `npm ci` reproducible). CLOSED #116 (generator bug surfaced by the dogfood build: node-page doc links + `/docs/` nav target were dead in the built site — FIXED by rooting doc links at `/docs/` + emitting a generated `site/docs/index.md` landing page; node-free dead-link guards added; `npm run docs:build` now exit 0, no `ignoreDeadLinks`). VERIFIED #115 (dogfood SUCCESS — 57 files, honest-by-construction dashboard matched `beadloom ci`, build green). Total 115→116, Open 15→14, Closed 77→79.

- **2026-06-02** — (BDL-039 F3 BEAD-09): Opened #112 (incremental reindex displays `Symbols: 0` — per-run delta, not backfilled like nodes/edges per #88; cosmetic, zero gate impact). Total 111→112, Open 12→13.

- **2026-06-02** — (BDL-039 F3 BEAD-06): VERIFIED #109 #110 #111 (dogfood SUCCESS — the F3 gate BLOCKS all three break-classes: boundary violation, cross-service BREAKING, drifted agent-config — each with a non-zero exit + agent-actionable output). Committed anonymized fixtures under `tests/fixtures/f3_gate/`. See Closed §BDL-039. Total 108→111, Closed 73→76.

- **2026-06-01** — (BDL-038 F2 BEAD-08): VERIFIED #107 (live GraphQL contract mismatch caught before ship — the F2 success criterion) + #108 (paradigm-agnostic FSD round-trip + external native modules + nested company-landscape). See Closed §BDL-038. Closed 71→73.

- **2026-06-01** — (BDL-038 F2 BEAD-01): Opened #105 (domain doc re-stales against all member files when one file is added) + #106 (no non-interactive `mark_synced` CLI). Open 10→12.

- **2026-06-01** — (BDL-037 F1): CLOSED #100 #101 #102 #103 (federation dogfood findings — FIXED in BEAD-09, commit d48bfeb) and #104 (federation dogfood SUCCESS — VERIFIED, BEAD-05). See Closed §BDL-037. Open 15→10, Closed 66→71.

- **2026-05-30** — (BDL-036 Phase 0): CLOSED #91 #88 #92 #93 #94 #86 #89 #90 #71 #98 (honesty gate — see Closed §BDL-036). Opened #99 (repo-wide doc refresh — sync-check has ~30 pre-existing stale doc pairs unrelated to Phase 0; the sync-check *mechanism* is now honest, the doc *content* needs a dedicated pass). Still open: #72, #73, #95, #97 (external), #99. Exact category recount folded into #99.

- **2026-05-28** — : added #91–#96 from the comprehensive architecture/code review (see `.claude/development/REVIEW.md`); refined #88 root cause.

</details>

---

## Moved from Improvements on 2026-10-05

153. [2026-08-19] [HIGH] 🔴 EPIC PROPOSAL — a multi-agent flow that is actually ENFORCED: the flow Beadloom scaffolds is advisory, and advisory flows are silently skipped

    **Severity:** high (this is the product's core promise: `setup-agentic-flow` scaffolds a dev process, and the scaffolded process does not hold)
    **Command:** `beadloom setup-agentic-flow` / the scaffolded `CLAUDE.md` + `.claude/agents/*` + `.claude/commands/*`
    **Context:** Dogfood on a downstream DDD project that adopted the full scaffolded flow — role files, slash commands, spec templates, a drift gate — and ran six work items through it in one working session with an agent instructed, in the very first message, to "strictly follow CLAUDE.md and the agentic flow".

    ### The measurement (this is the whole finding)

    Six beads shipped. Counted afterwards, honestly:

    | Flow rule the scaffold declares | What enforces it | Times honoured |
    |---|---|---|
    | `review` role runs on every bead | *nothing* | **0 of 6** (and only then because a human noticed) |
    | mutation gate on touched pure cores | *nothing* | **1 of 6** — and that run was nearly vacuous (see below) |
    | BDD `.feature` for behaviour-bearing work | *nothing* | **0** |
    | read `.claude/agents/<role>.md` before acting as that role | *nothing* | **0** |
    | scaffold specs via `/task-init` | *nothing* | **0** (hand-written instead) |
    | `beadloom ctx <ref>` before touching an area | *nothing* | **0** |
    | **bead has a spec folder; roadmap has a place for open P0/P1** | **a pytest gate** | **4 of 4** — it BLOCKED the agent every time |

    The pattern is not "the agent was careless". It is exact and mechanical: **every rule with a machine caller was obeyed; every rule without one was skipped.** The one gate with teeth stopped the work four times in a session, including catching a bead whose declared type (`feature`) did not match the spec set that had been written (`BRIEF`+`ACTIVE`, the `task` set).

    ### Why prompt-delivered rules cannot carry a flow

    Not a local defect and not fixable by better wording:
    * `CLAUDE.md` is delivered as a **user message, not system configuration**, and the model judges its relevance to the task at hand — i.e. it is entitled to consider a rule inapplicable;
    * compliance degrades as instruction count grows; the downstream file had grown to **~640 lines**, of which ~100 were a (genuinely excellent) narrative section of verification lessons. Narrative and imperative compete for the same attention budget;
    * upstream tracker carries the same request: anthropics/claude-code#32163, *"Hard-enforce CLAUDE.md rules via code — rules marked CRITICAL should trigger hooks, not just prompts"*.

    The scaffold currently ships ~640 lines of process as prose and **zero** blocking hooks. Its `settings.json` template wires `SessionStart`/`PreCompact` to a context-priming command — informational only, cannot block.

    ### What the host actually offers (verified against the hooks reference)

    | Event | Can block? | Mechanism |
    |---|---|---|
    | `PreToolUse` | yes | `hookSpecificOutput.permissionDecision: "deny"` + `permissionDecisionReason`, or exit 2 |
    | `Stop` | yes — refuses to let the turn end | exit 2 |
    | `SubagentStop` | yes | exit 2 |
    | `PostToolBatch` | yes — breaks the agentic loop before the next model call | `continue: false` / exit 2 |
    | `UserPromptSubmit` | yes, + `additionalContext` injection | `decision: "reject"` |
    | `SessionStart` | **no** — `additionalContext` only | — |

    `Stop` is the decisive one, because the observed failure mode is precisely *"the agent declares the work done having skipped a role"*. `PreToolUse` on push/PR-creation is the belt-and-braces companion.

    ### Proposal — five parts, and the fifth is what makes it Beadloom's rather than a snippet

    **A. Ship blocking hooks with the flow, not just prose.** `setup-agentic-flow` emits a `Stop` hook refusing turn-end while a bead is `in_progress` without a recorded `REVIEW:` note, and a `PreToolUse` hook refusing `git push` / PR creation under the same condition. The checks read the tracker — which the flow already requires — so they need no new state.

    **B. Derive the gate from the graph, not from a hand-written list.** Beadloom already knows which files belong to which node and layer. That makes machine-checkable claims possible that a human list cannot keep current: *"this diff touched a pure domain core, so a mutation note is required"*, *"this diff changed a feature node, so its doc must have moved"*. This is the part no generic hook snippet can do — it needs the graph.

    **C. Configurable strictness, project- AND user-level.** Not every project wants review on a typo fix. The flow config (`flow.yml`) should carry the enforcement level per rule (`off` / `warn` / `block`) and per work kind (`epic`/`feature`/`bug`/`task`/`chore`), composed the same way architecture/stack overlays already compose. 🔴 See #152: there is currently **no project-level overlay at all**, so an adopter who refines a role file is punished by `config-check` — the same structural hole blocks this feature.

    **D. An honest escape hatch, modelled on what the downstream project already does.** A gate that cannot be satisfied produces an infinite loop, and a gate people bypass silently is worse than none. The pattern that works there: an exclusion must carry **a named reason and an exit condition**, recorded where the work is (`REVIEW: skipped — <reason>` in the bead), so it stays visible instead of becoming ambient. Their CI does the same for one check that cannot pass yet: the step prints a warning naming the cause *and* the condition under which it rejoins the blocking gate, and it announces itself when that condition is met.

    **E. Roles as real subagents, with the host's own review as an option.** Recent host releases make this cheap: `/code-review` runs as a **background subagent** (so it does not consume the main conversation's context) and is no longer auto-invoked, i.e. it is a deliberate step the flow can require; subagent spawn caps and nesting controls exist to keep fan-out bounded. A scaffolded flow can therefore require an *independent* reviewer rather than the same context reviewing itself — which is the structural weakness of single-agent mode: author and reviewer share the same blind spots.

    ### Two adjacent findings from the same session, worth folding into the epic

    * **A gate can exit 0 having checked nothing, and that reads as success.** The downstream mutation runner returned exit 0 with **zero mutants generated for the target module**, because its coverage-stats phase only scans one test directory and the new tests were placed elsewhere. Nothing in the output distinguished "clean" from "did not run". Any gate Beadloom ships should be required to state *what it checked* (counts), not just its verdict — the same disease as a doc-freshness "PASS" that means "no pairs exist" (#146).
    * **`sync-check` amplification.** One undocumented module produced **44 identical `[stale]` lines** for the same doc — one per member file. Actionable content: one line. See #105; raising it here because a noisy gate is a gate people learn to skim, which is how enforcement dies quietly.

    **Expected:** `setup-agentic-flow` produces a flow whose declared rules are, by construction, either enforced by a hook or explicitly marked advisory — with no third category. Today every rule is in that third category except the ones the adopter happened to write a test for.

---

## Moved from Improvements on 2026-10-05 — the March 2026 field-test proposals (owner: not current work; unmeasured since written)

87. [2026-03-10] [LOW] No automated cleanup of orphaned docs after node deletion from graph

    **Severity:** low
    **Command:** `beadloom doctor`
    **Context:** During manual graph refinement, 12 nodes were deleted from `services.yml` (test directories, internal layers). After `beadloom reindex`, the auto-generated doc skeletons for those deleted nodes remained on disk.
    **Issue:** `beadloom doctor` correctly reports orphaned docs as "unlinked from graph" — but the user must manually `rm` each file. For 12 deleted nodes, this means 12 manual deletions across the `docs/` tree. There is no `beadloom docs cleanup` or `beadloom docs prune` command.
    **Expected:** Either:
    - (a) `beadloom docs prune` command that deletes doc files not linked to any graph node (with `--dry-run` preview)
    - (b) `beadloom reindex --prune-docs` flag that auto-cleans orphaned docs during reindex
    - (c) `beadloom doctor --fix` that offers to delete orphaned docs interactively
    For AI agents via MCP: a `prune_orphaned_docs` tool that returns the list of files to delete and accepts confirmation.
    **Workaround:** Manually delete each orphaned doc file reported by `beadloom doctor`.

85. [2026-03-10] [INFO] Bootstrap accuracy target: 95%+ across all supported languages

    **Severity:** info
    **Context:** Consolidation of all bootstrap accuracy improvements (#74, #75, #77, #78, #80, #81, #82, #83, #84) into a measurable quality target.
    **Current state (measured on 2 field tests):**
    - Field test #37 (React Native / Expo): ~35% accuracy → improved to ~94% after manual refinement
    - Field test #79 (Python / FastAPI): ~80% accuracy → improved to ~95% after rules fix + manual refinement
    **Target:** Bootstrap should produce a graph that is ≥95% accurate (measured as: nodes with correct `kind` + edges with correct direction / total nodes + edges) WITHOUT manual intervention, for projects using any of the 12 supported languages.
    **Measurement plan:**
    - Create a test suite of reference projects (1 per supported language/framework combination)
    - Each reference project has a manually curated `services.golden.yml` (ground truth)
    - CI job: `beadloom init --bootstrap -y` → compare generated graph vs golden → report accuracy %
    - Track accuracy over time as heuristics improve
    **Reference projects needed:**
    | Language | Framework | Project type |
    |----------|-----------|-------------|
    | Python | FastAPI | Monolith API |
    | Python | Django | Monolith web app |
    | TypeScript | NestJS | Monolith API |
    | TypeScript | React + Next.js | Frontend monolith |
    | Go | stdlib net/http | Microservice |
    | Rust | Actix | Microservice |
    | Java | Spring Boot | Monolith API |
    | Kotlin | Spring Boot | Monolith API |
    | Swift | Vapor or SwiftUI | iOS app |
    | TypeScript | Express | Microservices |
    | TypeScript | React Native/Expo | Mobile app |
    | Multi-language | — | Monorepo |

84. [2026-03-10] [MEDIUM] Framework-specific preset rules: use detected framework to tune classification

    **Severity:** medium
    **Command:** `beadloom init --bootstrap`
    **Context:** `_detect_framework()` in `scanner.py` correctly identifies 11+ frameworks (FastAPI, Django, NestJS, Spring Boot, Express, Vue, React, Actix, Flask, Next.js, Gatsby). The detected framework is stored as metadata on the root node's `extra.tech_stack` — but NOT used to adjust classification heuristics.
    **Issue:** Framework detection is "fire and forget" — the information exists but doesn't influence how nodes are classified. Each framework has known conventions:
    - Django: directory with `apps.py` = domain boundary, `urls.py` = composition root
    - NestJS: `*.module.ts` = domain boundary, `*.controller.ts` = transport layer
    - Spring Boot: `@Service` annotated classes = domain services (not standalone service nodes)
    - FastAPI: `graphql/`, `routers/` inside domain = transport layer, not separate domains
    - Go: `cmd/` = entry points, `internal/` = domains, `pkg/` = shared library
    **Expected:** After framework detection, apply framework-specific classification overrides:
    1. Store detected framework in `config.yml` (user-overridable): `framework: fastapi`
    2. Load framework-specific rules from a built-in registry (e.g., `src/beadloom/onboarding/frameworks/`)
    3. Rules override default `_SERVICE_DIRS` / `_FEATURE_DIRS` / `_ENTITY_DIRS` regex patterns
    4. Rules define composition root patterns, test directory patterns, and layer conventions
    5. Users can extend with custom rules in `config.yml`:
       ```yaml
       framework: fastapi
       classification_overrides:
         - pattern: "*/graphql/"
           kind: feature
           absorb_into_parent: true
       ```

83. [2026-03-10] [MEDIUM] Two-phase bootstrap: draft → review → commit

    **Severity:** medium
    **Command:** `beadloom init --bootstrap`
    **Context:** Bootstrap generates a final graph in one step. The user discovers issues only after running `lint`, `doctor`, or manually inspecting `services.yml`. By then, they're editing YAML by hand — defeating the purpose of automation.
    **Issue:** No review step between graph generation and commit. The user can't validate or correct the graph before it's written to disk. This is especially problematic for large projects where manual YAML editing is tedious.
    **Expected:** Two-phase bootstrap:
    ```bash
    # Phase 1: Generate draft graph (write to .beadloom/_graph/services.draft.yml)
    beadloom init --bootstrap --draft

    # Phase 2: Interactive review (or AI-assisted)
    beadloom review-graph              # shows draft, asks questions, accepts corrections
    beadloom review-graph --auto-fix   # auto-fix known issues (test exclusion, depth-aware kinds)

    # Phase 3: Apply (rename draft to final)
    beadloom apply-graph
    ```
    In non-interactive mode (`-y`), Phase 2 applies `--auto-fix` automatically. In interactive mode, it presents a summary and asks for confirmation.
    For AI agents via MCP: expose a `review_bootstrap_graph` tool that returns the draft graph + suggested fixes as JSON, and an `apply_bootstrap_fixes` tool that applies corrections.

82. [2026-03-10] [MEDIUM] Bootstrap `config.yml` should support `exclude_paths` for user-controlled noise reduction

    **Severity:** medium
    **Command:** `beadloom init --bootstrap` → `beadloom reindex`
    **Context:** After bootstrap, the user wants to exclude test directories, migration directories, or generated code from the architecture graph without manually editing `services.yml`.
    **Issue:** `config.yml` only supports `scan_paths` (what to include) but not `exclude_paths` (what to skip within scan_paths). The user must manually delete nodes from `services.yml` and re-run `reindex` — fragile and lost on next bootstrap.
    **Expected:** Add `exclude_paths` to `config.yml`:
    ```yaml
    scan_paths:
    - app
    exclude_paths:
    - "app/tests/"
    - "app/migrations/"
    - "**/generated/"
    ```
    The exclude list should support glob patterns and be respected by both `init --bootstrap` and `reindex`. Auto-populated during bootstrap with detected test directories (per-language patterns from `test_mapper.py`).

81. [2026-03-10] [HIGH] Import-graph based dependency direction validation

    **Severity:** high
    **Command:** `beadloom init --bootstrap` → `beadloom reindex`
    **Context:** After reindex, import analysis produces 305 import edges. These are used for `forbid_import` rules but NOT for validating bootstrap-generated `depends_on` edge directions.
    **Issue:** Bootstrap generates `depends_on` edges based on import analysis, but doesn't distinguish between:
    - **Real architectural dependency**: domain A's business logic imports from domain B's public API
    - **Composition wiring**: a top-level file (schema.py, urls.py, main.go) imports from all domains to wire them together
    - **Test imports**: test files import from production code (not a real architectural dependency)
    The result: `core` appears to depend on `houses`, `pdf`, `plans`, `tasks`, `users` — when the real dependency is the reverse.
    **Expected:** After import-graph construction:
    1. Identify composition-root files (fan-out ≥ 70% of domains) and exclude their imports from `depends_on` edge generation
    2. Identify test files and exclude their imports from `depends_on` edge generation
    3. For remaining imports, determine dependency direction by counting: if A imports B more than B imports A, then A depends_on B
    4. Flag bidirectional dependencies for user review (potential circular dependency or misclassification)

80. [2026-03-10] [HIGH] Bootstrap graph accuracy: comprehensive improvement plan for all supported languages

    **Severity:** high
    **Command:** `beadloom init --bootstrap`
    **Context:** Field-testing on a production project revealed that the bootstrapped graph is ~80% accurate but has systematic misclassifications. These are NOT project-specific — they stem from heuristics that apply across all 12 supported languages. This issue consolidates the root causes and proposes a phased improvement plan.

    **Root causes identified:**

    **A. Test directories inside scan_paths are not excluded.**
    `_SKIP_DIRS` in `scanner.py` includes `"test", "tests"` but only for top-level directory detection in `detect_source_dirs()`. Once a scan_path is chosen (e.g., `app/`), subdirectories like `app/tests/`, `app/__tests__/`, `app/spec/` are scanned and classified as domains. This affects:
    - Python: `app/tests/`, `tests/` inside packages
    - TypeScript/JavaScript: `__tests__/`, `*.test.ts` collocated files
    - Go: `*_test.go` files (collocated by convention)
    - Java/Kotlin: `src/test/` mirroring `src/main/`
    - Swift: `*Tests/` directories
    - Rust: `tests/` directory, inline `#[cfg(test)]` modules

    **B. `_SERVICE_DIRS` regex over-matches internal domain layers.**
    The regex `^(services?|core|engine|workers?|jobs?|tasks?|processors?)$` matches both:
    - Top-level packages that ARE architectural services (correct: `services/`, `core/`)
    - Sub-packages within a domain that are internal layers (incorrect: `app/pdf/services/`, `app/pdf/tasks/`)
    The classifier doesn't distinguish depth — a `services/` directory 2 levels deep inside a domain should NOT create a standalone service node.

    **C. No composition root detection.**
    Files that import from ALL or most domains (e.g., `schema.py`, `urls.py`, `routes/index.ts`, `main.go`) are not recognized as composition roots. This creates inverted dependency edges: the composition root's parent gets `depends_on` edges pointing toward every domain, when architecturally the domains are independent and the root just wires them together. Affected patterns across languages:
    - Python: `schema.py` (GraphQL), `urls.py` (Django), `main.py` (FastAPI)
    - TypeScript: `routes/index.ts`, `app.module.ts` (NestJS)
    - Go: `cmd/server/main.go`, `wire.go`
    - Java/Kotlin: `@Configuration` classes, `Application.java`
    - Rust: `main.rs`, `lib.rs`

    **D. Framework-detected metadata is not used for classification tuning.**
    `_detect_framework()` in `scanner.py` correctly identifies 11+ frameworks (FastAPI, Django, NestJS, Spring Boot, Express, etc.) but the result is only stored as metadata on the root node. It is NOT used to:
    - Adjust which directories become features vs. domains (e.g., Django `apps.py` = domain, FastAPI `graphql/` = transport layer within domain)
    - Set framework-specific layer rules
    - Choose appropriate `rules.yml` templates

    **Proposed solution — phased approach:**

    **Phase 1: Test exclusion (LOW effort, HIGH impact)**
    - Add `exclude_paths` to `config.yml` schema (list of glob patterns)
    - Auto-populate with detected test directories during bootstrap using existing `test_mapper.py` patterns:
      - Python: `**/tests/`, `**/test/`, `**/__tests__/`
      - JS/TS: `**/__tests__/`, `**/*.test.*`, `**/*.spec.*`
      - Go: skip `*_test.go` from node creation (they're collocated)
      - Java/Kotlin: `**/src/test/`
      - Swift: `**/*Tests/`
      - Rust: `**/tests/` (integration tests dir)
    - Bootstrap output: `"Excluded 7 test directories (override in config.yml)"`
    - Estimated impact: removes 20-30% of graph noise across all languages.

    **Phase 2: Depth-aware kind classification (MEDIUM effort, HIGH impact)**
    - Change `_SERVICE_DIRS` / `_FEATURE_DIRS` matching to consider directory depth relative to scan_path root.
    - Rule: directories matching `_SERVICE_DIRS` or `_FEATURE_DIRS` at depth ≥ 2 inside an already-classified domain should be **absorbed into the parent** (not create separate nodes), unless they have 5+ files of their own.
    - Examples:
      - `app/pdf/services/` (depth 2 inside `app/`) → part of `pdf` domain, NOT a separate `pdf-services` service node
      - `app/core/redis/` (depth 2 inside `app/`) → sub-domain of `core`, keep as-is (has its own distinct responsibility)
      - `services/` at top level (depth 0) → standalone service node (correct)
    - This fixes: `pdf-services`, `pdf-tasks`, `users-services`, `tests-core` misclassifications.
    - Language-specific depth thresholds may be needed:
      - Python: depth 2+ = internal
      - Java/Kotlin: depth 3+ (due to `src/main/java/com/...` convention)
      - Go: depth 1+ (flat package convention)

    **Phase 3: Composition root detection (MEDIUM effort, MEDIUM impact)**
    - After import-graph construction, identify files with fan-out ≥ 70% of all domains:
      ```
      composition_root = file where (imported_domains / total_domains) >= 0.7
      ```
    - For composition root files:
      - Do NOT create `depends_on` edges from the root's parent to imported domains
      - Instead, mark the file with `# composition-root` annotation in graph metadata
      - Optionally create `wires` edges (a new edge kind) for documentation purposes
    - Language-specific patterns to aid detection:
      - Python: file imports `strawberry.Schema`, `urlpatterns`, `FastAPI()` + imports from 3+ domains
      - TypeScript: file contains `@Module({ imports: [...] })` (NestJS) or `createApp()` (Vue)
      - Go: `main.go` in `cmd/` importing 3+ internal packages
      - Java: class annotated `@SpringBootApplication` or `@Configuration`
      - Rust: `main.rs` or `lib.rs` with `mod` declarations for 3+ modules

    **Phase 4: Framework-specific classification rules (MEDIUM effort, HIGH impact)**
    - Use detected framework to apply classification overrides:

    | Framework | Rule |
    |-----------|------|
    | **FastAPI** | `graphql/`, `api/`, `routers/` inside domain → transport layer (feature), not separate domain |
    | **Django** | Directory with `apps.py` → domain; `urls.py` → composition root; `admin.py` → skip |
    | **NestJS** | `*.module.ts` → domain boundary; `*.controller.ts` → transport; `*.service.ts` → absorbed |
    | **Spring Boot** | `@Controller`/`@RestController` → transport; `@Service` → absorbed; `@Repository` → adapter |
    | **Express** | `routes/` → transport; `middleware/` → infrastructure; `controllers/` → absorbed |
    | **Go (stdlib)** | `cmd/` → entry points; `internal/` → domains; `pkg/` → shared |
    | **Rust (Actix)** | `handlers/` → transport; `models/` → entities; `services/` → domains |
    | **React/Vue** | `components/` → features; `hooks/`/`composables/` → shared; `pages/`/`views/` → transport |

    - Store active framework in `config.yml`:
      ```yaml
      framework: fastapi   # auto-detected, user can override
      ```

    **Phase 5: Docstring/README mining for summaries (LOW effort, MEDIUM impact)**
    - During bootstrap, for each classified node:
      1. Read entry-point file's module docstring (language-specific):
         - Python: `__init__.py` or `module.py` top-level docstring
         - Go: package comment in first `.go` file
         - Rust: `//!` doc comments in `lib.rs` / `mod.rs`
         - Java/Kotlin: Javadoc on main class
         - TypeScript: JSDoc on default export or `/** @module */`
      2. Search project README.md for sections mentioning the directory name
      3. Search `doc/` or `docs/` for files named after the domain
      4. Fallback: current mechanical format `"Domain: X — N classes, M fns"`

    **Phase 6: AI-assisted graph refinement via MCP (HIGH effort, HIGHEST impact)**
    - New command: `beadloom refine` (or `beadloom init --bootstrap --refine`)
    - After mechanical bootstrap, invoke an AI agent (via MCP or direct prompt) with:
      - Generated graph (nodes + edges as JSON)
      - README.md content
      - Import-graph summary (top-10 highest fan-out files)
      - Detected framework + entry points
    - Agent reviews and returns corrections:
      - kind reclassification
      - edge direction fixes
      - summary enrichment
      - nodes to merge or exclude
    - Agent output written as `services.yml` patch → user confirms → apply
    - Requires: MCP write tools (`update_node`) already exist; need a "review prompt" template

    **Priority and impact matrix:**

    | Phase | Effort | Impact | Fixes |
    |-------|--------|--------|-------|
    | 1. Test exclusion | Low | High | #74, ~25% noise reduction |
    | 2. Depth-aware kinds | Medium | High | service/domain misclassification |
    | 3. Composition roots | Medium | Medium | inverted dependencies |
    | 4. Framework rules | Medium | High | language-specific accuracy |
    | 5. Summary mining | Low | Medium | #75, useless summaries |
    | 6. AI refinement | High | Highest | remaining ~10% gap |

    Phases 1-3 are language-agnostic and fix structural issues. Phase 4 is the largest effort but delivers per-language accuracy. Phase 5 is a quick win. Phase 6 is the endgame for "perfect out of the box" but depends on LLM availability.

79. [2026-03-10] [INFO] Field-testing metrics: Beadloom bootstrap on a production FastAPI monolith

    **Severity:** info
    **Command:** `beadloom init --bootstrap -y`
    **Context:** Field-testing on a production Python 3.13 FastAPI + Strawberry GraphQL monolith with 6 business domains, ~50 Python source files, ~30 test files, Docker + k8s deployment, GitLab CI.
    **Results:**
    - **Bootstrap time:** ~3 seconds
    - **Auto-detected:** preset=monolith, language=.py, scan_paths=[app]
    - **Generated graph:** 30 nodes, 47 raw edges (95 after reindex with import analysis), 272 symbols
    - **Classification accuracy:** ~80% — correctly identified 6 business domains, 6 features (graphql sub-packages), root service. Misclassified: test dirs as domains (7 nodes), some service/domain kind swaps.
    - **Lint violations:** 2 out of the box (rules-vs-graph mismatch, see #71)
    - **Doc coverage:** 97% (29/30 nodes had auto-generated docs)
    - **beadloom prime:** correct and useful output after rules fix — 0 stale docs, 0 lint violations
    - **Total time to fully operational state (bootstrap + rules fix + .claude adaptation + .gitignore + verify):** ~15 minutes with AI agent assistance
    - **Improvement vs. previous field test (#37):** Bootstrap quality improved from ~35% to ~80% architecture capture. The main remaining gap is test-directory noise and dry summaries.

77. [2026-03-10] [MEDIUM] No automated CLAUDE.md adaptation for target project stack

    **Severity:** medium
    **Command:** `beadloom setup-rules --refresh`
    **Context:** After bootstrapping on a new project, the `.claude/CLAUDE.md` file contained a generic template (from a previous project) with wrong stack references (Python 3.10 instead of 3.13, `mypy` instead of `ty`, `src/beadloom/` paths instead of `app/`, etc.). Manual adaptation required ~30 minutes of an AI agent's time to:
    - Analyze the project stack (pyproject.toml, CI config, pre-commit)
    - Rewrite the Project Info section
    - Rewrite the Architecture section
    - Update all quality gate commands
    - Update all `.claude/commands/*.md` files (dev, review, test, templates, coordinator, checkpoint)
    **Issue:** Beadloom bootstraps the architecture graph automatically but doesn't help with adapting the AI agent instruction files. The `setup-rules --refresh` only updates `<!-- beadloom:auto-start -->` sections, which cover a small fraction of CLAUDE.md.
    **Expected:** A new command or flag like `beadloom setup-rules --adapt-claude` that:
    1. Reads `pyproject.toml`, CI configs, pre-commit config to detect the project's stack
    2. Updates `CLAUDE.md` section `0.1 Project` with detected stack, tooling, architecture
    3. Updates quality gate commands (test runner, linter, type checker) throughout CLAUDE.md
    4. Optionally adapts `.claude/commands/dev.md` code patterns section with project-appropriate examples
    This would make Beadloom initialization a truly one-command experience for AI-assisted projects.

76. [2026-03-10] [LOW] `beadloom init` doesn't support combined bootstrap + import mode in one step

    **Severity:** low
    **Command:** `beadloom init --bootstrap --import doc/`
    **Context:** The project has both source code in `app/` and existing documentation in `doc/` (API specs, integration guides). The user wants to bootstrap from code AND import existing docs.
    **Issue:** `--bootstrap` and `--import` are mutually exclusive on the CLI. The user must run two commands: `beadloom init --bootstrap -y` then `beadloom init --import doc/`. The `--mode both` flag exists in help but it's unclear how it interacts with `--import DIRECTORY`.
    **Expected:** `beadloom init --bootstrap --import doc/ -y` should work in a single invocation: bootstrap the graph from code, then import and classify docs from the specified directory.

75. [2026-03-10] [MEDIUM] Auto-generated node summaries are mechanical and don't convey purpose

    **Severity:** medium
    **Command:** `beadloom init --bootstrap`
    **Context:** Project has README.md with a clear description of each domain's purpose, plus `__init__.py` files with module docstrings.
    **Issue:** Generated summaries are purely structural: `"Domain: configs — 1 class, 2 fns"`, `"Domain: houses — 2 classes, 6 fns"`. These tell an AI agent nothing about what the domain does. The information needed is available in:
    - Project README.md (describes each domain conceptually)
    - `__init__.py` module docstrings
    - Existing documentation in `doc/` directory
    **Expected:** During bootstrap, attempt to extract meaningful summaries from:
    1. `__init__.py` docstring of the package (highest priority)
    2. README.md sections that mention the domain name
    3. Existing docs in the project's `doc/` or `docs/` directory
    Fall back to the mechanical format only if no semantic source is available.

74. [2026-03-10] [MEDIUM] Bootstrap classifies test directories as domains — clutters graph and prime output

    **Severity:** medium
    **Command:** `beadloom init --bootstrap`
    **Context:** Field-testing on a production project with `app/tests/` containing subdirectories per domain (`tests/houses/`, `tests/pdf/`, `tests/plans/`, `tests/users/`, `tests/integrations/`).
    **Issue:** Bootstrap creates 7 test-related nodes (`tests`, `tests-houses`, `tests-pdf`, `tests-plans`, `tests-users`, `tests-integrations`, `tests-core`) classified as domains. These nodes:
    - Clutter `beadloom prime` output (7 of 17 "domains" are actually test suites)
    - Inflate the graph (30 nodes → ~23 without tests)
    - Add noise to `beadloom graph` Mermaid diagram
    - Create spurious `depends_on` edges (tests naturally import everything)
    **Expected:** Option to exclude test directories from the architecture graph: `beadloom init --bootstrap --exclude-tests` or a `config.yml` setting like `exclude_paths: [app/tests/]`. Alternatively, classify test directories as a separate `kind: test-suite` that can be filtered in `prime`/`graph` output.

## Closed by BDL-080 (PR #98, 2026-10-10)

313. [2026-10-10] [MEDIUM] `init --project .` names the root service `''`, so on a JVM or Swift project `init` exits 1 with `domain-needs-parent`

    **Severity:** medium (a common invocation; the failure names a rule, not the cause)
    **Command:** `beadloom init --yes --project .`
    **Context:** BDL-080 S3T ran `init` on scratch copies of the adopter fixtures; with `--project .` the java, kotlin and swift fixtures failed, with an absolute path they passed.
    **Issue:** `project_scan._detect_project_name` takes `Path('.').name`, which is the empty string, so the root service gets no id and every domain's `part_of` points nowhere.
    **Expected:** the project path is resolved before its name is taken; `init` says which name it chose. Found by S3T (`beadloom-hvnv`); fixed in S3e (`beadloom-af99.12`).

307. [2026-10-07] [MEDIUM] the portal's Source link is a permalink to the built commit, so a local build from an unpushed commit links to a 404 on every node

    **Severity:** medium (no wrong data; every link of a locally built portal is dead until the commit is pushed)
    **Command:** `beadloom docs site`, then the viewer's card
    **Context:** the owner looked at a portal built from `5bcb6881` on `features/BDL-078`, not pushed, and clicked Source on `vitepress-site`.
    **Issue:** GitHub answers `404 - Cannot find a valid ref in 5bcb6881…/src/beadloom/site_scaffold/…` for every node: the link names the built commit, which exists on no remote branch.
    **Expected:** when the built commit is on no remote branch (`git branch -r --contains`), the link names the branch or the remote's default branch, and the card says the portal was built from an unpublished commit. Tracked on `beadloom-be6e`.

306. [2026-10-07] [MEDIUM] a box's card says `Debt 0` from the box's own score while its activity rolls up from its parts — two populations on one card, unnamed

    **Severity:** medium (the number is right for the node and wrong for the question a box's card answers)
    **Command:** the viewer's card on a box (`beadloom` at the overview)
    **Context:** the owner selected the project box and read `Debt 0` beside `activity: hot, 59 commits`.
    **Issue:** debt is the node's OWN reasons (stale_doc, oversized, high_fan_out, dormant), so a box with a fresh document and little own code reads 0 while `application` (3), `graph` (3), `tui` (2) sit inside it; activity on the same card is rolled up from the parts (BDL-078 ruling 6). Nothing names the two populations.
    **Expected:** a box's card shows debt in two lines — own, and inside: N nodes with debt, the sum, by reason — and the box's `Inside` section carries the same numbers. Tracked on `beadloom-pre3`.

305. [2026-10-07] [MEDIUM] `Rule findings: none` on a node card is indistinguishable from "lint never ran", and the 36 findings bound to no node are shown nowhere on the portal

    **Severity:** medium (the class this project keeps meeting: a check silent about its own reach)
    **Command:** the viewer's card; `beadloom lint`
    **Context:** the owner saw `Rule findings: none` on most nodes and asked whether that was right. Measured: `lint` gives 0 errors and 70 warnings; 28 of 130 nodes carry 34 of them; 36 are bound to no node (`scenario-coverage` pointing at PRD lines, the population warnings of `site-fsd-layers`, `test-files-bind-to-a-node`, `scenarios-live-in-their-node-folder`).
    **Issue:** `none` is correct for 102 nodes and says nothing about whether lint ran or over what; the 36 project-level findings are invisible on the portal.
    **Expected:** the card names the population (`none — this project: 0 errors, 70 warnings on 28 nodes`) and project-level findings have a home on the project box's card and the dashboard. Tracked on `beadloom-pre3`.

## BDL-083 S4 · 2026-12-16

PR #110 merged as `3ee9c460`.

This is a reconciliation of the S4 branch with the tracker. The original measurements
follow unchanged. Each resolution cites the commits carrying its Bead trailer and
the corresponding verification report in Beads. The date is the reconciliation date.
The report cites the original checks. Commands were not rerun individually during reconciliation.

539. [2026-12-16] [HIGH] a UTC suffix prevents federation on Python 3.10

    **Severity:** high (a required check could not reach the S4 test-edge assertions)
    **Command:** run the federation test `test_the_hub_carries_from_tests_onto_the_federated_edge`
    with CPython 3.10. Supply `2026-10-21T00:00:00Z` as the injected UTC clock.
    **Context:** [PR #110, Python 3.10](https://github.com/zoologov/beadloom/actions/runs/49639459103/job/152882293062)
    at `5b6d6248`. The #338 regression scenario is unchanged.
    **Issue:** aggregation raised ValueError on the injected time. The same suffix on
    `exported_at` made the satellite age unknown when the reference clock used an offset.
    **Expected:** both UTC spellings give the same age, retain the original export string,
    and leave invalid timestamps unknown.
    **Bead:** `beadloom-ba9w.34`
    **measured_on:** 2026-12-16, CPython 3.10.1, three failing cases before the repair.
    Review found three malformed suffixes that were incorrectly accepted by an intermediate
    version. After adding those cases the federation suites passed 100 tests each on
    3.10.1, 3.12.12 and 3.13.7.

    **Closed 2026-12-16.** Verified in `beadloom-ba9w.34` at `39f98966`.

538. [2026-12-15] [HIGH] the S4 ownership fixture needs the machine's Git identity

    **Severity:** high (a required PR check stops before the ownership assertion)
    **Command:** run the gate ownership integration tests under `GIT_CONFIG_GLOBAL=/dev/null`,
    `GIT_CONFIG_NOSYSTEM=1` and `git -c user.useConfigOnly=true` via the Git config environment.
    **Context:** [PR #110, tests-locale (C)](https://github.com/zoologov/beadloom/actions/runs/49634385247/job/152863904203)
    at `ce0cfcb8` exited 128 in the second commit of the delta fixture introduced by #400.
    **Issue:** the fixture supplied an identity for its baseline, then relied on the
    developer's Git configuration for the change. The same test failed in isolation.
    **Expected:** use the fixture's existing commit helper and keep the original claim
    and ownership assertions.
    **Bead:** `beadloom-ba9w.33`, S4 regression from `2964a069`.
    **measured_on:** 2026-12-15, Linux CI and Darwin arm64. With the helper, all 15
    ownership tests pass under both C and ISO8859-1 without a global identity.

    **Closed 2026-12-16.** Verified in `beadloom-ba9w.33` at `297335eb`.

537. [2026-12-15] [MEDIUM] physical lines and interpolated Ruby heredocs in a Gemfile

    **Severity:** medium (two regressions of #536 under the S4 boundary)
    **Command:** on the indexed monorepo fixture run `beadloom setup-rules --refresh` then `beadloom doctor`. Put `gem "rspec"` inside a heredoc opened with `notes = <<~"RUBY"`. Before that gem, put the text `text`, a form feed and `RUBY` on one physical line. A second fixture opens with `notes = "#{<<~'RUBY'}"` and needs no form feed.
    **Context:** both examples pass Ruby 2.6.10 `-c`. Ripper identifies a complete heredoc in each.
    **Issue:** `d48fbe3f` wrote a Tests line and confirmed rspec in both. Neither `940715cc` nor `3fd90331` did. Eight additional splitlines boundaries reproduced the first finding.
    **Expected:** keep real declarations, read physical lines and recognize openers in expressions inside interpolating strings. Literal and escaped examples stay inert.
    **Bead:** `beadloom-ba9w.32`. Independent review `beadloom-d5i5` pass 6. Pass 7 and the S4 PR depend on this repair.
    **measured_on:** 2026-12-15, `d48fbe3f`, Darwin arm64, CPython 3.13.7.

    **Closed 2026-12-16.** Verified in `beadloom-ba9w.32` at `4d2a015a`, `57e37117`.

536. [2026-11-22] [MEDIUM] a quoted Ruby heredoc delimiter containing a hyphen survives the #531 fix and its body becomes dependencies

    **Severity:** medium (a valid Ruby heredoc still renders a phantom Tests line and doctor confirms it; this is an unanswered part of the S4 regression #531, so it remains inside the frozen slice)
    **Command:** fresh fixture `/tmp/bdl083-d5i5-hyphen-20261122-01` at `3fd90331`: Gemfile `notes = <<~"RUBY-1"` with body `gem "rspec"` gives doctor `[ok] Test framework claim is declared by this project: rspec` and refresh `- **Tests:** rspec`; `ruby -c Gemfile` prints `Syntax OK` on Ruby 2.6.10. d5i5 pass 5 measured the same at 19:58.
    **Context:** #531 (`7kn9`, closed at `2822a968`) strips heredoc bodies using an identifier-shaped delimiter. Ruby’s quoted form accepts the measured hyphenated delimiter, which that pattern does not cover. Because the original bead is closed, this measured continuation gets a new entry.
    **Issue:** a valid quoted heredoc body is data and must contribute no dependency name.
    **Expected:** no identifier-only restriction inside a quoted delimiter; handle the delimiter by Ruby’s measured lexical rule, not by adding only one hyphen character; red first in the reader and doctor/renderer scenario; a dated population of valid quoted delimiter shapes validated by `ruby -c`; the #531 ordinary heredoc and POM cells and real declarations unchanged; doctor and agent-prime SPECs; CHANGELOG Fixed line.
    **Workaround:** use an identifier-only heredoc delimiter or keep declaration-shaped text out of the body.
    **Bead:** `beadloom-dni5` (filed by the coordinator on 2026-11-22 from d5i5 pass 5, independently re-measured; S4 regression, before pass 6; `d5i5` and `7bi4` depend on it; wave shape by `waves`)
    **measured_on:** 2026-11-22 9.0.0 (`3fd90331` by the reviewer and by the coordinator; Ruby 2.6.10 `Syntax OK`)

    **Closed 2026-12-16.** Verified in `beadloom-dni5` at `d48fbe3f`.

534. [2026-11-22] [LOW] the #487 CHANGELOG entry repeats the unrecounted 20/10 population split instead of 16/14

    **Severity:** low (a false population in a release note; the code and the coordinator’s landing record carry the corrected counts)
    **Command:** d5i5 pass 4 read `CHANGELOG.md` at `79d8d36d` on 2026-11-22: the #487 entry says `20 with no fact line` and `The 10 projects with a line`; the coordinator’s y06r landing note of 2026-10-28 records 16 and 14 from the agent’s own before/after tables
    **Context:** y06r landed `8eb935bb` with the author’s 20/10 sentence. The coordinator recounted all 30 cells before the landing chore and recorded 16/14 in the ledger, ACTIVE, CONTEXT and the bead notes, but the CHANGELOG correction was not made.
    **Issue:** the released account contradicts the measured population.
    **Expected:** the entry states 16 fallback cells changed and 14 fact-line cells byte-identical; every other population claim unchanged; documentation-only correction; docs audit and the relevant self-checks green.
    **Workaround:** read the coordinator’s 16/14 recount in the y06r bead notes and CONTEXT.
    **Bead:** `beadloom-jtf4` (filed by the coordinator on 2026-11-22 from d5i5 pass 4; S4 regression, before `d5i5` pass 5; `d5i5` and `7bi4` depend on it; wave 1 of 1 by `waves` at `2822a968`, claimed and launched 2026-11-22; landed `9e99152b` and closed the same day (two population sentences corrected: 30 cells, all 16 fallback cells held the old sentence and changed, the 14 fact-line cells byte-identical; no other release-note claim changed; documentation-only, no attestation); green in a clean room over 1 file (230 documentation self-checks passed, 6 skipped), the fresh gate worktree at `9e99152b` `ci` rc 0 and nine parts 17 773 passed, 150 skipped, 12 xfailed, 0 failed (self_check+release 527.11 s); no outside findings. DEVIATION: the agent’s commit was not path-limited and captured `.beads/issues.jsonl` beside CHANGELOG, so the commit’s export holds the slot; no amend/reset was made, and the coordinator lands the released slot in the following export)
    **measured_on:** 2026-11-22 9.0.0 (`05bb5648` by the coordinator; `9e99152b` by the tech-writer and verified by the coordinator in CHANGELOG)

    **Closed 2026-12-16.** Verified in `beadloom-jtf4` at `9e99152b`.

531. [2026-11-22] [MEDIUM] Gemfile heredoc and POM CDATA text become dependency declarations

    **Severity:** medium (false dependency names produce a false user-visible Tests line and a false OK; the renderer part is a measured regression of S4 work against `940715cc`, which puts the shared-reader fix inside the frozen slice)
    **Command:** fresh fixtures under `/tmp/bdl083-d5i5-classify-20261122-01`: current `05bb5648` over the Gemfile heredoc gives doctor `[ok] … rspec` and refresh `- **Tests:** rspec`; base `940715cc` gives the same doctor OK but only the no-facts fallback. Current POM CDATA gives doctor `[ok] … testng` and `- **Tests:** junit, testng`; base gives the same doctor OK and no Tests line. Full outputs in `claim-results.json`
    **Context:** the manifest readers match declaration syntax inside literal text. The base doctor already confirmed these names, while S4’s renderer began exposing them as fact lines. One root reader feeds both surfaces, so the fix covers the pre-existing doctor half with the S4 renderer regression.
    **Issue:** heredoc and CDATA contents are data, not Gemfile or POM declarations.
    **Expected:** heredoc and CDATA text contributes no dependency names; declared names, the renderer and doctor read one result; red first on the two measured fixtures; a dated before/after population over the measured Gemfile and POM shapes with doctor and CLAUDE.md rows side by side; every unaffected declaration byte-identical; doctor and agent-prime SPECs; CHANGELOG Fixed line.
    **Workaround:** do not place declaration-shaped text in heredocs or CDATA, and remove a Tests claim that only such text supports.
    **Bead:** `beadloom-7kn9` (filed by the coordinator on 2026-11-22 from d5i5 pass 4; S4 regression, before `d5i5` pass 5; `d5i5` and `7bi4` depend on it; wave 1 of 2 by `waves` at `05bb5648`, claimed and launched 2026-11-22; landed `2822a968` and closed the same day (7 files: `_gemfile_names` removes heredoc bodies and terminators while preserving opening lines, `_pom_names` removes CDATA before matching; the existing shared `declared_dependency_names` remains the one source for doctor and the renderer; two reader tests and two scenarios red first; all 6 measured rows changed, the real rails and junit declarations unchanged; doctor now warns over an unrefreshed phantom claim and the refreshed renderer emits no rspec and junit alone; doctor and agent-prime SPECs, CHANGELOG); green in a clean room over 7 files (14 targeted tests), the fresh gate worktree at `2822a968` `ci` rc 0 and nine parts 17 773 passed, 150 skipped, 12 xfailed, 0 failed (self_check+release 529.59 s); no outside findings; four calls in CONTEXT)
    **measured_on:** 2026-11-22 9.0.0 (`05bb5648` and `940715cc` by the coordinator before filing; `ccf1f2b0` before and `2822a968` after by the dev agent; `2822a968` by the coordinator: rspec and testng claims WARN, the refreshed Gemfile has no Tests line and POM has junit alone)

    **Closed 2026-12-16.** Verified in `beadloom-7kn9` at `2822a968`.

506. [2026-10-27] [MEDIUM] doctor's test-framework sub-check reads OK for a claim naming any declared dependency

    **Severity:** medium (a false verdict, measured: `**Tests:** click` reads `[ok]` over a project declaring click; the owner's rule, ruled on 2026-10-27 as question 10)
    **Command:** `beadloom doctor` over a `pyproject.toml` declaring `click` and a CLAUDE.md claiming `**Tests:** click` — measured by `beadloom-geso` as its judgement call 3 (#473, landed `d22c1517` on 2026-10-26): `[ok]`
    **Context:** since #473 a declared test-framework name is any dependency in any group of the seven manifests — no list of known frameworks — so a claim naming any declared dependency reads OK. The CLAUDE.md renderer decides its `**Tests:**` line by names since #476, so a list of known test tools exists on one surface and not on the other.
    **Issue:** doctor confirms a test framework the project does not have.
    **Expected:** one list of known test tools written once and read by the renderer and by doctor, enumerated in the agent-prime SPEC; a claim naming a declared tool on the list reads OK; a declared tool not on the list reads INFO `<name> is declared; Beadloom does not know it as a test framework — not verified` (wording the dev's call, user-visible); an undeclared tool keeps #473's row; red first with the measured manifest; a population table over the seven manifests and the four claim shapes (known declared, unknown declared, undeclared, no claim) before and after, dated with the `measured by` suffix; this repository's doctor byte-identical; the doctor SPEC and the agent-prime SPEC where they describe the sub-check and the Tests line; CHANGELOG Fixed line.
    **Workaround:** claim only a real test framework.
    **Bead:** `beadloom-7dsh` (filed by the coordinator on 2026-10-27 from the owner's ruling on question 10; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 at `2964a069`, claimed 2026-10-28; landed `b6ef3ec0` on 2026-10-28 by the dev agent alone on the tree: `KNOWN_TEST_TOOLS` (26 names over Python, JavaScript, Rust, Go, Ruby and the JVM) in `onboarding/scanner/known_test_tools.py`, read by the renderer's tests line and by doctor's sub-check, enumerated in the agent-prime SPEC with a unit test holding the SPEC table and the code together; a declared name not on the list reads `[info] Test framework claim '<claim>' names <names>, which this project declares and Beadloom does not know as a test framework — not verified.` (the dev's wording); the OK row names only the known declared names; the renderer names every declared known framework with its plugins; 7 scenarios, 31 integration and 31 unit tests, 14 red first; this repository's doctor row and composed CLAUDE.md byte-identical by `cmp`; `fn16`'s scenario 3 now expects the INFO row for `real`; room 17 192 passed over 15 files, gate worktree 17 233 passed, 0 failed; closed)
    **measured_on:** 2026-10-26 9.0.0 (`d22c1517`), 2026-10-28 (`b6ef3ec0`)

    **Closed 2026-12-16.** Verified in `beadloom-7dsh` at `b6ef3ec0`.

503. [2026-10-27] [MEDIUM] the version Beadloom reports from a `pyproject.toml` is the raw text, while the build normalises it by PEP 440 or fails on an invalid one

    **Severity:** medium (false numbers: the CLAUDE.md `**Current version:**` line and doctor's comparison carry a spelling the published package never has, or a fragment no build produces; the owner's rule)
    **Command:** `detect_project_version(root)` under a hatch `path`, measured by `beadloom-9uia` (dev, #500) as F2 and F3 on 2026-10-27 at `65c1230c` with hatchling 1.32.4's own code beside it (`scratchpad/9uia/findings.py`): over `__version__ = "1.0.0-rc1"` hatch builds `1.0.0rc1` and Beadloom reports `1.0.0-rc1`, before and after #500; over `__version__ = """1.0.0"""` hatch's pattern matches `"` and the build fails with `InvalidVersion`, Beadloom reported `1.0.0` before #500 and `"` after it, rendered as `- **Current version:** "`
    **Context:** hatch passes the matched text through `packaging.version.Version` and setuptools normalises a static or dynamic version the same way; Beadloom reports the text it read (#479, #495, #497, #500 each kept it verbatim). `packaging` is not a declared dependency of Beadloom; PEP 440's appendix publishes the canonical regex and the normalisation rules. F3 is also a regression of #500, from one unbuildable number to another.
    **Issue:** a version with a pre-release, post-release, local or `v` spelling, or an invalid one, is reported as written, not as built.
    **Expected:** every version Beadloom reads from a `pyproject.toml` (the static `[project] version`, a hatch `path`, a setuptools `attr`) is reported in PEP 440 normal form as the build reports it, and a text PEP 440 does not accept is named through #495's row (dynamic) or #479's static reading with a reason that says so (wording the dev's call, user-visible), never rendered; `package.json` and `Cargo.toml` untouched; red first with the two measured modules; a population table over PEP 440 shapes (pre-release spellings, post, dev, local, a leading `v`, whitespace, an epoch, upper-case `RC`, a dangling `-`, a triple-quoted literal under hatch and under setuptools, a non-version text) with hatch's and setuptools' own results beside each, the doctor row and the CLAUDE.md line before and after, dated with the `measured by` suffix, before measured against `65c1230c`'s src; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; the doctor SPEC item 1 and the agent-prime SPEC where they describe the version read; CHANGELOG Fixed line. Owner question 21: the PEP's regex and rules in-house (the coordinator's assumption, no new dependency), or `packaging` declared as a dependency — the same visible result either way, so the bead is not held for the answer.
    **Workaround:** write the version in its PEP 440 normal form.
    **Bead:** `beadloom-uhbd` (filed by the coordinator on 2026-10-27 from `9uia`'s F2 and F3; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; the owner ruled on 2026-10-27, question 21: `packaging` declared as a dependency and `packaging.version.Version` used — the code hatch and setuptools use — not an in-house PEP 440 copy; wave 1 by `waves` over the six remaining members at `e09b704b` after `ihbb` closed, claimed and launched 2026-10-28; landed `4af34c56` (14 files) and `34792412` (two READMEs reworded after the first commit's gate read `1.0.0` and `PEP 440` in their sentences as stale facts — the `docs-audit` leg) on 2026-10-28 by the dev agent alone on the tree: every `pyproject.toml` version — static, hatch `path`, setuptools `attr`, `[tool.poetry]` — reported in PEP 440 normal form through `packaging.version.Version`, `packaging>=24.2` declared (hatchling's own floor; `uv.lock` gained the two `packaging` lines and nothing else); a text PEP 440 refuses named through #479's static row or #495's dynamic row with the reason ``the version `<text>` … is not a PEP 440 version``, never rendered, and it stops the reading order; doctor's claim read in full (`[vV]?\d\S*`, not only `X.Y.Z`) and matched against the normal form in any spelling; `package.json` and `Cargo.toml` untouched and guarded; 91 tests (59 unit, 26 integration, 6 scenarios) red first — `55 failed, 36 passed` against HEAD's source with a pass-through stub; 59 shapes in a population table with hatchling's, setuptools' and poetry-core's own results beside each, 52 changed; this repository's doctor, prime and `setup-rules --refresh --dry-run` byte-identical; release harness 22 of 22 on a wheel built from the tree; green in a clean room over 14 files (17 344 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `34792412` `ci` rc 0 with `beadloom-uhbd owns no finding` and nine parts 17 385 passed, 150 skipped, 12 xfailed, 0 failed; closed 2026-10-28; fourteen calls in CONTEXT; findings F1 and F2 filed as #522 and #523, F3 is owner question 22 (rule first, not blocking): hatchling 1.32.4 normalises the version in its file names and `.dist-info` but keeps the written text in `METADATA`'s `Version:` field (`original_version`, `metadata/spec.py`), while setuptools and poetry-core normalise `METADATA` too — so under hatch `1.0.0-rc1` builds a wheel named `1.0.0rc1` with METADATA `1.0.0-rc1`; the owner confirms the normal form as the reading of `as the build reports it` under hatch, or asks for hatch's METADATA text)
    **measured_on:** 2026-10-27 9.0.0 (`65c1230c`), 2026-10-28 (`34792412`, the dev agent)

    **Closed 2026-12-16.** Verified in `beadloom-uhbd` at `4af34c56`, `34792412`.

502. [2026-10-27] [MEDIUM] under a hatch `source = "code"` Beadloom reads the first `__version__` statically, while hatch executes the module

    **Severity:** medium (a false number: over a module hatch executes, the first literal is the build's version only by coincidence, and the number reaches doctor's version row and the CLAUDE.md `**Current version:**` line; the owner's rule)
    **Command:** `detect_project_version(root)` over a `pyproject.toml` with `dynamic = ["version"]` and `[tool.hatch.version]` / `source = "code"` / `path = "src/app/__init__.py"`, the module holding `__version__ = "1.0.0"` then `__version__ = "2.0.0"`, measured by `beadloom-9uia` (dev, #500) as F1 on 2026-10-27 at `65c1230c` with hatchling 1.32.4's own `CodeSource` beside it (`scratchpad/9uia/findings.py`): hatch builds `2.0.0`, Beadloom reports `1.0.0` before and after #500
    **Context:** hatch's `source = "code"` executes the module and reads the `__version__` (or the `expression`) it leaves, so the version may be computed, reassigned or imported. #500's call 6 kept the pre-#500 reading (the first `__version__` string literal) for a `source` other than `regex`. Beadloom does not execute project code, so the honest reading is none.
    **Issue:** a project whose version hatch computes gets a literal Beadloom found in the file.
    **Expected:** a `[tool.hatch.version]` with `source = "code"` is named through #495's row with a reason that says hatch executes the module and Beadloom does not (wording the dev's call, user-visible); the same for any other `source` Beadloom does not follow (`env`, `vcs`, a plugin), with or without a `path`, checked against what #495's no-pointer reason already says for them; `source = "regex"`, an empty `source` and a setuptools `attr` unchanged byte for byte; red first with the measured module; a population table over the `source` values with hatch's own result beside each, the doctor row and the CLAUDE.md line before and after, dated with the `measured by` suffix, before measured against `65c1230c`'s src; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; the doctor SPEC item 1 and the agent-prime SPEC where they describe the hatch path; CHANGELOG Fixed line.
    **Workaround:** none; the number is wrong whenever the module computes.
    **Bead:** `beadloom-58j7` (filed by the coordinator on 2026-10-27 from `9uia`'s F1; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 at `65c1230c`, claimed 2026-10-27; landed `b657d60d` by the first dev agent (a hatch `source` other than `regex` named, not read — `[tool.hatch.version] sets source "code", which executes the module for its version, and Beadloom does not execute project code`, one wording per source; an empty source named as refused by hatch; #495's no-pointer reason replaced for a hatch table naming a non-regex source; 39 tests red first; population 23 rows, 16 changed, hatchling's own result beside each), the agent stopped by the owner's pause during the gate parts; verified by a second dev agent on 2026-10-27 (RED re-proved against `65c1230c`'s src: 23 failed, 16 guards; the population byte-identical; twelve calls judged, call 9's count corrected from four pre-existing unformatted hunks to two; clean room green over 11 files, 17 104; gate worktree 17 145 passed in nine parts, `beadloom ci` rc 0; no fix commit needed), closed on `b657d60d`)
    **measured_on:** 2026-10-27 9.0.0 (`65c1230c`), 2026-10-27 (`b657d60d`)

    **Closed 2026-12-16.** Verified in `beadloom-58j7` at `b657d60d`.

501. [2026-10-27] [LOW] a bare setuptools `attr = "VERSION"` is looked up at `src/VERSION/__init__.py`, a path setuptools never reads

    **Severity:** low (the row is true of the two files it names and the verdict is `not verified`; the reason names a lookup setuptools never makes, so a project keeping `VERSION` in its root `__init__.py` gets the row instead of its version — owner question 20 asks whether a true row naming a lookup that cannot succeed is a false word, which would make it S4)
    **Command:** `beadloom doctor` over a `pyproject.toml` with `dynamic = ["version"]` and `[tool.setuptools.dynamic]` / `version = { attr = "VERSION" }`, measured by `beadloom-acev` (dev, #497) as F4 on 2026-10-27 at `fe5868d4` (population row `bare attr VERSION`): `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (neither src/VERSION/__init__.py nor VERSION/__init__.py exists) — not verified.`
    **Context:** setuptools' `read_attr` splits a bare `attr` into module `__init__` and the attribute, so it reads the package directory's `__init__.py` (under `src/` or the root) for `VERSION`. Beadloom's reader (#495, #497 kept the lookup as a deliberate call) takes the whole string as a module path and looks for `src/VERSION/__init__.py` or `VERSION/__init__.py`.
    **Issue:** the reason names two files setuptools would never read; the files setuptools reads are never looked at.
    **Expected:** a bare `attr` looked up as setuptools does — the root or `src/` `__init__.py` for the named attribute; red first with a root `__init__.py` holding `VERSION = "1.0.0"`; the reason for an absent root module names the files setuptools would read; a population row before and after, dated with the `measured by` suffix; the agent-prime SPEC where it names the two lookups; CHANGELOG line.
    **Workaround:** name the package in the `attr` (`app.VERSION`).
    **Bead:** `beadloom-ycv8` (filed by the coordinator on 2026-10-27 from `acev`'s F4; re-ranked S4 by the owner's ruling of 2026-10-27 (question 20: a true row naming a lookup setuptools never makes is a false description); P1, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; one more shape to measure first — for `attr = "app.about.VERSION"` setuptools reads `app/about.py` as well as `app/about/__init__.py`, while Beadloom answers `neither … exists` over an existing `about.py` (#497 call 8), the same class; wave 1 by `waves beadloom-ycv8` at `8eb935bb` after `y06r` closed, alone; re-measured by the coordinator at `8eb935bb` over `scratchpad/ycv8-f/bare1` and `about1`, claimed and launched 2026-10-28; landed `4aefb72c` on 2026-10-28 by the dev agent alone on the tree (12 files, +1195 −32: a new module `scanner/setuptools_attr.py` looks the `attr` module up as setuptools' `read_attr` / `_find_module` / `find_package_path` do — a bare `attr` names the module `__init__`, the path is the most specific `package-dir` mapping else `src/` when setuptools' discovery default applies else the root, `<path>.py` tried before `<path>/__init__.py` and only the first present read, an absent module named by setuptools' two candidates (`neither __init__.py nor __init__/__init__.py exists` for a bare `attr`), a path outside the project named by its first candidate; `project_facts.py` calls it; 73 tests, 43 red first over three new files and one import failure (unit reader cells 37, unit lookup 24, doctor integration 6, 6 scenarios); the population table 37 cells (a bare `attr`, `app.VERSION`, `app.about.VERSION`, `package-dir` in its four spellings, `packages` / `py-modules` / `find`) against setuptools 84.2.1's own `read_attr` and `prepare_metadata_for_build_wheel`, at `5d55efbc` before and `4aefb72c` after: 12 of 37 cells gave setuptools' number (or none where setuptools fails) before and 36 of 37 after, 32 cells changed and 5 byte-identical, 7 before-cells a false number or a false OK, the one cell left differing the `../outside` path #495 call 9 refuses — recounted row by row by the coordinator from `scratchpad/ycv8/pop/compact.txt`, and the hand-off's numbers hold; this repository's `prime` and `setup-rules --refresh --dry-run` byte-identical, `doctor` and `config-check` identical once the instrument path is normalised; the doctor SPEC rule, paragraph and 22-row table, the agent-prime SPEC paragraph, the onboarding README, one CHANGELOG `Fixed` line; two pairs attested after the last edit; `docs audit` 107 verified mentions); green in a clean room over 12 files (17 728 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `4aefb72c` `ci` rc 0 with `beadloom-ycv8 owns no finding`, nine parts 17 769 passed, 150 skipped, 12 xfailed, 0 failed (self_check + release 490 s); closed 2026-10-28; fifteen calls in CONTEXT; F1 (a manifest setuptools refuses still gives a version) folded into #481 by ruling 11; F2 (a silent `python -m` run) → #530)
    **measured_on:** 2026-10-27 9.0.0 (`fe5868d4`), 2026-10-28 (`8eb935bb` by the coordinator over `scratchpad/ycv8-f/bare1` and `about1`: `neither … exists`; `5d55efbc` before and `4aefb72c` after by the dev agent over 37 cells against setuptools 84.2.1; `4aefb72c` by the coordinator over `bare1` and `about1`: `[ok] Version claim matches: 1.0.0`)

    **Closed 2026-12-16.** Verified in `beadloom-ycv8` at `4aefb72c`.

500. [2026-10-27] [MEDIUM] under a hatch `path` the dynamic version reader reads the module by Beadloom's rule, not hatch's default pattern

    **Severity:** medium (three false numbers: the version hatch builds and the version Beadloom reports differ, or Beadloom reports a version hatch cannot build, and the number reaches doctor's version row and the CLAUDE.md `**Current version:**` line; the owner's rule)
    **Command:** `detect_project_version(root)` and `beadloom doctor` over a `pyproject.toml` with `dynamic = ["version"]` and `[tool.hatch.version]` / `path = "src/app/__init__.py"`, measured by `beadloom-acev` (dev, #497) as F1–F3 on 2026-10-27 on `75b6d3cd`'s src and on the tree at `fe5868d4`: over `VERSION = "1.0.0"` then `__version__ = "9.9.9"` the version is `9.9.9` and doctor reads `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 9.9.9` while hatch builds `1.0.0` (population row `hatch, both names, either order`); over `__version__ = "v1.0.0"` the version is `v1.0.0` while hatch builds `1.0.0`; over `__version__: str = "1.0.0"` or an indented assignment the version is `1.0.0` while hatch's pattern matches nothing and the build fails
    **Context:** hatchling 1.32.4's `DEFAULT_PATTERN` (`hatchling/version/core.py`, read by `acev`) is `(?i)^(__version__|VERSION) *= *(['"])v?(?P<version>.+?)\2`, applied with `re.search` and MULTILINE: either name, case-insensitive, the first in file order, an optional `v` stripped, no annotation, no indentation. Beadloom's hatch `path` reader (#495, unchanged by #497 — its call 6 kept `__version__` only) reads the first `__version__` assignment, keeps a `v` prefix and accepts an annotation or indentation. #498 had carried hatch's `VERSION =` as a source named and not followed; `acev` measured it as a false number, so that shape moves here and #498 keeps the custom `pattern`, pdm, flit and setuptools `file:` (owner question 19 confirms the move). Entry 497's Expected said hatch's default reads `__version__`; it reads `VERSION` too — the coordinator's imprecision, corrected in that entry.
    **Issue:** a project whose hatch build reads one number gets another from doctor and CLAUDE.md, or gets a number its build cannot produce.
    **Expected:** under a hatch `path` the module is read as hatch's default pattern reads it — either name, case-insensitive, the first in file order, `v` stripped, only an unannotated unindented assignment at column 0 with a quoted literal — and a module the pattern matches nowhere is named through #495's row with a reason that says so (its wording proposed by the dev and recorded as a user-visible call for the owner to confirm, like every wording of this chain); a setuptools `attr` keeps #497's reading (the named attribute, an annotation allowed, a chain read); red first with the three measured modules; a population table over the hatch shapes (both names in either order, a `v` prefix, an annotation, indentation, a lower-case `version =`; a custom `pattern` left to #498) with the doctor row and the CLAUDE.md line before and after, dated with the `measured by` suffix, before measured against `fe5868d4`'s src; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; the doctor SPEC item 1 and the agent-prime SPEC where they describe the hatch path; CHANGELOG Fixed line.
    **Workaround:** keep one unannotated `__version__ = "<version>"` at column 0 as the module's only version assignment, with no `v` prefix.
    **Bead:** `beadloom-9uia` (filed by the coordinator on 2026-10-27 from `acev`'s F1–F3; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; the no-match wording a user-visible call for the owner to confirm; wave shape by `waves`; wave 1 of the four at `fe5868d4`, claimed 2026-10-27; landed `65c1230c` — a hatch `path` read as hatchling 1.32.4's `DEFAULT_PATTERN` reads it (either name in any case, first in file order, `v` or `V` stripped, column 0, spaces only, a quoted literal of at least one character), a module it matches nowhere named `no line of <path> matches hatch's default version pattern`, a non-empty custom `pattern` named, a `source` other than `regex` left as it was (→ #502), the byte-order mark kept as hatch keeps it (#479's expectation flipped), a setuptools `attr` byte-identical; 53 tests red first, 19 existing updated; population 42 rows, 27 changed, hatch's own result beside each; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; gate worktree 17 106 passed in nine parts, `beadloom ci` rc 0)
    **measured_on:** 2026-10-27 9.0.0 (`75b6d3cd`'s src, `fe5868d4`), 2026-10-27 (`65c1230c`)

    **Closed 2026-12-16.** Verified in `beadloom-9uia` at `65c1230c`.

497. [2026-10-27] [MEDIUM] the dynamic version reader reads `__version__` whatever attribute the setuptools `attr:` names

    **Severity:** medium (a false number: the version reaches doctor's version row and the CLAUDE.md `**Current version:**` line, so a claim of `1.0.0` is reported as drift against `9.9.9`, a number the manifest never declared, and a claim of `9.9.9` as a match; the owner's rule)
    **Command:** `detect_project_version(root)` over a `pyproject.toml` with `dynamic = ["version"]`, `[tool.setuptools.dynamic]` / `version = { attr = "app.VERSION" }` and `src/app/__init__.py` holding `__version__ = "9.9.9"` and `VERSION = "1.0.0"`, measured by `beadloom-eeje` (dev, #495) as F1 on 2026-10-27 on `38d1abcf`'s src and on the tree with its change applied (landed `75b6d3cd`): `9.9.9` both times
    **Context:** `_dynamic_python_version` (`src/beadloom/onboarding/scanner/project_facts.py`) resolves the `attr:`'s module path and reads the module's first `__version__` assignment; the attribute's name is never compared. Closed entry 57 (BDL-027) is where the dynamic reader was added; #479 and #495 made it name what it could not read or follow.
    **Issue:** the project declares its version in `VERSION`, and Beadloom reports `__version__`.
    **Expected:** the attribute the `attr:` names is the one read — its last dotted component — and a module whose attribute is absent is named through #495's row (`<path> assigns no VERSION`); hatch's `path` keeps reading `__version__` (hatch's own default; a hatch `pattern` stays unfollowed and named, #498) — hatch's default reads `VERSION` too, the coordinator's imprecision, corrected 2026-10-27 at the `acev` landing (#500); red first with the measured module; a population table over attribute names (`__version__`, `VERSION`, `version`, a dotted attr into a submodule, an attr whose name is absent, both names present in either order) with the doctor row and the CLAUDE.md line before and after, dated with the `measured by` suffix, before measured against `75b6d3cd`'s src; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; the doctor SPEC item 1 and the agent-prime SPEC where they describe the dynamic reader; CHANGELOG Fixed line.
    **Workaround:** name `__version__` in the `attr:`.
    **Bead:** `beadloom-acev` (filed by the coordinator on 2026-10-27 from `eeje`'s F1; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 of the four at `75b6d3cd`, claimed 2026-10-27; landed `fe5868d4` — the `attr`'s last dotted component is the attribute read, #495's three reasons name it (`<path> assigns no <attr>`, `<attr> in <path> is not a string literal`, `<attr> in <path> is an empty string`, byte-identical when the attribute is `__version__`), a chained assignment read under a setuptools `attr` as setuptools' `StaticModule` reads it, a hatch `path` unchanged; 36 tests red first; population 35 rows, 23 changed; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; gate worktree 17 054 passed in nine parts, `beadloom ci` rc 0)
    **measured_on:** 2026-10-27 9.0.0 (`38d1abcf`'s src, `75b6d3cd`), 2026-10-27 (`fe5868d4`)

    **Closed 2026-12-16.** Verified in `beadloom-acev` at `fe5868d4`.

496. [2026-10-27] [LOW] a `Cargo.toml` inheriting its version from the workspace is reported as `could not read … (version is not a string)`

    **Severity:** low (the verdict is INFO, not verified, and the reason names the shape it met; ranked S5 by the coordinator pending owner question 18 — whether `could not read Cargo.toml` over a file that was read, with a value of the wrong type, is a false word, in which case S4 before `d5i5` pass 4)
    **Command:** `beadloom doctor` over a `Cargo.toml` with `version = { workspace = true }` or `version.workspace = true` under `[package]`, with `**Current version:** 1.0.0` in CLAUDE.md, measured by `beadloom-k33s` (dev, #479) as F2 on 2026-10-27 at `177ef466` (population-table rows `Cargo: version = { workspace = true }` and `Cargo: version.workspace = true`): `[info] CLAUDE.md claims version 1.0.0; Beadloom could not read Cargo.toml (version is not a string) — not verified.`; before #479 both read `this project declares none …`
    **Context:** #479 gave the version reader one walk and the reason `version is not a string` for a number, a float, a table and null (its call 3). Cargo declares an inherited version as a table whose value lives in `[workspace.package]` of the same file or of the workspace root's `Cargo.toml`; the reader stops at the table.
    **Issue:** a Rust workspace member declares its version through the workspace, and the row says the version is not a string.
    **Expected:** the version read from `[workspace.package].version` when `[package].version` inherits it, in the same file and in a workspace root above the package (the walk bounded to the project root); when that table is absent or not read, a row naming the inheritance Beadloom did not follow, not `is not a string`; red first with the two measured manifests; a population table over the inheritance shapes (same file, parent file, absent table, workspace version not a string); the CLAUDE.md `**Current version:**` line the same way; the doctor SPEC and the agent-prime SPEC where they list the reasons; CHANGELOG line.
    **Workaround:** write the version into `[package]` directly.
    **Bead:** `beadloom-ihbb` (filed by the coordinator on 2026-10-27 from `k33s`'s F2; S5, dev; re-ranked S4 by the owner's ruling of 2026-10-27 (question 18: `could not read` over a file that was read is a false word); P1, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 at `661e2a4a` after `gy2n` closed; claimed and launched 2026-10-28; landed `e09b704b` on 2026-10-28 by the dev agent alone on the tree (12 files: the inheritance followed to `[workspace.package].version` in the same file — the project root's `Cargo.toml` is the only one read, so the bound is that file; an unfollowed inheritance named at INFO with three reasons — no table found, the table declares no version, its version not a string; `InheritedVersion` beside `UnfollowedVersion`; the CLAUDE.md line renders the followed version; verdict levels and exit codes unchanged; 40 tests and 5 scenarios red first; 16 shapes in a population table, 10 changed; this repository's doctor, prime and refresh byte-identical); green in a clean room over 12 files (17 253 passed, 0 failed), the gate worktree at `e09b704b` `ci` rc 0 with `beadloom-ihbb owns no finding` and nine parts 17 294 passed, 150 skipped, 12 xfailed, 0 failed; closed 2026-10-28; thirteen calls in CONTEXT; findings F1 and F3 filed as #520 and #521, F2 is #448)
    **measured_on:** 2026-10-27 9.0.0 (`177ef466`), 2026-10-28 (`e09b704b`, the dev agent)

    **Closed 2026-12-16.** Verified in `beadloom-ihbb` at `e09b704b`.

495. [2026-10-27] [MEDIUM] the version row reads `this project declares none` over a `pyproject.toml` that declares a dynamic version Beadloom does not follow

    **Severity:** medium (a false word in a doctor INFO row — `this project declares none in pyproject.toml, package.json or Cargo.toml` over a manifest that declares `dynamic = ["version"]`; the owner's rule; the class of #479 one step further: #479 named a manifest not read, a dynamic declaration not followed still falls into the declares-none row)
    **Command:** `beadloom doctor` over a `pyproject.toml` with `dynamic = ["version"]` and `[tool.hatch.version]` / `path = "src/app/__init__.py"` naming a file that does not exist, and over the same with the module holding `__version__ = 1`, with `**Current version:** 1.0.0` in CLAUDE.md, measured by `beadloom-k33s` (dev, #479) as F1 on 2026-10-27 at `177ef466` with its population script (rows `hatch: file absent` and `hatch: __version__ = 1`): `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`, before and after #479 alike. By reading the code, not measured: `dynamic = ["version"]` with no `[tool.hatch.version]` and no `[tool.setuptools.dynamic]` table (setuptools-scm, flit, pdm) reads the same row.
    **Context:** `_dynamic_python_version` (`src/beadloom/onboarding/scanner/project_facts.py`) follows a hatch `path` and a setuptools `attr:` to a module (this line first said `attr:`/`file:`; `eeje` measured `file:` as never followed — the coordinator's error, corrected 2026-10-27) and reads a string-literal `__version__`; every other outcome is the answer for a manifest that declares no version. #479's call 5 recorded `a __version__ that is no string literal still declares none` as a judgement; this entry revisits it. Closed entry 57 (BDL-027) is where the dynamic reader was added.
    **Issue:** the project declares its version — dynamically — and the row says it declares none.
    **Expected:** the version row tells three cases apart and names each: a manifest read that declares no version (the old row, byte-identical), a manifest not read (#479's row, byte-identical), and a dynamic version declared and not followed — a new row naming the manifest, the backend or the module path and the reason (the module missing, `__version__` not a string literal, no table Beadloom follows); the CLAUDE.md `**Current version:**` line renders nothing in that case (#183); red first with the measured hatch fixtures; a population table over the dynamic shapes (hatch path missing / not a string literal / no `__version__` line; setuptools `attr:` and `file:` the same; `dynamic` with no table; pdm, flit and setuptools-scm manifests), the doctor row and the CLAUDE.md line before and after, dated with the `measured by` suffix; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; the doctor SPEC item 1 and the agent-prime SPEC where they describe the version reader; CHANGELOG Fixed line.
    **Workaround:** write the version into `[project]` as a string.
    **Bead:** `beadloom-eeje` (filed by the coordinator on 2026-10-27 from `k33s`'s F1; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 of the four at `177ef466`, claimed 2026-10-27; landed `75b6d3cd` — a dynamic version declared and not followed is carried by the new `UnfollowedVersion(manifest, reason)` from `unfollowed_dynamic_version(root)` and doctor's row reads `CLAUDE.md claims version <claim>; pyproject.toml declares a dynamic version Beadloom did not follow (<reason>) — not verified.`, seven reasons, the two older rows byte-identical; the module read for its first `__version__` assignment, an annotation allowed, only a string literal a version (#479's call 5 revisited; its agent-prime SPEC sentence replaced); a population of 38 rows, 28 changed; 55 tests; three pairs attested after the last code edit; 17 018 passed in nine parts in the gate worktree; closed 2026-10-27; seventeen judgement calls in CONTEXT; its F1 is #497, F2 and F3 #498, F4 #499, F5 a shape of #487)
    **measured_on:** 2026-10-27 9.0.0 (`177ef466`), 2026-10-27 (`75b6d3cd`)

    **Closed 2026-12-16.** Verified in `beadloom-eeje` at `75b6d3cd`.

491. [2026-10-27] [MEDIUM] the project layer's README-pair paragraph says the flow documents are English set by `language: en` in a `flow.yml` that carries no `language:` key

    **Severity:** medium (a false word in the file an agent treats as authoritative: hand-written prose of this repository's project layer, composed into `.claude/CLAUDE.md`, names a setting its `flow.yml` does not hold — the sentence #489 removed from the rendered region; S4 under the owner's rule; rule first on the direction of the fix)
    **Command:** `git grep -n 'set by `language:'` at `2d718aa6`, run by `beadloom-byad` (dev, #489) on 2026-10-27: `.beadloom/flow/claude/CLAUDE.md:78` (`— PRD, RFC, CONTEXT, PLAN, ACTIVE, BRIEF are English, set by `language: en` in`), composed into `.claude/CLAUDE.md` line 524; the other hits are the tracker export and CHANGELOG; this repository's `.beadloom/flow.yml` has no `language:` key (measured by `beadloom-byad`, confirmed by the coordinator at `2d718aa6`)
    **Context:** #489 made the rendered `doc-language` region state the source of the language it renders (over this repository: `Beadloom's default: `.beadloom/flow.yml` sets no `language:` tag.`). The README-pair paragraph of the project layer (BDL-069) was written by hand while the region said `set by `language: en``, and restates that claim outside every auto-region, where `setup-rules --refresh` does not reach.
    **Issue:** one composed file now says in §3 that `flow.yml` sets no `language:` tag and in its project layer that the language is set by `language: en` in that file.
    **Expected:** rule first, the owner's word (question 17): (a) the project-layer sentence reworded to name the default and the key-less `flow.yml`, agreeing with the §3 sentence #489 renders; or (b) `language: en` written into this repository's `flow.yml`, after which both sentences read `set by `language: en`` and both are true; then the composed `.claude/CLAUDE.md` and every other adapter regenerated by the shipped command, quoted before and after, dated, with the `measured by` suffix, every other line byte-identical; `git grep` for the shape after: zero hits outside the tracker export and CHANGELOG; no CHANGELOG line (the project layer and `flow.yml` are this repository's own, never distributed)
    **Workaround:** read §3, not the project-layer paragraph, for where the language came from.
    **Bead:** `beadloom-dx3h` (filed by the coordinator on 2026-10-27 from `byad`'s F1; S4, rule first — owner question 17; dev; `d5i5` and `7bi4` depend on it; wave 1 by priority in `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-y06r beadloom-dx3h` at `2d718aa6`, left unclaimed while blocked on the owner's word; the other five re-derived without it: the same order; question 17 ruled (a) by the owner on 2026-10-27: the project-layer sentence reworded, no key written; unblocked; CORRECTION 2026-10-28 by the coordinator from the `dx3h` dev agent's F2: the Command line's claim that the other hits are only the tracker export and CHANGELOG was false at `2d718aa6` — `git grep` there also hits `src/beadloom/onboarding/scanner/claude_md.py`, the agent-prime SPEC, the onboarding README, a feature file and a unit test, the renderer's true sentence for a `flow.yml` that sets a tag and its history; the coordinator's error in recording `byad`'s F1; the expected after-state is the two CLAUDE.md hits gone and those hits kept; wave 1 at `b6ef3ec0`, claimed 2026-10-28; the dev agent stopped before committing because the regeneration also rewrites `flow-manifest.json` with one foreign line (#515) — ruled option A by the coordinator: the three files committed as the shipped command produces them, the foreign line named in the commit body; landed `8abfe4d7` on 2026-10-28 by the dev agent alone on the tree, prose only: the sentence now reads `… are English, which is Beadloom's default: this repository's `.beadloom/flow.yml` sets no `language:` tag — and the two rules are about different files.` (the dev's wording, `tag` as in §3), `.claude/CLAUDE.md` and `.beadloom/flow-manifest.json` regenerated by `setup-agentic-flow` and `setup-rules --refresh`, three files +8 −8; the two CLAUDE.md hits gone, the renderer's hits kept; doctor byte-identical by `cmp`, `config-check` rc 0; no CHANGELOG line, `flow.yml` untouched, nothing attested; room 17 192 passed over 3 files, gate worktree 17 233 passed, 0 failed; closed)
    **measured_on:** 2026-10-27 9.0.0 (`2d718aa6`), 2026-10-28 (`8abfe4d7`)

    **Closed 2026-12-16.** Verified in `beadloom-dx3h` at `8abfe4d7`.

490. [2026-10-27] [LOW] the Python STACK overlay states `uv`, `ruff (lint + format)` and `mypy --strict` as fixed text for every Python project, and this repository's composed `templates.md` now disagrees with its CLAUDE.md §0.1

    **Severity:** low, rule first (whether a prescription of the shipped flow counts as a statement about the project is the owner's call; if it does, S4: the overlay's `ruff (lint + format)` is false for this repository, where `ruff format --check` would reformat 540 files, and `.claude/CLAUDE.md` §0.1 reads `ruff (lint)` since `4ddb5944`)
    **Command:** `src/beadloom/onboarding/templates/commands/stack/python/templates.md.txt` lines 9–18 at `0b30d7f9`, composed into `.claude/commands/templates.md` lines 428–437: `- **Language:** Python 3.10+`, `- **Package manager:** uv`, `- **Framework:** pytest + pytest-cov`, `- **Linter:** ruff (lint + format)`, `- **Typing:** mypy --strict`; the review overlay says `mypy --strict` clean; `uv run ruff format --check src/ tests/` on this repository: `540 files would be reformatted, 1347 files already formatted` (measured by `beadloom-b0jl`, dev, #488, on 2026-10-27)
    **Context:** #136 (BDL-061 S3) moved these rows out of the core into `templates/commands/stack/<stack>/` so that the stack chooses them; inside a stack they are still fixed text, this repository's toolchain written for every Python project. #476 and #488 made the §0.1 lines of CLAUDE.md read the project's manifests and configuration, so one composed set now carries a read fact (`ruff (lint)`) and a prescribed one (`ruff (lint + format)`) for the same tool. 2026-10-27, the Explore role's axis (RFC Axes, `beadloom-w2dq`'s notes): the fact rows freeze at compose time in the commands and roles, which carry no auto-region, so the bead must give them a refresh path; the stack-neutral CORE composes Python tooling for every stack (`coordinator.md.txt` 66 and 411) — folded in under the same rule; `uv` has no reader.
    **Issue:** the overlay's rows are prescriptions of the flow written in the grammar of facts (`Framework:`, `Linter:`, `Typing:`); a Python project on pip, black and pyright is told its linter is ruff.
    **Expected:** rule first, the owner's word: (a) the rows are facts about the project, read through the same readers as §0.1 (declared tools, tool configuration) and dropped where the project declares nothing; or (b) they are the flow's prescriptions and say so in words, so the two sections of one composed set cannot disagree; then red first, the composed `templates.md` and the review overlay quoted before and after, dated, with the `measured by` suffix; the other stack overlays and the commands they compose swept for the same grammar, as a table; the agentic-flow-setup SPEC; CHANGELOG line.
    **Workaround:** a project fragment overriding the STACK section.
    **Bead:** `beadloom-w2dq` (filed by the coordinator on 2026-10-27 from `b0jl`'s F2; S5, rule first — owner question 16; rule (a) by the owner's ruling of 2026-10-27 (question 16): the rows are facts about the project, read through the same readers as §0.1 and dropped where the project declares nothing; re-ranked S4, P1, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; the `agentic-flow-setup` axis re-derived by the Explore role into the RFC before the dev bead runs; wave 1 by `waves` over the four remaining members at `cdb88665` after `v3os` closed, claimed and launched 2026-10-28; landed `bfb52924` on 2026-10-28 by the dev agent alone on the tree (36 files, +1384 −99: the facts live only in the carriers that refresh — the `stack-commands` auto-region of the composed core's Python overlay, rendered by `scanner/stack_commands.py` from `scanner/declared_tooling.py`, the one reader `_tool_lines` takes too, §0.1 byte-identical, re-rendered by `setup-rules --refresh` and read by `config-check` as `stale: stack-commands` (E3 measured: a fixture that came to declare pytest and ruff after composing drifted, refreshed and read `pytest / ruff check / # no type-check command… / beadloom ci`); uv read from a `uv.lock` or a `[tool.uv]` table, deciding only the `uv run ` prefix; the commands and roles carry no region and state no tool — templates.md's nine rows one pointer paragraph, the dev, test and review overlays pointers, the coordinator core stack-neutral, the JavaScript, TypeScript and Vue roles naming the project's `package.json` scripts as the source; five comment wordings name what Beadloom read and did not; eight fixtures composed before and after, every carrier × row in a table; this repository's composed files regenerated by `setup-agentic-flow` then `setup-rules --refresh` — the STACK region drops `(same check as CI)` and gains the rooms loop, `config-check` and `doctor` byte-identical by `cmp`; 216 new test cases red first — `102 failed, 155 passed` over HEAD's code — in two unit files, two features and a self-check; three existing tests adapted; the onboarding README, the flow-composer, agent-prime and agentic-flow-setup SPECs; CHANGELOG Fixed line; `docs audit` clean before the commit); green in a clean room over 36 files (17 595 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `bfb52924` `ci` rc 0 with `beadloom-w2dq owns no finding` and the `config-check` leg `[PASS]`, nine parts 17 636 passed, 150 skipped, 12 xfailed, 0 failed (self_check + release 489 s); closed 2026-10-28; twenty-four calls in CONTEXT; findings F1–F3 measured by the coordinator and filed as #525, F4 and F5 as #526 (rule first, owner question 23), F6 — `declared surface grew: 815 → 825` — is `7bi4`'s `--record-surface` step)
    **measured_on:** 2026-10-27 9.0.0 (`0b30d7f9`, `4ddb5944`), 2026-10-28 (`bfb52924`, the dev agent)

    **Closed 2026-12-16.** Verified in `beadloom-w2dq` at `bfb52924`.

489. [2026-10-27] [MEDIUM] the CLAUDE.md doc-language region says the language is set by `language: en` in a `flow.yml` that carries no `language:` key

    **Severity:** medium (a false word in the file an agent treats as authoritative: the region names a setting in `.beadloom/flow.yml` that the file does not hold, and names the file over a project that has none; S4 under the owner's rule)
    **Command:** `_render_doc_language_section` over a `flow.yml` with no `language:` key, and over a project with no `flow.yml`, run by `beadloom-b0jl` (dev, #488) on 2026-10-27 at `0b30d7f9`: both return the sentence ending `MUST be written in English — set by `language: en` in `.beadloom/flow.yml`.`; this repository's `.beadloom/flow.yml` has no `language:` key and its `.claude/CLAUDE.md` §3 carries that sentence
    **Context:** #136 (BDL-061 S3) made `language:` a `flow.yml` field and the sentence the `doc-language` auto-region "rendered from `language:`". When the key is absent the region renders the default and names it as the project's setting. The class of #183, #487 and #488: a fact rendered that the project never stated.
    **Issue:** "set by `language: en` in `.beadloom/flow.yml`" names a key the file does not carry; over a project with no `flow.yml` it names a file that does not exist.
    **Expected:** the region states the source of the language it renders — the key when `flow.yml` sets one; the default, named as the default, when `flow.yml` has no key; the default and no file when there is no `flow.yml` — each sentence true and judged one by one, every change a named user-visible judgement call; red first with the measured `flow.yml`; a population table over `flow.yml` (absent / present without the key / `language: en` / another language) with the rendered sentence before and after; `setup-rules --refresh` over this repository quoted before and after, dated, with the `measured by` suffix; the other auto-regions swept for a rendered default named as a project setting, as a table with the source of each sentence; the agent-prime SPEC paragraph on the region; every other CLAUDE.md line byte-identical; CHANGELOG line.
    **Workaround:** write `language: en` into `.beadloom/flow.yml`, after which the sentence is true.
    **Bead:** `beadloom-byad` (filed by the coordinator on 2026-10-27 from `b0jl`'s F1; S4, dev, before `d5i5` pass 4; after `beadloom-b0jl`; `d5i5` and `7bi4` depend on it; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-y06r beadloom-byad` at `4ddb5944`, `shared_node: agent-prime` with `k33s`, `v3os` and `y06r`; claimed 2026-10-27; paused by the owner during GREEN and resumed by a second dev agent over the first one's uncommitted work; landed `2d718aa6` — the renderer reads `flow.yml` itself and renders four sentences, one per case (a valid tag, byte-identical to before; no file; a file with no tag, this repository's case; a file the loader refuses), 26 unit cases and 5 scenarios, an 18-row population with 14 changed, the other auto-region swept and clean, this repository's §3 now `Beadloom's default: `.beadloom/flow.yml` sets no `language:` tag.`, 16 913 passed in nine parts in the gate worktree; closed 2026-10-27; its F1, the same sentence in the hand-written project layer, is #491)
    **measured_on:** 2026-10-27 9.0.0 (`0b30d7f9`, `2d718aa6`)

    **Closed 2026-12-16.** Verified in `beadloom-byad` at `2d718aa6`.

488. [2026-10-27] [MEDIUM] the CLAUDE.md linter and type-checking lines carry Beadloom's own toolchain choices as the project's

    **Severity:** medium (a false word in the file an agent treats as authoritative: `mypy --strict` over a project whose `[tool.mypy]` says `strict = false`, `ruff (lint + format)` over a project that only lints; the class #183 closed for the version line; S4 under the owner's rule)
    **Command:** `_render_project_info_section(root)` over a `pyproject.toml` declaring `ruff` and `mypy` with a `[tool.mypy]` table holding `strict = false`, run by `beadloom-cjwe` (dev, #476) on 2026-10-27 at `227eab43`: it returns `'- **Linter/formatter:** ruff (lint + format)\n- **Type checking:** mypy --strict\n'`
    **Context:** #183 (BDL-061 S3b) found Beadloom's own version rendered as the adopter's and closed with five adopter fixtures; its Expected asked for a sweep of every rendered fact computed about Beadloom rather than about the project. The two qualifiers are this repository's toolchain (`.claude/CLAUDE.md` §0.1: `ruff (lint + format)`, `mypy --strict`), written for every project that declares the tool. #476 keeps the three line texts byte-identical by its judgement call 9 and names this as its F2.
    **Issue:** the line names the tool the project declares and then adds a claim the project never made.
    **Expected:** every qualifier in the project-info section is read from the project — `[tool.mypy] strict = true`, a ruff format configuration or a pre-commit hook, each judged and measured — or dropped, so the line names the declared tool and nothing the project did not say; a sweep of the whole rendered section for any remaining fact computed about Beadloom, as a table with the source of each line; red first with the measured `pyproject.toml`; the five adopter fixtures of `tests/adopter_project.py` rendered before and after, byte-identical where the fixture declares what the line says; doctor's rows over the same fixtures before and after; the agent-prime SPEC paragraph on the lines; CHANGELOG line.
    **Workaround:** read the project-info section CLAUDE.md got and correct it by hand.
    **Bead:** `beadloom-b0jl` (filed by the coordinator on 2026-10-27 from `cjwe`'s F2; S4, dev, before `d5i5` pass 4; after `beadloom-cjwe`; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-y06r beadloom-b0jl` at `227eab43`, `shared_node: doctor` with `k2zt`, `shared_node: agent-prime` with `k33s`, `v3os` and `y06r`; claimed 2026-10-27; landed `4ddb5944` — a new reader `tool_configuration.py` qualifies ruff by the lint and format modes it finds and mypy by the first configuration mypy itself would read, 145 unit cases and 4 scenarios, 266 population rows of which 168 changed; two premises measured false by the dev: doctor reads neither line, and this repository does not run `ruff format`; the fixture module is `tests/support/adopter_project.py`, not `tests/adopter_project.py`; this repository's line now reads `ruff (lint)`)
    **measured_on:** 2026-10-27 9.0.0 (`227eab43`, `0b30d7f9`)

    **Closed 2026-12-16.** Verified in `beadloom-b0jl` at `4ddb5944`.

487. [2026-10-27] [MEDIUM] the CLAUDE.md fallback sentence says Beadloom found no manifest over a manifest it read

    **Severity:** medium (a false word in the file an agent treats as authoritative: the project-info section says Beadloom found no pyproject.toml, package.json or Cargo.toml over a project whose `pyproject.toml` the renderer had just read; S4 under the owner's rule)
    **Command:** `_render_project_info_section(root)` over a `pyproject.toml` holding `[project]`, `name = "app"` and `dependencies = ["click"]`, with no `.beadloom/flow.yml`, run by `beadloom-cjwe` (dev, #476) on 2026-10-27 at `91843ae1` and at `227eab43` alike: it returns the one line `- _No project facts read: Beadloom found no pyproject.toml, package.json or Cargo.toml, and no .beadloom/flow.yml declaring a stack._` (the four file names in code spans in the rendered line)
    **Context:** the sentence is the renderer's fallback when the section has no other line. Until #476 a tool line decided by a substring (`- **Tests:** pytest` from a `pytest` anywhere in the manifest text) stood in the section on such a project and hid the fallback; #476 writes tool lines only for declared tools, so the fallback is reached and reads as it always did. `declared_dependency_names(root)` over the same project returns `('click',)`: the manifest was found and read. `k33s`'s F3 on 2026-10-27 at `177ef466`: a `package.json` that does not parse (a JSONC comment) reaches the same sentence through `setup-rules --refresh` — `found no … package.json` over a file that is present and unread; the unread case of the three sentences covers it, and the population table measures it.
    **Issue:** "found no" states a search that failed where the search succeeded and the reading yielded no stack fact. #183 named the rule for this file: unknown is not zero, and nothing is rendered rather than something false.
    **Expected:** three different sentences, each true and judged one by one — a manifest found and read that declares no stack fact; a manifest found that Beadloom could not read (#478's `unread_manifests`, named with its reason); no manifest at all — and a fourth case, `flow.yml` declaring a stack, judged with them; a project with a read manifest never says "found no"; red first with the measured `pyproject.toml`; a population table over manifest (absent / unread / read with no fact / read with a fact) × `flow.yml` (absent / declaring a stack); `setup-rules --refresh` and doctor output over each quoted before and after, dated, with the `measured by` suffix; the agent-prime SPEC paragraph on the fallback sentence; every other CLAUDE.md line byte-identical; CHANGELOG line.
    **Workaround:** read the project-info section CLAUDE.md got and correct it by hand.
    **Bead:** `beadloom-y06r` (filed by the coordinator on 2026-10-27 from `cjwe`'s F1; S4, dev, before `d5i5` pass 4; after `beadloom-cjwe`; wave 6 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-y06r beadloom-b0jl` at `227eab43`, `shared_node: agent-prime` with `b0jl`, `k33s` and `v3os`; wave 1 by `waves` over the two remaining members at `58a45dd8` after `x1dl` closed, re-measured by the coordinator over `scratchpad/y06r-f/click2`, claimed and launched 2026-10-28; landed `8eb935bb` on 2026-10-28 by the dev agent alone on the tree (8 files, +591 −12: a new module `scanner/no_facts_sentence.py` (`render_no_facts_line`) assembles the sentence from the readers — `No project facts listed: Beadloom read `pyproject.toml`, which declares no test framework Beadloom knows, no ruff, no mypy and no version. The project has no `.beadloom/flow.yml` file to declare a stack.` over the measured pyproject; `No project facts read: Beadloom could not read `package.json` (<reason>). …` over an unread manifest; `found no` only over a project with no manifest at all, naming all seven the readers look for; `.beadloom/flow.yml` is not a valid flow configuration, so no stack was read from it.` over a refused `flow.yml`; a `flow.yml` the loader accepts always declares a stack, so that cell keeps its `- **Stack:** …` line; 35 tests, 31 red first — 15 unit sentence cases, 11 asserting a read manifest never says `found no`, 3 pinning the unchanged lines, 6 scenarios; the population table 10 manifest shapes × `flow.yml` (absent / declaring python / refused) = 30 cells, 16 fallback cells all changed and the 14 cells with a fact line byte-identical, counted by the coordinator from the agent's tables — the hand-off said 20 and 10; doctor byte-identical over all 30; this repository's `doctor`, `config-check`, `prime` and `setup-rules --refresh --dry-run` identical by `cmp`; the agent-prime SPEC paragraph, the onboarding README, CHANGELOG; `docs audit` 107 verified mentions); green in a clean room over 8 files (17 655 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `8eb935bb` `ci` rc 0 with `beadloom-y06r owns no finding`, nine parts 17 696 passed, 150 skipped, 12 xfailed, 0 failed (self_check + release 489 s); closed 2026-10-28; seventeen calls in CONTEXT, 1–10 user-visible; F1 → #528, the coordinator's reading of its table → #529)
    **measured_on:** 2026-10-27 9.0.0 (`91843ae1`, `227eab43`), 2026-10-28 (`58a45dd8` by the coordinator over `scratchpad/y06r-f/click2`; `3cb37481` before and `8eb935bb` after by the dev agent over 30 cells; `8eb935bb` by the coordinator over `click2`: `No project facts listed: Beadloom read `pyproject.toml`, …`)

    **Closed 2026-12-16.** Verified in `beadloom-y06r` at `8eb935bb`.

484. [2026-10-27] [MEDIUM] the go.mod reader takes the lines of an `exclude (` or `replace (` block as requirements

    **Severity:** medium (a false word — CLAUDE.md names an excluded module among the dependencies — and a false verdict — a claim naming it reads OK; the owner's rule)
    **Command:** `declared_dependency_names(root)` (`src/beadloom/onboarding/scanner/project_facts.py`, `_GO_REQUIRE_RE`) over a go.mod that requires `real`, excludes `excluded` and replaces `old`, measured by `beadloom-jdin` (dev, #480) outside its bead on 2026-10-27 at `1dbb6666`: `('excluded', 'old', 'real')`
    **Context:** the pattern matches the module lines inside an `exclude (` block and a `replace (` block as it matches those of a `require (` block. An excluded module is one the project refuses; a replaced one is a redirection.
    **Issue:** doctor's test-framework sub-check reads `[ok] Test framework claim is declared by this project: excluded` for a claim naming it, and `setup-rules --refresh` writes the names into the CLAUDE.md project-info line.
    **Expected:** only `require` lines and the lines of a `require (` block declare; `exclude`, `replace`, `retract` and `tool` lines and blocks do not, and a `replace old => new` line judged; red first with the measured go.mod; the go.mod directive population (single-line and block forms, with and without `// indirect`) judged in a table; doctor's row and the CLAUDE.md project-info line quoted before and after, dated; the agent-prime SPEC where it describes the go.mod reader; CHANGELOG Fixed line.
    **Workaround:** none.
    **Bead:** `beadloom-fn16` (filed by the coordinator on 2026-10-27 from `jdin`'s F3; S4, dev, before `d5i5` pass 4; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-fn16` at `1dbb6666`, `shared_node: doctor` with `k2zt`, `shared_node: agent-prime` with `k33s` and `v3os`; landed `cb78e04f` on 2026-10-27, +426 −7 over 8 files, 41 unit cases and 3 scenarios: the row now reads `[warn] Test framework claim names nothing this project declares: excluded (declared: real)`)
    **measured_on:** 2026-10-27 9.0.0 (`1dbb6666`)

    **Closed 2026-12-16.** Verified in `beadloom-fn16` at `cb78e04f`.

482. [2026-10-27] [MEDIUM] `manifest_project_name` takes the first `name =` line of any table as the project name

    **Severity:** medium (a false word: the name reaches the CLAUDE.md heading on a first composition and `beadloom init`'s project name; the owner's rule)
    **Command:** `manifest_project_name(root)` (`src/beadloom/onboarding/scanner/project_facts.py`) over a `pyproject.toml` with `[tool.custom]` / `name = "not-the-project"` before `[project]` / `name = "real"`, and over a `Cargo.toml` with `[[bin]]` / `name = "tool"` before `[package]` / `name = "real"`, measured by `beadloom-jdin` (dev, #480) outside its bead on 2026-10-27 at `1dbb6666`: `('not-the-project', 'pyproject.toml')` and `('tool', 'Cargo.toml')`
    **Context:** the function matches the first `name =` line in the file, in whatever table it sits. #480 made a header reader that ends a table at the next header or array of tables; the name reader does not use it.
    **Issue:** a project whose first `name =` belongs to a tool table or a binary is named after it.
    **Expected:** the name read from the project table only (`[project]`, `[tool.poetry]` where Poetry declares it, `[package]`, go.mod's `module` line) through #480's header reader; red first with the two measured manifests; every manifest the function reads judged for the same class in a population table; the CLAUDE.md heading and init's name quoted before and after, dated; the agent-prime SPEC where it describes the name reader; CHANGELOG Fixed line.
    **Workaround:** keep `[project]` / `[package]` first in the manifest.
    **Bead:** `beadloom-v3os` (filed by the coordinator on 2026-10-27 from `jdin`'s F1; S4, dev, before `d5i5` pass 4; wave 4 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-fn16` at `1dbb6666`, `shared_node: agent-prime` with `fn16` and `k33s`, `dependency_edge: doctor -> agent-prime` with `k2zt`; wave 1 by `waves` over the five remaining members at `34792412` after `uhbd` closed, claimed and launched 2026-10-28; landed `cdb88665` on 2026-10-28 by the dev agent alone on the tree (7 files: the name read from the project table only through #480's header reader, imported privately from `project_facts` — `[project]` first and `[tool.poetry]` only where `[project]` declares none, whatever the file order; `[package]` for Cargo; go.mod and package.json unchanged and pinned; a project table with no name gives no name and the next manifest or the directory is used, today's fallback; the TOML file decoded as `utf-8-sig`; 33 tests (29 unit, 4 scenarios) red first — `19 failed, 14 passed` on HEAD's code; 33 manifests in a population table, 15 changed, each with the reader's answer, the heading of a first composition by `setup-agentic-flow`, `init --bootstrap`'s root and `prime`'s first line; this repository's doctor, prime, `setup-rules --refresh --dry-run` and `config-check` byte-identical by `cmp`); green in a clean room over 7 files (17 377 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `cdb88665` `ci` rc 0 with `beadloom-v3os owns no finding` and nine parts 17 418 passed, 150 skipped, 12 xfailed, 0 failed; closed 2026-10-28; ten calls in CONTEXT; findings F1 filed as #524, F2 appended to #523)
    **measured_on:** 2026-10-27 9.0.0 (`1dbb6666`), 2026-10-28 (`cdb88665`, the dev agent)

    **Closed 2026-12-16.** Verified in `beadloom-v3os` at `cdb88665`.

480. [2026-10-27] [MEDIUM] a TOML table header with leading whitespace is not found, so a valid manifest reads as declaring no dependency

    **Severity:** medium (a false word — `(declared: no dependency)` over a valid manifest that declares names — and a false verdict — a claim the indented group declares reads WARN; the owner's rule)
    **Command:** `declared_dependency_names(root)` (`src/beadloom/onboarding/scanner/project_facts.py`) over a `Cargo.toml` whose table header is written `  [dev-dependencies]` and over a `pyproject.toml` whose group header is written `  [project.optional-dependencies]`, measured by `beadloom-atvb` (dev, #478) with its population script on 2026-10-26, `83790382` with its change applied (landed `6edafb7f`): `()` for both
    **Context:** TOML ignores whitespace before a table header and before a key, so the manifest is valid and declares the names. `_toml_tables` (the header match at line start, #475) does not find the indented header; the names are not read.
    **Issue:** doctor's test-framework row says `(declared: no dependency)`; a `**Tests:** pytest` claim declared in the indented group reads `[warn] Test framework claim names nothing this project declares: pytest (declared: no dependency)`; `setup-rules --refresh` leaves the names out of the CLAUDE.md project-info line.
    **Expected:** the table reader accepts leading whitespace before a header and before a key as TOML does; red first with the two measured manifests; every line-anchored reader judged for the same class in a population table (the Poetry key reader, go.mod's require lines, Gemfile's gem lines, Gradle, POM — which accept indentation, measured) and fixed where the format allows it; doctor's row and the CLAUDE.md project-info line quoted before and after, dated; the agent-prime SPEC and the doctor SPEC where they describe the reader; CHANGELOG Fixed line.
    **Workaround:** write table headers at column one.
    **Bead:** `beadloom-jdin` (filed by the coordinator on 2026-10-27 from `atvb`'s F3; S4, dev, before `d5i5` pass 4; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-jdin` at `6edafb7f`; landed `1dbb6666` on 2026-10-27, +621 −25 over 10 files, 28 unit tests and 3 scenarios: the row now reads `[ok] Test framework claim is declared by this project: pytest`)
    **measured_on:** 2026-10-26 9.0.0 (`83790382` with `6edafb7f`'s change applied)

    **Closed 2026-12-16.** Verified in `beadloom-jdin` at `1dbb6666`.

479. [2026-10-27] [MEDIUM] the version check reads a manifest that does not parse as a project that declares no version

    **Severity:** medium (a false word in a doctor INFO row — `this project declares none` over a manifest that declares the version and does not parse; the owner's rule)
    **Command:** `beadloom doctor --project <fixture>` over the monorepo fixture plus a root `package.json` whose first line inside the object is `// the web client` and which declares version `1.0.0`, with `**Current version:** 1.0.0` in CLAUDE.md, measured by `beadloom-atvb` (dev, #478) outside its bead on 2026-10-26, `83790382` with its change applied (landed `6edafb7f`): `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`
    **Context:** `_package_json_version` (`src/beadloom/onboarding/scanner/project_facts.py`) returns `None` when the JSON does not parse, the answer for a manifest that declares no version, and `detect_project_version` carries no not-read result. #478 gave the dependency reader `unread_manifests(root)` and doctor's dependency row the shape `Beadloom could not read package.json (<reason>) — not verified`; the version reader did not follow.
    **Issue:** the verdict (INFO, not verified) is honest; the sentence that the project declares none is false — the same class as #478 in the version reader.
    **Expected:** the version reader tells a present-but-unreadable manifest apart from one that declares no version, through #478's walk and reasons or a not-read result of its own; doctor's version row names the file and the reason the way the dependency row does, and keeps the old INFO row byte-identical for a project whose manifests parse and declare no version; red first with the commented `package.json`; the three version manifests judged for parse failures in a population table (not UTF-8, empty file, not an object, BOM), before and after; the CLAUDE.md `**Current version:**` line judged the same way; the doctor SPEC item 1 and the agent-prime SPEC where they describe the version reader; CHANGELOG Fixed line.
    **Workaround:** keep comments out of `package.json`.
    **Bead:** `beadloom-k33s` (filed by the coordinator on 2026-10-27 from `atvb`'s F1; S4, dev, before `d5i5` pass 4; wave 3 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-jdin` at `6edafb7f`, `shared_node: agent-prime` with `jdin`, `shared_node: doctor` with `k2zt`; wave 1 of the four at `77b97d1d`, claimed 2026-10-27; landed `177ef466` — one version walk in the reading order pyproject.toml → package.json → Cargo.toml, a manifest not read named by the new public `unread_version_manifests(root)`, doctor's row `CLAUDE.md claims version <claim>; Beadloom could not read <file> (<reason>) — not verified.`, the old row byte-identical when every file present was read; a population of 46 rows, 20 changed; three pairs attested after the last code edit; 16 963 passed in nine parts in the gate worktree; closed 2026-10-27; thirteen judgement calls in CONTEXT; its F1 is #495, F2 #496, F3 a shape of #487)
    **measured_on:** 2026-10-26 9.0.0 (`83790382` with `6edafb7f`'s change applied), 2026-10-27 (`177ef466`)

    **Closed 2026-12-16.** Verified in `beadloom-k33s` at `177ef466`.

478. [2026-10-26] [MEDIUM] a dependency manifest Beadloom cannot parse reads as one that declares no dependency

    **Severity:** medium (a false word in a doctor WARN row — `(declared: no dependency)` over a project whose manifest exists and names dependencies; the owner's rule)
    **Command:** `declared_dependency_names(root)` (`src/beadloom/onboarding/scanner/project_facts.py`) over a `package.json` that holds a JSONC comment, measured by `beadloom-8xcv` (dev, #475) outside its bead on 2026-10-26 with its change applied on `676f8c9f` (landed `26929dd4`): `()`; `beadloom doctor` then reads `[warn] Test framework claim names nothing this project declares: <claim> (declared: no dependency)`
    **Context:** since #473 the reader returns `None` when no manifest exists, and doctor renders that as the INFO row `Test framework claim '<claim>'; this project has no dependency manifest Beadloom can read — not verified.` (the doctor SPEC, line 272 at `26929dd4`). JSON has no comments, so the file does not parse; the reader returns the empty declaration `()` for it, and doctor renders the WARN row written for a project that declares none. #475's population table holds the case as "out of class: JSON has no comments".
    **Issue:** the row states that the project declares no dependency; the project declares them in a file Beadloom could not read. A parse failure reported as an empty declaration is a different class from #475 (a comment read as a name), and the SPEC's own INFO sentence — "no dependency manifest Beadloom can read" — names exactly this case while the code does not route it there.
    **Expected:** a manifest that is present and unreadable is told apart from one that declares nothing: the reader returns `None` (or a named not-read result) for a parse failure, and doctor renders the INFO `not verified` row naming the file; red first with the JSONC `package.json`; every manifest reader judged for the same class in a population table (which parse failures each can have and what it returns, measured); `detect_declared_dependencies` and the CLAUDE.md project-info line judged the same way, quoted before and after, dated; the doctor SPEC and the agent-prime SPEC where they describe the reader; CHANGELOG Fixed line.
    **Workaround:** keep comments out of `package.json`.
    **Bead:** `beadloom-atvb` (filed by the coordinator on 2026-10-26 from `8xcv`'s F2; S4, dev, before `d5i5` pass 4; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-atvb` at `26929dd4`, `shared_node: doctor` with `k2zt`; landed `6edafb7f` on 2026-10-26, +610 −25 over 11 files, 34 tests added: the row now reads `[info] Test framework claim 'jest'; Beadloom could not read package.json (not JSON: Expecting property name enclosed in double quotes at line 2, column 3) — not verified.`)
    **measured_on:** 2026-10-26 9.0.0 (`676f8c9f` with `26929dd4`'s change applied)

    **Closed 2026-12-16.** Verified in `beadloom-atvb` at `6edafb7f`.

477. [2026-10-26] [MEDIUM] three sentences of the doctor SPEC's Invariants and Constraints state behaviour the code does not have

    **Severity:** medium (false words in a SPEC, the owner's rule)
    **Command:** `docs/domains/application/features/doctor/SPEC.md` lines 461, 463, 464 and 477 at `7ebcfa5f`, read by `beadloom-28xs` (tech-writer, #474) outside its bead against `run_checks`, with three measurements: `run_checks` over an index another connection held under `BEGIN EXCLUSIVE` (the `tests/support/locked_index` shape) printed `raised: OperationalError database is locked` and `checks entered: ['_check_empty_summaries']`; `_check_agent_instructions` with no issues returned five OK rows over `gw8l`'s fixture; `beadloom doctor` over an empty directory printed `Error: database not found. Run `beadloom reindex` first.` with rc 1
    **Context:** the Invariants section was reworded by `anic` (#470) for the check counts and by `28xs` for one scenario; the sentences about execution order, result shape and the pre-reindex run were never measured. Line ~470 of the same document already says a locked index raises out of the first check.
    **Issue:** `The connection checks (1 to 10) always execute. There is no mechanism to skip an individual check.` and `A failure in one check does not affect others.` — the first check raised and none of the others ran; `When a check finds no issues, it returns exactly one Check with Severity.OK` — the agent-instructions check returns one OK row per claim (version, CLI, MCP, stack, framework); `Running doctor before beadloom reindex will produce misleading results (e.g., all checks return OK on empty tables)` — the CLI refuses before any check runs (the OK-on-empty-tables half is true: `11 check(s) clean` over an empty file-held schema).
    **Expected:** each sentence states what the code does at the commit measured, dated, with the command and row quoted; the Invariants and Constraints sections judged sentence by sentence in a population table (sentence, what the code does, kept/changed), so the fix is a measurement over the two sections and not three spot repairs.
    **Workaround:** read `run_checks`.
    **Bead:** `beadloom-k2zt` (filed by the coordinator on 2026-10-26 from `28xs`'s F1–F3; S4, tech-writer, before `d5i5` pass 4; wave 2 after `8xcv` by `waves beadloom-x1dl beadloom-8xcv beadloom-k2zt` at `7ebcfa5f`, `shared_node: doctor`; wave 1 of the five at `2d718aa6`, claimed 2026-10-27; landed `77b97d1d` — the two sections judged sentence by sentence, 35 sentences, 9 changed, 3 reworded, 23 byte-identical (I7 exactly-N rows, I9 all-SELECT, I11 the read list, I19 the CLI half of `3x0f`'s line and C4 `strictly read-only` measured false beside the bead's four), every measurement dated `c311f6ca`; no pair attested (none stale); 16 913 passed in nine parts in the gate worktree; closed 2026-10-27; its F1–F3 are #492–#494)
    **measured_on:** 2026-10-26 9.0.0 (`7ebcfa5f`), 2026-10-27 (`c311f6ca`)

    **Closed 2026-12-16.** Verified in `beadloom-k2zt` at `77b97d1d`.

476. [2026-10-26] [MEDIUM] the CLAUDE.md renderer decides what tool lines to write by a substring of the whole manifest text

    **Severity:** medium (low at filing, a weakness of the same shape as #473 on the renderer side with no false line measured; re-ranked S4 under the owner's rule on 2026-10-27 when `fn16` (#484) measured one at `cb78e04f`: over a go.mod whose only `pytest` is the excluded module `example.com/pytest-shim`, beside `require example.com/real v1.0.0`, `_render_project_info_section(root)` returned `'- **Stack:** TypeScript\n- **Tests:** pytest\n'` while `declared_dependency_names(root)` returned `('real',)` — a false word in CLAUDE.md)
    **Command:** `src/beadloom/onboarding/scanner/claude_md.py` lines ~187–192, read by `beadloom-geso` (dev, #473) outside its bead at `d22c1517`
    **Context:** #473 replaced doctor's substring match with `doctor._names_in` over `declared_dependency_names` — a declared name as a whole word in the claim. The renderer that writes the project-info section of CLAUDE.md kept the old shape.
    **Issue:** whether CLAUDE.md says `Tests: pytest`, names ruff or names mypy is decided by `"pytest" in dep_lower` over the manifest text joined and lowercased — a substring of the whole file. A `pytest` inside a comment, a URL or another package's name writes a tool line the project never declared, and doctor then reads that line as a claim.
    **Expected:** the renderer reads the names the project declares through the one reader doctor uses (after #475), whole names; the three `gw8l` fixtures write byte-identical CLAUDE.md lines where the manifest declares the tool; red first with a manifest whose only `pytest` is in a comment; the agent-prime SPEC paragraph on the renderer.
    **Workaround:** read the project-info section CLAUDE.md got and correct it by hand.
    **Bead:** `beadloom-cjwe` (filed by the coordinator on 2026-10-26 from `geso`'s F2; S5, dev, after `beadloom-8xcv`, the S5 queue after the S4 merge; re-ranked S4 on 2026-10-27 after `fn16`'s F1, before `d5i5` pass 4; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-cjwe` at `cb78e04f`, `shared_node: doctor` with `k2zt`, `shared_node: agent-prime` with `k33s` and `v3os`; claimed 2026-10-27; landed `227eab43` on 2026-10-27, +598 −41 over 10 files, 105 unit cases and 3 scenarios: over the measured go.mod the section now reads `- **Stack:** TypeScript` alone and doctor closes `14 check(s) clean`)
    **measured_on:** 2026-10-26 9.0.0 (`d22c1517`); the false line 2026-10-27 9.0.0 (`cb78e04f`)

    **Closed 2026-12-16.** Verified in `beadloom-cjwe` at `227eab43`.

475. [2026-10-26] [MEDIUM] a quoted string inside a TOML comment in a dependency array is read as a declared dependency by both readers of pyproject

    **Severity:** medium (a false verdict — doctor reads OK for a test-framework claim naming a word from a comment — and a false word, the phantom dependency `beadloom-xx30` measured in CLAUDE.md; the owner's rule)
    **Command:** `declared_dependency_names(root)` (`src/beadloom/onboarding/scanner/project_facts.py`, new in #473) over a pyproject whose array reads `dependencies = [\n  "click",  # replaces 'nose'\n]`, measured by `beadloom-geso` (dev, #473) after its close on `d22c1517`'s tree: `('click', 'nose')`
    **Context:** `_array_strings` collects every quoted string of the array and does not skip a `#` comment. `detect_declared_dependencies` in the same module reads the array with `re.findall` of quoted strings, comments included — `beadloom-xx30` (BDL-076, open since 2026-10-02) measured `('click', 's', 'rich')` from the comment `# VitePress's own parser and markdown-it's port`, and `setup-rules --refresh` wrote `click, rich, s, ...` into CLAUDE.md.
    **Issue:** a `**Tests:** nose` claim over that manifest reads `[ok] Test framework claim is declared by this project: nose` (the row shape #473 landed), because the comment's `'nose'` is among the names the reader returns; on the renderer side the comment's `s` is a dependency CLAUDE.md names.
    **Expected:** one reader of the pyproject arrays, parsed with `tomllib` (`tomli` on 3.10) or with comments stripped before any quoted string is collected, used by both functions; red first with the two measured manifests asserting the comment contributes no name; the other six manifests judged for the same class in a population table; doctor's row and the CLAUDE.md project-info line quoted before and after, dated; `beadloom-xx30` closed in the same hand-off with its case as a test.
    **Workaround:** keep quoted strings out of comments inside dependency arrays (what `ujzb.21` did).
    **Bead:** `beadloom-8xcv` (filed by the coordinator on 2026-10-26 from `geso`'s F1; S4, dev, before `d5i5` pass 4; wave 2 after `28xs` by `waves beadloom-28xs beadloom-x1dl beadloom-8xcv` at `d22c1517`; closes `beadloom-xx30`; landed `26929dd4` on 2026-10-26, +605 −39 over 10 files, 25 tests added, `xx30` closed with it)
    **measured_on:** 2026-10-26 9.0.0 (`d22c1517`)

    **Closed 2026-12-16.** Verified in `beadloom-8xcv` at `26929dd4`.

474. [2026-10-26] [MEDIUM] two documents state a severity the code no longer returns

    **Severity:** medium (false words in the CLI reference and the doctor SPEC, the owner's rule)
    **Command:** `docs/services/cli.md` line 9 and the doctor SPEC's testing scenario `Symbol drift graceful degradation: Verify that missing symbols_hash column returns OK with skip message` (line 494 at `cb408541`), read against `src/beadloom/application/doctor.py` by `beadloom-gw8l` (tech-writer, #472) outside its bead at `401bb164`; `beadloom doctor` over its three fixtures read `[ok] CLI has 45 commands registered.`
    **Context:** `beadloom-mgux` made a check that read no table answer `NOT_RUN` rows and be named not run in the closing line; the CLI sub-check returns `INFO` when no CLI group is registered. Neither document moved.
    **Issue:** `cli.md` 9 says the CLI sub-check `reports the registered names at OK severity unconditionally`; the SPEC scenario says a missing `symbols_hash` column `returns OK with skip message`. The code returns `INFO` in the first case and `NOT_RUN` in the second.
    **Expected:** both sentences state the severity the code returns at the commit measured, dated; the INFO condition stated where `cli.md` describes the leg; the scenario restated over `NOT_RUN` with the closing-line clause quoted, measured over an index without the column; every other `unconditionally` / `always OK` / `skip message` sentence in the two documents judged in a population table.
    **Workaround:** read the code.
    **Bead:** `beadloom-28xs` (filed by the coordinator on 2026-10-26 from `gw8l`'s F2 and F3; S4, tech-writer, before `d5i5` pass 4; wave 3 after `geso` and `x1dl` by `waves`; re-derived at `d22c1517` after `geso` closed: wave 1 of `waves beadloom-28xs beadloom-x1dl beadloom-8xcv`, claimed 2026-10-26; landed `7ebcfa5f` 2026-10-26 and closed)
    **measured_on:** 2026-10-26 9.0.0 (`401bb164`)

    **Closed 2026-12-16.** Verified in `beadloom-28xs` at `7ebcfa5f`.

473. [2026-10-26] [MEDIUM] doctor's stack and test-framework sub-checks read OK for a claim the project does not declare

    **Severity:** medium (a false verdict: an `[ok]` row and a clean closing line over a wrong claim; the owner's rule)
    **Command:** `beadloom doctor` over `scratchpad/gw8l/fx/substr` (the monorepo fixture with instruction files) at `401bb164`, by `beadloom-gw8l` (tech-writer, #472) outside its bead
    **Context:** #183 moved the four project claims from keyword matching to the project's declarations; the match itself tokenises the claim into words of three or more characters and tests each as a substring of the manifest text or the declared stack.
    **Issue:** CLAUDE.md `**Tests:** jest for this project` with a pyproject that declares only pytest reads `[ok] Test framework claim is declared by this project: jest for this project`, because `project` occurs in `[project]`; `**Stack:** Rust, not python` reads `[ok] Stack claim covers the declared stack: python.`; the closing line `Doctor: 14 check(s) clean; measured by beadloom 9.0.0 from /Users/v.zoologov/beadloom/src/beadloom`.
    **Expected:** a claim is matched by the declared fact appearing as a whole word in the claim — the project declares pytest, so the claim must name pytest; `jest` is not `pytest` and `project` is not a framework — never by a word of the claim found somewhere in the manifest; the OK row names the declared fact it found, the WARNING row names what the claim said and what the project declares; red first with the two fixtures above and the `ok` fixture unchanged; the SPEC's sub-check paragraphs re-measured and re-quoted. The negation case (`Rust, not python` names python) is not this class — a check reads names, not grammar — and the SPEC says so in one sentence (a judgement call for the owner).
    **Workaround:** none; read the claim yourself.
    **Bead:** `beadloom-geso` (filed by the coordinator on 2026-10-26 from `gw8l`'s F1; S4, dev, before `d5i5` pass 4; wave 1 before `x1dl` by `waves`; landed `d22c1517` 2026-10-26 and closed)
    **measured_on:** 2026-10-26 9.0.0 (`401bb164`)

    **Closed 2026-12-16.** Verified in `beadloom-geso` at `d22c1517`.

472. [2026-10-26] [MEDIUM] the doctor SPEC describes the agent-instructions sub-checks as they were before #183

    **Severity:** medium (false words in a SPEC, the owner's rule; the class is what the check compares, not how many checks there are — #466 and #470 held the counts in the same document)
    **Command:** `docs/domains/application/features/doctor/SPEC.md` lines 191, 195, 196, 199–200 and 340 (as numbered before `9df6f33e`), read by `beadloom-anic` (tech-writer, #470) outside its bead at `266f552e` against the code it names; filed by the coordinator from the hand-off
    **Context:** #183 moved the agent-instructions check from keyword matching to the project's own declarations; the SPEC's paragraphs under that check still describe the keywords.
    **Issue:** line 191 says the version claim is compared against `beadloom.__version__` — the code compares against the project's declared version and can return INFO; line 195 names the stack keywords `python` and `sqlite` — the code checks the declared stack; line 196 says "mentions `pytest`" — the code checks the framework against the project's manifests; lines 199–200 list OK and WARNING as the severities — INFO rows exist; line 340 carries the same `beadloom.__version__` dependency.
    **Expected:** every sentence under the agent-instructions check describes what the code does at the commit measured; the severities each sub-check can return listed in full with the condition for each; every claim measured by `beadloom doctor` over a fixture whose instruction file carries a wrong version, a wrong stack and a wrong framework, the rows quoted with their `measured by` suffix; docs only.
    **Workaround:** read the code.
    **Bead:** `beadloom-gw8l` (filed by the coordinator on 2026-10-26 from `anic`'s hand-off F1; S4, tech-writer, before `d5i5` pass 4; wave 1 before `x1dl` by `waves`)
    **measured_on:** 2026-10-26 9.0.0 (`266f552e`)

    **Closed 2026-12-16.** Verified in `beadloom-gw8l` at `cb408541`.

470. [2026-10-26] [MEDIUM] the doctor SPEC counts its checks as seven plus an eighth, ten, and seven or eight, against its own list of twelve

    **Severity:** medium (a false number in a SPEC, the owner's rule; the class of #466, the lines #466 did not name)
    **Command:** `docs/domains/application/features/doctor/SPEC.md` read by the coordinator at `1e3ca6df`; found by `beadloom-voo5` (tech-writer, #466) outside its bead; `beadloom doctor` over the monorepo fixture closes on `11 check(s) clean; 1 check(s) partly run (index_separator)`, measured at `ee8407e8` by `voo5`
    **Context:** `voo5` moved the quoted closing lines from `10 check(s)` to `11 check(s)`; the prose that counts the checks in words sits in other sections of the same SPEC and was not in its bead.
    **Issue:** line 39 `The first seven checks are private functions that accept a sqlite3.Connection … The eighth check (_check_agent_instructions)`; line 229 `run_checks executes the ten database checks in a fixed order, then conditionally runs the agent instructions check`; line 321 `The ten database checks always execute`; line 354 `produces seven Severity.OK results (or eight when project_root is provided …)`. The SPEC's own headings list twelve checks, `#### 1.` through `#### 12.` — ten over the connection and two over the project root (`git_root`, `agent_instructions`); this entry first said eleven and one, the coordinator's miscount, corrected 2026-10-26 from `anic`'s measurement of `doctor.py` 1043–1055.
    **Expected:** every count in the SPEC's prose matches the list beside it or names the commit it was measured at and the count since; a number that adds nothing rephrased as "the connection checks"; the all-clear acceptance line restated over the measured count; CHANGELOG Fixed line if alone on the tree.
    **Workaround:** read the headings, not the prose.
    **Bead:** `beadloom-anic` (filed by the coordinator on 2026-10-26 from `voo5`'s hand-off; S4, tech-writer, after `voo5`, before `d5i5` pass 4)
    **measured_on:** 2026-10-26 9.0.0 (`1e3ca6df`)

    **Closed 2026-12-16.** Verified in `beadloom-anic` at `9df6f33e`.

466. [2026-10-26] [MEDIUM] the CLI reference, the doctor SPEC and the current release notes quote doctor's closing line as `10 check(s)` after the eleventh check was added

    **Severity:** medium (a false number in reference documents and in the `[Unreleased]` CHANGELOG, the owner's rule)
    **Command:** `sed -n '447p;461p' docs/services/cli.md`; `awk 'NR==1111||NR==1118' CHANGELOG.md` with the heading above them `## [Unreleased]`; the doctor SPEC around lines 133–134 (per the review); `beadloom doctor` over the review's fixture — found by `d5i5` pass 3 (Minor 2) at `6b62889c`, the lines read by the coordinator
    **Context:** `3x0f` (#449) added the docs-inside-docs-dir check and moved the acceptance feature to `11 check(s) clean; 1 check(s) partly run (index_separator)`; the prose that quotes the closing line did not move.
    **Issue:** `docs/services/cli.md:447` reads `Doctor: 10 check(s) clean; 1 check(s) partly run (index_separator); …` and `:461` `Doctor: 10 check(s): 0 error(s), 1 warning(s), 0 info; …`; the doctor SPEC quotes `10 check(s)` twice; `CHANGELOG.md:1111` and `:1118`, under `[Unreleased]`, quote `10 check(s)`. Measured by the review: `Doctor: 11 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) partly run (index_separator)`.
    **Expected:** every quoted doctor closing line reads as measured at HEAD, with the command that produced it; where a CHANGELOG entry records a past measurement, the entry says so and names the count it has become; docs and CHANGELOG only, no code.
    **Workaround:** run `beadloom doctor` and read the count.
    **Bead:** `beadloom-voo5` (filed by the coordinator on 2026-10-26 from `d5i5` pass 3 Minor 2; S4, tech-writer; `d5i5` pass 4 and `7bi4` depend on it)
    **measured_on:** 2026-10-26 9.0.0 (`6b62889c`)

    **Closed 2026-12-16.** Verified in `beadloom-voo5` at `1e3ca6df`.

465. [2026-10-26] [MEDIUM] the `sync-check --report` note counts a `[not verified]` row as judged, and the SPEC states 'judged' two ways on one page

    **Severity:** medium (a false word: a row the check itself calls 'not checked' is counted among the rows it judged; the owner's rule)
    **Command:** `beadloom sync-check --report --project scratchpad/d5i5-p3/fx/every` and `… --ref unsure` at `6b62889c`; found by `d5i5` pass 3 (Major 1), reproduced by the coordinator
    **Context:** `tek4` (#450) and `b4ql` (#461) made the note and the sentences count from one `ClosingSentence`, with 'judged' meaning every row read that is not `exempt` (b4ql call U2: stale, missing and incomplete rows count as judged). The sync-check SPEC says, around line 651, that by the owner's ruling 'judged' is said of the `ok` rows only, and four lines later that stale, missing and the other verdicts the check reached count as judged.
    **Issue:** the whole-project report prints `the other verdicts count the 8 row(s) the check read: 7 judged, 1 exempt by declaration.` while its table holds `[not verified] unsure: unsure.md <-> src/unsure/unsure.py (not checked: no baseline — the index was rebuilt and git could not supply one)`; `--report --ref unsure` prints `the other verdicts count the 1 row(s) the check judged.` over that single not-checked row, exit 0. One page says 'judged' and 'not checked' of the same row.
    **Expected:** RULE FIRST — the owner says what 'judged' covers: (a) every row the check reached a verdict on (ok, stale, missing, incomplete, doc_changed), with `unverified` named apart as not verified and `exempt` apart, so the note reads e.g. `the 8 row(s) the check read: 6 judged, 1 not verified, 1 exempt by declaration`; or (b) the `ok` rows only, which moves the b4ql count and the closing sentences too. Then one count from the `ClosingSentence`, the note and the sentences in one vocabulary, the SPEC stating the rule once; red first over the fixture and its `--ref unsure` narrowing; `sync-update`, `--json`, `--porcelain` and the exit codes unchanged.
    **Workaround:** read the table, not the note.
    **Ruling:** the owner chose (a) on 2026-10-26 — every row the check reached a verdict on is judged; unverified and exempt rows are named apart.
    **Bead:** `beadloom-x1dl` (filed by the coordinator on 2026-10-26 from `d5i5` pass 3 Major 1; S4 by the owner's rule; rule (a) ruled on 2026-10-26; after `b4ql`; `d5i5` pass 4 and `7bi4` depend on it; on 2026-10-27 the owner ruled question 6: #461's no-exempt note takes variant B (`the other verdicts count the N row(s) the check read`), folded into this bead so one vocabulary — read is the population, judged is the rows with a verdict — lands in one change, three no-exempt goldens and the #420 scenario step with it; wave 1 by `waves` over the three remaining members at `bfb52924` after `w2dq` closed, claimed and launched 2026-10-28; landed `58a45dd8` on 2026-10-28 by the dev agent alone on the tree (16 files, +450 −70: the note reads `the other verdicts count the N row(s) the check read` and, where unverified or exempt rows exist, `: M judged, K not verified, L exempt by declaration` with the absent parts left out and the judged part kept at `0 judged`; the closing sentences byte-identical — a population whose only rows are unverified gets none, as before; the SPEC states the rule once in the paragraph "What 'judged' covers (BDL-UX #465)" with the dated rulings; four goldens, b4ql's feature and unit rows and the #420 step moved by the named line only; `--json`, `--porcelain`, stdout, stderr and exit codes byte-identical by `cmp` over 129 before/after files, each `--report` differing by the note line alone; 25 tests, 20 red first (`20 failed, 5 passed`); the cli-commands DOC, `cli.md` and CHANGELOG; `docs audit` 107 verified mentions); green in a clean room over 16 files (17 620 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `58a45dd8` `ci` rc 0 with `beadloom-x1dl owns no finding`, nine parts 17 661 passed, 150 skipped, 12 xfailed, 0 failed (self_check + release 478 s); closed 2026-10-28; nine calls in CONTEXT; F1 → #527, F2 → entry 436)
    **measured_on:** 2026-10-26 9.0.0 (`6b62889c`), 2026-10-28 (`bfb52924` by the coordinator; `58a45dd8`, the dev agent and the coordinator over `scratchpad/d5i5-p3/fx/every`: `6 judged, 1 not verified, 1 exempt by declaration`, `--ref unsure` `0 judged, 1 not verified`, this repository `829 row(s) the check read`)

    **Closed 2026-12-16.** Verified in `beadloom-x1dl` at `58a45dd8`.

461. [2026-10-26] [MEDIUM] the `sync-check --report` note says the check judged the rows its closing sentence says it did not judge

    **Severity:** medium (one page, one word with two meanings: the note under the status table counts exempt rows as judged, the sentence two lines below says they were not; the owner ruled on 2026-10-25 that 'judged' is said of ok rows only)
    **Command:** `beadloom sync-check --report --project <fixture>` over a project of one ok and one exempt row (`scratchpad/tek4/fx-after/okex`, built by `beadloom-tek4` from the every-verdict support module)
    **Context:** found by `beadloom-tek4` (hand-off F1) after its change landed the judged-only sentence; reproduced by the coordinator at `f82c16e8`.
    **Issue:** the report prints `` `unchecked` counts the nodes that declare a document and contribute no pair; the other verdicts count the 2 row(s) the check judged. `` and, two lines below, `All judged documentation is up to date; 1 row(s) exempt by declaration, not judged.` The note's words are #442's (sync-check SPEC, the line under the table), written before the ruling; `tek4` left them because #440's Expected keeps the whole-project report byte-identical where the rule is not involved, and here it is involved.
    **Expected:** the note counts what the check read — `the other verdicts count the N row(s) the check read` — and, when exempt rows exist, names them apart (`… the N row(s) the check read: M judged, K exempt by declaration`), from the same closing-sentence object `tek4` built, so the note and the sentence share one vocabulary. Rule first on one point: whether the no-exempt note also moves its verb from 'judged' to 'read', or keeps its bytes.
    **Workaround:** read the sentence, not the note.
    **Bead:** `beadloom-b4ql` (filed by the coordinator on 2026-10-26 from the `tek4` hand-off F1; S4 by the owner's rule — a false word in the report; wave 1 before `btyv` by `waves` at `f82c16e8`, shared `cli`; the no-exempt verb: the owner chose variant B on 2026-10-27 (question 6), landing in `x1dl` (#465); landed `58a45dd8` 2026-10-28 with #465 — the no-exempt note reads `the other verdicts count the N row(s) the check read`, the three no-exempt goldens, this bead's feature and unit rows and the #420 step moved by the named line)
    **measured_on:** 2026-10-26 9.0.0 (`f82c16e8`), 2026-10-28 (`58a45dd8`)

    **Closed 2026-12-16.** Verified in `beadloom-b4ql` at `26a87656`.

458. [2026-10-26] [MEDIUM] `waves` derives no work item for beads their parent holds by the tracker's parent-child edge, says so in a false sentence and leaves the running work uncompared; through the blocker step it derives a childless review bead as the work item

    **Severity:** medium (a false sentence about the tracker, and the comparison against running work that #453 made correct is skipped for every plan of this epic whose beads share no blocker; the first line does say `running work not compared`)
    **Command:** `beadloom waves gy2n flt2` (and `waves gy2n x5jx`, `waves tek4`, `waves tek4 gy2n`) at `cd553f2a` on this repository's tracker, bd 1.0.4
    **Context:** `beadloom-ba9w` holds 267 beads by `parent-child` dependency edges (`bd show beadloom-ba9w --json`: `dependents` 267, all `parent-child`; `bd show --json` and `bd list --all --json` carry a `parent` field beside every such edge and no `parent_id` key at all — the coordinator's first reading, 'every bead's `parent_id` is null', was false and is corrected here on 2026-10-26 from the `btyv` hand-off); `beadloom waves --parent beadloom-ba9w` reads that closure and answers `42 wave(s) for 47 bead(s), 938 serialisation(s), 47 against 1 running bead(s)`. Found by `beadloom-dgaq` (hand-off F2) in its fixture replay over the live tracker; re-measured by the coordinator.
    **Issue:** without `--parent`, each of the four plans prints `Ready under this plan's work item and not in it:` / `no work item in this census contains every bead the plan was asked about, so there is no one population to hold the list against` and `In progress under this plan's work item, and compared against it:` / `NOT COMPARED — no work item was derived for this plan, so no bead already in progress beside it could be found or compared`, first line `running work not compared` — while the parent of both beads holds them one edge away. When the asked beads share a blocker the derivation does find a work item through it: the replay of `waves 3x0f tek4` named `beadloom-d5i5`, a review bead with no child, as the work item (`every ready bead under beadloom-d5i5 is in this plan (1 of 26 bead(s) under beadloom-d5i5 are ready)`), so 'under' is said of a bead nothing is under, and the 26 are its blockers.
    **Expected:** the candidate work items are reached by the same parent-child edges `--parent` reads, so a plan of two beads of one epic derives that epic (or the narrowest slice holding both) and is compared against its running work; a bead with no parent-child closure of its own is never a work item, and the blocker step only extends a closure. The SPEC's rule in words — parent-child closure plus one step of blockers, narrowest first — is unchanged.
    **Cause (found by `beadloom-btyv`, fixed at `7de551c8`):** two defects, neither the one the entry guessed. (a) The four plans were typed with short ids; `_read_bead` in `services/commands/waves.py` kept the typed id although `bd show gy2n` answers `beadloom-gy2n`, so no candidate of the full-id census contained them — typed in full, `waves beadloom-gy2n beadloom-flt2` derived `beadloom-ba9w` at the same code. (b) `_populations` in `application/waves/population.py` made every census bead a candidate, and a childless bead's closure is its blockers alone, so the narrowest closure holding a one-bead plan was `d5i5`'s (28) or `7bi4`'s (29) over the epic's (275) — the class of #275 (`beadloom-jd2g`, closed 2026-10-26 as fixed here). After the fix a plan names each bead by the id bd answers with, a candidate is a bead the census names as some bead's parent, the blocker step only widens a candidate, and `--parent ba9w` derives what `--parent beadloom-ba9w` derives. A plan that changes can move its exit code either way: the false `focus-document` failure goes (1 → 0), the running work now compared can add `running_not_compared` (0 → 1).
    **Workaround:** pass `--parent <work-item>` on every plan.
    **Bead:** `beadloom-btyv` (filed by the coordinator on 2026-10-26 from the `dgaq` hand-off F2; S4 by the owner's rule — a false sentence in the plan; after `tek4`, which shares `cli`; landed `7de551c8` and `237caccb` 2026-10-26)
    **measured_on:** 2026-10-26 9.0.0 (`cd553f2a`; bd 1.0.4)

    **Closed 2026-12-16.** Verified in `beadloom-btyv` at `7de551c8`, `237caccb`.

457. [2026-10-25] [LOW] the Gate attributes to a bead a finding that holds on its commit's base too

    **Severity:** low (the line states its rule — `by the files its commits changed` — and nothing in it is false; what it leaves out is that the finding predates the commit)
    **Command:** `beadloom ci` in the gate worktree of `8d46c1de` (`scratchpad/3x0f/gate_ci.txt` line 16 and line 82)
    **Context:** `beadloom-3x0f`'s commit added two lines to `docs/domains/infrastructure/README.md`; that README has no `## Features` heading at `a14872c2` (the commit's base) and none at `8d46c1de`, measured by the coordinator with `git show <rev>:docs/domains/infrastructure/README.md`.
    **Issue:** the ownership report reads `owned by beadloom-3x0f: 1 finding(s), by the files its commits changed`, and the one finding is `missing_sections: infrastructure: the document is missing section(s) its peers carry — Features`, which the base carries unchanged. A reader of the verdict takes the bead to have introduced a finding it did not touch; the 928 unattributed findings beside it are the same kind of pre-existing debt, named differently only because no claimed commit touched their files.
    **Expected:** rule first, the owner's word before code: the ownership report compares a finding against the commits' base (`scope_base`, D-S1d) and names a finding that holds on the base too as `pre-existing on the base` apart from the bead's own, with both counts on the line (`owned by <bead>: 0 new finding(s), 1 pre-existing on <base> among the files its commits changed`); the JSON `claims` entry carries both numbers. The coordinator's recommendation is to adopt the rule.
    **Workaround:** read the finding's file against the base by hand.
    **Bead:** `beadloom-5hp4` — #400 (2026-10-24, `ky4s`: a pre-existing lint warning attributed to the bead that edited the node's SPEC) is the same class, found by the coordinator on 2026-10-26 while filing the `dgaq` hand-off; `beadloom-x5jx`, filed 2026-10-25, is closed as folded into it, and this entry keeps the measurement; S5, rule first
    **measured_on:** 2026-10-25 9.0.0 (the gate run's tee at `8d46c1de`; the heading's absence on both revisions by the coordinator)

    **Closed 2026-12-16.** Covered by #400. Verified in `beadloom-5hp4` at `2964a069`. Related records `beadloom-x5jx`.

455. [2026-10-25] [MEDIUM] `sync-check` counts declared documents it has no row for and names none of them

    **Severity:** medium (a number the reader cannot reconcile with the rows under it: 3 declared, 2 rows, no word on the third; the owner ruled on 2026-10-25 that a `docs:` entry is never dropped silently and the counts add up — `sync-check` is the surface the ruling did not name; the coordinator flags it for an S4 re-rank)
    **Command:** `beadloom sync-check`, `--json` and `--report` at `8d46c1de` over `scratchpad/3x0f/fx/ref` (node `added` declares `[../NOTES.md, README.md]`, `docs/README.md` absent) and over `scratchpad/3x0f/fx/txt` (node `added` declares `[x.txt]`, `docs/x.txt` on disk)
    **Context:** after `beadloom-3x0f` (#449) `reindex`, `doctor` and `lint` refuse `../NOTES.md` by name, and `doctor` names `docs/x.txt` as declared and not indexed. `sync-check` is unchanged by that bead on purpose (its `docsync.py` was `m0eg`'s file).
    **Issue:** on `fx/ref` the check prints `[missing] added: docs/README.md`, the closing line `2 row(s): 1 ok, 0 stale, 1 missing …`, and `--json` `summary.declared_docs: 3`, `unchecked: []`; nothing names `../NOTES.md`. On `fx/txt` the check prints one `[ok]` row, `1 row(s)` and `declared_docs: 2`; nothing names `docs/x.txt`, which is accepted, exists and is no document the index reads. In both the count exceeds the rows and the output does not say by what.
    **Expected:** the summary carries `refused_docs` (the entries `reindex` refused) beside `declared_docs`, and the human, `--json` and `--report` outputs name each declared entry the count holds and no row shows, with its reason (`refused: outside docs/`, `not a document type the index reads`), so `declared_docs` = rows + named entries on every run; one rule with #449's `refused_docs` table; exit codes unchanged.
    **Workaround:** run `beadloom doctor` beside `sync-check`; since #449 it names both kinds.
    **Bead:** `beadloom-gy2n` (filed by the coordinator on 2026-10-25 from the `3x0f` hand-off F1 and its unmeasured item, both measured by the coordinator; S4 by the owner's ruling of 2026-10-27 (question 1: a number the reader cannot reconcile with the rows is a false number); P1, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 at `8abfe4d7`, claimed 2026-10-28; the code landed `f1e1db03` on 2026-10-28 by the dev agent alone on the tree (17 files: `summary.refused_docs` beside `declared_docs`, a top-level `declared_without_row` list, a `[warn] <ref>: <entry> (<why>)` line per named entry in the human output and a `### Declared documents no row shows` section in the report; three reasons — `refused: outside docs/`, `not a document type the index reads`, `on disk, not read by the last reindex`; the closing line's row count and the exit codes unchanged; the identity asserted over both fixtures and this repository; 5 scenarios, 14 tests, all red first; this repository's outputs byte-identical save the two new JSON lines); the clean room and the gate worktree NOT built — the disk-space STOP (#471) at 14 GiB, the suite run on the tree instead, 17 260 passed, 0 failed; the STOP lifted the same day after the owner freed 88 GB — the clean room 17 214 passed over 17 files (191 skipped, 48 of them `self_check` for the room carries no git), the gate worktree at `f1e1db03` `ci` rc 0 with `beadloom-gy2n owns no finding: 0 introduced, 1 present before this commit` and nine parts 17 255 passed, 150 skipped, 12 xfailed, 0 failed; VERIFIED; closed 2026-10-28; fifteen calls in CONTEXT; findings F2–F5 filed as #516–#519)
    **measured_on:** 2026-10-25 9.0.0 (`measured by beadloom 9.0.0 from /Users/v.zoologov/beadloom/src/beadloom` at `8d46c1de`, two fixtures), 2026-10-28 (`f1e1db03`, the dev agent)

    **Closed 2026-12-16.** Verified in `beadloom-gy2n` at `f1e1db03`.

453. [2026-10-25] [MEDIUM] `waves` said a bead could run beside a running one that it serialises when both are in the plan

    **Severity:** medium (a false planning verdict the coordinator acted on: two agents edited one working tree at once)
    **Command:** `beadloom waves beadloom-3x0f beadloom-tek4` at `2f99ca11` with `beadloom-m0eg` in progress; `beadloom waves beadloom-m0eg beadloom-3x0f` at `f89629e9`
    **Context:** the coordinator planning after the owner's rulings; `beadloom-m0eg`'s hand-off reported the serialisation and its gate covered its own commit only.
    **Issue:** the first plan said `2 wave(s) for 2 bead(s), 1 serialisation(s), 2 against 1 running bead(s)`, `Wave 1: beadloom-3x0f`, `Wave 2: beadloom-tek4`, with no finding against the running bead; `3x0f` was launched beside `m0eg` on it. The second plan, over the same pair as plan beads, says `1 serialisation(s)` with the row `beadloom-3x0f | beadloom-m0eg — shared_node: axes-section`. The two beads' notes also share the refs `sync-check` and `doc-sync`. The comparison against a running bead missed a shared node the in-plan comparison finds.
    **Expected:** one scope derivation and one comparison for every pair, in-plan or against a running bead; the `N against M running bead(s)` line is followed by the same `shared_node` rows when they exist; red first: two beads sharing a node, one in progress outside the plan, the serialisation reported; the two measured plans reproduced in a fixture; waves DOC/SPEC. The bead names whether the derivation or the comparison differed.
    **Workaround:** run `waves` over the running bead and the candidate together before launching beside it.
    **Bead:** `beadloom-dgaq` (filed by the coordinator on 2026-10-25; S4; `d5i5` pass 3 and `7bi4` depend on it; after `3x0f` and `tek4` in the shape `waves` gives)
    **measured_on:** 2026-10-25 9.0.0 (two `waves` runs by the coordinator at `2f99ca11` and `f89629e9`)

    **Closed 2026-12-16.** Verified in `beadloom-dgaq` at `cd553f2a`.

450. [2026-10-25] [MEDIUM] a report says 'up to date' of a row it did not check

    **Severity:** medium (a verdict the check did not reach: the row's own line says `not checked`, the closing sentence says up to date)
    **Command:** `beadloom sync-check --report --ref excused --project <git copy of the every-verdict fixture>` beside `beadloom sync-check --ref excused` and `beadloom sync-update excused </dev/null`
    **Context:** `beadloom-i72n` judgement call 3, put to the owner on 2026-10-25 and ruled; re-measured by the coordinator at `2f99ca11`.
    **Issue:** `sync-check --ref excused` prints `[exempt] excused: excused/ACTIVE.md <-> src/excused/excused.py (not checked: ACTIVE.md records progress within a bead, not what the code is; …)` and `1 row(s): 0 ok, … 1 exempt`; `--report --ref excused` counts `| ok | 0 |`, `| exempt | 1 |` and closes `All documentation of excused is up to date.`, rc 0. `sync-update excused` says it honestly: `Named and left: 1 row(s) an attestation cannot bring current: … (exempt) — exempt from freshness by declaration, so there is nothing to attest`, no 'up to date'. #419's Expected (ok or exempt earns the sentence) and #395's ruling (ok only) disagreed in one word; #440 (`ea6c`) asked for an explicit line over zero rows from the same object.
    **Expected:** the owner's ruling: 'up to date' is said only of what was judged — ok rows — and never of exempt rows; the report names what it did not judge; one rule across `sync-check` and `sync-update`. The closing sentence is one object: all judged rows ok and no exempt → unchanged; ok and exempt rows → `All judged documentation{of_clause} is up to date; N row(s) exempt by declaration, not judged.` (the bead fixes the words and records them); only exempt rows → no 'up to date', the explicit line; zero rows → `No pair read{of_clause}; nothing judged.` (#440's words, folded in); the whole-project sentence follows the same rule; exit codes, `--json`, `--porcelain`, plain output unchanged; SPEC #419 and #442 sections amended; CHANGELOG Fixed (#450, #440).
    **Workaround:** read the verdict table above the sentence; an `exempt` count beside `ok 0` means nothing was judged.
    **Bead:** `beadloom-tek4` (filed by the coordinator on 2026-10-25 on the owner's ruling; S4; `ea6c` / #440 folded in; `d5i5` pass 3 and `7bi4` depend on it)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `2f99ca11`; four runs by the coordinator, `scratchpad/coord-q1-excused.txt`)

    **Closed 2026-12-16.** Verified in `beadloom-tek4` at `f82c16e8`.

449. [2026-10-25] [MEDIUM] a declared document outside the docs directory vanishes without a word

    **Severity:** medium (ruled 2026-10-25: doctor's `no doc linked` is a false word of the graph and `declared_docs` a number the rows do not add up to; the silence is a defect of the ruled contract)
    **Command:** `beadloom sync-check --project <copy of the reference fixture>` after node `added` is given `docs: [../NOTES.md, README.md]` with both files at the project root, committed, reindexed; `sync-check --json`; `doctor`; `ctx added`
    **Context:** `beadloom-f4ij` hand-off finding F3 (read from `read_declared_docs`), measured by the coordinator at `e0ded298`.
    **Issue:** `sync-check` prints `[missing] added: docs/README.md (declared in the graph, not on disk)` and no row for `../NOTES.md`; `--json` says `declared_docs: 3` over two rows and `unchecked: []`; `doctor` says `[warn] Node 'added' has no doc linked.`; `ctx added` says the TO-BE space holds no document. The sync-check SPEC (about line 721) says a `sync_state` row names its document relative to the docs directory, so `README.md` → `docs/README.md` is the contract and that row is true; the `../NOTES.md` entry is dropped with no word, and the declared count does not add up to the rows.
    **Expected:** RULE FIRST, the owner decides: (1) a `docs:` entry may point outside the docs directory (a service's root `README.md` is a common case) — the pair is indexed and judged like any other; or (2) it may not — `reindex`, `doctor` and `lint` name the entry and the node with an error and never drop it silently. Either way `declared_docs` equals the rows plus the named refusals, and doctor says `no doc linked` only of a node that declares none; the `docs:` contract written into the architecture-model guide; red first over both spellings.
    **Workaround:** declare documents under the docs directory only; compare `declared_docs` with the row count by hand.
    **Ruling:** the owner, 2026-10-25: Beadloom is spec-driven and the documentation path is one clear place — `docs_dir` (default `docs/`, configurable in `.beadloom/config.yml`); a `docs:` entry resolving outside it is refused by name (entry and node) at `reindex`, `doctor` and `lint`, never dropped; `declared_docs` equals rows plus named refusals; doctor says `no doc linked` only of a node declaring none; `README.md` → `docs/README.md` stays the contract and the architecture-model guide states it.
    **Bead:** `beadloom-3x0f` (filed by the coordinator on 2026-10-25 from the `f4ij` hand-off; re-ranked S4 on the ruling; `d5i5` pass 3 and `7bi4` depend on it)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `e0ded298`; one build and four runs by the coordinator, `scratchpad/coord-f3`)

    **Closed 2026-12-16.** Verified in `beadloom-3x0f` at `8d46c1de`.

447. [2026-10-25] [MEDIUM] `sync-update <ref>` says all docs are up to date while the ref's own reference document has drifted

    **Severity:** medium (a false user-visible verdict about the ref's own documentation; the row that would contradict it is not printed)
    **Command:** `beadloom sync-update steady --project <the #445 fixture: docs/steady.md with a watches=graph marker, baselined, the graph moved> </dev/null`; `beadloom sync-update steady --check --project <the same>`
    **Context:** `beadloom-f4ij` hand-off finding F2 (read from `_attest_interactively`), measured by the coordinator at `e0ded298` over the coord-f1 fixture.
    **Issue:** `sync-check --ref steady` prints `[ok] steady: steady.md <-> src/steady/steady.py` and `[warn] docs/steady.md (surface drift: watches=graph; run `beadloom sync-update docs/steady.md`)`. `sync-update steady` with stdin closed prints the `[ok]` row, `All docs for steady are up to date.` and the closing line, rc 0 — no reference row, a sentence false of steady's own document. `sync-update steady --check` prints the `[ok]` row and the closing line, no reference row, no sentence. #445 (`f4ij`, `e0ded298`) fixed the same verdict on `sync-check --report --ref` through `CheckPopulation.references_of`; sync-update's sentence still reads pair rows only.
    **Expected:** `sync-update <ref>` and `--check` print the ref's own reference rows (the rows `references_of` picks) through the same line sync-check prints, and the interactive sentence is withheld while any of them is not ok; the #395 ok-only rule for pair rows kept; no second copy of the rule; the row's own remedy is the instruction; red first over the #445 shape (drifted and re-baselined), a guard for an undeclared reference document; `--yes`, whole-project and sync-check outputs byte-identical save the row.
    **Workaround:** run `beadloom sync-check --ref <ref>` beside `sync-update`; its `[warn] <doc> (surface drift …)` row is the truth the sentence hides.
    **Bead:** `beadloom-m0eg` (filed by the coordinator on 2026-10-25 from the `f4ij` hand-off; S4; `d5i5` pass 3 and `7bi4` depend on it)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `e0ded298`; three runs by the coordinator)

    **Closed 2026-12-16.** Verified in `beadloom-m0eg` at `f89629e9`.

445. [2026-10-25] [MEDIUM] a narrowed report says 'All documentation of steady is up to date' while it lists steady's own document as drifted

    **Severity:** medium (a false user-visible verdict: the sentence names the ref, and a document the ref declares is drifted in the same report)
    **Command:** `beadloom sync-check --report --ref steady --project <git copy of the reference fixture, docs/steady.md given a first line `<!-- beadloom:watches=graph -->`, baselined, then a node appended to graph.yml>`
    **Context:** `beadloom-i72n` hand-off finding F1 (read from `_discover_reference_docs` in `doc_sync/engine.py`, which scans every `*.md` under the docs dir), measured by the coordinator at `9b11e922`.
    **Issue:** the narrowed report counts `ok | 1`, lists the project's 3 reference documents (`surface_drift | 2`, `ok | 1`), names `[warn] docs/steady.md (surface drift: watches=graph; run `beadloom sync-update docs/steady.md`)` under `### surface_drift rows` — and closes `All documentation of steady is up to date.`, rc 0. `docs/steady.md` is the document `graph.yml` declares for `steady`. The plain `sync-check --ref steady` prints the same `[warn] docs/steady.md` row above `Sync check of steady: 1 row(s): 1 ok`. The whole-project report withholds its sentence over the same drift. #442 (`i72n` call 1) let the reference rows decide the whole-project sentence only, because the narrowed report labels the drift as the project's; that holds for a reference document no ref declares and fails for one the ref declares.
    **Expected:** a reference row whose document is one of the ref's declared documents belongs to the ref's population and withholds `All documentation of <ref> is up to date.` as the project's reference rows withhold the project's sentence; the report says so in true words — the ref's reference rows counted and named as the ref's, or the sentence withheld with the drifted document named as the ref's (the bead picks, records the call); `--staged` reads the same way; one rule in one place (`CheckPopulation` or the engine's reference discovery knows which ref a reference document belongs to); a guard that an undeclared reference document's drift still does not withhold the narrowed sentence; whole-project reports byte-identical; SPEC, cli-commands DOC, CHANGELOG Fixed.
    **Workaround:** read the `### surface_drift rows` block before the closing sentence; a document named there that the ref declares makes the sentence false.
    **Bead:** `beadloom-f4ij` (filed by the coordinator on 2026-10-25 from the `i72n` hand-off; S4; `d5i5` pass 3 and `7bi4` depend on it)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `9b11e922`; one build and five runs by the coordinator, `scratchpad/coord-f1/f1-after.txt`)

    **Closed 2026-12-16.** Verified in `beadloom-f4ij` at `e0ded298`.

442. [2026-10-25] [MEDIUM] a narrowed report says 'All documentation is up to date' about one ref while the project is red

    **Severity:** medium (a false user-visible verdict: the sentence names no population, so a reader takes it as the project's; the project exits 2 at the same moment)
    **Command:** `beadloom sync-check --report --ref steady --project <git copy of the every-verdict fixture>` (line 16) beside `beadloom sync-check --project <the same>; echo $?`
    **Context:** `beadloom-d5i5` pass 2 Major 1 (on `qi3l`, `rrx9`), re-measured by the coordinator at `3ea05391`.
    **Issue:** the narrowed report is headed `## Beadloom Doc Sync Report of steady`, counts `ok | 1`, and closes `All documentation is up to date.` rc 0, while the whole project exits 2 over a missing and a stale pair; over the reference fixture the same command withholds the sentence because the project's `docs/overview.md` drifted although steady's row is ok — so the sentence is judged over one population's pairs and another's reference rows and names neither. The scenario at line 57 of `the_sync_check_report_names_every_verdict_and_its_population.feature` requires the false sentence. Nitpick 4 of the same review: a double blank line after the stale-remedy line.
    **Expected:** the closing sentence is built from `CheckPopulation` — `All documentation of <ref> is up to date.` / `… of the staged pairs …`, judged over the narrowed pair rows; the project's reference drift either applies to the whole-project sentence only or is stated separately as the project's (rulings (5) #421 and (9) #425), never silently withheld; `sync-update`'s `All docs for <ref> are up to date.` read beside it as one rule; whole-project reports byte-identical; the double blank line removed; SPEC, cli-commands DOC, CHANGELOG Fixed.
    **Workaround:** read the heading's `of <ref>` as the sentence's scope; check the exit code of the whole-project run.
    **Bead:** `beadloom-i72n` (filed by the coordinator on 2026-10-25 from the d5i5 pass-2 review; S4; `d5i5` pass 3 and `7bi4` depend on it)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`, tree at `3ea05391`; two runs by the coordinator)

    **Closed 2026-12-16.** Verified in `beadloom-i72n` at `9b11e922`.

440. [2026-10-25] [LOW] an empty `--report` withholds its verdict and says nothing in its place

    **Severity:** low (nothing false is printed; a withheld verdict that is an absence rather than a statement)
    **Command:** `beadloom sync-check --report --ref NOPE --project <every-verdict fixture>`
    **Context:** #419 judgement call 6 (`qi3l`, 2026-10-25): 'up to date' needs at least one row and no unchecked node, so it is withheld over zero rows; the owner ruled on 2026-10-25 to keep it withheld and to say so.
    **Issue:** the empty narrowed report ends with its zero-count table and the unchecked note; no line says that nothing was judged, so the report reads like silence.
    **Expected:** one explicit line from the same closing-line object, naming the population (`CheckPopulation.of_clause`) and 'nothing judged', on every zero-row report (narrowed and whole-project); the every-verdict and reference whole-project reports byte-identical; `--json` and plain unchanged; SPEC, cli-commands DOC, CHANGELOG Fixed.
    **Workaround:** read the zero counts.
    **Bead:** `beadloom-ea6c`, closed 2026-10-25 as folded into #450 `beadloom-tek4` (one closing-line object writes the zero-row line and the exempt-row sentence; S4 there)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`)

    **Closed 2026-12-16.** Covered by #450. Verified in `beadloom-tek4` at `f82c16e8`. Related records `beadloom-ea6c`.

426. [2026-10-25] [HIGH] the shipped GitHub action's sync-check step dies at exit 2 before it records the code, so `fail-on-stale: false` and the report comment are false words

    **Severity:** high (the S1 gates-that-lie class on the shipped CI surface: the action's default `fail-on-stale: false` promises an advisory run and cannot deliver one; the `comment: true` report is never posted over the very pairs it exists to show; measured on the step's shape, not yet on GitHub)
    **Command:** `bash --noprofile --norc -eo pipefail step.sh` where `step.sh` is the two lines of the `sync-check` step with an exit-2 command in place of `beadloom sync-check --porcelain`; GitHub runs `shell: bash` with exactly those flags
    **Context:** reported 2026-10-25 by `beadloom-p6d4` (S4W4) as finding 1, read from `ci-templates/action.yml` lines 23–28; measured by the coordinator on 2026-10-25: step rc 2 and an empty `$GITHUB_OUTPUT`; the same script without `-e` exits 0 and writes `exit_code=2`.
    **Issue:** the step runs `beadloom sync-check --porcelain > /dev/null 2>&1` and then `echo "exit_code=$?" >> "$GITHUB_OUTPUT"` under `shell: bash`; at exit 2 `-e` ends the step before the echo, so the step fails regardless of `fail-on-stale`, the comment step (no `always()`) is skipped and the report written one line earlier is never posted, and the `fail-on-stale == 'true' && exit_code == '2'` step never runs.
    **Expected:** the step captures the exit code without ending and writes it on every exit; the comment step posts the report whether or not a pair is stale (still skipped on cancellation); the fail step reads the recorded code and the input's description says what it does over a missing pair (fails too — #424's words); a test runs the step's script text, extracted from the action file, under GitHub's bash flags with a fake `beadloom` exiting 0, 1 and 2, asserting the step's rc and the recorded line; the existing ci-templates tests audited; the action's input descriptions, the ci-templates documents and CHANGELOG Fixed state the mechanism; measured on GitHub if a PR of this slice can carry it (the repository's own workflows do not use the action — say so).
    **Workaround:** `fail-on-stale: true` gives the behaviour the step actually has; there is no workaround for the missing comment.
    **Bead:** `beadloom-7sdl` (filed by the coordinator on 2026-10-25 from the `p6d4` hand-back; S4, a false word on the shipped CI surface)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `28554b5b`; the step's shape under `bash -eo pipefail`, locally)

    **Closed 2026-12-16.** Verified in `beadloom-7sdl` at `775441b4`.

425. [2026-10-25] [MEDIUM] `sync-check --report` never shows the reference-document rows, so 'up to date' can print beside a drifted reference document

    **Severity:** medium (a false green verdict in the report over the second population the plain run prints; read from the code by the reporting bead, not yet measured — the fixing bead measures it first)
    **Command:** `beadloom sync-check --report` over a project whose reference document's watched surface drifted, beside the plain `beadloom sync-check`
    **Context:** reported 2026-10-25 by `beadloom-qi3l` (S4) as finding F4 while making the report count every pair verdict (#419) at `a39a555b`.
    **Issue:** the report reads the pair rows and not the rows `check_reference_drift` produces — the `[ok]`/drift rows the plain run prints first, `summary.surface_drift` and `references` in `--json`; so the report's 'up to date' sentence is decided over the pairs alone.
    **Expected:** the report carries the reference rows — a count beside the pair table naming the population (reference documents; #421 decides their narrowing), and a section listing each drifted reference document in the plain run's words through the same formatter; 'up to date' prints only when the reference rows are clean too; the whole-project report over a project without reference documents is byte-identical to #419's; scenarios over a reference-bearing fixture (drifted and clean, plain beside report) and a guard over the every-verdict fixture.
    **Workaround:** read the plain `beadloom sync-check`.
    **Bead:** `beadloom-rrx9` (filed by the coordinator on 2026-10-25 from the `qi3l` hand-back; S4, a false verdict — measure first)
    **measured_on:** — (read from the code at `a39a555b`; to be measured by the bead)

    **Closed 2026-12-16.** Verified in `beadloom-rrx9` at `73564924`.

424. [2026-10-25] [MEDIUM] the CI guide's exit-code bullets for `sync-check` say 0 is 'all documentation is up to date' and 2 is 'stale documentation found'

    **Severity:** medium (two false sentences in a guide under the unreleased version: exit 0 also covers unverified, incomplete, doc_changed, exempt and unchecked rows, and exit 2 is also returned over a missing pair)
    **Command:** read `docs/guides/ci-setup.md`, the `Exit codes:` list under the sync-check example (lines 502–505 at `a39a555b`)
    **Context:** reported 2026-10-25 by `beadloom-qi3l` (S4) as finding F2 in its consumers audit; confirmed by the coordinator at `a39a555b`.
    **Issue:** the bullets read `0 — all documentation is up to date`, `1 — error (database not found, etc.)`, `2 — stale documentation found`; measured on the every-verdict fixture (S4), 2 is returned for stale and missing pairs, and 0 over unverified, incomplete, doc_changed, exempt and unchecked rows.
    **Expected:** the three bullets state what each code covers in sync-check's vocabulary (2: a stale or missing pair; 0: no stale or missing pair, the other verdicts counted and printed without moving the code; 1: the run could not judge), read against the sync-check SPEC and the CLI's exit-code table so the three agree; the example block re-read beside the #419 report shape; the exit-code policy itself is Q2 and is not changed here. Tech-writer, docs only.
    **Workaround:** read `beadloom sync-check --help` and the sync-check SPEC.
    **Bead:** `beadloom-p6d4` (filed by the coordinator on 2026-10-25 from the `qi3l` hand-back; S4W4 tech-writer)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `a39a555b`)

    **Closed 2026-12-16.** Verified in `beadloom-p6d4` at `28554b5b`.

420. [2026-10-25] [LOW] a narrowed sync-check run that matches no pair prints `No sync pairs found` without the ref or the staging

    **Severity:** low (an unnamed population in the one sentence a narrowed run prints when it matched nothing; the same flag prints a sentence or a counted lead depending on whether the project declares reference documents)
    **Command:** `beadloom sync-check --ref gone --staged` over a git copy of `tests/support/every_verdict_project.py`; `beadloom sync-check --ref NOPE` over the fixture and over this repository
    **Context:** reported 2026-10-24 by `beadloom-vb4b` (S4) as finding F1; measured by the coordinator on 2026-10-25 at `4c78afcc`.
    **Issue:** over the fixture, which declares no reference documents, `--ref gone --staged` prints `No sync pairs found; measured by beadloom 9.0.0 from …` — no ref, no staging — while `--json` carries `"scope": "ref:gone+staged"`; over this repository, which declares reference documents, `--ref NOPE` prints the eleven reference rows and then `Sync check of NOPE: 0 row(s): …`; `sync-update NOPE --check` prints `No sync pairs found for NOPE.`.
    **Expected:** a narrowed run that matched no pair prints its lead from the same `CheckPopulation` #412 introduced (`Sync check of <ref>: 0 row(s): …` with the project's reach clause), whether or not the project declares reference documents; `sync-update`'s empty sentence takes its words from the same object; the whole-project sentence over a project with no pairs keeps its words; `--json` unchanged; scenarios over the fixture and over a reference-bearing fixture hold it, plus a guard that the whole-project empty sentence is byte-identical.
    **Workaround:** read `--json`'s `scope`.
    **Bead:** `beadloom-tnyn` (filed by the coordinator on 2026-10-25 from the `vb4b` hand-back; S4, the #412 class)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `4c78afcc`)

    **Closed 2026-12-16.** Verified in `beadloom-tnyn` at `cd214c6d`.

419. [2026-10-25] [MEDIUM] `sync-check --report` says 'All documentation is up to date.' over a missing pair and counts only ok, stale and doc_changed

    **Severity:** medium (a false green verdict in the Markdown report, the #395 class: a missing, unverified, exempt or incomplete pair is absent from the status table, and the report closes 'All documentation is up to date.' whenever no row is stale)
    **Command:** `beadloom sync-check --report --ref gone` and `beadloom sync-check --report` over `tests/support/every_verdict_project.py`
    **Context:** reported 2026-10-24 by `beadloom-vb4b` (S4) as finding F3 (the heading names no population; the table counts only OK and Stale); the coordinator measured the verdict on 2026-10-25 at `4c78afcc`.
    **Issue:** the whole-project report over 8 rows (2 ok, 1 stale, 1 missing, 1 unverified, 1 exempt, 1 incomplete, 1 doc_changed) prints a status table of OK 2, Stale 1, Document changed 1 — four rows invisible; `--report --ref gone` over one missing pair prints OK 0, Stale 0 and 'All documentation is up to date.'; the heading `## Beadloom Doc Sync Report` names neither the ref nor the staging.
    **Expected:** the status table carries one row per verdict in sync-check's vocabulary and order; the 'up to date' sentence prints only when every row is ok or exempt; a missing, unverified, incomplete or doc_changed pair gets a section as the stale pairs do, or one table of the pairs that need attention, each with its verdict and reason; the heading names the population through #412's `CheckPopulation`, the same words as the human lead; a scenario over the every-verdict fixture holds the table, the sentence and the narrowed heading; the report's consumers are audited for the new rows; sync-check SPEC, cli.md, CHANGELOG Fixed.
    **Workaround:** read `beadloom sync-check` without `--report`.
    **Bead:** `beadloom-qi3l` (filed by the coordinator on 2026-10-25 from the `vb4b` hand-back; S4, a false verdict)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `4c78afcc`)

    **Closed 2026-12-16.** Verified in `beadloom-qi3l` at `a39a555b`.

416. [2026-10-24] [LOW] the CHANGELOG's #390 entry states the badge order without `unchecked` after #409 placed it

    **Severity:** low (a sentence under the unreleased version that the shipped code will contradict: a reader of the release note meets two orders for one badge)
    **Command:** read `CHANGELOG.md`'s #390 (ky4s) entry beside its #409 (ndzb) entry
    **Context:** reported 2026-10-24 by `beadloom-ndzb` (S4), which added its own entry and left `ky4s`'s untouched (finding 4).
    **Issue:** the #390 entry says the badge names the worst row 'in the order `missing` > `stale` > `incomplete` > `unverified` > `doc_changed` > `exempt` > `ok`'; since `5f0e9d65` the order places `unchecked` after `incomplete`; its sentence about the document whose code is gone predates the not-checked case.
    **Expected:** the #390 entry states the order as it will ship and names the #409 entry for the addition; its gone-code sentence is re-read against #409 so the two entries do not describe one document differently; nothing else in the file moves. Tech-writer, CHANGELOG.md only.
    **Workaround:** read the #409 entry.
    **Bead:** `beadloom-mtmh` (filed by the coordinator on 2026-10-24 from the `ndzb` hand-back; S4W3)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5f0e9d65`)

    **Closed 2026-12-16.** Verified in `beadloom-mtmh` at `42cfdbcb`.

413. [2026-10-24] [MEDIUM] the portal badge's coverage figure reads 100% for a node with no Python file at depth 0

    **Severity:** medium (a false number on the portal: a node whose code is Vue, TypeScript, Go, nested one directory down or absent reads 'coverage 100%' on every badge that shows the figure; #409 hid it on the not-checked badge only)
    **Command:** the portal badge over a node whose source directory holds no `*.py` file at depth 0
    **Context:** reported 2026-10-24 by `beadloom-ndzb` (S4), which omitted the figure on a `not checked` badge because 100% contradicted 'no indexed code' (judgement call 4), and found the same figure on every other badge of such a node (finding 1).
    **Issue:** `application/site/published_docs.py` `_node_coverage_pct` counts only `*.py` files directly in the source directory and returns 100.0 when it finds none.
    **Expected:** the figure counts the files the index holds for the node (every language the index parses, at any depth), its label names the population (the test fixes the words — e.g. `coverage 72% — 13 of 18 indexed files documented`), and when the index holds no file for the node the figure is omitted and the badge says why, never 100%; integration tests over a nested-Python node, a Vue/TS node and an empty node, red first; a guard that an ordinary Python node's percentage is unchanged; if a portal data file carries the percentage, Breaking with an upgrade step, else Fixed; site-generation SPEC, vitepress-site guide, `cli.md`, CHANGELOG.
    **Workaround:** none; read `beadloom status` for a node's coverage.
    **Bead:** `beadloom-ect0` (filed by the coordinator on 2026-10-24 from the `ndzb` hand-back; S4 — a false number; placement flagged to the owner)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5f0e9d65`)

    **Closed 2026-12-16.** Verified in `beadloom-ect0` at `c4695920`.

412. [2026-10-24] [LOW] `sync-check --ref` and `--staged` count narrowed rows under a lead that names no ref and report the project's reach unlabelled

    **Severity:** low (the #410 sentence on another command: two populations in one line, the second unlabelled, and a lead that does not say the rows were narrowed; the numbers are true)
    **Command:** `beadloom sync-check --ref gone` over `tests/support/every_verdict_project.py`; the same with `--staged`
    **Context:** reported 2026-10-24 by `beadloom-3z7d` (S4) after giving `sync-update`'s per-ref lines and the MCP `summary` the labelled clause (`95552230`); `sync-check`'s own line was outside that bead.
    **Issue:** measured at `95552230`: `Sync check: 1 row(s): 0 ok, 0 stale, 1 missing, 0 unverified, 0 exempt, 0 incomplete, 0 doc_changed; untracked check read: 6 file(s) under 7 source(s), 20 extension(s), depth unlimited`; the `--json` summary has `total` 1 beside `untracked_check.files` 6 and `declared_docs` 7, with no field that says the rows were narrowed.
    **Expected:** a narrowed line names its population in its lead (`Sync check of <ref>:`, the lead `sync-update` already uses, and an equivalent for `--staged`) and labels the reach clause as the project's through the same function #410 introduced (`population_line`, `PROJECT_REACH_CLAUSE`) — one copy of the words; the whole-project line is byte-identical before and after; `--json` carries a field that names the population so the numbers read beside each other (the coordinator proposes `scope`; the owner may rename); scenarios over the every-verdict fixture for `--ref` and `--staged`, human and JSON, red first; sync-check SPEC, `cli.md`, the cli-commands DOC and CHANGELOG follow.
    **Workaround:** run `beadloom sync-check` without `--ref` for the project's line.
    **Bead:** `beadloom-vb4b` (filed by the coordinator on 2026-10-24 from the `3z7d` hand-back; S4, the #410 class; the JSON field flagged to the owner)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `95552230`)

    **Closed 2026-12-16.** Verified in `beadloom-vb4b` at `4c78afcc`.

410. [2026-10-24] [LOW] a per-ref closing line of `sync-update` reports the project's untracked-check reach beside one ref's count without saying so

    **Severity:** low (two populations in one sentence, the second unlabelled: a reader takes the project's reach as the ref's; the numbers are true, the attribution is not stated — the #181/#187 wording rule)
    **Command:** `beadloom sync-update gone --yes` over `tests/support/every_verdict_project.py`
    **Context:** reported 2026-10-24 by the `d5i5` review (Minor 2) over `71f2c0a7`; the line is `closing_line`/`population_line` of `application/ref_attestation.py`, printed by every per-ref mode since `9r6o`, `pnpr` and `9xb1`, and returned by the MCP tool as `summary`.
    **Issue:** measured: `Sync check of gone: 1 row(s) …; untracked check read: 6 file(s) under 7 source(s)` — the first clause counts one ref, the second counts the whole project.
    **Expected:** on a per-ref line the reach clause names its population in words (the project's), so each number says what it counts; the whole-project line is unchanged; the MCP `summary` follows through the same function (the twin-build test holds it); the wording test covers the per-ref form, red first; the sentences in sync-check SPEC, `cli.md` and `mcp.md` that quote the line follow.
    **Workaround:** read `beadloom sync-check` for the project's reach.
    **Bead:** `beadloom-3z7d` (filed by the coordinator on 2026-10-24 from the `d5i5` review; S4 — the coordinator chose labelling over dropping the clause, flagged to the owner)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `9d5110f4`)

    **Closed 2026-12-16.** Verified in `beadloom-3z7d` at `95552230`.

409. [2026-10-24] [MEDIUM] the portal's published-docs badge calls a document whose node declares a source with no indexed code under it 'reference — not tied to a code symbol'

    **Severity:** medium (a false word on the portal against the #390 ruling: the node declares `source:`, so the document is tied to code the index did not find, and `sync-check` says so in a `[warn] … (not checked: …)` row the badge never reads; 9.0.0 does the same under its old `untracked` token — unfinished work under the ruling, not a regression)
    **Command:** `beadloom reindex` then `beadloom sync-check` and the portal's badge over `tests/support/every_verdict_project.py`
    **Context:** reported 2026-10-24 by the `d5i5` review (Major 1) over `71f2c0a7`; `ky4s` (`29c19f79` + `4d6797b6`) built the badge over `check_sync`'s pair rows only.
    **Issue:** measured: `sync-check` prints `[warn] gone: gone.md (not checked: no indexed code under 'src/gone/')`; the badge for `gone.md` reads `📘 reference — overview/guide, not tied to a code symbol`. The 'not checked' rows come from `find_unchecked_doc_nodes`, which `_rows_by_doc` / `build_published_docs` do not call.
    **Expected:** under the #390 ruling (sync-check's words, one code path) a document whose node declares a source and has no indexed code under it is badged with sync-check's 'not checked' word and its reason, read from the same function; 'reference' stays for a document whose node declares no source; the order places 'not checked' where `ky4s`'s judgement call (3) put the unchecked class; a scenario over the every-verdict fixture after a reindex asserts the badge against sync-check's row for the same document; site-dashboard SPEC / published-docs DOC and `cli.md`'s badge sentence follow.
    **Workaround:** read `beadloom sync-check`'s `[warn] … (not checked: …)` rows.
    **Bead:** `beadloom-ndzb` (filed by the coordinator on 2026-10-24 from the `d5i5` review; S4, no new word — the #390 ruling)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `9d5110f4`)

    **Closed 2026-12-16.** Verified in `beadloom-ndzb` at `5f0e9d65`.

403. [2026-10-24] [MEDIUM] the MCP `mark_synced` tool crashes over a missing pair and attests exempt and doc_changed pairs as current

    **Severity:** medium (a false attestation on the MCP surface: a pair the #395 rule names and leaves is recorded as current by the tool, so the index then reads ok for a pair nobody brought current; over a `missing` pair the tool raises instead of answering)
    **Command:** the MCP `mark_synced` tool over `tests/support/every_verdict_project.py`
    **Context:** found 2026-10-24 by `beadloom-pnpr` (S4) over `e971d126` while making every CLI `sync-update` mode follow the #395 rule; the MCP surface was outside that bead's file.
    **Issue:** the tool calls `mark_synced_by_ref` with no scope. Measured: `sqlite3.IntegrityError` (NOT NULL `sync_state.code_hash_at_sync`) over a missing pair — the crash the CLI had before `28a45c20` — and `exempt` and `doc_changed` pairs attested as current.
    **Expected:** the owner's #395 ruling applied to the MCP surface (one reader, one attesting function for every surface): the tool reads the ref's pairs through the CLI's reader with the section requirements and attests through the function `pnpr` made (lifted to the application layer if the lint boundaries require), so it attests stale and unverified pairs only and names missing (no row written), exempt, doc_changed and incomplete in its result, counted by verdict like the CLI's closing line. The MCP documentation's `mark_synced` entry and the sync-check SPEC's surfaces sentence follow.
    **Workaround:** attest from the CLI with `beadloom sync-update <ref> --yes`.
    **Bead:** `beadloom-9xb1` (filed by the coordinator on 2026-10-24 from the `pnpr` hand-back; S4, reviewed by `d5i5`; `waves`: before `xr2i`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `28a45c20`)

    **Closed 2026-12-16.** Verified in `beadloom-9xb1` at `5c4c8f06`.

400. [2026-10-24] [LOW] the Gate's ownership report attributes a lint warning that existed before the commit to the bead that edited the node's SPEC

    **Severity:** low (an attribution that reads as cause: `features-have-bound-tests` on `doc-shape` was there before `ky4s` — the warning count is 62 before and after — and the report names `ky4s` its owner because the commit edited the node's SPEC)
    **Command:** `beadloom ci` over a commit that edits a file of a node carrying a pre-existing lint warning
    **Context:** found 2026-10-24 by `beadloom-ky4s` (S4) in its Gate run over `29c19f79`.
    **Issue:** the ownership report attributes a finding to the bead whose commit touched the node's files, without asking whether the same finding stood on the node before the commit. A bead that edits one caller list in a SPEC is named the owner of the node's missing scenario binding.
    **Expected:** a rule the owner gives before code — either the report compares each finding against the base (the same finding on the same node before the commit is 'present before', not owned), or its words state proximity, not cause ('on a node this bead touched; present before this commit'). The Gate SPEC's ownership rule follows.
    **Workaround:** read the lint warning count before and after.
    **Bead:** `beadloom-5hp4` (filed by the coordinator on 2026-10-24 from the `ky4s` hand-back; rule (a) by the owner's ruling of 2026-10-27 (question 2): the report compares each finding against the commit's base and names a finding present there `present before this commit`, not owned; the Gate SPEC's ownership rule follows; re-ranked S4 (`owned by <bead>` over a finding it did not introduce is a false word), P1, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; #457 folded in; the report's exact words are read before the fix; wave 1 at `4641487d`, claimed 2026-10-27; landed `2964a069` on 2026-10-28 by the dev agent alone on the tree: the base is the merge-base of HEAD and `scope_base`, checked out as a detached temporary worktree and run through the same steps under the current code; a finding matched one for one by kind, rule, severity, node, files and message (digit runs as one number) reads `present before this commit` and is owned by no bead; a base the Gate cannot read reads `not compared against the base: <reason>` and owns nothing; both counts on the owned line and in the JSON claim (`introduced`, `present_before`, `not_compared`), a `comparison` entry; 4 scenarios red first, 15 integration tests; this repository's `ci` at `2964a069`: `compared against 68e8aa8d`, `ryfg` 29 introduced, 929 present before and unattributed; a third instance measured on the way: in a depth-1 clone the boundary commit reads as adding every file, so the old code told `bd-1` `owned by bd-1: 7 finding(s)` — `not compared against the base … and this clone is shallow` now; `owned` under Breaking in CHANGELOG and `public-api.md` item 4 (call 13); closed)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `29c19f79`), 2026-10-28 (`2964a069`)

    **Closed 2026-12-16.** Verified in `beadloom-5hp4` at `2964a069`.

399. [2026-10-24] [MEDIUM] `sync-update <ref> --yes` over a pair whose code file is gone crashes with IntegrityError, rc 1, empty stdout

    **Severity:** medium (a crash with no word on the one command that attests: the user asks to bring a ref current and gets a traceback; `beadloom-y1ew` held the `--pair` form since BDL-076 and the plain `--yes` form does the same)
    **Command:** `beadloom sync-update <ref> --yes` (also `--pair <doc>`, `--code <file>`) over a ref holding a `missing` pair
    **Context:** found again 2026-10-24 by `beadloom-9r6o` (S4) over `6cd53c60` in its audit of the `sync-update` modes; measured the same on the released 9.0.0.
    **Issue:** the attesting path writes a `sync_state` row for every pair of the ref, and a `missing` pair has no code hash to record, so SQLite refuses the row: `sqlite3.IntegrityError: NOT NULL constraint failed: sync_state.code_hash_at_sync`, rc 1, nothing on stdout.
    **Expected:** #395's rule applied: a `missing` pair is named — the gone code file and the edit that retires the pair — and never attested, so no row is written and the attestation of the ref's other pairs proceeds; the closing line states what was attested and what was named.
    **Workaround:** remove the gone file from the document's `code:` list (or the graph node's) and `beadloom reindex`, then attest.
    **Bead:** `beadloom-y1ew` (BDL-076's bead, amended by the coordinator on 2026-10-24 with the `--yes` and `--code` forms; depends on `beadloom-pnpr`, which carries the rule; closes with it or is re-measured against it)
    **measured_on:** 2026-10-24 9.0.0 (the released 9.0.0 and the S4 code at `6cd53c60`)

    **Closed 2026-12-16.** Covered by #395. Verified in `beadloom-pnpr` at `28a45c20`. Related records `beadloom-y1ew`.

396. [2026-10-24] [MEDIUM] `waves` calls `check_sync` without `section_requirements`, so an incomplete pair is fresh to it, and no list names the callers that skip the requirements on purpose

    **Severity:** medium (a verdict surface misses a verdict class: a pair `sync-check` reads `incomplete` is fresh to `beadloom waves`; the same omission #390 found in the portal's badge, which `ky4s` closes for that one caller)
    **Command:** `beadloom waves <ids>` over a project whose document in scope lacks a required section
    **Context:** found 2026-10-24 by `beadloom-9r6o` (S4) over `6cd53c60` while making `sync-update --check` pass the requirements `sync-check` passes (its 'five surfaces').
    **Issue:** `waves.py` calls `check_sync` with no `section_requirements`, so the incomplete verdict cannot arise there; nothing in code names the callers that skip the requirements deliberately, so a reader cannot tell an omission from a choice, and a new caller that passes nothing is not red.
    **Expected:** derived by the coordinator from the owner's #390 ruling (the badge and `sync-check` are one code path) and flagged to the owner: the project's section requirements are read once by the loader the CLI uses, every `check_sync` caller passes them — `waves` first — or is named in one place with its reason, and a test enumerates the callers so a nameless new one is red; every caller in `src/` audited and each one's choice reported. The sync-check SPEC's section-requirements paragraph and `cli.md`'s waves section follow.
    **Workaround:** read `beadloom sync-check` for the incomplete pairs; `waves` is not it.
    **Bead:** `beadloom-xr2i` (filed by the coordinator on 2026-10-24 from the `9r6o` hand-back; S4, reviewed by `d5i5`; wave 3 after `ky4s` and `pnpr`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `f990f5f3`)

    **Closed 2026-12-16.** Verified in `beadloom-xr2i` at `9d5110f4`.

395. [2026-10-24] [MEDIUM] `sync-update`'s attesting modes judge by `stale` alone: 'All docs for <ref> are up to date.' over a missing, unverified, exempt, doc_changed or incomplete pair

    **Severity:** medium (false words of the false-stale family's mirror on the command that attests: 'up to date' over a Gate-blocking `missing` pair; `--all --yes` closes 'no pair is still stale' with such a pair left and never reached)
    **Command:** `beadloom sync-update <ref>` (interactive), `--yes`, `--all --yes`, `--pair`, `--code` over a project with one pair of each verdict (`tests/support/every_verdict_project.py`)
    **Context:** found 2026-10-24 by `beadloom-9r6o` (S4) over `6cd53c60` in the audit of the other `sync-update` modes #394 asked for; `--check` is fixed by `f990f5f3`, the attesting modes were outside that bead's rule.
    **Issue:** (a) the interactive run prints 'All docs for <ref> are up to date.' when no pair is `stale`, whatever the other pairs read; (b) `--all --yes` selects refs by `status == stale` only, so a ref whose only bad pair is `missing` is never reached, and the run closes 'Re-checked after attesting: no pair is still stale.' with that pair left; (c) `--yes` over unverified, exempt or incomplete refs says 'no pair … is stale, so no document has been revised' and names no other verdict; (d) the attesting and interactive paths call `run_sync_check` without the section requirements `sync-check` and `--check` pass, so `incomplete` never reaches them; (e) the reference-doc row is worded `[warn] … (surface drift: …)` by `sync-check` and `[surface drift] … watches …` by `--check`; (f) `--yes` over a `missing` pair crashes (#399, `y1ew`).
    **Expected:** the owner's rule of 2026-10-24 (the coordinator's proposal accepted): every `sync-update` mode reads its pairs through the one reader with the CLI's section requirements, prints each pair's row through `sync-check`'s formatter, and attests only what an attestation can bring current — `stale` (the person read the document against the moved code) and `unverified` (the person records the baseline) — while the others are named and left: `missing` names the gone file and the edit that retires the pair, `exempt` is named as exempt, `doc_changed` names the reindex, `incomplete` names the missing sections; `--all` selects every ref holding an attestable or a named pair; 'up to date' only when every pair reads ok; the closing line counts by verdict and states what was attested, what was named and what remains. The sync-check SPEC, doc-sync README, `cli.md` and the cli-commands DOC follow.
    **Workaround:** read `beadloom sync-check` first and attest by `--pair`.
    **Bead:** `beadloom-pnpr` (filed by the coordinator on 2026-10-24 from the `9r6o` hand-back; S4, rule-first, reviewed by `d5i5`; wave 2 after `ky4s`; `y1ew` and `s5kx` depend on it)
    **measured_on:** 2026-10-24 9.0.0 (the released 9.0.0 for (f); the S4 code at `f990f5f3` for the rest)

    **Closed 2026-12-16.** Verified in `beadloom-pnpr` at `28a45c20`.

394. [2026-10-24] [MEDIUM] `sync-update --check` prints `[ok]` for a missing or unverified pair

    **Severity:** medium (a false word: a `missing` pair blocks the Gate and the command that shows what would be attested calls it ok)
    **Command:** `beadloom sync-update --check` over a project with a `missing` or `unverified` pair
    **Context:** found 2026-10-24 by `beadloom-597t` (S4) over `924ee84d` while giving the `doc_changed` verdict its own row in that mode.
    **Issue:** `services/commands/docsync.py`'s `--check` mode has rows for ok, stale and (since `597t`) doc changed; every other verdict falls into `[ok]`.
    **Expected:** the owner's standing rule of the family applied: each row names the pair's own verdict in `sync-check`'s vocabulary through the same formatter, the closing line counts by verdict; the other `sync-update` modes audited for the same shape.
    **Workaround:** read `beadloom sync-check` for the verdict.
    **Bead:** `beadloom-9r6o` (filed by the coordinator on 2026-10-24 from the `597t` hand-back; S4, reviewed by `d5i5`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5711e41c`)

    **Closed 2026-12-16.** Verified in `beadloom-9r6o` at `f990f5f3`.

393. [2026-10-24] [MEDIUM] the separator check that read most of the index clean emits only NOT_RUN rows, so the partly-run rule still calls it 'not run'

    **Severity:** medium (a false word of the #387 family left after the fix: a check that read three of four tables is named 'not run'; `9 check(s) clean; 1 check(s) not run (index_separator)` on vvxy's fixture)
    **Command:** `beadloom doctor` over an index with one unreadable table and clean others
    **Context:** found 2026-10-24 by `beadloom-2hd2` (S4) while applying the owner's #387 rule, which classifies a check by its rows.
    **Issue:** `_check_index_separator` (`application/doctor.py` at `cd55434b`) emits no OK row when it has a NOT_RUN row — a clean table leaves no row — so the row set says nothing about the tables it read, and `checks_partly_run` cannot name it. Before S4 the check printed `[ok] Every indexed path is POSIX.` for a clean index, so the fact of reading was once a row.
    **Expected:** derived from the owner's #387 ruling (the rule applies to what the check did, not to whether it found something): a check that read something states what it read in an OK row beside its NOT_RUN rows — the separator check names the tables it read — so the row set carries the fact and the check reads partly run; a check that read nothing stays 'not run'; every other check that can emit NOT_RUN audited for the same gap. The doctor SPEC and `cli.md` follow.
    **Workaround:** read the NOT_RUN row's text, which names the tables read.
    **Bead:** `beadloom-2w8u` (filed by the coordinator on 2026-10-24 from the `2hd2` hand-back; S4, reviewed by `d5i5`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `cd55434b`)

    **Closed 2026-12-16.** Verified in `beadloom-2w8u` at `215a0ff7`.

392. [2026-10-24] [MEDIUM] a document edited after the index, over unchanged code, reads `stale (hash_changed)` on every pair until a reindex

    **Severity:** medium (a false word of the false-stale family: the user has just brought a document current and `sync-check` answers `stale`, exit 2, for every pair of it; the remedy is a reindex, which the row does not name; the same on the released 9.0.0)
    **Command:** edit a document alone, then `beadloom sync-check` before `beadloom reindex`
    **Context:** observed independently on 2026-10-24 by `beadloom-n2io` (S4W, the monorepo fixture) and `beadloom-3tnn` (S4: 21 pairs of `docs/domains/doc-sync/README.md` after a document-only edit). The coordinator first judged it the process's design (CLAUDE.md prescribes the reindex) and withdrew that on the owner's question: the fact is right, the word is not.
    **Issue:** the engine compares the document's current hash with the recorded one and names any difference `stale (hash_changed)`, whether the code moved after the document or the document after the code. In the second case nothing is stale — the document is newer than the code it describes — and after a reindex the pair reads ok (5lnh's rule resets the code baseline when the document's hash differs). So the only effect of the verdict is a false word and a false exit 2 between the edit and the reindex.
    **Expected:** the owner's rule of 2026-10-24: such a pair is not stale; its row carries a reason of its own (the document changed after the index was built) and names the reindex; the summary line counts those rows in a bucket of their own; a row of that kind alone does not move the exit code to 2; one reader serves `sync-check`, `--since`, `sync-update`, the MCP rows and the pre-commit hook; `status`'s stale count excludes them. The doc-sync documents, `cli.md`, `mcp.md` and `public-api.md` (an exit-code move) follow.
    **Workaround:** `beadloom reindex` after editing a document, before `sync-check`.
    **Bead:** `beadloom-597t` (filed by the coordinator on 2026-10-24; S4, the rule given by the owner the same day; reviewed by `d5i5`)
    **measured_on:** 2026-10-24 9.0.0 (the released 9.0.0 and the S4 code at `cdf043cb`)

    **Closed 2026-12-16.** Verified in `beadloom-597t` at `5711e41c`.

390. [2026-10-24] [MEDIUM] the portal's published-docs badge calls a document whose pair is missing, unverified or exempt 'reference — not tied to a code symbol'

    **Severity:** medium (a false verdict on the portal: a `missing` pair blocks the Gate and reads as 'reference' on the page; an `unverified` or `exempt` pair reads the same; the answer also depends on the order of the document's rows)
    **Command:** `beadloom site` (the published-docs pages' badge) over a project with a document whose pair is `missing`, `unverified` or `exempt`
    **Context:** found 2026-10-24 by `beadloom-3tnn` (S4) over `bed92840` while making the published-docs reason docstring state what the code does — and the code does this.
    **Issue:** `application/site/published_docs.py` `build_published_docs` (at `cdf043cb`) names a document `reference — not tied to a code symbol` whenever its chosen row is neither `stale` nor `ok`, so `unverified`, `missing` and `exempt` rows all read as reference. The chosen row depends on order: a later stale row wins, otherwise the first row stands. Since `qvmp` moved sibling pairs to `unverified`, more documents read as reference. The badge also calls `check_sync` without `section_requirements`, unlike the CLI, so `incomplete` rows never reach it — 'the same code path as sync-check' holds only in part.
    **Expected:** a rule the owner gives before code — the coordinator's proposal: the badge names the row's own verdict, the document's worst recorded verdict in the order missing > stale > incomplete > unverified > ok, `exempt` named as exempt, and 'reference' only for a document tied to no code; the badge reads `check_sync` with the `section_requirements` the CLI passes. The site-generation SPEC's badge rule and `docs/guides/vitepress-site.md` follow.
    **Workaround:** read `beadloom sync-check` for the verdict; the badge is not it.
    **Bead:** `beadloom-ky4s` (filed by the coordinator on 2026-10-24 from the `3tnn` hand-back; S4, rule-first, reviewed by `d5i5`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `cdf043cb`)

    **Closed 2026-12-16.** Verified in `beadloom-ky4s` at `29c19f79`, `4d6797b6`.

389. [2026-10-24] [LOW] three strings inside the code still describe the pre-S4 behaviour

    **Severity:** low (no verdict is false: two docstrings and one legend label lag the code; the git-root DOC and the overview line already say the current thing, so the code's own words disagree with the documents that describe it)
    **Command:** `grep -n "git show" src/beadloom/infrastructure/git_root.py src/beadloom/services/commands/docsync.py`; the portal's graph viewer legend
    **Context:** found 2026-10-24 by `beadloom-n2io` (S4W) over `3b9c3621` while bringing the documents to the S4 code: three hand-offs addressed to the tech-writer live in code, which that role does not edit (`docs/` only), so they were reported and left.
    **Issue:** (1) `infrastructure/git_root.py:7` and `services/commands/docsync.py:449` (at `03f7344e`) say `sync-check --since` reads the other side through `git show`; since S4 it reads `git cat-file --filters` (`doc_sync/engine.py:1028`), and the git-root DOC was changed to say so — the docstrings now contradict the DOC. (2) The viewer legend `stale docs` (`site_scaffold/.vitepress/theme/entities/graph-nodes/model/node.js:25,75`) kept the document wording after `r9t5` made the portal count pairs (entry 362); the overview line says pairs, the legend says docs. (3) `site/published_docs.py`'s reason docstring, `qvmp`'s hand-off, describes the reason as it was before S4.
    **Expected:** the docstrings name `git cat-file --filters`; the legend uses the overview line's wording; the published-docs docstring states what the code does now; the legend label pinned by a test.
    **Workaround:** none needed — the documents under `docs/` are right; the code's own words are what lag.
    **Bead:** `beadloom-3tnn` (filed by the coordinator on 2026-10-24 from the S4W hand-back; S4, reviewed by `d5i5`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `03f7344e`)

    **Closed 2026-12-16.** Verified in `beadloom-3tnn` at `cdf043cb`.

387. [2026-10-24] [MEDIUM] doctor's closing line and the portal's Doctor card call a check that ran in part 'not run' while still counting its warnings

    **Severity:** medium (a population line that contradicts itself: `0 check(s): 0 error(s), 2 warning(s), 0 info; 1 check(s) not run (index_separator)` counts two warnings from zero checks; the card says the same through the same function)
    **Command:** `beadloom doctor` over an index with two backslash paths in readable tables and one table it cannot read
    **Context:** found 2026-10-24 by `beadloom-law7` (fourth run) over `940715cc`, ruling on `beadloom-zw6d`'s judgement call (f): since `zw6d` the separator check keeps the warnings of the tables it read beside the NOT_RUN row for the table it could not, and `checks_not_run` names any check with a NOT_RUN row.
    **Issue:** `application/doctor.py` :882–:883 and :893 (at `c0c27f4a`): `doctor_summary` leaves a check named by `checks_not_run` out of N while its warning rows stay in the counts; the portal's card reads the same names.
    **Expected:** the reviewer's rule, to be confirmed by the owner before code — a check whose rows are all NOT_RUN is 'not run'; a check with both kinds of row is counted among the checks that ran and named in a 'partly run' clause (`10 check(s): 0 error(s), 2 warning(s), 0 info; 1 check(s) partly run (index_separator)`); `doctor_summary` and the card read it through one shared function beside `checks_not_run`; the Gate already says PARTLY CHECKED for the issue log; red first by assertion on the pinned shape; the doctor SPEC, the site-generation SPEC and `dashboard-data.md` follow.
    **Workaround:** read the rows above the closing line.
    **Bead:** `beadloom-2hd2` (filed by the coordinator on 2026-10-24 from the fourth `law7` run; S4, after `n2io` lands, reviewed by `beadloom-d5i5`, which `7bi4` depends on; the rule asked of the owner)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `c0c27f4a`)

    **Closed 2026-12-16.** Verified in `beadloom-2hd2` at `3ce52112`, `cd55434b`.

384. [2026-10-24] [MEDIUM] the portal's Doctor card reads PASS over a check doctor did not run, and the separator check drops earlier tables' findings when a later one cannot be read

    **Severity:** medium (a surface that states a population doctor did not measure — the card says `PASS`, `0 errors, 0 warnings` while `doctor_summary` on the same index says one check was not run; the ruled rule of #316/#374 is that a verdict names what it did not run)
    **Command:** `beadloom site` (or the dashboard data file) on the monorepo fixture with a `code_imports` table lacking `file_path`
    **Context:** found 2026-10-24 by `beadloom-law7` (third run) over `60a1f566`; both halves follow `beadloom-mgux`'s `Severity.NOT_RUN` and `beadloom-vvxy`'s separator change — neither account named the portal.
    **Issue:** `application/site/dashboard/gate_metrics.py` (:109–:125) and `status_cards.py` (:78–:88) ignore `NOT_RUN`: `doctor_summary` reads `9 check(s) clean; 1 check(s) not run (index_separator)` while the card reads `ok`, `PASS`, `0 errors, 0 warnings`. `application/doctor.py` :354 (at `5129ab73`): the separator check drops the backslash findings already gathered for earlier tables when a later table cannot be read (vvxy's judgement call d, no reason given).
    **Expected:** the card carries the not-run count and names and is not `PASS` when a check was not run (the Gate's word, `not run` beside the verdict, as `beadloom ci` prints it); `by_severity` carries `not_run`; the separator check keeps the findings found and adds the `NOT_RUN` row for the table not read, both named in the closing clause; red first by assertion.
    **Workaround:** read `beadloom doctor`'s closing line, not the card.
    **Bead:** `beadloom-zw6d` (filed by the coordinator on 2026-10-24 from the third `law7` run; S4, before the fourth run, which depends on it)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `60a1f566`)

    **Closed 2026-12-16.** Verified in `beadloom-zw6d` at `c0c27f4a`.

383. [2026-10-24] [HIGH] the Go import resolver attributes a package import by source alone, so an annotated Go file has two owners in one graph

    **Severity:** high (a false edge in the graph: one file attributed to two nodes in one run — the #342 class `beadloom-swov` closed for every other resolver; `sync-check`, `why`, `lint` and the viewer all read the edge as real)
    **Command:** `beadloom reindex` on a three-node Go project with `berths.go` annotated `// beadloom:domain=anchor`
    **Context:** found 2026-10-24 by `beadloom-law7` (third run) over `60a1f566` while reading the sentence `beadloom-mgux` added to the graph README (:135) — "a Go package, a Swift target and the folders of a declared JVM package name a directory, so no annotation can claim them"; for Go the reason is false. Reviewer's probe: the session scratchpad, `law7-run3/probe/go_owner.py`.
    **Issue:** `graph/import_resolver.py` `resolve_go_import` (:1021–:1051 at `5129ab73`) finds the package's first non-test `.go` file and asks `infrastructure/repository.get_owning_ref_id` for its owner — the most specific `source` — while the indexer reads `// beadloom:` annotations in Go and `FileOwnership.owner_of` is the ruled one ownership rule since `swov`. On the fixture the edges are `anchor → ledger` (the file's own import, by its annotation) and `ledger → berths` (the import of that file's package, by its source). The resolver's docstring still says "the one ownership rule". Swift (:1087) and the JVM (:1127) look up folders, so the sentence holds for them.
    **Expected:** `resolve_go_import` takes `*, owners: FileOwnership | None = None` like the relative and JVM resolvers and answers through `owners.owner_of(...)`; the caller passes the run's `owners`; one owner on the fixture, the annotation's, red first by assertion; the docstring and the README sentence say what the code does (Go: a file's owner; Swift and the JVM: a directory no annotation can claim).
    **Workaround:** do not annotate a Go file away from its package's node.
    **Bead:** `beadloom-4epc` (filed by the coordinator on 2026-10-24 from the third `law7` run, fix (a) under the owner's no-half-measures directive; S4, before the fourth run, which depends on it)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `60a1f566`)

    **Closed 2026-12-16.** Verified in `beadloom-4epc` at `06823793`.

380. [2026-10-23] [MEDIUM] `doctor`'s source-coverage check answers OK over a locked index through two catch-all handlers, and the separator check raises where the two narrowed checks say not run

    **Severity:** medium (a `[ok]` row for a check that did not run — the class the S4R re-run named for `doctor`'s symbol-drift and stale-sync checks and `beadloom-mgux` closed for those two; the same code keeps two more, and one of them is reached over a locked `sync_state`, so the Gate's `doctor` leg can print OK over an index it could not read)
    **Command:** `beadloom doctor` over an index another process holds locked
    **Context:** found 2026-10-23 on the S4 code (`features/BDL-083` at `4db202e8`) by `beadloom-mgux` while narrowing the two handlers its bead named; the pin of `beadloom-vc0c` judges handlers that name `OperationalError` and, since `mgux`, leaves catch-all handlers outside with a stated reason — these two are therefore invisible to it.
    **Issue:** `application/doctor.py` `_check_source_coverage` keeps two `except Exception` handlers that answer OK: one around `PRAGMA database_list` ("Could not determine project root — skipping"), one around `check_source_coverage` ("Source coverage check failed — skipping."); `mgux`'s probe reached the second over a locked `sync_state`. The separator check of `beadloom-vc0c` raises on a lock, while the two narrowed checks report `Severity.NOT_RUN` — two answers to one condition in one command.
    **Expected:** by the ruled rule of `vc0c`/`mgux`: a handler around an index read reads only the missing table as the empty index; any other `sqlite3.OperationalError` becomes a `NOT_RUN` row that names the error, left out of N and named in `doctor_summary`'s closing clause; the separator check answers the same way; red first by assertion with `tests/support/locked_index.py`; the pin's count follows and its docstring still says why catch-all handlers are outside it.
    **Workaround:** close the other process's hold on the index before `doctor`.
    **Bead:** `beadloom-vvxy` (filed by the coordinator on 2026-10-23 from the hand-back of `beadloom-mgux`; S4, before the third `law7` run, which depends on it)
    **measured_on:** 2026-10-23 9.0.0 (the S4 code at `4db202e8`)

    **Closed 2026-12-16.** Verified in `beadloom-vvxy` at `5129ab73`.

377. [2026-10-21] [MEDIUM] `beadloom watch` watches four fixed folders, so on a monorepo it watches no code folder; two watcher filters and a second language mapping beside it

    **Severity:** medium (on a project whose code lives under `frontend/` and `backend/`, the first client's shape, `beadloom watch` and the TUI's watcher never see a code edit and reindex nothing; the docs-audit language fact counts languages the index does not read and misses `.mjs`, `.cjs`, `.vue`, `.kts`, `.mm`)
    **Command:** `beadloom watch` on the monorepo fixture, then an edit under `frontend/`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `a5a81ed8`) by `beadloom-gzla` (entry 376) while making every reader take the index's extension list.
    **Issue:** `application/watcher._get_watch_paths` watches `docs`, `src`, `lib` and `app` rather than the project's `scan_paths`; `_filter_relevant` and `tui/file_watcher._filter_paths` are two copies of one filter; `doc_sync/audit._EXT_TO_LANGUAGE` disagrees with `reindex/unread_code.LANGUAGE_OF`.
    **Expected:** the watchers watch the scan paths the index reads, docs paths included, and name them in their first line (N path(s) watched); one filter serves both; the audit's language fact reads the index's one mapping; reproduced red first on the monorepo fixture (the watched paths name `frontend/` and `backend/`, a `.ts` edit under `frontend/` triggers a reindex) and on a tree with `.mjs` and `.vue` (the audit's count equals the index's).
    **Workaround:** run `beadloom reindex` by hand after an edit outside `src/`.
    **Bead:** `beadloom-ywff` (filed by the coordinator on 2026-10-21 from the hand-back of entry 376; S4, before the S4R re-run)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `a5a81ed8`)

    **Closed 2026-12-16.** Verified in `beadloom-ywff` at `a7782d38`, `68630f88`.

376. [2026-10-21] [MEDIUM] four lists say which files are code, and the onboarding scanner's differs from the index's

    **Severity:** medium (`init` scans a different set of files than the index reads: the scanner's list has `.rb` and lacks `.mjs`, `.cjs`, `.kts`, `.swift` and the C family, so a bootstrapped graph can name files the index never pairs and miss files it does; the two watchers keep lists of their own, and the reindex walk is a second walk with the same list)
    **Command:** `beadloom init --bootstrap` on a project with a `.mjs` or `.swift` file, then `beadloom reindex` and `sync-check`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `ec45810c`) by `beadloom-m9b6` (entry 375) while making the untracked check read the index's own list (`infrastructure/scan_paths.CODE_EXTENSIONS`, 20 extensions, and `scan_code_files`).
    **Issue:** `onboarding/scanner/constants.py` keeps a second `_CODE_EXTENSIONS`, `tui/file_watcher.py` and `application/watcher.py` each a `_WATCH_EXTENSIONS`, and `reindex/indexing._index_code_files` walks the tree itself rather than through `scan_code_files`.
    **Expected:** one list and one walk, read by every reader; the scanner changes to the index's set and the change in what `init` scans is measured and stated on this repository and on the monorepo fixture; a test pins every module to the one list, red while any copy exists.
    **Workaround:** none; a file of an extension the scanner skips is added to the graph by hand.
    **Bead:** `beadloom-gzla` (filed by the coordinator on 2026-10-21 from the hand-back of entry 375; S4, before the S4R re-run)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `ec45810c`)

    **Closed 2026-12-16.** Verified in `beadloom-gzla` at `a5a81ed8`.

375. [2026-10-21] [HIGH] `sync-check` reports no untracked file for a committed source file that is not a `*.py` directly in the node's directory

    **Severity:** high (a committed `.ts` file under a node's source, or a `.py` file in a subdirectory, reads rc 0 with no `untracked_files` row until a reindex, and the population line counts the rows without it; the first client's monorepo is TypeScript, so it is a false fresh on the project class the tool is adopted on; the Gate reindexes first, a plain `sync-check` does not)
    **Command:** `git add <node-source>/new.ts && git commit`, then `beadloom sync-check` with no reindex
    **Context:** found 2026-10-21 by S4T (`beadloom-7hlj`) on `68e8aa8d` and on the S4 code at `0f504a9b` alike, so it predates S4 and is no regression; seen while re-running entry 348's Command, whose own case was frontend files.
    **Issue:** `check_source_coverage` (`doc_sync/engine.py`) lists `*.py` files directly in a node's source directory and nothing else, so the untracked check never sees a file of another language or at a deeper level; `reindex --full` then shows one row more.
    **Expected:** the check reads every file the index would read, every configured language's extensions, at any depth under the node's source, the owner rule of entry 347 deciding whose file it is and the test rules of entries 349 and 366 excluding tests; its details and population line state what it read (N file(s) under the source, M extension(s)); reproduced red first on the monorepo fixture with a committed `.ts` under a frontend node and a `.py` in a subdirectory of a backend node, both reported with rc 2 before and after `reindex --full`; the rule is agreed with the owner before code.
    **Workaround:** run `beadloom reindex` before `sync-check`, as the Gate does.
    **Bead:** `beadloom-m9b6` (filed by the coordinator on 2026-10-21 from the S4T hand-back; S4, P1, after S4T, reviewed by `beadloom-pbi2` before S4W; code waits for the owner's ruling)
    **measured_on:** 2026-10-21 9.0.0 (`68e8aa8d` and the S4 code at `0f504a9b`)

    **Closed 2026-12-16.** Verified in `beadloom-m9b6` at `27eca605`, `ec45810c`.

374. [2026-10-21] [HIGH] no verdict names the beadloom that produced it, so a released binary ahead of the tree's on PATH measures the tree with another instrument and nothing says so

    **Severity:** high (the S1 family, a gate that lies: a `uv tool install` of the released 9.0.0 at 10:00 put `~/.local/bin/beadloom` ahead of `.venv/bin` on PATH, and from then on every plain `beadloom` call in this checkout ran the released code against the branch's tree and index; the coordinator's `landing-check` answered `No such command`, a bead's first attestations re-ran the defect it was fixing, and two of the three observations behind entry 372 had most likely run the same way)
    **Command:** `beadloom sync-check`, `beadloom ci`, `beadloom sync-update`, `beadloom landing-check`, every command with a verdict
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `5ebe55f6`) by `beadloom-e8ds` (entry 372), which noticed that the README's pairs with `scope_check.py` and `axes_section.py` read ok again after its own narrowed attestation, and traced it to the binary on PATH; the symlink `~/.local/bin/beadloom` is dated 2026-10-21 10:00.
    **Issue:** a verdict reads the same whichever beadloom computed it; the version is printed by `--version` only, and no command compares the running beadloom with the one the project's own environment resolves.
    **Expected:** every command that prints a verdict or a population line names its instrument in that line, `beadloom <version> from <import path>`, in the plain output, the JSON (an `instrument` key), the hook line and the Gate summary alike; and when the project's own environment (`.venv/bin/beadloom`, or the beadloom its lockfile pins) resolves a different beadloom than the running one, the command prints one line saying so before the verdict, exit code unchanged (whether the Gate blocks on it is the owner's call); reproduced red first by assertion on a verdict line with no instrument and on a fake project environment whose beadloom differs from the running one.
    **Workaround:** call `.venv/bin/beadloom` (or `uv run beadloom`) by path in this checkout; `uv tool uninstall beadloom` removes the shadow.
    **Bead:** `beadloom-ub74` (filed by the coordinator on 2026-10-21 from the hand-back of entry 372; S4, P1, before S4T)
    **measured_on:** 2026-10-21 9.0.0 (the released binary against the S4 code at `5ebe55f6`)

    **Closed 2026-12-16.** Verified in `beadloom-ub74` at `0f504a9b`.

373. [2026-10-21] [HIGH] an incremental reindex after a committed code edit reads the pair `ok` when no `sync-check` ran before the edit

    **Severity:** high (a false `ok` is the verdict a push meets and nothing clears it, the opposite half of the false-stale family; observed once, so the bead's first step is the red reproduction)
    **Command:** `beadloom reindex --full`, an edit to a paired code file, `git commit`, `beadloom reindex`, `beadloom sync-check`
    **Context:** observed 2026-10-21 on the S4 code (`features/BDL-083` at `291fdd66`) by `beadloom-ba9w.30` (entry 366) while writing its scenario on the monorepo fixture; the scenario now records a `sync-check` verdict before the edit, and with that first run the same sequence reads the pair `stale (hash_changed)`.
    **Issue:** without a check between the full reindex and the edit, the first `sync-check` after the incremental reindex printed the edited pair `ok`: the edited hash is recorded as the baseline before any judgement is made over the edit.
    **Expected:** the first `sync-check` over a tree judges an edit made since the index was built exactly as a second run would, so a pair whose code changed since the last recorded state reads stale whether or not a check ever ran before; reproduced red first on the fixture with and without the first check, with committed and uncommitted edits, and the recording step named (the incremental reindex's `sync_state` step of entry 348 or the two-phase record of entry 361).
    **Workaround:** run `sync-check` once right after `reindex --full`, before any edit.
    **Bead:** `beadloom-gri6` (filed by the coordinator on 2026-10-21 from the hand-back of entry 366; S4, after `beadloom-ba9w.30`, before S4T)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `291fdd66`)

    **Closed 2026-12-16.** Verified in `beadloom-gri6` at `9812eeb4`.

372. [2026-10-21] [MEDIUM] `sync-update --pair <doc> --code <file>` narrowed to one pair also marks the document's other pairs ok

    **Severity:** medium (an attestation is a human's word that a document describes a code file; one that silently covers pairs nobody looked at turns a stale verdict green without anybody having said so, and the command prints no population to show it)
    **Command:** `beadloom sync-update --pair <document> --code <file>`
    **Context:** observed twice on 2026-10-21 on the S4 code by beads that never touched each other's files: `beadloom-ba9w.31` at `c20ef172` narrowed an attestation to one application pair and found four site-generation SPEC pairs marked ok in the local index, code files it had not touched; `beadloom-su66` at `6218a4ef` attested `domains/doc-sync/README.md` against `engine.py` and found the README's pairs with `scope_check.py` and `axes_section.py` turned from `symbols_changed` to ok, while the scope-check SPEC's pair with `scope_check.py` stayed stale.
    **Issue:** the narrowing by `--code` holds for the document named and not for the pairs it attests: every pair of the document reads ok after the command, and the output names only the pair the caller asked for.
    **Expected:** the command attests exactly the pair it names, never another pair of the same document or code file, and its output states the population — how many pairs it attested and how many of the document's pairs it left as they were, zero included; reproduced red first on the monorepo fixture with one document paired with two stale code files.
    **Workaround:** re-run `sync-check` after every narrowed attestation and read the pairs that moved.
    **Bead:** `beadloom-e8ds` (filed by the coordinator on 2026-10-21 from the hand-backs of entries 338 and 347; S4, before S4T; landed `4715d07e`: the cause was `attest_ref` handing the node's symbol surface to every pair it did not attest and the rebuild giving every pair of a node one hash; the bead also found that two of the three observations above had most likely run through the released 9.0.0 on PATH (entry 374), so the mechanism reproduced red on the fixture is the evidence that stands)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `c20ef172` and `6218a4ef`)

    **Closed 2026-12-16.** Verified in `beadloom-e8ds` at `4715d07e`.

371. [2026-10-21] [MEDIUM] the TUI shows an edge only tests import through as a code edge, after every other reader learned to show it apart

    **Severity:** medium (the ruling on entry 338 says every reader shows a test edge apart from a code edge; a reader that does not is the half-measure the ruling refused, and the TUI is the reader an operator opens first)
    **Command:** `beadloom tui` on the monorepo fixture after `reindex --full`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `c20ef172`) by the hand-back of `beadloom-ba9w.31`, which gave `ctx`, `why` (tree, panel, JSON and the MCP tool), the Mermaid graph, C4, `docs polish`, the portal's node pages and the viewer a `from_tests` mark, heading or legend entry each.
    **Issue:** the TUI's graph tree lists the fixture's edge `app-styles -> entities-metric` as a plain `depends_on`, the one reader left where a test edge and a code edge read the same.
    **Expected:** the TUI marks a test edge the way `why` does (`depends_on, from tests`) under a group of its own, prints its count wherever the TUI prints populations, and reads byte-identical apart from that count when there are none.
    **Workaround:** `beadloom why <node>` names the test edges under their own heading.
    **Bead:** `beadloom-1mpi` (filed by the coordinator on 2026-10-21 from the hand-back of entry 338's third clause; S4, before S4T; the rule is entry 338's ruling, already recorded)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `c20ef172`)

    **Closed 2026-12-16.** Verified in `beadloom-1mpi` at `60aef0a3`.

370. [2026-10-21] [HIGH] a CRLF code file reads `stale (hash_changed)` on every run of a freshly indexed, committed tree

    **Severity:** high (a checkout with `core.autocrlf` reads every code file stale on every run and `sync-check` never returns rc 0 there; it is the Windows class that entry 353 left unmeasured, and no re-attestation clears it)
    **Command:** `beadloom reindex --full`, `beadloom sync-check`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `79796fd6`) by `beadloom-zl7e` (entry 361) while measuring idempotence on the monorepo fixture: `sections.py` converted to CRLF, `reindex --full`, then `sync-check` twice.
    **Issue:** both runs print the pair `stale (hash_changed)` and exit 2 with nothing changed between the reindex and the checks. The index stores the sha256 of the file's bytes (`application/reindex/change_detection._compute_file_hash`), and the freshness check hashes the text `read_text()` returns after newline translation (`doc_sync/engine._file_hash`); the two hashes of one unchanged CRLF file never agree.
    **Expected:** both readers hash the same content, reached from one function, so a freshly indexed tree reads `ok` whatever its line endings; the rule for which content — the bytes as stored, so that a line-ending conversion is a content change as it is for git, or the newline-normalised text on both sides, so that a conversion never stales a pair — is agreed with the owner before code (the coordinator recommends the bytes).
    **Workaround:** `git config core.autocrlf false` and a fresh checkout.
    **Bead:** `beadloom-tvap` (filed by the coordinator on 2026-10-21 from the hand-off of entry 361; S4, after `beadloom-rq15` since both edit `engine.py`; code waits for the owner's ruling)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `79796fd6`)

    **Closed 2026-12-16.** Verified in `beadloom-tvap` at `b338ca29`.

369. [2026-10-21] [LOW] a ruled-out scope-check finding repeats the axis names once per table that rules the node out

    **Severity:** low (the finding is right and reads as if four axes ruled where two did)
    **Command:** `beadloom scope-check --base origin/main`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `33a7a183`) by the hand-back of entry 316 (`beadloom-zuby`), present before that entry's change: a node ruled out by rows of several axes tables of one RFC.
    **Issue:** on `src/beadloom/doc_sync/axes_section.py`, ruled out by four rows of two S1 tables of BDL-083's RFC, the finding reads `which the axis callers, branches, callers, branches names and rules out of scope`: one name per row, none deduplicated.
    **Expected:** each axis named once in the order first met, and the number of tables that ruled the node out beside them.
    **Workaround:** none needed; the verdict is unchanged.
    **Bead:** `beadloom-jbbi` (filed by the coordinator on 2026-10-21 from the hand-back of entry 316; S4, beside `beadloom-rq15` by the wave plan)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `33a7a183`)

    **Closed 2026-12-16.** Verified in `beadloom-jbbi` at `08af9278`, `7ea1a246`.

368. [2026-10-21] [LOW] `waves` prints the declared axes' seed as one string joining every derivation block

    **Severity:** low (one line of 2479 characters on BDL-083's RFC; the facts are right and nobody can read them)
    **Command:** `beadloom waves <bead-id> ...`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `33a7a183`) by the hand-back of entry 316 (`beadloom-zuby`): the section reader now carries one seed and one unresolved count per `###` heading, and the plan's `Declared axes` block prints their union.
    **Issue:** on BDL-083's RFC (16 derivation blocks at the time) the `seed:` line joins 16 Seed fields into one line of 2479 characters with nothing naming the block each came from, and the `the derivation could not reach:` line joins the 16 Unresolved fields the same way.
    **Expected:** one line per derivation block for the seed and for what the derivation could not reach, each naming its heading, and the number of blocks read beside them; a flat section prints as today.
    **Workaround:** read the RFC's `## Axes` section itself.
    **Bead:** `beadloom-ovc9` (filed by the coordinator on 2026-10-21 from the hand-back of entry 316; S4, after `beadloom-rq15` by the wave plan)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `33a7a183`)

    **Closed 2026-12-16.** Verified in `beadloom-ovc9` at `2e15f47a`.

367. [2026-10-21] [MEDIUM] a table under a `## Axes` subsection is placed by nothing, so decision-reason judges none of the rows the scope-check now reads

    **Severity:** medium (the same reader class as entry 316: the scope-check reads the 884 rows of BDL-083's RFC and the Gate is judged by them, while the writing-standard check over a decision's reason sees none of those rows; the report says `judged by nothing` in a line nobody acts on)
    **Command:** `beadloom docs quality`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `33a7a183`) by the hand-back of entry 316 (`beadloom-zuby`): a table is placed by its own section's title against the declared decision sections (`architectural decisions`, `axes`, `non-behavioural declaration`), and a `###` subsection's title under `## Axes` is a target path.
    **Issue:** the 16 subsection tables of BDL-083's RFC and the 6 of BDL-082's read NOT CLASSIFIED before and after entry 316 (58 tables and 58), while the flat table under `## Axes` is judged as an axes table; the same rows one heading deeper are judged by nothing.
    **Expected:** a table under a subsection is placed by the nearest enclosing heading that places against the declared sections, so a subsection table under `## Axes` is an axes table for every reader; decision-reason judges its Why cells as it judges the flat table's, and the NOT CLASSIFIED population drops by exactly those tables. This changes a user-visible verdict, so the rule is agreed with the owner before code.
    **Workaround:** none; the NOT CLASSIFIED line is informational.
    **Bead:** `beadloom-awx4` (filed by the coordinator on 2026-10-21 from the hand-back of entry 316; S4, code waits for the owner's ruling on the Expected)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `33a7a183`)

    **Closed 2026-12-16.** Verified in `beadloom-awx4` at `03aa1ad4`.

366. [2026-10-20] [MEDIUM] a file under a declared test root is honoured as a test for binding and read as code for freshness when the root lies inside the sources, so the site scaffold's e2e specs pair with the site's document; and a node whose only files are tests would read a false reason

    **Severity:** medium (the project's own repository carries a false-stale source: a browser-test edit marks `services/vitepress-site.md` stale, and the fix of the 13 red layout assertions edits exactly those files)
    **Command:** `beadloom reindex`, `beadloom sync-check`, `beadloom sync-update --pair`
    **Context:** found 2026-10-20 on the S4 code (`features/BDL-083` at `49f6cac2`) in the hand-back of entry 349 (`beadloom-fvi6`): `config.yml` declares `src/beadloom/site_scaffold/e2e` a test root, and the 33 Playwright specs there (54 files with their helpers) form pairs with `services/vitepress-site.md` because the 349 rule reached tests outside every recorded root and left a root declared inside a source as a guard that passes by design.
    **Issue:** the test-root declaration is honoured for binding and ignored for freshness: an edit of a spec under the declared root reads `[stale] vitepress-site ... (hash_changed)` although the document describes the viewer, not its tests. A second gap named by the same hand-back: a node whose only files are tests reads the reason `files_owned_by_nested_nodes`, which is false; not measured on any project.
    **Expected:** a file under a declared test root is a test wherever the root lies: it pairs with no document and is no untracked file of its node, the test binding still holds it; on this repository the declared surface goes 847 to 814 with the non-blocking SHRANK notice and `sync-check` stays rc 0; a node whose only files are tests reads a reason of its own or no row.
    **Workaround:** re-attest the site's document after every spec edit with `sync-update vitepress-site --yes`.
    **Bead:** `beadloom-ba9w.30` (filed by the coordinator on 2026-10-20; the rule ruled by the owner the same day, wave 8 of S4 after `beadloom-su66`)
    **measured_on:** 2026-10-20 9.0.0 (the S4 code at `49f6cac2`)

    **Closed 2026-12-16.** Verified in `beadloom-ba9w.30` at `291fdd66`.

362. [2026-10-20] [MEDIUM] `doctor` reports no stale sync entry while `sync-check` on the same tree reports two stale pairs

    **Severity:** medium (two surfaces of one tool answer one question in opposite ways, and the reader cannot tell which population either counted)
    **Command:** `beadloom doctor`, `beadloom sync-check`
    **Context:** found 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`) by BDL-083 S3b (`beadloom-wvcc`) on one state of the monorepo fixture.
    **Issue:** `doctor` printed `[ok] No stale sync entries.` while `sync-check` printed two `untracked_files` pairs stale (rc 2): `doctor` reads the stored status, `sync-check` computes the reasons, and both call their population "stale".
    **Expected:** each surface names the population it counts, as `beadloom-r9t5` decides for the four populations called "stale docs"; a reason that only the computation knows is either reported by both or named as the difference.
    **Workaround:** trust `sync-check`, which the Gate runs.
    **Bead:** `beadloom-r9t5` (found and filed on 2026-10-20 from BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Verified in `beadloom-r9t5` at `5af05992`.

361. [2026-10-20] [MEDIUM] `sync-check` is not idempotent after a code and document edit: the first run records the document edit and judges before it, so it reads a false stale that the second run clears

    **Severity:** medium (the Gate runs `sync-check` once, so the false stale is the verdict a push meets; the false-stale family of BDL-083 S4)
    **Command:** `beadloom reindex && beadloom sync-check && beadloom sync-check`
    **Context:** found 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`) by BDL-083 S3b (`beadloom-wvcc`) on the monorepo fixture: a code file and its node's document edited together, one `reindex`.
    **Issue:** the first `sync-check` printed two pairs `stale (hash_changed)`; the second, with nothing changed between them, printed them `ok`. The first run records the document edit (the two-phase block of `doc_sync/engine.py`) and judges before the record.
    **Expected:** one run judges after it records the document edit, so two consecutive runs over one tree give one answer.
    **Workaround:** run `sync-check` twice.
    **Bead:** `beadloom-zl7e` (found and filed on 2026-10-20 from BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Verified in `beadloom-zl7e` at `79796fd6`.

349. [2026-10-18] [LOW] a one-line edit in a spec file beside the code marks the node's document stale (`hash_changed`), and `sync-update --pair` re-attests 26 pairs to clear one test

    **Severity:** low (no wrong verdict about the code; a document is asked to attest a test it does not describe)
    **Command:** `beadloom sync-check`, `beadloom sync-update --pair`
    **Context:** measured 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64, `tests.beside_code: true`. One expectation changed in `frontend/src/entities/<slice>/api/<name>.spec.ts`; the pair `<node>.md ↔ <name>.spec.ts` went `stale (hash_changed)`; `sync-update --pair` re-attested all 26 pairs of the node at once.
    **Issue:** a spec file inside a node's `source:` is paired with the node's document as if it were code, so every test edit demands a document attestation the document has nothing to say about. Sibling of #338 (the same indexing makes a test import a graph edge).
    **Expected:** test files pair under their own reason (or not at all) and `sync-update --pair` names the one pair it clears.
    **Bead:** `beadloom-fvi6` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Verified in `beadloom-fvi6` at `2bd56f91`, `49f6cac2`.

348. [2026-10-18] [MEDIUM] incremental `reindex` creates no pair for a new spec file in a node's directory: `sync-check` says `untracked_files`, the hint sends the author to annotations, and only `reindex --full` clears it

    **Severity:** medium (a false stale with a hint that leads to source and document edits nobody needs)
    **Command:** `beadloom reindex && beadloom sync-check`, `beadloom sync-update --yes --pair`, `beadloom reindex --full`
    **Context:** measured 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. Two new spec files beside code under two frontend nodes, both nodes' documents already edited. `sync-check` rc 2, 16 pairs `stale`, reason `untracked_files: <new spec>`; the hint proposes a `# beadloom:<kind>=` annotation or a `beadloom:track` marker; `sync-update --yes --pair <doc>` answers that re-attestation does not clear `untracked_files`. `reindex --full` alone cleared it: 347 pairs fresh, rc 0, no annotation written.
    **Issue:** the file belongs to the node by `source:`; the incremental index did not open the pair, and the remedy the output names is the wrong one.
    **Expected:** incremental `reindex` opens pairs for new files under a node's directory; where it cannot, the `untracked_files` hint names `reindex --full` as the first outcome.
    **Workaround:** `beadloom reindex --full`.
    **Bead:** `beadloom-js85` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Verified in `beadloom-js85` at `2cb17066`.

347. [2026-10-18] [MEDIUM] `untracked_files` is reported for a file that has its own node: a nested node's `source:` inside the parent's directory marks all the parent's pairs stale

    **Severity:** medium (a false stale on a document that did not change, about a file that has an owner)
    **Command:** `beadloom sync-check`
    **Context:** measured 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. New node `http-auth` with `source: backend/src/interface/http/routes/auth.py` and the annotation `component=http-auth` in the file; the directory `routes/` is the `source:` of the node `http-routes`. All six pairs of `http-routes` went `stale`, `reason: untracked_files`, `details: auth.py`. Naming `auth.py` in the parent's document does nothing: `doc_sync/engine.py` (`check_source_coverage`) credits only the parent's own pairs, the pairs of its `part_of` children, and a `<!-- beadloom:track=... -->` marker, and the output names neither.
    **Issue:** ownership by another node's `source:` or annotation does not count as coverage; the cause was found by reading the engine, not the output.
    **Expected:** a file owned by another node (by `source:` or by annotation) is not an untracked file of the directory's node; `details` names the owner and the two outcomes (`part_of` or `track`).
    **Workaround:** the `beadloom:track=<path>` marker in the parent's document.
    **Bead:** `beadloom-su66` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Verified in `beadloom-su66` at `6218a4ef`.

346. [2026-10-18] [MEDIUM] `symbols_changed` and `sibling_symbols_changed` survive the document edit they ask for: 62 pairs stay stale after the docs were updated, and the output does not say that only re-attestation clears them or which symbols changed

    **Severity:** medium (the shape of #182, closed 2026-08: the cause was narrowed, the remedy is still invisible from the output)
    **Command:** `beadloom reindex && beadloom sync-check`, `beadloom sync-update <ref> --yes`
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. Code of six frontend nodes edited, their documents' Specification sections edited after that, then `reindex && sync-check`. Pairs with `hash_changed` became `ok`; 62 pairs with `symbols_changed` stayed `stale`, among them files that did not change (`sibling_symbols_changed` by node). Naming the new symbol in the document changed nothing. `sync-update <ref> --yes` per node cleared them.
    **Issue:** the output does not say that this reason is cleared only by attestation, nor which symbols changed, so the document's author cannot know what to describe or that describing it is not enough.
    **Expected:** for `symbols_changed` print the clearing action (`sync-update --yes` or `--pair`) and the symbols that changed.
    **Bead:** `beadloom-qvmp` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Verified in `beadloom-qvmp` at `dd40ca65`.

342. [2026-10-18] [MEDIUM] an annotated module pairs with the documents of two nodes: the annotation decides the pair, the enclosing `source:` directory keeps the ownership and the edges

    **Severity:** medium (two documents attest one module and the graph's edges go to the one the author did not name)
    **Command:** `beadloom sync-check`, `beadloom reindex`
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. `# beadloom:component=http-app` on `interface/http/services.py` and `__main__.py`; the node `http-app` has `source: app.py`; the directory is the `source:` of `backend-interface`. Both modules pair with `http-app.md` and with the documents of `backend-interface`; `depends_on` edges to them land on `backend-interface`.
    **Issue:** the annotation resolves the document pair and not the owner, so the graph and the documents disagree about who the module belongs to.
    **Expected:** one owner per file, the annotation winning over the directory for pairs and edges alike, and `doctor` naming a file two nodes claim.
    **Bead:** `beadloom-kela` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Verified in `beadloom-kela` at `2463b69e`, `f73d76c4`.

339. [2026-10-18] [HIGH] test-mirror resolution lets a deeper root with the same subpackage win: `backend/tests/unit/digest/test_sections.py` binds to `application/digest/sections.py`, not `digest/sections.py`, and nothing says two roots resolved

    **Severity:** high (a test bound to the wrong node without a warning; coverage, `ctx` and scenario verdicts all follow the binding)
    **Command:** `beadloom reindex`, `beadloom ctx <node> --json`
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64: a domain at `backend/src/digest/` and a feature at `backend/src/application/digest/`. Mirror roots are both `backend/src/` and every package under it; under the deeper root the directory `digest/` also holds code, `_resolve_in_root` returns `application/digest/sections.py`, and the deeper root wins. The same for `file_history/`.
    **Issue:** a directory with code satisfies the deeper root; the resolution that should need the module file to exist does not, and the two candidates are never reported.
    **Expected:** under a deeper root require the module file itself, not a directory that holds code; or report two resolutions of different depth and bind to none.
    **Workaround:** the folder form `tests/unit/digest/sections/test_*.py`: the directory `application/digest/sections/` does not exist and does not resolve.
    **Bead:** `beadloom-5xrz` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Verified in `beadloom-5xrz` at `3f5c9942`.

338. [2026-10-18] [MEDIUM] a spec file beside the code is indexed as code: its import becomes a `depends_on` edge, `fsd-layers` judges a test's import as the module's, and the graph cannot tell a test edge from a code edge

    **Severity:** medium (a false edge at best; at worst a true layer violation in a test is fixed by hiding the import from the graph, and the graph then sees no edge at all)
    **Command:** `beadloom reindex`, `beadloom lint --strict`
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64, `tests.beside_code: true`. (1) `frontend/src/app/styles/base.spec.ts` imports an entity: the edge `app-styles → entities-<slice>` appeared and `fsd-layers` judged 58 edges instead of 57; the node document's "Depends on" describes a test. (2) In the second work item `KpiPanel.spec.ts` imported `@/app/styles` for a computed color: the edge `widgets-kpi-panel → app-styles` violated `fsd-layers` (error), `ci` rc 1 — a true finding Steiger reported as well. Fixed by loading the styles in `vitest.setup.ts` outside `scan_paths`, after which the graph sees no dependency of the test on `app-styles` at all.
    **Issue:** a test import and a code import are one kind of edge.
    **Expected:** edges carry whether their source is a test file; layer rules can exclude or include them explicitly; the node document lists test dependencies under their own heading.
    **Bead:** `beadloom-rq15` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Verified in `beadloom-rq15` at `a202c0e1`.

316. [2026-10-11] [MEDIUM] a `## Axes` section written as `###` subsections reads as zero rows, and the commit gate then calls every owned path outside the approval

    **Severity:** medium (an advisory that fires on every owned path is an advisory that gets ignored; the class of #178)
    **Command:** the pre-commit scope check (`beadloom.application.declared_scope.scope_check`), `beadloom docs quality`
    **Context:** BDL-082's S1a and S1b commits were warned `outside-the-declared-axes` for every `rule-engine` path, although the RFC's axes rule `rule-engine` in. Measured on `features/BDL-082` at `2ab2a56b`: the check reads `RFC.md` (the first file of the work item, in sorted order, that carries the heading), not `axes.md`. Its `## Axes` heading is followed by five tables, each under its own `### (a)` to `### (e)` subheading, one per derivation target. The section reader ends a section at the next heading of any level, so the `## Axes` body is one blank line: 0 rows, 0 kept nodes, 0 bounded contexts. Against `30605b71` all 14 owned paths of the branch are reported outside. `axes.md` reads the same way (0 rows).
    **Issue:** two silences. The reader cuts the section at a subheading and says nothing about the tables below it, and `docs quality` reports those tables only as `NOT CLASSIFIED ... judged by nothing`, with no `empty-section` finding on a heading that read as zero rows. The check's verdict line states the paths it judged and never that it judged them against an empty scope.
    **Expected:** a `## Axes` section reads the tables of its `###` subsections (the shape a work item with several derivation targets naturally takes), or a section that reads as zero rows is an `empty-section` finding and the scope check states "0 axes read" beside its verdict instead of reporting every path. `beadloom impact --section` writes one flat section, so the shape that trips this is hand-assembled. Found by S1T (`beadloom-wvzg`); for Debt to zero (`beadloom-ba9w`).
    **Bead:** `beadloom-zuby` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Verified in `beadloom-zuby` at `33a7a183`.

275. [2026-09-09] [MEDIUM] a bead qualifies as a work item by depending on the plan, so a one-bead plan is held against the bead that blocks on it

    **Severity:** medium (the report is `derived`, its reason is empty and its line is reassuring; the population it describes is the plan's own bead)
    **Command:** `beadloom waves <bead>`
    **Context:** BDL-068 S6, `beadloom-0mdo.69` re-asking its questions of `beadloom-0mdo.83`, which shipped the population notice on the same day. The notice exists because three beads of this slice were lost by hand-listing ids (#274).
    **Measured on this repository's own tracker (870 beads):** `beadloom waves beadloom-0mdo.69` reports `every ready bead under beadloom-0mdo.70 is in this plan (0 of 1 bead(s) under beadloom-0mdo.70 are ready)`. `beadloom-0mdo.70` is the S6 REVIEW task. Its population is one bead — `beadloom-0mdo.69`, the bead the plan was asked about — because `beads_under` is a childless bead's own blockers and nothing else. The right answer is available and loses on size: for that plan there are exactly two candidates, `beadloom-0mdo.70` at 1 and `beadloom-0mdo` at 94, and `_narrowest` takes the minimum. `beadloom waves beadloom-0mdo.14` resolves to `beadloom-0mdo` correctly, because `.14` is a child and nothing blocks on it alone.
    **Why it matters:** the line is the reassuring form of the shape this epic exists to remove — a clean statement over a population of one, with `derived` true and no reason recorded. It is worse than silence, because a coordinator reading it has been told the plan holds everything ready under its work item. And it fires exactly where #274 happened: a plan of ONE bead, which is the single-bead wave this project runs constantly.
    **Expected:** a candidate work item has children. `beads_under` already distinguishes the two halves it sums — the parent-child closure and one dependency step — and a candidate whose closure is empty is a blocker rather than an item. Measured on the same tracker: under that rule `beadloom-0mdo.69` resolves to `beadloom-0mdo`, 94 beads, which is the answer `.14` already gets.
    **Workaround, in force:** name the item. `derive_population(..., work_item=...)` stops the search, and a caller that passes `--parent` is answered about the item it asked for.
    **Held by:** `tests/unit/application/waves/test_the_populations_the_last_four_beads_report_over.py` (the path corrected 2026-10-26; the entry first named it at the tests root), `FINDING BDL-068.S6-7`, `xfail(strict=True)`, with the measured attribution and both candidates' sizes pinned beside it. Verified by mutation: restricting candidates to beads that are somebody's parent turns it red as XPASS.
    **Related:** #274 (the defect the notice answers), #245 (a line that fires on every run is a line its reader discounts — this one is the opposite failure, a line that reassures on every run).
    **Bead:** `beadloom-jd2g` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`; closed 2026-10-26 — fixed by `beadloom-btyv` at `7de551c8` under #458, the same class: a candidate work item is a bead the census names as some bead's parent; the strict xfail that held this entry removed because it passes)
    **measured_on:** 2026-10-20 9.0.0

    **Closed 2026-12-16.** Covered by #458. Verified in `beadloom-btyv` at `7de551c8`, `237caccb`. Related records `beadloom-jd2g`.

## BDL-083 S5 · 2026-12-17

439. [2026-10-25] [LOW] `--json`'s `scope` is a string the consumer has to parse

    **Severity:** low (an unreleased key; cheap now, Breaking after a release)
    **Command:** `beadloom sync-check --json --ref steady --staged --project <fixture>` → `"scope": "ref:steady+staged"`
    **Context:** #412 judgement calls 1–2 (`vb4b`, 2026-10-25): the coordinator proposed the string form and on 2026-10-25 called it a mistake — a mini-grammar (`:`, `+`) on the reader's side; the owner agreed.
    **Issue:** four string shapes (`project`, `ref:<id>`, `staged`, `ref:<id>+staged`) encode two facts a consumer wants as fields.
    **Expected:** `"scope": {"ref": "<id>" | null, "staged": true | false}` rendered by one `CheckPopulation` method; the #412 tests and scenarios move to the object; `--porcelain`'s `scope` record read and aligned or named as a different record; `--since` still carries none; public-api.md's key list, SPEC, ref-attestation DOC and the #412 CHANGELOG Added entry rewritten (nothing was released in between); lands before any release bead.
    **Workaround:** split on `+` and `:`.
    **Bead:** `beadloom-hux5` (filed by the coordinator on 2026-10-25 on the owner's ruling; S5, before the next release)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`)

    **Resolution, 2026-12-17.** Fixed locally in `beadloom-hux5` on
    `codex/BDL-085` based on `2f71bfa4`. All four stored-baseline forms
    report the ref ID or null and the actual staged selection as a boolean.
    A staged `docs/moved.md` gave `{"ref": "moved", "staged": true}`.
    With Git unavailable a ref selection still applied and staging was
    false. The five-column porcelain record and the omission of scope
    under `--since` were verified separately. Delivery is pending.
    See [verification](../docs/features/BDL-083/ACTIVE.md#json-scope).

## BDL-085 release preparation · 2026-12-17

552. [2026-12-17] [HIGH] The sdist includes internal workflow state

    **Command:** `uv build` on a disposable projection of the intended source.
    **Issue:** the source archive contained seven files under `.beads/`,
    including the task export and interaction history, and 684 files under
    `.claude/`, including client settings. The wheel does not represent
    the source archive's distribution surface. This is an inclusion finding,
    not a finding of leaked credentials.
    **Expected:** specify the public source manifest, approve the handling of
    the offline kit and reject accidental state in both distributions before
    an upload. Check the Git publication separately.
    **measured_on:** 2026-12-17, Darwin arm64, candidate over `2f71bfa4`,
    3,832 input files. See [release process](../../../CONTRIBUTING.md#release-process).

    **Resolution, 2026-12-17.** Fixed locally in `beadloom-sa7s.7` on
    `codex/BDL-085` based on `2f71bfa4`. Built the wheel from the sdist
    and checked both before upload. The sdist contained only 718 package
    files, nine offline kit files and four build, license and README files.
    The unchanged wheel installed no migration kit. Both clean installs
    passed. The Git diff requires a separate review before publication.
    See [verification](../docs/features/BDL-085/tracker-evidence.md#public-distributions).

553. [2026-12-17] [MEDIUM] Migration guidance hides the manual repair for a suppression

    **Command:** `pytest -q tests/test_config_check_names_what_it_could_not_verify.py`
    **Measured on:** the pre-bump BDL-085 checkout (9.0.0) and the 10.0.0
    candidate, both over `2f71bfa4`. A suppression naming a missing heading
    received generic migration advice. An expired suppression also lost
    its renewal guidance. The inventory treated both as automatic repairs.
    **Resolution, 2026-12-17:** `beadloom-sa7s.8` marked both findings as
    manual. Both regression checks failed before the fix. All 25 tests
    passed afterwards, including byte comparison of `flow.yml` after
    `config-check --fix`. Local verification only.

301. [2026-09-14] [MEDIUM] a release's own "verified on the published wheel" sentences fail the Gate on the next version bump, and the suppression that excuses them is file-wide

    **Severity:** medium (no wrong release shipped; what is wrong is that the release flow requires a verification to name the release it was taken on, the audit reads that true sentence as a stale current-version claim, and the only remedy silences more than the sentence)
    **Command:** `beadloom docs audit`, and `beadloom ci` on a version-bump commit
    **Context:** BDL-071, 2026-09-13: R1 (`beadloom-2716`, 5.0.0) and R5 (`beadloom-h784`, 6.0.0). The width of the suppression was found by R3's review (`beadloom-u7jp`, minor 2).
    **What happened.** Measured before planning: bumping only the true current-version places left `beadloom ci` at rc 1, and the audit's stale findings were exactly three `version` mentions of 4.0.0. Two say "measured on the published 4.0.0 wheel", in `docs/domains/graph/components/graph-loader/DOC.md` and `docs/domains/onboarding/README.md`. The third says "Measured on this repository on 2026-09-11, against `4.0.0`", in `docs/services/cli.md`. Each stays true after the bump. Each got a `{path, fact, value}` triple in `.beadloom/config.yml`, on `release/5.0.0` and again on `main` for 6.0.0.
    **The suppression is wider than its sentence.** An ignore rule matches path, fact and value, and no line (`IgnoreRule`, `doc_sync/audit.py`), so the cli.md triple silences every 4.0.0 in cli.md. The config records the measurement, taken 2026-09-14: with cli.md:821, the current-release example, put back to 4.0.0 under a 6.0.0 manifest, `beadloom docs audit` exited 0 with "No stale mentions found" and 17 verified mentions where it had 18. What caught the regression was `tests/test_version_surface.py`, and it catches it only while cli.md:821 is the single audit-checked line of cli.md that states the current version.
    **Why it recurs.** `_extract_versions` matches every `\bv?\d+\.\d+\.\d+\b` outside a pin and has no notion of a dated past tense — #205 is that general form, and still open. What this entry adds is that the project's own release discipline now produces the sentence: a verification must name the release it measured, so every release that records one in a scanned document plants a finding for the next bump. BDL-071 avoided planting new ones only by a rule in its CONTEXT, that verification records go to `ROADMAP.md` and the issue log and never into a scanned document.
    **Expected:** a version beside a dated or attributed measurement ("measured on", "published", a date in the same clause) is read as history, not as a claim about the current version. Or a suppression can be scoped to a line or a sentence, so a triple excuses what it names and nothing else.
    **What is NOT established:** how an adopter's documents fare. Only this repository's three sentences were measured, and no count was taken of dated version sentences on another project.
    **Tracker:** not filed as a bead. The number is held by `beadloom-tmgp`, which recorded it.
    **Related:** #205 (the past tense, the general form, open), #253 (a dependency's version, resolved by attribution to a subject name), #190 (a version mentioned as an example).
    **Bead:** `beadloom-y3qu` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

    **Resolution, 2026-12-17.** The owner chose an explicit condition on
    reviewed wording. `beadloom-sa7s.8` added optional literal contexts to
    `docs_audit.ignore`. The current release claim in a guide remained
    protected even with historic measurements of the same version on that
    page. On a private copy the Gate exited 0, then 1 with a single stale
    finding after restoring an obsolete value in the current claim.
    The [candidate checks](../docs/features/BDL-085/tracker-evidence.md#unpublished-1000-candidate)
    cover the real configuration and an independent project. The broader
    attribution and count problem in #205 stays with `beadloom-y3qu`.

554. [2026-12-17] [MEDIUM] The Gate recommends a retired command for invalid flow configuration

    **Command:** Run `beadloom ci --format json` on a disposable project
    with only `tools: [claude]` in `.beadloom/flow.yml`.
    **Observed:** The Gate correctly exits 1 and reports the missing
    architecture. The `config-drift` finding recommends
    `beadloom setup-rules --refresh`, which exits 2 as an unknown command.
    **Expected:** Give a supported manual repair when the finding has no
    specific advice. Preserve existing advice and the blocking verdict.
    Keep the old registration commands retired.
    **Workaround:** Review the legacy configuration and supply the actual
    architecture. On the fixture, a complete DDD and Python declaration
    cleared the configuration error. The workflow step still reported
    `SKIP migration_required`.
    **measured_on:** 2026-12-17, unpublished 10.0.0, both wheel and
    source installs on CPython 3.12.12. Reported by `beadloom-sa7s.9`
    and assigned to `beadloom-sa7s.10`.

    **Resolution, 2026-12-17.** `beadloom-sa7s.10` replaced the generic
    Gate advice with manual correction and a read-only recheck. An
    interrupted conversion directs the operator to preserve the manifest
    and recover from the original vault. Verified JSON, rich and GitHub
    formats on the rebuilt wheel and sdist. The original declaration still
    blocked and the corrected fixture passed with `migration_required`.
    See [package evidence](../docs/features/BDL-085/tracker-evidence.md#configuration-repair-advice).

555. [2026-12-17] [MEDIUM] Invalid YAML in flow.yml produces a traceback during config-check

    **Reproduce:** In an indexed disposable project, put the single line
    `architecture: [` in `.beadloom/flow.yml`. Run `beadloom config-check`
    and `beadloom ci --format json`.
    **Observed:** Both exit 1. The standalone command prints a traceback.
    The Gate reports a checker `ERROR` instead of a configuration finding.
    `load_mutation_targets` raises a YAML parser exception before the
    Gate can render any `config-drift` advice. This failure is distinct
    from issue 554, which involved syntactically valid YAML.
    **Expected:** Identify the file and failed read without a traceback
    or private content. Keep the verdict blocking and preserve the original
    file and the protection against earlier client writers.
    **Workaround:** Correct the syntax manually and repeat both checks.
    **measured_on:** 2026-12-17, both CPython 3.12.12 installations of the
    10.0.0 candidate, reported by `beadloom-sa7s.10`. Follow up in
    `beadloom-sa7s.11`.

    **Resolution, 2026-12-17.** `beadloom-sa7s.11` made a failed flow read
    a blocking configuration finding. The CLI and Gate exit 1 without
    exposing the source line. Repair stops before creating guidance.
    Both rebuilt distributions passed the malformed-input checks and
    recovered after the fixture was corrected. See the [verification
    record](../docs/features/BDL-085/tracker-evidence.md#malformed-flow-yaml).

    **Follow-up, 2026-12-21.** An initialized project also read the
    workflow file while resolving document roots. The original fixture
    did not reach that path. The delivery review also found scalar
    construction errors, a serialization failure after a successful
    parse and a schema error after guidance creation. The
    [corrected implementation](../docs/features/BDL-085/tracker-evidence.md#malformed-flow-yaml)
    covers `beadloom-thy5`, `beadloom-sa7s.27` and `beadloom-sa7s.28`.
    The first package check used separate installed environments. Further
    review identified malformed tagged mappings, numeric overflow and
    invalid declarations that could still permit a reservation or repair.
    See the [second repair](../docs/features/BDL-085/tracker-evidence.md#malformed-flow-yaml).

551. [2026-12-17] [HIGH] A source inventory alone cannot verify tracker coverage

    **Context:** the offline preview maps files, claims and rule groups.
    **Issue:** file inventory alone cannot account for non-closed tasks.
    A preview without approved work bindings raised `unbound_open_task`
    even when limited to deferred work.
    **Expected:** obtain a separate live census and a verified conversion
    disposition for every non-closed ID. Include deferred work and preserve
    its intent. Never close a row just to pass the check.
    **measured_on:** 2026-12-17, Beads 1.0.4, before the audit claim.
    **Resolution, 2026-12-17.** On copies, `beadloom-sa7s.14` verified
    individually pinned inactive rows and non-runnable holds. Omitting
    a required decision blocked conversion. Repeat the census and each
    [binding check](../docs/features/BDL-085/TRANSITION-PLAN.md#4-prepare-one-conversion)
    on the frozen input. Preserve inactive work without activation.

550. [2026-12-17] [HIGH] The managed tracker refuses this project's legacy metadata

    **Command:** `bd where --readonly --sandbox --json` and a disposable
    `BeadsTracker` construction on the same freshly initialised test store.
    **Issue:** the local CLI resolves an embedded store. The project's
    metadata lacks the backend, mode and project identity required by the
    adapter. Substituting only this metadata on the scratch store produced
    `tracker_mismatch`. The original scratch metadata restored access.
    **Expected:** verify a supported identity-preserving upgrade or import
    on a restored copy and compare the store, IDs, claims, edges and comments.
    Do not guess an identity or initialise over the live store.
    **measured_on:** 2026-12-17, Darwin arm64, CPython 3.13.7, Beads 1.0.4.
    **Resolution, 2026-12-17.** On copies, `beadloom-sa7s.14` verified
    recovery of the original project identity, export, ready set and queue
    from a second native backup. Repeat the [binding and recovery checks](../docs/features/BDL-085/TRANSITION-PLAN.md#4-prepare-one-conversion)
    at freeze. Issue a new identity only once on the frozen copy.
