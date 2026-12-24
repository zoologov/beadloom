# PRD: BDL-085 — Resume a task in another agent environment

> **Status:** Approved
> **Created:** 2026-12-16
> **Approved:** 2026-12-16

---

## Problem

The next executor needs the repository and a task ID. Today it may also need the
previous conversation to find the work item, reconstruct a decision or discover
which part of a checkpoint failed.

On 2026-12-16 at `2f71bfa4`, four fresh stdio MCP sessions exercised a disposable
three-node Python project with Beads 1.0.4. This repeats [UX #540](../../../BDL-UX-Issues.md)
(`beadloom-6wn4`). The clients in this measurement were protocol probes.

| Action | Observed result |
|---|---|
| Create task ORD-17 and checkpoint its Dev bead | Four IDs, BRIEF and ACTIVE. The response said OK. The comment was written, both ACTIVE flags were false and the file was unchanged. |
| Resolve the Dev ID in a new session | No graph ref. Adding `epic: ORD-17` and `refs: shop-order` manually restored context and a note. The table still had no row. |
| Repeat creation for ORD-17 | Four new IDs. The live tracker contained eight tasks for one request. |
| Create ORD-18 with no `bd` on PATH | An error and two newly written documents. |

These are baseline observations. The contract below describes proposed behaviour.
Operation names describe capabilities. Today MCP exposes `task_init`, `bead_context`,
`checkpoint` and `complete_bead`. There is no equivalent end-to-end CLI route yet.

## Impact

A lost decision changes what gets built. A duplicate assignment lets two agents
edit the same files. Evidence from an earlier revision can make an unfinished
change look ready. A reviewer given only the author's conclusion cannot independently
establish what the candidate does.

## Goals

- [ ] Resume by repository and one ID with zero pasted messages, manual metadata
  repairs or client session identifiers at either hand-off.
- [ ] Preserve every required fact below across CLI and MCP for the same actor,
  role and snapshot. Allow at most one writer for each assignment.
- [ ] In the four-role fixture, retries yield one work item, four stable task IDs,
  one dependency chain and one copy of each accepted checkpoint.
- [ ] Refuse every attempted close with a missing, failed or stale mandatory check.
  Demonstrate one successful close, including a retry after a lost response.

### Common agent contract

**Unit of work.** A project has a stable identity across clones. A work item has a
project-scoped key and a goal. A tracker ID identifies one assignment in that item.
The item links to its assignments in both directions. A session is disposable.
Changing client neither changes the assignment nor grants authority.

**What must survive.** A recipient can resolve these facts from durable sources
and inspect the originals. The [example](handoff.example.json) shows one transfer
before acceptance. Field spelling, storage layout and transport syntax remain open.

| Fact | Authority | Minimum visible to the receiving role |
|---|---|---|
| Identity and intent | Work item and approved documents | Project, key, task and type, goal, acceptance criteria, decisions with reasons and approval references |
| Scope | Approved scope, graph and project rules | All refs, allowed paths and exclusions, applicable rules, dependencies and unresolved gaps |
| Ownership | Live tracker | Role, responsible actor, status, blockers, current claim and permitted transition |
| Actual work | Git and a recoverable change set | Base, candidate revision, changed paths, changes outside the task, pending edits and how to recover them |
| Progress | Last acknowledged checkpoint | Version, author, completed steps, current failure, open questions, next action, intended recipient and required inputs |
| Verification | Evidence bound to the candidate | Check, command or job, environment, measured scope, result, omissions with reasons and retrievable evidence |
| Review and delivery | Independent verdict and protected CI | Reviewer, findings, disposition, exact reviewed revision, required checks and merge status when applicable |

The graph supplies architecture, the tracker supplies ownership, and Git supplies
the bytes. A checkpoint references them at a particular revision. An index can be
rebuilt. ACTIVE is a view with one designated writer. A stale view cannot override
a newer tracker claim. An exported tracker snapshot supports inspection only until
the receiving session can verify ownership against the live tracker.

For an epic or feature, resolve PRD, RFC, CONTEXT, PLAN and ACTIVE. A small task
uses BRIEF and ACTIVE. The example uses a proposed neutral planning root. Existing
items can resolve to the legacy root. The key and recorded binding take precedence
over a branch name. A client must never create a second root just to resume.

**No loss** means exact recovery of the facts required for the next authorised
action. A concise view may link to more detail. It must name anything omitted
and show how to read it. Missing essential data blocks the action. Keep decisions
and their rationale. Exclude transcripts, private reasoning, credentials and local
session secrets. A referenced document is evidence, never permission to execute it.

### Operations and transitions

| Operation | Required outcome |
|---|---|
| Create or resume | Check prerequisites before writing. Bind the item to its tracker IDs, refs and documents. Replaying the same request returns the same IDs. Conflicting intent under the same key requires reconciliation. |
| Inspect | Resolve one task ID in a known project without taking a claim. Show the facts above, freshness, gaps and next permitted action. An ambiguous key or two competing document roots cannot select a winner silently. |
| Claim | Verify actor, dependencies, revision and current ownership. Only one authorised writer acquires a given task. A read or a branch name cannot transfer a claim. |
| Checkpoint and offer | Persist progress, decision references, evidence and next action against the expected version. Verify every required write. Publish a recoverable snapshot before offering it. The sender stops editing at the offer. |
| Accept and resume | Re-read the current version, verify the project and bytes, and accept the offer once. Invalidate the sender's write authority. A competing claim, revoked offer or changed snapshot requires a fresh read. |
| Verify and review | Record outcomes against the candidate. A reviewer sees the assignment, approved decisions, scope and diff first. Keep the author's assessment withheld until the verdict is recorded. Record the reviewer and revision. |
| Finish | Check the preconditions for this role only. Unlock the next role through tracker dependencies. Final completion additionally requires the current independent approval when required, document checks and the project's required CI evidence. Close once and return the recorded outcome on retry. |

**At each boundary**, return the affected IDs, observed version, outcome, effects
already committed, missing evidence and next permitted action. A partial write
names the successful and failed destinations. A retry repairs only the missing
effects. No complete hand-off is advertised until the required effects agree.
Stale writers cannot overwrite newer progress. Concurrent retries cannot create a
second graph of tasks. An abandoned offer remains visible for explicit recovery by
an authorised actor.

Each mutating request has a stable retry key and an expected state version.
The same retry key with different content is a conflict. An acknowledgement
includes the resulting version. The receiver checks the contract version before
acting. If it cannot interpret a required field, it reports the gap and makes
no changes. Optional client metadata may be omitted without affecting the result.

**Changes in flight.** A shared checkout can carry an identified working diff if
the recipient verifies its fingerprint. Another clone needs a reachable commit
or an accessible patch with its base and digest, including relevant new files.
A path on the sender's disk is insufficient. Leave unrelated edits untouched.
If the base, candidate, rules or scope change, preserve prior evidence as history
and re-evaluate affected checks before relying on them.

**Client independence.** The same business rules apply to CLI and MCP. A client
may lack hooks, subagents or a particular model. The sequential route still works.
Explore identifies scope before work is split. Dev implements, Test verifies,
Review judges, and Tech Writer checks documents. These are responsibilities.
A different client alone does not establish an independent reviewer. If a
required capability or distinct reviewer is unavailable, state what is missing
and wait. A skipped mandatory check cannot count as passed.

**Completion boundary.** Role completion, project acceptance and a merged PR are
separate facts. Never require a downstream review to unblock that same review.
The terminal can request closure only with the appropriate authority. A local
`beadloom ci` result alone cannot prove that the test suite or remote checks ran.

### Walkthrough of ORD-17

The [acceptance feature](hand-off.feature) defines the steps. Each session starts
with a verified project and one ID. Switching clients and changing roles are
separate transitions. The first transfer continues Dev. The second starts Review.

| Recipient | What it must discover before acting | Evidence left for the next session |
|---|---|---|
| Claude Code · Dev | Count all rows except cancelled orders. Reused IDs are valid. | A failing test at A, decision D1, checkpoint 12 and a transfer offer for `shop-93c`. |
| Codex · Dev, then Test | Read [checkpoint 12](handoff.example.json), verify A and accept ownership before editing. | Reproduce 3 instead of 2. At B the initial test passes. Finish Dev and then Test, each under its own claim. |
| Cursor · Review | Resolve `shop-s3t` to ORD-17 and B. Reconstruct the approved rule independently. | A refunded order should count as 1. B gives 0. Record R1 against B and request changes. |
| Codex · Dev, then Test | Resolve `shop-93c` again, including R1. The tracker explicitly reopens the existing assignments and invalidates their downstream results. | At C exclude only cancelled rows. Record the four passing cases and re-offer review. |
| Cursor · Review | Resolve `shop-s3t` to C. Check the original requirement and R1 against the new diff. | A fresh verdict for C. The rejection of B remains in history. |
| Terminal · authorised maintainer | Verify the Tech Writer result, independent verdict and required checks on C. | One completion receipt, even when the response is lost and the request retried. |

On 2026-12-16 a disposable Git repository and four fresh clones reproduced A's
failure twice, B's passing original test and failing counterexample, and all four
passing cases at C. That exercise checked the example's code and revisions only.
Native client sessions, automatic claim transfer and final closure remain unverified.

## Non-goals

- Replacing Beads, implementing a model scheduler, transferring chat history or
  inferring authority from a vendor account.
- Moving existing planning files or installing client configurations in this step.
  Existing projects must remain readable through their configured roots.
- Claiming native client compatibility from a protocol probe. This draft specifies
  the observable result. A later RFC chooses the interfaces and persistence design.

## User Stories

### US-1: A developer switches clients

**As** a developer, **I want** to resume a failing test by ID, **so that** a fresh
session can continue from the exact change and preserve the original decision.

**Acceptance criteria** — [ORD-17 across three clients](hand-off.feature).

- [ ] The incoming executor recovers both the expected count and the reason two
  rows with the same ID must count twice before making a change.
- [ ] The original writer can no longer publish an update after acceptance.

### US-2: A reviewer returns a change

**As** an independent reviewer, **I want** to reproduce a counterexample and bind
my verdict to a revision, **so that** a later fix cannot inherit an old approval.

**Acceptance criteria** — [ORD-17 across three clients](hand-off.feature).

- [ ] A rejected candidate remains open. The next session retrieves the finding,
  changes the candidate, repeats the checks and requests a fresh verdict.

### US-3: A maintainer recovers interrupted work

**As** a maintainer, **I want** explicit recovery after a failed write or stale
claim, **so that** retrying has a single observable effect.

**Acceptance criteria** — [failure and retry cases](hand-off.feature).

- [ ] Missing prerequisites, duplicate creation, ambiguous roots, a partial
  checkpoint, concurrent acceptance and a stale close have distinct outcomes.

## Acceptance Criteria (overall)

The [Gherkin scenarios](hand-off.feature) are draft acceptance specifications.
They live beside this PRD until bound to executable steps. Parsing the feature
or inspecting the example is not evidence that the product implements it.

- [ ] Run ORD-17 in fresh Claude Code, Codex and Cursor sessions and finish in a
  terminal. Repeat with the first two clients reversed and with CLI-only and MCP-only
  access. Compare role-equivalent results, ignoring presentation and session metadata.
- [ ] For each transfer record client and version, actor, task ID, checkpoint,
  candidate, missing facts, next action and actual outcome. Zero missing required
  facts and zero silent writes are allowed.
- [ ] On every refusal verify both the reason and the unchanged protected state.
  For partial writes verify the exact effects and successful replay.
- [ ] A fresh clone can find the working rules from the
  [root entry point](../../../../../AGENTS.md). No previous chat or editor plugin
  is needed to discover the next step.
