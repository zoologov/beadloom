# PRD: BDL-084 — Stop-line: a slice has a boundary, red is fixed at the cause, debt lives in a ledger

> **Status:** Approved
> **Created:** 2026-10-27

---

## Problem

Beadloom ships an agentic flow (`/task-init`, `/coordinator`, the role subagents, the Gate) that is honest step by step and has no stopping rule. Two failures of the same missing rule were measured in October 2026:

- **The green side — green that never comes.** The S4 slice of BDL-083 ran for nine days without an exit (BDL-UX #511). Every dev prompt required a population table over shapes the agent chose and findings outside the bead; the coordinator's rule turned every false word into an S4 bead that had to land before the review pass; the slice's membership was never defined. Measured: 180 BDL-UX entries filed in nine days; the S4 queue grew from 4 to 13 beads after the third review pass; six beads rewrote one file (`project_facts.py`, 761 → 1 014 lines) in one day, each replacing the previous one's SPEC sentences; about 1.5 hours of verification per bead whatever its size; `beadloom waves` at `753f7852` gave 12 waves for 11 beads behind one running bead. The flow measured every verdict of the tool (`measured by beadloom …` on every line) and nothing about itself: no number for findings per landing, open beads per slice, or minutes per landed bead.
- **The red side — red that gets silenced.** On an external project's upgrade from 2.1.0 to 9.0.0 (ROADMAP item 15, 2026-10-21), `lint` reported 904 `cycle:error` lines; the agent's first proposal was `severity: warn` plus a guard plus an `until`, which greens the gate without removing the cause. The owner refused it and the cause was removed (16 edges, 50 import lines). Nothing in Beadloom would have refused the first proposal: `layers.exempt`, `forbid_import.exempt` and `flow.yml overlays.suppress` carry no `reason`, no `until`, no tracker reference, and `ci` reads none.

Both are one defect: the shipped flow has no rule for when a slice ends and no rule for what a deferral must carry. The owner's standing standard — craftsmanship: not only working, but well-crafted, so never a half-measure, a stub or a temporary solution — lives in one project's CONTEXT and in one coordinator's prompts, not in the product every adopter installs. Craftsmanship is the cure for broken windows: a flow that lands one half-measure teaches every later agent that half-measures land.

## Impact

- **Adopters' teams:** an agent under the shipped flow can either green a red gate with an exemption nobody retires, or loop forever on an honest fix chain. Both end in a human reading transcripts to decide when to stop. The flow's promise — durable state in files, verdicts you can read — does not cover its own progress.
- **Beadloom's own development:** BDL-083 is the longest work item in the project's history; the team model and federation (the roadmap's top priorities) waited behind it.
- **If not fixed:** every future fix chain repeats the loop, every exemption is a silent debt, and the quality standard depends on who is coordinating that day.

## Goals

- [ ] A slice declares its boundary (member entries or classes, plus regressions) and a finding budget in the PLAN, and Beadloom refuses to land a bead outside it — measured by a landing of an out-of-boundary bead refused with a line naming the slice and the boundary.
- [ ] `waves` enforces a work-in-progress limit per slice and reports the slice's numbers (open beads, created since the freeze, closed over the last N landings) — measured by `waves` output over a plan at the limit.
- [ ] Every exemption and every deferred finding carries reason, `until`, a tracker reference and a trace, and `ci` goes red past `until` or when the bead is closed — measured by a `ci` run over an entry past its `until`.
- [ ] The review role refuses a slice whose touched core has no mutation run, and the test role's hand-back names the tests that went red and Beadloom checks the names exist and bind to the bead — measured on one slice end to end.
- [ ] `/task-init` has an `incident` work-item type whose causes bind to beads, and `docs quality` reports a cause without a bead — measured by an incident document with one unbound cause.
- [ ] The landing report prints flow sensors — findings per landing, open beads per slice, agent minutes per landed bead — from the tracker and the commits, not from memory.
- [ ] A reader's population table in its SPEC is generated from a committed test, and `docs audit` reports a SPEC table that differs from the test's output — measured on the version reader of #479–#503.
- [ ] The shipped CLAUDE.md core, `/coordinator`, `/task-init` and the role templates carry the credo (craftsmanship — not only working, but well-crafted; red fixed at the cause; debt only in the ledger; a slice has a boundary and a measured exit; never a half-measure, a stub or a temporary solution), and a lint or docs-quality finding names a landed change that carries a half-measure marker (`TODO`, `FIXME`, `temporary`, `stub`, an `until` without a bead) and a document line rewritten by several beads between two releases — measured on this repository's own history.
- [ ] Every rule above is checked by Beadloom, not declared: each has a `ci` leg, a `waves` row, a `landing-check` refusal or a `docs quality` finding, and a scenario in the suite.

## Non-goals

- A new tracker or a replacement for bd; the ledger is bead notes and PLAN rows the existing commands read.
- Executing project code to decide anything (the reader contract stays static).
- Changing the severity ranks or the review flow of BDL-083; that epic finishes under its freeze of 2026-10-27.
- A dashboard or a portal page for the sensors; they print where the landing report prints.
- Mutation testing as a required CI check for every adopter; the leg reads a declared core and refuses only what the flow asked for.

## User Stories

### US-1: A slice with a boundary
**As** a coordinator, **I want** the PLAN to declare a slice's members and its finding budget and `landing-check` to refuse a bead outside them, **so that** a fix chain ends by rule, not by mood.

**Acceptance criteria** (each references a scenario in `tests/acceptance/features/`):
- [ ] Scenario: `a bead outside the slice boundary is refused at landing with the boundary named`
- [ ] Scenario: `a regression of the slice's own work is inside the boundary`
- [ ] Scenario: `a slice past its finding budget sends the next finding to the ledger`

### US-2: A work-in-progress limit
**As** a coordinator, **I want** `waves` to refuse a new in-slice bead above the slice's work-in-progress limit and to print the slice's numbers, **so that** the queue closes before it opens.

**Acceptance criteria** (each references a scenario in `tests/acceptance/features/`):
- [ ] Scenario: `waves names a slice at its work-in-progress limit and the bead that waits`
- [ ] Scenario: `waves prints open, created-since-freeze and closed-over-the-last-landings per slice`

### US-3: Debt only in the ledger
**As** an owner, **I want** every exemption and every deferred finding to carry a reason, an `until`, a tracker reference and a trace, and `ci` to go red past the `until`, **so that** no debt is silent and none outlives its decision.

**Acceptance criteria** (each references a scenario in `tests/acceptance/features/`):
- [ ] Scenario: `an exemption without a reason, an until or a bead is refused by the rule loader`
- [ ] Scenario: `ci goes red on an exemption past its until`
- [ ] Scenario: `ci goes red on an exemption whose bead is closed`
- [ ] Scenario: `a cycle rule refuses an exemption and says a cycle is removed, not exempted`

### US-4: Proof by bite, not by colour
**As** a reviewer, **I want** the review role to refuse a slice whose touched core has no mutation run and the test role's red-first names to be checked against the suite, **so that** green means the tests bite.

**Acceptance criteria** (each references a scenario in `tests/acceptance/features/`):
- [ ] Scenario: `the review role refuses a slice whose touched core has no mutation run`
- [ ] Scenario: `a test hand-back naming a red-first test the suite does not contain is refused`

### US-5: An incident is a work item
**As** an owner, **I want** `/task-init` to scaffold an `incident` whose causes bind to beads, **so that** a root-cause analysis is state in files and each cause has a fix that can be followed.

**Acceptance criteria** (each references a scenario in `tests/acceptance/features/`):
- [ ] Scenario: `task-init scaffolds an incident with a causes table that binds each cause to a bead`
- [ ] Scenario: `docs quality names a cause of an incident that binds to no bead`

### US-6: The flow measures itself
**As** an owner, **I want** the landing report to print findings per landing, open beads per slice and agent minutes per landed bead, **so that** a diverging flow is visible as a number before it is felt.

**Acceptance criteria** (each references a scenario in `tests/acceptance/features/`):
- [ ] Scenario: `the landing report prints the slice's findings per landing from the tracker`
- [ ] Scenario: `the landing report prints agent minutes per landed bead from the bead's checkpoints`

### US-7: A reader has a contract
**As** a dev agent, **I want** a reader's population table to be generated from a committed test and audited against its SPEC, **so that** a divergence outside the table is a boundary of the contract, not a false word.

**Acceptance criteria** (each references a scenario in `tests/acceptance/features/`):
- [ ] Scenario: `docs audit names a SPEC population table that differs from the committed test's output`
- [ ] Scenario: `a population table in a SPEC carries the test it was generated from`

### US-8: The credo ships and is checked
**As** an adopter, **I want** the composed core, `/coordinator`, `/task-init` and the role templates to carry the credo — craftsmanship as the cure for broken windows — and Beadloom to name a half-measure marker in a landed change, **so that** the standard holds on my project without a human remembering it.

**Acceptance criteria** (each references a scenario in `tests/acceptance/features/`):
- [ ] Scenario: `the composed core carries the craftsmanship credo for every stack`
- [ ] Scenario: `lint names a landed change that carries a half-measure marker without a bead`
- [ ] Scenario: `docs quality names a document line rewritten by several beads between two releases`

## Acceptance Criteria (overall)

Behaviour-bearing criteria are scenarios; the suite holds their text and this list references
them by name. `beadloom lint` reports a referenced scenario the suite does not contain.

- [ ] Scenario: `a bead outside the slice boundary is refused at landing with the boundary named`
- [ ] Scenario: `waves names a slice at its work-in-progress limit and the bead that waits`
- [ ] Scenario: `ci goes red on an exemption past its until`
- [ ] Scenario: `the review role refuses a slice whose touched core has no mutation run`
- [ ] Scenario: `task-init scaffolds an incident with a causes table that binds each cause to a bead`
- [ ] Scenario: `the landing report prints the slice's findings per landing from the tracker`
- [ ] Scenario: `docs audit names a SPEC population table that differs from the committed test's output`
- [ ] Scenario: `the composed core carries the craftsmanship credo for every stack`

**Non-behavioural criteria** stay checkboxes and are labelled, so the absence of a scenario is
a stated decision rather than a gap:

- [ ] BDL-UX #511 and ROADMAP item 15 are the recorded sources of this work item, and the incident of BDL-083 is written up as the first `incident` document under the new type — non-behavioural: a document, read by people; its checkable part is US-5's scenario.
- [ ] The adopted practices are named in the RFC beside the leg each one grounds (craftsmanship and broken windows, Jidoka, genchi genbutsu, root-cause analysis, the deliberate-debt ledger, poka-yoke as mutation, Goodhart's second form, the error budget, the work-in-progress limit, the Theory of Constraints), each adopted as a checked rule and not as a name — non-behavioural: provenance of the design, not behaviour.
