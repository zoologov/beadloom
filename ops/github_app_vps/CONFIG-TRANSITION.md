# Transition of the trusted project configuration

This is an operator procedure for the pre-conversion services. It
does not authorise a configuration change. Use a reviewed operator
release outside the proposed tree. Never ask a worker, a PR checkout
or a proposed workflow to supply its own trust decision.

## Exactly one direction

| State | Base version of the configuration | Candidate version |
|---|---|---|
| Original | Old | Old |
| Signed transition for one PR and attempt | Old, on the pinned base | New, on the exact approved head |
| Promoted after confirmation | New | New |

Compare the raw bytes of `.beadloom/config.yml` against these SHA-256 values.

- Old, `aba7d62d7f2b7fb0816d19ca53c911d4f02f5437c96564d52a84e1e780209366`.
- New, `b1b0f540df2d602433a1dc9ec64eba1779d94d64ab189cf35f1cbcdcf3253936`.

The only eligible base for entering the transition is
`2f71bfa4f1698535730fe825291e951f68be3d03`.
If main moved, stop and obtain independent review of a new decision.
Keep the same GitHub Actions workflow, Gate action and flow declaration
on both revisions. Check the Git object types and modes for all four.
Use the independently reviewed 10.0.0 auditor. The previous reader ignores the
new context restrictions on historical version mentions. Never deploy
the configuration by itself over that reader.

## Prepare the trusted installations

1. Confirm the repository, main branch, two App installations, effective
   rules and sole merge identity. Verify the protection bindings for
   eight Actions jobs and one independent workflow check. The new
   ninth result requires installation of the signed approval first.
   Obtain the full rule from its administrator. Freeze changes to
   retargeting and protection changes for any authorised integration.
2. Pause integration and drain active requests. Confirm the disposition
   of outstanding sends. Disable the owner path through the trusted mode
   file before rotating anything. Keep the worker, publisher and merge
   ledgers, including pending records, and verify recovery on a copy.
   Do not reuse stale grants, handoffs or orders.
3. Deploy the approved operator code to the roles that use it, including
   the transition module. Update the operator workstation separately.
   Preserve the separate accounts, keys, private directories and service
   permissions. The publisher needs the authenticated owner public key.
   The owner, worker, publisher and Merge must agree on the active
   policy and the relevant public keys. Never regenerate live credentials
   as a way to import a new configuration.
4. Only the original state may run without a transition marker. For the
   other two states, keep the exact signed `config-state.json` beside
   the root-controlled mode file. Provide the exact `policy` and
   `config_sha256` independently to each service. The second value is
   lowercase hexadecimal SHA-256 of the entire marker file, without a
   prefix. A changed newline changes the commitment. Do not copy
   a value from the submitted PR.
5. Keep integration disabled throughout a rotation. Install each file
   atomically and protect the parent directory. Restart every reader,
   compare the loaded values, then restore the authorised mode last.
   A running process can retain the old credentials. The procedure
   assumes honest administrators and intact private state. A marker
   cannot prevent restoration of a whole obsolete deployment by an
   administrator with control of all trust roots.

Set the root-controlled mode to `owner-review-v1` with a final LF
only when ready to resume. Set `observe_until` to zero. The primary
services must use the same deployment format. Reissue grants, handoffs
and orders following the change. A previous format is unusable.

| Credential | Pin to verify independently |
|---|---|
| Worker | Owner public key in `authority`, enrolled `reviewers`, ruleset in `boundary`, numeric `merger` and `bot` |
| Publisher | Owner public key in `owner`, worker public key in `public` |
| Merge | Owner public key in `owner`, worker public key in `check_key`, exact ruleset and target |

Compare the full worker `boundary` to the independently inspected
`ruleset` in the Merge credential. Verify `mode_file`, `inbox` and
the worker and Merge `handoff` destinations. Check the workstation's
trusted `services/publisher.json` against the publisher. The initial
`package.primary_services` helper does not create all operational
pins. A newly generated configuration alone is insufficient.

The values of `policy` identify the following states in the reviewed
operator code. Check the actual release and the operator's read-back.

| State | Policy |
|---|---|
| Original | `primary.POLICY` |
| Transition | `config_transition.TRANSITION` |
| Promoted | `config_transition.PROMOTED` |

For the original state omit both the marker and `config_sha256`.
Keep `<number>.sealed` in the protected approvals inbox, normally
`/etc/beadloom-main/approved/`, separate from `config-state.json`.
For the other states, supply the same signed marker to every reader.
Never copy a service's private credential into another service.

## Provision a separate receipt key

Only after a distinct provisioning decision, create the Merge receipt
key once under the Merge service identity in its private StateDirectory.
Resolve `home` with `merge_host.state_directory(os.environ["STATE_DIRECTORY"])`.
The trusted helper `merge_host.init_receipt_key(home)` creates
`home/receipt.key` exclusively and returns the raw public key in hex.
Back up the private key only with that service. It
does not grant GitHub write access. Never copy it or the private
integration ledger to the owner's workstation.

Authenticate the public key independently. Put its raw hexadecimal
value in `receipt_public` in the trusted `owner.json` and `main.json`.
For promoted operation the worker and publisher also require the same
public identity. Use a key separate from the owner, worker, reviewer and
GitHub App keys. The old policy requires no receipt key. Do not use a
replacement key to certify a previous order.

## Authorise a transition

Follow the [owner procedure](PRIMARY.md#prepare-one-signed-generation)
for the snapshot and independent review. The review must cover the
ordered file list, repository, PR number and exact base and head.
Check the candidate tree separately.
Include `config_transition.CHANGE` in the signed review as `change`.
The operator must check the actual change and its direction before
signing. A new review generation needs a new review.
Bind `approval_generation`, `run` and `attempt` inside the v2 reviewer
signature before the owner signs. After a dispute, renewing the owner
decision alone cannot restore authority. The normal
credentials, independent reviewer enrolment and signature checks apply.

Use the next generation, a private empty mode-0700 directory and an
interactive terminal. Keep every input and output outside the checkout.
The command requires the operator's separately granted authority.

```bash
export BEADLOOM_APP_PROFILE=primary
python -m ops.github_app_vps.owner approve-config \
  "$vault" "$private/scope.json" "$private/review.json" \
  "$work_id" "$generation" "$out/$pr.sealed"
```

The operator tool checks current data and writes the sealed decision
and the signed `config-state.json` in the same directory.
The marker covers the sealed bytes, actual
base and head, PR, Actions run and attempt, generation and expiry.
It lasts at most 72 hours. Install the sealed decision, marker and
matching service credentials under the pause above. Keep the owner
signing key off the server. Any unverified or inconsistent state must
leave integration stopped.

## Publish and merge

The publisher must confirm the same numeric `workflow_check_id`
even for a green result. Distinguish it from the Actions workflow
run, attempt and eight job IDs. Read-only confirmation cannot create
or edit a check. A new handoff requires current confirmation. The
publisher IPC grant lasts at most 30 seconds. A handoff lasts at most
150 seconds from grant issuance and cannot extend the decision.
The merger does not receive publisher credentials.

Use the [separate merge order](INTEGRATION.md#current-transition-period)
only after independent acceptance of the actual nine results. Transfer
the signed state, mode, sealed approval, current `verified-<number>.json` and
`main.json` to the private staging directory. The owner checks the
nine identities and signs one order. Its maximum lifetime is 30 minutes.
Only Beadloom Merge can submit the expected-head squash. None of the
three deadlines can extend another one. A resumed service must never
interpret a previous green check as authority to retry a write.

A confirmed contradiction is different from a missing response.
When a known completed check changes its receipt or conclusion,
retire the handoff and preserve the incident across restarts. Stop
integration and reconcile the observed discrepancy. Require a higher
signed owner generation, matching operator state and a fresh order.
Restoring the original response cannot reinstate the disputed approval.
Merge records contradictions in its own private `disputed_approvals`
table, including the observed check, expected receipt and order
fingerprint. A fresh publication or order cannot clear this restriction
for the same or a lower generation on that PR. The worker and publisher
may still see the original response. Reconcile all three ledgers before
resuming integration.
A read-only refresh preserves `publication_serial`. A new publication
changes it and invalidates the previous order even if the numeric ID
remains the same.

Keep the check-run ID, Actions run, attempt and job identities
distinct. Check the current run again after the last check-runs sample,
then recheck all deadlines before dispatch. A previously confirmed
successful grant may be replayed for read-back only. The publisher
records an intent before POST and retains a returned ID before waiting
for the check list. A lost response with no ID requires an unambiguous
read-back of the original publication. Do not retry a create in the
meantime. Preserve both service stores during restarts and upgrades.

## Confirm the result and retire the transition

Keep integration paused after the squash. The Merge service binds the
signed order to the intent before dispatch. Only a confirmed result for that order
can yield `merge-receipt.json`. Use the narrow signed receipt from Merge
and the original staging files. The receipt binds the actual order,
state, repository, branch, candidate, base, tree, check ID and result.
Do not infer the order from GitHub timestamps or an identical tree.

Preserve the handoff for audit after dispatch. For promotion keep
the original `main.json`, `mode` containing `owner-review-v1` and LF,
`config-state.json` and `<number>.sealed` in the private staging
directory. Transfer `merge-receipt.json` into that directory through
the authenticated operator channel. Supply the original executed
order separately as `$order`. Use a new mode-0700 output directory.

```bash
python -m ops.github_app_vps.owner promote-config \
  "$vault" "$staging" "$order" "$next/config-state.json"
```

This step reads the repository without submitting a merge. Check the
receipt signature, actual merge identity, sole parent, tree, exact PR,
time of integration, main tip and all four definitions. Confirm the
displayed result. The recorded `merged_at` must fall within the
original order and transition windows. The short publication grant
and handoff apply at dispatch. The new state carries the signed
Merge receipt.
Install that exact marker and the promoted pins under the same pause.
Keep the marker permanently. If it is lost, restore the verified
original or reproduce it through the same read-only confirmation while
main still points to the exact squash. Never sign a substitute order.
A subsequent PR must use the single new
definition on both revisions and a fresh review under `approve-promoted`
with the same arguments as `approve`. Never reinstall the old policy
to pass a check.

## Refusals and lost replies

After committing the POST or PATCH reservation, the publisher
rechecks authority immediately before entering transport. Success
requires the signed request, time, current mode, marker and approval
to agree. Withdrawal remains possible when owner mode is disabled.
A refusal before transport archives the unsent reservation and
releases it in one transaction. If the archive fails, the transaction
outcome is uncertain or transport has started, keep the intent.
Preserve `post_intents` and `pending_patches`.
Seeing the previous row after an uncertain PATCH cannot prove the result.

Both the worker and publisher must retain the last confirmed publication
even while requesting a withdrawal. Confirm success in the check-runs
list with the exact ID. For withdrawal of a known result read that
individual ID directly. Preserve a contradiction before replacing the
public result with a failure. A confirmed withdrawal changes the expected
result. A missing reply alone does not. Reconcile a lost withdrawal
before attempting another publication.

- If publication is uncertain, use the durable reservation.
  A lost initial response requires a
  unique authenticated match for the original publication. Until then
  keep the intent pending. A repeated grant must never erase the
  previous ID or issue a second creation. Never create a substitute
  for a missing previously confirmed check.
- Withdraw through the existing higher-generation revocation path.
  Keep the local handoff retired and the withdrawal pending until
  confirmed. During an outage or after an external change, a green
  check may remain visible while local authorisation is already blocked.
  Withdrawal can take more than one poll. Keep integrations paused
  until the services and the remote state agree.
- Merge claims a valid signed order in `owner_orders` before checking
  live authority. A failed check before entering the sender retires that
  order, including a failure before obtaining write access. A missing
  response alone leaves the approval generation undisputed.
  The transactional audit releases the reservation. Require
  fresh authority and a new explicit order. A failure to persist the
  refusal or process loss keeps the operation blocked. If `owner_orders`
  has no matching `merges` record, stop for operator investigation.
  This incomplete check cannot certify a squash. Once the dispatch
  intent exists, reconcile an uncertain send only by GET for the
  original order. Never resend it to discover the outcome.
- If the receipt output is lost, the trusted Merge operator can use
  `merge_host.export_receipt(home, cfg, packet)` with the original
  configuration and signed order as parsed JSON objects. The helper
  returns the squash SHA and writes `home/merge-receipt.json`.
  Require a completed binding in the private ledger. The same receipt
  can be reproduced without another PUT. A missing historical binding,
  changed key or different order stops promotion. A conflicting output
  file is never a reason to overwrite evidence.
