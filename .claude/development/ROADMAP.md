# Beadloom roadmap

> **Development candidate 10.0.0** in `src/beadloom/__init__.py`.
> The last published version is 9.0.0. The candidate must pass the
> project switch and live acceptance before publication.

The owner set the order below on 2026-12-15. It supersedes the October order.
The [earlier roadmap](archive/ROADMAP-until-2026-12-15.md) preserves the adoption
measurements, the team model, the Stop-line proposal and the reasoning behind them.
Use `bd show <id>` for live state and `bd ready --limit 0` for dependencies.
The [UX log](BDL-UX-Issues.md) holds measurements. The tracker holds assignments.

## Where work stands

- **CI** requires nine checks on `main`. Eight come from GitHub Actions
  (15368) and `beadloom/workflow` comes from Beadloom (6274449).
  Only Beadloom Merge (6275306) may update main through a pull request.
  Leave PR 112 open for its owner. The separate portal browser job
  reported four failures. On 2026-12-16 the owner retired the writer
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
- **BDL-085 · Agent-independent workflow** (`beadloom-sa7s`) is in delivery preparation.
  The owner approved the [contract](docs/features/BDL-085/PRD.md) on 2026-12-16.
  The [approved RFC](docs/features/BDL-085/RFC.md) covers the
  [hand-off scenario](docs/features/BDL-085/hand-off.feature) and defines a
  [common development workflow](docs/features/BDL-085/agent-flow.md).
  On 2026-12-16 the owner required all three controls together and one full
  migration. Recovery uses a verified backup. No parallel workflow ships. The
  [migration map](docs/features/BDL-085/claude-migration.md) tracks the current
  CLAUDE.md by source and line range. Every project using the proposed SDD
  workflow must maintain [ROADMAP and Issues](docs/features/BDL-085/agent-flow.md#roadmap-and-issues).
  [Discovery and task inspection](docs/features/BDL-085/ACTIVE.md) are
  implemented on the development branch. A host can supply a confirmed,
  role-filtered read. The third [assignment](docs/features/BDL-085/PLAN.md)
  includes isolated execution and a read-only protected-target provider.
  The [ORD-17 checks](docs/features/BDL-085/acceptance-evidence.md) cover
  both client orders with a synthetic project. The [review](docs/features/BDL-085/REVIEW.md)
  covers the earlier implementation. Review the selected release separately.
  Keep [issues 540, 545 and 556](BDL-UX-Issues.md) open until live verification.
  Require a trusted journal, isolated execution and an independent Gate
  on the protected target. Follow the [transition plan](docs/features/BDL-085/TRANSITION-PLAN.md)
  and [integration procedure](../../ops/github_app_vps/INTEGRATION.md).
  On 22 December the [two-file scope check](docs/features/BDL-085/TRANSITION-PLAN.md#exact-scope-for-the-private-1000-delivery)
  verified the precise version and signature corrections on a local Git
  projection. The [Linux WorkHost profile](../../ops/workhost_vps/README.md)
  remains offline pending independent service and installation inputs.
  The review command now checks the assigned reviewer against the linked
  work and distinguishes the latest recorded verdict from the first.
  The source selection separates unrelated changes and private operator
  material. Recheck it against the authorised release head.
  Require a fresh read after completion and 24 hours without context loss,
  manual repair or bypass before a release decision.
  Merge, the single switch and publication each need a separate decision.

## P0 · One task across agent environments

A developer should be able to start a change in Claude Code, resume in Codex,
review in Cursor and finish in a terminal. Each participant needs the same scope,
decisions, outstanding checks and next action without access to the earlier chat.
A new client with only CLI or MCP access must have a usable sequential path.

### 1. Specify the common workflow

Start at `beadloom flow`. Resolve the four commands and five role duties from
one client-independent definition. Treat the first instruction as guidance.
Require verified transitions, protected integration and isolation of the
executor from authoritative writes, even when the client ignores the instruction.
The [process scenarios](docs/features/BDL-085/agent-flow.feature)
include callers with no editor configuration, hooks or subagents.

Document the task key, graph references, tracker IDs, working documents, checkpoint,
required evidence and completion verdict. A fresh clone should expose the project's
rules to a new agent. Keep one source for these rules, with a short entry point in
the repository root. Preserve user instructions and existing Beads sections.

The acceptance fixture starts a work item, stops the first session and continues by
ID in another session. Exercise missing tracker access, retry after partial creation
and a rejected close. A retry must create no duplicate task or duplicate role DAG.

Ship project-wide ROADMAP and Issues templates and reconciliation checks with
the common Spec-Driven Development workflow. Link each item to an approved
outcome. Capture defects, missing requirements, UX friction, improvements and
process problems in individual Issues records. Review both records at checkpoints
and completion, including the BRIEF route. Preserve priorities decided by the
owner. A verified no-change result suffices when nothing changed.

### 2. Start a project without client-specific setup

Start with `beadloom-nxiy` (#278). On 2026-12-15, at `a2f7a5ec`, a Cursor-only
installation wrote seven files under `.claude/` and passed `config-check`. In a
copy without that directory the check failed and `--fix` recreated five files.
The new release has one workflow. Setup, checks, refresh and repair never
create or maintain client integrations. Existing installations use a one-time
conversion. A project awaiting migration can inspect its data. It cannot run
the old workflow in the new release.

Reuse `beadloom-94ow` (#277), `beadloom-ba9w.26` and `beadloom-wrst` (#515)
for file ownership, retired integrations and manifest drift.

### 3. Carry state through the CLI and an optional MCP bridge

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

Keep Explore, Dev, Test, Review and Tech Writer as responsibilities. Run
mandatory guards and hooks within Beadloom. Any authorised caller can perform
eligible work sequentially. If independent review is mandatory, wait for a
different executor. Use `beadloom waves` before parallel work.

Use `beadloom-ba9w.8` (#156) for concise instructions, `beadloom-ba9w.12`,
`beadloom-ba9w.14` and `beadloom-ba9w.15` for context coverage and limits.
Read project checks from project configuration (`beadloom-uec1`, #525,
and `beadloom-rkiu`). Verify optional Git hooks at the effective path
(`beadloom-ba9w.23`, #357). CI checks the actual candidate and trusted evidence.
Before the first managed write verify the policy engine, enforced integration
checks and an isolated execution environment with a separate trusted writer.
Without any one, keep inspection and diagnostics available and refuse progress.
Test revocation on hand-off and loss of protection during work.

### 5. Migrate the whole project once

Use the [cutover plan](docs/features/BDL-085/claude-migration.md#cutover-and-rollback).
Preserve the shared project rules from BDL-083 D13 and resolve manual additions.
Move the complete `.claude/development/` tree to `development/` in this repository
in the same switch as the rules, roles, hooks, task bindings and workflow API.
Convert the current issue log, number claims and archive to `Issues/<number>.md`
and a generated `Issues.md` index. Preserve numbers, history and references.
Reuse the closure work in `beadloom-9yny` and the allocation model from
`beadloom-l9ee`.
Retire managed client registrations and the old writers. Preserve user-owned
files. Neither duplicate roots nor a fallback mode are allowed.

Rehearse on a copy. Verify a consistent backup of local work, Git, the live
tracker, configuration and evidence before switching. Test interruption and
restoration, including preservation of newer changes. Use a major release for
the [public API](../../docs/guides/public-api.md) changes and check the installed
wheel for retired entry points.

Test CLI alone, MCP alone, Claude Code, Codex and Cursor, each separately and in
combination. Verify a hand-off in both directions. Check the same failure cases
on Beadloom and a small non-Python project. Report skipped checks and reasons.

## After the verified 10.0.0 release

**BDL-087 · Agent interoperability through A2A and Agent Card**
(`beadloom-394g`, deferred). The owner reserved this epic on 2026-12-18.
Keep it outside the 10.0.0 release scope. Before starting, verify actual
publication and the downloaded release artifacts, then explicitly lift
the deferral. A version bump, local switch or merged candidate is insufficient.

Explore an optional A2A adapter over the existing flow and trusted host.
Use Agent Cards to discover advertised capabilities. The host authenticates
each caller, grants a bounded role and checks each transition. Preserve
the CLI and MCP paths, journal, review and integration controls.

Start with a client capability survey and an owner-reviewed specification.
Demonstrate delegation, progress, cancellation and resumption with two
independent clients. Require consistent IDs, refusal of stale or revoked
requests and one effect per replayed request.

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
of `beadloom-uoyf` after `beadloom-ze7s`. Include the locally verified
`beadloom-hux5` change in the release PR. Preserve the sequence of test binding, scenario coverage,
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
