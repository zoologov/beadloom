# CI Gate

The unified `beadloom ci` gate for the application domain.

**Source:** `src/beadloom/application/gate.py`

---

## Specification

### Purpose

Compose Beadloom's individual checkers into ONE `GateResult` with a single `ok`
verdict, so CI is the only true enforcement point — identical for any author,
whether Claude Code, Cursor, or a human. `run_ci_gate` runs every step in order
and never short-circuits, so a later failure is never hidden by an earlier one —
and a step that raises reads `ERROR` while the steps after it still run.

### Managed workflow

For an enrolled target, the trusted runner injects a read-only `GateSource`
into `run_ci_gate`. The `workflow` step in `gate_workflow.py` compares the
observed project, authority epoch, issuer, sequence, approved plan, policy,
base, candidate, change scope, records and review evidence. A checkout with
Git metadata must also resolve the same HEAD and changed paths.
The verification service pins the expected publication outside the PR.
It must check provenance, freshness, revocation and evidence availability.
A submitted file cannot establish these facts.

The independent target pins two additional digests in `Requirements`.
One binds the approved plan, allowed paths, contributors, assignment graph,
confirmed claims and outstanding review obligations for this candidate and
round. The writer derives the ordered finding IDs for each review task from
earlier rejections. An approval must account for exactly those IDs with a
verified resolution on the current head. Removing both the references and
their proof, or attributing them to another review task, fails the comparison.

The other digest binds the checks required by that plan and
the reference for each passing run on this candidate. The Gate recomputes
both from the evidence. Dropping one of several Dev assignments, replacing a
test or changing an owner therefore fails even under a new outer fingerprint.
An approved single-assignment BRIEF needs only its own assignments.

A local work declaration requires this step. A host binding also requires
it if the candidate deletes the declaration. Missing mandatory evidence
produces ERROR. A contradictory observation produces FAIL. Both block
the run. The step needs neither live Beads nor the private journal.
It does not wait for the result of its own job. The coordinator separately
requires every protected check on the final revision before item completion.
An unbound checkout with legacy `tools` in `.beadloom/flow.yml` reports
`SKIP` with `migration_required`. Local diagnostics can still finish.
That skip cannot grant workflow acceptance. With a trusted binding the
same condition blocks the Gate. Other unbound projects without a work
declaration retain the existing steps.

### Steps

`run_ci_gate(project_root, *, fail_on, hub_exports, no_reindex, performed_elsewhere=(),
tracker=None, workflow=None)` runs, in order:

1. **reindex** (unless `--no-reindex`) — rebuild the index, incrementally (`up to date` or
   `reindexed`). When the incremental run falls back to a full rebuild, as on a fresh checkout
   with no index, activity is measured, and on a shallow clone the summary gains
   `; activity <note>`, the sentence
   `git_activity.activity_history_note` gives (BDL-078 `beadloom-btkd.9`), and when the clone
   does not reach back over the 90-day window, so no activity was measured, the step reports
   `WARN` (`not_verified`) rather than `PASS`.
2. **lint** — `lint --strict`, architecture boundaries. Its summary carries what a `forbid_import` exemption excused — the `10 crossings suppressed by an exemption` clause of the verbatim line quoted below — taken from the linter's own formatter so the Gate line cannot drift from the command it summarises (BDL-061.49). The clause is absent when nothing was suppressed. A SECOND clause names the population — `lint PASS: 0 error(s), 55 warning(s), 10 crossings suppressed by an exemption, architecture-layers judged 357 of 365 live depends_on edge(s)`, the Gate's lint line verbatim as `beadloom ci` printed it on this repository on 2026-09-13 — taken from the same formatter (`_population_note`) for the same reason, and present at FULL reach as well as partial: a suppressed crossing is an anomaly, so its absence means there is nothing to qualify, while a population is the denominator of the counts beside it and `357 of 365` reads exactly like `365 of 365` when neither is printed (BDL-070 A4). A project that declares no layer rule gets no clause. There is deliberately no matching clause for `rules_inert`: an inert rule always emits a finding, so a non-zero count already flips this summary to the `0 error(s), N warning(s)` branch. A statement at `info` — a live rule with nothing to ban (BDL-083 S1b) — is neither an error nor a warning and is still a finding, so the line counts it when there is one: `0 error(s), 2 warning(s), 1 statement(s) at info`, as `beadloom ci` printed it over the monorepo fixture. Without the clause a lint of statements alone read `0 error(s), 0 warning(s)` above the findings it printed (S1R Minor 5). This step is also the only one exported under a public name (`lint_step`): `beadloom init` runs it over the graph it has just written and exits 1 when it does not pass, so a divergence between what `init` writes and what `init` requires surfaces at init time rather than at the adopter's first `ci` run (BDL-067, closing BDL-UX #192). Its `LintError` branch — `rules.yml` present and unloadable — is the one place a finding's `rule` is this step's own name rather than a rule's, with the loader's complaint in `why`, so the summary it carries is exported too, as `RULES_CONFIG_ERROR`: a caller that renders findings has to branch on it, and `init` did not, telling an adopter with a hand-edited rules file that a rule called `lint` had failed (BDL-067 `.6`).
3. **sync-check** — symbol-pair doc freshness; fails on stale **and missing**
   pairs, reports `unverified` ones as `WARN` rather than fresh, and states how
   many pairs a WORKING declaration EXCUSED, with the reason it was declared
   with (`… 326 pair(s) fresh, 4 exempt — <reason>`). The clause is absent when
   nothing was excused, so a project that declares no exemption keeps its line.
   A failing line counts stale PAIRS (`3 stale pair(s)`), the number of stale
   entries `sync-check --json` holds, and not documents. A pair whose document
   changed after the index, beside code that did not move, is neither fresh nor
   stale (BDL-UX #392): the line names it in a clause of its own,
   `2 pair(s) whose document changed after the index` with the
   `beadloom reindex` that records it, and the step passes on it. The Gate
   reindexes before it checks, so the clause appears only under `--no-reindex`.
4. **docs-audit** — numeric/version fact freshness; fails on `stale>0`, and
   states how much of the declared fact surface it covered.
5. **docs-quality** — every check that reads the project's planning documents,
   assembled by `application/planning_report.py` so this step and
   `beadloom docs quality` report ONE run (BDL-068 S1.4). Five writing-standard
   checks (BDL-061 S4b): a goal with a measurable clause, a decision carrying a
   reason, a risk carrying a mitigation, no `Pending` question inside an
   `Approved` document, and no unfilled template placeholder. Two structural
   ones: `missing-section` and `empty-section`, against the sections each
   document kind's own composed skeleton carries. Two about the axes:
   `axes-without-a-seed` and `axis-without-a-scope-decision`. A required section
   no majority of a kind carries is reported once against the KIND, with its
   ratio and no file location, because the fix is in the template rather than in
   every document. Every finding is
   a `warn` and the step is `passed` unconditionally, so a project whose
   documents predate the checks does not go red on upgrade. A project with no
   planning document is a NAMED skip that states the globs it looked under.
   Four states set `not_verified`, and the step then reports **WARN** rather
   than PASS — *unverifiable is not clean*: a check that found no document with
   anything to read (`NOT CHECKED: <checks>`), a document KIND no content check
   enters (`NO CHECK READS: <kinds>`), a table `decision-reason` could not place
   as a table of decisions (`NOT CLASSIFIED: N table(s), M row(s)`), and a
   document nothing could decode (`UNREADABLE: N`). The second exists because
   the first is a global OR over the corpus and goes silent as soon as one
   document carries one row, so it cannot see a check that is blind on an entire
   shipped document kind. The third is BDL-UX #213: a `Reason` column does not
   make a table a decision table, and the check names the tables it did not
   judge instead of reporting a measurement row as a decision with no reason.
   None of the four can redden a project — the step is `passed` unconditionally.
   Measured on this repository, 2026-09-08, the step reports:

   ```
   docs-quality WARN | 259 document(s) read; measurable-goal 4,
                       pending-in-approved 2, missing-section 102,
                       routed-without-axes 12;
                       NO CHECK READS: BRIEF, PLAN, SUMMARY;
                       NOT CLASSIFIED: 12 table(s), 58 row(s)
   ```

   Measured again on 2026-09-02, after S1.4. The two axes checks read **0**
   documents because no planning document in this repository carries an
   `## Axes` section yet, and the line says so rather than reporting them clean.

   **The line prints findings, not what the check stopped deciding about.** After
   `beadloom-mr2l.70` re-scoped `measurable-goal`, 27 of the 150 newly-accepted
   goal statements name no witness either and this check now decides nothing
   about them. That limit is stated in the doc-quality SPEC and is not carried on
   this line — filed by review `beadloom-mr2l.19` as a MINOR, and left as a
   stated limit rather than a silent one.
   
6. **issue-log** — the issue log's numbers (BDL-068 S6). Three legs over a
   numbered log and the ledger that allocates its numbers: `duplicate-number`
   (one number defined by two entries), `unwritten-claim` (a number claimed and
   never written into the log) and `unclaimed-number` (an entry past the
   ledger's floor holding a number no claim holds). Unlike its two neighbours
   this step **BLOCKS**, and the difference is the kind of claim each makes: a
   writing-standard finding is an opinion about prose a project may reasonably
   carry for a release, while a duplicate number is a reference that resolves to
   two entries and to neither — this repository shipped one for fifteen days
   across a CHANGELOG, a ROADMAP, eight test files and thirty-six tracker
   records (BDL-UX #187). Every leg's repair fits in the commit that trips it,
   which is what makes blocking fair. It cannot redden a project that has not
   opted in: the log is DECLARED under `issue_log:` in `.beadloom/config.yml`,
   and a project declaring none is a NAMED skip that states the key to add. A
   project that declared the block and mistyped a key reached that same skip
   until `beadloom-rqma.7` (BDL-UX #270); it now fails with `0 leg(s) run; 1
   entr(ies) declared, 1 unusable: issue_log (...)`, on the same rule as
   `readme-pair` below and through the same reader. That fix covered THIS leg
   and not the two `issue-number` commands, which kept the old answer until
   `beadloom-rqma.8` — so the entry was closed on the Gate and live on the
   command a person types, for one bead. A declared log the tree does not hold
   fails the step, and since `beadloom-6xdt` `issue-number check` exits 1 on it
   too: the command's exit code is this step's `passed`, taken from the one
   function both call (BDL-UX #331 — on 9.0.0 the command exited 0 there).
   `not_verified` carries the honest half — before a project's first allocation
   the ledger has no floor, so `unwritten-claim` and `unclaimed-number` enter no
   number at all and the summary says `NOT CHECKED:` rather than reporting them
   clean.

   Since `beadloom-l9ee` the line also carries the PARTIAL case, which is the one
   every adopter is in from their first allocation onwards: `unclaimed-number`
   skips every entry below the floor by design, and the summary said nothing
   about how many that was. The line read `240 entr(ies) uniquely numbered; 5
   claim(s), floor 262` over a log whose leg had entered five of those entries
   (BDL-UX #267). `PARTLY CHECKED` states the population, and it is not a
   finding — an unreached population is coverage, and making it one would redden
   every project that adopts the allocator with a log already written. Measured
   on this repository, 2026-09-09:

   ```
   issue-log PASS | 241 entr(ies) uniquely numbered; 6 claim(s), floor 262;
                    PARTLY CHECKED: 235 of 241 entr(ies) are below floor 262,
                    where unclaimed-number did not enter; 1 number(s) below the
                    highest are stated nowhere and are unaccounted for, not free
   ```

7. **readme-pair** — the project's DECLARED document pairs, compared by shape
   (BDL-069 S4). This repository ships `README.md` and `README.ru.md` and
   nothing held them against each other; on 2026-09-10 the Russian file carried
   a paragraph the English one had folded away, and the only number that
   differed between them was a line count — 362 against 360 — which nothing
   reads and which a translator wrapping two sentences differently moves by the
   same amount. The drift was found by a person reading the two files side by
   side. The comparison is `doc_sync.document_pairs`, and it compares the
   sequence of blocks each document is built from rather than its text: the
   files are in two languages, so a text comparison is a check somebody has to
   switch off.

   Like `issue-log` beside it this step **BLOCKS**, and for the same kind of
   reason: a block one document has and the other does not is not an opinion
   about prose, it is a statement one language makes and the other does not, and
   the repair fits in the commit that trips it. A declared file that could not be
   read fails too — a declaration pointing at nothing would otherwise report
   `0 finding(s)` having compared no document at all, which is the false green
   this leg exists to remove.

   **It cannot redden a project that has not opted in.** The pair is DECLARED
   under `document_pairs:` in `.beadloom/config.yml`; an adopter's translated
   README is their business and a check that guessed `README.<lang>.md` would
   turn somebody's green tree red on the upgrade that ships it. A project
   declaring none is a NAMED skip that states the key to add.

   **A project that opted in BADLY is reddened, and this is the leg's own
   thesis.** Four ways of mistyping the block — an absent `follower:`, a
   misspelled one, a path resolving outside the project root, and a scalar where
   the list belongs — reached the skip above word for word, because the refusal
   went to `logging`, which the Gate renders none of. Measured at HEAD on a
   foreign two-package project, `beadloom ci` exited 0 on all four while the two
   READMEs of a project that had opted in were never compared. Each is a finding
   now, and the line carries the count:

   ```
   readme-pair FAIL | 0 pair(s) held, 0 block(s) compared, 1 finding(s);
                      1 entr(ies) declared, 1 unusable: document_pairs[0]
                      (it has no `follower:` key; it has `source:`, `followr:`)
   ```

   The count is what tells "declared none" from "declared badly". A skip
   reworded to "possibly nothing was declared" would be the same defect in
   softer words, which is why the number of unusable entries is in the line and
   not the phrasing (`beadloom-rqma.7`). `issue-log` was fixed in the same act —
   one rule about what a misdeclaration costs, in one place, reading the
   declaration through `doc-sync/components/config-declarations`.

   **That block above is what the leg prints since `beadloom-rqma.8` and not
   before it.** `N finding(s)` was taken from the comparison, which folds over
   the pairs HELD, so a refused declaration and a document nothing could read
   were findings the step returned and the line did not count. The leg printed
   `0 finding(s)` in the same run in which the Gate printed a finding about that
   leg, and this SPEC documented the `1 finding(s)` the code did not produce —
   the two disagreed for a fix cycle. The step builds one list, carries it and
   counts it, so the number in the line and the findings beside it are now the
   same expression.

   One case does not redden: a `.beadloom/config.yml` that could not be read at
   all says nothing about whether the key is there, so the STEP skips, WARNs and
   names the file rather than reddening a project that may never have written
   it. That is a statement about `step_readme_pair` and `step_issue_log`,
   which is where it is tested, and not about `beadloom ci`: a config file with
   a YAML syntax error ends the run in `infrastructure/scan_paths.py` during the
   reindex step, with a traceback and no gate line at all, before either leg is
   reached. Measured on a foreign project, 2026-09-12, and filed as BDL-UX #287.

   The line names the population and not only the verdict, because `0
   finding(s)` alone cannot be told apart from a declaration that left nothing
   to compare. Two clauses qualify it and are absent when there is nothing to
   qualify: `UNREADABLE:` names each declared path nothing could read, and
   `NOT COMPARED:` counts the pairs whose two files were read and hold no block
   between them — that second case sets `not_verified`, so the step reports
   **WARN** rather than PASS. The naming of pairs stops at three while the counts
   in front of it cover all of them, so a project with a dozen translations gets
   a line a reader can finish. Measured on this repository, 2026-09-11:

   ```
   readme-pair PASS | 1 pair(s) held, 109 block(s) compared, 0 finding(s);
                      README.ru.md <-> README.md (109 block(s))
   ```

   The Russian file is the SOURCE in this repository's own declaration and the
   English one follows it, which is the direction the drift ran on 2026-09-10.
   Nothing in the check prefers one language; the pair states which document the
   other is held against.

   **A known limit, stated rather than silent.** A half-written `document_pairs:`
   entry — one with a `source:` and no `follower:`, or a path resolving outside
   the project — is refused by the resolver with a logged warning and reaches
   this step as the same skip a project declaring nothing gets. The step cannot
   tell the two apart, because what it receives is the resolved pair list. Making
   the refusal visible belongs to `doc_sync.document_pairs`, not here.

8. **doc-spaces** — the TO-BE → AS-IS relation (BDL-061 S5). Reports an epic
   with at least one closed bead that declared a graph node with no AS-IS
   document, plus a WORKING exemption that excuses nothing and a WORKING
   declaration the graph contradicts. Every finding is a `warn` and the step is
   `passed` unconditionally, for the same reason as the step above. A project
   with no TO-BE document is a NAMED skip that states the roots it looked under.
   FOUR states set `not_verified` and the step then reports **WARN** rather
   than PASS, because each is a way to print no findings while having checked
   nothing: no tracker export was readable, no epic with closed beads declared a
   node, some epics declare none, and — since `beadloom-mr2l.74` — some epics
   the tracker does not name at all. The *declare no node* clause names the
   composition of that bucket when it holds more than the ordinary case, because
   a directory carrying no readable intent document (`beadloom-mr2l.73`) is not
   an epic whose author forgot to declare a node. That fourth state has its own clause rather
   than only the boolean: `not_verified` was already True here for an unrelated
   reason, so a saturated signal said nothing about an epic that had left the
   export. The tracker is read from the committed `.beads/issues.jsonl` export
   rather than from a `bd` subprocess, so the gate gives the same answer in a
   fresh CI checkout with no tracker installed — a check whose result depends on
   what is on the runner is not a gate. The line names the tracker it read,
   because `beadloom docs spaces` prefers the live `bd` database and the two can
   therefore differ on one tree at one moment. An epic that DECLARES a node and
   that the tracker cannot resolve is reported as `epic_not_in_tracker`: whether
   its work finished is unknown, and unknown is not clean. An epic that declares
   nothing is not reported that way — it is already counted in the *declare no
   node* clause, and one fact under two names makes the line unreadable.

   The exemption clause names **two** populations rather than one word for both.
   `N WORKING document(s) in the exempt space` counts documents; `M sync pair(s)
   excused` counts pairs, and that number is the one the gate's own sync-check
   step measured in the same run — it is carried on `GateStep.pairs_excused`
   and never recomputed, because one run printed `exempt: 0` from `sync-check
   --json` and `55 WORKING document(s) exempt` two lines apart about one tree.
   On this repository the 55 `ACTIVE.md` documents live outside the
   documentation directory the indexer walks, so none of them is a sync pair and
   0 is the honest pair count. When a project DECLARED the exemption, the line
   also states how many documents each declared half reached, so a one-line
   declaration covering 39 documents prints the number 39. A document whose kind
   places it in a space whose roots exclude it adds a final clause with its
   count (`beadloom-mr2l.77`).

   Measured on this repository, 2026-08-26, the step reports:

   ```
   doc-spaces WARN | to_be 194, as_is 100, working 56; 17 node declaration(s)
                     from 38 of 62 epic(s) with closed beads held against the
                     AS-IS space; tracker read from .beads/issues.jsonl;
                     NOT CHECKED: 57 epic(s) declare no node
                     (4 carry no readable intent document);
                     NOT CHECKED: 24 epic(s) the tracker does not name
                     (BDL-001, BDL-003, BDL-005, BDL-006, BDL-007 and 19 more);
                     56 WORKING document(s) in the exempt space,
                     0 sync pair(s) excused
   ```

   Every count on that line is a moving denominator — this repository's own
   planning tree changes it — so the shape is the point and the numbers are
   whatever `beadloom ci` prints today.

   One finding: `BDL-030` declares a node while the tracker export has no record
   of it. `BDL-061`'s `cli-commands` declaration was the second one and closed
   when BDL-062 `.4` gave that node an AS-IS document
   (`docs/services/components/cli-commands/DOC.md`).
9. **scope-check** — did this branch leave the axes its work item declared?
   (BDL-068 S1.6). BRANCH-scoped, `<base>...HEAD`, and that is the whole point:
   the tree is shared by several agents, so judging it would fail one agent's
   push on a neighbour's edit, while `<base>...HEAD` is exactly what the pull
   request contains and what the approval was spent on. The trunk is the
   `options.trunk` the `working-branch` guard already reads, preferring
   `origin/<trunk>` when that remote-tracking ref exists — measured on this
   repository, a local `main` two commits behind the remote made another work
   item's LANDED change read as this branch's work. `passed=True`
   unconditionally, like `docs-quality` and `doc-spaces`: the check ships as
   `warn` so a project whose work items predate `## Axes` does not go red on
   upgrade. A run that found no branch, no work item, no index, no `## Axes`
   section, no answer from git, or no changed path a node owns is a NAMED SKIP
   with its reason — never a PASS, because a comparison over an empty
   population has verified nothing. The summary states the findings, the paths
   judged, the paths no node owns and the declared rows nobody decided, and
   since BDL-UX #316 what the paths were judged against — `axes read: N
   table(s), M row(s), K approved node(s)`, zero included. A section read as
   zero rows is a named skip whose reason opens with `0 axes read:`.
   Since BDL-083 S1d (RFC D4, BDL-UX #330) the base is not always the trunk: it
   is `scope_base()`'s — the merge-base with the branch this one was cut from,
   else the trunk — and the summary ends with the base, the rule that chose it
   and how many files it attributed to the parent branch, so a work item cut
   from an unmerged branch is judged over its own files and says so. Measured on the monorepo fixture:
   the parent's two frontend files were both outside the axes before, and 0
   were after. In CI the branch comes from `GITHUB_HEAD_REF` or
   `CI_MERGE_REQUEST_SOURCE_BRANCH_NAME` before the checkout's own name, because
   a pull request is checked out on a detached HEAD and the step used to skip on
   every one (BDL-UX #300). The ownership report lists commits against the same
   base.
10. **config-check** — agent-config drift (AgentConfigAsCode). Since BDL-061 S3
   a drift carries its own severity: `error` blocks the step, `warn` is
   reported and does not. The summary has three forms accordingly —
   `N drifted artifact(s)`, `no blocking drift; N artifact(s) reported (warn)`,
   and `agent-config in sync` — because printing "in sync" over a reported
   finding is the false-green shape this epic exists to remove. The step also
   carries the mutation-SCOPE findings (BDL-061 S4b), each with its own rule
   name and severity `warning`; they are computed BEFORE the step's database
   guard, because a declaration is checkable against the tree whether or not the
   index was built. Since BDL-076 B1 it also carries every value of the `site:`
   block that `beadloom docs site` cannot use (`_site_config_findings`, rule
   `site-config`, severity `error`, located at `.beadloom/config.yml`), read by the
   same `read_site_config` that stops `docs site` before it writes: a mistyped
   base deploys the portal under the wrong path and says nothing. Since BDL-078
   `beadloom-btkd.1` it carries every refused value of the `activity:` block the same way
   (`_activity_setting_findings`, rule `activity-settings`, severity `error`, read by
   `application.activity_settings.read_activity_exclusions`): a mistyped `exlude:` would count
   every generated line as work without a word. Since BDL-080 S3a (`beadloom-cwzc`) it carries
   every refused entry of the `imports:` block too (`_import_alias_findings`, rule
   `import-aliases`, severity `error`, read by
   `application.import_aliases.read_import_aliases`): a mistyped alias folder would leave every
   import under the alias unresolved without a word. With any of the three blocks refused the
   summary is ``N unusable `site:` value(s)``, ``N unusable `activity:` value(s)`` and/or
   ``N unusable `imports:` value(s)``, joined by `+`. Since BDL-083 S2c (RFC D7, BDL-UX
   #334) every form of the summary ends with the sentence
   `onboarding.claude_md_comparison(...).describe()` writes whenever the `CLAUDE.md` body
   is compared. It begins `compared .claude/CLAUDE.md against its composition from` and
   names the flow configuration, the layers and the project name with its source.
   The name is the declared one, so the main checkout, a `git worktree` and a clean room of
   the same files give one verdict. Measured on a copy of the monorepo fixture at
   `f3d6f293`: the step was PASS, FAIL and FAIL in the three places before.
11. **doctor** — graph integrity. The step fails on any `ERROR` row, the rule `beadloom doctor`
    itself applies since BDL-083 S2e. A project root below the git root is such a row (BDL-UX
    #325), so the step, `beadloom ci` and the pre-push hook exit 1 in that layout. On this
    repository the step read 15 checks when S2 landed and reads 17 at `ee8407e8`; S2f added
    `index_separator`, S2e `git_root`, `beadloom-kela` `file_owner` and `beadloom-3x0f`
    `docs_inside_docs_dir`.
    Its source-coverage check judges the files the sync-check step read, carried on
    `GateStep.source_reads`, because both steps read one index and one tree. Before
    `beadloom-j93v` each step walked the scan paths for itself. Measured on 2026-10-22 with
    `ci --no-reindex` over a synthetic tree of 50,402 files, most under a `node_modules`
    folder, the run went from 3.57 s to 2.33-2.35 s. A sync-check step that raised carries
    nothing, and the doctor step then walks for itself.
12. **federate** — `federate --fail-on` when hub exports are supplied.

The **docs-audit** step (BDL-057 Layer 1) reuses
`beadloom.doc_sync.audit.run_audit` — the same path `beadloom docs audit` calls —
and fails the step when any documentation mention disagrees with a ground-truth
fact (version, node/edge counts, language/framework counts, MCP-tool count,
CLI-command count). The audit's false-positive masking and per-fact tolerances
keep this honest; targeted exceptions live in `.beadloom/config.yml`
(`docs_audit.tolerances` / `docs_audit.ignore`).

Its summary line carries the audit's own COVERAGE, not only its findings:
`14 mention(s) fresh; 2/9 declared fact(s) verified, NOT VERIFIED: ...`. A bare
`13 mention(s) fresh` was measured on this repo to be thirteen restatements of
ONE of nine declared facts — the line reported the checker's activity and read as
a verdict on the documentation (BDL-UX #173). Coverage is reported, not enforced:
silence in the docs about a fact is not a defect in the code, and a `WARN` every
project would carry on every run would spend the channel `sync-check` needs for a
genuinely missing baseline. `beadloom docs audit --fail-if unverified>N` is the
opt-in for a project that wants every declared fact stated somewhere.

Since BDL-062 `.3` the line also names the facts the audit declared no value for in
this project: `..., NOT APPLICABLE to this project: cli_command_count`. A fact that
could not be computed used to leave no trace, so the denominator moved in
silence — measured in-process on this repository, an unregistered CLI surface
turned `3/9 declared fact(s) verified` into `3/8` with nothing naming the fact
that had left. The clause appears only when something was declined, so a project
where every declared fact applies reads exactly as it did before.

Since BDL-068 `.81` it also names the version tokens the audit declined to judge:
`..., COULD NOT JUDGE 1 version token(s) naming git — unconfirmed here`. A version
belongs to the subject named beside it, and `git` is confirmed by the environment
rather than by a file the project ships. A directory built by `git archive HEAD` —
every clean room `beadloom clean-room` builds — carries no `.git`, so `git 2.49.0`
was compared against this project's version and every clean-room Gate run on this
repository was rc 1 for one line of one document (BDL-UX #266). An unconfirmed
subject is now unresolved rather than absent, and the token is reported instead of
judged. This clause also appears only when something was declined, so a run in a
git working tree reads exactly as it did before.

Each step reports a `GateStep` with `PASS` / `WARN` / `FAIL` / `SKIP` — never an
ambiguous green — and its findings in the shared finding shape. `GateResult.ok`
is True only when every step passed.

### Nothing may pass by having less to check

Two step summaries were rewritten because they described the checker's ignorance
as the code's health (BDL-UX #174/#175):

- **sync-check** names what it could NOT check. A pair whose doc, code file, or
  graph-declared doc is gone is `missing` and FAILS the step — deleting a
  document was the cheapest way to satisfy the gate, and the count silently fell
  from 275 to 269 while every step printed PASS. A pair with no baseline is
  `unverified`: the step stays passed but prints `WARN` with the count, because
  a project that cannot supply a baseline is not broken and must not read green
  either. When the committed declared-surface ledger records a larger surface
  than the run found, that is named too, and since BDL-083 S2f the finding names
  the recorded pairs the run dropped, read from the pair list the ledger keeps. And a pair a WORKING declaration
  excused is counted and its reason stated: the `exempt` verdict was added after
  this summary was rewritten and reintroduced the same shape, printing
  `326 pair(s) fresh` where the same tree without the declaration printed 326 of
  330 (`beadloom-mr2l.76`). Unverifiable, excused and clean are three states and
  do not print one word.
- **doctor** counts the CHECKS that ran, not the findings. `run_checks` returns
  one entry per finding, so `len(checks)` counted problems: deleting a declared
  doc added a `nodes_without_docs` warning and the summary read `21 check(s)
  clean` where it had read 20 — a count that ROSE while the tree shrank. The
  summary is now `N check(s): 0 error(s), W warning(s), I info`, and the word
  *clean* appears only when every check is OK.

### A remediation the gate prints can be followed

If the mutation scope reader cannot read `.beadloom/flow.yml`, the
`config-check` step reports `FAIL` with a blocking `config-drift` finding.
The location includes the file and, when available, the parser's line.
The reason gives the column alongside the line without quoting the
configuration. Later steps still run. An unexpected exception in a
checker continues to produce `ERROR`.

For a `config-drift` finding, the Gate preserves the checker's specific
repair advice and severity. If the checker supplies no advice, review
the reported setting, correct it manually and run `beadloom config-check`
from the project root. For example, an incomplete `flow.yml` can require
the owner to choose the project's architecture. The Gate cannot infer
that decision. The finding still blocks until the error is resolved.

An incomplete workflow conversion has its own instructions. Preserve
the manifest and ask the migration operator to verify the conversion
state in the [original vault](../../../../guides/workflow-upgrade.md#recover-an-interruption).
The [configuration scenarios](../../../../../tests/acceptance/application/ci-gate/configuration_remediation.feature)
cover both cases. Correcting a legacy declaration can clear `config-check`
while the workflow step still reports `SKIP migration_required`.

The sync-check findings are where an adopter meets the gate first, and until
BDL-069 one of their remediations could not be followed. Every stale pair printed
"run `beadloom sync-update <ref>` to review and re-attest". Measured on a
repository whose package document did not name one of its modules: following it
exited 0, reported the pairs re-attested, and left `ci` red, because
`missing_modules` reads what the document says and an attestation rewrites a
recorded hash (BDL-UX #282).

- **`doc-stale`** chooses its remediation from `attestation_clears(reason)`
  (see the sync-check SPEC). A reason re-attesting clears keeps the `sync-update`
  instruction; `missing_modules`, `untracked_files` and any reason nobody has
  measured print `content_remedy(row)` instead. For the measured case it reads:

  ```
  name journal in domains/ledger/README.md; re-attesting cannot clear missing_modules, …
  ```

- **The `why` names the pair**, as in this finding from the same measurement:

  ```
  ledger: doc out of sync with code (missing_modules: journal) — pair domains/ledger/README.md <-> src/ledger/core.py
  ```

  A pair is a document AND a code file, so three files of one package give three
  pairs over one README, and without the code file those were three identical
  findings. A row that has no code file prints no pair clause.
- **`doc-missing`** names the file that is gone: the code file for `code_missing`,
  where it used to name the document that was still there.
- **`doc-not-verified`** is chosen by reason too. `no_baseline` names the form
  that attests an unverified pair, `sync-update <ref> --yes --pair <doc_path>`,
  because the bare `sync-update <ref> --yes` claims no unverified pair and attests
  nothing. `sibling_symbols_changed` names the file that moved and is not told to
  re-attest, which is bead `.78`'s decision reaching the gate: its `why` used to say
  the index was rebuilt, a fact about a different pair.

### The verdict names the room it was taken in

A verdict is true of the room it was taken in, and this project read one as a claim about the
product four times — nine "green on the tree" reports measured on macOS against CI legs on
Ubuntu, with the tenth measurement red on six of them, being the loudest. Since BDL-068 S3.2
`GateResult` carries a `RoomCensus`: the room the run was in, the rooms the project declares
(interpreters from its packaging metadata, legs from every job of every workflow) and the ones
this run did not enter. All three formats print it — under the verdict in `rich`, as a `room`
object in `--format json`, and as one `::notice::room` in `--format github`.

Since BDL-083 S2a and S2F1 (RFC D6, BDL-UX #332) the legs come from `.github/workflows/*.yml`
and `.gitlab-ci.yml`, as the project's `config.yml` `rooms.pipelines` declares (unset: every
file present), and each room carries its source. A census that derives no room prints
`rooms: not derived — <reason>` in all three formats instead of `0 of 0 declared room(s)`, and the
JSON `room` carries it as `not_derived`. The coverage statement reads the same pipeline files
and names a file the key left unread rather than saying the project declares no pipeline.

**It is not a step, and naming it changes nothing.** A step has a status, and the room makes no
claim that can pass or fail: the same `ok`, the same exit code, the same findings. What it
changes is that a green is answerable — a reader can see which of the declared rooms it covers.
Do not read a room-naming verdict as a stronger one.

### The verdict names the beadloom that measured it

Since BDL-UX #374 (`beadloom-ub74`) `GateResult.instrument` carries the beadloom the run was
measured by, `beadloom <version> from <import path>`, from
`application/instrument.measure_instrument` (the
[Verdict Room DOC](../../components/verdict-room/DOC.md) states the rule). Measured on this
repository on 2026-10-21: the released version, installed as a tool ahead of `.venv/bin` on PATH,
measured the branch's tree and index for an hour, and no verdict said which copy ran.

- `rich`: inside the verdict line, `PASS — measured by <instrument> — gate clean`, and
  `FAIL — [N step(s) crashed: … — ]measured by <instrument> — gate blocked`. Inside rather than
  after it, because the line still ends on `gate clean` / `gate blocked`, so a pre-push hook
  installed before this change still finds it by `GATE_VERDICT_PATTERN`.
- `--format json`: an `instrument` object, `{version, path, mismatch}`.
- `--format github`: `::notice::measured by <instrument>`, the first notice.
- When `.venv/bin/beadloom` beside the project root imports another package directory than the
  running beadloom, one `Instrument mismatch: …` line goes to stderr before the report, naming
  both import paths and the executable. The exit code is the one the steps decided; whether a
  mismatch should block is the owner's decision and was not taken.

### The verdict names what no step of it performed

`beadloom ci` does not run the test suite, and until BDL-UX #247 it never said so — while
`CLAUDE.md` calls the pre-push hook "the full `beadloom ci`" and the coordinator skill calls it
"the authoritative blocking backstop". Measured twice in one slice: a document change reddened
two tests under a gate that returned rc 0, and a docs wave spilled an inline code span past a
line under a gate that returned rc 0 over that tree twice, after which all six test legs went red
on one assertion that reproduces locally in 0.07 s.

`GateResult` therefore carries a `GateCoverage` beside its room census: the verifications this
project's pipeline declares that no step of this run performed, each with the command the
pipeline runs for it and the workflow job it was read from. On this repository the block names
four — the test suite, the style linter, the type checker and, since BDL-080 S2c put Steiger in
the `site-build` job, the FSD linter (`npm run lint:fsd`). The style linter and the type checker
are the ones nobody had filed: the gate's own step is called `lint` and checks the architecture
boundaries, not the source style.

**Both sides are derived.** What the run performed comes from its own step list, so a suite step
added to the gate later removes the line by the same act rather than by somebody deleting a
sentence. What the project verifies comes from its workflows, through the same `load_jobs` reader
the room census uses. A project whose pipeline verifies under a name the vocabulary does not hold
is told the population is empty with that limit named, never that nothing is left to run.
`gate-coverage` (DOC) states the vocabulary and the four statements a run can make.

**It is not a step either.** Same `ok`, same exit code, same findings.

### The verdict names who owns what it found

The branch that built this feature carried a red Gate across two waves of BDL-068 S6 — two
stale docs owned by no bead in the running plan — and every gate owner in those waves had to
be told by the coordinator, by hand, that the red was not theirs, so their reports would
attribute the finding rather than discount it. A known red trains its reader to discount the
next one, and the cost is never the red itself but the work of proving a second finding is
real against a background that already holds one.

`GateResult` therefore carries a `GateOwnership` beside its room census and its coverage
statement: one verdict per finding, held against the commits of the beads the tracker reports
claimed while the run happened. Since BDL-083 S1c (BDL-UX #329) `owned` names the claimed
beads whose commits on the branch — a commit carrying the trailer `Bead: <bead-id>` (D10) — changed a
file the finding is about, and `unattributed` says no claimed bead's commits did, or that the
finding is about no file. A bead whose `refs:` name a node covering a directory owns nothing
it did not commit to. A tracker that cannot answer, a project with no index and a git that
cannot list the branch's commits are a reason on the whole report rather than a page of
`unattributed`, and every surface prints the rule it attributed by and the base.

**A finding that held at the base is present before the commit, and owned by no bead** (BDL-083
S4, BDL-UX #400 and #457; the owner's rule of 2026-10-25, given again on 2026-10-27). Until
then a finding was `owned` by every claimed bead whose commits changed one of its files,
whether or not the finding held before those commits. Measured twice on 9.0.0: `beadloom-ky4s`
was named the owner of the lint warning `features-have-bound-tests` on `doc-shape` because its
commit edited the node's SPEC, and `beadloom-3x0f` was told
`owned by beadloom-3x0f: 1 finding(s), by the files its commits changed` over a
`missing_sections: Features` that its base `a14872c2` carried too. The report now runs the same
steps over the commit `<base>..HEAD` begins at — the merge-base of `HEAD` and the base the
`scope-check` step judges against — in a temporary detached worktree that is removed before the
report is written (`gate_base_run.findings_at_base`). A finding on a claimed bead's files that
holds there too, matched by its kind, rule, severity, node, the files its locations name and
its message with every run of digits read as one number, is `present_before`. Only the rest is
`owned`. Each owning bead's line states both counts,
`owned by <bead>: N finding(s) introduced, M present before this commit, by the files its commits changed`,
and a bead whose findings all held before reads
`<bead> owns no finding: 0 introduced, M present before this commit, by the files its commits changed`.
The run over the base happens only when a finding is on a claimed bead's files, and it adds a
full reindex and the steps once more: measured 14.8 s on this repository (the base `68e8aa8d`,
from `88da2ea4`) and under 1 s on the fixture.

A base the run cannot read is named, never guessed. When git names no commit `HEAD` shares with
the base (a shallow clone is named as shallow), refuses the checkout, or a step raises over the
base, the report says `not compared against the base: <reason>`, every finding on a claimed
bead's files is `not_compared`, and the bead's line reads
`<bead>: N finding(s) on the files its commits changed, not compared against the base`. None of
it is called owned.

**The claim is a bead, not the branch's approval.** The work item's `## Axes` answer whether a
change is inside the approval, which the `scope-check` step of this same run already asks, and
which every agent on one branch shares; a wave's plan names beads that have not started and
beads whose wave is over. `gate-ownership` (DOC) states both trade-offs and which files a
finding is held against.

**It is not a step either, and the tracker is asked only when there is a finding.** Same `ok`,
same exit code, same findings; a green run attributes nothing and shells out to nothing.

### A step that raises is reported, and the run goes on

Until BDL-083 S1e (BDL-UX #318) the promise above held for a step that FAILED and not for a
step that raised. The steps ran in a row with no boundary, so an exception in one ended the
run. Measured on 2026-10-18 at `3e95a208`: `beadloom ci` over this repository with the
`docs-audit` step made to raise exited 1 and printed nothing, the exception left the command,
and the seven steps after `docs-audit` never ran. A full pipe (#226) and an unreadable configuration (#287) were two
instances of the class, each fixed at its own site.

Every step now runs through `gate_boundary.run_bounded`. An `Exception` a step raises becomes a
`GateStep` whose `error` is `<class>: <message>` and whose status is `ERROR` — not `PASS`,
because it checked nothing, and not `SKIP`, because it did not choose not to run. It fails the
gate, and it carries one `error` finding whose rule is the step's name and whose `why` names
the function, file and line that raised. `KeyboardInterrupt` and `SystemExit` are not caught:
they are the operator and the process ending the run, not a checker failing.

Every surface counts the crashed steps. The rich verdict reads
`FAIL — 1 step(s) crashed: docs-audit — gate blocked`, the clause inside the line because the
pre-push hook finds the verdict by a pattern that ends on `gate blocked`. A `Crashed` block lists
each crashed step with its exception, under the verdict and apart from the findings, because a
crashed step is a check that did not happen rather than a finding about the project. The JSON
report carries `error` on every step (`null` when the step returned) and a top-level `crashed`
list of step names. The GitHub format adds one `::notice::` with the same clause.

### The pre-push hook refuses a push it cannot judge

The installer asks Git for the effective hook location in this worktree.
It refuses custom paths, configured commands and foreign hooks before
changing the selected files.
It reports a verified path only after a separate `git hook run` invocation
returns the expected probe token. This tests invocation without running the
project's checks. Protected integration still verifies the actual candidate.

`beadloom install-hooks` writes a pre-push hook that runs this gate, and until BDL-083 S1a it
let through two pushes nobody judged (BDL-UX #326). Without `beadloom` on the `PATH` git runs
the hook with, the hook exited 0 and printed nothing, measured at `fbc24284` with
`PATH=/usr/bin:/bin`. And any non-zero exit of the gate was reported as stale documentation,
a crash included. The hook text is `services/commands/hook_templates.HOOK_TEMPLATE_PRE_PUSH`.

- The hook runs the project's own environment's beadloom, `.venv/bin/beadloom` (or
  `.venv/Scripts/beadloom.exe`) beside the repository's top level, and only without one the
  `beadloom` on the `PATH` (BDL-UX #374). The choice is made when the hook runs, as
  `$beadloom_bin`, and every call and presence check goes through it. Through 9.0.0 the hook
  called a bare `beadloom`: measured on this repository on 2026-10-21, PATH resolved it to the
  released version installed as a tool, and `landing-check` answered `No such command`.
- The hook's verdict lines name the executable that ran: `Landing lock: … -- run by <path>`,
  `Running Beadloom Gate (<path> ci)...`, and `Beadloom Gate: <verdict> -- run by <path>` on a
  pass, `Beadloom Gate blocked this push: <verdict> -- run by <path>` on a block.
- Without a beadloom in either place, the hook exits 1 with three sentences on stderr: the push
  was not judged and is refused, how to create the project's environment, put `beadloom` on that
  `PATH` or remove the hook, and `git push --no-verify`.
- Before the gate, the hook runs `"$beadloom_bin" landing-check --stdin` over the refs git hands it
  (BDL-083 S2g, BDL-UX #354, RFC D12). A push whose exported `.beads/issues.jsonl` at the
  pushed commit holds the merge slot for a bead the pushed commits carry by their `Bead:`
  trailer exits 1 with `Landing lock: REFUSED -- ...` and the landing sequence, and the gate
  does not run for that push. 9.0.0 pushed it with exit 0. Any other verdict, `NOT CHECKED`
  included, is printed and never blocks. The reading rule is the
  [Landing Slot DOC](../../components/landing-slot/DOC.md).
- The gate runs as `"$beadloom_bin" ci --format rich --tee <temporary file>`. `--format rich` because
  it is the format that prints a verdict line whatever git's stdout is. The report goes to the
  hook's output through `console_streams.write_whole` and a copy goes to the file, and the
  verdict is read from the copy by `hook_templates.GATE_VERDICT_PATTERN`. A report the shell
  captured and reprinted with `printf` was lost on a non-blocking pipe (BDL-UX #226): measured
  at `12c35cf3` under `/bin/dash`, the reader got 65575 bytes, no verdict line and no sentence
  from the hook.
- A run whose copy holds no verdict line is reported as
  `the Gate did not run: beadloom ci exited N without a verdict`, and the hook exits 1
  whatever `N` was, a crash or a missing index included.
- A red verdict exits 1 and names its fixes. A verdict that counts crashed steps adds that a
  step that crashed checked nothing.

An installed hook keeps the text it was written with, so an adopter re-runs
`beadloom install-hooks` to get this behaviour. A hook written by an earlier version keeps
working with this gate, because it does not pass `--tee`. A hook written by this version over an
older `beadloom` reports `the Gate did not run`, because that `ci` refuses `--tee`.

### A report derived after the steps that raises states its reason

The room census, the coverage statement and the ownership report are derived after the steps,
from the finished result. Until BDL-083 S1 fix 1 (`beadloom-4m0w`, S1R Major 1) they ran outside
the boundary, so an exception in one of them left `run_ci_gate` as a traceback and the verdict
of steps that had all run was lost with it. The pre-push hook refused the push as a Gate that
did not run, so the push was not waved through; what was lost was the verdict.

Each report is now derived through `gate_boundary.derive_bounded`. A report that raises is not
an `ERROR` step, because it is not a step and has no status: the report is absent and the run
carries a sentence `the <report> raised <class>: <message>`, where `<report>` is `room census`,
`coverage report` or `ownership report`. The steps, their verdict and the exit code are the ones
the steps produced. The census and the coverage report are carried as `None` with the sentence
beside them, in `GateResult.room_reason` and `GateResult.coverage_reason`: `RoomCensus` is the
answer `beadloom rooms` and the MCP verdict print too, and it has no shape for a census that was
not taken. The ownership report is a `GateOwnership` whose `reason` is the sentence, because that
type already has a reason every surface prints.

The rich format prints the sentence under the report's own heading (`Room: not stated`, `Not run
by this gate:`, `Findings by owner:`), followed by `so this run makes no claim here` for the first
two. `--format json` carries it on the report's own key: `room` and `not_run` are
`{"reason": "<the sentence>"}` in place of their objects, and `ownership` keeps its object with
the sentence in `reason`. `--format github` prints it as that report's `::notice::`. A report that was not asked for
— no tracker given, so no ownership — states nothing, which is a different answer from a report
that raised.

## Invariants

- Every step runs; the gate never short-circuits on the first failure, and never on a step
  that raises: that step reads `ERROR`, fails the gate, and the steps after it report.
- A skipped step counts as passed (it cannot block the build).
- `docs-audit` blocks on `stale>0` and never counts an unverified fact as
  passing; `sync-check` `surface_drift`, `unverified` and
  declared-surface-shrink findings are advisory and never fail the gate.
- No step prints a count of something it did not check, and no step prints
  *clean* over a warning.
- No sync-check finding prints a remediation that cannot clear the reason it was
  printed for: a stale reason outside `REASONS_ATTESTATION_CLEARS` is never told to
  re-attest, and `tests/test_a_remediation_can_be_followed.py` follows the printed
  instruction and fails if the verdict does not move.
- `WARN` never changes the exit code: an adopter whose project is green today
  does not go red on upgrade, it only stops reading green where nothing was
  verified.
- The room census never changes the verdict. It adds no step, no finding and no
  exit code, and `tests/test_gate_verdict_room.py` fails if it starts to.
- The instrument never changes the verdict: naming it, and naming a project environment that
  resolves another beadloom, adds no step, no finding and no exit code, and
  `tests/integration/services/commands/test_every_verdict_names_its_instrument.py` fails if a
  command's exit code moves with it.
- The coverage block never changes the verdict either, and
  `tests/test_gate_not_run.py` fails if it starts to. It names a verification
  only when the project's own pipeline declares one this report can read.
- A room census, coverage report or ownership report that raises never changes the verdict:
  it states its reason and the steps' verdict and exit code stand, and
  `tests/integration/application/gate/test_a_report_after_the_steps_that_raises_states_a_reason.py`
  fails if one of them takes the run with it.
- The ownership block never changes the verdict either, and
  `tests/test_gate_finding_owner.py` fails if it starts to. A finding nobody
  claims is still a finding; a gate that went green because no bead owned a red
  would be the false green this whole slice exists to remove.
- `fail_on=None` selects the safe default federate set
  (`breaking,drift,orphaned_consumer,undeclared_producer`); the
  no-false-gate verdicts are never included.

## API

Module `src/beadloom/application/gate_step.py` — the shape a step reports in,
re-exported from `gate.py` so no caller's import path changed:

- `GateStep` — one step: `name`, `passed`, `skipped`, `findings`, `summary`,
  `not_verified`, `error` (the exception a step raised, as `<class>: <message>`, or `None`),
  `pairs_excused` and `source_reads` (what the sync-check step measured and read, carried to
  the steps after it), and the `status` property (`PASS` / `WARN` / `FAIL` / `SKIP` / `ERROR`). `ERROR` is read
  first, so a step that raised is not described by a flag it set before raising.
- `gate_step_line(step) -> str` — the step's own report line, `[STATUS] name: summary`.
  `_format_gate_rich` renders it and `beadloom init` quotes it, so the line `init`
  attributes to `beadloom ci` is the line `beadloom ci` prints (BDL-067 `.14`).
- `Finding` — the shared agent-actionable finding shape.

Module `src/beadloom/application/gate_boundary.py` — the per-step exception boundary:

- `run_bounded(name, run) -> GateStep` — run one step, and report an `Exception` it raises
  as the `ERROR` step `name` instead of letting it end the run.
- `crashed_step(name, exc) -> GateStep` — that step: `passed=False`, `error`, one `error`
  finding naming where the exception was raised, and the summary `crashed — <error>`.
- `crashed_clause(steps) -> str` — `N step(s) crashed: a, b` over the steps that raised, or
  an empty string; re-exported from `gate.py`, and the clause every surface prints.
- `derive_bounded(report, derive) -> tuple[report | None, str | None]` — derive one of the
  reports made after the steps; an `Exception` it raises becomes `(None, reason)` instead of
  ending the run. Exactly one of the two is set.
- `report_raised(report, exc) -> str` — that reason, `the <report> raised <class>: <message>`.

Module `src/beadloom/application/gate_declarations.py` — what an unusable opt-in
declaration costs a leg, for the two legs that are opt-in:

- `unusable_phrase(entries_declared, refusals) -> str` — the `; N entr(ies)
  declared, M unusable: …` clause, or nothing.
- `unusable_declaration_step(name, entries_declared, refusals) -> GateStep` and
  `undetermined_declaration_step(name, subject, refusals) -> GateStep`.
- `refusal_finding(name, refusal) -> Finding`.

Module `src/beadloom/application/gate_document_pairs.py` — the `readme-pair` leg:

- `step_readme_pair(project_root) -> GateStep` — the step, its line and the
  projection of what it found. The orchestrator composes it and renders none of
  it, which is the first slice of the per-leg extraction (`beadloom-oew7`).

Module `src/beadloom/application/gate_issue_log.py` — the `issue-log` leg:

- `step_issue_log(report) -> GateStep` — the verdict over one `IssueNumberReport`.
  The Gate composes it and `beadloom issue-number check` takes its exit code from
  the same step's `passed`, so the two surfaces cannot disagree about which states
  of the report block (`beadloom-6xdt`, BDL-UX #331).

Module `src/beadloom/application/gate.py`:

- `GateResult` — aggregate: `steps`, the room census (`room`, a
  `RoomCensus | None`), the coverage statement (`coverage`, a
  `GateCoverage | None`), the ownership report (`ownership`, a
  `GateOwnership | None`), the instrument (`instrument`, an `Instrument | None`, the beadloom
  the run was measured by), plus the `ok`, `findings` and `crashed` properties (the last
  is the steps whose `error` is set, in step order). `None` means nothing derived it, and
  a surface that was not told makes no claim. `room_reason` and `coverage_reason` are the
  sentence a census or a coverage report that raised left in its place, and `None` otherwise.
- `ROOM_REPORT`, `COVERAGE_REPORT`, `OWNERSHIP_REPORT` — the names those three reports are
  stated under in that sentence: `room census`, `coverage report`, `ownership report`.
- `run_ci_gate(project_root, *, fail_on, hub_exports, no_reindex,
  performed_elsewhere=(), tracker=None, workflow=None) -> GateResult` aggregates the
  steps. `performed_elsewhere` identifies checks the caller ran separately.
  `tracker` is the optional read port used to attribute findings. The
  service supplies that port. Without it, ownership remains unknown.
  A trusted `workflow` provider requires verification even if a proposed
  checkout removes its local declaration. An enrolled project without
  the required provider cannot receive a successful workflow verdict.

Module `src/beadloom/application/gate_base_run.py`:

- `findings_at_base(project_root, base, *, run_steps) -> BaseFindings` — `run_steps` over a
  detached worktree of the merge-base of `HEAD` and `base`, its findings rewritten from the
  checkout's path to the project's, and the worktree removed. `run_ci_gate` passes the
  same step list it ran (`_gate_steps`), with a reindex and without federation, whose
  findings name no file and no node.

Module `src/beadloom/application/gate_coverage.py`:

- `derive_gate_coverage(project_root, *, performed) -> GateCoverage` — the
  verifications the project declares that `performed` does not cover.
- `gate_coverage_lines(coverage) -> list[str]` — the block all surfaces quote.

Module `src/beadloom/application/gate_ownership.py`:

- `derive_gate_ownership(project_root, *, findings, tracker, base=None, findings_at=None) -> GateOwnership`
  — one verdict per finding, held against the files the claimed beads' commits changed on
  `base..HEAD` (`None` takes `scope_base(project_root).ref`, the base the `scope-check` step
  judges against, so both lines name one base). `findings_at(base) -> BaseFindings` runs the
  steps over the commit `base..HEAD` begins at; it is called once, only when a finding is on a
  claimed bead's files, and `None` compares nothing, so those findings are `not_compared`.
- `OWNED`, `PRESENT_BEFORE`, `NOT_COMPARED`, `UNATTRIBUTED` — the verdict tokens, `owned`,
  `present_before`, `not_compared` and `unattributed`.
- `BaseFindings` — `revision` (the commit, short), `findings`, and `reason` when the base
  could not be read. `finding_key(finding)` is what matches a finding across the two runs.
- `ownership_sentences(ownership) -> list[str]` — the sentences every surface prints, the
  rule first; `gate_ownership_lines(ownership)` is the rich block built from them.
- `ownership_payload(ownership) -> dict` returns the JSON report's
  `ownership` object. `comparison` is `{revision, compared, reason}`, or `null`
  when no finding was on a claimed bead's files. Each `claims` entry is
  `{bead, commits, introduced, present_before, not_compared, unread_bead_lines}`: the three
  counts are the findings on the files its commits changed, by verdict; `commits` counts the
  commits bound by the `Bead:` trailer, and `unread_bead_lines` lists the commits whose
  `Bead: <id>` line git reads no trailer from, one row `{placement, stated, count, commits}`
  per placement with the commit hashes newest first, `[]` when there are none (BDL-083 S1 fix
  6, the owner's ruling of 2026-10-19). `placement` is a token, `outside_final` or
  `unread_final`, and `stated` is the text surface's sentence for it (S1 fix 7).

## Testing

Tests: `tests/test_gate.py`, `tests/integration/doc_sync/audit/test_ci_gate.py`,
`tests/integration/application/gate/test_a_step_that_raises_does_not_abort_the_gate.py` (a
fault injected in each step in turn, and the scenarios in
`tests/acceptance/application/ci-gate/a_step_that_raises.feature`),
`tests/test_gate_not_run.py`, `tests/test_gate_finding_owner.py` (and the scenarios in
`tests/acceptance/application/gate-ownership/ownership_by_changed_files.feature`),
`tests/integration/application/gate_ownership/test_a_finding_present_before_the_commit.py`
(and the scenarios in
`tests/acceptance/application/gate-ownership/present_before_this_commit.feature`),
`tests/test_f3_gate_coverage.py`, `tests/test_the_gate_blocks_each_break_class.py`,
`tests/test_a_remediation_can_be_followed.py`, `tests/test_a_stale_line_names_its_pair.py`,
`tests/integration/services/commands/test_every_verdict_names_its_instrument.py` (and the
scenarios in `tests/acceptance/application/ci-gate/every_verdict_names_its_instrument.feature`);
scenarios in `tests/acceptance/features/remediation_that_can_be_followed.feature`
