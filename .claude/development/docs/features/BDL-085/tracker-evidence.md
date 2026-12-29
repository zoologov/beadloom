# BDL-085 — Tracker experiments

Measured 2026-12-16 on Darwin arm64, Beadloom checkout `2f71bfa4`, Beads
1.0.4 (`ce242a879`), embedded backend. These are isolated CLI observations.
The [RFC](RFC.md) describes the additional guarantees Beadloom would supply.

## Setup

Use three throwaway Git repositories with a private temporary HOME. Clear inherited
tracker overrides. Run each command against the named fixture. In the first repository
initialise Beads with `bd init --sandbox --skip-hooks --skip-agents --non-interactive -p shop`.
Use `--sandbox` throughout and always read actual IDs from the response.

Build one `bd create --graph` input with keys dev, test, review and writer. Use
the following node shape for each role, replacing dev in the key, title, metadata
and external reference. Give the graph three blocking edges, test → dev, review →
test and writer → review. A source waits for the destination.

```json
{
  "key": "dev",
  "type": "task",
  "title": "[ORD-17] dev [operation-42/dev]",
  "description": "work: ORD-17",
  "notes": "refs: shop-order",
  "metadata": {"task_key": "ORD-17", "role": "dev"},
  "external_ref": "work/ORD-17/dev"
}
```

The title marker above counts duplicates in the experiment. Recovery uses a
unique operation marker in metadata in the follow-up below. The current
`PlannedBead` serializer does not emit these fields. The probe passed JSON directly
to the installed tracker.

## Results

| Probe | Observation |
|---|---|
| Submit the graph twice and run `bd list --all --limit 0 --json` | Both calls exited 0. Eight distinct IDs and two instances of the Dev title marker. |
| Read the first Dev assignment with `bd show ID --json` | Title, description and metadata present. Notes and external reference absent. |
| Claim the first Dev assignment as A, repeat as A, then try as B | Exit codes 0, 0, 1. The assignee stayed A. |
| Reassign with `bd update ID --assignee dev-B --actor dev-A --set-metadata work=ORD-17` | Exit 0. Status remained in progress. Both original metadata keys and the new key were present. |
| Add the same checkpoint comment twice as the prior owner | Both succeeded. The tracker returned two identical comments. |
| Launch two simultaneous `bd update ID --claim --status in_progress` processes with distinct actors against the second Dev assignment | One call exited 0 and one exited 1. Read-back identified the winner. This is one observed race. |
| Claim the first Review task while its Test dependency was open | The claim succeeded. The coordinator must verify readiness itself. |
| Export all eight tasks, import the same JSONL into two fresh trackers using `bd init --from-jsonl` and claim the same unassigned Writer ID separately | Both calls exited 0. Each import reported a different local assignee for that ID. Both retained the metadata of all eight records. |
| Create a third batch in the original fixture, then claim, close and reopen its Dev assignment | The reopened task was open with its old assignee, start timestamp and metadata intact. |

## Recovery by metadata

We submitted a separate four-role graph with no marker in the titles. The Dev
node's metadata and description had the following shape.

```json
{
  "metadata": {
    "beadloom_project": "shop",
    "beadloom_item": "ORD-19",
    "beadloom_role": "dev",
    "beadloom_operation": "txn-085-case",
    "beadloom_format": "1"
  },
  "description": "epic: ORD-19\nrefs: shop-order, shop-stock"
}
```

The graph parser rejected the integer `1` in the metadata map. With the string
`"1"`, the probe ignored the returned IDs during lookup and searched the full
list for the operation token. It read each matching assignment with `bd show`,
compared the five markers, resolved both refs using the existing declaration
parser and checked all three blocking edges by allocated endpoint ID.

The four recovered IDs matched the original response. We closed Dev and repeated
the lookup. The result still contained exactly the same four IDs and three edges.
This tests read-back after a successful creation. A process killed during the
tracker write still requires a separate failure-injection test.

## Recovery with two Dev assignments

On 2026-12-16 a fresh Beads 1.0.4 fixture used one feature parent and five
children. It added a sixth string field, `beadloom_assignment`, to distinguish
`dev-search` and `dev-orders`. Both have role `dev`. Test depended on both,
Review on Test and Tech Writer on Review. The five logical keys recovered five
IDs for four roles. The probe checked all six metadata values per child, its
parent and the four dependency edges against the allocation response.

Among the five children `bd ready --limit 0` returned both Dev tasks initially,
only `dev-orders` after closing `dev-search`, then only Test after closing
`dev-orders`. Full-list lookup retained all five IDs after each change.
This tests child recovery. Recovery of a partially created parent and dispatch
inside a native client remain unverified.

These measurements cover local replicas and command outcomes. They do not establish
distributed mutual exclusion, authenticated identity, graph-creation atomicity or
exactly-once comment delivery. No native client or production tracker was used.

## Implementation baseline

On 2026-12-16 at `2f71bfa4`, Python 3.13.7, Beads 1.0.4 and Beadloom
9.0.0, four fresh stdio sessions used one disposable project with the
`shop-order` graph node. None had access to a production tracker.

| Observation | Result before implementation |
|---|---|
| Create ORD-17 and claim the first assignment | Four task IDs and a BRIEF and ACTIVE pair |
| Submit a checkpoint | The response said OK. The tracker received the comment, neither document destination was confirmed and the ACTIVE bytes were unchanged. |
| Resume by the returned ID | The graph reference could not be resolved. Adding the key and reference manually restored the excerpt and the next note. The table still lacked a row. |
| Repeat creation for ORD-17 | Eight distinct assignments across two responses |
| Create ORD-18 with the tracker executable unavailable | An error and two new documents left on disk |
| Inspect the root command, four bare entries and nine template previews in an empty directory | All 14 calls exited 2 with an unknown command. No project file appeared. |

The existing MCP process tool, tracker seam and wave planning tests passed
148 cases with no live checkout contact. The missing end-to-end guarantee
therefore requires an additional cross-session check.

In another disposable tracker, the [plan](PLAN.md) mapped all 28 distinct
approved graph references to 12 child assignments. The probe verified
returned IDs, parents, titles, priorities, descriptions, metadata and 19
blocking edges. Only the discovery assignment was ready among the children.
These fixture IDs cannot be used for actual work.

## Recovering a live assignment

On 2026-12-16, BEAD-05 used disposable Git repositories with an embedded
Beads 1.0.4 tracker. The test used the locally installed development wheel,
a private temporary HOME and no native client configuration. The project
contained a three-state order example and a real failing test at a committed
revision. The host supplied fixture identity, approvals, controls and project
record confirmations. The tracker commands, private journal, Git comparisons,
documents, status rows and independent reader processes were real.

The host recovered the original graph by assignment ID. Replaying a
partial checkpoint after a lost response kept the existing assignment,
comment and document note.

## Shared workflow through CLI and MCP

On 2026-12-16 BEAD-08 tested all thirteen actions from the approved version 1
schemas. Both transport handlers used the same host, item journal, request
IDs and role checks. A successful response contains the confirmed effects
and no new write token. The installed package contained byte-identical copies
of both approved request schemas.

### Reproduction

Run these tests with the checkout's test dependencies and a local embedded
Beads installation. They create their own temporary projects.

```bash
python -m pytest -q tests/integration/services/commands/test_work_protocol.py \
  tests/integration/services/commands/test_work_actions.py \
  tests/integration/services/commands/test_work_refusals.py \
  tests/integration/services/commands/test_work_processes.py \
  tests/acceptance/steps/application/work-flow/test_work_protocol_steps.py
```

### Installed wheel and issue 540

With a disposable Git repository and embedded Beads, MCP created the
four role assignments. A CLI retry recovered the same graph. A new
session found the developer by ID, claimed the task and submitted a
checkpoint. A fresh MCP lookup recovered decision D1 and the checkpoint.
The final state had four tasks, one comment and one ACTIVE note.
Keep [issue 540](../../../BDL-UX-Issues.md) open until live verification.

## Offline conversion and recovery

BEAD-09 ran on disposable projects on 2026-12-16. The offline kit lives
in [migration](../../../../../migration/README.md) outside the runtime wheel.
The operator supplies the freeze, rule evidence, binding decisions, tracker
reader, restore verifier and control providers. The kit cannot grant itself
any of these powers. This was an installation rehearsal. The actual checkout,
its branches, credentials and production tracker were never converted.

### Reproduce the contract checks

```bash
python -m pytest -q tests/integration/application/work/test_work_migration.py \
  tests/integration/services/commands/test_neutral_installation.py \
  tests/acceptance/steps/application/work-flow/test_conversion_steps.py
```

## Acceptance and regression verification

Run the [bound ORD-17 scenario](acceptance-evidence.md#executable-checks)
and compare the approved cases with collection before changing the
client order or accepting a new release revision.

## Public distributions

Issue 552 requires the offline kit in the sdist only. The wheel contains
the runtime package and metadata. The [archive checker](../../../../../tests/release/check_distributions.py)
compares file lists, modes and bytes with the reviewed source. Check the
Git delivery separately, including unowned and untracked paths.

## Unpublished 10.0.0 candidate

Check the literal package version, CLI, metadata, graph and verifier
together. The [audit rules](../../../../../docs/domains/doc-sync/features/docs-audit/SPEC.md#restrict-an-exception-to-reviewed-text)
allow historical version references only in the reviewed passages.
Check that a new stale claim in the same file still fails.

## Documentation compared with main

The initial base comparison flagged five pairs because the CLI files
changed. The shared modules contain the graph link command and the CI
entry point. On 17 December 2026, `beadloom-sa7s.9` checked those pairs
against `2f71bfa4` using disposable CLI exercises.

| Document | What the comparison and disposable CLI runs established |
|---|---|
| [Doctor](../../../../../docs/domains/application/features/doctor/SPEC.md) | The doctor handler is unchanged. An external URL left both documentation warnings in place. Declaring the local file and reindexing cleared them. Adding a redundant `docs_absent` reason produced a warning. |
| [Reindex](../../../../../docs/domains/application/features/reindex/SPEC.md) | The handler still delegates to incremental indexing by default. Link edits affected YAML immediately. A normal reindex propagated additions and removals to `nodes.extra` and the context bundle. |
| [Graph diff](../../../../../docs/domains/graph/features/graph-diff/SPEC.md) | The diff handler is unchanged. With a tracker link as the only edit, `diff --since HEAD --json` exited 0 with empty node and edge lists. A summary edit gave a changed node and exit 1. |
| [Context Oracle](../../../../../docs/domains/context-oracle/README.md) | `ctx` still reads indexed links. Lint passed on the fixture while a declared workflow without its host channel reported `ERROR`. The context bundle cannot grant approval. |
| [Graph](../../../../../docs/domains/graph/README.md) | Export and federation handlers are unchanged. A valid export passed the `federate` step with and without a work declaration. Removing `--hub` removed that step while the missing workflow channel still blocked the run. |

After reindexing, the Git comparison exited 0 with 916 fresh pairs.
Compared every `(ref_id, doc_path, code_path)` identity before and after.
All remained present and exactly the five audited verdicts changed. The
stored check separately reported 916 fresh pairs and four incomplete
section rows. No sync baseline was manually attested. Repeat this
comparison on the delivery revision against its actual PR base.


## Configuration repair advice

Issue 554 reproduced a suggestion to run the retired setup command on
an incomplete declaration or a leftover manifest. The Gate must block
both and recommend manual repair or recovery through the original vault.

## Malformed flow YAML

The [shared reader](../../../../../docs/domains/onboarding/features/flow-config/SPEC.md#reading-the-shared-file)
now separates file access and YAML parsing from validation of individual
sections. Six of 23 focused checks failed on the previous reader. The
expanded set of 25 passed after the repair. The
[CLI scenarios](../../../../../tests/acceptance/onboarding/config-check/malformed_flow.feature)
check the original bytes, protection against legacy writes, safe
diagnostics and recovery on valid input. The decode ledger test identified
three obsolete exclusions after the changes to the composition reader,
guards and flow signature. Removed those entries and reran the test.

Later tests also covered the document root reader, scalar construction,
serialization, invalid declarations, malformed tagged mappings and
numeric overflow. Check refusal before reservation or guidance writes.
Repeat both installation checks on the reviewed release revision.
