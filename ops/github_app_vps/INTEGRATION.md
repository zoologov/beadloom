# Running the independent merge service

The verifier publishes a check. A separate GitHub App requests a squash.
Only the latter identity is listed on the update restriction. Keep classic
branch protection separate with all nine checks. The merge identity must
have no exception to that protection.

## Current transition period

Keep the [primary verifier](PRIMARY.md) in `owner-review-v1`. Its signed
workflow approval authorises verification only. The merge service is
an on-demand systemd unit. No order for PR 112 was created.

1. Verify the rule, required results, independent review and file scope.
   The PR must be ready for review. Prevent concurrent retargeting.
2. On the trusted workstation prepare a private, mode-0700 directory
   outside the checkout. Copy the administrator-inspected `main.json`
   policy and the verifier's `mode` file. In transition and promoted
   states also copy the signed `config-state.json`. Collect the current
   `verified-<number>.json` from the worker runtime and the matching
   encrypted `<number>.sealed` from the approvals inbox through the
   operator channel. Neither file belongs in Git. The handoff expires
   after at most 150 seconds. If stale, obtain the latest verdict.
3. Use a trusted operator release with GitHub CLI access. Inspect the
   displayed candidate. The owner signs one short-lived order covering
   the PR, tree, base, head, receipt, generation, jobs and rule revision.

   ```bash
   export BEADLOOM_APP_PROFILE=primary
   python -m ops.github_app_vps.merge_order "$vault" "$private" "$number" "$private/main.request"
   ```

4. Transfer only the order to `/etc/beadloom-merge/private/main.request`
   through authenticated SSH. Use an atomic rename and mode 0600. Start
   `beadloom-merge@main.service` once. The service checks a fresh handoff,
   verifies all nine sources again and requests an expected-head squash.
5. Confirm the merge identity, sole parent, committed tree, branch tip
   and recorded outcome. Preserve the order with the private audit records.
   An interrupted attempt with unknown outcome needs read-back. Never
   clear a pending record to force another PUT.

Only the isolated merge unit receives the merge key through systemd.
Its private data directory contains the SQLite intent ledger and lock.
The integration identity reads the signed handoff, the encrypted envelope
and external mode. It holds no approval-signing key or check-writing token.

### Order and receipt for the configuration transition

First follow the [operator procedure](CONFIG-TRANSITION.md). Bind the
exact numeric workflow check ID, publication serial, approved state and
separate order. On a confirmed change the Merge service issues the
receipt for the specific order that actually reached the writer.
Reconciliation uses the original order and the durable intent. Another
signed order for the same tree cannot claim the result. A recorded
refusal before dispatch retires its order. An ambiguous send can only
be reconciled by reading.

## Managed workflow after conversion

The [managed adapter](managed.py) belongs to the trusted host. The owner
selected automatic integration after one-time enrolment. No operator
order or manual per-PR signature is an input to `managed.integrate`.

- The writer calls `export` with its private signing key and a current
  coordinator. Deliver the private packet over an authenticated channel.
  Keep the approved target and expected witnesses under independent
  custody. Advance the generation on review withdrawal or replacement.
- The verifier calls `attach` using an independently configured writer
  public key, generation, live checkpoint reader and GitHub verifier.
  Use a separate checkout and private commitments. A packet alone cannot
  populate both trust sources. Use the resulting verifier to publish the
  journal-bound decision.
- Call `integrate` with the live coordinator, attached verifier, separately
  authenticated `Merger`, measured run ID and current operator policy reader.
  The approved policy binds project, epoch, writer, project policy digest,
  repository, branch, merge and verifier identities, ruleset and all
  required sources. Missing, disabled or different policy blocks the operation.
- The writer lock spans final verification and submission. A separate lock
  serialises the external operation. After committing a managed reservation,
  recheck the active policy, live journal, certificate and time window before
  dispatch. If this check fails, archive the unsent intent and its evidence
  together before permitting a fresh attempt. Once transport begins, only
  reconcile the outcome by reading. Keep the merge intent ledger durable
  across restarts. A returned `Landing` describes the submission result.
  The coordinator needs a current read of the confirmed result before
  it can complete a task.

### Confirm the squash

Keep the original project, epoch, branch, PR, base and candidate binding.
The new branch tip is the result to verify. Never rebind the task to it.
The merge service reserves the approved evidence before sending the
request. If the reply is lost, use `Merger.recover` to reconcile the
intent with the forge. An uncertain result stops progress. Never resend
the merge to discover its outcome.

Expose `Merger.managed_decision(number)` through an authenticated,
read-only service boundary. The merge key and its database stay under
the custody of the merge service. The host supplies the original policy,
pinned rule, independent verifier and this decision reader to
`managed.readback`. Give the resulting control channel to the ordinary
`WorkHost` with a freshly authenticated session. The client needs its
assignment ID. It cannot supply any of these trust inputs.

Check the merged PR, writer, current target, exact parent and tree against
the saved decision, then verify the independent evidence, current rule
and nine results on the approved candidate. Refuse an unrelated closed
PR, stale attempt, changed target, revoked generation or different history.
A green open PR alone cannot establish completion.

### Read again after the original checkpoint expires

Before a fresh read, the trusted writer may attest the **existing**
result using the original binding and a separately verified current
generation. This operation is distinct from publishing another check.
Use a verifier backed by independent commitments, without the original
checkpoint attached. The writer invokes `attest_result` outside any
existing journal lock. Keep the writer's signing key private.

```python
packet = managed.attest_result(
    coordinator, verifier, boundary, secret,
    generation=read_current_generation,
    decision=merge_service.managed_decision,
    enrollment=read_enrollment, pinned=rule,
)
```

Deliver the result to the protected evidence store. The reader obtains
the public key and generation separately and reads the current result
from that store. It supplies its own independently configured verifier.
The following example uses service callables at the trust boundaries.

```python
source = managed.ResultSource(
    public=public_key, current=read_current_result,
    generation=read_current_generation,
)
channel = managed.readback(
    controls, verifier, boundary,
    decision=merge_service.managed_decision,
    enrollment=read_enrollment, pinned=rule, result=source,
)
```

The result lasts 300 seconds. Require `issued <= now < issued + 300`.
Obtain a fresh result for a later read. Verify the decision, journal
history, policy and current generation each time. The result
cannot authorise a new submission or stand in for the checkpoint used by
`attach`. Reject expired or mismatched evidence. If the outcome is
unknown, restore the providers and inspect again before proceeding.

### Configure the read channels

When `WorkHost` and `ProjectBook` use the same trusted provider, pass
both the same `channel` object. Separate channels keep their own checks,
even with identical bindings. A separate record channel verifies its
own first and last observations. A changed decision invalidates the
operation. Keep independent providers separate when configuring the
reader. Each task inspection starts and ends with
fresh observations of the protected target. Each observation expires
30 seconds after it starts. Never carry it into a later request, a new
journal authorisation or a write. Measure latency, rate limits and expiry
on the intended services, including calls to the trusted providers.

Keep one writer for the tracker. Reading a marker and posting a comment
are separate calls. The original writer checks the target after settlement
and reads the marker again immediately before posting. A matching marker
prevents another post. A conflict or duplicate stops recovery. If the
supervisor withdraws completion or replacement authority during the final
checks, stop and inspect the pending operation with a fresh grant.

### Reconcile a lost completion reply

Read the task with the same authorised principal. Reuse the original
request with a current ticket. When the original session ended with
a pending write, require proof that the previous writer stopped and
that its exact generation and request are being replaced. The new
generation may confirm an existing matching marker only. A missing,
duplicated or changed marker requires reconciliation. Never create
a second marker to repair uncertain history. After completion, confirm
one receipt and a fresh task-only read with `trust=managed` and no
remaining actions.

This automatic path has been exercised on an isolated project. Enrol
the production writer and evidence providers during the separately
approved switch. Changing the mode file alone disables the previous path
and cannot provision a trusted journal.

## Recovery

GitHub hides the bypass list from the read-only installation. The
administrator must inspect the full rule and enrol its exact revision.
The two services compare the rule identity, modification time and their
own authority. A policy edit requires a new inspection. Do not silently
refresh the trusted pin from a masked response.

GitHub compares the head SHA only. Preserve the exclusive writer and
prevent concurrent PR retargeting during submission. Administrators remain
a trust boundary. If the service is unavailable, keep the branch locked
and recover the original private state. Rotate a lost or compromised key
through the owner account and independently verify the replacement.
