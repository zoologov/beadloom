# Working with beadloom flow

Use `beadloom flow` to find out what a project requires, start a work item
or resume an assignment. A **key** such as `ORD-17` identifies the whole
change. A **task ID** such as `shop-93c` identifies one assignment in the
tracker. Keep the ID when switching clients. The
[hand-off walkthrough](./multi-agent-development.md) follows one assignment
through a rejected fix and a second review.

This guide covers the unreleased workflow. An installed CLI can show the
workflow and preview documents on its own. **Managed writes require a trusted
host supplied by the operator.** The package includes host components and
tests. It does not provision a running authority, worker isolation or protected
CI. For an existing installation, follow the [upgrade and recovery guide](./workflow-upgrade.md)
before changing the project's workflow. See the [public API changes](./public-api.md#workflow-changes)
for retired interfaces.

## First use

Run these reads from the project root, or supply `--project DIR` once.

```bash
beadloom flow
beadloom flow --json
beadloom flow templates
beadloom flow templates --document BRIEF
```

The first command lists four entries, the planning root and the three
controls. JSON also includes the local policy digest, role duties and
remedies. In an unbound checkout expect `enrolment: unbound`,
`trust: local_preview` and an empty `allowed_actions`. A successful preview
leaves all tasks unclaimed. No editor configuration, hooks or subagents
are needed for discovery.

For an existing assignment, go straight to the task. Substitute IDs from
your project for the examples throughout this guide.

```bash
beadloom flow --task shop-93c --json
beadloom flow --key ORD-17 --json
```

Check the project, key, task, role and candidate before acting. Read
`missing`, `blockers`, `next` and `allowed_actions` where present.
If the command fails or the expected action is absent, stop before editing
and [resolve the reported gap](#recovering-an-interrupted-operation).

| View | What you can rely on |
|---|---|
| Local inspection | With a project declaration and tracker access, match assignment IDs, dependencies, declared refs and specification digests. Check `source`, `graph` and `active_row`. Ownership and approvals remain unverified. |
| `confirmed_read` | A host can supply verified facts filtered for your role. You can inspect a hand-off without taking it. This channel grants no writes. |
| `managed` | A trusted host binds the session to a project, identity, role and workspace. A scoped JSON read can include `requests` for eligible actions. The host checks each submission again. |

### The four entries

Each call below is a read. Calling the first three entries without selectors
reports `needs_input` and the missing fields. Place selectors after the entry.

| Read | Purpose | Actions accepted with a separate request |
|---|---|---|
| `beadloom flow task-init --key ORD-17 --target src/orders.py --json` | Explore a path or symbol. Resume planning with the key alone. | `submit_plan`, `decide_plan`, `create` |
| `beadloom flow coordinator --key ORD-17 --json` | Inspect assignments, dependencies and the next eligible work. | `claim`, `record_check`, `review`, `return_for_changes`, `finish_role`, `complete` |
| `beadloom flow checkpoint --task shop-93c --json` | Inspect one assignment and its hand-off state. | `checkpoint`, `offer`, `accept`, `withdraw` |
| `beadloom flow templates --document ISSUE --json` | Preview a document. Omit `--document` for the list. | Read only |

The entry routes the request. For example, an authorised Dev submits a
`claim` through `coordinator` while keeping the Dev role. The host checks
the identity and role independently of the command name.

An MCP client can send `{"entry":"start"}`, `{"task":"shop-93c"}` or
`{"entry":"templates","document":"ISSUE"}` to `work_inspect`. Use
`work_apply` for one action. Both transports use the same host decisions
and request format. A scoped MCP session exposes only these two operations.
See [CLI discovery](../services/cli.md#workflow-discovery) and
[managed MCP](../services/mcp.md#managed-workflow).

## What permits a write

The operator must verify all three controls together, starting with the
first planning submission.

1. **Guarded transitions.** The authority authenticates the caller, validates
   policy, scope, approvals, ownership and versions, and records the result
   in a private journal. It verifies required effects by reading them back.
2. **Protected integration.** An independent verifier is required on the
   protected Git target. The executor has no bypass. Completion needs current,
   successful checks from the expected issuers on the exact candidate.
3. **Isolated writes.** The host confines each worker, its children and test
   code to their permitted workspace. Only the trusted writer may change
   shared Git state, the live tracker, ACTIVE and project records. Submit
   proposed files through the host's approved channel. Keep credentials,
   policy, approvals and journal outside the worker's reach.

A branch, linked worktree, local Git hook or clean test run cannot establish
that boundary. Even `preflight: eligible` only checks the prerequisites at
that instant. If one fails, stop dispatch and have the operator restore the
controls and verify the workspace before resuming. Projects without Git can
still use discovery and previews.

### Submit one action

1. Inspect the key or task with `--json`. In a managed read, find the action
   in `allowed_actions` and use the matching object in `requests`. For example,
   `requests.claim` already contains the task, candidate and context receipt.
2. Give a new operation a unique `request_id`. Complete the action's
   `input`. Preserve the supplied contract version, project, authority epoch,
   expected versions and receipt. The host supplies identity and permissions.
   Keep the request private and retain its ID for recovery.
3. Use the corresponding line in `commands` and send one UTF-8 JSON object
   on standard input, without read selectors. For example, if the completed
   request is in a private file named `claim.json`, run

   ```bash
   beadloom flow coordinator --request - --json < claim.json
   beadloom flow --task shop-93c --json
   ```

4. Verify the response and inspect again before the next operation. For a
   claim, confirm the owner, claim version, workspace and candidate before
   editing. An operation receipt describes the result of that operation.
   Only a fresh scoped read can offer the next request.

See [managed transitions](../services/cli.md#managed-transitions) for
response fields. The package includes the versioned schemas
`work-inspect.v1.schema.json` and `work-apply.v1.schema.json` in
`beadloom.application.work`.

## Start a work item

Read the approved roadmap outcome and search open and historical Issues.
Check for an existing key before submitting new work. Explore the affected
code before choosing the type. The target read returns `impact_argv`, which
you can run where project access permits.

```bash
beadloom flow task-init --key ORD-17 --target src/orders.py --json
beadloom impact --section -- src/orders.py
```

Use `beadloom ctx <ref-id>` and `beadloom why <ref-id>` in an indexed
project to check the affected graph nodes and dependencies. Record the
derived axes in the RFC or BRIEF, including unresolved sites, allowed
paths, exclusions and the owner's decisions with reasons. The owner approves
scope, work type and route. Explore creates no tracker assignment.

| Type | Stages requiring approval, in order | What the final plan contains |
|---|---|---|
| `epic`, `feature` | `scope` → `prd` → `rfc` → `context_plan` | PRD defines the need and acceptance criteria. RFC records the design and impact. CONTEXT and PLAN share one decision covering constraints and the Dev → Test → Review → Tech Writer dependencies. |
| `bug`, `task`, `chore` | `scope` → `brief` | BRIEF records the problem, solution, impact, acceptance criteria and planned assignments. A small plan can have one assignment. |

At each stage, inspect `next_stage`, `draft` and `approvals` by key. Use
`submit_plan` with the host's artifact ID and digest. An authorised caller
relays a verifiable owner decision with `decide_plan` and `decision_id`.
A request for changes leaves the stage open. Changing an approved input
requires fresh approval of affected stages.

Only after final approval, submit `create` with the returned approved input.
The host checks the live tracker and binds the approved assignments and
dependencies to real IDs. Verify `tasks`, `dependencies` and `documents` in
the receipt. Keep the returned paths. The default item directory is
`development/docs/features/<KEY>/`. Both routes use `ACTIVE.md` for progress.

### Project records and guidance

Every project using this workflow maintains the following records on both
routes, including documentation-only work.

| Default location | Responsibility |
|---|---|
| `development/ROADMAP.md` | The owner decides outcomes and priorities. Link each item to an approved outcome and retain the reasoning. |
| `development/Issues/<number>.md` | Record one problem or improvement with evidence, impact and decision history. The writer allocates stable numbers. Link a repeated observation to the existing number. |
| `development/Issues.md` | The writer generates the open and historical index from the numbered records. |

Use `beadloom flow templates --document` with `ROADMAP`, `ISSUE` or `ISSUES` to preview these
records, or with `PRD`, `RFC`, `CONTEXT`, `PLAN`, `BRIEF` or `ACTIVE` for
item documents. The built-in prompts are in English. The response reports
the configured document language separately. Previews create no files.

The project declares `work` once in `.beadloom/config.yml` or
`.beadloom/flow.yml` with `version: 1`, a stable `project_id` and an optional
relative `root`. Its first directory determines the project record location.
For managed work use at least one nested directory, such as
`development/docs/features`. Keep that subtree separate from `Issues`,
`Issues.md` and `ROADMAP.md` in the first directory, ignoring case.
Shared guidance lives in `.beadloom/flow/project.md`. Project additions under
`.beadloom/flow/` can extend `roles/<role>.md`, `commands/<entry>.md` and
`templates/<NAME>.md`. Check the scoped `guidance`, `roles`, `purposes` and
`sources` after a policy change. Editing a declaration cannot enrol a project.
See [project overlays](./project-overlays.md) for examples.

## Run the assignments

The coordinator reads the live wave, checks dependencies and identifies
who verifies the combined tree. Work sequentially when there are no parallel
workers. For [parallel waves](./parallel-waves.md), check for overlapping files and shared
outputs first. A commit lock orders commits only. The host must still
isolate workers and recheck readiness at claim time.

| Role | Work and evidence |
|---|---|
| Explore | Derive the impact and surface questions for the owner before planning. |
| Dev | Under a live claim, reproduce a failure, change approved files and record the exact diff and isolated checks. |
| Test | Verify the candidate. Record commands, environment, counts, coverage, failures and reasons for omissions. |
| Review | Use an independent identity and a read-only workspace. Check the specification and diff without the author's progress narrative. Record the verdict and findings against the candidate. |
| Tech Writer | Check affected documents and project links after approval. Record evidence even when the text already matches. |

Before approval, make sure each graph identifier survives the tracker's
`refs:` declaration unchanged. Use distinct, nonblank entries for acceptance
criteria, constraints and allowed paths. A BRIEF that requests independent
review needs a Dev assignment before Review, even when Test immediately
precedes Review.

Use `record_check` with a trusted `evidence_id` to reference a measurement.
The reservation pins the full measurement. If the provider returns different
facts under that ID after interruption, restore the original evidence before
retrying.
Check its `measurement` even after a successful submission. The host can
successfully record a failing test. Run the project's suite, type checks
and code linters separately from [the Gate](../services/cli.md#beadloom-ci).

### Save and transfer progress

Checkpoint after five observable steps or thirty minutes, whichever comes
first, and before switching tasks or finishing a role. The host evaluates
cadence at managed boundaries. A client may be unable to observe activity
between calls.

- Make the candidate available to the host, including any new files and
  the base for a patch. A path on the sender's machine is insufficient.
  Use `checkpoint` with the candidate ID, `previous` checkpoint number,
  `done`, approved decision IDs in `decisions`, `questions`, `blockers`,
  `issues` and a concrete `next_action`.
- For each issue observation provide a summary, surface, observed and
  expected behaviour, impact, severity and evidence ID. Use `issues: []`
  for no new observations. Existing findings still apply. The coordinator
  reconciles both project records at checkpoint and completion.
- The writer verifies the tracker comment, ACTIVE note and status row,
  and project records. Check the receipt for `record_digests` even when
  no record changed.
  `beadloom active-sync --check` can report drift. It cannot repair a hand-off.
- Offer an unblocked checkpoint to a named recipient with `offer` or set
  `offer_to` on the checkpoint. Stop editing. The host retires the sender's
  workspace. Ownership stays with the sender until the recipient verifies
  the candidate and submits `accept` from a fresh workspace.
- To cancel an outstanding offer, the sender or an authorised maintainer
  uses `withdraw` with a reason and a fresh grant. A maintainer acting for
  an absent sender can reoffer the frozen checkpoint after inspection.

### Review and finish

Each claimed role needs a current checkpoint and verified evidence to
`finish_role`. For Review, submit `review` first with the verdict evidence
ID in `evidence_ids`. Use `approve` with empty `findings` or `request_changes`
with specific findings. The coordinator uses `return_for_changes` with the rejection's
request ID. Resume the original assignments. Verify the resolutions on
the new candidate before approving. Changing clients cannot establish
review independence.

A documentation edit after approval starts a new verification round.
Checkpoint that change separately from an offer. Recheck the new revision,
including independent review. The optional [AI tech-writer](./ai-techwriter.md)
is a separate integration and cannot discharge the role by running a job.

The authorised coordinator checks `item_status`, `reviews`,
`document_checks` and `protected_checks`. The host verifies the combined
candidate, project records, workspace history and protected results again
on `complete`. A skipped required check leaves work open. Completion does
not push, open or merge a pull request, tag a version or publish a release.

## Recovering an interrupted operation

| Result | Next step |
|---|---|
| Exit 0, `ok` | Check whether this was a read, a prompt for input or a confirmed operation. Inspect again before acting. |
| Exit 1, `refused` or `conflict` | Read `reason` and any `guard` details. Recheck scope, owner, claim generation, policy and current candidate. Preserve unrelated edits. Resolve the cause before trying again. |
| Exit 1, `partial` | Inspect by key or task as the original caller. Compare `pending_request`, `effects` and `missing`. Resume the offered request with the same ID and input and a fresh receipt. |
| Exit 2, `invalid` or `unavailable` | Check selectors and request shape. For `migration_required`, verify the installation. For `authority_unbound`, reconnect through the trusted launcher. Restore missing providers before proceeding. |

A timeout can occur after a write. Inspect first. Replaying a committed
request as the same authorised caller returns its receipt. Reusing the ID
for a different intent conflicts. Never allocate a second graph or transfer
a partially written checkpoint. If `source` is `export` and the tracker is
offline, use the result to locate the item and restore live access before
claiming it.

For operator procedures see [workflow upgrade and recovery](./workflow-upgrade.md).
For implementation details see [the workflow service](../domains/application/components/work-flow/DOC.md)
and [host adapters](../domains/infrastructure/components/work-host/DOC.md).
