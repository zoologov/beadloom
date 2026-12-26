# Upgrade a project to the managed workflow

This guide covers the unreleased major change to [the public API](public-api.md#workflow-changes).
An operator switches **the entire project once**. Keep the previous release as the sole
writer until the maintenance window. Installing the new wheel, changing YAML or running
`config-check --fix` cannot convert a project. No client can start a conversion.

| What you need | Where to start |
|---|---|
| Workflow discovery and templates | Run `beadloom flow` and `beadloom flow templates` without enrolling. |
| Managed work in a new project | Provision the host, project records and one binding. Skip the conversion kit. |
| Existing tasks, roles, project rules or generated client files | Rehearse the conversion on an isolated copy before freezing live work. |
| An interrupted attempt | Keep the same vault and [recover the recorded operation](#recover-an-interruption). |

## Prepare the host and CI

The package provides application code and adapters. The operator supplies an authenticated
launcher, a trusted writer, an independent verifier, a live tracker and protected storage
for the journal, approvals, change sets and evidence. Keep these outside the submitted
tree. Use a private local POSIX filesystem with locking for the journal and conversion
vault. Protect the vault as tightly as the original installation.

Require all three [controls](../domains/application/components/work-flow/DOC.md#host-preflight)
before the first write and at each subsequent effect.

1. **Transitions.** Authenticate the executor and bind the project, epoch, policy,
   assignment or planning key, revisions and workspace generation. Check identity, scope,
   stage, ownership and evidence. Run the before, after and read-back hooks in the host.
2. **Protected integration.** Verify the exact target ref and base. Require the check
   from its designated independent issuer with no bypass principals. Run trusted CI even
   if the proposed change removes the local declaration. Supply a read-only `GateSource`
   from outside the checkout. The [Gate](../services/cli.md#beadloom-ci) checks the latest
   publication against the candidate, including the assignment and required test digests.
   Run the actual project tests separately. Require explicit success from every
   expected issuer on the current candidate before completion. A skipped or neutral
   job, a result on an earlier head or a local Gate pass cannot replace it.
3. **Isolation.** Give the executor a separate, revocable workspace. Deny the executor,
   its children and candidate code direct access to protected state and credentials.
   Only the writer can update it. Prove retirement before handing access to a successor.
   See the [host requirements](../domains/infrastructure/components/work-host/DOC.md)
   for Git snapshots and the local container backend.

The executor, writer and verifier must have distinct identities. Local Git hooks,
`setup-branch-protection` and a successful command in a checkout cannot establish these
controls. Verify denied writes, loss of protection and recovery on the deployment host.
If any proof is missing, keep writes closed. The [CLI](../services/cli.md#workflow-discovery)
and optional [MCP bridge](../services/mcp.md#managed-workflow) still support discovery.

The kit writes one declaration in `.beadloom/config.yml`. For example, the following
binding places work items under `development/docs/features/<key>/`.

```yaml
work:
  version: 1
  project_id: shop
  root: development/docs/features
```

The runtime also accepts `work` in `.beadloom/flow.yml`. Use exactly one location and
omit the old `tools` selection. A fresh installation also needs owner-approved roadmap
outcomes and corresponding project records in its authority. Leave an existing project
unmodified for the kit. An existing `work` declaration blocks conversion.

## Independent GitHub verifier

The [proposed GitHub App deployment](github-app.md) describes the
service identities, storage and recovery procedures around this API.
This section covers the verifier available in the candidate.

The verifier runs in a separate trusted process. Install the approved wheel
outside the checkout. Use an isolated interpreter, a clean Git clone with the
base and candidate objects and one read-only credential. Never import or run
the proposed application, hooks or workflow from this process. Use a separate
GitHub App for the independent check. Keep its publishing credential in a
separate service. Only that service may publish the decision.

### Provisioning

1. Configure the repository ID and name, protected branch, project, writer,
   independent App ID and check name in the operator's deployment. Require
   the dedicated App through branch protection alongside the existing jobs.
   Keep the required Actions jobs on GitHub Actions (App ID 15368 on
   github.com). Check each issuer against both live protection and observed
   check runs before enrolment. An App ID identifies a producer, while the
   workflow ID, path, approved file digests and job links identify its work.
2. Keep the approved workflow and local action digests with the operator.
   Use `sha256:` followed by the lowercase SHA-256 of each file's exact
   Git blob bytes. Pin all additional scripts that influence the verdict
   and review changes independently. The adapter follows references to
   local reusable workflows and composite actions using `action.yml`.
   It does not execute or audit third-party actions. Control those versions
   through the trusted CI policy.
3. The authority maintains two private files per active work item. Set the
   containing directory to mode 0700 and each file to 0600. The verifier
   account must own them. Protect the parents, disallow links, keep workers
   under another principal and prohibit worker writes to the input area.
   The directory must be outside the checkout. Publish a new generation
   atomically and allow no rollback to revoked commitments.
4. Serialize the writer's `Certificate` with `dataclasses.asdict` into
   `certificate.json`. Separately supply `current.json` with exactly two
   keys, `target` and `witnesses`. The first is the independently confirmed
   `acceptance.Target` as a JSON object. Include the latest sequence and
   the expected role and test commitments from approved work. Verify the
   graph, owners, finding resolutions, test observations, document hashes,
   base, candidate, policy and epoch independently before promoting it.
   The second is a list of the verified witness digests. For each witness
   use `digest(canonical(asdict(witness)).encode())` from the workflow's
   `projection` and `plan_model` modules. A list derived solely from the
   proposed certificate cannot prove any of these facts. Remove the
   current file on revocation. A failed read requires fresh evidence.

### Host calls

The following example uses inputs from an authenticated supervisor.
`binding` is the current `HostBinding` for the verifier's checkout,
`approved` is its independently provisioned configuration and `event`
identifies the pull request and Actions run. Never accept these values
from a worker or a checked-in manifest.

```python
from dataclasses import replace

from beadloom.application.work.acceptance import GateSource
from beadloom.application.work.publication import external_gate
from beadloom.application.work.target import GitHubTarget
from beadloom.application.work.verifier import CheckPolicy, GitHubVerifier
from beadloom.infrastructure.work_host.github import GitHubApi

target = GitHubTarget(
    project=binding.project, repo=approved.repo,
    repository_id=approved.repository_id, get=GitHubApi(approved.gh_path),
)
policy = CheckPolicy(
    check=approved.check, app_id=approved.app_id, actions=approved.jobs,
    workflow_id=approved.workflow_id, workflow_path=approved.workflow_path,
    definitions=approved.definition_digests,
)
# Before dispatch, no publication is required or accepted.
probe = GitHubVerifier(
    target=target, binding=binding, policy=policy, number=event.number,
    gate=GateSource(current=lambda _: None, load=lambda _: None, verified=lambda _: False),
)
observation = probe.observe()
```

Only after the independent writer publishes its certificate, construct the
publication reader on a fresh checkout bound to the current event. The
admission probe alone cannot authorize a check.

```python
source = external_gate(binding.root, approved.receipt_directory)
verifier = replace(probe, gate=source)
payload = verifier.verify()
```

The dedicated App publishes the returned check name, head SHA, explicit
success and opaque `external_id` only after a successful evaluation.
No call above posts to GitHub. On refusal, withhold success and block
integration. Never report a refusal as skipped or neutral. The evaluator
does not query the future result of its own check. Use `observe()` for
a live integration probe with the matching host binding and the same
operator policy. Enforce that probe before dispatch even when no work
has been published yet. Do not supply check-writing credentials to PR jobs.

For final acceptance obtain a fresh verifier and call
`verifier.complete(run_id=event.run_id)` from the host's `Coordinator.remote`
provider. Supply the same trusted publication to the coordinator. Resolve
the run ID from the trusted event source. The check compares both PR
revisions, repository identities, workflow path and ID, latest attempt,
check suite, exact job links, issuers, receipt and explicit successes.
An unrelated optional job cannot stand in for a required one.
The adapter currently requires classic protection on github.com, one
unambiguous PR association, and complete responses within 100 checks
and 100 jobs. Ambiguous associations, incomplete pages, merge-queue
candidates without a verified PR binding, and expired observations block
advancement. Keep the protected base and candidate fixed at integration.
A returned verdict alone never merges the PR.

## Preview an isolated copy

Download the source distribution (`beadloom-X.Y.Z.tar.gz`) for the exact
Beadloom version installed in the operator environment. Verify its SHA-256
against the approved release manifest before unpacking it. Enter the unpacked
directory containing `pyproject.toml` and [the offline kit](../../migration/README.md).
The kit ships only in the source archive. Installing from either distribution
leaves `migration` outside the Python environment. Run the example below
from the unpacked directory, with the matching environment active.

Use a private working area. The preview inventories the entire source directory,
including Git metadata, untracked and ignored files. Keep reports, recipes and recovery
material outside the source. Never point it at a shared parent directory.

This disposable shell example previews a roadmap with no tasks or client files.
Use a physical path (`pwd -P`) because the kit rejects symbolic links in the root.

```sh
(
set -eu
demo=$(mktemp -d)
demo=$(cd "$demo" && pwd -P)
mkdir -p "$demo/project/plan"
printf '# Roadmap\nCount each refund once.\n' > "$demo/project/plan/ROADMAP.md"
cat > "$demo/recipe.json" <<'JSON'
{
  "project": "shop", "old_epoch": "before", "old_home": "plan",
  "outcomes": [
    {"id": "refunds", "title": "Count each refund once", "priority": "P0", "decision": "d1"}
  ]
}
JSON
python -m migration preview --source "$demo/project" --recipe "$demo/recipe.json"
)
```

Expect exit 0, `blockers: []` and a `destinations` entry mapping `plan/ROADMAP.md` to
`development/ROADMAP.md`. The files listed under `outputs` are proposed hashes.
The source stays unchanged. This example lacks Git history, a tracker and recovery
material, so it cannot be activated. Exit 1 lists blockers. Exit 2 indicates a usage
error or input the command could not read safely.

For a real inventory, point `--source` at the isolated repository and `--recipe` at
reviewed decisions for the original project and epoch. Check the report against the
previous release and inventory external consumers separately.

- Set `old_home` to the existing development directory. The destination `home` is a
  single top-level directory, normally `development`. A neutral root may stay in place.
  Resolve collisions, including case and Unicode variants. Review inbound links,
  configuration, tests, CI and tracker references. List approved path edits in `rewrite`.
  For historical references or old-layout test inputs under `docs/` or `tests/`,
  each `retain` entry needs the exact file path, byte SHA-256 and a reason.
  Include the old path of ROADMAP.md in `rewrite` if its strategy names the old
  root. Review complete path segments and check joined and relative links after
  the move. Verify the read, write and execute bits of moved regular files.
  Run the project's own tests on the copy.
- Compare raw and managed hashes. Cover every file recorded in the old manifest with
  contiguous rule ranges, each with a group, owner, destination and verification
  reference. Check the replacement actually works. Preserve manual additions, private
  settings and unrelated hooks. Unknown ownership, mixed hooks, changed generated
  content or a hook still calling `active-sync --stage` require reconciliation.
- Preserve roadmap decisions and priorities. Bind each item to an approved outcome.
  Compare the issue log, number reservations and archive with `records` and `gaps`.
  Resolve conflicting descriptions, missing bodies and ambiguous dispositions.
  Preserve retired and excluded numbers. The kit can use verified archive ranges
  for retired numbers. Hash those lines with their original endings, including CRLF.
  A mention in prose cannot allocate a number. A heading inside a fenced example
  cannot end a record or declare the next issue closed.

## Freeze and prove recovery

Rehearse the complete procedure, including interruption and restoration, before a live
switch. Stop admitting work and resolve pending operations and hand-offs under the
previous authority. A withdrawn offer can still leave the sender's workspace retired.
Fence the old writers across clones, jobs, clients and outstanding leases before taking
the frozen snapshot. Maintain that fence throughout conversion.

Give the operator three canonical, absolute, non-overlapping paths.

- `source` contains the frozen self-contained repository with Git objects, refs,
  stashes, index, config, hooks, local changes, untracked and ignored material, the
  live tracker snapshot and `.beads/issues.jsonl`.
- `private` contains the original installation and reproducible inputs, a nonempty
  release manifest `release.txt`, protection settings, secret references, external
  journals, isolated changes, approvals and evidence.
- `vault` names a new location under an existing directory. The kit creates the
  vault for the operator alone. Retain it through recovery.

Store recovery secrets separately. The kit refuses links, special files, linked Git
worktrees, submodule metadata under `.git/modules` and external object alternates.
Preserve external Git state separately and verify a self-contained recovery copy before
proceeding. A Git clone or tracker export alone omits local state. With Dolt the kit
requires embedded mode and the live `.beads/embeddeddolt` snapshot.
Follow the [native recovery procedure](../../migration/README.md#embedded-beads)
before switching. Pin the verified project UUID in `tracker_project_id`.
When an old store has none, obtain the owner's approval for first issuance
and reproduce the resulting UUID from a second native backup. Disconnect
external data targets on the prepared copy. Use the kit's `native_export`
on isolated temporary storage to keep Beads auto-export away from the source.

Use the [operator API](../../migration/switch.py) from a trusted maintenance process.
The following calls describe the sequence. They require project-specific providers.

1. Build `Recipe` with independently verified `items`. Match every active tracker row to
   the original IDs, roles, owners, scope, dependencies, approved document hashes and
   checkpoint. Never infer ownership from a title. Supply an explicit `active_preimages`
   digest for a differing ACTIVE image to keep its original under `archive/work/`.
   Review idle open and deferred rows individually. Use the kit's `backlog` pairs
   of ID and full row fingerprint only for unassigned, unstarted work with no
   managed binding or outstanding reservation. Keep its status and history.
   Verify a new binding before work starts. A changed row requires fresh review.
   The offline JSON preview cannot supply active Items. Expect it to block on
   active rows until the operator verifies coverage through the API.
   Record exceptional, non-runnable rows individually in `holds` with the
   task, full row digest, kind and owner decision. Verify every decision
   through `check_hold`. Preserve paused epics, returned tasks and free
   queues in the tracker without issuing a lease or importing work.
2. Supply `Operator` callbacks for the writer fence, independent read-only live tracker
   export, restore verification, controls, approval and rule evidence. If assignments
   need repair, supply `rebind` restricted to the staged tracker. A test callback that
   reads the saved export cannot establish agreement with a live store.
3. Construct `run = Switch(source, private, vault, recipe, operator)`. Review
   `run.preview().report()` again on the frozen inputs. Obtain independent approval
   for **this digest**. It covers the full recipe and the private recovery inputs,
   which the command-line preview cannot see. Record the approved digest, source
   and destination versions, verification evidence and backup location separately.
4. Call `run.apply(approved_digest)`. Before staging, the kit checks the live rows
   against the export, copies both inputs to `backup/` and restores them into
   `rehearsal/`. Have `restore_check` verify the original release on an isolated copy
   without remote writes. Compare Git and local edits, document hashes, tracker IDs,
   claims, dependencies, comments, evidence and the next step on unfinished work.
   Any change to the checked inputs or failed restore blocks the switch.

## Activate one installation

The kit stages a separate `candidate/`. It moves the planning files, retires verified
client registrations and binds shared guidance, roles and commands to one workflow.
The former shared rules move to `.beadloom/flow/project.md`. Review additions under
`.beadloom/flow/roles/`, `commands/` and `templates/` against their approved duties.
It preserves issue sources under `archive/`, writes `Issues/<number>.md` records and
generates `Issues.md` alongside `ROADMAP.md`. It verifies the staged tracker and imports
the assignment graph and records into `authority/` under one new epoch.

Ongoing owners receive fresh leases. On unfinished items the kit reopens completed
assignments and prior review decisions on their original IDs for fresh verification.
Earlier decisions, findings and checkpoint notes remain history.

**Only `run.active()` identifies the installation the launcher may serve.** A staged
tree, a committed journal publication and even the operator phase `published` are
insufficient. Keep access closed until the final control, inventory and backup checks
reach `active`. Keep the old epoch fenced.

Before admitting users, verify the installed command and tool lists, one planning
root, correct links, absence of retired writers and all three controls. Reindex the
candidate and compare pending work, review visibility, task bindings, approvals and
CI decisions. Exercise the [workflow](agentic-flow.md) without client directories.
If verification fails, keep access closed and preserve the failure evidence.
Activation, merging a change and publishing a release are separate decisions.

## Recover an interruption

Keep the fence in force. Confirm the prior maintenance process has stopped. Reconnect
to the same vault with the original inputs and approved digest. Inspect `run.active()`
and the phase recorded in the vault's `state.json`. Never edit that file or start a
second vault. For an unfinished conversion, retry `run.apply(approved_digest)`.

- **`frozen` or `verified`.** Check inputs, backup and rehearsal. A partial copy that
  differs from its manifest needs reconciliation.
- **`staged` during tracker updates.** After a lost reply, check live rows and export.
  An untouched candidate with original rows permits retry. Confirmed approved rows
  allow continuation without repeating the change. Divergence stops recovery.
- **`staged` during journal import.** Retry across either side of the publication
  commit. The importer checks ordered payloads, requests and receipts before
  continuing. Changed or unexpected entries block access.
- **`bound` or `published`.** Recheck the staged tree, journal, tracker, controls
  and approvals. Wait for `active` before serving the new epoch.
- **`active`.** Repeating the same digest returns the existing installation.
  This does not revalidate the deployment. A different conversion is refused.
- **`restoring` or `restored`.** Publication is closed. Continue recovery of the
  previous release. Conversion cannot resume in this vault.

## Roll back

If either original directory was lost, retain its original absolute path in
`Switch`. Do not create an empty replacement. With a surviving verified vault
and the writer fence in force, `run.restore()` can recover both trees without
reading either original. The locations must still be separate and free of
symbolic links. This is a rollback only. Resuming an unfinished conversion
requires the original inputs.

1. Fence every writer again. Archive newer work, journal changes, evidence and remote
   effects separately. Leave the candidate and original backup intact.
2. With a recorded backup, call `run.restore()`. The kit closes publication, verifies
   the manifest and both backups, copies them to `restored/repository` and
   `restored/private`, then repeats the restore and tracker checks. It returns the
   restored repository path. If interrupted, keep the fence and retry the same restore.
   A missing backup or mismatched copy requires independent recovery.
3. Verify the previous release and restored state together. Reconcile all newer work,
   remote history, branch protection, credentials and external services explicitly.
   The kit cannot undo remote writes or restart the previous installation. Reopen
   exactly one verified installation with fresh access. Never reuse revoked grants,
   reset shared history or overwrite later work.
