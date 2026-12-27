# Operating the Beadloom check before conversion

The [independent merge service](INTEGRATION.md) is the sole authorised
writer on main. The owner controls the decision through a separate order
during the transition. A check approval never performs a merge.

The private [Beadloom App](https://github.com/apps/beadloom) serves only
`zoologov/beadloom`. The current branch still uses the original development
workflow. Each approval requires an independent review of the exact change,
a separate owner signature and eight matching GitHub Actions results.
The [managed workflow design](../../docs/guides/github-app.md) has further
requirements before conversion.

## Trust and deployment

The [scope and source policy](primary.py) pins the owner, repository, App,
installation, CI path, workflow ID and four trusted file digests. The
[worker](production.py) uses the GitHub API without executing PR files.
The server has an immutable deployment directory and its own service
accounts. Keep the primary configuration under `/etc/beadloom-main`,
independent of the old laboratory installation.

| Component | Authority |
|---|---|
| Receiver | Validate webhook HMAC and installation identity. Append a delivery hint and acknowledge it after persistence. |
| Issuer | Read the App PEM via systemd. Mint single-repository, permission-reduced installation tokens. |
| Worker | Read repository and check metadata, never write code. Verify signed evidence and live checks. Issue a short-lived publication grant. |
| Publisher | Validate the grant, current sealed file and external mode. Write only the pinned check with an opaque receipt. |
| Reviewer | Sign the reviewed PR scope with an independent Ed25519 key. No access to the owner key. |
| Owner | Enrol the reviewer, inspect evidence and sign an approval or a higher withdrawal generation off the server. Retain the merge decision. |

Set `BEADLOOM_APP_PROFILE=primary` only for these services and operator
commands. The [systemd template](primary-units/beadloom-main@.service)
checks the selected profile on startup. The edge keeps the existing static
site, sends `/github/beadloom` to the new receiver and returns 410 at the
former sandbox callback. The installation subscribes to pull requests,
pushes and workflow runs. The worker also polls for missed open PRs.

The owner workstation, independent reviewer and VPS administrator are
trusted. The VPS holds the verification public keys and an evidence
decryption key. It never needs the owner's private signing key or personal
GitHub token. The check App cannot update branches, merge PRs, change
protection or approve reviews. The personal repository owner retains
administrative control.

## Change the trusted definition

Follow the [configuration transition](CONFIG-TRANSITION.md) for the
single permitted change to `.beadloom/config.yml`. Retain the three
other file digests, the eight pinned jobs and the independent ninth
result. The ordinary approval command cannot start this transition.
Keep the operator's signed state separate from every proposed checkout.
A check approval still needs the owner's distinct order before a merge.

## Prepare one signed generation

Use the reviewed operator checkout and a private directory on the owner's
Mac. Keep generated files outside Git. Store the operator tool and dependency
versions with the deployment backup. Never run owner tools from a PR checkout.

1. Use the existing encrypted owner key. Only for a new installation, run
   `python -m ops.github_app_vps.owner create "$vault"` from an interactive
   terminal in the primary profile. Protect the passphrase independently.
   The command refuses to overwrite an existing key.
2. Obtain the actual candidate, changed files, base and merge trees, run
   and attempt through the authenticated GitHub CLI. Inspect the work item
   and verify its scope before signing.

   ```bash
   export BEADLOOM_APP_PROFILE=primary
   python -m ops.github_app_vps.owner snapshot "$vault" "$pr" "$private/scope.json"
   ```

3. Reserve the next strictly increasing approval generation for this PR
   before handing the frozen inputs to the reviewer. Communicate its integer
   value and the observed Actions run and attempt through the trusted channel.
   Have the independent reviewer verify the diff and write a detached
   `review.json`. Its three fields are `review`, `public` and `signature`.
   The review binds the numeric repository ID, number, head, base, ordered
   files, reviewer identity, verdict and unresolved findings. Include
   `approval_generation` equal to the intended owner decision's `version`,
   plus `run` and `attempt` from the exact observation. Each file
   entry contains its path, status and Git blob ID. Renames include the
   previous path. Require PASS and an empty findings list. Use Ed25519 on
   the bytes `beadloom-review-v2` followed by a zero byte and
   `primary.canonical(review)`. Encode the raw public key and signature in hex.
4. Confirm the reviewer identity and public key through an independent
   channel. Only the operator can enrol a trusted reviewer. Keep the local
   `reviewers.json` array and the worker's `reviewers` array consistent.
   A one-use reviewer key requires a new review and enrolment for a later
   revision. Never trust a key solely because it arrived with a report.
5. Confirm the same reserved generation is still next. If it changed,
   or a new attempt replaced the reviewed one, obtain a fresh review.
   A withdrawal does not require the reviewer to approve a new decision.
   Update the operator and verification services together before accepting
   v2 reviews. Earlier v1 envelopes cannot authorize an active decision.
   Review the displayed values and sign in Terminal. The authorisation lasts 72 hours
   and covers this attempt only.

   ```bash
   python -m ops.github_app_vps.owner approve "$vault" "$private/scope.json" \
     "$private/review.json" "$work_id" "$generation" "$private/$pr.sealed"
   ```

6. Deliver the sealed file over authenticated SSH, verify its hash and
   rename it atomically to `/etc/beadloom-main/approved/<number>.sealed`.
   Use owner root, group `bdlm-ipc` and mode 0640. Leave the private keys,
   scope, plaintext review and passphrase on their respective systems.
   Replacing a generation with different content or replaying an older
   version fails. For withdrawal use `revoke` with a higher generation and
   a new output file. Confirm the public failure on the same check run.

## Acceptance and failure handling

Keep `observe_until` at zero. The primary service requires the full
nine-check protection. The former eight-job observation period cannot
authorise a transition. Compare the full read-back with the independently
reviewed policy. Preserve strictness and every unrelated setting.

Compare the exact head, base, run, attempt, App ID, eight job IDs,
numeric workflow check ID, publication serial and external receipt
with the latest accepted generation before merging.
The worker rechecks completed jobs, identity and expiry and requests a
failure on withdrawal or lost scope. GitHub can retain a previous green
result while the service is unreachable. The polling interval and network
latency also create a revocation window. Suspend integration during an
outage or disagreement. Never substitute a skipped check for success.

The release tree changes the pinned project configuration. It requires
the independently reviewed [transition](CONFIG-TRANSITION.md). The
other three definitions must keep their original digests.
The primary service currently supports only the owner-approved
pre-conversion policy. Before converting, disable that policy by changing
the root-controlled `mode` file from `owner-review-v1` to `managed`.
Missing or different values block approval at both worker and publisher.
Deploy and validate the trusted journal reader, the managed Gate input and
the final integration boundary separately. Restoring legacy files in a PR
cannot turn the external mode back on.
