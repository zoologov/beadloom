# BDL-085 — One development workflow for all clients

> **Status:** Approved
> **Created:** 2026-12-16
> **Scope:** Extension to the [RFC](RFC.md). The [approved PRD](PRD.md)
> covers hand-off. This extension also covers how work starts, runs and is checked.
> The examples describe the target contract. See [PLAN](PLAN.md) for delivery.

## One entry point

**Owner decision, 2026-12-16.** Every managed project must enforce all three
[controls](#what-can-be-guaranteed) together from the first controlled write.
The owner also chose a single project-wide migration. Recovery uses a verified
backup. There is no reduced mode or second workflow. The owner approved implementation on 2026-12-16.

**Owner decision, 2026-12-16.** Maintaining [ROADMAP and Issues](#roadmap-and-issues)
is a mandatory part of Spec-Driven Development (SDD) in every project. The
workflow ships the rules, templates and checks. Each project owns its decisions,
priorities, observations and evidence.

Ship **one command family, `beadloom flow`**, for humans, shell-capable agents and
automation. No client detection, slash registration, editor-specific role files or
native hook binding is required. A project can add a shortcut on its own. Changing
editors must require no Beadloom migration. The existing MCP-only requirement is
met by an optional, generic transport to the very same operations. A client with
neither execution access nor a connected transport can read guidance only.

The guarantee is about admitted work. The same project, principal, task, policy,
candidate and verified evidence must produce the same permitted transitions,
refusal reasons and durable effects. A client can ignore a prompt. It must not be
able to convert an unauthorised change into an accepted result.

## First contact

Use one short instruction in a root `AGENTS.md`, the onboarding guide, or the
operator's initial task. The operator can supply the same text to any new tool.

> Run `beadloom flow` before editing. For an existing assignment run
> `beadloom flow --task <id>`. Follow the returned next step. If the command is
> unavailable or blocks progress, report the reason before changing project files.

This is the proposed instruction for an enabled installation. Do not put an
unimplemented command into the live startup path. A file cannot force an arbitrary
agent to read it, let alone prove comprehension. A managed launcher may inject the
same text. Any client can inspect the public workflow. Managed work additionally
requires a verified execution boundary independent of the client.

A bare invocation is safe. It returns the project identity, trust and enrolment
state, effective policy digest, command list, a verdict and remedy per control,
and how to select work. It never picks or claims an assignment. A missing
selector on an entry returns its required inputs and `needs_input`. In a terminal it may prompt.
In `--json` mode it returns immediately, without a prompt or a write.

A scoped invocation returns the obligations, current phase, role, allowed actions,
linked roadmap outcome, relevant issues, missing evidence and exact next command. Only an eligible caller with all three
controls verified can receive a receipt usable for a new write. The first call can go
straight to a scoped entry because each entry performs the same bootstrap. The
authority must be able to verify that it **issued the applicable context** before
any new mutation. This proves neither that the caller read it nor that an editor
intercepted an earlier write. Validate compliance separately on every transition.

For example, the first screen of an enrolled project might read as follows.
The deployment must report only capabilities actually verified in this environment.

```text
Project     shop
Protection  transitions PASS · protected integration PASS · isolation PASS
Scope       capabilities verified for this caller · no assignment claimed
New task    beadloom flow task-init
Continue    beadloom flow --task <id>
Rule        claim before editing · independent review before completion
```

In interactive mode Beadloom supplies the verified context and version fields
itself. In JSON mode the returned request template includes them. An agent should
never need to reconstruct versions, write a receipt or guess the next verb.

## What breaks today

On 2026-12-16 at `2f71bfa4`, we initialised fresh Python fixtures and ran
`setup-agentic-flow` for each selection. These counts cover files under the two
client directories. They do not measure installed client behaviour.

| Selection | Claude files | Cursor files | Result |
|---|---:|---:|---|
| Claude only | 12 | 0 | Setup and config-check exited 0 |
| Cursor only | 7 | 10 | Both exited 0. The extras were a core, four commands, a guard script and settings |
| Both | 12 | 10 | Both exited 0 |
| Codex only | 0 | 0 | Setup rejected the tool with exit 2 |
| Neutral only | 0 | 0 | Setup rejected the tool with exit 2 |

The Cursor-only files contained 31 references to `.claude/` and 17 occurrences of
`subagent_type`. The four commands were rules. A rule on disk does not show that
a command can be selected, dispatched or completed. The current coordinator
requires concurrent native agents. The checkpoint instructions give several
participants permission to change ACTIVE. The existing MCP `task_init` creates
a DAG immediately. It cannot stand in for the interactive approval sequence.

## One source for rules

Build a versioned workflow definition in the package and resolve it against
`.beadloom/flow.yml` and the project layer. Separate normative data from guidance.
A safety or ordering requirement must have an evaluator and a failure case.
A style preference can stay in Markdown. Never infer a control from a translated
sentence, a slash-command heading or a vendor tool name.

| Input | Responsibility |
|---|---|
| Packaged core | Command IDs, typed routes, approvals, role duties, transition rules, verification requirements, outcome codes and neutral instructions |
| Project-wide SDD records | Required ROADMAP, individual Issues and their generated index. Resolve by logical ID under the project development root |
| Architecture, stack and quality layers | Applicable rules, commands the project actually declares, test and document conventions |
| `.beadloom/flow.yml` | Select layers, guard policies, project checks, limits and explicit suppressions. Remove client selection and the `tools` list during conversion |
| `.beadloom/flow/project.md` | Shared project guidance. Include branch policy, shared files, the landing lock, document language and README ordering here |
| `.beadloom/flow/roles/` and `.beadloom/flow/commands/` | Shared project additions to a role or command, preserving the existing overlay mechanism |
| Project verification configuration | Map required checks to reproducible commands or trusted attestations. A missing provider for a mandatory check is a named blocker |

Use existing deterministic layer order. Reject contradictory mandatory rules.
No project override, suppression or exception can disable any of the three controls.
Preserve existing reason and expiry requirements for suppressions. Explicitly
record expired exceptions and refuse to use them. A client cannot weaken host
permissions or grant tools by declaring them in a role.

Resolve one effective policy. Hash its canonical command definitions, routes,
role duties, enforceable rules, project instructions, verification policy and
layer versions. Exclude client names, presentation and session state. The same
digest must be visible to the agent, guards and CI. A changed obligation forces
a fresh inspection and re-evaluation of dependent approvals. Show the changed
rule IDs and sources.

The portable workflow runs without `.claude/`, `.cursor/`, `.codex/`, skills or
editor settings. A new neutral project must create none of those or a client MCP
configuration. The root entry is optional guidance. Preserve any user-owned files.

### From CLAUDE.md to the common layer

The [source inventory and transfer map](claude-migration.md) describes the
single conversion. Until the switch the current release owns the project. The
new release has exactly one workflow for fresh and migrated projects.

1. An offline converter inventories the old sources, resolves shared rules once
   and reports every conflict, missing duty and unowned file. Restrict its
   knowledge of old client formats to the migration tool. Do not register it as
   a client adapter, command alias or fallback reader.
2. Stage one neutral project policy, the command and role definitions, document
   root, assignments and references. Preserve the shared D13 rules and human
   additions. Keep the root AGENTS.md short and preserve its user and Beads
   sections. The workflow must work even when that file is absent.
3. Freeze old writers, capture a consistent backup and prove it can be restored.
   Switch the entire project together. Retire only verified managed bindings in
   the same operation. Resolve ambiguous ownership before switching. Keep
   unrelated user files intact. No native registration or second root remains
   necessary for execution or recovery.
4. Verify the result against a fresh installation. Setup, refresh, checks,
   repair and the installed package must never restore a retired adapter.
   Resume by task ID using the same operations in either installation.
5. On interruption keep writes closed. Finish the recorded conversion or
   restore the verified backup with the original release. The new runtime
   never executes the previous process.

## Four entry points

These are executable protocols of the same CLI. With no arguments each command
shows the next required input. Supplying a key or task resolves the relevant
state. Only the current actor's permitted actions are offered.

```bash
beadloom flow
beadloom flow task-init
beadloom flow coordinator
beadloom flow checkpoint
beadloom flow templates
```

| Operation | Proposed portable CLI | Equivalent optional MCP read input |
|---|---|---|
| `task-init` | `beadloom flow task-init --key ORD-17 --target src/shop/order/orders.py --json` | `{"entry":"task-init","key":"ORD-17","target":"src/shop/order/orders.py"}` |
| `coordinator` | `beadloom flow coordinator --key ORD-17 --json` | `{"entry":"coordinator","key":"ORD-17"}` |
| `checkpoint` | `beadloom flow checkpoint --task shop-93c --json` | `{"entry":"checkpoint","task":"shop-93c"}` |
| `templates` | `beadloom flow templates --document BRIEF --json` | `{"entry":"templates","document":"BRIEF"}` |

Interactive mode guides the operator through the current protocol. Noninteractive
mode returns the same next action with a request template. The forms in the table
perform no mutation. To submit one transition, invoke the owning command with
`--request - --json` and supply the completed JSON on stdin. The authority
rejects a verb/action mismatch, conflicting selectors or a missing precondition.
Read the resulting state before the next step. Never print a completed action
when only instructions were delivered.

| Command | Accepted mutation actions |
|---|---|
| `task-init` | `submit_plan`, `decide_plan`, `create` |
| `coordinator` | `claim`, `record_check`, `review`, `return_for_changes`, `finish_role`, `complete` |
| `checkpoint` | `checkpoint`, `offer`, `accept`, `withdraw` |
| `templates` | None. Read and preview only |

Use the [read schema](work-inspect.v1.schema.json) and
[transition schema](work-apply.v1.schema.json) for both transports. MCP-only
clients may use `work_inspect` and `work_apply`. The latter derives the owning
command from the action registry and runs the same guards. No separate set of
MCP workflows or per-client installation recipes is proposed.

For ORD-17, a recipient can start with `beadloom flow --task shop-93c --json`,
inspect the candidate and run `beadloom flow checkpoint --request - --json`
with the [acceptance request](RFC.md#api-changes). Exactly one verified receipt
transfers the claim. A coordinator reading the same item from another client
must see that transfer before it can dispatch any work.

### task-init

Read the applicable roadmap outcome and search open and historical Issues before
creating work. Run Explore before choosing the type. Derive axes with `beadloom impact`, expose
uncertainty and obtain the owner's rulings with reasons. The first call needs a
target. An existing item can be resumed by key. If the key already has an approved
binding, return it. Never allocate a second DAG to resume an interrupted session.

| Phase | Durable decision | What it permits |
|---|---|---|
| Scope | Owner approves the derived scope and chosen route | A BRIEF for a small change, otherwise PRD. No tracker allocation |
| Full route | PRD, then RFC, then CONTEXT and PLAN together, each explicitly approved | Only the final approved plan permits creation |
| Simplified route | Owner approves BRIEF including its planned assignments | Create only the approved assignments |
| Activation | Verify approval chain, live prerequisites, identity mapping and edges | Project assigned IDs into the documents and write ACTIVE once |

The simplified route currently creates records before BRIEF approval. This RFC
proposes changing that order for every project in the new release.
A small route can have one assignment. ORD-17 explicitly has
four. A full route preserves the parent, each planned Dev unit, Test after the
relevant Dev units, Review and Tech Writer. Explore creates no assignment.

Before any task ID exists, store planning state by project and key. The authorised
planning principal submits a content-addressed draft with `submit_plan`. The owner
records `decide_plan` using a decision reference validated by the authority.
An agent can relay a verifiable approval, but cannot approve on the owner's behalf
by writing “Approved” or supplying its own identity. Each decision binds the stage,
project, key, content, parent decisions and policy digest. CONTEXT and PLAN share one
digest. The digest covers the proposed graph with logical assignment keys. Exclude only
mechanically generated status markers and allocated-ID cells. A changed input
invalidates dependent approvals. A rejection stays visible and creates no tasks.

A success response to `create` requires a matching final approval, the exact approved
intent and a verified tracker read-back. Calling it directly, through an old MCP
tool, or via a client hook cannot skip the preceding phases. The planning documents
are deliberate existing work. A failed activation must not alter those approved bytes.

### coordinator

Reconcile roadmap intent and related Issues with current work before dispatch.
Read the approved graph, current claims, dependencies, scope and `beadloom waves`.
Check readiness again at the actual claim. The coordinator is the control loop,
not a sixth implementation role. It can start in one client and resume in another.
Persist the active wave, its verification owner, blocked tasks, findings, consumed
attempts and next permitted transition. A replay may never launch an assignment
that is already claimed.

- Verify isolation for each assignment before dispatch. Give the worker access
  only to its own role view and workspace. Enforce the approved scope and
  concurrency limit. The caller may use parallel workers. Serialise safe work
  when parallelism is unavailable. A missing
  independent reviewer leaves Review waiting. Changing a model is insufficient.
- Preserve the existing clean-room and combined-tree distinction. The trusted
  writer handles staging, commits and exports for the coordinator. Serialise
  landings by the Beads holder ID, verify the `Bead:` trailer and release the
  holder before exporting the tracker and pushing. A commit lock cannot protect
  overlapping edits. The wave planner must resolve those first.
- Route rejected work through the RFC's rework transition. For documentation-only
  drift, allow at most three repair attempts after the initial check, persisting the
  count across client changes. A different failure goes back to its responsible
  role. Exhaustion stops the loop and preserves the evidence.
- Local Gate success makes work eligible for the next authorised delivery step.
  Neither pushing, opening a PR nor merging follows from invoking the command alone.
  Verify protected checks on the final head before declaring the work complete.

### checkpoint

Load the current task, claim, item version, candidate and previous checkpoint.
Require a checkpoint before a role finishes or the executor switches tasks.
Use the existing five-step or thirty-minute cadence, whichever comes first.
Count observable work steps and elapsed time from the last acknowledged checkpoint,
not chat messages or hidden model activity. Record the measurement boundary.
After a due checkpoint, allow recovery and checkpointing under all three controls
but refuse further managed advancement until it succeeds. When the client cannot observe a step or wake on a
timer, evaluate at the next managed boundary and report the gap. A hard requirement
for earlier interception blocks dispatch on an incapable client.

The authority confirms the tracker comment, managed note, ACTIVE row and
[project record review](#roadmap-and-issues) using one request ID. A partially written checkpoint cannot be offered. Never discard an
unrelated local edit. Never count an automatic summary as durable evidence.

### templates

Resolve the effective language, route, architecture, stack and project extensions.
List available templates or return one rendered preview and its source versions.
The read creates no work item, files, claim or approval. Generating actual planning
documents is part of the approval sequence. Template text and runtime validation
derive their required sections from the same definition.

## ROADMAP and Issues

These two project records belong to the common SDD contract. Both the full
and BRIEF routes use them, including solo work, documentation changes and
projects without a user interface. The package supplies the following defaults
relative to the project root. A project may choose another development root,
language and labels. It cannot disable either responsibility.

| Artifact | Authoritative content | Maintenance |
|---|---|---|
| `development/ROADMAP.md` | Owner-approved outcomes, priorities, rationale, milestones and their links to specs and work keys | Preserve human strategy text. The writer reconciles the managed status section with decisions, the live tracker and delivery evidence. |
| `development/Issues/<number>.md` | One durable record per problem or improvement with a stable project-local number | The writer allocates once, appends observations and disposition history, preserves closed records and never reuses a number. |
| `development/Issues.md` | Generated index of the records, including links, status and severity | Regenerate deterministically from the directory. Provide an open view and retain access to historical records. Never edit a second copy of the issue body. |

A roadmap outcome can cover many work items. Each approved item, including a
small repair, links to an outcome or an approved maintenance category. The
owner decides priorities and changes of direction. An agent can propose them.
The tracker owns assignments and dependencies. A captured issue can exist
before a task, and a planned improvement need not start with a defect.

**Example.** In an order service, the outcome “Accurate order totals” links to
ORD-17 and its approved counting rule. A reviewer finds that a refunded order
counts as zero at revision B. The coordinator links the finding to a single
issue, records the expected one and the observed zero, and requests rework.
The next client sees the same number. Verification at C records the corrected
result. A passing test alone supplies no evidence of a merge or release.

### When records change

| Boundary | Required decision or evidence |
|---|---|
| Initialise or convert | Bind exactly one roadmap, one Issues directory and one index. Create initial templates for a fresh project through trusted setup. An empty collection is valid. Confirm its existence and empty index without inventing a first issue. |
| `task-init` | Inspect intent and related issues. Include the outcome ID and related issue numbers in the scope proposal and approved plan. If direction changes, obtain the owner's decision before changing priorities. Bind assignments only after plan approval. |
| `coordinator` | Before each wave compare outcome, actual dependencies, blockers and issue dispositions. On approved scope changes, blocking, reopening or verified progress, reconcile the affected rows and retain decision history. |
| `checkpoint` and hand-off | Every role reports new observations or explicitly reports none. Reconcile linked records, known findings and roadmap status. Persist changes or a verified no-change result with the inputs examined. Hand off IDs, revisions and outstanding decisions. |
| Review and role finish | Require a disposition for each actionable finding. Verify the fix, link an existing issue, or record an authorised deferral or exclusion with reason and owner. A blocking acceptance failure still prevents completion. |
| Gate and completion | Compare the actual candidate, approvals, assignments, evidence, roadmap and issue index. Block stale or missing records, unresolved blockers, unsupported closure and unrecorded findings. Unrelated open issues do not block a task. |
| Integration and release | Record each milestone only after independent evidence exists. Reconcile subsequent delivery events separately and verify any new document revision before landing it. |

**Issue content.** Capture date, context, affected surface, actual and expected
behaviour, impact, severity, environment, revision and evidence or reproduction.
Allow product defects, UX, documentation, specification gaps, tooling, process
problems, improvements and external dependencies. Record a workaround when
known. The surface can be an API, screen, library call, document or manual
procedure. No particular CLI, vendor, project prefix or task ID is required
at intake. Exclude secrets and private reasoning.

Use a recorded observation to open or update the issue. Keep links to the
relevant requirement, work key and tracker IDs as they become available. Before
acting on an old report, verify it again. A fix needs new evidence tied to a
revision. A duplicate names its surviving record. A deferral needs a reason,
owner and revisit condition. Reopen on regression without losing the prior
verdict. Recording a problem never creates an unapproved implementation task.

### Verification and updates

The coordinator owns reconciliation. Only the trusted writer may update shared
files. Role executors submit observations. Tech Writer checks clarity and links,
and an independent reviewer verifies relevant outcomes. Apply normal withholding
to the roadmap, issue records, index and evidence in the review view. Record
inspection and reconciliation even when no document needs a change. Never create
a fictional problem or rewrite files just to show activity.

The authority serialises edits by project and checks the expected hashes before
writing. Deduplicate observations by request and position. Concurrent reports of
the same symptom require explicit matching before combining them. A partial write
blocks transfer and completion until read-back confirms every required effect.
A manual edit or changed approved priority requires a new inspection.

Keep executor scope and the writer's authorised document paths distinct. Include
every actual document change in candidate verification. Place receipts outside
the candidate. Before integration require a truthful pre-integration state.
After an evidenced merge or release, reconcile the corresponding milestone
through a separately authorised update. Do not require a future event for its
own Gate or silently reuse checks after a document changes.

`beadloom flow templates --document ROADMAP` previews an outcome and its links.
`--document ISSUE` previews one record and `--document ISSUES` previews the
index. All three are read-only and use the same definitions as the writer.

## Role contracts

Every assignment, whether delegated or sequential, receives a role ID, scoped
inputs, forbidden actions, output shape, required evidence and stop conditions.
The process honours host restrictions. It cannot grant permissions. A missing capability is an observable result.

| Role | Allowed work | Evidence required to advance |
|---|---|---|
| Explore | Read project state and derive impact before task typing | Targets, axes and unresolved sites for human scope decisions |
| Dev | Change approved files under a live claim | Reproducible failing case, candidate, exact diff and implementation checks |
| Test | Verify the candidate and improve in-scope tests | Commands, room, counts, failures, coverage where required, omissions and reasons |
| Review | Inspect independently, with author conclusions withheld until verdict | Principal, candidate, findings, disposition and a fresh review after changes |
| Tech Writer | Refresh authorised documents after review | Changed refs, document evidence and renewed checks on any changed candidate |

Preserve the current cross-role duties for tracker answers, cohesion, clean rooms
and the landing lock. In the manifest each enforceable duty has a stable ID, linked
roles, evaluator, required evidence and a negative test. A rendered marker proves
delivery of a duty. Only an observed result proves performance. The human-facing
writing standard remains guidance unless a named checker evaluates it.

The local Tech Writer role remains active. The retired remote `ai-techwriter` job is
independent and must stay disabled here.

## Hooks and process enforcement

**Guards** decide whether a transition is legal. **Hooks** run at named points
owned by the Beadloom process. The mandatory hooks run even if a client emits
no events. A Git hook can repeat a check for earlier feedback.
An IDE callback is outside the v1 contract.

| Boundary | Obligations and observable effect |
|---|---|
| Before a new transition | Verify all three controls, current context receipt, policy, approvals, prerequisites, owner, claim generation, scope, candidate and checkpoint cadence |
| Before recording a change | Resolve the real base and files, including untracked paths, renames, deletions and local overlap. Check the actual patch against the approved scope |
| After a transition | Read back all destinations. Record the effect, proof and next state once. A missing mandatory effect leaves a recoverable partial operation |
| Before finishing a role | Resolve current evidence for that role. Do not unlock Test, Review or Tech Writer from a prompt or a direct tracker edit |
| Before accepting a candidate | Reconcile ROADMAP and Issues on the candidate. Verify the chain from the approved plan through assignment, changes, review and checks against that exact candidate |
| At protected integration | Repeat the decision from trusted inputs on the actual head. Reject a missing workflow, invalid policy change, stale review or disconnected evidence provider |

Each mandatory guard runs inline in the application service for every path,
including CLI, MCP, retries and recovery. No `skip-hooks` option or agent
self-attestation can suppress a mandatory condition. An unknown required guard,
exception, timeout or unverifiable result stops advancement. Optional warnings
and disabled checks remain visible. Existing `working-branch` and `bead-claimed`
guard settings can advise the operator without weakening ownership checks.

For every attempt record the rule ID and version, stage, scope, verified actor,
work version, candidate, decision, evidence reference and omission reason.
Never persist private reasoning or raw client secrets. Store the intent and
outgoing event atomically with the corresponding journal state. Use stable
effect IDs and read-back on retry. Post-commit notifications may be delivered
more than once. Consumers must deduplicate them. A required side effect is
verified before advancing, never inferred from delivery of a notification.
Do not promise exactly-once execution of arbitrary project scripts.

### What can be guaranteed

All three controls are mandatory for **every** managed write, including the first
planning submission, claim, checkpoint, transfer, role completion and integration.
They protect different things. No sum of passing checks compensates for a missing
control.

| Control | Required before work | Proof for the requested action |
|---|---|---|
| 1. Guarded transitions | A trusted authority owns policy, identity, state, inline guards, required hooks and the journal | Verify context, stage, scope and prerequisites. Record and read back each required effect before advancing |
| 2. Protected integration | A protected target enforces an independent verifier with trusted evidence and no alternate write path for the executor | Recheck protection. Require actual review and check results when due, including an explicit pass on the final candidate before integration |
| 3. Isolated writes | The host confines the executor and its children to an assignment-specific workspace. A distinct writer alone can update authoritative state | Verify the active boundary or sealed workspace history, generation and revocation. Validate the exact submitted contents before applying them |

At entry verify that all three controls **can be enforced**. Evaluate only the
proof due at the current stage. Starting Dev needs a working protected verifier,
not a future review. At each effect revalidate those controls and the action's
own prerequisites. A result of three passes makes a request eligible for its
stage checks. It never grants blanket approval, merge permission or automatic closure.

If one control is missing, stale, disabled, skipped or unverifiable, expose its
reason and remediation, return no writable actions and refuse new effects. For
example, an otherwise healthy host with no isolation returns
`unavailable / isolation_unverified` before assigning work. Inspection, template
previews and diagnostics remain available within the caller's read permissions.
Until admission, allow only authorised reads and migration diagnostics.
Losing protection cannot revive an earlier process.

#### Where an agent can write

1. A trusted host provisions an empty private workspace from a verified base or
   checkpoint for the project, principal, task (or planning key), role and
   generation. Read-only roles have no writable source tree. Separate the
   executor from other workers, shared Git storage and refs, authoritative
   project files, live Beads, policy, approvals, journal, signing material,
   CI secrets and publishing credentials. Do not mount privileged control sockets.
   This also applies to subprocesses, delegated agents and candidate test code.
2. Require host evidence of the actual filesystem and credential boundary. Probe
   it from the executor using disposable protected fixtures. A branch, clean room
   or linked worktree alone is insufficient. Git worktrees can
   [share repository configuration](https://git-scm.com/docs/git-worktree#_configuration_file).
   Reuse one machine only with enforced separation of privileges. A client with
   unrestricted access to the original project cannot be a managed executor.
3. Accept proposed bytes only through a narrow submission interface. The writer
   verifies the base, digest, manifest, modes, additions, deletions, renames,
   actual destinations and approved scope. Reject path escapes, unsafe links,
   unexpected files and collisions. Validate immutable staged content in a
   disposable environment. Never run candidate code with writer credentials.
4. Only the writer can publish an authorised candidate branch for protected
   checks. Keep the target unchanged until an independently verified, authorised
   integration of the exact result. Compare base and candidate atomically at
   integration. If either moved, regenerate the candidate and repeat affected
   checks. Record closure separately. Never let a submission choose the
   authority's paths, policy or verification key.
5. Freeze and revoke the sender's workspace at hand-off. Provision a fresh
   boundary for the recipient and invalidate old write receipts. A closed
   workspace leaves a verified record bound to its output, so later CI can
   verify provenance without reopening it. Missing history blocks acceptance.
6. If protection fails mid-operation, stop dispatch, revoke access, preserve the
   last verified state and quarantine any pending effects. The authority may
   contain the failure and record diagnostics. Only after restoring all three
   controls may it reconcile actual effects, revalidate the candidate and issue
   fresh context. Never continue under a stale generation.

The boundary protects authoritative state. The executor can draft freely inside
its permitted scratch area. A diff cannot establish the order of historical edits.
List pre-existing changes at intake, keep unrelated work separate and retain
provenance on explicit import. Reproduce work when required evidence is missing.
Never assert that an earlier guard ran, a test failed before an edit or a user
approved a change merely because the final bytes are acceptable.

### Git and projects without Git

On 2026-12-16 at `2f71bfa4` we ran three throwaway fixtures with Git 2.49.0.
With default paths both installed hooks were found. With a custom
`core.hooksPath`, `install-hooks --mode block` returned 0 but neither hook was
at the active path and `git hook run pre-commit` could not find it. Outside a
Git repository installation returned 1. In both Git fixtures an explicit
`working-branch` check on main returned block (exit 2). A separate direct file
write succeeded without adding a guard record. This reproduces the boundary
behind `beadloom-ba9w.23` and demonstrates a separate coverage gap.

When Git hooks are requested, resolve the effective paths in the actual worktree,
inspect existing hook ownership and permissions and run a safe probe. Report
`verified`, `missing`, `conflict`, `unavailable` or `not_applicable`. Never replace
a foreign hook or redirect the project's hooks path to claim success. Verify
pre-commit against staged bytes and pre-push against outgoing commits. The
[Git hook lifecycle](https://git-scm.com/docs/githooks) and
[Git configuration](https://git-scm.com/docs/git-config) make local interception
unsuitable as the final trust boundary.

The guard engine depends on capabilities, not a standard directory layout,
language, test runner or forge. Resolve project checks through configuration.
A missing mandatory suite is an error. For a project without Git, retain the
portable guidance and checks that can be answered. Version 1 requires Git for
its candidate and protected-merge guarantees. A project without Git is therefore
read-only in v1 of the managed workflow. A future alternative revision provider
must prove immutable identity and change verification first.

### Beadloom Gate

Extend the existing `beadloom ci` with a proposed `workflow` step for enrolled
projects. Keep one transition evaluator shared by CLI, MCP, Git hooks and CI.
The step verifies the portable facts for this candidate. It never trusts a
client's statement that it ran a command.

1. Before the first write verify all three controls. Before implementation,
   resolve the approved scope and plan and validate the
   actor and live assignment. Before role completion, evaluate only the obligations
   required at that point. Do not require downstream review to release Test.
2. Before pushing, validate the actual diff, declared ownership, role and checkpoint
   evidence, the latest independent review when required, document decisions,
   combined-tree results, ROADMAP and Issues reconciliation and the effective
   policy. Run the existing Gate steps.
   A failed mandatory check blocks advancement even if prose says otherwise.
3. In CI, identify the actual PR candidate and load its evidence through a trusted
   read-only provider. The local coordinator publishes a detached, verifiable
   record bound to project, work key, base, candidate, policy digest, evaluated
   obligations, evidence references, verified workspace history, authority
   epoch and sequence. Provision blocking CI, its evidence provider and a
   trusted verification key or equivalent identity outside the PR before
   enrolment. A tracked JSON file supplied by a PR cannot attest its own truth. Reject an unknown issuer,
   stale or revoked record, altered policy or mismatched head. Do not require
   the live Beads database or the local SQLite journal on a hosted runner.
4. The Gate may check its own inputs and prerequisites. It must never require
   its own final result, a later merge, or unrelated remote jobs still waiting
   for this Gate. Final work-item completion separately requires the protected
   checks on the latest head. Keep role completion, PR readiness, merge and
   release as separate facts.

A project can add requirements above this baseline. The workflow report lists stable
rule IDs, scope, coverage, evidence references, outcome, reason and remediation.
Use `PASS` only for evaluated requirements, `FAIL` for a proven violation, `ERROR`
for mandatory evidence that cannot be evaluated, `WARN` for advisory findings
and a reasoned `SKIP` for disabled or inapplicable checks. A required skip cannot
satisfy completion. A project awaiting conversion reports `migration_required`.
A missing or invalid authority blocks managed work. Neither condition can yield
a passing workflow decision. Standalone graph queries remain available.
A project cannot opt itself out by deleting the policy in a PR. Use the trusted base policy and require authorisation for policy changes.

The Gate does not automatically run the full suite, type checker or linter.
Collect independent results using project-defined commands. A role must never
claim a test ran solely because an environment hook fired. The eight checks of
this repository are a local policy, not a package-wide prerequisite.

## Delivery and acceptance tests

Test the CLI and its versioned outputs. Do not maintain a
registry of client versions, native shortcut files, tool payloads or model names.
Use Claude Code, Codex and Cursor as acceptance environments. A fourth, previously
unknown shell client must be able to execute the same flow with no setup specific
to that client. An MCP bridge can expose the same operations where a shell is absent.

For every managed project, ensure the integration policy cannot be weakened by the
candidate under test. Pin the verifier independently of that candidate. Check the
expected issuer and an explicit success result for the actual candidate, including
the merge-queue revision if applicable. Exercise a negative case with no receipt
and a case with a skipped job. A required status name alone is insufficient on
[GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches),
where skipped or neutral results can satisfy a required status. When a host cannot
enforce the required boundary, report it as unavailable instead of certifying it.

### Release criteria

1. Start with no client-specific files and with an agent that ignores all
   repository instructions. Enter directly by task ID. Prove the required context
   was issued and every protected transition still evaluates the policy.
2. Run the four commands from each named client and a plain shell. Exercise the
   optional MCP-only route independently. Compare equivalent decisions and
   durable effects. Test human-readable output and non-interactive JSON.
3. Interrupt planning, checkpointing, coordination and review. Resume with only
   project access and a key or assignment ID. No duplicate graph, claim or effect.
4. Submit a raw out-of-scope edit without a Git hook, a stale candidate, a
   forged approval, a skipped check and a changed policy. Each must fail at
   the appropriate boundary. Reject a local-only deployment without protection.
5. Exercise the [process cases](agent-flow.feature) and [hand-off](hand-off.feature)
   with a custom hooks path, no installed Git hooks, a worktree, a non-Python
   project and a missing verification provider. These are acceptance requirements.
   Native client execution and the proposed authority checks remain unverified.
6. Exercise all eight combinations of the three controls. Prove a denied direct
   write from an executor, an expired workspace after transfer and recovery after
   losing each control. Verify that only the authorised final candidate can land.
7. Meet the [migration criteria](claude-migration.md#cutover-and-rollback) on a
   disposable copy. Confirm one workflow, no stale registrations, a single
   planning root and recovery from backup with the previous release. No release
   may infer parity from file counts alone.
8. Exercise both SDD records on full and small routes. Test an empty log,
   divergent priorities, unverified fixes, duplicate reports and a project with
   no client files, command-line product or repository-specific vocabulary.
