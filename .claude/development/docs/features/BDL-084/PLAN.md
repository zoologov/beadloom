# PLAN: BDL-084 — Stop-line: a slice has a boundary, red is fixed at the cause, debt lives in a ledger

> **Status:** Approved
> **Created:** 2026-10-27

---

## Epic Description

> The priorities in this approved plan express the original order inside the epic.
> The 2026-12-15 portfolio decision places Stop-line at P1 after the portable workflow.
> The tracker carries that priority. The dependencies below still order the work.

Ship the stopping rule in Beadloom's agentic flow, both sides, as checked rules: the ledger and the credo (S1), the slice boundary and the work-in-progress limit (S2), the incident type and the flow sensors (S3), the mutation and sabotage legs (S4), the reader contract and the two document checks (S5). Each slice lands red first, is reviewed, documented and merged by its own PR; S1 carries the MAJOR change.

## Dependency DAG

```mermaid
graph TD
    S1D[S1 dev: BEAD-01..04 P0] --> S1T[BEAD-05 test P0]
    S1T --> S1R[BEAD-06 review P0]
    S1R --> S1W[BEAD-07 tech-writer P0]
    S1W --> S1P[BEAD-08 PR P0]
    S1P --> S2D[S2 dev: BEAD-09..11 P0]
    S2D --> S2T[BEAD-12 test P0] --> S2R[BEAD-13 review P0] --> S2W[BEAD-14 tech-writer P0] --> S2P[BEAD-15 PR P0]
    S2P --> S3D[S3 dev: BEAD-16..17 P1]
    S3D --> S3T[BEAD-18 test P1] --> S3R[BEAD-19 review P1] --> S3W[BEAD-20 tech-writer P1] --> S3P[BEAD-21 PR P1]
    S3P --> S4D[S4 dev: BEAD-22..23 P1]
    S4D --> S4T[BEAD-24 test P1] --> S4R[BEAD-25 review P1] --> S4W[BEAD-26 tech-writer P1] --> S4P[BEAD-27 PR P1]
    S4P --> S5D[S5 dev: BEAD-28..30 P1]
    S5D --> S5T[BEAD-31 test P1] --> S5R[BEAD-32 review P1] --> S5W[BEAD-33 tech-writer P1] --> S5P[BEAD-34 PR P1]
```

**Critical path:** BEAD-01 -> BEAD-05 -> BEAD-06 -> BEAD-07 -> BEAD-08 -> BEAD-09 -> BEAD-12 -> BEAD-13 -> BEAD-14 -> BEAD-15 -> BEAD-16 -> BEAD-18 -> BEAD-19 -> BEAD-20 -> BEAD-21 -> BEAD-22 -> BEAD-24 -> BEAD-25 -> BEAD-26 -> BEAD-27 -> BEAD-28 -> BEAD-31 -> BEAD-32 -> BEAD-33 -> BEAD-34

## Beads

Status lives in ACTIVE.md, reconciled from the tracker by the pre-commit active-sync, so this
table names the plan and carries no status. The Tracker cell holds `-` until the beads are
created, and then the id the tracker answered.

> **Boundary:** this PLAN is the first to carry the block its own S2 ships, by hand until then — members: the beads of this table; regressions: in; budget: 3 findings per slice; wip: 5; exit: a slice closes when its review bead passes and its tech-writer bead lands; a finding from a hand-off goes to the ledger (BDL-UX, S5 queue of this epic) unless it is a regression of this epic's own work.

| ID | Tracker | Name | Priority | Depends On |
|----|---------|------|----------|------------|
| BEAD-01 | `beadloom-55xq` | S1 dev: the `bead` key on every exemption and suppression; `module_coverage.exempt` with reason, `until` and bead; the loader refuses an entry without them and names it; the cycle rule refuses `exempt` | P0 | - |
| BEAD-02 | `beadloom-1m7x` | S1 dev: the Gate leg `ledger` — entries past `until` or on a closed bead read from `.beads/issues.jsonl`; the population printed | P0 | 01 |
| BEAD-03 | `beadloom-7akb` | S1 dev: the credo section in the composed core, the `stop-line` duty in `/coordinator`, `/task-init` and the role fragments, `config-check` drift over it | P0 | - |
| BEAD-04 | `beadloom-fw4w` | S1 dev: this repository's `rules.yml` and `flow.yml` under the ledger rule; the composed copies regenerated; the MAJOR CHANGELOG line | P0 | 01, 03 |
| BEAD-05 | `beadloom-ly1b` | S1 test: scenarios of US-3 and US-8's first scenario; the loader's refusals; the leg's population line | P0 | 01, 02, 03, 04 |
| BEAD-06 | `beadloom-povh` | S1 review: `beadloom diff --since` the slice base; the ledger and the credo read against the RFC | P0 | 05 |
| BEAD-07 | `beadloom-88kx` | S1 tech-writer: the rule-engine, ci-gate, flow-config, role-duties and composed-core SPECs; `cli.md` | P0 | 06 |
| BEAD-08 | `beadloom-tk0c` | S1 coordinator: Gate, push, PR, merge on green | P0 | 07 |
| BEAD-09 | `beadloom-e2yu` | S2 dev: the PLAN boundary block in the template and its reader in `declared_scope` beside the axes | P0 | 08 |
| BEAD-10 | `beadloom-lbzh` | S2 dev: `waves` slice rows, the budget and `slice-wip-limit` findings, `waves.wip_limit` in `flow.yml` | P0 | 09 |
| BEAD-11 | `beadloom-49va` | S2 dev: the `landing-check` boundary refusal, naming the slice and the boundary; regressions by `regression-of:` | P0 | 09 |
| BEAD-12 | `beadloom-l9aq` | S2 test: scenarios of US-1 and US-2 | P0 | 10, 11 |
| BEAD-13 | `beadloom-nwar` | S2 review | P0 | 12 |
| BEAD-14 | `beadloom-n4s8` | S2 tech-writer: the wave-plan, declared-scope and landing-slot SPECs; `/coordinator`'s landing order | P0 | 13 |
| BEAD-15 | `beadloom-vy88` | S2 coordinator: Gate, push, PR, merge on green | P0 | 14 |
| BEAD-16 | `beadloom-7mcl` | S3 dev: the `incident` row and route in `/task-init`, the INCIDENT template, the document kind, `incident-cause-unbound` | P1 | 15 |
| BEAD-17 | `beadloom-872d` | S3 dev: the sensors under the slice rows of `waves` — findings per landing, open beads per slice, agent minutes per landed bead, each with its population | P1 | 15 |
| BEAD-18 | `beadloom-5fvi` | S3 test: scenarios of US-5 and US-6 | P1 | 16, 17 |
| BEAD-19 | `beadloom-0knf` | S3 review | P1 | 18 |
| BEAD-20 | `beadloom-vbzc` | S3 tech-writer: the work-item-routing, doc-templates and wave-plan SPECs; BDL-083's #511 written as the first incident document | P1 | 19 |
| BEAD-21 | `beadloom-cyvh` | S3 coordinator: Gate, push, PR, merge on green | P1 | 20 |
| BEAD-22 | `beadloom-9mbo` | S4 dev: the Gate leg `mutation-run` over recorded runs under `.beadloom/mutation-runs/`; `beadloom mutation --changed-since` records | P1 | 21 |
| BEAD-23 | `beadloom-5lb1` | S4 dev: the `RED:` block in the test role's return contract, the hand-back reader in `review-brief`, the review role's refusal | P1 | 21 |
| BEAD-24 | `beadloom-b9zh` | S4 test: scenarios of US-4 | P1 | 22, 23 |
| BEAD-25 | `beadloom-5cso` | S4 review | P1 | 24 |
| BEAD-26 | `beadloom-k2mz` | S4 tech-writer: the mutation-scope, review-brief and ci-gate SPECs; the role templates' documents | P1 | 25 |
| BEAD-27 | `beadloom-qktv` | S4 coordinator: Gate, push, PR, merge on green | P1 | 26 |
| BEAD-28 | `beadloom-xreu` | S5 dev: the population marker, the generated file under `.beadloom/populations/`, `population-table-stale` in `docs audit`; the version reader as the first contract (BDL-UX #512's four shapes) | P1 | 27 |
| BEAD-29 | `beadloom-b3ai` | S5 dev: the lint rule `half-measure-markers` over a commit's changed code files | P1 | 27 |
| BEAD-30 | `beadloom-na3u` | S5 dev: the docs-quality finding `document-churn` from git, beads by trailer, threshold three between release tags | P1 | 27 |
| BEAD-31 | `beadloom-eyxq` | S5 test: scenarios of US-7 and US-8's second and third scenarios | P1 | 28, 29, 30 |
| BEAD-32 | `beadloom-4ovn` | S5 review | P1 | 31 |
| BEAD-33 | `beadloom-235l` | S5 tech-writer: the docs-audit, doc-quality, rule-engine and agent-prime SPECs; CHANGELOG currency | P1 | 32 |
| BEAD-34 | `beadloom-an86` | S5 coordinator: Gate, push, PR, merge on green; the MAJOR release by the BDL-079 recipe | P1 | 33 |

## Bead Details

### BEAD-01: S1 dev — the ledger keys and refusals

**Priority:** P0
**Depends on:** -
**Blocks:** BEAD-02, BEAD-04, BEAD-05

**What to do:**
Add a required `bead` key to every exemption and suppression type (`forbid_import.exempt`, `layers.exempt`, the listed exemptions, `guards.<name>.exclusions`, `overlays.suppress`); give `module_coverage.exempt` `reason`, `until` and `bead`; make the loader refuse an entry without them, naming the entry and the key; make `_parse_cycle_rule` refuse an `exempt` key with the sentence that a cycle is removed, not exempted. Red first with one fixture per type.

**Done when:**
- [ ] Scenario: `an exemption without a reason, an until or a bead is refused by the rule loader`
- [ ] Scenario: `a cycle rule refuses an exemption and says a cycle is removed, not exempted`
- [ ] The refusal names the entry and the missing key; the rule-engine SPEC lists the keys

### BEAD-02: S1 dev — the Gate leg `ledger`

**Priority:** P0
**Depends on:** BEAD-01
**Blocks:** BEAD-05

**What to do:**
A Gate leg that reads the loaded exemptions and suppressions and `.beads/issues.jsonl`, goes red on an entry past its `until` or whose bead is closed, and prints the population it read (entries, files). The closed-bead state comes from the export, as `landing-check` reads it.

**Done when:**
- [ ] Scenario: `ci goes red on an exemption past its until`
- [ ] Scenario: `ci goes red on an exemption whose bead is closed`
- [ ] The leg's line names how many entries it read and from which files

### BEAD-03: S1 dev — the credo, carried

**Priority:** P0
**Depends on:** -
**Blocks:** BEAD-04, BEAD-05

**What to do:**
The composed core's CLAUDE.md gains a section under CRITICAL RULES named craftsmanship: red fixed at the cause, debt only in the ledger, a slice has a boundary and a measured exit, never a half-measure, a stub or a temporary solution — each line naming the check that holds it. `/coordinator`, `/task-init` and the role fragments carry it as the `stop-line` duty; `config-check` reports its drift as it does the existing four.

**Done when:**
- [ ] Scenario: `the composed core carries the craftsmanship credo for every stack`
- [ ] `config-check` names a carrier that dropped the duty; the composed-core and role-duties SPECs describe it

### BEAD-04: S1 dev — this repository under the rule

**Priority:** P0
**Depends on:** BEAD-01, BEAD-03
**Blocks:** BEAD-05

**What to do:**
Bring `.beadloom/_graph/rules.yml` and `.beadloom/flow.yml` under the ledger rule (every entry with reason, `until`, bead); regenerate the composed copies by the shipped command and quote the diff; the MAJOR line in CHANGELOG naming the refused shape and the count `config-check` reports before the upgrade.

**Done when:**
- [ ] `beadloom ci` rc 0 on this repository with the ledger leg on
- [ ] The composed copies differ only by the credo section and the duty markers — non-behavioural: a regeneration, measured by the diff

### BEAD-05: S1 test

**Priority:** P0
**Depends on:** BEAD-01, BEAD-02, BEAD-03, BEAD-04
**Blocks:** BEAD-06

**What to do:**
The scenarios of US-3 and the first scenario of US-8, tagged `@bead:` and `@node:`; the loader's refusals and the leg's population line under unit tests; coverage of the touched modules at or above 80%.

**Done when:**
- [ ] Every scenario the PRD references for S1 exists in the suite under its exact name
- [ ] The hand-off names the tests that went red first

### BEAD-06: S1 review

**Priority:** P0
**Depends on:** BEAD-05
**Blocks:** BEAD-07

**What to do:**
`beadloom diff --since` the slice base; the ledger and the credo read against the RFC's leg 3 and leg 8 text; findings to bead comments; ISSUES become fix beads of this slice.

**Done when:**
- [ ] Verdict posted; no ISSUE open

### BEAD-07: S1 tech-writer

**Priority:** P0
**Depends on:** BEAD-06
**Blocks:** BEAD-08

**What to do:**
The rule-engine, ci-gate, flow-config, role-duties and composed-core SPECs and `cli.md` say what the checks do, with the sentences that carry the verdicts quoted; `sync-check` 0 stale.

**Done when:**
- [ ] `beadloom sync-check` reads 0 stale; `docs quality` reports no finding on the touched documents

### BEAD-08: S1 coordinator — the PR

**Priority:** P0
**Depends on:** BEAD-07
**Blocks:** BEAD-09

**What to do:**
A fresh gate worktree: `beadloom ci`, the suite in nine parts; push; PR; merge on green.

**Done when:**
- [ ] The S1 PR merged with the nine required checks green — non-behavioural: a landing

### BEAD-09 … BEAD-34

The remaining beads follow the same shape per slice — dev beads red first over the leg the Beads table names, a test bead holding that slice's PRD scenarios, a review bead over `beadloom diff --since` the slice base, a tech-writer bead over the SPECs the Beads table names, a coordinator PR bead — with these specifics:

- **BEAD-09–11 (S2):** the boundary block's exact grammar is fixed in the templates command and read by one reader; `waves` prints one row per slice with members open, created since the freeze, closed over the last K landings and the budget remaining; `landing-check` refuses with the slice and the boundary named; a `regression-of:` note line marks a regression.
- **BEAD-16–17 (S3):** the `incident` row is read by the routing without a code change (measured by Explore, section D5); the INCIDENT template carries Timeline, Causes (`cause | evidence | bead | guard`) and What protects now; the sensors name their populations and the approximation of minutes from checkpoints; Q5 (bd's bead type for an incident) is measured here and recorded in CONTEXT.
- **BEAD-20 (S3):** BDL-083's BDL-UX #511 is written as the first incident document under the new type, each cause bound to a bead of this epic or of BDL-083.
- **BEAD-22–23 (S4):** the leg fires only when touched functions intersect a declared core; the `RED:` names are checked against the suite and their node binding; the review role's template refuses a slice without the run.
- **BEAD-28 (S5):** the version reader's population table (BDL-UX #512's four shapes among it) is the first generated contract; `docs audit` compares the SPEC block with the committed file.
- **BEAD-29–30 (S5):** the marker rule reads code paths of a commit's changed files (Q2), the churn finding counts beads by trailer with threshold three between release tags (Q6).
- **BEAD-34 (S5):** the MAJOR release by the BDL-079 recipe, verified on the downloaded wheel.
