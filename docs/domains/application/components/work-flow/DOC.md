# Work flow (component)

## Workflow conversion

Managed work now has a single installed entry point per transport.
A missing binding reports `migration_required` on a valid write request.
A mixed client selection and work binding is invalid. The policy
reader also rejects invalid tagged values and overflow during YAML
construction. A declaration exceeding the file size limit or using a
non-mapping root cannot authorise repair or legacy allocation.
A failed read cannot establish an absent binding or permit an earlier
writer. Use `beadloom config-check` to diagnose the file.

The offline kit
uses the read-only `GraphReader` protocol in `role_graph.py` to validate
every approved tracker ID and edge before it creates a fresh authority.


**Source:** `src/beadloom/application/work/`

## Managed integration

`Coordinator.publication()` holds the writer lock across the handoff of
the current certificate and validated journal history. `GitHubVerifier`
binds its receipt to that history and its externally trusted generation
when a journal provider is attached. `final_evidence` records the attempt,
check suite, job IDs and the protected results for final comparison.

The independently enrolled merge service rechecks the approved revision,
review and CI evidence. The automatic path requires explicit operator
policy and a live journal. The transition-period owner's signature cannot
replace those inputs. A verified squash and recorded work completion
remain separate operations.

### Completion after a squash

The original binding stays fixed. After the branch moves, the operator
connects the ordinary `WorkHost` to `managed.readback` and the merge
service's authenticated `Merger.managed_decision` reader. The response
to submitting the merge is insufficient on its own. Verify the actual
merged PR, expected writer, new tip, parent and tree together with
the original head, base, independent checks, generation and journal.
A result attestation can be renewed for a confirmed decision after the
publication checkpoint expires. It cannot grant a new integration.
See the [operator procedure](../../../../../ops/github_app_vps/INTEGRATION.md#confirm-the-squash).

For an interrupted `complete`, the current principal can present the
original request using a fresh ticket. If its generation changed, require
trusted replacement of that exact request and confirmation that the old
writer stopped. Only reconcile an already applied effect on this path.
Verify the single tracker marker and the final journal receipt on
subsequent reads and replays. A different principal cannot inherit
authority from a saved request.

### Protected reads after integration

For a task inspection, `WorkHost` reads the protected target before and
after building the local view. With a `SquashReader`, `read_phase` lets
nested checks reuse the first observation while revalidating the merge
decision, journal history, generation, publication and enrolment. The
original expiry still applies. `record_reads` shares this observation
only with a `ProjectBook` using the same `ControlChannel` object.
A separate channel runs its own checks even if its binding is identical.
Share a channel only when both readers already use one authority.

The two observations must agree apart from their timing. The host checks
the task version and pending effects again under the journal lock before
returning the view. A concurrent confirmation invalidates the view even
when the task version stays the same. Each request starts a new read.

When `ProjectBook` has a separate channel with a `SquashReader`, the
coordinator calls `closure_reads` for each completion decision. The two
views in `ClosureReads` use the book's own grant. The opening view reads
the initial report and revalidates its observation while checking closure.
The closing view reads the protected target again for the final report.
The two observations must match. A change of channel, loss of isolation
or revoked grant blocks completion even if the coordinator still has access.
Neither view carries over to the next authorisation.

The coordinator obtains fresh authorisation before reservation, observation,
writing, confirmation and commit. It rechecks completion permission after
the final target and enrolment checks. For a replacement, it also rechecks
the exact grant, the previous writer's retirement and the existing marker.
A withdrawal at this stage blocks the ticket or the next effect.

Only the original writer can add a missing marker. It checks the target
again after settlement and reads the marker immediately before posting.
A matching marker prevents another post. Conflicting or duplicate markers
stop recovery. The lookup and the post are separate tracker calls, so the
host must enforce a single writer.

### Local request counts

We measured GET requests to a simulated GitHub API on a Mac with local Git
and SQLite. The tracker had saved the marker but its reply was lost. Both
configurations used the same read adapter and binding. In the second,
`ProjectBook` had a separate control channel.

| Operation | Shared channel | Separate channels |
|---|---:|---:|
| Inspect pending completion | 64 | 128 |
| Confirm with a replacement grant | 416 | 800 |
| Replay the confirmed request | 32 | 32 |
| Read the completed task by ID | 64 | 128 |

Each full observation used 32 GETs. With separate channels, confirmation
required 13 observations by the host and 12 by the record reader.
The counts exclude calls to other trusted services. Measure latency,
expiry and rate limits on the intended services before use.

## Overview

`inspect_work` answers read requests from a project root and a `Selection`.
Bare discovery needs no tracker, client settings or graph database. It cannot
bind a trusted caller, issue a write receipt or change a work item.

## Public surface

`catalog.py` defines the command registry, each role's responsibility and
the sections and prompts for each document. The Click commands render the
inspection result. A template preview uses built-in English prompts and names
the configured document language separately. It writes no files.

`policy.py` reads the local project declaration and instructions. One optional
`work` mapping in `.beadloom/config.yml` or `.beadloom/flow.yml` selects
`version: 1`, a stable `project_id` and a relative planning `root`. The project
ID starts with an ASCII letter or digit and can contain letters, digits,
dots, underscores and hyphens. The 160-character limit matches `work_apply`.
A configured `issue_log` in the project configuration also participates in
the policy digest for a declared workflow. Removing the declaration requires
a new binding even if the previous issues are still on disk.
The default root is `development/docs/features`. The policy checks the
[literal planning path](../../../infrastructure/components/doc-roots/DOC.md#workflow-conversion)
before computing the digest. Client selection does not participate
in the fingerprint. Shared text goes in `.beadloom/flow/project.md`.
Project additions under `.beadloom/flow/` can extend a command, role or
template through `commands/<name>.md`, `roles/<name>.md` and
`templates/<NAME>.md`. These files supply local guidance only.

The digest covers the resolved definitions, routes, mandatory guards and
hooks, isolation requirements, role duties and final obligations. Its presence
does not authenticate the project or attest that checks ran. Unverified
controls prevent any mutation through this command family.

## Reading an assignment

`snapshot.py` matches the selected ID against one complete tracker answer.
The work key, operation, logical assignment, role, project and format come
from explicit string markers. The application rejects duplicate logical keys,
unresolved blocking edges, conflicting roots and competing document families.
The document reader in `records.py` compares the declared tracker references
against the item’s BRIEF or RFC axes. A contradictory decision stops inspection.
An explicit list of permitted references does not prove a human approved it.
The reader checks all declared references against the existing index in read-only
mode. It uses a private temporary copy because opening a WAL database can
create sidecar files even during a read. The copy needs temporary space equal
to the index size. If pages are pending in a journal, the index changes during
copying or the file is unavailable, the view reports a gap. The `active_row` result compares
the selected task's status in the ACTIVE table with the tracker. The reader
scans one bounded line at a time so accumulated checkpoint notes can exceed
the size of an individual request. Missing,
ambiguous and stale rows are reported without rewriting the document. Even
a matching row does not establish a confirmed checkpoint.

This public view can show assignment IDs, dependencies, task state and
specification paths with SHA-256 digests. It omits assignees, author comments,
the contents of working notes and the verification narrative. A project
declaration is local input. Scope approval, current ownership, checkpoint
contents, candidate identity and check evidence remain unverified until a
trusted source can supply them. Neither a read nor an empty blocker list
can grant a claim or produce a review verdict.

If the tracker is unavailable, the caller may locate an item in an existing
`.beads/issues.jsonl` export. The result is marked `source=export`, reports
`tracker_offline` and exits 2. A successful live lookup that finds no match
cannot be replaced with a stale exported task. Neither path returns free-form
tracker messages or writes a progress row.

## Confirmed read

A trusted service can inject a `ReadChannel` from `authority.py` into
`inspect_work`. The host binds an authenticated principal and role to a
canonical root, project, key, task, epoch, policy, claim generation, review
round, checkpoint and exact candidate. It supplies the live tracker listing
and the last acknowledged hand-off. The host owns authentication, durable
storage and the freshness of its callbacks. A Python object by itself cannot
prove those guarantees. Never accept it in client input or project settings.

`resume.py` checks the binding before requesting private data. It compares
every assignment and edge with the approval, checks the current specification
digests and scope, checks the selected status row and binds measurements to
the same candidate and policy. Every required check must have one current
measurement or a named reason it remains outstanding. Invalidated approvals,
conflicting evidence and stale claims yield no private fields. The application
rechecks tracker state, policy and the live grant before returning a result.
A failing channel cannot downgrade to an exported snapshot.

A recipient sees the decisions and their rationale, approved paths, existing
owner, checkpoint offer, actual evidence, outstanding checks and next action.
An independent reviewer gets a filtered view. The author’s progress, questions
and proposed next action stay withheld. Even the confirmed view grants no
writable action, publication permission or completion receipt.

## Host preflight

A trusted launcher supplies a `ControlChannel` for a single project, assignment
or planning key and workspace generation. The caller cannot select it on
the command line. An installation without a launcher reports unverified
controls. This component checks facts returned by the host. It cannot turn
a local branch, a directory or a string in a request into proof of protection.

| Control | Evidence checked in `protection.py` |
|---|---|
| Transitions | Identity, scope, stage, ownership and evidence guards plus before, after and read-back hooks |
| Integration | Exact target and base, one required result from the pinned independent verifier and no bypass principals |
| Isolation | Separate canonical workspace, denied access for worker, child and candidate, sole protected writer, no exposed credentials and revocation capability |

Each observation must cover the same binding, carry a source reference and
be current on the host clock. The binding is checked on both sides of a probe.
The host must authenticate the sources of its observations. An unverified
observation is a missing capability. A verified violation is a refusal. The
result applies only to this check. Re-evaluate it before every later effect.
A passing preflight still requires action-specific approvals. No write
handler is active in this slice.

`leases.py` holds one registry per authority process. The launcher supplies
an identity check on issuance and lookup. The registry rotates the generation,
rejects overlapping project and workspace directories and tracks filesystem
identity. Replacing a directory invalidates the lease. Revocation fences the
lease before the host stops the executor and its children. Failed retirement
keeps the slot fenced. Only verified retirement releases it. A process restart
requires the operator to fence the former host before admitting work again.

The host must provision the isolated workspace and independently enforce the
protected target. No OS profile or forge connection is installed automatically.
The macOS regression test exercises a disposable profile only. It cannot attest
a production machine or any other operating system.

## Isolated dispatch

`launcher.IsolatedRun` is an internal, single-use operation for a trusted
host. It accepts an operator-bound project and a `Job` with exact arguments,
input paths and permitted output paths. The host supplies the authenticated
lease registry, transition and target probes, an independent approval lookup
for this job and an execution engine. The standalone CLI exposes no launch
argument and issues no permission to submit a job.

1. Check the authenticated identity, project policy, private empty directory
   and job approval. Only a claimed Dev, Test or Tech Writer job can request
   outputs. Inspection and review jobs get read-only mounts.
2. Prepare the trusted runtime before exposing any project input. Require
   actual worker and child denial observations, matching mounts and evidence
   of revocation. Check all three controls again before dispatch.
3. Provision only the approved Git objects. Order staging and process launch
   against lease revocation under a per-assignment lock. No registry-wide lock
   is held during a slow external operation.
4. Poll the worker, cancellation signal and identity. Recheck protection during
   long work and before accepting a result. These checks happen at operation
   boundaries. An in-flight provider call can delay cancellation. Never publish
   a result based solely on an earlier check.
5. Fence the lease, terminate the registered worker and its descendants, and
   verify retirement. Check directory identity again before sealing. Return
   an immutable proposal only on successful execution. Reconcile any failed
   cleanup with the same run's `retry_retirement`. A retry cannot recover
   a permission to submit a proposal.

The [host adapters](../../../infrastructure/components/work-host/DOC.md) use
Git object reads and a local Docker engine. The operator creates the empty,
owner-only workspace outside every protected checkout, chooses a pinned
image and supplies a trusted credential channel. No client selects the
runtime, host filesystem, repository credential or verifier. Recreate the
binding after any change of actor, assignment, policy, target or generation.
A patch-only checkpoint still needs materialisation by the trusted writer.

### Protected target

`target.GitHubTarget` consumes read-only GitHub API observations for classic
branch protection. The operator pins the repository ID and full name, branch
reference, base SHA, required check and GitHub App ID. The probe checks the
repository and branch head on both sides of the protection read. It requires
a pull request, enforced admin rules, strict checks, no recorded bypass, no
force pushes or deletions, and one unambiguous matching issuer. A ruleset-only
answer, an unavailable provider or an unpinned check cannot establish these
conditions. See GitHub's [branch protection API](https://docs.github.com/en/rest/branches/branch-protection)
and [branch endpoint](https://docs.github.com/en/rest/branches/branches).

This checks the target's reported requirements. It cannot prove that a job
has passed for a candidate or that a particular workflow definition is trusted.
The independent verifier must check those facts separately before integration.

`verifier.GitHubVerifier` is the host adapter for a protected pull request.
`CheckPolicy` pins the expected Actions jobs, workflow ID and path, local
definition hashes, independent check name and dedicated App ID. Its
`observe()` method checks the whole required set and refuses a shared
issuer or expired observation. Bind that method to the host's integration
probe. A repository-specific list of checks belongs to the operator.

`publication.external_gate` loads a read-only `GateSource` from private
storage outside the working copy. The supervisor supplies the current
target, immutable commitments and verified witness hashes through a
separate authority. The verifier checks the certificate fingerprint,
each witness and the current generation. Revocation invalidates the view.

`verify()` evaluates the detached receipt on a real, independent Git
checkout and prepares a result for the App. It never waits for remote
jobs or submits results. `complete(run_id=...)` returns a `ProtectedHead`
for `Coordinator.remote` only after checking explicit success for all
required issuers and the same independent receipt. The run must identify
the exact pull request and revisions. The verifier rechecks the run
attempt, job links, check IDs and candidate before returning. See the
[operator guide](../../../../guides/workflow-upgrade.md#independent-github-verifier).

## Recoverable planning

`planning.Planner` runs inside the trusted host. It uses the
[private journal](../../../infrastructure/components/work-host/DOC.md#private-operation-journal),
a scoped control channel, an artifact resolver, an owner decision verifier
and the operator's permissions. Only the host may install them. A client may
relay a decision ID. It cannot choose who verified it.

`plan_model.py` describes the two routes. Both first approve the scope,
work type, outcome, issue links and graph references. The full route then
requires PRD, RFC and a single CONTEXT and PLAN decision. The small route
requires BRIEF. The final artifact includes a dependency graph with distinct
logical keys and unique graph references within each assignment. A BRIEF
cannot start with Review because it needs a separate author. The full graph
checks that Test waits for Dev, Review for Test and Tech Writer for Review.
If an approved terminal artifact lacks delivery details, inspection reports
`delivery` as missing and withholds `create`. An authorised planner can use
`submit_plan` to replace that stage and obtain a new decision.

The trusted artifact resolver supplies the exact canonical document bytes
and structured assignment graph. Preserve all authored decisions. Exclude
only fields proven to be mechanically projected by the writer. The digest
also covers the policy, key, project and approved parent decisions. Editing
an input removes the affected part of the active approval chain. Historical
receipts remain available to the authenticated original principal.

Scoped inspection signs short-lived context for the verified principal,
lease, work key, version, policy and offered actions. A restart requires
fresh context for a new effect. Replaying a committed request needs the same
principal and intent and returns its original answer. The receipt contains
no current write capability.

A terminal artifact can bind a structured delivery contract containing the
goal, acceptance criteria, paths, constraints, decisions and required checks.
Each published specification must fit in 8 MiB of source bytes. The
planner checks this limit before approval and again during activation.
An inspection applies the same limit to each file on disk. A delivery
requires nonblank acceptance criteria and a value for every field of each
decision, including its reason. Confirmed reads check those same fields.

The final decision permits a separate activation. It never allocates a task.
The host authorises activation only after verifying the terminal plan again.

## Activation and hand-off

The offline conversion kit distinguishes an approved assignment from
a preserved tracker row. An owner-approved hold can preserve a paused
epic, a returned task or an unoccupied merge queue. It grants no lease
or journal assignment. A held epic needs explicit verified binding before
dispatch. A merge slot is a coordination record and cannot be assigned.
The [tracker adapter](../../../../services/components/bd-seam/DOC.md)
checks the physical database independently of its logical project UUID.

The host supplies a live [tracker](../../../../services/components/bd-seam/DOC.md),
a project record writer and a way to verify that a previous writer stopped.
`activation.activate` takes a scoped planning view and approved digest. The
committed plan supplies the assignment graph and exact document bytes.
Conflicting documents, unavailable references or duplicate required check
names stop activation before any tracker effects. Check names must be nonempty
and have no surrounding whitespace. Existing approved specifications retain
their original bytes.

`allocation.py` matches each logical assignment to one real tracker ID using
project, operation, work key, role, assignment and format markers. It checks
parent and dependency edges. After an interrupted graph call, it allocates
only the proven missing nodes and reconciles missing edges by verified IDs.
A known assignment can locate the pending operation through `resume_activation`.
Reusing the key with the original intent returns the recorded binding.

`transfer_model.py` defines the task view, command bodies, workspace proofs
and replayable receipts. `item.py` holds committed assignment generations and
checkpoint state. `transitions.py` derives a proposed state without performing
writes. `destinations.py` compares live effects with that state. The narrow
ports in `tracker.py` keep the provider and host credentials out of the caller.

`transfer.Transfers` is scoped to an authenticated role, assignment, candidate
and claim generation. Its host-side actions operate as follows.

| Operation | Required evidence and outcome |
|---|---|
| Claim | Recheck live readiness and dependencies. Verify the assignee and operation marker before advancing the claim. |
| Checkpoint | Check candidate identity, scope and checks performed or deferred. Record the tracker comment, project records and a single ACTIVE image. |
| Offer | Bind the last confirmed checkpoint to the recipient and verify retirement of the outgoing workspace. The sender remains assigned until acceptance. |
| Accept | Require the intended principal, a fresh workspace, matching offer, immutable candidate and confirmed retirement. Read the new assignee back, then advance the generation. |
| Withdraw | Require a reason, a fresh boundary and the sender or an authorised maintainer. Invalidate the old offer without allocating a new task. |

`projection.py` compares the expected image before writing ACTIVE. The status
row and progress note land together. A conflicting edit stops the operation.
After a fresh inspection, `resume_activation` and both `retry_pending` methods
call `wire.recovery_wire`. For a request recorded through the transport,
it checks the stored role and request ID and reconstructs the original input
without the expired context receipt. Direct requests keep their original
form. The journal rejects a change of intent under the same request ID.
A missing response never means an operation failed before writing. The journal
preserves the last confirmed version and the list of unverified destinations.

Before appending a checkpoint comment, the writer waits for the earlier
writer to stop and checks the live marker again. It accepts a single exact
match. A duplicate or altered marker stops recovery. If the full comment
exceeds the [tracker limit](../../../../services/components/bd-seam/DOC.md#managed-work),
the same marker carries the SHA-256 digest of the canonical checkpoint input.
The journal retains the entire input. The recipient recovers the checkpoint
by task ID through the usual confirmed read.

When a control fails, the host must fence the affected grant. The
`ControlChannel.retire(binding)` callback lets the supervisor stop the worker
and revoke that grant. A supervisor that owns the worker lifecycle directly
must enforce retirement there. For an ordinary interrupted checkpoint with a
confirmed comment, a fresh lease can resume only if the host supplies
`replaces(binding, retired_generation, request_id)`. It must confirm retirement
and authorise that exact replacement. The principal, task, claim and candidate
remain fixed. The writer checks the proof again before each effect and records
the replacement lease with the recovered checkpoint. The old receipt cannot
authorise the new session.

`git_handoff.py` checks immutable Git candidates and keeps the host's retirement
proof in private storage. The host must supply the evidence reader and an
idempotent retirement callback. An exported tracker cannot satisfy these
requirements. A confirmed session can supply the existing read channel for a
fresh caller. A historical response never grants a new claim.

An offer, including `checkpoint` with `offer_to`, retires the sender's lease.
The isolated writer checks the private seal against the exact pending request
and rechecks all three controls before publishing the remaining effects.
After an interruption the original principal can inspect with a fresh grant
and resume only that request. The retired grant stays invalid.

If the sender is unavailable, an authorised maintainer can inspect the offer
without reading the author's checkpoint notes. Withdrawal with a reason
advances the claim generation and leaves the task frozen. A fresh inspection
then permits only an offer of the unchanged checkpoint. The host checks the
original seal again. The tracker keeps the sender as assignee until the named
successor accepts.

## Project-wide records

`project_records.py` provides the trusted host with `ProjectBook`. The first
component of the feature root binds the development directory. For the
default `development/docs/features`, the destinations are
`development/ROADMAP.md`, `development/Issues.md` and numbered Markdown files
in `development/Issues/`. Both planning routes require a recognised outcome
and existing links before the tracker can allocate the approved graph.

`project_model.py` records approved priorities, links, observations and
dispositions. The host supplies owner decisions, permissions, the evidence
resolver and an independent source of required findings for each candidate.
Planning intake can precede assignment. A repeated symptom needs an explicit
match. Duplicate decisions follow their surviving record and a deferral
requires an owner, reason and revisit condition. The project-record check
for completion revalidates decisions and the exact revision for a fix.
Unrelated findings remain visible to the coordinator. Retired issue numbers
keep their historical links and cannot be reused. They require no new
assignment or disposition to close the work.

`project_documents.py` uses the headings in `catalog.py` and renders the
numbered bodies, their open and historical index and the managed roadmap.
For a new document, `projection._install_new` uses `renamex_np` on macOS
or `renameat2` on Linux. The exclusive rename fails if a file has appeared
at the destination or if the platform lacks the operation. A successful
rename leaves one name even if the writer stops before recording success.
Staging files stay outside the numbered Issues directory. An extra hard link
or an unexpected entry still requires reconciliation.

Owner prose is preserved. The private project journal reserves numbers and
target digests under the same lock used for the assignment. Recovery checks
the old or expected bytes at every destination, then reads back the complete
set. A no-change checkpoint records its input and result without writing the
documents. An unexplained edit, missing collection or stale read blocks
progress. The host-confirmed view supplies a record digest, linked numbers
and unresolved numbers without copying author narratives to the reviewer.
A checkpoint receipt stores the exact `record_digests` of the verified
`ROADMAP.md` and `Issues.md` files, even for an empty observation list.
Replay reads those digests from the committed receipt after later changes.
The Dev assignment can inspect `issue_records` with the linked number,
relative path, digest and that item's observed and expected values. Each
observation includes the candidate and a safe evidence ID when available.
The writer checks the complete record against the project journal before
returning this selection. Private evidence, notes and observations from
other work stay out of the response.

A caller without a trusted host gets inspection only.

## Role completion and acceptance

`coordinator.py` reads a wave under the same project lock as the assignment
writer. A host binds the actor, capabilities, wave planner, independent
measurements and review workspace through the ports in `role_model.py`.
`role_graph.py` reconciles every task ID, edge, status, owner and operation
marker with the private journal. The planner's first eligible wave and
combined-tree owner survive a client restart. Claims also require a current
tracker readiness answer. A manual close cannot release a successor.

`role_rules.py` checks a current checkpoint, time and observable step limits,
role-specific measurements, review independence and the exact revision.
The trusted provider resolves evidence for each named duty. A failed
regression must precede implementation. Test needs measured passing results.
An independent reviewer can approve or return a candidate for changes.
The reviewer may renew a checkpoint after approval. Renewal keeps the old
verdict in the history and requires a fresh verdict for the new checkpoint.
It cannot transfer the approval to another reviewer.
The coordinator uses the current rejection ID to reopen the original tasks.
Dev and Test see outstanding finding IDs in the order they were first
reported, including earlier rejections separated by a migration or another
verification round. Each review assignment needs verified resolution of
its own earlier findings on the current candidate. Repeated IDs count once.
The writer checks affected references after approval. The host records
documentation failures and permits up to three repair attempts per round.

A new candidate starts a new round once any Test, Review or Tech Writer
assignment has finished or a review approval is current. This includes a
second Test changing the candidate before review and a Tech Writer changing
it in a BRIEF without Review. The writer must submit the change separately
from a hand-off. The host reserves the checkpoint before retiring any live
workspace. The first effect, `retire`,
records the private evidence for each outgoing lease. The isolated writer
rechecks those proofs and all three controls before publishing the comment,
reopening the original tracker IDs and updating project records and ACTIVE.
An interrupted request needs a new inspection. A replacement grant needs
the supervisor's `replaces` proof even when the interruption preceded the
comment. Confirmed retirement evidence stays bound to the old grant.

The new verification round clears old claims. Dependencies determine when
each assignment becomes available. The host preserves the checkpoint and
earlier decisions as history. Only checks
and approvals for the new round count toward completion. The previous
Tech Writer assignment can be claimed again after its dependencies finish.

`role_effects.py` verifies closure and reopen markers against the live
tracker and projects the updated ACTIVE rows. During recovery it writes
only an effect whose absence is confirmed. A completed item gets one tracker
marker and a private receipt. Completion never merges a branch or tags a release.

`acceptance.py` checks the detached certificate and required protected results
at different boundaries. The [CI Gate](../../features/ci-gate/SPEC.md) may
evaluate the first without any local journal. Completion also requires the
protected target and final candidate to be current, with a unique success
from each required issuer. The GitHub reader retains every required context.
An unpinned workflow check prevents admission. Any other unverified issuer
prevents final completion. The host must supply a trusted publication
service, fresh control observations and independent evidence providers.
Client files cannot supply those capabilities.

The target pins separate role and test digests in `required`. The role digest
binds the approved assignment graph, confirmed claims, candidate, round and
the finding IDs returned by `Item.required_resolutions(task)` for every review
task. The Gate compares each approval's references with this commitment.
A nonempty list requires a `review.resolved` witness for the same task and
revision covering the exact list. The verdict and role completion must agree
with that approval. The test digest binds each required check to its verified
reference for this head.

## Shared operation boundary

`protocol.py` validates the version 1 read and transition schemas shipped
with the package. The CLI and MCP bridge use the same action registry,
typed commands and outcomes. `wire.py` maps the protocol's
`return_for_changes` to the coordinator's rework command and converts the
journal's confirmed effects into the public receipt. No caller-supplied
identity, permission flags or alternate project path enter a transition.

For a validated action refused at command routing or by a managed transition,
`guard.rule` carries the refusal code, `guard.coverage` the attempted action
and `guard.enforcement_point` either `command` or `transition`. A partial write
instead reports verified and pending effects for reconciliation.

`bridge.py` binds a `WorkHost` to one authenticated actor and project.
The launcher provisions the trusted journal, controls, tracker, records,
measurements and signing secret outside the checkout. The host can serve
multiple fresh processes. Each read is limited to the grant and reports
the current version, candidate, scope, known blockers and eligible actions.
A fresh assignment on a changed candidate includes independently measured
paths, check outcomes and pending checks before the first claim. The same
holds when Dev reopens after review. A reviewer receives no author narrative
or implementer list. A coordinator without an assignment can verify only
the Git HEAD. It must still match after the measurements complete.

A scoped read includes project `guidance`, the current role's `roles` entry,
applicable command `purposes` and their `sources`. The receipt attests to
issuance. It cannot prove comprehension. The host signs the context,
including claim and lease, and checks it against a fresh view
before sending the command to the existing planner, transfer or role service.
An exact authorised replay can retrieve the saved answer after the item
advances. It never grants permission for another write.

For a new `create` request ID, the host uses the activation reference stored
with the item. It compares the authenticated creator, epoch, policy, base,
tracker, original version and complete canonical request to the committed
allocation. Only the retry ID and renewable ticket can differ. The result
carries the original ID, graph and confirmed effects. Another intent conflicts.

Creation and subsequent creator reads return `dependencies` keyed by
allocated task ID and `documents` with the original relative paths. Task
reads retain the specification digests and expose `document_paths` for
the permitted documents. A second live binding at the previous project
layout blocks inspection and claiming. The old layout is checked only for
collisions. An authorised task inspection can report `unresolved_refs`
after verifying the task, actor and live tracker graph.

The saved `checkpoint.author` survives transfers and withdrawals. The
current `owner` follows the live claim. An independent reviewer gets
neither the author's progress nor an ACTIVE link. The returning reviewer
can see their own `required_resolutions` for that review assignment.

The coordinator's `item_status` remains open until the guarded completion
succeeds. The coordinator can inspect reviewer identities, revision-specific
decisions, resolution references, evidence IDs and the current round's
`document_checks`. The host reports `protected_checks` separately from
the signed context. Before the squash, missing checks, stale heads and
issuer mismatches remain pending. After the squash, the host reports checks
from the final verified observation. A failed verification blocks the read.
Completion verifies the protected revision and each required check again.

A retained claim with reopened predecessors remains inspectable. The
workflow withholds write actions until they finish. Only a coordinator sees
the failed refs and proof references in `repairs`. A `checkpoint_due` refusal
reports `elapsed_seconds` measured at the transition. This changing value
stays outside the signed read. If two sessions of the designated recipient
race, the host checks the losing session's offer proof and the live graph
before reporting the confirmed owner. An overlapping local edit requires
reconciliation in a clean workspace. A missing change set requires recovery
of the candidate and evidence before acceptance.

The original request without its ticket is stored with the same operation
as the effects. If an acknowledgement is lost, inspect by key or task ID.
Only the original principal can recover the pending input. A new ticket
lets the caller resume that intent after the host verifies the destinations.
A reservation for `review`, `finish_role`, `record_check` or `offer` fixes the original
checkpoint deadline decision. Recovery still needs valid observations,
current permission and matching evidence. New requests must meet the
five-step and thirty-minute limits.
A changed request with the same ID conflicts. Even an unexpected provider
failure is checked against the journal before the host reports the outcome.

`record_check` resolves a single evidence ID against measurements for the
current revision and policy. The journal and receipt preserve the measured
result. A successful record operation can contain a failed measurement.
Neither a client-supplied success string nor a saved measurement can replace
the current role and protected-head checks.

## Collaborators

The [CLI](../../../../services/cli.md) parses selectors and renders Markdown or
JSON. Keep policy decisions in this component so other transports can share
the same answers.

## Testing

The [read budget scenario][budget] checks the number of protected observations
and verifies that the merge and marker remain unique. The [authority scenario][authority]
covers a late withdrawal and markers that appear during the last permission check.

[budget]: ../../../../../tests/acceptance/application/work-flow/readback_budget.feature
[authority]: ../../../../../tests/acceptance/application/work-flow/readback_authority.feature

The integration tests in `tests/integration/services/commands/test_work_*.py`
exercise all thirteen wire actions, including recovery in a different
transport. `test_work_processes.py` starts the console script and a real
stdio MCP server with separate launcher connections, including a disposable
embedded tracker. The two transport scenarios in `work_protocol.feature`
verify duplicate prevention and rejected writes.

The ORD-17 scenario in `order_journey.feature` uses real Git commits, a
revoked writer, a counterexample found during review and one completion on
replay. With the wheel installed in the test environment and Node on PATH,
run `python -m tests.support.installed_orders NEW_DIRECTORY` from the source
tree. Use a fresh directory outside the checkout. The driver starts a new
process per request and compares the two traces. Its JavaScript project
uses a linked checkout with a custom hooks directory. Both projects use
fixture host grants and protected results. No client credentials are needed.

`tests/integration/services/commands/test_flow_discovery.py` exercises the
Click entry points, selectors, templates, policy fingerprint and refused writes.
`tests/integration/services/commands/test_flow_inspection.py` checks binding
conflicts, missing providers and withheld material. The executable scenario in
`tests/acceptance/application/work-flow/` covers a blocked reviewer.
`tests/integration/services/commands/test_flow_resume.py` and
`tests/acceptance/application/work-flow/resume_verified_context.feature`
exercise ORD-17 with a test host, including revocation during inspection.
`test_project_records.py` and `project_records.feature` exercise early intake,
missing findings, stale tickets, owner decisions and an interrupted index.
`test_flow_admission.py` checks all eight preflight combinations, stale
observations, wrong issuers and concurrent revocation. The host-specific
`test_workspace_write_confinement.py` checks disposable protected files and
a writable scratch directory on macOS. It needs permission to start a
separate sandbox. A skipped or unavailable probe cannot admit work.
