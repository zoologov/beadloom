# Transition from 9.0.0 to the next major version

**Target 10.0.0 · preparation only · 22 December 2026**

**Owner decision, 17 December.** Switch Beadloom to the unpublished
candidate first. Complete a new task on the live project and confirm
stable operation before releasing 10.0.0. A successful rehearsal on a
copy remains a prerequisite for the switch.

Obtain the release audit and evidence register from the operator.
Keep those records outside the submitted source and client workspaces.
Keep the previous installation as the only live writer until the
maintenance window. The development binary can be exercised on isolated
copies. A successful package build, permission to merge, permission to
publish and permission to change the live installation are distinct.

## Sequence and ownership

| Order | Accountable role | Deliverable | Stop condition |
|---|---|---|---|
| 1 | API maintainer | Issue 439 implemented and consumers verified | Any scope variant still requires parsing a string |
| 2 | Release maintainer | Reviewed file list, new version and candidate PR | Omitted files, duplicate artifact name, unexplained documentation drift or conflicting upgrade instruction |
| 3 | Repository administrator and independent verifier | Protected candidate and restricted publishing path | Unknown issuer, bypass, untrusted verifier or automatic production upload in the rehearsal path |
| 4 | Migration operator and project owners | Approved mapping, backup, restored copy and cutover rehearsal | Any unidentified live task, unresolved rule, retired writer or failed restore |
| 5 | Test lead, independent reviewer and release maintainer | Approved merge and verified private 10.0.0 build | Missing approval, red or skipped mandatory check, changed bytes or unverified host |
| 6 | Owner and migration operator | Beadloom running the candidate with one active writer | Any disagreement on the input, permissions, installation or recovery proof |
| 7 | Task owner, independent reviewer and operator | New task completed on Beadloom and stable operation confirmed | Missing evidence, failed hand-off, manual repair, bypass or unresolved incident |
| 8 | Owner and release maintainer | Accepted artifacts published and downloads verified | Missing live acceptance or publication approval, wrong revision or digest, failed installation |

The managed switch remains pending. Earlier local checks do not approve
a new revision, a live target or an installation.
Staging and rehearsal require
agreement on the same input. A change to an approved input invalidates
the dependent evidence. Do not copy a Git hash or a passed result between
candidate revisions.

### Decisions for the owner

- On 17 December 2026 the owner chose the [public file set](tracker-evidence.md#public-distributions)
  with the matching migration kit in the sdist only. Keep publication
  disabled during trials.
- On 17 December the owner approved GitHub Actions 15368 for all eight
  existing checks and a separate App for `beadloom/workflow`. Identify
  the real installation, operator, independent verifier and reviewers.
  Approve the production release policy separately.
- On 17 December the project owner took responsibility for M01–M33, five
  roles and four commands. A separate reviewer checks the transfer without
  making edits. Keep inactive work in its existing state. Verify an explicit
  binding before starting work. The owner approved holding both epics,
  preserving the released task and retaining the free slot's queue.
  First issuance of a UUID is approved once on the frozen copy. Pin the
  resulting UUID and verify adoption from its own native backup.
- On 18 December the owner required a new task after activation and
  24 uninterrupted hours of stable operation after completion,
  integration and a clean read by ID. Keep the case with the operator.
- On 21 December the owner ended external client research. The attempt
  stopped before managed execution. Use the approved Codex Dev route.
  Independent WorkHost qualification and protected integration remain mandatory.
- Agree the maintenance window, rollback authority and permitted downtime
  using the observed restore time and a separate service recovery estimate.

### Proposed review order

First land the existing API correction with its consumer tests. Review
package selection and release workflow changes before any publish event.
Then review the complete BDL-085 changes against the updated base. The
release candidate must include the final version, checked archives and
migration evidence. Use the same checks for a follow-up version PR if
one is needed. Keep the current writer until step 6. The owner approves
the merge, conversion and publication separately. Only step 8 may publish.

## 1. Clear the release contract

**Verified locally on 17 December 2026.** The owner required the
existing S5 correction [`beadloom-hux5`](../BDL-083/ACTIVE.md#json-scope)
before creating release work. The stored-baseline `summary.scope` object
now comes from `CheckPopulation.scope`. The [API guide](../../../../../docs/guides/public-api.md),
CLI reference, sync specification, consumer example and unreleased
changelog describe the change. Include these files and the regression
tests in the reviewed release input and repeat the probes on that build.

| `beadloom sync-check --json` options | Expected scope |
|---|---|
| None | `{"ref":null,"staged":false}` |
| `--ref work-flow` | `{"ref":"work-flow","staged":false}` |
| `--staged` | `{"ref":null,"staged":true}` |
| Both | `{"ref":"work-flow","staged":true}` |
| `--since BASE` | Key absent, with the comparison mode tested independently |

A real staged change and an empty index selection both confirmed the
filter. An unavailable Git lookup left `staged` false. The separate
`--porcelain` record still reports the commit counts in five fields.
Keep the documented removal of the three setup commands, four legacy
MCP handlers and direct ACTIVE writes. A compatibility switch or an
editor-specific registration would change the approved design.

## 2. Establish the release input

1. Preserve all working changes, the index, stash, Git metadata and
   recovery inputs outside the public tree. Compare against the reviewed
   manifest. Review each intended file by path. Keep recovery archives and credentials private.
2. [Issue 552 passed locally](tracker-evidence.md#public-distributions).
   Repeat the [archive and installation checks](../../../../../CONTRIBUTING.md#release-process)
   on the versioned release commit. Keep the kit in the source archive.
   Verify that the retained templates cannot restore retired writers on
   the managed project. Review the exact Git diff separately before pushing.
3. [Version 10.0.0 passed local checks](tracker-evidence.md#unpublished-1000-candidate).
   The version source, CLI, package metadata, graph and verifier agree.
   The lock passed unchanged. The Gate checks current claims separately
   from the reviewed historical measurements. Repeat on the delivery SHA.
4. The [five base-comparison pairs](tracker-evidence.md#documentation-compared-with-main)
   passed locally on 17 December 2026. Recheck all pairs against the actual
   PR base after any further change. The [rebuild for issue 554](tracker-evidence.md#configuration-repair-advice)
   passed both installation checks. The [issue 555 rebuild](tracker-evidence.md#malformed-flow-yaml)
   also passed the failed-read and recovery checks. Obtain fresh hashes
   on the selected candidate. Repeat verification after any runtime change.
5. The single version line in legacy `project-info` was verified on an
   isolated copy. The managed fingerprint stayed unchanged. Verify the raw
   digest again at freeze. Submit coherent files and conversion
   decisions together. Use the original release for any necessary old-format
   preparation on a disposable copy. Do not regenerate client files in the
   live checkout or bypass the conversion guard. Ensure the proposed
   installation can pass its protected checks before retiring the old one.
   Repeat the tracker and file previews on a restored copy. Require
   refusal of activation with the earlier writers still running.
   Also require an independent provider and verified issuers. Repeat after
   every change to the input, including issue 556 and the rehearsal records.
6. Establish a reviewable commit through the repository's landing process,
   including the Beads slot and the verified export after slot release.
   Use an authorised PR. Recompute the review digest including all delivery
   files, independent of graph ownership.
7. Repeat the [archive input comparison](../../../../../CONTRIBUTING.md#release-process)
   on the reviewed release checkout. Pass its exact commit and the
   explicit release to the offline checker. Separately compare the
   hashes of both retained files with the accepted record before
   promotion. The local input fixtures have no publication authority.

### Exact scope for the private 10.0.0 delivery

The [22 December decision](RFC.md#application-of-the-two-file-delivery-addendum)
applies to the declaration in `src/beadloom/__init__.py` and the
`flow_signature` correction in `src/beadloom/doc_sync/surface.py` as a
pair. The 22 Axes tables remain unchanged. The ordinary node-level check
continues to show the two original findings. Never suppress that output,
add the two owners to the allowed nodes or apply the same exception to
other work. A different base or either changed file requires a new
decision.

Before accepting scope, compare the checker, RFC, graph, ownership
inputs and installation with the independent reviewer's manifest.
Use a trusted installation outside the proposed checkout. Never execute
a submitted checker or import the candidate's application code for
this decision. Run from an empty private directory with no credentials.
Use full commit IDs. Check the same independently reviewed head for
scope and archive acceptance.

#### Baseline and final decision

Keep the original [two-file checker](../../../../../ops/delivery/check_delivery_scope.py)
and its raw JSON. It still applies the exact pair and the original Axes
to every other change. A preview is diagnostic only. The original
pair-only delivery requires exit 0, the two original findings, both
verified deltas and no outstanding findings. A pair-only report
cannot qualify the extended PR 114 delivery.

For PR 114 use the [release scope checker](../../../../../ops/delivery/check_release_scope.py)
in addition. It recomputes the original comparison on immutable Git
objects. The original report remains under `raw_report`, including
`blocked` and all residuals. The final gate requires its own exit 0
and `scope_pass`. A separate technical comparison, an earlier approval,
or the permission to request independent review cannot give this result.

1. Obtain the current head, protected base, GitHub test merge, Actions
   run and attempt from an authenticated observation for this PR.
   Transfer the exact Git objects, including the test merge, to an
   isolated full-history copy. Require ordered parents base and head
   and the same tree for head and test merge. Stop on any change.
2. Install both independently verified scripts together in the
   operator's protected tool directory. Compare their hashes before
   use. Keep the approved reference and evidence outside the candidate.
   Retain the source inventory, interpreter hash and installation records
   in the independent manifest. Compare the report’s `inputs` against
   it, including the checker digests, graph, ownership and targets.
3. Retain the original command, exit code and immutable JSON first.
   The following commands apply only to the extended scope. An exit
   code alone cannot establish an expected refusal.

```bash
set -euo pipefail
base=2f71bfa4f1698535730fe825291e951f68be3d03
test "$(git -C "$CANDIDATE" rev-parse HEAD)" = "$REVIEWED_SHA"
args=(--reference "$REFERENCE" --repo "$CANDIDATE" --base "$base" --head "$REVIEWED_SHA")
rc=0
"$TRUSTED_PYTHON" -I -B "$TOOLS/check_delivery_scope.py" "${args[@]}" \
    > "$EVIDENCE/raw.json" || rc=$?
test "$rc" = 1
args+=(--merge "$TEST_MERGE" --run "$RUN" --attempt "$ATTEMPT")
rc=0
"$TRUSTED_PYTHON" -I -B "$TOOLS/check_release_scope.py" "${args[@]}" --inspect \
    > "$EVIDENCE/proposal.json" || rc=$?
test "$rc" = 2
```

4. Require the exact `review_required` status and the complete original
   report under `raw_report`. Compare it field for field with `raw.json`.
   Require zero errors, all 19 raw findings, the original two verified
   deltas and exactly 17 remaining supplemental paths. Inspect the
   twelve portal paths against RFC-PORTAL.md and RFC-ADOPTER.md,
   including the latter's final routing and arrowhead corrections.
   Inspect the five indexing paths against RFC-REINDEX.md and
   RFC-PR114.md, including N14 and R114-118. Obtain the actual decisions
   and prior revision records from the operator-held reference. Verify
   the complete parent chain, changes and test evidence. The checker
   binds the resulting set to the content measured at `19652d88`.
   This is a byte boundary only. It grants no carry-forward authority.
   The digest covers sorted arrays of path, owner, domain, regular Git
   mode, base SHA-256 (null for an addition) and candidate SHA-256.
   The graph, original pair, exclusions and all other paths remain
   subject to the original rules.
5. The independent reviewer must reconcile the full inventory, including
   every path without a graph owner and each raw finding. Obtain an
   explicit scope decision on the exact manifest from the owner.
   Confirm the actual identities, separation and evidence out of band.
   Prior review-only decisions remain limited to their original purpose.
   No approval for a later candidate is implied here.

#### Operator record and verification

Only after these checks may the operator install a private, regular
`approved-scope.json` beside the trusted scripts, owned by the operator
with mode 0400. Never ship this file or copy it from a candidate. The
authenticated tool directory and record are trust inputs. The checker
does not authenticate human identities or sign decisions.

The record has four required fields. `manifest_sha256` binds the exact
proposal. `owner_decision` and `independent_review` are distinct SHA-256
digests of authenticated records for that proposal. `dispositions` maps
each unowned path and each of the 19 raw finding paths to the SHA-256
of its independently verified disposition. Use lowercase hexadecimal.
Compare the referenced artifacts and their hashes with the retained
evidence. Missing or unverified evidence stops delivery. Inspection
does not create an approval file.

```bash
"$TRUSTED_PYTHON" -I -B "$TOOLS/check_release_scope.py" "${args[@]}" --verify \
    > "$EVIDENCE/release-scope.json"
test "$(git -C "$CANDIDATE" rev-parse HEAD)" = "$REVIEWED_SHA"
```

Require exit 0, `scope_pass`, an unchanged manifest and original report,
both original verified deltas, all 17 exact `verified_supplements` and
zero final `remaining_findings`. A different input, new exclusion,
missing disposition or earlier attempt invalidates the decision.
Recheck the live PR, run, attempt and protected sources immediately
before integration. Retain all nine required checks. Scope alone
cannot sign, merge, switch or publish anything.

## 3. Establish the control boundary

Use the [operating model](../../../../../docs/guides/github-app.md),
[primary verifier](../../../../../ops/github_app_vps/PRIMARY.md)
and [integration service](../../../../../ops/github_app_vps/INTEGRATION.md).
Keep the signed transitional policy in place until conversion. Limit main
to Beadloom Merge. Verify automatic integration under the enrolled policy,
live epoch, reviewer commitments and Gate adapter before admitting work.
Repeat the negative checks on the intended service, including network
failure and obsolete successful results. Publication alone cannot prove
final acceptance.

**Repository administrator.** Save the current branch protection,
applicable rulesets, release workflow and environment policies. Keep the
nine required checks, strictness, admin enforcement, two existing
locale bindings and the exclusive merge rule. Compare real check runs
with their job definitions.
Preserve GitHub Actions (15368) for the eight jobs, Beadloom (6274449)
for `beadloom/workflow` and Beadloom Merge (6275306) for the sole writer.
Independently verify live protection and its trusted definitions.
Never reuse the sandbox issuer as the production App.
Verify the complete set and every unrelated setting after the change. Do not use
a blanket replacement that drops bindings. The retired AI writer stays off.

**Verifier operator.** Prepare the controls for issue 545 and verify
them again at live acceptance. Bind the independent evaluator
and its trust root outside the proposed checkout. Confirm that removing
the local declaration or modifying the proposed CI code cannot waive the
requirement. GitHub Actions app identity alone cannot authenticate a
particular job definition. Validate the real candidate, its base, policy,
epoch, issuer, sequence, assignment graph, tests and required resolutions
against independently held commitments. Show both an eligible state and a
refused stale or incomplete submission. Keep the workflow Gate independent
of its own future result. Require its success for final completion.

**Release maintainer.** Before any GitHub release event, isolate a build
and verification path without publish permissions. Verify trusted-publisher
bindings separately at TestPyPI and PyPI against the exact repository,
workflow and environments. Require a deliberate production decision after
testing. Use the same immutable artifacts across stages or reconcile a
rebuild by digest. Reject existing filenames unless the authorised recovery
procedure verifies the exact previously uploaded hashes. Confirm that
publishing a pre-release cannot accidentally promote to production.
See [GitHub environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)
and [PyPI publisher setup](https://docs.pypi.org/trusted-publishers/adding-a-publisher/).

Review `beadloom-dlb6` and `beadloom-6hh3` for permissions and fork
behaviour before enabling a publisher. If distributing federation exports
derived from remote URLs, resolve `beadloom-147x` first. The advisory
mutation and site issues remain separate. Rerun and disposition them on
the actual PR. Do not carry the S4 merge exception into this release.

### Independent WorkHost placement

**21 December 2026 · `beadloom-b3qx` · owner selected a separate Linux VPS.**
The owner chose a dedicated Linux VPS separate from the primary
verification and merge server. It must remain available when the Mac
disconnects. Provider, region, administrator, capacity and recovery
storage remain to be selected. This is an architecture decision only.
No purchase, deployment, access grant or live data transfer is authorised.

Keep workloads off the primary verifier and Merge VPS. A shared administrator
or container engine could affect both the writer and its independent witness.
Retain separate credentials, independent commitments and the existing nine
required results. Availability and VM capacity have not been measured at any
new location. Size the host after measuring concurrent builds, Git storage,
working sets, journal growth, scratch quotas and restoration time.

#### Connection and state

1. Place one long-running authority, its lease registry, trusted launcher,
   private Git checkout, local Beads store, journal and policy on the host.
   Use operator-controlled identities outside the proposed checkout.
   Keep the GitHub App signer, check publisher and merge key out of workers
   and the WorkHost. Only Beadloom Merge can update main.
2. The current [request channel](../../../../../docs/domains/infrastructure/components/work-host/DOC.md#local-request-channel)
   requires a connected Unix stream descriptor. A Mac client cannot open
   it by specifying a remote address. One design to qualify is an
   authenticated fixed command carrying bounded CLI or stdio MCP traffic.
   Start the scoped adapter on the host with its own local socketpair.
   Bind the principal, workspace, role and generation there on every
   request. Never grant a shell, forward credentials, mount the client
   directory or give the client a container-engine socket. Keep the
   control session separate from the unprivileged worker process.
3. Provision allowed input blobs into an empty private workspace. Restrict
   each job to its own subset of the work item. After revocation, verify
   the stopped worker and descendants, seal permitted outputs and let the
   trusted writer alone turn approved bytes into a candidate. The existing
   [components](../../../../../docs/domains/infrastructure/components/work-host/DOC.md)
   need a production launcher, identity provider, job policy, candidate
   writer and service lifecycle wired together. A local Docker test cannot
   establish this deployment.
4. Use local POSIX storage and one authority lock. Decide the durable path
   before freezing. Embedded Beads binds a UUID and physical store identity,
   including the path, device and inode. Verify rebinding during recovery.
   Fence the old epoch before restoring the tracker, journal and evidence.
   A network-mounted SQLite database or a second active replica cannot
   provide the required exclusive writer.

#### Operator file for this installation

Use the [Linux WorkHost profile and offline procedure](../../../../../ops/workhost_vps/README.md)
before assigning a production host. Keep a blank example in the repository
and an operator-owned file off the checkout. The profile does not install
services, create users, issue identities or enrol a project. No digest
computed from the proposed checkout can approve itself. Verify the signed
operator decision, its exact scope, expiry and revocation separately.

Keep the conversion vault on local storage. The existing switch binds
`candidate/` to the checkout and `authority/` to its journal. Preserve
both locks and the tracker identity. The approved conversion and epoch
must come from the actual switch. No preview identifier can substitute
for the enrolled one. Check the restored publication and active binding
before enabling a single writer.

The verifier uses the same commit for the CI workflow, Gate action,
project configuration and flow declaration. Read protected configuration
only on the independent verifier. Do not copy these files into a worker
or weaken the workspace path rule. Compare the four exact digests with
the approved operator policy. The candidate configuration differs from
the pre-conversion pin. Hold the transition until it is independently
authorised for the actual base and head. Keep unrelated checks in force.

A complete offline result grants no actions and leaves the three controls
unverified. Measure the live controls separately against the real host.
Keep the previous installation as sole writer while these decisions
remain open.

#### Qualification before activation

- Exercise all eight combinations of the three mandatory controls. Only
  the complete combination may reach normal authorisation. An unavailable
  control or revoked identity must prevent effects. Verify fresh reads by
  ID and denial of the previous writer in both CLI and MCP.
- On a **synthetic project only**, require a distinct lease per worker.
  Check the permitted path and refusal of the other worker's paths
  even inside a common scope. Protect private files without a write, journal
  advancement or tracker effect. Check isolation from Git and policy,
  lease replay, child processes and bypass of the launcher. Distinguish
  admission, workspace enforcement, sealing and protected integration.
- Connect the independent Gate and [integration adapter](../../../../../ops/github_app_vps/INTEGRATION.md#managed-workflow-after-conversion)
  to separate evidence sources. Test revocation, retargeting, changed
  attempts, a lost response, restart and reconciliation under one writer.
  Keep [issue 545](../../../BDL-UX-Issues.md) open.
- **Post-squash recovery · `beadloom-jcu6`.**
  The corrected local path used a changing target and recovered the
  completed task by ID on controlled clocks. Before admission, connect
  the [result reader and re-attestation](../../../../../ops/github_app_vps/INTEGRATION.md#confirm-the-squash)
  through the trusted operator. Measure service latency, rate limits and
  expiry on the intended host. Verify one real submission, one effect,
  current checks and a fresh authenticated read after the live interval.
- Compare the request counts from both read channels
  with the intended service wiring. Check the trusted record reader and
  host separately if they use different providers. Include all service
  calls, revalidation after enrolment and a marker arriving during
  authorisation. An original writer must refrain from a second write.
  A replacement may only confirm a settled, matching effect.
  Before enabling a host writer, connect `RoleSource.completion_grant`
  to the authority that controls both `certify` and `complete`. Issue
  one local grant for the exact binding and request under the authority's
  policy lock. Revoke all outstanding grants synchronously on loss of
  either permission or the session, even on an immediate regrant.
  The host must fence an old writer before a restart. Keep binding and
  clock reads local. Do not acquire a policy lock from inside the tracker
  append. A missing provider blocks new completion writes. A permit
  callback alone cannot protect the final marker read. Verify a withdrawal
  during that read and a lost acknowledgement with the intended provider.

## 4. Prepare one conversion

Follow the [operator guide](../../../../../docs/guides/workflow-upgrade.md)
and [recovery set](claude-migration.md#recovery-set). Work on copies only.

- **Rules.** Give each of M01–M33 and the nine adjacent command and role
  files a named owner and independent evidence. Split groups into individual
  obligations. Preserve the earlier shared project layer and all user
  additions. Check roles, permissions, refusal cases and hand-off results.
- **Consumers.** Reconcile all files in the frozen register. Review tests and
  quotations separately from active paths. Update the root guide and graph
  rules atomically with the new planning root. Keep one
  `development/docs/features/`, `development/ROADMAP.md`,
  `development/Issues.md` and `development/Issues/<number>.md`.
  Preserve source history and every reserved number. The index is generated.
- **Tracker.** Repeat native recovery for issues 550 and 551 on a
  frozen copy. Issue one UUID through Beads, pin it and confirm the same
  identity on a second native restore. Keep individual holds for both
  epics, the returned task and the free slot with its entire queue.
  Compare the live store
  and export. Assign each non-closed row a verified work item or obtain
  an explicit disposition that the kit supports. Preserve deferred items
  as deferred. Use individual reviewed fingerprints for unstarted backlog
  rows. Require new decisions on drift or a start marker. Never infer metadata
  from titles or bulk-close tasks. Reconcile ACTIVE rows with missing IDs.
  Coordinate the existing BDL-084 claim before freezing any active work.
- **Git.** Verify the prunable registration and every checkout, stash and
  external object source before assembling a self-contained snapshot.
  Preserve local config and foreign hooks in recovery storage. Resolve
  `core.hooksPath` and the obsolete ACTIVE writer in the staged installation.
  Verify actual invocation and denied writes with hooks absent. Keep
  ownership of issue 357 with the original task.
- **Ignored files.** Inventory links in all ignored dependency trees.
  Back up paths, targets, permissions and reproducible
  environment inputs outside the kit before moving anything. Verify a
  restored copy. Either provide a proven equivalent self-contained source
  with independently recoverable environments or extend the kit under
  review. Do not follow links into external locations or silently omit
  ignored material.
- **Restore.** Provision a private local vault, previous release and
  environment manifest, Git recovery set, consistent live database,
  export, journals, uncommitted changes, approvals, evidence and secret
  references. Run the prior release on a restored copy without remote
  writes. Compare every ID, claim, dependency, comment, task revision,
  document and next action. Rehearse interrupted rebind, journal import,
  missing acknowledgement and rollback after new edits. Record elapsed
  restore time and data reconciliation results before scheduling downtime.

A file preview alone cannot authorise the operation. Require zero inventory
blockers, an independently verified item graph, a successful full rehearsal
and approval of the **operator preview digest**, which includes recovery
inputs. Recompute it after every change, including the audit's new issues.

## 5. Prove a single delivery candidate

Use a clean checkout of the exact PR head with full history. Run the
following checks independently. These are instructions for a later
authorised delivery, not commands executed on the live repository here.

```bash
beadloom version-surface --json
beadloom lint --strict
beadloom sync-check --since origin/main --json
beadloom docs audit --json --stale-only
beadloom issue-number check
beadloom active-sync --check --json
beadloom ci --format json
```

Repeat [the complete scope verification](#exact-scope-for-the-private-1000-delivery)
on the independently reviewed full-history head before accepting either
archive. Include its raw findings, both verified deltas, the exact
supplemental set and the complete unowned inventory. A branch warning, a working preview or a skipped CI
step cannot establish this result. A new revision requires a new report.

Record the interpreter, executable and current Git hash. Review the
actual base for dependent branches. Require a passing full suite and the
80% repository coverage floor, Ruff, supported mypy targets and all nine
required checks. Verify eight GitHub Actions results including both
locales and the site build, plus the independent `beadloom/workflow`.
Check all
137 current workflow examples and include the collection self-check.
Interpret warnings and missing verification explicitly. A locally skipped workflow cannot pass.

Run both fresh-client hand-offs, Claude Code → Codex → Cursor and Codex
→ Claude Code → Cursor, plus a plain terminal and the CLI-only and MCP-only
routes. Use one immutable build and genuinely isolated principals. Bind
all four entry points to real commands. Require the previous writer to
lose access, the reviewer to see only authorised information, identical
IDs and executed effects on retry, rejection of the refund regression,
approval of its correction, and one completion marker. Prove independent
ROADMAP and Issues reconciliation even at an empty checkpoint. Include a
non-Python project, a linked checkout, absent and custom hooks, and each
missing control. Review the [original conditions](agent-flow.md#release-criteria).

Verify both archives built from the committed input. Use the full
reviewed SHA and the isolated directory containing only the two archives.

```bash
python3 -I -S tests/release/check_distributions.py --project . \
  --commit "$REVIEWED_SHA" --release 10.0.0 "$DIST"
```

Run the repository release verifier with the **explicit target version** and compatible Node
toolchain. Use a private evidence directory outside the checkout.
Set `WHEEL`, `VERSION`, `NODE_BIN` and `EVIDENCE` to the approved values.

```bash
python3 tests/release/verify_the_release.py "$WHEEL" --release "$VERSION" \
  --node-bin "$NODE_BIN" --record-json "$EVIDENCE/wheel.json"
```

Rebuild and recheck after any changed bytes. The local 25/25
on a 9.0.0-labelled artifact is a baseline only.

### Freeze the unpublished candidate

Obtain independent review and the owner's merge approval. If the merge
changes the revision, repeat the checks, build and independent decision
on the merge result. Record the full commit SHA, SHA-256 of the wheel,
sdist and matching offline kit, and the verification results outside the
checkout. Keep the accepted files available to the operator. Test the
exact installation and kit on a restored copy before changing live state.

Use the final version string `10.0.0` in the private build. Leave the tag,
GitHub Release, pre-release and registry uploads pending. The
[current workflow](../../../../../.github/workflows/pypi-publish.yml)
rebuilds on publication. Step 3 must prevent an unverified rebuild from
reaching a registry.

## 6. Switch Beadloom once

1. Obtain the owner’s approval for the maintenance window and a distinct
   rollback owner. Stop admitting work. Fence the old writers on every
   clone, worker, hook and automation. Reconcile pending operations,
   proposals and outstanding workspace retirements. Verify zero active
   writers before taking the final snapshot.
2. Capture the complete recovery set outside the repository. Repeat
   restoration and approval on the frozen inputs. If the final approved
   digest differs from the rehearsal, reconcile the change and reapprove.
3. Install the verified wheel in a separate environment. Verify the actual
   executable, loaded package, dependencies and matching offline kit
   against step 5. Apply only the approved digest through the trusted
   operator. Keep ordinary access closed. Verify staged tracker rows and
   journal bindings. Rotate
   the epoch. Require exactly one active installation and reject stale
   credentials. An interrupted operation resumes in its original vault.
4. Reindex and verify one root, all IDs, links and historical numbers.
   Recheck role visibility, old lease denial, guarded writes, protected
   checks and absence of retired client registrations. Confirm the same
   installation for CLI, MCP, hooks and the trusted host. Verify automatic
   integration under the approved policy with the new epoch, independent
   Gate adapter and exclusive writer. Admit only the
   acceptance task until the owner accepts the result.

## 7. Accept the live workflow on a new task

**Pending.** Obtain the approved case privately from the operator.
After activation, confirm the defect still exists and search for duplicates
before creating one bounded task. Include an
independent Review assignment in the approved plan. Keep the task's PR
and evidence separate from the frozen release revision.

| Session | Required evidence |
|---|---|
| Claude Code | Use the shared templates and `task-init`. Obtain planning approvals. Create through managed MCP to exercise [issue 540](../../../BDL-UX-Issues.md). Verify the returned IDs, scope and graph bindings. Claim through the coordinator, record a checkpoint and offer the transfer. |
| Codex | Accept the authorised transfer with project access and the task ID alone. Recover scope, ownership, revision, decisions and next action in a fresh session. Reproduce the issue and checkpoint. Verify that the previous lease is refused and a repeated request has one effect. |
| Dev continuation | Codex continues the accepted assignment through the host. Record the excluded cloud route. Keep independent Test, Review and documentation assignments. Stop on any failed live hand-off. |
| Cursor | Use a separate reviewer identity and the filtered review assignment. Verify the exact change and tests. Record a verdict and check any required corrections before approval. |
| Coordinator and trusted writer | Reconcile Beads, ACTIVE, ROADMAP and Issues with the journal. Verify all nine required checks on the task PR head. Confirm a single `complete` result. Verify automatic integration by Beadloom Merge under the approved managed policy without per-PR signatures. |

Use guarded transitions, protected integration and isolated writes
throughout. Verify the result from a fresh terminal. Set `TASK_ID` to the
assignment ID and use the key recovered by the first read as `WORK_KEY`.

```bash
beadloom flow --task "$TASK_ID" --json
beadloom flow coordinator --key "$WORK_KEY" --json
beadloom flow checkpoint --task "$TASK_ID" --json
beadloom flow templates --json
```

These reads cannot change a claim or record a checkpoint. Use the
[request protocol](../../../../../docs/guides/agentic-flow.md#the-four-entries)
for each authorised transition. Submit via `--request -` on the CLI or
`work_apply` on MCP. Keep client-specific commands retired.

### Stability decision

Start the 24-hour observation period only after successful task completion,
verified integration and a clean read by ID in a fresh session. Any loss
of context, manual repair or bypass interrupts acceptance. At the end
of 24 uninterrupted hours, repeat the read from another new
session. Verify the completed state, no duplicate work, no stale claims
or pending writes, and no loss of a mandatory control. Record the interval,
installed hashes, task and PR IDs, task head and merge SHA, test and Gate
results, independent verdict, observed incidents and owner decision.
Keep the evidence outside the candidate. A local pass with
`SKIP migration_required` cannot satisfy this check.

**Hold publication** if the task needs a manual state repair, bypass or
unresolved intervention, or the owner has yet to confirm stable operation.
Preserve the failure, fix its cause and repeat acceptance on fresh work.
If the candidate changes, repeat step 5, verify the corrected installation
and re-run step 7. Preserve the active authority and project history.
Use the recovery procedure if the installation is unsafe.

After the owner confirms stability, reopen normal work on the single
installation. Close `beadloom-sa7s` only with evidence of conversion and
live acceptance. Record release status separately after publication.

## 8. Publish the accepted 10.0.0

1. Require the recorded step 7 decision and separate owner approval to
   publish. Check the release notes, protected revision, artifact names
   and hashes against step 5. The task merge may have advanced `main`.
   Target `v10.0.0` at the accepted release commit. Including a subsequent
   change requires a new candidate and live acceptance.
2. Use the gated release path from step 3. [Compare both archives](../../../../../CONTRIBUTING.md#compare-a-staged-pair-with-a-separate-acceptance-record)
   with independent expectations and the actual release revision.
   Keep the checked files immutable. Publish the verified files to
   TestPyPI and validate the downloads and a clean installation before
   authorising PyPI. Reject any rebuild whose hashes differ. Keep the
   GitHub Release bound to the approved tag and files.
3. Compare the PyPI downloads with the accepted hashes, repeat installation
   checks on the exact pin and record the actual outcome. Reconcile the
   delivery records. Keep the same active installation. Publication
   requires no second conversion.

## Failure and rollback decisions

| Point of failure | Action | Condition for resuming |
|---|---|---|
| Before switching | Keep the prior writer authoritative. Discard no original state. | Verified corrected inputs and a new approved digest where required |
| Frozen or staged | Keep writers fenced. Compare the live store, export and journal with the expected images. Resume the same operation only from verified effects. | One consistent staged state, or an independently verified restoration |
| Unsafe activation or loss of control | Stop the new writer, archive later work separately and revoke its grants. Restore the complete verified set to an isolated target with the prior release. Reconcile changes since the snapshot, including the task PR and remote effects. | One tested writer with fresh authority and a protected target, no competing epoch |
| Publication failure after live acceptance | Pause uploads. Preserve the healthy installation and compare registry state with the accepted files. | Verified state and explicit permission to resume publication |
| Published package defect | Pause further uploads, assess the impact, and decide separately on a [yank](https://docs.pypi.org/project-management/yanking/) and a corrected release under a new version. | Verified replacement files and a separate recovery decision for affected projects |

Do not overwrite a published filename, force-reset shared history, use a
second live workflow or point the old binary at a converted store.
Package withdrawal cannot restore project data or reverse branch settings.
