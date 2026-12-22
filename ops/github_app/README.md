# Independent GitHub App rehearsal

This is a local acceptance lab for one fictional repository, PR 17 and
work item ORD-17. It runs the existing Beadloom workflow verifier with real
Git commits, separate service processes and PostgreSQL. All credentials,
witnesses, approvals, job results and GitHub identities are test fixtures.
The lab cannot operate on an arbitrary PR or contact github.com.

## Run

Use the repository's development environment (including the test helpers,
pytest and cryptography), Git, Docker with a local Unix socket and Compose
with `up --wait`. From the checkout root run

```bash
.venv/bin/python -m ops.github_app.run
```

The first build needs registry, Debian and Python package access. The
launcher builds a private, allowlisted context containing the trusted
Beadloom sources, lab services and dependency recipe. It creates a unique
temporary directory, random project name, synthetic Git bundle and
throwaway keys. Docker receives no project checkout, tracker data, host
credentials or Docker socket as a mount. Only use a trusted checkout
and local builder. Services have no published ports. The API replicas
are plain HTTP on an internal network for this lab only.

The command exits nonzero on any failed assertion or infrastructure
error. Normal cleanup removes the generated containers, network, named
data volume and temporary directory. Docker may keep the build image
and dependency cache. For inspection add `--keep`. Use the printed
**private lab directory** as the working directory for these commands.

```bash
docker compose ps
docker compose logs --tail 20 verifier publisher
docker compose exec -T probe python -IB -m ops.github_app.probe proof
```

Keep the directory private. It contains temporary keys and seed material.
Do not post it in a PR or share a database dump. When done, run
`docker compose down --volumes` only from this generated directory
and dispose of its temporary files. Use a fresh run for a new scenario.
The scenario deliberately consumes the current approval and merges its
private branch. An idle lab does not issue new tickets for expired work.

## Service boundaries

| Service | Responsibility |
|---|---|
| db | Keep the inbox, object digests, active generation, decision outbox, send confirmations and merge receipts. Give each service a distinct login. |
| receiver | Validate the HMAC over the original request bytes, check event and subject, deduplicate a delivery and acknowledge after commit. |
| evidence | Accept writer and review inputs under separate credentials. Require the fixture's independent pins. Encrypt immutable objects before advancing the active pointer. |
| verifier | Read the archive, materialise private inputs, clone a disposable Git bundle and evaluate the actual `workflow_step` and `GitHubVerifier.verify`. Sign a short-lived public verdict. |
| publisher | Validate the signed verdict and write only the independent check. Reconcile a lost response by reading the forge before another POST. |
| gate | Check the scoped Ed25519 verdict against the current generation and publish the simulated ordinary Gate result. |
| integration | Call `GitHubVerifier.complete` with fresh HTTP reads of all nine checks. Sign a separate merge permit and recover a lost Git acknowledgement. |
| forge | Emulate the narrow GitHub API and check issuers. Check the permit and revocation state. Compare the candidate and base refs and record the signed receipt in one Git transaction. |
| probe | Play the synthetic clients and failure controller. Read aggregate counters. This test-only role deliberately holds the simulation inputs and cannot issue a real check. |

The orchestration process owns a disposable writer and in-memory tracker.
Before completing this item, it independently checks the actual Git ref,
signed Git marker and expected App receipt. It retries the coordinator
request and requires exactly one `WORK COMPLETE` marker. No application
service can change the real Beads store.

## Expected failures and recovery

- A forged signature, installation mismatch, conflicting delivery ID,
  unauthorised check write or changed approved input cannot create a decision.
- The receiver cannot acknowledge a new delivery while PostgreSQL is down.
  Redelivery after recovery makes progress. A stopped publisher leaves a
  durable decision. Dropping its reply after the check was stored does
  not create a second success.
- A revoked generation blocks the Gate and integration even while the old
  green result is visible. Reapproval requires a higher generation. An old
  ticket fails at the same commit. Tickets last 120 seconds. On expiry
  revoke and issue a new generation rather than extending the old proof.
- A wrong issuer, changed base, skipped required job or ambiguous PR
  association fails before attempting a merge. A concurrent Git head
  change reaches the ref transaction and fails there. A corrupt evidence
  archive or unavailable forge blocks progress.
- A matching head without a Git receipt cannot establish a previous merge.
  A lost response after a real ref transaction recovers from its signed
  marker. Recreating the services preserves both databases. The probe
  first checks restored refs before injecting a second recovery fault.

## Limits

The private fixture uses pre-authorised evidence, generated keys, one
serialisation lock, a file archive and a single PostgreSQL node. The
existing verifier checks real obligations, but the test jobs and review
identities are simulated. The signed ticket consumer is a lab adapter.
It does not replace the ordinary CLI Gate. Local ref transactions do not
prove that GitHub can fence competing writers. The drill tests safe
refusal and restart, not high availability, production disaster recovery,
external key custody or GitHub installation authentication. None of the
test keys, fault controls or simulated approvals belongs in a hosted service.
