# Prepare the dedicated Linux WorkHost offline

Use this [project profile](profile.example.json) to review a proposed installation.
The checker reads one file and emits a report. Even a complete profile leaves all
three controls unverified, activation blocked and the action list empty. It has no
provisioning, service, network or signing step. Keep the current installation and
`owner-review-v1` in place until the separately authorised switch.

## Check a blank profile

Work from a verified release containing `ops/workhost_vps` and `ops/github_app_vps`, with the
approved Beadloom wheel and `cryptography` installed in its trusted Python environment.
Never run code from the proposed change. Use a new private directory outside the
release, every checkout, recovery set and worker area. The following example uses
the published digest of the **blank** template only.

```bash
umask 077
private="$(mktemp -d "$HOME/workhost.XXXXXXXX")"
python -E -s -B -m ops.workhost_vps.check --template > "$private/blank.json"
python -E -s -B -m ops.workhost_vps.check --check "$private/blank.json" \
  bb482a263f7854e9ffeca3d1aececa68bcd53d72aacf2fd4bade35b50878df67
```

Expect exit 1, `incomplete` and 40 missing field names, including four file pins.
Keep the example in Git empty. Prepare a new private `operator.json` by replacing
only null values. Use UTF-8 JSON up to 64 KiB, mode 0600, in an operator-owned
directory of mode 0700. Use a
canonical absolute path with no links and protect its ancestors. Keep secrets,
database copies, approval packets and private keys out of this file.

## Supply independent inputs

- **Site.** Identify provider, region, administrator, verifier administrator,
  separate host IDs and off-host recovery storage. Use canonical inventory IDs.
  Confirm the actual administrative and engine separation independently. Set
  retention in days and measure capacity before setting the per-workspace quota
  in MiB. Both values are positive integers.
- **Binding.** Record project, writer, effective `read_policy` digest and
  verified operator release digest. Copy `conversion` exactly from the approved
  `Switch.preview().digest`. It must match `state.json` field `approved` and the
  journal's `@publication` payload. Use the same `epoch` that `Switch` creates
  and records in `state.json`. Both values are **64 lowercase hex characters
  without a prefix**. Never invent them for an unconverted project. Use UTC Unix
  seconds for the operator profile review window, `issued <= now < expires`.
  Obtain `enrollment` as `primary.digest` of the separately approved
  [managed policy](../github_app_vps/managed.py) consumed by `_policy`.
  That commitment binds this writer, policy, epoch, rule ID and all nine issuers.
- **State.** Use `/var/lib/beadloom-workhost` as the private conversion
  [vault](../../migration/switch.py). Preserve `candidate/` as the checkout and
  `authority/` as the journal. Keep the switch lock `writer.lock` separate from
  `authority/writer.lock`. Supply the frozen tracker UUID and the 64 lowercase
  hex characters from `embedded_identity` for the candidate's actual path, device
  and inodes. Moving the store breaks this binding. Keep unavailable inputs null
  until the authorised conversion provides them. Require `Switch.active()` and
  `Journal.locked()` to agree before serving. Fence the old epoch before recovery,
  restore tracker, journal and evidence together and verify the binding again.
- **Code and keys.** Pins use `sha256:` and 64 lowercase hex characters. Pin
  the reviewed launcher, identity mapping, per-job policy, local Docker image ID
  and exact Git blob bytes for every listed definition. Review the new epoch's
  definitions independently. The [primary policy](../github_app_vps/primary.py)
  supplies their names only. Include additional decision inputs in the operator
  review and extend this profile before relying on additional local actions.
  Use separate public-key fingerprints (SHA-256 of DER SubjectPublicKeyInfo)
  for each authority. Only the writer's signing key belongs on this host.
  Keep the GitHub App signer, check publisher and Merge credentials off it.
- **Rule.** The administrator must read the full rule including bypass actors.
  Preserve its ID, node ID and exact UTC timestamps ending in `Z`. The snapshot
  pin is `primary.digest` of the rule projected to the keys of
  `merge_host.target("main", id).definition()` plus `id`, `node_id`, `source`,
  `source_type`, `created_at` and `updated_at`. Take the values from the actual
  administrator copy. A masked response cannot supply that pin.

Obtain the exact file's **raw** SHA-256 from the independently authenticated,
current operator approval. Verify its signature, scope, validity and revocation
outside this checker. Never use a digest from the submitted file or checkout.
Without that approval, stop after preparing the blank profile.

```bash
python -E -s -B -m ops.workhost_vps.check --check "$private/operator.json" "$approved_sha256"
```

Exit 0 for `--check` means `offline_profile_valid` only. Exit 1 distinguishes
`unsafe_input`, `digest_mismatch`, `invalid_profile`, `incomplete` and
`outside_window`. Exit 2 indicates incorrect arguments. A hash comparison
cannot establish who approved a file or whether that approval remains current.

## Verify the four files on one commit

Use the [project adapter](verifier.py) only on the independent verifier. Supply
its own private copy of the approved profile and a separate, clean clone. Obtain
the binding, read-only target and independent Gate commitments from trusted
providers. These arguments never come from the client.

The operator supplies separate readers for the current full administrator rule
and the approved managed enrolment. Both must match the profile at each use.
The read-only target must also support the rule, effective branch rules and
squash evidence used by `Boundary.verify` and `Boundary.confirm`. The built-in
`GitHubApi` alone cannot supply those routes or the independent sources.
Missing inputs block admission. Never fill gaps from a submitted checkout.

```python
from ops.workhost_vps.verifier import primary_verifier

verifier = primary_verifier(
    profile_path,
    approved_sha256,
    binding=binding,
    target=target,
    number=pull_number,
    gate=gate,
    read_rule=read_admin_rule,
    enrollment=read_enrollment,
)
```

During verification, the inherited checks verify the two GitHub definitions,
local policy files and effective policy. The adapter also reads the exact
`.beadloom/config.yml` and `.beadloom/flow.yml` blobs through the trusted Git
reader at that commit. The receipt includes all four pins. Both observations
must agree. Never extract a partial policy or send protected paths to workers.
The offline CLI does not open a Git repository or make this decision.

## Admission and protected read-back

Use `verifier.observe()` for admission with the matching authenticated binding
and target clock. It verifies the profile before and after the branch reads.
Keep all nine issuer checks. After a confirmed squash use the project wrapper
below. It calls `managed.readback` and returns a `ControlChannel` with a guarded
`SquashReader`. Supply the original trusted controls and the independent verifier
for the same task, policy, epoch, writer, branch and base.

```python
from ops.workhost_vps.verifier import primary_attach, primary_readback

attached = primary_attach(
    verifier,
    public=writer_public,
    generation=current_generation,
    current=read_checkpoint,
)
channel = primary_readback(
    controls,
    attached,
    boundary,
    decision=merge_service.managed_decision,
    enrollment=read_enrollment,
    pinned=read_admin_rule(),
)
```

Supply the authenticated writer's 32-byte Ed25519 public key as lowercase hex.
`primary_attach` checks the SHA-256 of its DER SubjectPublicKeyInfo against
`keys.writer` before `managed.attach` reads a checkpoint. A bare journal callback
cannot prove which key it used. For a later attested result, use the original
**unattached** verifier and a separately authenticated result source. The adapter
checks its public key against the same fingerprint.

```python
from ops.github_app_vps import managed

source = managed.ResultSource(
    public=writer_public,
    current=read_current_result,
    generation=read_current_generation,
)
late_channel = primary_readback(
    controls,
    verifier,
    boundary,
    decision=merge_service.managed_decision,
    enrollment=read_enrollment,
    pinned=read_admin_rule(),
    result=source,
)
```

Use the returned channel for every read and phase revalidation. Both paths
retain the managed decision, journal and policy checks. Require the exact rule
revision, including timestamps, and every enrolled identity, including the merge
bot. Replace the verifier and the channel after a new profile approval.
Both paths cap new observations
at the earlier of the original deadline and the remaining profile lifetime,
measured on each reader's own clock. Each reuse checks the profile again.

Withdraw access through the live authority and remove the private profile from
service on revocation. An issued observation cannot detect an external revocation
by itself. The operator must check current authority before each effect, fence old
sessions and prevent restoration of revoked approvals.

## Before any activation

1. Qualify one writer, one lease registry and one local POSIX journal lock.
   Keep the private Git checkout, embedded tracker, policy and journal away from
   workspaces. Reject network mounts and aliases. Verify private permissions and
   the actual storage layout. Run the fixed command under the entry account.
   Pass a fresh local Unix stream socketpair descriptor only to its scoped
   adapter. Bind every request to the authenticated principal, workspace, role
   and generation. Deny shell access, forwarding and worker access to the channel.
2. Exercise `IsolatedRun` with the trusted local engine, a bounded empty workspace
   and the pinned image. Only the trusted supervisor may use the engine socket.
   Enforce scopes per job, revoke leases, stop descendants and seal allowed
   outputs before the writer creates a candidate. Run the
   [synthetic qualification](../../.claude/development/docs/features/BDL-085/TRANSITION-PLAN.md#qualification-before-activation).
3. Re-read independent commitments, current generation, live rule and all nine
   sources. Keep Gate, publication and merge duties separate. Follow the
   [integration guide](../github_app_vps/INTEGRATION.md#managed-workflow-after-conversion).
   Revalidate before effects. A protected observation lasts at most 30 seconds.
   An attested result expires after 300 seconds and cannot authorise submission.
   Never reuse a previous request's observation. Reconcile uncertain outcomes
   under the lock before retrying. Record any missing provider as a blocker.
