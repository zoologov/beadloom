# Multi-agent development with Beadloom

[Русский](./multi-agent-development.ru.md)

A developer leaves a failing regression test. A second developer resumes
from a task ID, fixes the test and sends the change to review. The reviewer
finds a case they both missed. How does the next session know which fix was
rejected and which tests still count?

This walkthrough follows `ORD-17` through three Git revisions using the
unreleased workflow. A test host runs a disposable shop project. It
measures real Git revisions and program outputs. The test
supplies the tracker, permissions and protected check results. To run managed
work in your project, the operator must provide a trusted host, protected
integration and isolated workspaces. See [setup and recovery](./workflow-upgrade.md).

## Start with the assignment

If someone gives you a task ID, start here. You need access to the project
and a session authorised for your role. You can change clients without
bringing along the earlier chat.

```bash
beadloom flow --task shop-93c --json
```

With MCP, pass `{"task":"shop-93c"}` to `work_inspect`. The two interfaces
read the same assignment. In a standalone installation, try `beadloom flow`
and `beadloom flow templates` to explore the workflow. If the task read
reports `migration_required`, the project needs a verified binding. If it
returns only a preview, stop before editing.

In a managed session, verify the key, goal, role, allowed paths and revision.
Read the evidence, pending checks and next action. Use the template for an
offered action in `requests`. Give each new operation a unique `request_id`,
complete its input and send it through the corresponding entry in `commands`
or through `work_apply`. Inspect again after each operation. The
[workflow guide](./agentic-flow.md#submit-one-action) explains the request format.

## How ORD-17 starts

The shop must count every order except those with status `cancelled`. Decision
`D1` says to count two rows with the same ID separately because imports reuse
IDs. The public signature and stored data must stay unchanged. Only the order
counter and its regression test may change.

For a new item, Explore starts with the target.

```bash
beadloom flow task-init --key ORD-17 --target src/orders.py --json
beadloom flow templates --document BRIEF
```

Explore follows the impact command, checks the `shop-order` graph node,
reviews ROADMAP and Issues and asks the owner to resolve open scope
questions. The owner approves scope and then BRIEF for this task.
A feature or epic goes through PRD, RFC and a joint CONTEXT and PLAN
decision after scope approval. Only then can `create` allocate assignments.
This BRIEF specifies four. The IDs below are aliases for the example.
Use the actual IDs from the `create` receipt.

| Role | Task | Waits for |
|---|---|---|
| Dev | `shop-93c` | Ready after creation |
| Test | `shop-7nl` | Dev |
| Review | `shop-s3t` | Test |
| Tech Writer | `shop-d0g` | Review |

The coordinator inspects the item by key.

```bash
beadloom flow coordinator --key ORD-17 --json
```

Check `ready`, `active`, `blocked` and `verification_owner`.
These four tasks run in sequence. The CLI starts no subagents. A team can
schedule independent assignments concurrently if the host can isolate
each worker. Check scope overlap and shared files before dispatch. Record
what passed in an isolated workspace and who checked the combined tree.

## Revision A · Transfer a failing test

The first developer claims `shop-93c` and adds a test for three rows,
`paid 7`, `pending 7` and `cancelled 9`. The counter returns **3**.
The expected result is **2**. The full suite is pending.

The developer saves checkpoint 12 against A with the work done, D1 and
the next step to reproduce the failure. The host tracks pending checks. There are
no new issue observations, so the request includes `issues: []`. The
developer names the recipient in `offer_to` and stops editing. The host
retires the sender's workspace. The trusted writer verifies the tracker
comment, ACTIVE note and status row, ROADMAP and Issues.

The next developer opens a fresh session with the same task ID and checks
the following facts before accepting.

| Inspect | Expected at the hand-off |
|---|---|
| `key`, `tasks`, `refs`, `decisions` | ORD-17, all four task IDs, `shop-order`, D1 and its reason |
| `candidate`, `changed_paths` | The Git revision called A here, with only `tests/test_orders.py` changed in the Python example |
| `evidence`, `pending` | Regression expected 2, actual 3. Suite awaiting repair. |
| `checkpoint_number`, `offered_to`, `allowed_actions` | 12, the recipient's identity and only `accept` |

The recipient checks the actual revision and files, then completes
`requests.accept`. With the request in a private file named `accept.json`,
submit it and inspect the task again.

```bash
beadloom flow checkpoint --request - --json < accept.json
beadloom flow checkpoint --task shop-93c --json
```

Confirm that `owner` has changed, `claim_version` has advanced and
`checkpoint.author` still identifies the sender. A late checkpoint from
the old workspace returns `stale_claim`. The new owner reproduces the failure.

## Revision B · Reject a plausible fix

The second developer counts only `paid` and `pending` rows. The regression
now returns 2. Dev and Test each checkpoint their results and submit
`finish_role` against B. Test records the commands, environment, counts,
coverage and omissions. Passing this example leaves other statuses untested.

The reviewer opens `shop-s3t` under a separate identity in a clean,
read-only workspace. The reviewer sees the approved requirement, D1,
the diff and measurements. The author's progress notes, ACTIVE path and
issue narratives stay out of this view. Switching applications under an
implementer's identity cannot satisfy independent review.

One `refunded` row should count. B returns **0**. The reviewer checkpoints
and submits `review` with `request_changes`, finding `R1` and verified verdict
evidence. The coordinator uses the verdict's request ID as `review_id` in
`return_for_changes`. The original Dev task becomes ready again. Test waits
for Dev, and ORD-17 stays open.

## Revision C · Check the correction

On reopening `shop-93c`, Dev sees B, D1 and `R1` in `rework_findings`.
Dev claims the reopened assignment, excludes only `cancelled` rows and
extends the tests. Test verifies all four cases against C.

| Input | Expected and observed |
|---|---|
| `paid 7`, `pending 7`, `cancelled 9` | 2 |
| `refunded 7` | 1 |
| `cancelled 9` | 0 |
| Empty list | 0 |

The returning reviewer sees `R1` in `required_resolutions`, verifies its
resolution and approves C. The rejection of B remains in the history.
Tech Writer checks the affected documents and links. They already match C.
If documentation changes the candidate after approval, a new verification
round is required, including review.

## Finish the work item

Read the coordinator view again. The last assignment can show
`status: closed` while the whole item still shows `item_status: open`.
Check the review history, document results, project records and
`protected_checks`. The [Gate](../services/cli.md#beadloom-ci) and the
project's test suite have separate results. Check what each ran and skipped.

In the example, `complete` returns `stale_head` without the correct remote
revision and `protected_check:suite` while the suite is pending. Once all
required issuers report success on C, the authorised coordinator completes
ORD-17. Replaying the same request returns the same receipt, with one
completion and the original four task IDs. Merge and release each require
separate authorisation.

## If a session ends unexpectedly

- **Lost response.** Inspect the key or task first. For `partial`, the
  original caller resumes the offered request with the same ID and input
  and a fresh context receipt. A tracker comment alone cannot transfer work.
- **Missing patch or overlapping edits.** Preserve local work. Recover the
  exact candidate and evidence in a clean workspace before accepting.
- **Abandoned offer.** The sender or an authorised maintainer can withdraw
  it with a reason from a fresh workspace. Reinspect before making another offer.
- **No independent reviewer or missing protection.** Leave the task waiting
  and report the missing capability to the operator.

## Reproduce the example

From a Beadloom source checkout with Git and the test dependencies installed,
run the acceptance scenario. It uses both CLI and MCP in temporary projects.
It needs no editor accounts or live project conversion.

```bash
python -m pytest -q tests/acceptance/steps/application/work-flow/test_order_journey_steps.py
```

See the [CLI reference](../services/cli.md#managed-transitions),
[MCP reference](../services/mcp.md#managed-workflow),
[public API changes](./public-api.md#workflow-changes) and [workflow guide](./agentic-flow.md).
For the checks behind the example, see [testing](./testing.md),
[document kinds](./document-kinds.md) and the [architecture model](./architecture-model.md).
