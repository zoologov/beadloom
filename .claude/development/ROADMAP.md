# Beadloom roadmap

> **Current version: 9.0.0** in `src/beadloom/__init__.py`. The changes on
> `main` since that tag are unreleased. S4 did not publish a package.

The owner set the order below on 2026-12-15. It supersedes the October order.
The [earlier roadmap](archive/ROADMAP-until-2026-12-15.md) preserves the adoption
measurements, the team model, the Stop-line proposal and the reasoning behind them.
Use `bd show <id>` for live state and `bd ready --limit 0` for dependencies.
The [UX log](BDL-UX-Issues.md) holds measurements. The tracker holds assignments.

## Where work stands

- **CI** requires eight hosted checks. On 2026-12-16 the owner retired the writer
  VPS. Both repository pipelines disable the writer. Projects with their own
  runner can still [configure the integration](../../docs/guides/ai-techwriter.md).
- **BDL-083 · Debt to zero** (`beadloom-ba9w`). S1–S3 merged in PRs #106–#108.
  S4 merged in [PR #110](https://github.com/zoologov/beadloom/pull/110) at `3ee9c460`.
  [S5–S7](docs/features/BDL-083/PLAN.md) remain open. The next work draws on
  their portability issues and keeps the existing task identifiers.
- **BDL-084 · Stop-line** (`beadloom-ryfg`). The [five-slice plan](docs/features/BDL-084/PLAN.md)
  is approved. The S4 merge clears the first two dependencies. The ledger can be
  designed independently. Apply the role and coordinator duties to the shared
  workflow once its contract is defined.
- **Next · BDL-085** is the proposed key for the agent-independent workflow.
  Stage 0 covered preservation, S4 and planning. Stage 1 starts with the contract
  and a failing hand-off scenario. No client migration has shipped in Stage 0.

## P0 · One task across agent environments

A developer should be able to start a change in Claude Code, resume in Codex,
review in Cursor and finish in a terminal. Each participant needs the same scope,
decisions, outstanding checks and next action without access to the earlier chat.
A new client with only CLI or MCP access must have a usable sequential path.

### 1. Specify the common workflow

Document the task key, graph references, tracker IDs, working documents, checkpoint,
required evidence and completion verdict. A fresh clone should expose the project's
rules to a new agent. Keep one source for these rules, with a short entry point in
the repository root. Preserve user instructions and existing Beads sections.

The acceptance fixture starts a work item, stops the first session and continues by
ID in another session. Exercise missing tracker access, retry after partial creation
and a rejected close. A retry must create no duplicate task or duplicate role DAG.

### 2. Install only selected integrations

Start with `beadloom-nxiy` (#278). On 2026-12-15, at `a2f7a5ec`, a Cursor-only
installation wrote seven files under `.claude/` and passed `config-check`. In a
copy without that directory the check failed and `--fix` recreated five files.
The same selection must govern setup, checks, refresh, repairs and orphan detection.
Preserve existing user edits. Require explicit selection for client-specific writes
in a new neutral mode. Preserve the upgrade path for old configurations.

Reuse `beadloom-94ow` (#277), `beadloom-ba9w.26` and `beadloom-wrst` (#515)
for file ownership, retired integrations and manifest drift.

### 3. Carry state through CLI and MCP

On a three-node fixture `prime` returned identical JSON through both interfaces.
The four tasks created by MCP `task_init` lacked the metadata needed to resume
(`beadloom-6wn4`).
The first `bead_context` could not select a node. A checkpoint wrote a comment and
missed ACTIVE. Supplying the work-item key and graph reference restored the note
and context. The empty template still had no row to update.

Use one application operation per transition. Resolve a work item explicitly,
including its planning root. Keep a single writer for ACTIVE, with a visible result
for every attempted update. Reuse `beadloom-76fp` (#260), `beadloom-v0z5` (#272),
`beadloom-8etx` (#513) and `beadloom-bdnv` (#230 and #355). Until the branch
lookup is fixed, keep the full key in its own path segment.

### 4. Separate role duties from execution

Keep Explore, Dev, Test, Review and Tech Writer as responsibilities. Express the
workflow once. Generate client-specific commands, launch mechanisms, model choices
and event bindings in adapters. If an independent reviewer is mandatory, wait for
a different executor. Parallel execution depends on the client and the decision
from `beadloom waves`.

Use `beadloom-ba9w.8` (#156) for concise instructions, `beadloom-ba9w.12`,
`beadloom-ba9w.14` and `beadloom-ba9w.15` for context coverage and limits.
Read project checks from project configuration (`beadloom-uec1`, #525,
and `beadloom-rkiu`). Keep optional event hooks distinct from Git hooks
(`beadloom-ba9w.23`, #357). CI remains the final enforcement point.

### 5. Verify the migration before moving documents

Test CLI alone, MCP alone, Claude Code, Codex and Cursor, each separately and in
combination. Verify a switch in both directions. Check the same failure cases on
Beadloom and a small non-Python project. Report skipped checks and their reasons.

Support existing `.claude/development/` paths before moving any content. Preserve
BDL-083 D13, where the Claude project fragment also supplies shared rules to Cursor.
Prove equivalence of work-item links, rules and gate results on a copy. Detect
conflicting roots, keep one write location and test rollback. Check the installed
wheel and the [public API](../../docs/guides/public-api.md) before release.

## P1 · Safeguards and adoption

- **Stop-line** retains its ledger, slice boundaries, work-in-progress limits,
  incident reports, mutation evidence and reader checks. See
  [BDL-084 decisions](docs/features/BDL-084/CONTEXT.md).
- **CI and export.** The GitHub workflow now has read-only access. Review fork
  policy and permissions before enabling any publisher (`beadloom-dlb6`,
  `beadloom-6hh3`). Resolve `beadloom-147x`
  before distributing exports with URL-derived repository names.
- **Mutation testing.** Deliver a valid change plan before requesting counters
  (`beadloom-e98b`). Address the separate 85.7% result against the unchanged
  88% floor on the S4 selection (`beadloom-gkru`). The second measurement was
  local. The GitHub job stopped at the first issue.
- **Viewer checks.** Revisit edge routing (`beadloom-ba9w.20`), the hover fixture
  (`beadloom-kkzj`) and the overview fixture (`beadloom-3ql5`).
  The S4 browser run failed four cases and left ten unexecuted. Repeat the full
  suite with the same no-skip setting.
- **Setup and review.** Build the setup wizard (`beadloom-nbpb`) and graph
  reviewer (`beadloom-e6s2`) on the shared operations. Reconcile closure evidence,
  planning documents and the tracker with `beadloom-9yny`.

## P2 · Debt, team adoption and federation

Resume the remaining BDL-083 batches with explicit boundaries. Keep the S5 placement
of `beadloom-uoyf` after `beadloom-ze7s`. Address `beadloom-hux5` before releasing
the new scope format. Preserve the sequence of test binding, scenario coverage,
document linkage and complexity measurements in the approved plan.

Measure simultaneous tracker updates across two clones before the hub pilot.
The library comes first, then the backend services, frontend and infrastructure.
Review the deferred BDL-060 work (`beadloom-8qqp`) against these needs. Preserve
the October plan for named mounts, CI aggregation and verified versus declared
connections. Evaluate the catalog separately after the pilot.

## P3 · Longer-term work

Revisit the BDL-066 draft on agent observability, additional role runtimes, the
catalog evaluation and wider integrations after the hand-off works across clients.
The [October backlog](archive/ROADMAP-until-2026-12-15.md)
records the remaining proposals. Model hosting, a plugin marketplace and a hosted
catalog remain outside the core.

## How to change this order

Keep historical decisions in the archive and current assignments in Beads. Reuse
the relevant bead before opening a new one. Record which revision and environment
a measurement covered. A finished task, a merge and a verified release are three
different milestones.
