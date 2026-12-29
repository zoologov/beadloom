# Supervised GitHub App trial

For the primary repository use the [operator guide](PRIMARY.md).
The following instructions describe the retired sandbox profile.

This deployment accepts only the disposable ORD-17 repository in
[events.py](events.py). The IDs, target branch, required jobs and workflow
digest are fixed. The [operating model](../../docs/guides/github-app.md)
describes the additional controls required for a production deployment.

## Trust boundaries

| Component | Input | Persistent state | GitHub authority |
|---|---|---|---|
| Edge | Public HTTPS | Static files and TLS credentials | None |
| Receiver | Signed repository webhook | Delivery ID, digest, routing fields and acknowledgement | None |
| Issuer | Separate local lease credentials | App key via systemd | Mint single-repository installation tokens |
| Worker | Durable event queue and sealed generations | Evidence, watches and audit log | Read selected resources |
| Publisher | Signed decision valid for up to 30 seconds | Per-PR generation, decision and run ID | Checks write |
| Operator | Approved ORD-17 inputs | Offline signing authority and local receipts | Separate user account for an authorised merge |

The four Python services have distinct dynamic users. They communicate
over Unix sockets with per-operation credentials. The worker checks the
socket directory, owner and peer. The shared IPC group can reach the
sockets. The service state directories are private. Host root remains
trusted. A compromise of this host can compromise the sandbox App.

## Reproduce the layout

1. Use a reviewed, isolated runtime with Python 3.12, Git, the Beadloom
   candidate and its dependencies, PyJWT and cryptography. Put the
   trusted packages under `/opt/beadloom545/lib/site` and the selected
   release under `/opt/beadloom545/releases`. Point `current` to the release
   containing `ops/github_app_vps`. Never include the PR in the import path.
2. Use `package.provision` on an isolated operator machine with a new
   private directory. Keep `operator.json` there. Install only the four
   service configurations and the test App PEM under
   `/etc/beadloom545/private` with root-only access. Install the template
   and slice under systemd. Add [issuer.conf](issuer.conf) only to the
   issuer instance. Create the dedicated `bdl545-ipc` group.
3. Keep the Nginx executable under `/opt/beadloom545/lib`. Place
   [nginx.conf](nginx.conf) and [site.conf](site.conf) under
   `/etc/beadloom545` and [https.conf](https.conf) under
   `/etc/beadloom545/edge`. Bind [edge-tls.conf](edge-tls.conf)
   only to the edge unit. Install a verified key and full chain in the
   private `tls/` directory. Serve only independently approved static
   files through `/opt/beadloom545/public`. Prepare that content separately.
   Keep the ACME webroot separate in `www/`.
4. Start issuer, receiver, publisher and worker instances and the edge.
   Verify all five units, the actual certificate, static content and rejection
   of unsigned requests before enabling the repository webhook. Use HTTPS
   verification, JSON, the receiver secret and only pull request and push
   events. Inspect failed deliveries in GitHub and request redelivery there.
5. On the operator machine, bind the reviewed base, head, certificate,
   witnesses and optional Git bundle SHA-256 to a numbered, expiring
   generation with `package.approve`. Transfer only the sealed envelope
   and optional Git bundle to `/etc/beadloom545/approved`. Verify hashes,
   then rename temporary files atomically to `<head>.bundle` and
   `<number>.sealed` in that order. The worker reads this directory.
   Only root should have write access. Never put it in the document root.

## Decision and recovery

An event schedules a fresh GitHub read. The receiver commits before
acknowledging delivery and the worker schedules before acknowledging the
queue. A PR without evidence cannot earn a success. Submit a higher
inactive generation to withdraw a decision. A restarted worker retains
the schedule, existing generations and the publisher's previous decision.
Use fresh, higher generations for subsequent approvals.

While verifying a candidate without a successful App result, the worker
may ask the issuer and publisher to each open one standby TLS connection.
Only authenticated local callers can request this. No GitHub token,
request body or publication grant is sent during preparation. Each service
can consume its own socket once within 20 seconds. Normal authorised calls
still work without it. A reset on a reused connection permits one retry
of a bodyless GET. A failed write is never replayed by the transport.

On transport errors inspect the last state in the worker registry and the
actual App run on GitHub. A publisher reconciles an ambiguous reply with
a read before another write. A prior green check may remain visible during
an outage. Only a fresh accepted receipt, unchanged base and head, and all
nine exact check sources permit the separate operator to proceed. No
service has merge authority. Preserve all three SQLite stores together
using consistent snapshots and protect the offline keys separately. After
restoring, verify generation watermarks against external operator records
before resuming. This trial does not guarantee recovery from loss of the host.

The renewal timer checks twice daily. The [renewal script](renew) uses
HTTP-01 when fewer than 30 days remain, checks the hostname, key and
chain, and restores the previous pair on a failed HTTPS probe. Inspect
renewal failures and certificate lifetime independently. A DNS-01 issue
does not validate the HTTP-01 renewal path.

For shutdown, disable the test webhook, withdraw open approvals, verify
the public checks, stop only these service instances and revoke the test
App credentials. Keep a separate copy of the audit evidence. The edge
also serves the website, so remove only the callback routes when retiring
the verifier.
