# CONTEXT: BDL-085 — One task across agent environments

> **Status:** Approved
> **Created:** 2026-12-16
> **Approved:** 2026-12-16
> **Last updated:** 2026-12-22

## Goal

An executor with only a project and a task ID can recover the approved goal,
current revision, evidence, work still owed and exact next action. Run the
same workflow through a terminal and a generic transport. Prove the result
using [ORD-17](hand-off.feature), including the rejected intermediate fix.

## Key Constraints

- Use [one CLI](agent-flow.md#four-entry-points). Client names may appear in
  acceptance fixtures and conversion inputs only. No native registration.
- Require guarded transitions, protected integration and isolated writes
  together. Never grant authority from a file in a submitted checkout.
- Every project maintains [ROADMAP and Issues](agent-flow.md#roadmap-and-issues).
  Retain IDs, decisions, dependencies, outstanding work and evidence across
  hand-offs. Apply the review filter before exposing any author material.
- One migration for the entire project. Until cutover use the current
  installation and document roots. Preserve unrelated work. Keep live
  tracker data and all recovery material outside test fixtures.
- A verified release, merge, item completion and role completion are distinct.
  No deployment, publication or live conversion is implied by implementing the design.

## Code Standards

### Language and Environment

Use Python 3.10+, Click, strict typing and pathlib. Respect the existing
`services → application → domains → infrastructure` boundaries. Only services
invoke the tracker. Use the checkout's virtual environment.

### Methodologies

Start with a failing behaviour test. Keep state transitions independent of
presentation and host implementations. Prefer existing graph, document,
tracker, guard and Gate services. Keep a single source of every policy.

### Testing

Use pytest, coverage, isolated fixtures and executable acceptance scenarios.
Bind tests to graph nodes. Never run fixture writes on this checkout.
Verify every side effect on retry and measure the final candidate separately.

### Code Quality

Run Ruff, strict mypy across configured Python rooms, reindex, sync-check,
strict lint and the Gate. Record what actually ran and any omitted checks.
Run the applicable tests separately from the Gate.

### Restrictions

Use parameterised SQL and safe YAML. Avoid mutable defaults, wildcard imports,
bare exception handlers, debug output and undocumented typing exemptions.
Never run submitted code with writer credentials.

## Architectural Decisions

| Date | Decision | Evidence |
|---|---|---|
| 2026-12-16 | Explicit bindings and a single authority | [Tracker experiments](tracker-evidence.md) |
| 2026-12-16 | One workflow and three simultaneous controls | [RFC](RFC.md#three-mandatory-controls) |
| 2026-12-16 | Mandatory project records with neutral names | [SDD lifecycle](agent-flow.md#when-records-change) |
| 2026-12-16 | Retire client-specific writers in one major release | [Cutover and rollback](claude-migration.md#cutover-and-rollback) |
| 2026-12-17 | Switch Beadloom to the unpublished 10.0.0 build and verify a new task and stable operation before release | [Owner decision and acceptance](TRANSITION-PLAN.md#7-accept-the-live-workflow-on-a-new-task) |
| 2026-12-17 | Ship the matching offline conversion kit in the source distribution only. Keep the wheel limited to the runtime and its metadata. | [Distribution checks](tracker-evidence.md#public-distributions) |
| 2026-12-17 | Require reviewed measurement text for historical version exceptions so the Gate still rejects a stale current claim on the same page. | [Candidate checks](tracker-evidence.md#unpublished-1000-candidate) |
| 2026-12-17 | The project owner owns M01–M33, the five roles and four commands. A separate reviewer checks the transfer. Preserve inactive backlog entries without activation. Require verified binding before dispatch. Reconcile active work separately. | [Transition plan](TRANSITION-PLAN.md#2-establish-the-release-input) |
| 2026-12-17 | Issue one UUID at freeze and verify it on a second native restore. Preserve all holds, the complete queue, owners and statuses. | [Tracker decisions](TRANSITION-PLAN.md#4-prepare-one-conversion) |
| 2026-12-17 | Pin eight Actions jobs and require a ninth check from a separate GitHub App. | [Integration rules](../../../../../ops/github_app_vps/INTEGRATION.md) |

## Related Files

[PRD](PRD.md) · [RFC](RFC.md) · [PLAN](PLAN.md) · [Process cases](agent-flow.feature)
· [Read schema](work-inspect.v1.schema.json) · [Transition schema](work-apply.v1.schema.json)
· [Example checkpoint](handoff.example.json) · [ROADMAP](../../../ROADMAP.md)

The original P0 reproduction is `beadloom-6wn4` (issue 540).
Keep its acceptance criteria intact. The linked backlog spans several epics.
Never recreate or reparent those records just to track this project.

## Current Phase

The initial implementation on `codex/BDL-085` used `2f71bfa4` as its
base. The [synthetic transfer](acceptance-evidence.md), [offline rehearsal](tracker-evidence.md#offline-conversion-and-recovery)
and [initial review](REVIEW.md) cover local work. Reconcile the complete
inventory, including user-owned files, hooks, assignments and recovery
inputs before conversion. Keep the existing installation authoritative.

The owner approved an independent workflow check and exclusive
integration through Beadloom Merge. Until conversion, require an
independent review, a signed workflow decision and a separate merge
order. Leave PR 112 open. After conversion use the approved automatic
policy only for enrolled work with a live journal, independent review
and all nine current results. Preserve every other protection rule.

Live acceptance requires a new task after activation. Begin 24 hours of
observation only after verified completion, integration and a clean read
by ID. Context loss, intervention or bypass requires fresh acceptance.
Publication is a separate decision. BDL-087 remains deferred until the
release and downloaded artifacts have been verified.

### Current route

On 21 December the owner ended external client research. The attempt
stopped before managed execution. The [live path](TRANSITION-PLAN.md#7-accept-the-live-workflow-on-a-new-task)
retains Codex Dev,
separate testing, independent review and documentation. The owner selected a
dedicated Linux VPS separate from the verifier and merge services.
No purchase or server changes were requested. The owner requested a
narrow RFC proposal and separate review for two delivery paths.
Reconcile all delivery inputs with main before committing.
The existing installation remains authoritative.
Keep existing repositories, user credentials and release delivery outside
the trial.

The first local scope review uncovered failure during flow signature
serialization. The owner authorised a local repair in that same function,
a regression and re-review. Keep document roots and shared validation on
their own assignments. See the [two-file proposal](RFC.md#proposed-delivery-addendum-for-two-source-files).

The owner requested a local correction of issue 545 under
`beadloom-jcu6` with regressions and independent review. Require one
completion after a confirmed squash and recovery by task ID from a new
authenticated session. Continue preparing 10.0.0 without deployment.
The 21 December recheck reproduced the failure on the same local
base. The repository and trusted operator services remain separate.

The [post-squash correction](../../../../../ops/github_app_vps/INTEGRATION.md#confirm-the-squash)
passed separate local review. Use the original binding, the merge
service's authenticated decision and a current result attestation
after expiry. Verify the final request, marker and receipt together.
Keep the [archive comparison](../../../../../CONTRIBUTING.md#release-process)
separate from release authorisation. No live trial started.

On 21 December 2026 the owner requested an optimisation of reads and
recovery. Retain the approved post-squash guarantees. Validate the same
synthetic inputs with local Git and independent service substitutions
before and after. Keep latency estimates separate from production
measurements. The parallel release work must not grant upload rights.

The WorkHost comparison
passed independent local re-review on 22 December. Limit each observation
to its own request and trusted channel.
A distinct record provider preserves its own pair of observations.
The separate-channel follow-up
passed independent review on both configurations. Confirming
an earlier effect must use current replacement rights. Retain the
single writer and separately verify provider behaviour before admission.
The [archive checks](../../../../../CONTRIBUTING.md#release-process)
verified the inputs on disposable local revisions. The delivery revision,
live principals, switch and observation interval remain outstanding.

On 22 December the owner requested resolution of the two delivery
findings and a trusted configuration for a separate Linux WorkHost.
Apply only the two exact draft 4 changes. Retain all 22 original
tables, independent review, version and signature consumers.
Prepare the WorkHost inputs offline, outside the primary services.
Use separate copies for development and combine the results only
after checking the boundaries. No purchase, deployment or switch.

The two original node findings are accounted for by the
[separate delivery check](TRANSITION-PLAN.md#exact-scope-for-the-private-1000-delivery).
The earlier Axes and both source files stayed unchanged. Retain the
additional check when selecting the immutable delivery head. The
[operator profile](../../../../../ops/workhost_vps/README.md)
was exercised with local fixtures only. The new configuration digest
still requires an independent transition decision. No live authorities,
service identity or switch epoch were selected.

On 22 December the owner requested an exact source selection and a
correction of reviewer attribution. The local selection records each
initial path and treats the tracker exports separately. A released
review identifies tracker assignments only. Before landing, verify
the actual revision and authenticated approval independently.
