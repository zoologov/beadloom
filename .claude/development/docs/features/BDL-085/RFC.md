# RFC: BDL-085 — One task across agent environments

> **Status:** Approved
> **Created:** 2026-12-16
> **Approved:** 2026-12-16

---

## Overview

Start every client with `beadloom flow`. The command supplies the effective rules
and the next allowed step. Four commands cover planning, coordination, saving work
and templates. A task ID resumes an existing assignment. No editor registration,
client detection or native hooks are required. The optional generic MCP bridge
serves clients that cannot launch a process. It calls the same application service.

The [agent flow](agent-flow.md) specifies the [first instruction](agent-flow.md#first-contact),
[command protocols](agent-flow.md#four-entry-points) and
[three mandatory controls](agent-flow.md#what-can-be-guaranteed). The owner
confirmed all three and one full migration on 2026-12-16. The
[migration map](claude-migration.md) traces the current instructions to the
common workflow. A single cutover replaces all old workflow entry points.
Rollback restores the verified backup and original release. This design
leaves the approved PRD and current installation unchanged.

The owner also requires [ROADMAP and Issues](agent-flow.md#roadmap-and-issues)
in every project using Spec-Driven Development. Provision both with the workflow.
Reconcile them during planning, execution, hand-off and acceptance. The neutral
collection name is `Issues`. UX is one category.

The proposed first version uses **one live Beads tracker and one durable operation
journal per project**. A local deployment must separate the executor from a
trusted writer and verify independent protection of the integration target.
Separate checkouts can reach one authority through the CLI or MCP service. A disconnected
clone can inspect its snapshot. It cannot safely acquire ownership.

[Approved requirements](PRD.md) · [Behaviour](hand-off.feature) ·
[Checkpoint 12](handoff.example.json) · [Design](#proposed-solution) ·
[Interface](#api-changes) · [Decisions for review](#open-questions)

## Motivation

### Problem

The [original probe](PRD.md#problem) exposed four failures. Creation did not preserve
the information needed to resume, a successful comment hid an incomplete checkpoint,
a retry created a second DAG, and a missing tracker left documents behind.
The responsible code is split across `services/mcp_server.py`, tracker calls, document
discovery and client instructions. The current `bead_context` also chooses only the
first sorted ref and excerpts the first 2,000 characters of each of two documents.
Neither selection establishes that a decision near the end of BRIEF is visible.

On 2026-12-16 we tested Beads 1.0.4 against an isolated tracker and two independent
imports of the same export. These are measurements of that version, not promises
about other versions. See [the reproduction notes](tracker-evidence.md).

| Observed | Design consequence |
|---|---|
| Two identical four-role graph requests produced eight IDs. Metadata and description survived. Graph-node notes and external_ref were absent on read-back. | Persist a creation marker in metadata on the first write. Verify the read-back and never replay a graph blindly. |
| A numeric format marker failed to parse. Five string markers and two refs were read back for all four roles, including after Dev closed. | Encode tracker metadata as strings. Check the three edges and every binding on recovery. |
| Two claims against one tracker had one winner. A blocked role could still be claimed directly. | Recheck dependencies separately before claiming. |
| Both independent imports accepted a claim for the same ID. | Route every mutation to one verified authority. |
| Direct reassignment worked. The former owner could still comment and a repeated comment was stored twice. | Fence every managed mutation and deduplicate each effect. A tracker identity alone does not enforce the contract. |
| Reopening a closed assignment retained the old assignee. | Revalidate ownership and issue a new claim generation on rework. |

### Solution

Implement the [approved operations](PRD.md#operations-and-transitions) once. Record
intent before the first external effect, verify each result and publish a new state
version only after every required effect agrees. Keep a recoverable record of unfinished
operations. Treat checkpoint publication and acceptance as distinct events.

## Technical Context

### Constraints

- Use Python 3.10+, the existing Click CLI, stdio MCP and the current dependency direction
  `services → application → domains → infrastructure`. Only services invoke `bd`.
- Beads remains authoritative for actual assignments and dependencies. Preserve
  the four execution roles of the full route. Explore runs before the type
  decision and creates no assignment. The small route follows its approved BRIEF.
- Graph and document readers continue to work without a tracker. A full reindex cannot
  erase workflow state. A clean-room result must identify the files and environment it covered.
- Follow the [public API policy](../../../../../docs/guides/public-api.md).
  Removing published commands, MCP tools or generated files requires a major
  version with a Breaking entry. Preserve project rules and planning history.
  Resolve required hosted checks from the project. Its current eight checks
  are specific to this repository.
- Stage 1 specifies the contract. The proposed commands, storage, schema and enforcement
  behaviour are unimplemented. This document does not approve their rollout.

### Affected Areas

The implementation crosses the service, application and infrastructure boundaries.
The scope includes one portable workflow, CLI commands, the optional generic
MCP transport, application guards, protected integration and host-enforced
isolation with a separate writer. Include a one-time migration tool and retirement
of client setup, hook registrations, role adapters and previous process tools.
The migration explicitly moves the planning tree. Routine installation and
repair never migrate user data. Native shortcut generation, new editor bindings
and filesystem monitoring are outside v1.

## Axes

Implementation scope derived on 2026-12-16 at `2f71bfa4`. The twenty-two reports
below keep the tool's first four columns, seeds and unresolved counts. The last
two columns record the scope decisions for implementation. A yes
identifies a node that can own work. It does not authorise changing every function
listed under it. A no does not promise that callers need no regression tests.

The graph cannot derive future modules or all import-time registrations. In particular
the report for `services/cli.py` has no seed. Registering the flow commands in that
shell and placing the new modules in the graph are explicit additions to review
before implementation. Re-derive their scope as soon as the files exist. The TUI
assets named as unread are outside this workflow. Role adapters, native hook installation and
per-tool reach are in scope for retirement and migration verification only.
The setup report covers the commands that currently install those bindings.

<details>
<summary>Show the original ten impact reports and scope decisions</summary>

### `src/beadloom/services/mcp_server.py`

> **Derived by:** `beadloom impact src/beadloom/services/mcp_server.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `flow_signature` (effect `serialises-yaml`), `update_node_in_yaml` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 2 name-defined-more-than-once, 61 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | doc-sync | 1 — `src/beadloom/doc_sync/surface.py:199` | none | no | Use existing freshness results as evidence. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | mcp-server | 1 — `src/beadloom/services/mcp_server.py:236` | none | yes | Replace four process handlers with one guarded protocol. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | cli-commands | 1 — `src/beadloom/services/commands/setup.py:999` | none | yes | Register one flow family and retire client-specific setup commands. |
| callers | doctor | 4 — `src/beadloom/application/doctor.py:276` | none | no | Keep current validation semantics. |
| branches | mcp-server | `_compute_mtimes`: 1 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_is_index_stale`: 1 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_ensure_fresh_index`: 1 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_get_context`: 1 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_get_graph`: 0 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_list_nodes`: 0 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_sync_check`: 1 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_get_status`: 0 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_update_node`: 1 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_mark_synced`: 1 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_search`: 0 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_why`: 1 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_diff`: 1 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_lint`: 1 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_get_debt_report`: 1 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_features_dir`: 0 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_doc_skeleton`: 0 branch(es), 3 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_scaffold_docs`: 0 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_role_plan`: 0 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_create_role_dag`: 1 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_task_init`: 1 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_bd_show`: 1 branch(es), 3 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_extract_field`: 0 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_active_rules_for_node`: 1 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_doc_excerpt`: 0 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_bead_context`: 1 branch(es), 4 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_run_test_suite`: 1 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_verdict_room`: 0 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_not_run`: 0 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_not_run_reason`: 0 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_finding_owners`: 0 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_complete_bead`: 2 branch(es), 4 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_ready_beads`: 1 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_set_bead_table_status`: 0 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_append_active_note`: 0 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `handle_checkpoint`: 1 branch(es), 3 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `create_server`: 1 branch(es), 4 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_dispatch_tool`: 16 branch(es), 20 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_flatten`: 0 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_list_tools`: 0 branch(es), 1 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | mcp-server | `_call_tool`: 1 branch(es), 2 exit form(s) | none | yes | Replace four process handlers with one guarded protocol. |
| branches | doctor | `_check_symbol_drift`: 0 branch(es), 4 exit form(s), from a caller's seat | none | no | Keep current validation semantics. |
| branches | doctor | `_check_stale_sync`: 0 branch(es), 3 exit form(s), from a caller's seat | none | no | Keep current validation semantics. |
| branches | doctor | `_check_index_separator`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | Keep current validation semantics. |
| branches | doctor | `_check_source_coverage`: 1 branch(es), 4 exit form(s), from a caller's seat | none | no | Keep current validation semantics. |
| branches | cli-commands | `mcp_serve`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |

### `src/beadloom/services/bd_seam/creation.py`

> **Derived by:** `beadloom impact src/beadloom/services/bd_seam/creation.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 1 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | No node identified. Verify the registration or effect manually before implementation. |
| callers | mcp-server | 1 — `src/beadloom/services/mcp_server.py:655` | none | yes | Replace four process handlers with one guarded protocol. |
| branches | bd-seam | `plan_is_required`: 0 branch(es), 1 exit form(s), over every call | none | yes | Carry correlation metadata and verify allocated IDs and effects. |
| branches | bd-seam | `_refuse_authored_numbers`: 1 branch(es), 2 exit form(s), over every call | none | yes | Carry correlation metadata and verify allocated IDs and effects. |
| branches | bd-seam | `graph_plan`: 1 branch(es), 1 exit form(s), over every call | none | yes | Carry correlation metadata and verify allocated IDs and effects. |
| branches | bd-seam | `allocated_ids`: 1 branch(es), 2 exit form(s), over every call | none | yes | Carry correlation metadata and verify allocated IDs and effects. |
| branches | bd-seam | `created_id`: 1 branch(es), 2 exit form(s), over every call | none | yes | Carry correlation metadata and verify allocated IDs and effects. |
| branches | mcp-server | `_create_role_dag`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Replace four process handlers with one guarded protocol. |

### `src/beadloom/application/active_table/reconcile.py`

> **Derived by:** `beadloom impact src/beadloom/application/active_table/reconcile.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 1 name-defined-more-than-once, 8 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | cli-commands | 3 — `src/beadloom/services/commands/docsync.py:1375` | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | active-table | `discover_active_files`: 0 branch(es), 2 exit form(s) | none | yes | Use one resolver and one idempotent writer for managed ACTIVE tables. |
| branches | active-table | `_beads_of_epic`: 0 branch(es), 2 exit form(s) | none | yes | Use one resolver and one idempotent writer for managed ACTIVE tables. |
| branches | active-table | `_reconcile_one`: 1 branch(es), 1 exit form(s) | none | yes | Use one resolver and one idempotent writer for managed ACTIVE tables. |
| branches | active-table | `_record_beads_without_a_reconciled_row`: 0 branch(es), 1 exit form(s) | none | yes | Use one resolver and one idempotent writer for managed ACTIVE tables. |
| branches | active-table | `reconcile_active_tables`: 1 branch(es), 1 exit form(s) | none | yes | Use one resolver and one idempotent writer for managed ACTIVE tables. |
| branches | active-table | `is_inert`: 0 branch(es), 1 exit form(s) | none | yes | Use one resolver and one idempotent writer for managed ACTIVE tables. |
| branches | active-table | `unresolved_by_shape`: 0 branch(es), 1 exit form(s) | none | yes | Use one resolver and one idempotent writer for managed ACTIVE tables. |
| branches | active-table | `_number`: 0 branch(es), 1 exit form(s) | none | yes | Use one resolver and one idempotent writer for managed ACTIVE tables. |
| branches | cli-commands | `active_sync`: 4 branch(es), 1 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_has_active_table`: 0 branch(es), 2 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_active_sync_check`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |

### `src/beadloom/application/declared_scope.py`

> **Derived by:** `beadloom impact src/beadloom/application/declared_scope.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 6 name-defined-more-than-once, 19 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | agent-prime | 1 — `src/beadloom/onboarding/scanner/alias_scan.py:207` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| callers | ci-gate | 2 — `src/beadloom/application/gate.py:978` | none | yes | Check process evidence without making the Gate depend on itself. |
| callers | cli-commands | 7 — `src/beadloom/services/commands/docsync.py:115` | none | yes | Register one flow family and retire client-specific setup commands. |
| callers | config-check | 1 — `src/beadloom/onboarding/config_sync.py:356` | none | yes | Validate effective workflow, capabilities and project roots. |
| callers | document-pairs | 3 — `src/beadloom/doc_sync/document_pairs.py:410` | none | no | The paired-document comparison is unchanged. |
| callers | flow-guards | 1 — `src/beadloom/application/guards/evaluation.py:86` | none | yes | Enforce guards on managed operations, independent of editor events. |
| callers | flow-suppression | 1 — `src/beadloom/onboarding/flow_suppression.py:130` | none | no | No suppression policy changes. |
| callers | git-activity | 1 — `src/beadloom/infrastructure/git_activity.py:196` | none | no | Repository identity is independent of activity scoring. |
| callers | graph-diff | 1 — `src/beadloom/graph/diff.py:510` | none | no | Consume the diff without changing its computation. |
| callers | graph-loader | 2 — `src/beadloom/graph/loader.py:154` | none | no | No graph format change. |
| callers | review-brief | 1 — `src/beadloom/application/review_brief/reachability.py:222` | none | yes | Withhold author material and bind the current verdict to the candidate. |
| callers | rule-engine | 3 — `src/beadloom/graph/rules/scenario_coverage.py:66` | none | no | Use the existing architectural verdicts. |
| branches | declared-scope | `work_item_of_branch`: 0 branch(es), 2 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `scope_of_branch`: 1 branch(es), 6 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `scope_check`: 1 branch(es), 3 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `_key`: 0 branch(es), 1 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `_node_contexts`: 0 branch(es), 1 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `_target_nodes`: 0 branch(es), 1 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `work_item_axes`: 1 branch(es), 2 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `_blocks`: 0 branch(es), 2 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `_section_of`: 1 branch(es), 2 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `_undecided`: 0 branch(es), 2 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `_unattributed`: 0 branch(es), 2 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `checked`: 0 branch(es), 1 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | declared-scope | `describe`: 0 branch(es), 2 exit form(s) | none | yes | Resolve the recorded item before branch inference. |
| branches | ci-gate | `_step_scope_check`: 1 branch(es), 3 exit form(s), from a caller's seat | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_config_check`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | flow-guards | `evaluate_guard`: 1 branch(es), 7 exit form(s), from a caller's seat | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | review-brief | `work_item_documents_channel`: 1 branch(es), 5 exit form(s), from a caller's seat | none | yes | Withhold author material and bind the current verdict to the candidate. |
| branches | document-pairs | `_row_count_findings`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | The paired-document comparison is unchanged. |
| branches | document-pairs | `_kind_findings`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | The paired-document comparison is unchanged. |
| branches | document-pairs | `_unpaired`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | The paired-document comparison is unchanged. |
| branches | graph-diff | `_render_duplicates`: 0 branch(es), 0 exit form(s), from a caller's seat | none | no | Consume the diff without changing its computation. |
| branches | graph-loader | `load_graph`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No graph format change. |
| branches | graph-loader | `describe`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | No graph format change. |
| branches | graph-loader | `describe`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | No graph format change. |
| branches | rule-engine | `_matcher_description`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | Use the existing architectural verdicts. |
| branches | rule-engine | `_node_leg`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | Use the existing architectural verdicts. |
| branches | rule-engine | `_liveness`: 0 branch(es), 6 exit form(s), from a caller's seat | none | no | Use the existing architectural verdicts. |
| branches | git-activity | `activity_history_note`: 0 branch(es), 3 exit form(s), from a caller's seat | none | no | Repository identity is independent of activity scoring. |
| branches | config-check | `_claude_md_body_drift`: 1 branch(es), 4 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | flow-suppression | `render_suppression_notice`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | No suppression policy changes. |
| branches | agent-prime | `_object_entries`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | Remove client discovery and bootstrap only the common workflow. |
| branches | cli-commands | `sync_check`: 6 branch(es), 2 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_surface_lines`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `scope_check`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_render_brief`: 0 branch(es), 0 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_claude_comparison`: 1 branch(es), 0 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_emit_filter`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `waves`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |

### `src/beadloom/application/work_item_routing.py`

> **Derived by:** `beadloom impact src/beadloom/application/work_item_routing.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 1 name-defined-more-than-once, 8 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | cli-commands | 1 — `src/beadloom/services/commands/waves.py:434` | none | yes | Register one flow family and retire client-specific setup commands. |
| callers | planning-report | 1 — `src/beadloom/application/planning_report.py:136` | none | no | Preserve the reporting format. |
| branches | work-item-routing | `_flow_label`: 0 branch(es), 3 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `_label`: 0 branch(es), 1 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `_routing_tables`: 0 branch(es), 1 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `_routes_in`: 0 branch(es), 2 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `_explore_step`: 0 branch(es), 2 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `read_routing`: 0 branch(es), 1 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `task_init_routing`: 1 branch(es), 2 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `flow_of`: 0 branch(es), 2 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `simplified_kinds`: 0 branch(es), 1 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `full_kinds`: 0 branch(es), 1 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `shared_kinds`: 0 branch(es), 2 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `explore_precedes_the_decision`: 0 branch(es), 2 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | work-item-routing | `_kinds_unique_to`: 0 branch(es), 1 exit form(s) | none | yes | Expose one typed route for each approved work-item type. |
| branches | planning-report | `planning_report`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Preserve the reporting format. |
| branches | cli-commands | `_focus_documents`: 1 branch(es), 3 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |

### `src/beadloom/application/review_brief/release.py`

> **Derived by:** `beadloom impact src/beadloom/application/review_brief/release.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 2 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | No node identified. Verify the registration or effect manually before implementation. |
| callers | cli-commands | 1 — `src/beadloom/services/commands/review_brief.py:462` | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | review-brief | `_opening_marker`: 1 branch(es), 2 exit form(s), over every call | none | yes | Withhold author material and bind the current verdict to the candidate. |
| branches | review-brief | `_verdict_note`: 1 branch(es), 2 exit form(s), over every call | none | yes | Withhold author material and bind the current verdict to the candidate. |
| branches | review-brief | `verdict_recorded`: 1 branch(es), 1 exit form(s), over every call | none | yes | Withhold author material and bind the current verdict to the candidate. |
| branches | review-brief | `_same_party`: 1 branch(es), 1 exit form(s), over every call | none | yes | Withhold author material and bind the current verdict to the candidate. |
| branches | review-brief | `release_notes`: 2 branch(es), 2 exit form(s), over every call | none | yes | Withhold author material and bind the current verdict to the candidate. |
| branches | review-brief | `_independence_note`: 2 branch(es), 3 exit form(s), over every call | none | yes | Withhold author material and bind the current verdict to the candidate. |
| branches | cli-commands | `_run_release`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |

### `src/beadloom/infrastructure/doc_roots.py`

> **Derived by:** `beadloom impact src/beadloom/infrastructure/doc_roots.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 5 name-defined-more-than-once, 1 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | cache | 1 — `src/beadloom/context_oracle/cache.py:246` | none | no | Cached graph data never grants a task claim. |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:820` | none | yes | Check process evidence without making the Gate depend on itself. |
| callers | cli-commands | 4 — `src/beadloom/services/commands/docsync.py:115` | none | yes | Register one flow family and retire client-specific setup commands. |
| callers | composed-core | 1 — `src/beadloom/onboarding/composed_core.py:63` | none | yes | Extract shared guidance and migrate project additions once. |
| callers | contracts | 2 — `src/beadloom/graph/contracts.py:218` | none | no | Federation contracts have no work-item state. |
| callers | doc-quality | 1 — `src/beadloom/doc_sync/doc_quality.py:913` | none | no | Use the current quality rules on planning documents. |
| callers | doc-shape | 2 — `src/beadloom/doc_sync/doc_shape.py:266` | none | no | Preserve the current document shapes. |
| callers | doc-spaces | 6 — `src/beadloom/application/doc_spaces.py:305` | none | no | Consume the resolved roots without changing classification. |
| callers | document-pairs | 1 — `src/beadloom/doc_sync/document_pairs.py:561` | none | no | The paired-document comparison is unchanged. |
| callers | flow-manifest | 1 — `src/beadloom/onboarding/flow_manifest.py:156` | none | yes | Verify ownership before retiring managed artifacts during conversion. |
| callers | gate-ownership | 1 — `src/beadloom/application/gate_ownership.py:478` | none | no | Preserve attribution by Git trailers. |
| callers | graph | 1 — `src/beadloom/graph/go_modules.py:185` | none | no | Existing graph semantics suffice for the work binding. |
| callers | impact | 5 — `src/beadloom/application/impact/answer.py:237` | none | no | Use the current derivation and expose its limitations. |
| callers | intent-reader | 1 — `src/beadloom/application/intent_reader.py:50` | none | no | Consume the resolved document roots. |
| callers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:34` | none | no | The work journal must survive a complete reindex. |
| callers | site-generation | 6 — `src/beadloom/application/site/landscape_map.py:152` | none | no | No site integration is required for resumption. |
| callers | sync-check | 8 — `src/beadloom/doc_sync/engine.py:503` | none | no | Do not change freshness or attestation rules. |
| callers | typed-surface | 3 — `src/beadloom/application/typed_surface.py:209` | none | no | The public typing rules are unchanged. |
| callers | watcher | 1 — `src/beadloom/application/watcher.py:30` | none | no | File watching cannot grant a write lease. |
| callers | wave-plan | 1 — `src/beadloom/application/waves/room_distribution.py:93` | none | yes | Resolve managed assignments without guessing a shared parent. |
| callers | work-item-type | 1 — `src/beadloom/doc_sync/work_item_type.py:121` | none | no | Keep the approved type vocabulary. |
| branches | doc-roots | `document_kind`: 0 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `_relative`: 0 branch(es), 2 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `_pattern_regex`: 0 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `path_matches`: 0 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `default_doc_spaces`: 0 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `_read_config`: 0 branch(es), 3 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `_docs_dir_from`: 0 branch(es), 2 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `resolve_docs_dir`: 0 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `resolve_doc_spaces`: 0 branch(es), 4 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `_with_errors`: 0 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `_from_block`: 0 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `_working_from`: 0 branch(es), 4 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `_string_list`: 0 branch(es), 3 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `space_of_kind`: 0 branch(es), 2 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `space_of`: 0 branch(es), 3 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `project_path`: 0 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `classify`: 1 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `documents_in`: 1 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-roots | `working_documents`: 1 branch(es), 1 exit form(s) | none | yes | Rebind all planning references to one root at cutover. |
| branches | doc-spaces | `read_epic_intents`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Consume the resolved roots without changing classification. |
| branches | doc-spaces | `check_spaces`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Consume the resolved roots without changing classification. |
| branches | doc-spaces | `_working_reach`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | Consume the resolved roots without changing classification. |
| branches | doc-spaces | `_outside_root_findings`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Consume the resolved roots without changing classification. |
| branches | doc-spaces | `_working_findings`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | Consume the resolved roots without changing classification. |
| branches | doc-spaces | `spaces_report`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Consume the resolved roots without changing classification. |
| branches | ci-gate | `_step_doc_spaces`: 2 branch(es), 3 exit form(s), from a caller's seat | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | gate-ownership | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | none | no | Preserve attribution by Git trailers. |
| branches | impact | `impact_of`: 1 branch(es), 3 exit form(s), from a caller's seat | none | no | Use the current derivation and expose its limitations. |
| branches | impact | `_sweep_gaps`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Use the current derivation and expose its limitations. |
| branches | impact | `_boundary_of`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Use the current derivation and expose its limitations. |
| branches | impact | `site`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Use the current derivation and expose its limitations. |
| branches | impact | `owner`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Use the current derivation and expose its limitations. |
| branches | intent-reader | `read_intent`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | Consume the resolved document roots. |
| branches | reindex | `_resolve_docs_dir`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | The work journal must survive a complete reindex. |
| branches | reindex | `index_to_be_space`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | The work journal must survive a complete reindex. |
| branches | site-generation | `_local_landscape`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | site-generation | `_group_local_contracts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | site-generation | `_legacy_contracts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | site-generation | `_contract_dict`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | site-generation | `_edges_from_contracts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | site-generation | `_destination`: 2 branch(es), 6 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | typed-surface | `_resolve`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | The public typing rules are unchanged. |
| branches | typed-surface | `_search_dirs`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | The public typing rules are unchanged. |
| branches | typed-surface | `_narrowing_keys`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | The public typing rules are unchanged. |
| branches | watcher | `watched_paths`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | File watching cannot grant a write lease. |
| branches | wave-plan | `owning_distribution`: 2 branch(es), 2 exit form(s), from a caller's seat | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | cache | `compute_bundle_mtimes`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Cached graph data never grants a task claim. |
| branches | doc-quality | `check_documents`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | Use the current quality rules on planning documents. |
| branches | doc-shape | `check_planning_sections`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | Preserve the current document shapes. |
| branches | doc-shape | `_documents_by_node_kind`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | Preserve the current document shapes. |
| branches | document-pairs | `_compare_pair`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | The paired-document comparison is unchanged. |
| branches | sync-check | `_exempt_reason`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | Do not change freshness or attestation rules. |
| branches | sync-check | `run_sync_check`: 3 branch(es), 1 exit form(s), from a caller's seat | none | no | Do not change freshness or attestation rules. |
| branches | sync-check | `check_sync_since`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Do not change freshness or attestation rules. |
| branches | sync-check | `mark_synced`: 0 branch(es), 0 exit form(s), from a caller's seat | none | no | Do not change freshness or attestation rules. |
| branches | sync-check | `attest_ref`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | Do not change freshness or attestation rules. |
| branches | sync-check | `_resolve_reference_docs_dir`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | Do not change freshness or attestation rules. |
| branches | sync-check | `_source_coverage`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | Do not change freshness or attestation rules. |
| branches | sync-check | `check_doc_coverage`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | Do not change freshness or attestation rules. |
| branches | work-item-type | `_collect`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Keep the approved type vocabulary. |
| branches | contracts | `reconcile_contracts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Federation contracts have no work-item state. |
| branches | contracts | `to_report_dict`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Federation contracts have no work-item state. |
| branches | graph | `_declarations`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Existing graph semantics suffice for the work binding. |
| branches | composed-core | `core_state`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Extract shared guidance and migrate project additions once. |
| branches | flow-manifest | `state_of`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Verify ownership before retiring managed artifacts during conversion. |
| branches | cli-commands | `sync_check`: 6 branch(es), 2 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_attest_interactively`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_graph_input`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_focus_documents`: 1 branch(es), 3 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |

### `src/beadloom/infrastructure/mcp_tools.py`

> **Derived by:** `beadloom impact src/beadloom/infrastructure/mcp_tools.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | No node identified. Verify the registration or effect manually before implementation. |
| callers | doc-generator | 1 — `src/beadloom/onboarding/doc_generator.py:157` | none | no | Use the existing inventory reader to generate the tool list. |
| branches | mcp-tools | `mcp_tool_names`: 1 branch(es), 1 exit form(s), over every call | none | yes | Retire four process registrations and publish the generic operations. |
| branches | doc-generator | `_mcp_tool_list`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | Use the existing inventory reader to generate the tool list. |

### `src/beadloom/services/cli.py`

> **Derived by:** `beadloom impact src/beadloom/services/cli.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 29 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | No node identified. Verify the registration or effect manually before implementation. |
| callers | — | no site found | — | no | No node identified. Verify the registration or effect manually before implementation. |

### `src/beadloom/application/waves/population.py`

> **Derived by:** `beadloom impact src/beadloom/application/waves/population.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 2 name-defined-more-than-once, 1 no-seed, 1 node-owns-unread-files

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | No node identified. Verify the registration or effect manually before implementation. |
| callers | cli-commands | 2 — `src/beadloom/services/commands/waves.py:215` | none | yes | Register one flow family and retire client-specific setup commands. |
| callers | tui | 1 — `src/beadloom/tui/widgets/lint_panel.py:72` | 4 — `src/beadloom/tui/styles/app.tcss` | no | The four unread UI assets are outside CLI and MCP delivery. |
| callers | wave-plan | 1 — `src/beadloom/application/waves/planner.py:312` | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `beads_under`: 2 branch(es), 1 exit form(s), over every call | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `_children`: 1 branch(es), 1 exit form(s), over every call | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `_populations`: 1 branch(es), 1 exit form(s), over every call | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `_narrowest`: 1 branch(es), 1 exit form(s), over every call | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `derive_population`: 3 branch(es), 3 exit form(s), over every call | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `ready_under`: 1 branch(es), 2 exit form(s), over every call | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `population_lines`: 3 branch(es), 1 exit form(s), over every call | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `population_findings`: 0 branch(es), 2 exit form(s), over every call | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `derived`: 0 branch(es), 1 exit form(s), over every call | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `plan_waves`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | cli-commands | `_bead_ids`: 2 branch(es), 3 exit form(s), over every call, from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_render`: 3 branch(es), 0 exit form(s), over every call, from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | tui | `render`: 6 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | The four unread UI assets are outside CLI and MCP delivery. |


</details>

<details>
<summary>Show the twelve reports for rules, commands, setup, retired bindings, hooks, Issues and the Gate</summary>

### `src/beadloom/onboarding/flow_config.py`

> **Derived by:** `beadloom impact src/beadloom/onboarding/flow_config.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 4 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | No node identified. Verify the registration or effect manually before implementation. |
| callers | agent-prime | 2 — `src/beadloom/onboarding/scanner/claude_md.py:139` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| callers | agentic-flow-setup | 2 — `src/beadloom/onboarding/agentic_flow_setup.py:255` | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| callers | cli-commands | 1 — `src/beadloom/services/commands/setup.py:334` | none | yes | Register one flow family and retire client-specific setup commands. |
| callers | config-check | 11 — `src/beadloom/onboarding/config_sync.py:244` | none | yes | Validate effective workflow, capabilities and project roots. |
| callers | doc-templates | 1 — `src/beadloom/onboarding/doc_templates.py:288` | none | yes | Use the configured document family for the templates operation. |
| callers | doctor | 1 — `src/beadloom/application/doctor.py:1063` | none | no | Keep current validation semantics. |
| callers | role-duties | 1 — `src/beadloom/onboarding/role_duties.py:466` | none | yes | Check required duties against their evidence producers. |
| callers | role-map | 1 — `src/beadloom/onboarding/role_map.py:562` | none | yes | Check the process roster without parsing client syntax. |
| branches | flow-config | `_as_str_list`: 2 branch(es), 4 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | flow-config | `_validate_subset`: 2 branch(es), 2 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | flow-config | `_validate_architecture`: 3 branch(es), 2 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | flow-config | `_validate_language`: 2 branch(es), 3 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | flow-config | `_validate_suppressions`: 3 branch(es), 4 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | flow-config | `build_flow_config`: 4 branch(es), 2 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | flow-config | `load_flow_config`: 2 branch(es), 3 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | flow-config | `load_flow_config_or_default`: 1 branch(es), 2 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | flow-config | `detect_stack`: 2 branch(es), 2 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | flow-config | `persist_flow_config`: 1 branch(es), 2 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | flow-config | `resolve_flow_config`: 2 branch(es), 2 exit form(s), over every call | none | yes | Use one workflow configuration without client selection. |
| branches | doctor | `_declared_stack`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | no | Keep current validation semantics. |
| branches | agentic-flow-setup | `_claude_md_base`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `scaffold`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | config-check | `_core_region_drifts`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `claude_md_comparison`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_claude_md_body_drift`: 3 branch(es), 4 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_declared_tools`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_agentic_flow_drifts`: 6 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_layer_gap_drifts`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_flow_config_drift`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_suppression_drifts`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_orphaned_adapter_drifts`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_adapter_states`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `refresh_composed_adapters`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | doc-templates | `doc_flow_config`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Use the configured document family for the templates operation. |
| branches | role-duties | `duty_report`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Check required duties against their evidence producers. |
| branches | role-map | `role_map_report`: 2 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Check the process roster without parsing client syntax. |
| branches | agent-prime | `_declared_flow`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Remove client discovery and bootstrap only the common workflow. |
| branches | agent-prime | `_doc_language`: 3 branch(es), 5 exit form(s), over every call, from a caller's seat | none | yes | Remove client discovery and bootstrap only the common workflow. |
| branches | cli-commands | `setup_agentic_flow`: 6 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |


### `src/beadloom/onboarding/composer.py`

> **Derived by:** `beadloom impact src/beadloom/onboarding/composer.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 3 name-defined-more-than-once, 4 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | agentic-flow-setup | 3 — `src/beadloom/onboarding/agentic_flow_setup.py:183` | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| callers | config-check | 2 — `src/beadloom/onboarding/config_sync.py:308` | none | yes | Validate effective workflow, capabilities and project roots. |
| callers | doc-shape-requirements | 1 — `src/beadloom/application/doc_shape.py:161` | none | no | Use existing checks for document shape. |
| callers | doc-templates | 2 — `src/beadloom/onboarding/doc_templates.py:100` | none | yes | Use the configured document family for the templates operation. |
| callers | review-brief | 2 — `src/beadloom/application/review_brief/reachability.py:124` | none | yes | Withhold author material and bind the current verdict to the candidate. |
| callers | role-composer | 3 — `src/beadloom/onboarding/role_composer.py:95` | none | yes | Separate role duties from model and tool headers. |
| callers | role-duties | 3 — `src/beadloom/onboarding/role_duties.py:166` | none | yes | Check required duties against their evidence producers. |
| callers | role-map | 3 — `src/beadloom/onboarding/role_map.py:175` | none | yes | Check the process roster without parsing client syntax. |
| callers | tool-reach | 2 — `src/beadloom/onboarding/tool_reach.py:237` | none | yes | Retire per-client reach checks and validate one common installation. |
| callers | work-item-routing | 1 — `src/beadloom/application/work_item_routing.py:299` | none | yes | Expose one typed route for each approved work-item type. |
| branches | flow-composer | `templates_dir`: 1 branch(es), 1 exit form(s) | none | yes | Resolve the common policy for the command engine. |
| branches | flow-composer | `_artifact_kinds`: 1 branch(es), 1 exit form(s) | none | yes | Resolve the common policy for the command engine. |
| branches | flow-composer | `_read_layer`: 0 branch(es), 3 exit form(s) | none | yes | Resolve the common policy for the command engine. |
| branches | flow-composer | `project_fragment_path`: 0 branch(es), 1 exit form(s) | none | yes | Resolve the common policy for the command engine. |
| branches | flow-composer | `_project_layer`: 0 branch(es), 2 exit form(s) | none | yes | Resolve the common policy for the command engine. |
| branches | flow-composer | `_project_layer_label`: 0 branch(es), 1 exit form(s) | none | yes | Resolve the common policy for the command engine. |
| branches | flow-composer | `compose`: 1 branch(es), 2 exit form(s) | none | yes | Resolve the common policy for the command engine. |
| branches | flow-composer | `text`: 0 branch(es), 1 exit form(s) | none | yes | Resolve the common policy for the command engine. |
| branches | doc-shape-requirements | `_composed_templates`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | Use existing checks for document shape. |
| branches | review-brief | `_command_names`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Withhold author material and bind the current verdict to the candidate. |
| branches | review-brief | `_composed_prompts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Withhold author material and bind the current verdict to the candidate. |
| branches | work-item-routing | `task_init_routing`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Expose one typed route for each approved work-item type. |
| branches | agentic-flow-setup | `templates_root`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `composed_command`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `composed_claude_md`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | config-check | `_comparison`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_project_layer_drift`: 0 branch(es), 2 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | doc-templates | `doc_template`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Use the configured document family for the templates operation. |
| branches | doc-templates | `planning_skeletons`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Use the configured document family for the templates operation. |
| branches | role-composer | `roles_templates_root`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Separate role duties from model and tool headers. |
| branches | role-composer | `compose_role`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Separate role duties from model and tool headers. |
| branches | role-composer | `compose_all_roles`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Separate role duties from model and tool headers. |
| branches | role-duties | `_fragment_label`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Check required duties against their evidence producers. |
| branches | role-duties | `_compose_all`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Check required duties against their evidence producers. |
| branches | role-duties | `_marked_files`: 2 branch(es), 0 exit form(s), from a caller's seat | none | yes | Check required duties against their evidence producers. |
| branches | role-map | `_claude_map`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Check the process roster without parsing client syntax. |
| branches | role-map | `_cursor_map`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Check the process roster without parsing client syntax. |
| branches | role-map | `_fragment_label`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Check the process roster without parsing client syntax. |
| branches | tool-reach | `_display`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `_layers_read`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Retire per-client reach checks and validate one common installation. |


### `src/beadloom/onboarding/role_adapters.py`

> **Derived by:** `beadloom impact src/beadloom/onboarding/role_adapters.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 4 name-defined-more-than-once, 6 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | agentic-flow-setup | 2 — `src/beadloom/onboarding/agentic_flow_setup.py:294` | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| callers | ai-techwriter-setup | 5 — `src/beadloom/onboarding/ai_techwriter_setup.py:68` | none | no | The optional remote publisher stays disabled in this repository. |
| callers | cli-commands | 1 — `src/beadloom/services/commands/setup.py:334` | none | yes | Register one flow family and retire client-specific setup commands. |
| callers | config-check | 2 — `src/beadloom/onboarding/config_sync.py:1173` | none | yes | Validate effective workflow, capabilities and project roots. |
| callers | site-generation | 1 — `src/beadloom/application/site/generate.py:532` | none | no | No site integration is required for resumption. |
| branches | role-adapters | `_write`: 0 branch(es), 0 exit form(s) | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| branches | role-adapters | `generate_adapters`: 1 branch(es), 1 exit form(s) | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| branches | role-adapters | `orphaned_adapters`: 0 branch(es), 1 exit form(s) | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| branches | role-adapters | `_diverged`: 0 branch(es), 2 exit form(s) | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| branches | role-adapters | `why`: 0 branch(es), 2 exit form(s) | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| branches | role-adapters | `remediation`: 0 branch(es), 1 exit form(s) | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| branches | site-generation | `generate_site`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | agentic-flow-setup | `_scaffold_composed`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_scaffold_core`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | ai-techwriter-setup | `_scaffold_github`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | ai-techwriter-setup | `_scaffold_gitlab`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | ai-techwriter-setup | `_scaffold_guide`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | ai-techwriter-setup | `_scaffold_recipe`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | ai-techwriter-setup | `_scaffold_provision_runner`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | config-check | `_orphaned_adapter_drifts`: 0 branch(es), 2 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `refresh_composed_adapters`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | cli-commands | `setup_agentic_flow`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |


### `src/beadloom/onboarding/agentic_flow_setup.py`

> **Derived by:** `beadloom impact src/beadloom/onboarding/agentic_flow_setup.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `persist_flow_config` (effect `serialises-yaml`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 4 name-defined-more-than-once, 29 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | agentic-flow-setup | 1 — `src/beadloom/onboarding/agentic_flow_setup.py:432` | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | ai-techwriter-setup | 6 — `src/beadloom/onboarding/ai_techwriter_setup.py:54` | none | no | The optional remote publisher stays disabled in this repository. |
| callers | bd-seam | 1 — `src/beadloom/services/bd_seam/population.py:115` | none | yes | Carry correlation metadata and verify allocated IDs and effects. |
| callers | cli-commands | 2 — `src/beadloom/services/commands/setup.py:265` | none | yes | Register one flow family and retire client-specific setup commands. |
| callers | config-check | 5 — `src/beadloom/onboarding/config_sync.py:356` | none | yes | Validate effective workflow, capabilities and project roots. |
| callers | role-adapters | 1 — `src/beadloom/onboarding/role_adapters.py:76` | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| callers | site-generation | 1 — `src/beadloom/application/site/generate.py:532` | none | no | No site integration is required for resumption. |
| branches | agentic-flow-setup | `templates_root`: 1 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_write`: 0 branch(es), 0 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `composed_command`: 1 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `composed_claude_md`: 1 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `cursor_rules`: 1 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_claude_md_base`: 1 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_hand_edit_note`: 0 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_unverified_note`: 0 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_scaffold_composed`: 1 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `orphaned_flow_files`: 0 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_scaffold_core`: 1 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_scaffold_claude_md`: 1 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `scaffold`: 2 branch(es), 1 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_scaffold_cursor_rules`: 1 branch(es), 2 exit form(s) | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | site-generation | `generate_site`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | ai-techwriter-setup | `_read_asset`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | ai-techwriter-setup | `_scaffold_github`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | ai-techwriter-setup | `_scaffold_gitlab`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | ai-techwriter-setup | `_scaffold_guide`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | ai-techwriter-setup | `_scaffold_recipe`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | ai-techwriter-setup | `_scaffold_provision_runner`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | The optional remote publisher stays disabled in this repository. |
| branches | config-check | `_claude_md_body_drift`: 1 branch(es), 4 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_agentic_flow_drifts`: 3 branch(es), 2 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_cursor_rule_drifts`: 2 branch(es), 1 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_composed_corpus`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `refresh_agentic_flow_files`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | role-adapters | `generate_adapters`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| branches | bd-seam | `shipped_templates`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Carry correlation metadata and verify allocated IDs and effects. |
| branches | cli-commands | `setup_ai_techwriter`: 1 branch(es), 0 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `setup_agentic_flow`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |


### `src/beadloom/onboarding/tool_reach.py`

> **Derived by:** `beadloom impact src/beadloom/onboarding/tool_reach.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 5 name-defined-more-than-once, 1 node-owns-unread-files, 7 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | agentic-flow-setup | 3 — `src/beadloom/onboarding/agentic_flow_setup.py:226` | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| callers | composed-core | 1 — `src/beadloom/onboarding/composed_core.py:53` | none | yes | Extract shared guidance and migrate project additions once. |
| callers | config-check | 4 — `src/beadloom/onboarding/config_sync.py:613` | none | yes | Validate effective workflow, capabilities and project roots. |
| callers | document-pairs | 2 — `src/beadloom/doc_sync/document_pairs.py:428` | none | no | The paired-document comparison is unchanged. |
| callers | project-name | 1 — `src/beadloom/onboarding/project_name.py:75` | none | no | A display name does not bind the work authority. |
| callers | role-map | 1 — `src/beadloom/onboarding/role_map.py:192` | none | yes | Check the process roster without parsing client syntax. |
| callers | tui | 1 — `src/beadloom/tui/widgets/activity.py:95` | 4 — `src/beadloom/tui/styles/app.tcss` | no | The four unread UI assets are outside CLI and MCP delivery. |
| branches | tool-reach | `cursor_core_rule_relpath`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `cursor_command_rule_relpath`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `cursor_core_description`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `cursor_command_description`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `cursor_rule_text`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `rule_body`: 0 branch(es), 2 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `tool_targets`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `_rank`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `_describe`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `_display`: 1 branch(es), 2 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `_layers_read`: 1 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `layer_gaps`: 1 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `file`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `why`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | tool-reach | `remediation`: 0 branch(es), 1 exit form(s) | none | yes | Retire per-client reach checks and validate one common installation. |
| branches | document-pairs | `_kind_findings`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | The paired-document comparison is unchanged. |
| branches | document-pairs | `_unpaired`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | The paired-document comparison is unchanged. |
| branches | agentic-flow-setup | `cursor_rules`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `orphaned_flow_files`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_scaffold_cursor_rules`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | composed-core | `core_carriers`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | Extract shared guidance and migrate project additions once. |
| branches | config-check | `_canonical_flow_files`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_cursor_rule_drifts`: 2 branch(es), 1 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_layer_gap_drifts`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_fix_surface`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | project-name | `composition_project_name`: 1 branch(es), 4 exit form(s), from a caller's seat | none | no | A display name does not bind the work authority. |
| branches | role-map | `_cursor_map`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Check the process roster without parsing client syntax. |
| branches | tui | `render`: 0 branch(es), 1 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | The four unread UI assets are outside CLI and MCP delivery. |


### `src/beadloom/onboarding/guard_hooks.py`

> **Derived by:** `beadloom impact src/beadloom/onboarding/guard_hooks.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | No node identified. Verify the registration or effect manually before implementation. |
| callers | cli-commands | 1 — `src/beadloom/services/commands/setup.py:334` | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | guard-hooks | `hook_command`: 1 branch(es), 1 exit form(s), over every call | none | yes | Retire editor hook installation and verify managed binding removal. |
| branches | guard-hooks | `_write_script`: 1 branch(es), 1 exit form(s), over every call | none | yes | Retire editor hook installation and verify managed binding removal. |
| branches | guard-hooks | `_load_settings`: 1 branch(es), 3 exit form(s), over every call | none | yes | Retire editor hook installation and verify managed binding removal. |
| branches | guard-hooks | `_existing_commands`: 2 branch(es), 1 exit form(s), over every call | none | yes | Retire editor hook installation and verify managed binding removal. |
| branches | guard-hooks | `_register`: 4 branch(es), 2 exit form(s), over every call | none | yes | Retire editor hook installation and verify managed binding removal. |
| branches | guard-hooks | `scaffold_guard_hooks`: 3 branch(es), 1 exit form(s), over every call | none | yes | Retire editor hook installation and verify managed binding removal. |
| branches | cli-commands | `setup_agentic_flow`: 6 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |


### `src/beadloom/application/guards/hook_payload.py`

> **Derived by:** `beadloom impact src/beadloom/application/guards/hook_payload.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 2 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | No node identified. Verify the registration or effect manually before implementation. |
| callers | flow-guards | 3 — `src/beadloom/application/guards/contract.py:131` | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `_claude_code_context`: 3 branch(es), 1 exit form(s), over every call | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `shell_command_context`: 1 branch(es), 2 exit form(s), over every call | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `_bounded`: 1 branch(es), 1 exit form(s), over every call | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `shell_edit_from_context`: 1 branch(es), 2 exit form(s), over every call | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `context_from_hook_payload`: 3 branch(es), 4 exit form(s), over every call | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `shell_edit`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `_context`: 1 branch(es), 3 exit form(s), over every call, from a caller's seat | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `_parse_context`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Enforce guards on managed operations, independent of editor events. |


### `src/beadloom/application/gate.py`

> **Derived by:** `beadloom impact src/beadloom/application/gate.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `flow_signature` (effect `serialises-yaml`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 11 dynamic-dispatch, 4 name-defined-more-than-once, 84 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | doc-sync | 1 — `src/beadloom/doc_sync/surface.py:199` | none | no | Use existing freshness results as evidence. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | agent-prime | 2 — `src/beadloom/onboarding/scanner/jvm_layout.py:411` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| callers | axes-section | 1 — `src/beadloom/doc_sync/axes_section.py:364` | none | no | Read the existing derived scope without changing the table parser. |
| callers | cli-commands | 3 — `src/beadloom/services/commands/federation.py:518` | none | yes | Register one flow family and retire client-specific setup commands. |
| callers | flow-guards | 4 — `src/beadloom/application/guards/checks/bead_claimed.py:48` | none | yes | Enforce guards on managed operations, independent of editor events. |
| callers | mcp-server | 1 — `src/beadloom/services/mcp_server.py:965` | none | yes | Replace four process handlers with one guarded protocol. |
| callers | wave-plan | 1 — `src/beadloom/application/waves/media_checks.py:241` | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | ci-gate | `_run_doctor_checks`: 1 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_run_audit`: 1 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `run_ci_gate`: 1 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_gate_steps`: 2 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_reindex`: 1 branch(es), 3 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `lint_step`: 0 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_sync_check`: 1 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_sync_shape_finding`: 0 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_sync_summary`: 0 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_doc_changed_clause`: 0 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_excused_clause`: 0 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_docs_audit`: 1 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_audit_summary`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_docs_quality`: 1 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_convention_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_issue_numbers`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_doc_spaces`: 2 branch(es), 3 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_named`: 0 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_doc_space_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_doc_quality_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_scope_check`: 1 branch(es), 3 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_scope_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_config_check`: 1 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_doctor`: 1 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_step_federate`: 1 branch(es), 3 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_simple_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_sync_finding`: 0 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_pair_clause`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_sync_unverified_finding`: 0 branch(es), 2 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_surface_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_audit_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_config_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_site_config_findings`: 1 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_activity_setting_findings`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_import_alias_findings`: 1 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_config_block_findings`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_mutation_scope_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_doctor_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `_gate_failure_finding`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `ok`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `findings`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `crashed`: 0 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | ci-gate | `at_base`: 1 branch(es), 1 exit form(s) | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | flow-guards | `check_bead_claimed`: 1 branch(es), 3 exit form(s), from a caller's seat | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `check_working_branch`: 1 branch(es), 3 exit form(s), from a caller's seat | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `_could_not_run`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | flow-guards | `_error_verdict`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Enforce guards on managed operations, independent of editor events. |
| branches | wave-plan | `_graph_drift_detail`: 2 branch(es), 1 exit form(s), from a caller's seat | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | axes-section | `_row`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | Read the existing derived scope without changing the table parser. |
| branches | agent-prime | `_root_module_clusters`: 2 branch(es), 1 exit form(s), from a caller's seat | none | yes | Remove client discovery and bootstrap only the common workflow. |
| branches | agent-prime | `_module_cluster`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Remove client discovery and bootstrap only the common workflow. |
| branches | cli-commands | `ci`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_lines`: 1 branch(es), 5 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_verdict_on_the_generated_graph`: 2 branch(es), 2 exit form(s), from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | mcp-server | `handle_complete_bead`: 2 branch(es), 4 exit form(s), from a caller's seat | none | yes | Replace four process handlers with one guarded protocol. |


### `src/beadloom/onboarding/flow_manifest.py`

> **Derived by:** `beadloom impact src/beadloom/onboarding/flow_manifest.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 4 name-defined-more-than-once

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | active-table | 1 — `src/beadloom/application/active_table/statuses.py:45` | none | yes | Use one resolver and one idempotent writer for managed ACTIVE tables. |
| callers | agentic-flow-setup | 3 — `src/beadloom/onboarding/agentic_flow_setup.py:294` | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| callers | composed-core | 2 — `src/beadloom/onboarding/composed_core.py:58` | none | yes | Extract shared guidance and migrate project additions once. |
| callers | config-check | 7 — `src/beadloom/onboarding/config_sync.py:331` | none | yes | Validate effective workflow, capabilities and project roots. |
| callers | contracts | 2 — `src/beadloom/graph/contracts.py:218` | none | no | Federation contracts have no work-item state. |
| callers | doc-roots | 1 — `src/beadloom/infrastructure/doc_roots.py:314` | none | yes | Rebind all planning references to one root at cutover. |
| callers | doc-spaces | 1 — `src/beadloom/application/doc_spaces.py:425` | none | no | Consume the resolved roots without changing classification. |
| callers | reindex | 1 — `src/beadloom/application/reindex/sync_state.py:134` | none | no | The work journal must survive a complete reindex. |
| callers | role-adapters | 3 — `src/beadloom/onboarding/role_adapters.py:76` | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| callers | site-generation | 5 — `src/beadloom/application/site/landscape_map.py:152` | none | no | No site integration is required for resumption. |
| callers | sync-check | 2 — `src/beadloom/doc_sync/engine.py:1191` | none | no | Do not change freshness or attestation rules. |
| branches | flow-manifest | `digest`: 0 branch(es), 1 exit form(s) | none | yes | Verify ownership before retiring managed artifacts during conversion. |
| branches | flow-manifest | `read_manifest`: 0 branch(es), 2 exit form(s) | none | yes | Verify ownership before retiring managed artifacts during conversion. |
| branches | flow-manifest | `load_manifest`: 0 branch(es), 1 exit form(s) | none | yes | Verify ownership before retiring managed artifacts during conversion. |
| branches | flow-manifest | `record`: 0 branch(es), 1 exit form(s) | none | yes | Verify ownership before retiring managed artifacts during conversion. |
| branches | flow-manifest | `classify`: 0 branch(es), 6 exit form(s) | none | yes | Verify ownership before retiring managed artifacts during conversion. |
| branches | flow-manifest | `state_of`: 1 branch(es), 1 exit form(s) | none | yes | Verify ownership before retiring managed artifacts during conversion. |
| branches | active-table | `states_agree`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Use one resolver and one idempotent writer for managed ACTIVE tables. |
| branches | doc-spaces | `check_spaces`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Consume the resolved roots without changing classification. |
| branches | reindex | `_file_facts`: 0 branch(es), 3 exit form(s), from a caller's seat | none | no | The work journal must survive a complete reindex. |
| branches | site-generation | `_local_landscape`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | site-generation | `_group_local_contracts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | site-generation | `_legacy_contracts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | site-generation | `_contract_dict`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | site-generation | `_edges_from_contracts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | No site integration is required for resumption. |
| branches | sync-check | `mark_synced`: 0 branch(es), 0 exit form(s), from a caller's seat | none | no | Do not change freshness or attestation rules. |
| branches | sync-check | `attest_ref`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | Do not change freshness or attestation rules. |
| branches | contracts | `reconcile_contracts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Federation contracts have no work-item state. |
| branches | contracts | `to_report_dict`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | Federation contracts have no work-item state. |
| branches | doc-roots | `documents_in`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Rebind all planning references to one root at cutover. |
| branches | agentic-flow-setup | `_scaffold_composed`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_scaffold_core`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | agentic-flow-setup | `_scaffold_cursor_rules`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| branches | composed-core | `core_digest`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | Extract shared guidance and migrate project additions once. |
| branches | composed-core | `core_state`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Extract shared guidance and migrate project additions once. |
| branches | config-check | `claude_md_comparison`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_claude_md_body_drift`: 1 branch(es), 4 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_agentic_flow_drifts`: 3 branch(es), 2 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_cursor_rule_drifts`: 2 branch(es), 1 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_adapter_states`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `refresh_agentic_flow_files`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | config-check | `_fix_surface`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | Validate effective workflow, capabilities and project roots. |
| branches | role-adapters | `generate_adapters`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| branches | role-adapters | `orphaned_adapters`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | Retire client role generation and preserve the duties in the common workflow. |
| branches | role-adapters | `_diverged`: 0 branch(es), 2 exit form(s), from a caller's seat | none | yes | Retire client role generation and preserve the duties in the common workflow. |


### `src/beadloom/services/commands/setup.py`

> **Derived by:** `beadloom impact src/beadloom/services/commands/setup.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `flow_signature` (effect `serialises-yaml`), `persist_flow_config` (effect `serialises-yaml`), `update_node_in_yaml` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 3 name-defined-more-than-once, 73 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | Remove client discovery and bootstrap only the common workflow. |
| co-writers | agentic-flow-setup | 1 — `src/beadloom/onboarding/agentic_flow_setup.py:432` | none | yes | Replace vendor setup with one neutral installation and offline conversion. |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | yes | Register one flow family and retire client-specific setup commands. |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | Use the existing inventory reader to generate the tool list. |
| co-writers | doc-sync | 1 — `src/beadloom/doc_sync/surface.py:199` | none | no | Use existing freshness results as evidence. |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | No graph layout migration. |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | No graph format change. |
| co-writers | mcp-server | 1 — `src/beadloom/services/mcp_server.py:236` | none | yes | Replace four process handlers with one guarded protocol. |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | The work journal must survive a complete reindex. |
| callers | wave-plan | 3 — `src/beadloom/application/waves/room_env.py:225` | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | cli-commands | `_mcp_path_for_editor`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `setup_mcp`: 1 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `setup_rules`: 1 branch(es), 2 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `setup_ai_techwriter`: 1 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `setup_agentic_flow`: 1 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `setup_branch_protection`: 1 branch(es), 2 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `config_check`: 2 branch(es), 2 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_site_config_refusals`: 1 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_activity_setting_refusals`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_import_alias_refusals`: 1 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_block_refusals`: 0 branch(es), 2 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_claude_comparison`: 1 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_duty_limits`: 1 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_role_map_limits`: 1 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_unreached_tools`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_role_file_state`: 0 branch(es), 2 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_scaffold_findings`: 0 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_weakened_verdicts`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_fix_report`: 0 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_closing_advice`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `mcp_serve`: 1 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_graph_files_now`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_graph_nodes_now`: 1 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_graph_sample`: 1 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_graph_files_this_run_wrote`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_nodes_this_run_wrote`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_this_run_wrote_a_graph_file`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_verdict_on_the_generated_graph`: 2 branch(es), 2 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_kinds_that_judge_the_code`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_only_the_code_fails`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_code_finding_line`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_report_rules_the_code_fails`: 0 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_graph_file_of_each_node`: 1 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_failing_rule_lines`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_this_run_wrote_the_node_that_fails`: 0 branch(es), 2 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_report_rules_the_graph_fails`: 1 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_report_rules_that_would_not_load`: 0 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_portal_ignore`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_unread_swift`: 0 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_import_aliases`: 0 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_steiger_script`: 0 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_holds_generated_portal`: 0 branch(es), 2 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_unscanned_portals`: 0 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_beside_modules`: 0 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_echo_test_binding`: 0 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_refuse_a_project_root_below_the_git_root`: 1 branch(es), 2 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `init`: 5 branch(es), 1 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_run`: 1 branch(es), 0 exit form(s) | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | wave-plan | `build_environment`: 2 branch(es), 3 exit form(s), from a caller's seat | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `_create`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | Resolve managed assignments without guessing a shared parent. |
| branches | wave-plan | `_install`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | Resolve managed assignments without guessing a shared parent. |


### `src/beadloom/doc_sync/issue_numbers.py`

> **Derived by:** `beadloom impact src/beadloom/doc_sync/issue_numbers.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 name-defined-more-than-once, 1 no-seed, 5 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | No node identified. Verify the registration or effect manually before implementation. |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:808` | none | yes | Check process evidence without making the Gate depend on itself. |
| callers | cli-commands | 3 — `src/beadloom/services/commands/issue_number.py:68` | none | yes | Register one flow family and retire client-specific setup commands. |
| callers | landing-slot | 1 — `src/beadloom/application/landing_slot.py:119` | none | no | Reuse the existing landing lock protocol. |
| branches | issue-numbers | `read_log_numbers`: 2 branch(es), 1 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `read_log_declaration`: 6 branch(es), 5 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `declared_log`: 2 branch(es), 3 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `refusal_sentence`: 1 branch(es), 2 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `_read_log`: 1 branch(es), 2 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `read_claims`: 1 branch(es), 2 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `_holder_of`: 1 branch(es), 2 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `claim_body`: 0 branch(es), 1 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `allocate_number`: 1 branch(es), 2 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `check_issue_numbers`: 4 branch(es), 3 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `_duplicate_findings`: 1 branch(es), 1 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `_ledger_findings`: 1 branch(es), 1 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `defined`: 1 branch(es), 1 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `duplicates`: 1 branch(es), 1 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `highest`: 1 branch(es), 1 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `unaccounted`: 1 branch(es), 1 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `passed`: 0 branch(es), 1 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | issue-numbers | `not_verified`: 0 branch(es), 1 exit form(s), over every call | none | yes | Preserve project-wide number allocation and verify individual issue records. |
| branches | ci-gate | `_step_issue_numbers`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | landing-slot | `slot_hold`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | no | Reuse the existing landing lock protocol. |
| branches | cli-commands | `allocate`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `check`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | cli-commands | `_refusal_lines`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |

### `src/beadloom/application/gate_issue_log.py`

> **Derived by:** `beadloom impact src/beadloom/application/gate_issue_log.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 6 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | No node identified. Verify the registration or effect manually before implementation. |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:808` | none | yes | Check process evidence without making the Gate depend on itself. |
| callers | cli-commands | 1 — `src/beadloom/services/commands/issue_number.py:109` | none | yes | Register one flow family and retire client-specific setup commands. |
| branches | application | `step_issue_log`: 5 branch(es), 5 exit form(s), over every call | none | yes | Enforce project record reconciliation at admission and completion. |
| branches | application | `_log_missing_finding`: 0 branch(es), 1 exit form(s), over every call | none | yes | Enforce project record reconciliation at admission and completion. |
| branches | application | `_issue_number_summary`: 2 branch(es), 1 exit form(s), over every call | none | yes | Enforce project record reconciliation at admission and completion. |
| branches | application | `_issue_number_finding`: 0 branch(es), 1 exit form(s), over every call | none | yes | Enforce project record reconciliation at admission and completion. |
| branches | ci-gate | `_step_issue_numbers`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Check process evidence without making the Gate depend on itself. |
| branches | cli-commands | `check`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | Register one flow family and retire client-specific setup commands. |

</details>

## Proposed Solution

### Approach

#### One workflow definition

Resolve package defaults, project policy, stack and role overlays once. The result
drives command routing, decisions, context delivery, required evidence and the
[workflow Gate step](agent-flow.md#beadloom-gate). A role is a responsibility.
The host can carry out multiple roles sequentially under the existing independence
rules. No editor can change the process by changing how it invokes the CLI.

#### One application service

```text
shell user or agent  ── beadloom flow ─────┐
MCP-only caller      ── generic bridge ────┤
                                           ▼
                        authenticated request boundary
                                           ▼
                        application.work and the effective policy
                             ├── mandatory guards, hooks and journal
                             ├── verified host and isolated workspaces
                             ├── trusted tracker, document and Git writer
                             └── independent verifier and protected target
```

The command engine owns transitions and the hooks surrounding them. A caller
executes role work within a verified, isolated workspace. The coordinator evaluates, records and
returns the next eligible action. It never needs a vendor API to spawn agents.
The optional bridge contains no decision logic. Local Git hooks add feedback
where available. A protected verifier must reject an unverified candidate even
if no client invoked a hook. See [process enforcement](agent-flow.md#hooks-and-process-enforcement).

#### Project identity and authority

A maintainer binds a fresh or converted project to its authority. The following
example identifies its root and schema version. Only the trusted authority can
activate writes after verifying all three controls. Removing the file cannot
disable enforcement or select a different workflow.

```yaml
work:
  version: 1
  project_id: shop
  root: development/docs/features
```

Use a unique, stable project ID. The fixture uses `shop` for readability. A trusted
local binding outside the checkout associates it with the authorised repository,
tracker instance, working-document root, policy and backing journal. Reject a
mismatched binding before reading restricted data or writing anything. A project
name, Git remote spelling, tracker prefix or branch name alone cannot establish
identity. A copied configuration cannot enrol a second authority automatically.

When a project is enrolled, generate a random authority epoch. Return it during
trusted discovery and inspection. Each write must echo that epoch before the
coordinator checks its request ID. Restoring a backup or moving authority rotates
the epoch and invalidates outstanding offers. Never silently refresh a queued
request with a new epoch. An operator must fence the former authority before
moving it. Two active, independently provisioned authorities are unsupported.

For a local installation the authority runs on one host. It keeps its private
state outside executor-accessible trees. Only the authority holds the shared
interprocess lock, the live tracker connection and document write access.
A linked worktree, a shared Git directory or a second process under identical
unrestricted privileges cannot establish this separation. CLI and MCP callers
use the same authenticated channel. Never load the trusted evaluator or its
configuration from an unverified submission. Independently writable replicas
and SQLite files on network shares are unsupported in v1.

The role and principal come from the trusted launcher or operator binding. A
client name, a model name, `--actor`, a session ID and an actor field in a request
are insufficient. Without trusted attribution, record the reviewer as unverified
and block any requirement for independence. A sole operator may continue with
sequential roles up to that boundary.

#### Three mandatory controls

Follow the [enforcement contract](agent-flow.md#what-can-be-guaranteed) for every
write. Require all of the following before evaluating the action's own conditions.

1. The authority can enforce the current transition, guards, hooks and evidence.
2. The protected target requires the independent verifier and admits no direct
   executor write. Provision this before work. Require the actual passing result
   on the final candidate at integration.
3. The host proves the executor's isolation from authoritative state, other
   workers and privileged credentials. Only the trusted writer may apply verified
   bytes. Restrict planning and read-only roles as well as implementation.

The host provides isolation and revocation through a platform interface shared
by all clients. It must attest active boundaries and seal the output at transfer
or completion. Record the identity, effective restrictions, generation and
evidence of revocation. A deployment lacking any control can inspect permitted
state, preview templates and diagnose gaps. It cannot create, claim, advance,
accept or close managed work. Treat an unavailable capability before any effect
as `unavailable`, a proven violation as `refused`, and an uncertain or incomplete
effect as `partial`. Freeze, revoke and quarantine on loss of protection.
Reconcile before resumption. There is no downgrade path through a legacy tool.

#### Persistence and authority

Store a separate SQLite journal in the private directory. Use transactions, unique
keys and foreign keys. Keep the durable state separate from `.beadloom/beadloom.db`,
which can be rebuilt. The names below describe logical records.

| Record | Key within a project | Contents and responsibility |
|---|---|---|
| Item | work key | Immutable creation digest, type, route, canonical roots, scope and policy references, monotonically increasing state version, current candidate and completion receipt |
| Project records | outcome ID or issue number plus revision | Managed paths, approved decision references, prior and resulting digests, links to work and reconciliation evidence. Maintain one sequence per project for issue numbers. |
| Planning | work key and stage revision | Ordered draft digests, scope decisions, route, policy version, authorised decisions and approved logical assignment keys before allocation |
| Coordination | work key and wave ID | Eligible assignments, claims, verification owner, dispatch acknowledgements, remaining attempts and reasons for stopping |
| Protection | authority epoch, work key, actor, role and boundary generation | Host identity, isolation evidence, validity, revocation, sealed output digest and protected-target verification references |
| Assignment | tracker ID, unique pair of item and logical assignment key | Role, explicit reverse binding, live dependency set, last observed owner and status, claim generation, active offer and contribution history |
| Request | request ID | Principal, input digest, expected versions, pending or final disposition, replayable receipt. Keep the record through archival. |
| Effect | request ID and step | Stable marker, intended target, before and after fingerprints, evidence of completion and retry disposition |
| Checkpoint | item and sequence | Immutable author, task, predecessor, decisions and reasons, change reference, progress, gaps, next action and required destination results |
| Evidence | item, candidate and evidence ID | Environment, command or job, policy digest, measured scope, outcome, artifact digest and verification source |
| Review | item, candidate and review sequence | Reviewer identity, findings, resolution history, approved scope digest and verdict |

Beads owns actual status, dependencies and assignee. The journal owns the protocol
version, accepted transitions, retries and evidence links. Git owns candidate bytes.
Approved documents own intent. ACTIVE is a reproducible projection. Never use a
journal owner in place of a missing live tracker answer. If the journal is lost,
stop writes, restore a consistent backup and reconcile before issuing a new
generation. Back up the journal, referenced patches and evidence alongside the
tracker. Never put secrets, chat transcripts or private reasoning in the journal.

#### Project-wide Spec-Driven Development

The package supplies the [record lifecycle](agent-flow.md#when-records-change)
for every project and work type. Use a single development root for ROADMAP,
Issues and feature documents. Resolve the project root independently of its
language, tracker prefix, editor and product type. The current issue number
checker validates numbering for a declared log. It does not verify issue
content, roadmap decisions, task links or closure evidence. These become
required checks in the workflow.

- The approved scope artifact records an outcome ID, linked issue numbers
  and any new planning observations. The owner approves priority or outcome
  changes. An initial observation can be captured under the project and
  planning key before a task exists. Its allocation never authorises work.
- Checkpoint input includes an explicit `issues` list. Resolve each observation's
  evidence, date, work context, revision and environment through the authority.
  A supplied number refers to an existing record in this project. For a new
  record reserve the number once in the journal before publishing the file.
  A request replay reuses that reservation. Reconcile review findings and
  recorded failures independently of the submitted list.
- The writer alone updates a numbered record and regenerates the index. Preserve
  the owner's roadmap prose and update managed fields from verified events.
  Read back each change or record a verified no-change decision with the input
  digests. Issue, index and roadmap failures use the same partial-operation
  protocol as ACTIVE. A client cannot submit a successful reconciliation flag.
- Supply role-filtered records and unresolved evidence by key or assignment ID.
  Compare current digests and trusted input versions at each boundary. An
  empty Issues collection is valid once verified. A missing collection,
  unbound outcome or skipped check prevents acceptance.
- A role's scoped files exclude project-wide projections unless explicitly
  assigned. Review changes made by the authorised writer as part of the actual
  candidate. Later delivery evidence cannot backdate a roadmap milestone.

#### Creation and recovery

Planning precedes allocation. Use the [task-init protocol](agent-flow.md#task-init)
before creating any assignment. The initial scope submission reserves the key
at expected version 0. Every accepted planning transition advances the same item
version. An explicit decision must reference the submitted artifact and current
policy. Only the approved terminal stage can authorise `create`. The client may
resume planning by key before it knows any tracker IDs.

1. Validate actor, project, version, item type, key, nonempty refs, rules, one
   document root, declared paths, tracker availability and required tracker
   capabilities. Reject traversal and symlink escapes. A preflight failure creates
   no documents or tasks. Read the route once, including project overlays.
2. Verify the existing key reservation and approval chain. Reserve the creation
   request ID atomically. Store a digest of the canonical
   initial intent and a random creation token before invoking the tracker. Use a
   deterministic JSON representation with sorted object keys, stable arrays and
   explicit defaults. Exclude transport details. Preserve a new intent as a
   separate requested change, never as a replay of creation.
3. Extend `PlannedBead` and `graph_plan` to carry metadata at creation. Use flat
   keys `beadloom_project`, `beadloom_item`, `beadloom_assignment`, `beadloom_role`,
   `beadloom_operation` and `beadloom_format`. Encode all six as strings, including
   `"beadloom_format": "1"`. The public request uses the integer `contract_version`.
   The operation token identifies one creation attempt across all assignments,
   including any repair of that attempt. Keep the approved plan key as the
   assignment marker. Two Dev assignments can share a role and still be distinct.
   For a full route allocate or recover its parent first under the same token
   with a reserved parent key. Supply the returned parent ID to every child.
   Include compatible line-oriented `refs:` and `epic:` or `feature:` information
   in the description for existing readers. Only use IDs returned by the tracker.
4. Read back the live IDs, markers, scope and dependency edges. For a lost response,
   search all statuses with no limit, including closed tasks. Reuse an exact
   one-to-one match. If an earlier process may still write, an assignment key is duplicated
   or edges disagree, report a conflict. After proving the earlier process stopped,
   repair only provably absent assignments and links. Verify each new edge by both
   endpoints. Never send the whole plan again to resolve an uncertain outcome.
5. Create only missing documents and record their identities. Generate the ACTIVE
   rows from allocated IDs. Preserve an existing human-authored BRIEF. Record
   the complete binding and publish the next item version only after read-back.
   If a destination failed, the pending operation remains discoverable by key
   or any known assignment ID.

The same creation key with identical intent returns the established binding even
under a different retry ID. The same key with changed intent is a conflict. The
identity of an assignment is never inferred from its title or creation order.

#### Context before a write

A scoped read must supply the role-appropriate instructions and an authority-issued
`context_receipt`. Bind the receipt to the authenticated principal, project,
authority epoch, item key or task, role, applicable version and claim generation,
effective policy digest, verified isolation generation and allowed action set. A first scope submission uses
the requested key and expected version 0. No ambient session ID is necessary.
A receipt may be a short authenticated reference that the authority can verify
without mutating project files. Do not include private evidence in the token.

A bare invocation or a template preview cannot issue write authority. A missing,
foreign, forged, expired or stale receipt forbids new effects. Return the exact
scoped read that can refresh it. Never silently approve a new policy. A receipt
proves issuance of context only. Each guard must still inspect actual state.

A replay of a committed request can return its historical result after authentication
and project, epoch, principal and intent checks. A refreshed receipt is not a new
business request. Keep the receipt out of the intent digest. Never execute missing
effects under changed authority or policy without fresh authorisation. An offline
read cannot mint a valid receipt.

#### Serialisation, replay and partial writes

Mutations begin with authentication and version negotiation. Acquire one exclusive
project lock before resolving a request. Reserve a request in a short SQLite
transaction. Do not hold a database transaction while running Git, the tracker,
tests or a remote check. Keep the project lock through bounded local effects and
their read-back. Run slow verification outside the lock and validate its candidate
again when recording evidence.

- Check authorised replay before comparing the current version. An identical
  committed request returns its original receipt, even if a later operation moved
  the item forward. Do not attach stale write permissions to a replay. Reuse by
  another principal or with another payload is refused without disclosing results.
- Before any new or resumed effect recheck all three controls. Never grant a new
  write from a historical receipt or a client-supplied claim of isolation.
- For a new request verify the context receipt, expected item version, task claim generation,
  actual tracker state, approved scope and current candidate. A mismatch has
  no effect on files or tracker state. Return the observed version and next step.
- Reserve a pending operation per item before changing external stores. Persist
  each planned step before invoking it. On restart inspect the destination for
  its marker before retrying. An unknown outcome blocks other mutations on that
  item. Reads show the last complete version plus the incomplete operation.
- Use one stable comment marker per checkpoint and a separate marker for the
  managed note and row. On retry, verify the existing marker and content hash.
  A changed or duplicated marker needs reconciliation. Write a new ACTIVE image
  with a checked preimage and atomic replacement. Never rewrite somebody else's
  changes. An interrupted comment-plus-file update reports both dispositions.
- Advance the item version and commit the receipt in one transaction after all
  required effects are verified. No process may promise atomicity across the
  independent stores. A confirmed tracker close followed by a failed projection
  remains a partial operation. Repair the projection without closing a second time.

#### Assignment and hand-off

| Action | Preconditions | Successful effect |
|---|---|---|
| Submit plan | Authorised planner, next eligible stage, content-addressed input, matching version | Persist the draft and its provenance. Only a first scope submission uses version 0. |
| Decide plan | Verified owner decision on the current stage and exact digest | Store approval or request changes. No assignment is created. |
| Create | Approved terminal stage and matching intent, graph, scope and policy | Bind or reconcile the approved tracker graph and required documents once |
| Claim | Live ready set, all role dependencies satisfied, no active owner, expected versions | Claim through Beads, verify assignee and status, increment generation |
| Checkpoint | Current writer and generation, no pending offer, recoverable inputs and explicit observations | Verify ROADMAP and Issues alongside ACTIVE before advancing the sequence. An optional intended recipient freezes writing in the same transition. |
| Offer | Current writer, latest acknowledged checkpoint, transferable bytes | Record the intended recipient and freeze ordinary writes. Beads retains the sender until acceptance. |
| Accept | Intended authenticated recipient, exact offer, same state and claim generation, verified candidate | Serialize one direct reassignment, verify the new owner, advance generation and consume the offer |
| Withdraw | Sender or authorised maintainer with reason, current unconsumed offer | Record cancellation and advance the generation. Resume only after fresh inspection. |
| Record check | Authorised evidence source, matching candidate and policy | Attach independently verifiable evidence or label it unverified |
| Review | Claimed Review task, correct candidate, independent identity if required | Record approval or request changes. Release author material only for that review round after its verdict. |
| Return for changes | Coordinator, current rejection and known assignments | Reopen the same Dev and Test IDs, invalidate downstream results and release obsolete claims. Keep the review and findings as history. |
| Finish role | Owner, current role obligations met | Close only that assignment. Confirm newly available work with live dependencies and `bd ready --limit 0`. |
| Complete | Authorised maintainer, all applicable roles satisfied, ROADMAP and Issues reconciled and final evidence current | Record one item completion receipt. Git merge and release remain independent actions. |

All rows require the three controls. The authority can provision a restricted
workspace for inspection without granting a claim. A transfer freezes and seals
the outgoing workspace and revokes its write access. Verify a fresh boundary for
the recipient before reassignment. Withdrawal also requires a fresh boundary
before the sender may resume. A pending transfer grants neither side write access
to the assignment.

At creation bind the base commit as the first candidate. A checkpoint may
advance that candidate only when the writer proves the new snapshot descends
from the recorded base and stays inside the approved scope. Validate the entire
diff, including deletions and new files. On any advance invalidate earlier
approval and CI evidence for completion. An offer references the latest complete
checkpoint and the current generation. Acceptance requires both the intended
recipient and a still-frozen sender. A withdrawal restores the sender's claim
only after read-back. If the sender is unavailable, an authorised maintainer can
withdraw with a reason and re-offer that unchanged snapshot to a named successor.

A role boundary uses the next assignment's ID. A client switch within Dev reuses
the same task ID. A stable reviewer ID does not imply a stable verdict. Track every
round explicitly, including the rejected candidate and the changes that resolved it.
On return for changes, the reviewer relinquishes the current claim. Reopen Review if
needed and keep it blocked by Test. Reopen Tech Writer only if it previously finished.
Verify and clear retained assignees before claiming again. Do not infer the effective
verdict from the first historical comment (`beadloom-qhxr`).

#### Revision, visibility and acceptance

The approved PRD allows a verified diff from a shared checkout. Under the
owner's later isolation requirement the authority may import that diff as
historical input. It must snapshot it, preserve unrelated edits, expose the
verified bytes in a fresh workspace and identify missing evidence. The sender
and recipient never share writable access to the project.

Resolve the base and candidate to immutable Git objects. Accept a reachable
commit or a verified patch bundle from a private workspace. Check the full
manifest, including staged, unstaged, deleted and new files with modes and
digests. Reject path escapes, unsafe links, overlapping changes and unexpected
scope. Test staged bytes without writer access. Only the writer may submit an
authorised PR head. Never apply a draft directly to the protected target.
At integration atomically verify the approved base and final candidate or refuse
and repeat verification. No implicit reset, clean, checkout or overwrite.

Bind approval to the candidate, work scope and policy used for the decision.
Check each required CI result against the final PR head. A later source or policy
change invalidates applicable evidence and requires a new review. When tracker or
ACTIVE updates become a separate commit, record the new head, rerun required CI
and require review again unless the project explicitly allows a verified metadata-only
diff. No implicit exclusions. Keep receipts outside the candidate so recording final
completion does not itself produce a new candidate.

Return the approved facts through a role-specific view. Before a review verdict
allow the assignment, approved decisions, diff, test requirements and independently
observable results. Withhold author conclusions, including any in ACTIVE or other
work notes. Filter before rendering, caching or returning links. This protects the
managed view. Restrict the review workspace to the same view. Withhold raw
tracker access and unrelated history. If separation cannot be verified, block
independent review. Prior knowledge outside the managed environment cannot be erased.

An unavailable check, an unknown identity, an old SHA or an inaccessible artifact
cannot satisfy a required condition. Expose skips separately with the reason.
A policy may mark additional checks advisory. It cannot waive any baseline control. Keep its failure visible and require an
explicit follow-up when policy says so. The writer retired in Stage 0 does not
become mandatory again merely because a different client connects.

### Changes

All paths in this table are relative to `src/beadloom/` unless stated otherwise.
These are proposed responsibilities for a major release. The previous release
owns the existing installation until the approved conversion starts.

| File / module | Change |
|---|---|
| `application/work/` (new) | Typed inputs and outcomes, item transitions, effects, permissions, view filters and recovery. No imports from services, client SDKs or model runtimes. |
| Host boundary in services and infrastructure (new) | Provision, verify, seal and revoke isolated workspaces. Accept restricted proposals, separate the writer from candidate execution and verify protected publication. |
| `infrastructure/work_store.py` (new) | Journal transactions, version checks, backup and migration support. Keep the operation format version separate from the SQLite schema version. |
| `services/bd_seam/` | Extend the existing graph plan and allocation parser. Add a read/write tracker adapter with marker lookup, dependency verification and read-back. Keep argv visible to `bd-calls`. |
| `services/guard_probes.py` and `application/guards/contract.py` | Reuse the read-only `claimed_beads()` view. Do not turn the guard's `WorkTracker` into a mutation interface. |
| `services/commands/flow.py` (new), `services/cli.py` | Register the four commands under one Click group, support bare discovery, and render text or JSON with stable exit status. |
| `services/mcp_server.py`, `infrastructure/mcp_tools.py` | Expose the same operations through MCP. Keep catalog, generated instructions, handler registration and schemas consistent. |
| `application/work_item_routing.py` | Represent the approved type, document set and roles once. Render client guidance from the same route. Check parity with existing project overlays before switching. |
| `infrastructure/doc_roots.py`, `application/declared_scope.py` | Resolve the explicit item binding, root, refs and approved axes. Rebind historical documents during conversion. Keep one active root. |
| `application/active_table/`, `services/commands/docsync.py` | Route managed ACTIVE updates through the sole writer, including hook-driven reconciliation. Check-only mode never projects or stages changes. |
| `application/waves/` | Keep all declared refs, derived dependencies and shared-document conflicts visible to the planner. Resolve managed role IDs from their recorded binding. |
| `application/review_brief/` | Apply withholding to every route and bind release to the specific review round, candidate and principal. |
| `onboarding/` | Offer a neutral first instruction and validate required capabilities. Remove client discovery, native registration and automatic repair of vendor files. |
| `onboarding/composer.py`, `role_composer.py`, `flow_config.py`, `doc_templates.py` | Compile role duties, templates and command requirements without vendor defaults. |
| `onboarding/agentic_flow_setup.py`, `flow_manifest.py` | Transfer managed file ownership checks to the offline converter. Retire vendor scaffolding in the runtime. |
| `services/commands/setup.py`, `onboarding/role_adapters.py`, `guard_hooks.py`, `tool_reach.py` | Retire client-specific setup, generators, hook registration, discovery and repair. Keep ordinary Git hook support independent of the client. |
| `onboarding/role_map.py`, `role_duties.py`, `config_sync.py` | Verify role IDs, policy sources, evidence requirements and capability gaps. |
| `application/guards/`, `services/commands/docsync.py`, `services/commands/hook_templates.py` | Evaluate guards on every managed action. Check the effective Git hooks path and verify installation separately. |
| `doc_sync/issue_numbers.py`, `application/gate_issue_log.py`, `services/commands/issue_number.py` | Preserve number history, use the sole writer and require verified records and index in the workflow. A missing declaration cannot silently waive the checks. |
| `application/gate.py` and the proposed workflow evaluator | Evaluate independently verified process evidence. Separate local, protected CI and final completion conditions. |

**Shared route.** For ORD-17 the route contains Dev → Test → Review → Tech Writer.
A refusal during creation cannot leave a hidden second route. An approved decision
is read from the bound document and recorded with its revision and digest. A
checkpoint can reference D1 but cannot manufacture approval. During conversion
parse existing declarations with the same input fields as `waves`. A single
alphabetically first ref must never silently replace the declared set.

**Clients.** Claude Code, Codex, Cursor and an unknown shell caller are acceptance
environments. They share the CLI and the same command IDs. Optional MCP transport
supports the same protocol without requiring a second implementation. No
client-specific registry, model, event matcher or native role renderer enters
the contract. Only the offline converter understands former client bindings.

### API Changes

The following is the proposed sole workflow API for the new major release.
The [read schema](work-inspect.v1.schema.json) and
[write schema](work-apply.v1.schema.json) specify version 1 requests.
The examples use a synthetic commit ID to illustrate the wire format.

| Operation | Canonical CLI | Optional MCP equivalent |
|---|---|---|
| First contact | `beadloom flow --json` | `work_inspect({"entry":"start"})` |
| Resume by assignment | `beadloom flow --task shop-93c --json` | `work_inspect({"task":"shop-93c"})` |
| Locate a planning attempt by key | `beadloom flow --key ORD-17 --json` | `work_inspect({"key":"ORD-17"})` |
| Read an eligible wave | `beadloom flow coordinator --key ORD-17 --json` | `work_inspect({"entry":"coordinator","key":"ORD-17"})` |
| Accept a hand-off | `beadloom flow checkpoint --request - --json` | `work_apply` with the same JSON request |

The read schema adds `ROADMAP`, `ISSUE` and `ISSUES` to template selection.
The checkpoint schema requires `issues`, including an explicit empty array
when no new observations arose. The authority computes status and closure
from verified evidence. No additional client command is required.

The [command table](agent-flow.md#four-entry-points) defines all four operations
and maps each transition to exactly one command. With no selector, the root
offers discovery. An incomplete command lists the missing inputs without taking
a claim. Templates allow a read-only list and preview. Ordinary task or work
lookup requires exactly one selector. Supply mutations as JSON on stdin to the
owning command. A mismatch fails before any write. The bridge resolves the same
owner from the action ID. No second CLI namespace is needed.

Planning writes use `submit_plan`, `decide_plan` and `create` by key without
a task or claim generation. Every subsequent write requires a task, the current
claim generation and the item version. All writes require a scoped receipt.
Verify approval and policy on every path, including well-formed direct calls.

The normal route needs just a task ID.
The key route returns the binding, the authorised pending creation request or
an explicit absence at version 0 with the current authority epoch. A lookup
never reserves the key. If the tracker or journal cannot be read, absence is
unproven and the result cannot authorise creation. No selector is a credential.

Both routes require a verified project binding. Support an optional
project path for the CLI and the server's configured root for MCP. Return all
identifiers, the current version, the last complete checkpoint, a redacted pending
request if any, claim generation, current candidate, policy, evidence and next
permitted operations. Include links with digests for large content. Return required
facts before optional excerpts. A partial response identifies omissions explicitly.
Never treat an excerpt limit as proof that no additional decision exists.

The [approved example](handoff.example.json) is a domain snapshot of the offer.
Map `checkpoint.number` to `input.checkpoint` and `checkpoint.claim_version` to
`expected_claim_version`. Resolve the revision alias A to the actual object ID.
The item version is an independent counter returned by inspection. Suppose this is 27.
The authenticated recipient sends the following request.

```json
{
  "contract_version": 1,
  "project": "shop",
  "authority_epoch": "fixture-generation-1",
  "context_receipt": "fixture-issued-for-dev-B-v27",
  "request_id": "ORD-17/accept/12",
  "task": "shop-93c",
  "expected_version": 27,
  "expected_claim_version": 4,
  "action": "accept",
  "input": {
    "checkpoint": 12,
    "candidate": "git:0123456789abcdef0123456789abcdef01234567"
  }
}
```

A successful transition returns a receipt. The checkpoint remains 12. The
ownership change advances the item and claim counters. A new request with the old
versions must fail. An identical authorised retry returns the saved receipt.

```json
{
  "contract_version": 1,
  "project": "shop",
  "authority_epoch": "fixture-generation-1",
  "item": "ORD-17",
  "task": "shop-93c",
  "request_id": "ORD-17/accept/12",
  "outcome": "ok",
  "version": 28,
  "claim_version": 5,
  "checkpoint": 12,
  "owner": "dev-B",
  "candidate": "git:0123456789abcdef0123456789abcdef01234567",
  "effects": [{"destination": "tracker", "state": "verified"}],
  "missing": [],
  "next": ["reproduce_failing_test"],
  "may_close": false
}
```

The response has one vocabulary across transports. The fields above belong to a
receipt. A scoped read adds a role-filtered snapshot, current `allowed_actions`
and the status, reason and remediation for each control. Return a writable
context receipt only after admission. Otherwise expose no writable actions.
Reads have no mutation request ID. `next` describes the next task step, which can include a
human action. It never grants permission to run arbitrary commands. When identifiers
are not allocated yet, return null. Every unsuccessful outcome includes a stable
`reason`, any verified effects, missing inputs and an actionable recovery step.
Do not emit claims or evidence a requester is unauthorised to see.

| Outcome | CLI exit | Interpretation and example reason |
|---|---|---|
| `ok` | 0 | Inspection answered or the requested transition was confirmed. A recorded test failure can itself be stored successfully. Check the evidence and `may_close`. |
| `refused` | 1 | No requested effect. Examples include `independent_review_required`, `check_failed` and `policy_changed`. |
| `conflict` | 1 | Re-read first. Examples include `stale_claim`, `ambiguous_root`, `intent_mismatch` and `candidate_changed`. |
| `partial` | 1 | A durable effect or uncertain result exists. Return `request_id`, per-destination status and last complete version. Replay the exact request after the named repair. |
| `unavailable` | 2 | A prerequisite is absent before any effect, for example `tracker_offline`, `migration_required` or `authority_unbound`. |
| `invalid` | 2 | Malformed input, unrecognised contract or missing mandatory field. No side effects. |

MCP application results carry the same outcome, including on refusal. Protocol
errors remain transport errors. For a failed call with no response, inspect and
retry using the original request ID. Preserve the canonical pending input on the
authority so an authorised fresh session can recover it from the task ID or,
before receiving any IDs, from the key.

**Versioning and validation.** Version 1 accepts only the actions and fields in the
schema. Reject unknown versions and undeclared input fields. Reserve additive,
ignorable metadata for the outer transport. Breaking changes require a negotiated
contract version. Validate canonical paths, active refs, permissions, the actual
claim, evidence and candidate separately. Shape validation cannot prove these.
The trusted execution channel supplies identity independently of client-provided text.

**Evidence.** A check references an existing evidence ID from a trusted local
runner or an authenticated provider. Resolve the real command or job, environment,
measured coverage, output digest, candidate and policy at the authority. A pasted
success string is unverified. For a patch candidate, the digest addresses a bundle
that includes its base and file manifest. A patch cannot satisfy a protected PR-head
check. Once committed, obtain evidence for the actual head.

#### One-time migration and recovery

Apply the [cutover and rollback procedure](claude-migration.md#cutover-and-rollback)
to the **entire project**, including open items. No per-task adoption, dual
writers, runtime adapter, compatibility alias or old-mode switch is supported.
Before conversion, use the original release or inspect the migration inventory.
An unconverted project in the new release returns `unavailable` with
`migration_required` for workflow changes. Detect schema and authority state
without probing for editor installations. A partially converted or unknown
state blocks writes. Read-only diagnostics remain available.

The PRD permits reading an existing configured root and excludes moving files
during design. The converter reads each original root, preserves the contents
and rebinds items during the later project-wide switch. Move this repository's
entire planning tree to `development/`, including ROADMAP and archives.
[Convert the project records](claude-migration.md#converting-the-project-records)
to `Issues/<number>.md` with `Issues.md` as a generated index.
Bind `development/docs/features` once. Reject unresolved collisions, missing
history and unverified manual edits. No runtime fallback search is required.

| Previous entry point | Proposed disposition in the major release |
|---|---|
| `setup-agentic-flow`, `setup-rules`, client-specific `setup-mcp` and editor setup during bootstrap | Retire client configuration writers. Use one neutral initialisation path. Keep the generic MCP server available as a transport. |
| Native commands, role files, settings hooks and repair routines | Convert shared duties and remove only verified managed bindings. Never recreate them in the new installation. |
| MCP `task_init`, `bead_context`, `checkpoint`, `complete_bead` | Retire all four registrations. Expose inspection through `work_inspect` and guarded transitions through `work_apply` when the generic bridge is enabled. Preserve unrelated MCP tools. |
| Direct ACTIVE writes via hooks or `active-sync` | Allow inspection or a guarded request to the sole writer. Refuse direct writes even with an older client. |

The old release and backup are recovery materials. They cannot serve as a live
fallback. Keep a durable migration record outside the destination tree. Bind it
to the source fingerprint, backup, target version, verified effects and active
authority. Fence previous writers before activation and keep user writes frozen
until the final checks pass. Recovery must preserve subsequent work and reconcile
external changes. An interrupted or repeated conversion must never create a second
tracker graph, planning root or writer.

### Verification

Draft validation covers the four command entries, ordinary inspection and all
13 mutation actions. Negative cases include an asserted actor, missing version
preconditions, a submitted pass flag, a premature creation request, an empty
ref list and a rejection without findings. The example request
matches the approved checkpoint's ID and claim generation. This does not test
authorisation, race handling or delivery through the actual clients.

The [hand-off feature](hand-off.feature) expands to 21 cases. The
[process feature](agent-flow.feature) adds 116. Both specify the target.
Before changing product behaviour, bind them to real steps using the existing
acceptance tree, preserving the approved names and checking each assertion against
observable tracker, file and Git state. Keep fixture aliases separate from live IDs.

| Boundary | Required evidence |
|---|---|
| Admission | Exercise all eight combinations of the three mandatory controls and a missing or expired proof. No writable actions below three passes. Enforce action-specific checks even after admission. |
| Isolation | Attempt denied writes in disposable fixtures. Check that the executor, its children and candidate tests cannot alter authority state. Revoke the old generation on transfer and block changes after protection loss. |
| Migration | Compare the old release on fixtures with the converted result. Verify one root and writer, preserved IDs and open changes, absent retired registrations, interrupted conversion, replay and a complete restore on a copy. |
| SDD records | Check both routes in unrelated projects, issue intake before task creation, historical reservations, failed index writes, explicit empty observations, role filtering and evidence-backed closure. |
| Create and retry | Crash before the tracker call, after graph commit, during binding and after receipt commit. Verify one key, four IDs, three blocking edges and preserved authored files. |
| Checkpoint and recovery | Stop after comment, note, row and version commit. After replay there is exactly one of each effect. Detect a foreign edit between attempts. |
| Transfer | Race two processes against the same offer. Exactly one winner. Reject stale, revoked, cross-project and offline writes. Read back the live assignee. |
| Scope and contents | Resolve multiple refs, an approved decision beyond the excerpt limit and an added file. Refuse missing or overlapping patches, conflicting roots and candidate drift. |
| Review and close | Do not leak the author's assessment. A new client acting as an implementer cannot approve. Reject the old revision, missing CI and skipped mandatory checks. Repeated close returns one receipt. |
| Interface parity | Compare CLI and MCP responses for equivalent actors, capabilities and evidence. Optional hooks cannot change the verdict. Both routes refuse a missing mandatory capability. |
| Real clients | Run ORD-17 as approved, reverse Claude Code and Codex, then repeat with CLI alone and MCP alone. Record each client version, actual principal and gaps. No prior chat or hidden harness state. |
| Process parity | Run the [agent-flow cases](agent-flow.feature) across all command and role paths. Prove a blocked transition stays blocked without optional hooks. Exercise missing evidence, unsupported interception and direct API calls. |

Reuse `beadloom-6wn4` for creation and resume, `beadloom-76fp` for the writer,
`beadloom-bdnv` for explicit item binding and `beadloom-nxiy` for installation
isolation and `beadloom-ba9w.23` for actual Git hook discovery. Keep the
[roadmap](../../../ROADMAP.md) order. No additional tracker graph has been created for this RFC.

## Alternatives Considered

### Option A — Tracker comments as the only state

This minimises storage. Repeated comments, retained assignees and lost-response
ambiguity leave no reliable way to distinguish replay from new intent.

### Option B — A Git-tracked state file as the sole coordinator

It travels with a clone and reads well in a review. Two disconnected clones can
both grant a claim and discover the conflict only at merge. The same issue arises
with local replicas of the tracker.

### Option C — Require a hosted coordination service

A hosted service could arbitrate independent remote clients. A single host
with enforced privilege separation and protected integration can implement
the same contract. Both deployments must prove all three controls.

### Option D — Register native commands and hooks for every client

Native menus can improve discovery. They also require ongoing support for
different search paths, trust settings, event coverage and release schedules.
This cannot prove a client obeyed the instructions. The owner chose a single
conversion and retirement of these integrations.

### Option E — Keep two workflows during adoption

Parallel entry points would require maintained conversions between two sets of
rules, task bindings and write permissions. A single project switch allows a
fresh and a converted installation to share one decision path. The cost is a
maintenance window and a tested recovery set.

## Risks

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| A host cannot confine an editor or its children | High | High | Allow inspection only. Provide a verified isolated worker before enabling changes. |
| Two installations both claim authority | Medium | High | Verify a trusted binding, refuse automatic election and test disconnected copies. |
| A process dies between Beads and document writes | High | High | Persist intent, read each effect back and replay only missing effects. |
| An older client edits managed state | High | High | Refuse incompatible mutations and compare live state with the last acknowledged snapshot. |
| Independent review reveals author material | Medium | High | Filter all views at source and require a distinct verified reviewer before approval. |
| Local state is lost with a workstation | Medium | High | Back up the journal and evidence alongside the tracker and test restore and generation rotation. |
| A seemingly harmless write invalidates a reviewed candidate | Medium | High | Verify the actual head and scope again and require new evidence on change. |

## Open Questions

The owner approved implementation on 2026-12-16 after deciding Q2, Q7 and Q8.
The decisions below govern implementation. Production cutover and publication
require separate verification.

| # | Question | Decision |
|---|---|---|
| Q1 | How far does v1 guarantee exclusive writes? | Use one configured authority per project, with inspection only for disconnected copies, because two writable exports produced two owners. |
| Q2 | How should projects migrate? | Decided on 2026-12-16. One complete project-wide cutover. No parallel runtime or client compatibility layer. Restore the verified backup with the previous release for rollback. |
| Q3 | What happens when reviewer independence is unverifiable? | Record the gap and wait for an independent reviewer whenever policy requires one, because a client name cannot prove independence. |
| Q4 | What should the transports expose? | Use one CLI family under `beadloom flow`, with the same read and transition operations available through an optional MCP bridge. |
| Q5 | Where do shared rules and role duties live? | Use one versioned workflow resolved by Beadloom. No client-specific commands, discovery files or hooks are required for new projects. |
| Q6 | When may the tracker allocate assignments? | Only after approval of CONTEXT and PLAN together or of BRIEF, including on direct calls. The enrolled simplified route changes its current order. |
| Q7 | What can Beadloom guarantee? | Decided on 2026-12-16. Require guarded transitions, independently protected integration and isolated writes together. Refuse managed changes if any control is absent or unverified. |
| Q8 | Which project records are required? | Decided on 2026-12-16. Every SDD project maintains ROADMAP and Issues. No project-specific prefix or UX-only restriction. |

## Proposed delivery addendum for two source files

**Draft 4 · 21 December 2026 · `beadloom-j5k0`, `beadloom-sa7s.27`, `beadloom-m5jz` ·
separate review `beadloom-cjx4`.**

The owner requested this proposal for the 10.0.0 delivery and authorised
a local correction in the same signature function, regression testing
and a second review. The approval
dated 16 December covers the original design only. The existing
[Axes](#axes) remain in effect. This draft grants no additional write,
merge, migration or publication authority.

### Scope and exact inputs

Base `2f71bfa4f1698535730fe825291e951f68be3d03`. Both files must remain
regular Git files with mode `100644`. Digests are SHA-256 of raw file bytes.
The proposal covers only the deltas below. It excludes other changes
to these paths and every other path in their nodes.

| Path | Base digest | Proposed digest |
|---|---|---|
| `src/beadloom/__init__.py` | `23fc53ae6e4054ec2a3a4770bd6183511b03d8c1a303f4f3ea6f5488d855c0cb` | `07a5ed136c4fa9e8c3244572c5d2da7c912ced402a174420ad083a55d17c57bb` |
| `src/beadloom/doc_sync/surface.py` | `6a869fac2a6eef9e3b0eb43ab689260135d0a36be6c307d8f9e3fc111ae5ef0b` | `5e85a2cc7e5a4efdab7b45435da8ab4625f9f683419d7945ef0ad79474a1503f` |

1. **Version declaration.** Change only `__version__` from `9.0.0` to
   `10.0.0` for the private candidate. Hatch and the CLI derive their
   version from this declaration. The service root `beadloom` lies
   outside the original contexts. The impact derivation found no
   effect seed here. Check the version surface and compare the import,
   installed metadata and CLI of both distributions to the explicit
   target. No tag or release event follows.
2. **Flow signature, issue 555.** Limit this change to
   `flow_signature`. The reference reader must return its existing empty
   signature when file inspection, reading or parsing fails. Cover
   a denied file status check before the first read, invalid UTF-8,
   impossible dates, malformed YAML constructors and excessive nesting.
   A successful parse can still fail while serializing the value. Return
   the same empty signature on a supported serialization failure, including
   a recursion limit reached only at that stage. Preserve the normalized
   YAML digest for valid input and retain the original file bytes.
   The three original co-writer decisions exclude `doc-sync`. The current
   impact seeds are `each_graph_file` and `flow_signature`. Unresolved
   names and unread files preclude inferring full coverage from that analysis.

### Reader and schema boundaries

A signature describes a watched surface. It cannot certify validity or
grant write access. Verify failure of the parser and the serializer
separately. Exercise failed YAML construction for invalid booleans,
timestamps, empty numeric values and an unknown tag. Include a mapping
supplied to a timestamp constructor and a numeric scalar that overflows
during conversion. The signature must remain empty without revealing
any YAML content. Use a controlled dump failure so that the test does not depend on one Python
recursion depth. Compare a normal signature to the existing digest.

The following obligations belong to separate assignments within the
original workflow scope. They are prerequisites for delivery and confer
no additional source permissions under this proposal.

- `beadloom-thy5` and `beadloom-hdbo` cover root selection on initialized
  projects. An unreadable, oversized or non-mapping declaration must
  prevent legacy allocation. Verify no reservation file is created.
- `beadloom-sa7s.28` and `beadloom-bvtq` cover the [shared reader](../../../../../docs/domains/onboarding/features/flow-config/SPEC.md#reading-the-shared-file)
  and configuration command. A malformed input must produce a structured
  blocking finding without disclosing the source. A parsed value can
  still violate the applicable schema. Verify this separately with an
  unsupported tool and a nested tools value. In both failure modes
  `config-check --fix` must preserve the input and leave a missing
  guidance file absent. A protected path alone cannot establish
  repair eligibility. Test oversized input and a mixed work and tools
  declaration. Retest successful repair on valid input.

### Verification and decision

For the proposed tree recompute both base and candidate digests and
modes. Review the two diffs, their consumers and regression evidence.
Check valid YAML stability and invalid syntax, UTF-8, tags, dates and
nesting. Require a blocking diagnostic, preservation of original bytes
and successful recovery on correction. Run the existing surface,
malformed-flow and version tests. A different base, path, mode, digest
or behaviour requires renewed review.

The node-level scope check still flags these two changes. A prose
addendum cannot make it pass. Keep the existing decisions, including
the three exclusions, until the owner approves a reviewed scope change.
Do not enable either entire node to clear a finding. If the proposed
boundary cannot be enforced by the delivery plan, hold these files for
separately scoped changes. Require a fresh check of the actual delivery
revision and independent review of the full diff, including unowned paths.


## Application of the two-file delivery addendum

**22 December 2026.** The owner requested resolution of both delivery
findings with regression tests and independent review. This applies the
narrow boundary in [draft 4](#proposed-delivery-addendum-for-two-source-files)
to the 10.0.0 delivery only. The preceding text is preserved verbatim.
Its SHA-256 before this decision was
`539b43d8bf4be472a2f9f62d21e4019e017f6f9ddafd415c7b08461383335141`.

Both deltas in [the input table](#scope-and-exact-inputs) must be present
together. Require the exact base commit, original and candidate bytes,
regular Git modes, ownership and the approved scope decisions. Retain all
22 original Axes tables and all three exclusions of `doc-sync`. No
additional permission applies to either node, even for an adjacent
file. Any drift requires a new decision and independent review.

The [delivery plan](TRANSITION-PLAN.md#2-establish-the-release-input)
must verify the exact pair and apply the original scope check to the
remaining paths. Preserve the underlying node findings in the report.
A trusted copy of the enforcement code and its approved inputs must
be held separately from the candidate. A missing proof blocks delivery.
Recheck the immutable revision before integration. File scope alone
cannot authorise merge, deployment, conversion or publication.
