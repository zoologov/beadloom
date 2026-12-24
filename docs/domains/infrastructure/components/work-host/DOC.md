# Work host

## Workflow conversion

Journal schema 2 records the approved conversion digest and a hash of the
ordered input payloads when the host creates the authority. Ordinary opens
of an imported journal require the committed publication record and an
active operator-owned state matching the project, epoch, digest and format.
The host keeps the original authority fenced throughout the switch.

Only `Journal.stage_conversion` can resume an import in the staged phase.
It verifies every committed payload, request and receipt, then publishes
the missing entries in order. Interruption on either side of the final
publication commit leaves normal requests blocked until verification succeeds.
An unexpected entry or a different payload stops recovery. A restored
installation cannot use the retired journal.

**Source:** `src/beadloom/infrastructure/work_host/`

## Journal evidence for integration

Under the exclusive writer lock, `Operations.seal` reads the item,
shared project records and any imported publication. It checks ordered
request versions and confirmed effects before committing their digests
to one `JournalSeal`. A missing receipt, a gap in the sequence or a
pending effect prevents publication. The seal contains counts, versions
and a digest. SQLite, operation tokens and tracker comments remain
private. The verifier checks the writer's signed checkpoint against a
separate source of approved commitments and a current generation.

After protected integration the approved prefix and the final operation
need separate checks. `Operations.verify_prefix` verifies the sealed
history before completion. The [workflow coordinator](../../../application/components/work-flow/DOC.md#completion-after-a-squash)
checks the final operation and its current tracker evidence. Keep the
original binding on restart. A corrupt final receipt cannot be justified
by a valid earlier seal.

## Overview

The operator controls the local engine, its image and the credentials for
reading branch protection. The [work flow](../../../application/components/work-flow/DOC.md)
evaluates the returned facts. Ordinary project files never select a provider.

## Git files

`tree.provision` requires an existing private, empty workspace outside the
project. It reads exact regular blobs with Git plumbing, using an immutable
commit and explicit filenames. It does not check out a branch, run filters,
copy uncommitted files or mount Git metadata. The host must authorise the
entire input set and keep sensitive files out of it.

`tree.seal` runs after the worker has stopped. It checks the complete file
set, Git executable bit and deletions against approved outputs. It rejects
unexpected files, links, special files, conflicting path spellings and
protected metadata. The result holds immutable bytes and a SHA-256 digest
over their manifest, base revision and changes. The in-memory reader allows
up to 4,096 regular files and 64 MiB of content. It never applies a proposal.

### Verification at hand-off

`tree.verified_diff` resolves exact Git objects and checks ancestry from the
approved base through the last candidate. It measures both the complete diff
and the latest change with rename detection disabled. Both sides of a move,
deletions and added files must stay in scope. The reader rejects unexpected
file types and local overlap, including staged edits, without changing the
checkout. A path in another clone cannot establish that a candidate exists.

## Container boundary

`docker.Docker` uses an absolute operator-selected executable, a local Unix
socket and an already present image pinned by ID. The initial implementation
requires a trusted minimal image with a POSIX shell, sleep, id, cat, mktemp
and rm. It runs with the non-root host UID and GID. No network, inherited
Docker configuration, privileged mode, added capabilities, automatic restart,
shared PID namespace or additional host mounts are requested. A temporary
filesystem is available for scratch use. The only host bind is the private
workspace. It is read-only for inspection jobs.

The backend inspects actual container settings before starting it. Before it
receives any project files, it exercises termination, observes the stopped
namespace, restarts the trusted image and checks the worker, child and
candidate commands. `boundary.Boundary` carries the resulting observations.
A successful check is specific to that instance. The host must trust the
local daemon and the pinned image independently. Resource limits on the
container do not limit the size of writes on the host filesystem. Provide
a bounded scratch area for untrusted jobs.

The runtime tracks its own randomly labelled container by full ID. Retirement
checks the label, removes only the matching container and verifies absence.
Failure leaves the assignment fenced for operator recovery. The host retains
the private workspace. The runtime never cleans a developer's checkout or
an unrelated container.

See the Docker documentation for [runtime options](https://docs.docker.com/reference/cli/docker/container/run/)
and [container termination](https://docs.docker.com/reference/cli/docker/container/kill/).

## Read-only forge transport

`github.GitHubApi` uses a host-owned absolute path to the GitHub CLI. It
reads repository identity, branches, protection, individual pull requests,
Actions runs, jobs for one attempt and check runs for one commit on
github.com. Only the fixed GET routes are available outside the checkout.
The first-page limit is 100. Incomplete responses block acceptance.
No credential or raw API
response is forwarded to the worker. The application checks repository,
target revision, rules and the expected issuer. A missing or invalid reply
cannot be used for admission.

`tree.verify_inputs` compares the actual checkout with a fixed revision,
checks local policy inputs and reads the approved CI definitions from Git
blobs. It requires the operator's digests and rejects a different head,
symlinks, overlapping edits or a missing Git directory. It never runs a
submitted workflow. Use a fresh clone controlled by the verifier.

## Private operation journal

`journal.Journal.initialise` explicitly provisions a new private directory
outside the project and worker roots. Its SQLite database and host lock are
owned by the current account. This version requires a local POSIX filesystem
and advisory locking. Opening an absent, permissively shared, linked or
wrong-epoch database fails. A fresh index cannot create an empty replacement.

Use `Journal.locked()` around a bounded operation. The nonblocking exclusive
host lock serialises coordinators. The journal holds a SQLite transaction only
while writing local records. It checks the project and authority epoch before
returning the operation interface.

- `publish` commits a journal-only decision, item version and receipt together.
- `reserve` records the principal, canonical intent, expected version, operation
  token and ordered destinations before external writes. A pending item
  prevents another request from proceeding.
- `recover` asks a trusted observer to check each destination against the token.
  Only a positive `ABSENT` result allows a write. The observer must first rule
  out any previous writer that could still finish. A missing response is
  ambiguous and stops progress. The routine reads a destination again after
  writing, checks fresh permission and records the evidence. Disappearing or
  conflicting confirmed effects require reconciliation.
- `commit` requires all evidence, fresh authorisation and the original version.
  A callback must check actual authority and stage prerequisites. Keep operator
  credentials and transient tickets outside journal payloads.

The projection writer uses `Operations.recorded` to recover a reservation
by request ID, item key and writer identity. An operation also identifies
its journal so the host can reject a lock from a different authority.

The lock cannot arbitrate independent copies of the database. Restore the
tracker, journal and evidence together with the old authority fenced.
The host must handle enrolment and recovery explicitly.

`current_commit` resolves the immutable Git HEAD through the same isolated
Git plumbing used by `verified_diff` before candidate acceptance.

## Local request channel

`channel.py` exchanges bounded length-prefixed JSON over a connected Unix
socket supplied by the launcher. Each process receives a descriptor for its
own session. There is no address to discover in the checkout. The host checks
the workspace and authenticated binding before invoking the shared workflow.

Before sending a request, the client checks the duplicated socket for read
readiness without waiting. Pending bytes or end of stream cause it to refuse
the request before dispatch. The system selector supports duplicates numbered
1024 and above on Linux and macOS.

Each call carries a fresh exchange ID outside the workflow request. The
host echoes it with the response. A timeout, incomplete frame or mismatched
reply shuts down the stream for all copies of the descriptor. A broken
connection cannot switch to a local writer. After a lost reply, reconnect
through the launcher and inspect the request ID before retrying.

## Testing

The integration tests under `tests/integration/infrastructure/work_host/`
cover malformed inspection data, snapshot boundaries, path collisions,
changed modes, new files and deletions. The application tests exercise
dispatch, revocation, role restrictions and the end-to-end Docker boundary.
The journal tests also terminate a child process after an external write and
verify that a fresh session recovers only the missing effect.
The Docker tests require explicit `BEADLOOM_TEST_DOCKER`, `BEADLOOM_TEST_SOCKET`
and `BEADLOOM_TEST_IMAGE` values in the test process. These are test inputs
only. Without them, local container behaviour is unverified.
