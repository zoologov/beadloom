# Operating an independent GitHub App

**Design proposal for self-hosted projects.** The
[Python verifier and evidence reader](workflow-upgrade.md#independent-github-verifier)
exist. A disposable Compose lab now exercises the service boundaries and
recovery against a simulated GitHub repository. The Beadloom repository
also operates a dedicated pre-conversion App with signed owner decisions,
independent review and pinned Actions jobs. Its local deployment notes are
in `ops/github_app_vps/PRIMARY.md`. Adopters need their own registration,
trust roots, credentials, protected branch and managed Gate integration.

## Local rehearsal

From a development checkout with its test dependencies, start a local
Docker engine with Compose and run the following command.

```bash
.venv/bin/python -m ops.github_app.run
```

The launcher creates a temporary project and synthetic PR. Initial image
builds may download dependencies. The running services use an internal
network without published ports. The rehearsal stops the database and
forge, withdraws a review, corrupts a temporary archive, loses two write
acknowledgements and recreates the stack. It verifies the Git receipt and
one coordinator closure before cleaning up. See `ops/github_app/README.md`
in the source checkout for the assumptions and limits. Never supply
production keys, evidence or a real repository to this lab.

## What the check means

A reviewer approves a specific change. A new commit arrives. The tests
still pass, but the review covered different bytes. The independent App
must withhold `beadloom/workflow` until the new candidate has all the
evidence required by policy. The agent that opened the PR cannot supply a
different workflow to make the check optional.

Three decisions happen at different times.

| Decision | Who makes it | Evidence required |
|---|---|---|
| May work start or continue? | The workflow host | Authenticated assignment, protected transitions, isolated writes and an available protected target with the expected issuers |
| Did this revision follow the approved process? | The independent verifier, reported by the App | Approved scope, real Git changes, claims, role duties, checkpoints, review and resolutions, tests, project records and isolation history for this candidate |
| May this work be integrated and completed? | The trusted integration service and coordinator | Fresh independent receipt, every required result explicitly successful, current base and head, and separate merge authority |

The App cannot claim a task, approve its own review, edit project records,
merge or release. The project's single writer keeps the tracker and journal.
A developer can move between Claude Code, Codex, Cursor or a shell without
changing the identity checks. On another forge the same evidence contract
can use a different transport.

## Deployment

Run one private installation per owner and environment to begin with.
Use a disposable test App with separate keys. A [private GitHub App](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/making-a-github-app-public-or-private)
is limited to its owner's account. Each adopting project can run this
design in its own infrastructure. No shared Beadloom service is required.

```text
GitHub events ──HTTPS──▶ Receiver ──▶ Durable inbox
                                         │
Project host ──mTLS──▶ Evidence service  │
                             │           ▼
Approval and CI sources ──▶ Registry ──▶ Verifier ◀── GitHub reads
                             │           │
                       Private archive   ▼
                                    Decision outbox
                                         │
Key service ──scoped credential──▶ Publisher ──▶ GitHub Checks

Trusted integration service ──▶ fresh final verification ──▶ protected PR
```

- **Public ingress.** Expose only the webhook endpoint over HTTPS. Give
  it the webhook secret and insert-only access to the inbox. It cannot
  sign decisions, read evidence or use an installation token.
- **Private services.** Run the evidence service, verifier and publisher
  with different service identities. Expose ingestion to the project host
  over a private network with mutual TLS. The project host initiates the
  connection. No inbound access to developer machines is needed.
- **Disposable verification.** Use a clean clone on temporary storage.
  Pin the verifier build and its policy outside the repository. Disable
  inherited Git configuration, hooks, filters, submodules and credential
  helpers. Retrieve objects by the approved repository and revision.
  Never run PR code here. Run builds and tests in separate isolated workers.
- **Storage.** A private PostgreSQL database can hold the inbox, current
  generations, decision outbox and audit index in one transaction domain.
  Use an encrypted, versioned object store for immutable evidence. Keep
  keys in a separate signing service. Avoid adding a separate queue until
  throughput or failure isolation requires one.
- **Operations.** Deploy from a protected operator repository by immutable
  image digest. Separate test and production identities, data, networks
  and backups. Losing the verifier stops protected work. A developer
  workstation or a PR runner cannot take over automatically.

## Who can do what

Select only the enrolled repositories. Give the App metadata read access
and the union of the permissions below. Issue distinct, short-lived
[installation tokens scoped to one repository and a permission subset](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app).
Check the returned scope. Keep token issuance outside the receiver,
verifier and publisher. The issuer alone can request an App JWT signature
from the [key vault](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/managing-private-keys-for-github-apps).
Treat compromise of this issuer as compromise of the App.

| Principal | Allowed | Explicit limit |
|---|---|---|
| Repository owner | Approve enrolment, policy, operators, key rotation and protection changes | Separate deployment approval from routine PR evaluation |
| Worker or PR job | Submit its own scoped work or result through its host | No evidence promotion, signing key, raw receipt directory or parent tracker access |
| Project writer | Submit a certificate and scoped records for its project and epoch | Cannot write the verifier's current commitments or publish a check |
| Reviewer and test service | Submit authenticated verdicts or measured results for assigned duties | No other role's data, no authority to adopt a different candidate |
| Evidence service | Verify provenance and advance or revoke one authorised generation | No GitHub writes, no arbitrary tracker mutations |
| Verifier | Read immutable inputs, produce a decision and use read-only GitHub access | No check writes or access to the App key |
| Publisher | Read the decision outbox, create or update this App's own check and record delivery | Checks write only, fixed repository, head and check name, no merge |
| Integration service | Revalidate and serialise a separately authorised protected merge | Distinct credential, no evidence promotion or check issuance |
| Auditor | Read scoped decision metadata and authorised historical evidence | No signing, modification or unrestricted reviewer notes |

The verifier needs [Administration read](https://docs.github.com/en/rest/branches/branch-protection)
for classic protection, [Contents read](https://docs.github.com/en/rest/branches/branches)
for the branch and clone, [Pull requests read](https://docs.github.com/en/rest/pulls/pulls),
[Actions read](https://docs.github.com/en/rest/actions/workflow-runs) for runs
and [jobs](https://docs.github.com/en/rest/actions/workflow-jobs), and
[Checks read](https://docs.github.com/en/rest/checks/runs). Only the publisher
gets Checks write. The publisher must enforce the name and destination itself.
GitHub grants that permission at repository scope. Deny administration
writes, contents writes, workflow edits, PR writes, secrets and deployment
permissions to the check App. Never grant it branch bypass.

## Evidence lifecycle

1. **Enrol.** Pin the GitHub host, numeric repository and installation
   IDs, protected ref, project, writer, trusted issuers, policy digest,
   check names, workflow ID and approved definition digests. Allow only
   authenticated service identities for each scope. An event or checkout
   cannot choose a tenant, policy, target, key or storage location.
2. **Collect.** The writer submits the canonical `Certificate`. Trusted
   sources separately attest the approved plan, assignments and leases,
   reviewer identity and findings, workspace retirement, actual test
   results and the reconciliation of ACTIVE, ROADMAP and Issues. Validate
   each source's identity, subject, revision, outcome and freshness.
   A certificate hash alone proves neither authorship nor correctness.
3. **Promote.** Independently derive the expected roles, required
   resolutions and tests from the approved work. Verify full witness
   digests against their sources. Persist the matching objects first.
   In one serialisable transaction lock the work item, compare the
   previous generation and advance its pointer. An identical request
   returns its existing receipt. A different payload at the same sequence
   is a conflict. Only an authorised epoch transition can reset the sequence.
4. **Verify.** Materialise one generation in a verifier-owned 0700
   directory outside the clone. Use regular 0600 files `certificate.json`
   and `current.json` with the exact [reader contract](workflow-upgrade.md#provisioning).
   Keep the registry authoritative. Compare the live pointer and revocation
   state before and after the evaluation, immediately before sending,
   and at final acceptance. The local reader can detect file replacement.
   A static copy cannot detect a remote revocation on its own.
5. **Publish.** Store the decision and the outbox entry together with
   the expected generation. Before sending, check the repository,
   installation, PR, branch, candidate, policy and current generation
   again. Read back the check by ID and compare the App, name, revision,
   `status`, `conclusion` and opaque `external_id` with the expected decision.
   Require `completed` with `success` for approval and `completed` with
   `failure` for refusal or withdrawal. Apply the same comparison after a
   lost response. A mismatched result leaves delivery unconfirmed.
   The `external_id` correlates decisions and grants no access.
6. **Revoke.** A changed base or head, new policy, withdrawn approval,
   replacement epoch, revoked key or lost control invalidates the current
   decision. Cancel pending sends and block integration immediately.
   Publish a superseding refusal where possible. If GitHub is unreachable,
   a previously green check can remain visible. Reconcile on recovery and
   require a fresh final decision even when the displayed result is green.

| Record | Key and contents | Retention proposal |
|---|---|---|
| Delivery | App environment, delivery ID, payload digest, event kind and processing state | 30 days for deduplication. Discard raw bodies after validation |
| Evidence | Repository, project, work key, epoch, sequence and content digest | Keep the current generation, dependencies and unresolved disputes. Retain superseded objects for 90 days after closure |
| Current pointer | Repository, protected ref, work key and active epoch with sequence, policy, generation, revocation and expiry | Retain the high-water mark and revocations beyond the oldest recoverable backup |
| Decision and delivery history | PR, base, head, App, check ID, receipt digest, run and attempt, result, actor, time and reason | One year for audit, subject to owner approval |

Keep the full GitHub token, webhook secret, private key, source archive,
prompt history and raw test logs out of the evidence store. Keep private
review material in its original restricted system. Use opaque references
and minimal supporting facts. Separate tenants in database access policies,
object prefixes and encryption keys. Give application identities no delete
rights on the audit history. Test retention and deletion with a separate
maintenance role. Archive the last trusted sequence outside the primary
database. After a restore, block reads that would grant authority until
the audit checkpoint, revocations and live GitHub state are reconciled.

## Delivery and failure handling

Verify the [webhook HMAC](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries)
over the original bytes with a constant-time comparison. Check the
installation and repository against enrolment. Reject invalid requests
before enqueueing. Persist a unique delivery ID with the payload digest,
then acknowledge [within ten seconds](https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks).
A redelivery may reuse the ID. Resume unfinished work once. Repeating a
completed delivery has no effect. Treat an ID with different content as
an incident. Never grant authority from a header.

Subscribe to PR changes, protected branch pushes, installation changes
and authorised rerun requests. Treat events as hints. Refresh the actual
state through GitHub and accept authenticated evidence events from the
project host independently. Ignore the App's own check notifications
except explicit authorised reruns. Periodically reconcile pending PRs
and missing deliveries because [failed webhooks are not automatically retried](https://docs.github.com/en/webhooks/using-webhooks/handling-failed-webhook-deliveries).

Serialise publishing per repository, SHA, App and check name. Use a
separate decision key including the PR, base and evidence generation.
On a lost create response, search for the exact prior run and reconcile
before retrying. Never assume GitHub deduplicates on `external_id`.
Block ambiguous matches, multiple PRs sharing a head, expired leases,
unavailable evidence and incomplete API responses. Update an in-progress
run to explicit success only on verification. Use failure for a refusal.
Bound retries, respect rate limits and surface a failed or pending result
when the service cannot decide. Never emit skipped or neutral as a refusal.

## Final integration

Beadloom's own repository now uses an update restriction with a
pull-request-only exception for the separate Merge App. The existing
nine required checks remain under classic protection. The owner selects
the policy outside the submitted tree. The transition period still uses
an explicit merge order. The managed automatic path has been exercised on
an isolated copy with the full journal and independent review. The live
project switch is separate. See `ops/github_app_vps/INTEGRATION.md`.

The ordinary quality job and the independent App have different inputs.
Keep the App independent of its own future result and of unfinished
remote jobs. It relies on previously measured execution evidence. Final
acceptance rechecks every required result, the current App receipt and
the real protected target. GitHub [may accept neutral or skipped checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
Restrict the actual merge path to a separate trusted service and fence
competing writers. A human with a bypass, a different integration path
or a stale success that can merge directly defeats this guarantee.

The [merge API](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)
can constrain the head SHA. That alone cannot establish an atomic check
of both base and head. Require a proven single-writer boundary and
strict up-to-date protection, or a separately verified integration
primitive. Test a concurrent base change and a second writer. If either
can land a different candidate, keep enrolment disabled. Never equate
a successful check, a merge, task closure and release.
