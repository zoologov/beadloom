# RFC: BDL-083 — Debt to zero

> **Status:** Approved
> **Created:** 2026-10-18

---

## Summary

Seven slices, one PR each, in the order the PRD's ruling 1 fixed: S1 the gates that lie, S2 the
monorepo on GitLab, S3 the re-measurement of every open entry, S4 the false-stale family, S5 the
original debt A–D, S6 the tooling baseline E–I, S7 the remaining beads and the recurrence that
keeps the count at zero. S1 and S2 are designed here to the bead; S3 produces the bead lists of
S4–S7, so those slices are designed when S3 closes, each as a PLAN section approved on its own.
The adopter's layout is rebuilt as a fixture in S1 and is the measurement of S2. The version is
MAJOR by three measured moves (D8).

## Axes

Derived, never authored. Eight targets, the modules of S1 and S2, derived by the Explore role on
2026-10-18 at `0f1cb9a3` and re-rendered verbatim by `beadloom impact <target> --section`; the
undecided originals are in `axes.md` beside this document. Every row is ruled below by the node's
role in the change, not by the axis it surfaced under. The co-writer rows of every table are the
same seven nodes reached through the YAML sinks `write_yaml_atomic` and `each_graph_file`; none
of the eight changes writes YAML, so they are ruled `no` once per table with that reason. Two
targets (`liveness.py`, `rooms.py`) reach no declared sink and their co-writer row is unresolved
by derivation. Nothing in `src/beadloom/tui/styles/*.tcss` was read (the TUI's four unread files);
they style a widget and carry no rule text, which is the reason the TUI rows are `no`.

Kept nodes, by slice: S1 — `cli-commands` (the hook templates, `ci`, `issue-number check`,
`scope-check`), `rule-engine` (liveness), `gate-ownership`, `declared-scope`, `ci-gate`,
`review-brief` (#344 by the shared base); S2 — `verdict-room`, `wave-plan`, `cli-commands`
(`rooms`, `clean-room`), `gate-coverage`, `ci-gate` (`_step_config_check`). Thirteen nodes over
the two slices: the full flow, as the PRD took it.

The targets of S3–S7 are derived when each slice's PLAN section is written; their axes are
appended to this section then, under the same rule.

### `src/beadloom/services/commands/docsync.py`


> **Derived by:** `beadloom impact src/beadloom/services/commands/docsync.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `flow_signature` (effect `serialises-yaml`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 2 name-defined-more-than-once, 50 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:249` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-sync | 1 — `src/beadloom/doc_sync/surface.py:199` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| callers | application | 1 — `src/beadloom/application/gate_document_pairs.py:147` | none | no | `gate_document_pairs` calls the README-pair summary; the hook text is not on that path |
| branches | cli-commands | `sync_check`: 4 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_pair_label`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_unverified_why`: 0 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_stale_remedies`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_build_sync_report`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_hook_type_check`: 0 branch(es), 1 exit form(s) | none | yes | the composed hook templates live here: the pre-push fail-safe (#326), `beadloom lint` for staged node paths (#326), the ruff leg's stderr and configuration (#327) |
| branches | cli-commands | `install_hooks`: 0 branch(es), 2 exit form(s) | none | yes | the composed hook templates live here: the pre-push fail-safe (#326), `beadloom lint` for staged node paths (#326), the ruff leg's stderr and configuration (#327) |
| branches | cli-commands | `pre_commit_hook_body`: 0 branch(es), 1 exit form(s) | none | yes | the composed hook templates live here: the pre-push fail-safe (#326), `beadloom lint` for staged node paths (#326), the ruff leg's stderr and configuration (#327) |
| branches | cli-commands | `_write_hook`: 0 branch(es), 0 exit form(s) | none | yes | the composed hook templates live here: the pre-push fail-safe (#326), `beadloom lint` for staged node paths (#326), the ruff leg's stderr and configuration (#327) |
| branches | cli-commands | `_remove_hooks`: 0 branch(es), 0 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_bd_statuses_from_list`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_bd_epic_prefixes`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_query_bd_beads`: 1 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_query_bd_statuses`: 1 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_jsonl_is_tracked`: 1 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_export_jsonl`: 1 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_restage_within_this_commit`: 1 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_repo_relative`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `active_sync`: 3 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_has_active_table`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_active_sync_check`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_rebased`: 0 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_emit_active_sync`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_echo_unresolved`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_echo_named_by_an_unresolved_row`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_echo_unlisted`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_echo_staging`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_grounded_pairs`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_report_attestation`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_mark_synced_noninteractive`: 4 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_report_left_stale`: 1 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_why_left`: 0 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_resolve_scope`: 1 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_named_pairs`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_reject_unknown`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `sync_update`: 4 branch(es), 8 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `rebase`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | application | `_document_pair_summary`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |


### `src/beadloom/graph/rules/liveness.py`


> **Derived by:** `beadloom impact src/beadloom/graph/rules/liveness.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 2 name-defined-more-than-once, 1 no-seed, 1 node-owns-unread-files, 36 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | unresolved: no declared sink is reached, so there is no commit point to co-write; the change adds none |
| callers | graph | 1 — `src/beadloom/graph/linter.py:233` | none | no | renders or forwards the finding text; the sentence changes, the channel does not. The TUI's 4 unread stylesheet files style a widget and carry no rule text |
| callers | rule-engine | 1 — `src/beadloom/graph/rules/__init__.py:248` | none | no | `__init__` registers the evaluator; the registration does not change |
| callers | site-generation | 2 — `src/beadloom/application/site/generate.py:130` | none | no | renders or forwards the finding text; the sentence changes, the channel does not. The TUI's 4 unread stylesheet files style a widget and carry no rule text |
| callers | tui | 16 — `src/beadloom/tui/app.py:69` | 4 — `src/beadloom/tui/styles/app.tcss` | no | renders or forwards the finding text; the sentence changes, the channel does not. The TUI's 4 unread stylesheet files style a widget and carry no rule text |
| branches | rule-engine | `_matcher_reason`: 2 branch(es), 6 exit form(s), over every call | none | yes | the liveness verdict for `forbid_import` is built here; it must tell a glob that can match nothing from one with nothing to ban now (#328) |
| branches | rule-engine | `_reasons_for_matchers`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_deny_reasons`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_require_reasons`: 2 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_cycle_reasons`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_forbid_edge_reasons`: 2 branch(es), 1 exit form(s), over every call | none | yes | the liveness verdict for `forbid_import` is built here; it must tell a glob that can match nothing from one with nothing to ban now (#328) |
| branches | rule-engine | `_layer_reasons`: 2 branch(es), 4 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_cardinality_reasons`: 2 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_unregistered_reasons`: 2 branch(es), 3 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_module_coverage_reasons`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_scenario_coverage_reasons`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_doc_area_reasons`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_summary_facts_reasons`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_suite_rule_reasons`: 5 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_reasons_for_rule`: 14 branch(es), 14 exit form(s), over every call | none | yes | the liveness verdict for `forbid_import` is built here; it must tell a glob that can match nothing from one with nothing to ban now (#328) |
| branches | rule-engine | `inert_rules`: 2 branch(es), 2 exit form(s), over every call | none | yes | the liveness verdict for `forbid_import` is built here; it must tell a glob that can match nothing from one with nothing to ban now (#328) |
| branches | rule-engine | `inert_rule_names`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `evaluate_rule_liveness`: 1 branch(es), 1 exit form(s), over every call | none | yes | the liveness verdict for `forbid_import` is built here; it must tell a glob that can match nothing from one with nothing to ban now (#328) |
| branches | rule-engine | `__init__`: 1 branch(es), 0 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `is_empty`: 0 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `tags`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `all_tags`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `matched`: 1 branch(es), 1 exit form(s), over every call | none | yes | the liveness verdict for `forbid_import` is built here; it must tell a glob that can match nothing from one with nothing to ban now (#328) |
| branches | rule-engine | `sources`: 1 branch(es), 1 exit form(s), over every call | none | yes | the liveness verdict for `forbid_import` is built here; it must tell a glob that can match nothing from one with nothing to ban now (#328) |
| branches | rule-engine | `edge_kind_count`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `live_edges_of_kinds`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `indexed_modules_under`: 1 branch(es), 1 exit form(s), over every call | none | yes | the liveness verdict for `forbid_import` is built here; it must tell a glob that can match nothing from one with nothing to ban now (#328) |
| branches | site-generation | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | graph | `_evaluate`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | rule-engine | `evaluate_all`: 34 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature |


### `src/beadloom/application/gate_ownership.py`


> **Derived by:** `beadloom impact src/beadloom/application/gate_ownership.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 2 name-defined-more-than-once, 8 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:249` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:180` | none | no | `run_ci_gate` passes the findings through; the signature holds |
| callers | cli-commands | 2 — `src/beadloom/services/commands/federation.py:545` | none | yes | the surfaces that print "owned by" (#329) |
| callers | site-generation | 1 — `src/beadloom/application/site/raw_html.py:106` | none | no | blast radius: the change edits no function of this node and the node owns nothing the change reaches |
| callers | version-surface | 1 — `src/beadloom/doc_sync/version_surface.py:248` | none | no | blast radius: the change edits no function of this node and the node owns nothing the change reaches |
| branches | gate-ownership | `derive_gate_ownership`: 1 branch(es), 4 exit form(s) | none | yes | ownership is attributed here; it moves from "a node covers the path" to "the bead changed the file", and the lines print the rule used (#329) |
| branches | gate-ownership | `_attribute`: 0 branch(es), 1 exit form(s) | none | yes | ownership is attributed here; it moves from "a node covers the path" to "the bead changed the file", and the lines print the rule used (#329) |
| branches | gate-ownership | `_owner_of`: 0 branch(es), 2 exit form(s) | none | yes | ownership is attributed here; it moves from "a node covers the path" to "the bead changed the file", and the lines print the rule used (#329) |
| branches | gate-ownership | `_node_of`: 0 branch(es), 4 exit form(s) | none | yes | ownership is attributed here; it moves from "a node covers the path" to "the bead changed the file", and the lines print the rule used (#329) |
| branches | gate-ownership | `_located_paths`: 0 branch(es), 2 exit form(s) | none | yes | ownership is attributed here; it moves from "a node covers the path" to "the bead changed the file", and the lines print the rule used (#329) |
| branches | gate-ownership | `_documented_nodes`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | gate-ownership | `gate_ownership_lines`: 0 branch(es), 3 exit form(s) | none | yes | ownership is attributed here; it moves from "a node covers the path" to "the bead changed the file", and the lines print the rule used (#329) |
| branches | gate-ownership | `_unowned_lines`: 0 branch(es), 2 exit form(s) | none | yes | ownership is attributed here; it moves from "a node covers the path" to "the bead changed the file", and the lines print the rule used (#329) |
| branches | gate-ownership | `_claimed_clause`: 0 branch(es), 2 exit form(s) | none | yes | ownership is attributed here; it moves from "a node covers the path" to "the bead changed the file", and the lines print the rule used (#329) |
| branches | gate-ownership | `_unread_lines`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | gate-ownership | `owned`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | gate-ownership | `unowned`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | gate-ownership | `unattributed`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | gate-ownership | `none_owned`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | gate-ownership | `by_bead`: 0 branch(es), 1 exit form(s) | none | yes | ownership is attributed here; it moves from "a node covers the path" to "the bead changed the file", and the lines print the rule used (#329) |
| branches | ci-gate | `run_ci_gate`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | site-generation | `_opening_tag`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | version-surface | `read_version_surface`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_gate_ownership_lines`: 0 branch(es), 2 exit form(s), from a caller's seat | none | yes | the GitHub and rich surfaces of the attribution print the rule it was made by (#329) |
| branches | cli-commands | `_gate_ownership_notices`: 0 branch(es), 3 exit form(s), from a caller's seat | none | yes | the GitHub and rich surfaces of the attribution print the rule it was made by (#329) |


### `src/beadloom/application/declared_scope.py`


> **Derived by:** `beadloom impact src/beadloom/application/declared_scope.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 6 name-defined-more-than-once, 20 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:249` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| callers | agent-prime | 1 — `src/beadloom/onboarding/scanner/alias_scan.py:207` | none | no | blast radius: the change edits no function of this node and the node owns nothing the change reaches |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:933` | none | yes | `_step_scope_check` prints the base and the count of files attributed to the parent branch (#330); with #300 it resolves the pull request's branch in CI |
| callers | cli-commands | 5 — `src/beadloom/services/commands/docsync.py:78` | none | yes | `scope_check` gains `--base`; `sync_check --since` keeps its own ref |
| callers | document-pairs | 3 — `src/beadloom/doc_sync/document_pairs.py:410` | none | no | blast radius: the change edits no function of this node and the node owns nothing the change reaches |
| callers | flow-guards | 1 — `src/beadloom/application/guards/evaluation.py:86` | none | no | `evaluate_guard` reads the work item of the branch, not the base |
| callers | flow-suppression | 1 — `src/beadloom/onboarding/flow_suppression.py:130` | none | no | blast radius: the change edits no function of this node and the node owns nothing the change reaches |
| callers | git-activity | 1 — `src/beadloom/infrastructure/git_activity.py:196` | none | no | blast radius: the change edits no function of this node and the node owns nothing the change reaches |
| callers | graph-diff | 1 — `src/beadloom/graph/diff.py:510` | none | no | blast radius: the change edits no function of this node and the node owns nothing the change reaches |
| callers | graph-loader | 2 — `src/beadloom/graph/loader.py:154` | none | no | blast radius: the change edits no function of this node and the node owns nothing the change reaches |
| callers | review-brief | 1 — `src/beadloom/application/review_brief/reachability.py:222` | none | yes | the brief takes its base from the same derivation, so #344's trunk base moves with it; the dev bead confirms by the callers of `trunk_ref` before its first commit |
| callers | rule-engine | 3 — `src/beadloom/graph/rules/scenario_coverage.py:66` | none | no | blast radius: the change edits no function of this node and the node owns nothing the change reaches |
| branches | declared-scope | `trunk_ref`: 1 branch(es), 1 exit form(s) | none | yes | the base of the judgement: merge-base with the parent branch, `--base`, trunk as the fallback, the base in the header (#330) |
| branches | declared-scope | `work_item_of_branch`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | declared-scope | `scope_of_branch`: 1 branch(es), 5 exit form(s) | none | yes | the base of the judgement: merge-base with the parent branch, `--base`, trunk as the fallback, the base in the header (#330) |
| branches | declared-scope | `scope_check`: 1 branch(es), 3 exit form(s) | none | yes | the base of the judgement: merge-base with the parent branch, `--base`, trunk as the fallback, the base in the header (#330) |
| branches | declared-scope | `_key`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | declared-scope | `_node_contexts`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | declared-scope | `_target_nodes`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | declared-scope | `work_item_axes`: 1 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | declared-scope | `_section_of`: 1 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | declared-scope | `_undecided`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | declared-scope | `_unattributed`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | declared-scope | `checked`: 0 branch(es), 1 exit form(s) | none | yes | the base of the judgement: merge-base with the parent branch, `--base`, trunk as the fallback, the base in the header (#330) |
| branches | declared-scope | `describe`: 0 branch(es), 2 exit form(s) | none | yes | the base of the judgement: merge-base with the parent branch, `--base`, trunk as the fallback, the base in the header (#330) |
| branches | ci-gate | `_step_scope_check`: 1 branch(es), 3 exit form(s), from a caller's seat | none | yes | same |
| branches | flow-guards | `evaluate_guard`: 1 branch(es), 7 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | review-brief | `work_item_documents_channel`: 0 branch(es), 5 exit form(s), from a caller's seat | none | yes | same |
| branches | document-pairs | `_row_count_findings`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | document-pairs | `_kind_findings`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | document-pairs | `_unpaired`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | graph-diff | `_render_duplicates`: 0 branch(es), 0 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | graph-loader | `load_graph`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | graph-loader | `describe`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | graph-loader | `describe`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_matcher_description`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_node_leg`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | rule-engine | `_dead_reason`: 0 branch(es), 5 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | git-activity | `activity_history_note`: 0 branch(es), 3 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | flow-suppression | `render_suppression_notice`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | agent-prime | `_object_entries`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `sync_check`: 4 branch(es), 2 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_surface_lines`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `scope_check`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | `--base` and the printed base (#330) |
| branches | cli-commands | `_emit_filter`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `waves`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |


### `src/beadloom/application/gate.py`


> **Derived by:** `beadloom impact src/beadloom/application/gate.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `flow_signature` (effect `serialises-yaml`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 11 dynamic-dispatch, 4 name-defined-more-than-once, 75 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:249` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-sync | 1 — `src/beadloom/doc_sync/surface.py:199` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| callers | agent-prime | 2 — `src/beadloom/onboarding/scanner/jvm_layout.py:411` | none | no | calls the Gate or a helper of it; the result type gains a status and loses nothing |
| callers | axes-section | 1 — `src/beadloom/doc_sync/axes_section.py:247` | none | no | calls the Gate or a helper of it; the result type gains a status and loses nothing |
| callers | cli-commands | 3 — `src/beadloom/services/commands/federation.py:418` | none | yes | `ci` writes the verdict through a pipe that may be non-blocking: the write survives EAGAIN and a crash is reported as a crash (#226, `beadloom-jwfc`) |
| callers | flow-guards | 4 — `src/beadloom/application/guards/checks/bead_claimed.py:48` | none | no | calls the Gate or a helper of it; the result type gains a status and loses nothing |
| callers | mcp-server | 1 — `src/beadloom/services/mcp_server.py:889` | none | no | calls the Gate or a helper of it; the result type gains a status and loses nothing |
| callers | wave-plan | 1 — `src/beadloom/application/waves/media_checks.py:240` | none | no | calls the Gate or a helper of it; the result type gains a status and loses nothing |
| branches | ci-gate | `_run_doctor_checks`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_run_audit`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `run_ci_gate`: 1 branch(es), 1 exit form(s) | none | yes | the per-step exception boundary and the `ERROR` status (#318), so a crash in one step is a named step and not an aborted run |
| branches | ci-gate | `_step_reindex`: 1 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `lint_step`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_step_sync_check`: 1 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_sync_shape_finding`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_sync_summary`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_excused_clause`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_step_docs_audit`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_audit_summary`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_step_docs_quality`: 1 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_convention_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_step_issue_numbers`: 0 branch(es), 5 exit form(s) | none | yes | the summary states the open count by severity and the age rule (goal 8, S7) |
| branches | ci-gate | `_issue_number_summary`: 0 branch(es), 1 exit form(s) | none | yes | same |
| branches | ci-gate | `_issue_number_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_step_doc_spaces`: 1 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_named`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_doc_space_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_doc_quality_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_step_scope_check`: 1 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_scope_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_step_config_check`: 0 branch(es), 2 exit form(s) | none | yes | one verdict in a room, a worktree and the checkout, with the inputs and the comparison named (#334) |
| branches | ci-gate | `_step_doctor`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_doctor_summary`: 0 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_step_federate`: 0 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_simple_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_sync_finding`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_pair_clause`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_sync_unverified_finding`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_surface_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_audit_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_config_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_site_config_findings`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_activity_setting_findings`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_import_alias_findings`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_config_block_findings`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_mutation_scope_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_doctor_finding`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `_gate_failure_finding`: 0 branch(es), 1 exit form(s) | none | yes | the per-step exception boundary and the `ERROR` status (#318), so a crash in one step is a named step and not an aborted run |
| branches | ci-gate | `ok`: 0 branch(es), 1 exit form(s) | none | yes | the per-step exception boundary and the `ERROR` status (#318), so a crash in one step is a named step and not an aborted run |
| branches | ci-gate | `findings`: 0 branch(es), 1 exit form(s) | none | yes | the per-step exception boundary and the `ERROR` status (#318), so a crash in one step is a named step and not an aborted run |
| branches | flow-guards | `check_bead_claimed`: 1 branch(es), 3 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | flow-guards | `check_working_branch`: 1 branch(es), 3 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | flow-guards | `_could_not_run`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | flow-guards | `_error_verdict`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | wave-plan | `_graph_drift_detail`: 2 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | axes-section | `_row`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_root_module_clusters`: 2 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_module_cluster`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | cli-commands | `ci`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | same (#226) |
| branches | cli-commands | `_lines`: 1 branch(es), 5 exit form(s), from a caller's seat | none | yes | same (#226) |
| branches | cli-commands | `_verdict_on_the_generated_graph`: 2 branch(es), 2 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | mcp-server | `handle_complete_bead`: 2 branch(es), 4 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |


### `src/beadloom/services/commands/issue_number.py`


> **Derived by:** `beadloom impact src/beadloom/services/commands/issue_number.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 4 name-defined-more-than-once, 7 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:249` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| callers | agent-prime | 2 — `src/beadloom/onboarding/scanner/jvm_layout.py:411` | none | no | calls a shared helper of this module (`_lines`, `_named`), not `check` |
| callers | axes-section | 1 — `src/beadloom/doc_sync/axes_section.py:247` | none | no | calls a shared helper of this module (`_lines`, `_named`), not `check` |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:775` | none | no | calls a shared helper of this module (`_lines`, `_named`), not `check` |
| callers | cli-commands | 5 — `src/beadloom/services/commands/clean_room.py:315` | none | no | sibling commands share the helpers; `check` alone changes |
| callers | flow-guards | 3 — `src/beadloom/application/guards/evaluation.py:86` | none | no | calls a shared helper of this module (`_lines`, `_named`), not `check` |
| callers | site-generation | 7 — `src/beadloom/application/site/markdown_positions.py:266` | none | no | calls a shared helper of this module (`_lines`, `_named`), not `check` |
| callers | wave-plan | 1 — `src/beadloom/application/waves/media_checks.py:240` | none | no | calls a shared helper of this module (`_lines`, `_named`), not `check` |
| branches | cli-commands | `issue_number`: 0 branch(es), 0 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `allocate`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_refuse`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `check`: 1 branch(es), 1 exit form(s) | none | yes | a declared log that cannot be read exits non-zero, as the Gate step does (#331) |
| branches | cli-commands | `_exit_code`: 0 branch(es), 2 exit form(s) | none | yes | a declared log that cannot be read exits non-zero, as the Gate step does (#331) |
| branches | cli-commands | `_payload`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_named`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_refused_lines`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_refusal_lines`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `_undetermined_lines`: 0 branch(es), 1 exit form(s) | none | yes | a declared log that cannot be read exits non-zero, as the Gate step does (#331) |
| branches | cli-commands | `_lines`: 1 branch(es), 5 exit form(s) | none | yes | a declared log that cannot be read exits non-zero, as the Gate step does (#331) |
| branches | ci-gate | `_step_doc_spaces`: 1 branch(es), 3 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | flow-guards | `evaluate_guard`: 1 branch(es), 7 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | flow-guards | `_could_not_run`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | flow-guards | `_error_verdict`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `_locate_lines`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `_locate_html_block`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `_locate_definition`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `_code_block`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `_definition`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `_checked`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `read`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | wave-plan | `_graph_drift_detail`: 2 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | axes-section | `_row`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_root_module_clusters`: 2 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_module_cluster`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | cli-commands | `_finish`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `mutation`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `rooms`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `typed_surface`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |
| branches | cli-commands | `version_surface`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |


### `src/beadloom/application/rooms.py`


> **Derived by:** `beadloom impact src/beadloom/application/rooms.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 2 name-defined-more-than-once, 1 no-seed, 1 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | unresolved: no declared sink is reached, so there is no commit point to co-write; the change adds none |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:180` | none | no | reads the census result; the result gains a source and a skip reason, loses nothing |
| callers | cli-commands | 4 — `src/beadloom/services/commands/federation.py:499` | none | yes | `rooms` and `_gate_room_lines` print the census; they must print the named skip (#332) |
| callers | gate-coverage | 1 — `src/beadloom/application/gate_coverage.py:225` | none | yes | `_read_pipeline` reads the pipeline the census derives legs from; the GitLab source must reach it or coverage reports over the GitHub file alone |
| callers | mcp-server | 1 — `src/beadloom/services/mcp_server.py:836` | none | no | reads the census result; the result gains a source and a skip reason, loses nothing |
| callers | mutation-scope | 1 — `src/beadloom/application/mutation_scope/score.py:125` | none | no | reads the census result; the result gains a source and a skip reason, loses nothing |
| callers | source-derivation | 2 — `src/beadloom/application/source_derivation/call_graph.py:95` | none | no | reads the census result; the result gains a source and a skip reason, loses nothing |
| callers | wave-plan | 2 — `src/beadloom/application/waves/clean_room.py:309` | none | yes | `build_room` and `extras_a_room_installs` take the environment from the found project (#333, #311) |
| branches | verdict-room | `codec_in_force`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `requested_locale_name`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `codec_of_locale_name`: 1 branch(es), 3 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `locale_dimensions`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `current_room`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `room_line`: 4 branch(es), 1 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `_locale_clause`: 0 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `derive_declared_rooms`: 1 branch(es), 1 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `_read_packaging`: 2 branch(es), 2 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `_floor_clause`: 0 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `project_distribution`: 1 branch(es), 2 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `canonical_distribution`: 1 branch(es), 1 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `_installed_distributions`: 2 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_distributions`: 2 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_find_distribution`: 2 branch(es), 3 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_declared_requirements`: 2 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_record_requirement`: 7 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_closure`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `extras_satisfied_by`: 2 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `installed_extras`: 6 branch(es), 3 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_leg_extras`: 4 branch(es), 3 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `typed_extras_of_job`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `declared_extra_names`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `leg_installs`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_extras_of_command`: 3 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_uv_sync_extras`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_pip_project_extras`: 2 branch(es), 3 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_read_workflows`: 3 branch(es), 2 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `load_jobs`: 1 branch(es), 4 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `_rooms_of_job`: 3 branch(es), 2 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `_runs_on_of`: 3 branch(es), 3 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `_matrix_os_key`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_matrix_of`: 3 branch(es), 2 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `_canonical`: 0 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_combinations`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_resolve_runs_on`: 3 branch(es), 4 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `take_census`: 3 branch(es), 1 exit form(s), over every call | none | yes | `.gitlab-ci.yml` becomes a source of legs and Python projects are found under `scan_paths` by `**/pyproject.toml` (#332); a CI the census cannot read is a named skip, not `0 of 0` |
| branches | verdict-room | `_room_with_extras`: 1 branch(es), 2 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_compare`: 11 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_no_codec_note`: 0 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_locale_difference`: 2 branch(es), 5 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_extras_difference`: 3 branch(es), 3 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `_platform_of`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `label`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `label`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `entered`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | verdict-room | `not_entered`: 1 branch(es), 1 exit form(s), over every call | none | no | same node or caller's seat, a function the change does not edit |
| branches | ci-gate | `run_ci_gate`: 2 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | gate-coverage | `_read_pipeline`: 2 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | same |
| branches | mutation-scope | `describe_room`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | source-derivation | `names_that_reach`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | source-derivation | `names_reached_from`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | wave-plan | `build_room`: 3 branch(es), 4 exit form(s), over every call, from a caller's seat | none | yes | same |
| branches | wave-plan | `extras_a_room_installs`: 4 branch(es), 3 exit form(s), over every call, from a caller's seat | none | yes | same |
| branches | cli-commands | `_gate_room_lines`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | same |
| branches | cli-commands | `_format_gate_github`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | same |
| branches | cli-commands | `rooms`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | same |
| branches | cli-commands | `_human`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | same |
| branches | mcp-server | `_verdict_room`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |


### `src/beadloom/application/waves/clean_room.py`


> **Derived by:** `beadloom impact src/beadloom/application/waves/clean_room.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `flow_signature` (effect `serialises-yaml`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 1 dynamic-dispatch, 6 name-defined-more-than-once, 9 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:249` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-sync | 1 — `src/beadloom/doc_sync/surface.py:199` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| callers | application | 1 — `src/beadloom/application/import_aliases.py:106` | none | no | calls `room_path` or `room_owner`; neither changes |
| callers | cli-commands | 2 — `src/beadloom/services/commands/clean_room.py:233` | none | yes | `clean_room` prints the "Measure in the room" hint from the project found, not from a template (#333) |
| callers | flow-guards | 1 — `src/beadloom/application/guards/invocation.py:282` | none | no | calls `room_path` or `room_owner`; neither changes |
| callers | graph | 3 — `src/beadloom/graph/go_modules.py:128` | none | no | calls `room_path` or `room_owner`; neither changes |
| callers | role-map | 2 — `src/beadloom/onboarding/role_map.py:350` | none | no | calls `room_path` or `room_owner`; neither changes |
| branches | wave-plan | `room_path`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | wave-plan | `room_owner`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | wave-plan | `room_request`: 0 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | wave-plan | `_record`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | wave-plan | `_names`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | wave-plan | `room_invocation`: 0 branch(es), 1 exit form(s) | none | yes | the environment from the found project's `uv.lock` and the hint derived from it (#333, #311); a carried path the tree no longer holds is a deletion in the room (#335) |
| branches | wave-plan | `_interpreter`: 0 branch(es), 3 exit form(s) | none | yes | the environment from the found project's `uv.lock` and the hint derived from it (#333, #311); a carried path the tree no longer holds is a deletion in the room (#335) |
| branches | wave-plan | `build_room`: 1 branch(es), 4 exit form(s) | none | yes | the environment from the found project's `uv.lock` and the hint derived from it (#333, #311); a carried path the tree no longer holds is a deletion in the room (#335) |
| branches | wave-plan | `_remembering`: 0 branch(es), 2 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | wave-plan | `_environment`: 1 branch(es), 2 exit form(s) | none | yes | the environment from the found project's `uv.lock` and the hint derived from it (#333, #311); a carried path the tree no longer holds is a deletion in the room (#335) |
| branches | wave-plan | `_refuse_the_room`: 0 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | wave-plan | `_refuse_the_request`: 0 branch(es), 2 exit form(s) | none | yes | the environment from the found project's `uv.lock` and the hint derived from it (#333, #311); a carried path the tree no longer holds is a deletion in the room (#335) |
| branches | wave-plan | `_refuse_carried`: 0 branch(es), 4 exit form(s) | none | yes | the environment from the found project's `uv.lock` and the hint derived from it (#333, #311); a carried path the tree no longer holds is a deletion in the room (#335) |
| branches | wave-plan | `_occupied`: 0 branch(es), 3 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | wave-plan | `_refused`: 0 branch(es), 1 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | wave-plan | `_head_commit`: 1 branch(es), 2 exit form(s) | none | yes | the environment from the found project's `uv.lock` and the hint derived from it (#333, #311); a carried path the tree no longer holds is a deletion in the room (#335) |
| branches | wave-plan | `_archive_head`: 1 branch(es), 0 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | wave-plan | `_within`: 0 branch(es), 1 exit form(s) | none | yes | the environment from the found project's `uv.lock` and the hint derived from it (#333, #311); a carried path the tree no longer holds is a deletion in the room (#335) |
| branches | wave-plan | `_carry`: 0 branch(es), 1 exit form(s) | none | yes | the environment from the found project's `uv.lock` and the hint derived from it (#333, #311); a carried path the tree no longer holds is a deletion in the room (#335) |
| branches | wave-plan | `_write_marker`: 0 branch(es), 0 exit form(s) | none | no | same node or caller's seat, a function the change does not edit |
| branches | flow-guards | `run_invocation`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | application | `_entry`: 0 branch(es), 4 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | graph | `_local_replacements`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | graph | `_workspaces`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | graph | `_directory`: 0 branch(es), 4 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-map | `_designations`: 0 branch(es), 0 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-map | `_inferred_rosters`: 0 branch(es), 0 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | cli-commands | `clean_room`: 1 branch(es), 0 exit form(s), from a caller's seat | none | yes | same |
| branches | cli-commands | `waves`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | same node or caller's seat, a function the change does not edit |

### S4 — the false-stale family (appended 2026-10-21)

The eight seeds below are the modules S4's beads landed in or declare (`beadloom impact <path> --section`, derived at `f73bd317` on 2026-10-21, after waves 1–5). Rows are ruled from two facts: the nodes whose files S4 already changed (`git diff --name-only 68e8aa8d f73bd317 -- src` resolved by `get_file_owner`) and the `refs:` the remaining S4 beads declare (`rq15`, `zl7e`, `su66`, `ba9w.30`, `ba9w.31`). A `no` row is blast radius S4T re-measures, not a site S4 edits. A ninth seed, `axes_section.py`, was appended on 2026-10-21 after `zuby` (#316) landed at `33a7a183`: the nodes it changed and the node `ovc9` (#368) declares are ruled in, the rest out. A tenth table for the viewer (`site_scaffold/.vitepress/theme`) is written by hand after `ba9w.31` landed at `c20ef172`, because the derivation cannot read JavaScript; the `context-builder` and `mcp-server` rows were ruled in the same day for the readers #338 changed. The `doc-indexer` rows of the `engine.py` seed were ruled in on 2026-10-21 under the #370 ruling (the document's hash is one of the sites), and an eleventh seed, `src/beadloom/application/instrument.py`, was derived the same day at `0f504a9b` for #374 (`beadloom-ub74`), its `application` rows the work site. S1–S3 ran without this section, which is why the hook and the Gate's scope-check named 19 S4 paths as outside the declared axes before it was written.

### `src/beadloom/doc_sync/engine.py`


> **Derived by:** `beadloom impact src/beadloom/doc_sync/engine.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `flow_signature` (effect `serialises-yaml`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 2 name-defined-more-than-once, 1 node-owns-unread-files, 23 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | S4 work site — #362 (`r9t5`) changed `prime.py` |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:258` | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | yes | S4 work site — `ba9w.31` (#338 clause 3) declares it |
| co-writers | doc-sync | 1 — `src/beadloom/doc_sync/surface.py:199` | none | yes | S4 work site — #346 added `symbol_surface.py` |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| callers | ci-gate | 2 — `src/beadloom/application/gate.py:397` | none | yes | S4 work site — #362 changed `gate.py` |
| callers | cli-commands | 9 — `src/beadloom/services/commands/docsync.py:89` | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| callers | doctor | 2 — `src/beadloom/application/doctor.py:190` | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| callers | graph-diff | 1 — `src/beadloom/graph/diff.py:222` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | mcp-server | 2 — `src/beadloom/services/mcp_server.py:169` | none | yes | S4 work site — `ba9w.31` (#338 clause 3) changed `mcp_server.py` (the MCP `why` tool carries `edge_from_tests`) |
| callers | reindex | 5 — `src/beadloom/application/reindex/full.py:80` | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| callers | site-generation | 1 — `src/beadloom/application/site/published_docs.py:182` | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| callers | tui | 1 — `src/beadloom/tui/data_providers.py:215` | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | sync-check | `_compute_symbols_hash`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_annotated_files_by_ref`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_code_files_of`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `build_sync_state`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `find_unchecked_doc_nodes`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_unchecked_reason`: 0 branch(es), 3 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_file_hash`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `attestation_clears`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `content_remedy`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_exempt_reason`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_own_file_move`: 0 branch(es), 3 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_files_whose_symbols_moved`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_symbol_drift_verdict`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_missing_side`: 0 branch(es), 3 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_corroborate_with_git`: 0 branch(es), 3 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `check_sync`: 1 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_validate_git_ref`: 1 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_file_content_at_ref`: 1 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_hash_text`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `check_sync_since`: 1 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `mark_synced`: 0 branch(es), 0 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `pairs_of_ref`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `attest_ref`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `mark_synced_by_ref`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_resolve_reference_docs_dir`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_discover_reference_docs`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `build_reference_state`: 1 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `check_reference_drift`: 1 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `describe_reference_doc`: 1 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `mark_reference_synced`: 1 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_file_annotation_ref_ids`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_tracked_paths_from_doc`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_doc_paths_by_ref_id`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_children_by_parent`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_sync_paths_by_ref_id`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_symbol_paths_by_ref_id`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_indexed_code_paths_by_owner`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `check_source_coverage`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `check_doc_coverage`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | doctor | `_check_symbol_drift`: 0 branch(es), 4 exit form(s), from a caller's seat | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_source_coverage`: 0 branch(es), 4 exit form(s), from a caller's seat | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | ci-gate | `_step_sync_check`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #362 changed `gate.py` |
| branches | ci-gate | `_sync_finding`: 0 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #362 changed `gate.py` |
| branches | reindex | `reindex`: 3 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `incremental_reindex`: 7 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `_node_in_drift`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `_file_facts`: 0 branch(es), 3 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `_build_initial_sync_state`: 0 branch(es), 0 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | site-generation | `build_published_docs`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | graph-diff | `compute_diff`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | cli-commands | `sync_check`: 4 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_stale_remedies`: 0 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_mark_synced_noninteractive`: 4 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_report_left_stale`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_why_left`: 0 branch(es), 3 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_resolve_scope`: 1 branch(es), 3 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_named_pairs`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `sync_update`: 4 branch(es), 8 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_stale_pairs`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | mcp-server | `handle_sync_check`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — `ba9w.31` (#338 clause 3) changed `mcp_server.py` (the MCP `why` tool carries `edge_from_tests`) |
| branches | mcp-server | `handle_mark_synced`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — `ba9w.31` (#338 clause 3) changed `mcp_server.py` (the MCP `why` tool carries `edge_from_tests`) |
| branches | tui | `refresh`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 1 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 1 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |

### `src/beadloom/doc_sync/symbol_surface.py`


> **Derived by:** `beadloom impact src/beadloom/doc_sync/symbol_surface.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 name-defined-more-than-once, 1 no-seed

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | agentic-flow-setup | 2 — `src/beadloom/onboarding/agentic_flow_setup.py:294` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | reindex | 1 — `src/beadloom/application/reindex/sync_state.py:112` | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| callers | role-adapters | 1 — `src/beadloom/onboarding/role_adapters.py:76` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | sync-check | 5 — `src/beadloom/doc_sync/engine.py:52` | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | doc-sync | `annotated_symbols`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #346 added `symbol_surface.py` |
| branches | doc-sync | `file_surface`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #346 added `symbol_surface.py` |
| branches | doc-sync | `record`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #346 added `symbol_surface.py` |
| branches | doc-sync | `read_recorded`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #346 added `symbol_surface.py` |
| branches | doc-sync | `_is_symbol`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #346 added `symbol_surface.py` |
| branches | doc-sync | `describe_move`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #346 added `symbol_surface.py` |
| branches | reindex | `_file_facts`: 1 branch(es), 3 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | sync-check | `_compute_symbols_hash`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_own_file_move`: 3 branch(es), 3 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_files_whose_symbols_moved`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `mark_synced`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `attest_ref`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | agentic-flow-setup | `_scaffold_composed`: 4 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | agentic-flow-setup | `_scaffold_core`: 6 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | role-adapters | `generate_adapters`: 2 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |

### `src/beadloom/application/reindex/incremental.py`


> **Derived by:** `beadloom impact src/beadloom/application/reindex/incremental.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `flow_signature` (effect `serialises-yaml`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 2 call-through-a-variable, 1 name-defined-more-than-once, 1 node-owns-unread-files, 37 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | S4 work site — #362 (`r9t5`) changed `prime.py` |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:258` | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | yes | S4 work site — `ba9w.31` (#338 clause 3) declares it |
| co-writers | doc-sync | 1 — `src/beadloom/doc_sync/surface.py:199` | none | yes | S4 work site — #346 added `symbol_surface.py` |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:310` | none | yes | S4 work site — #362 changed `gate.py` |
| callers | cli-commands | 1 — `src/beadloom/services/commands/index_ops.py:40` | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| callers | mcp-server | 1 — `src/beadloom/services/mcp_server.py:99` | none | yes | S4 work site — `ba9w.31` (#338 clause 3) changed `mcp_server.py` (the MCP `why` tool carries `edge_from_tests`) |
| callers | tui | 1 — `src/beadloom/tui/app.py:330` | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| callers | watcher | 1 — `src/beadloom/application/watcher.py:112` | none | yes | S4 work site — #376: the watcher reads the index's one extension list (`beadloom-gzla`, ruled in 2026-10-21); #377 (`beadloom-ywff`) makes it watch the scan paths |
| branches | reindex | `incremental_reindex`: 7 branch(es), 2 exit form(s) | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `_refresh_imports`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | ci-gate | `_step_reindex`: 1 branch(es), 3 exit form(s), from a caller's seat | none | yes | S4 work site — #362 changed `gate.py` |
| branches | watcher | `watch`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | the same ruling (`beadloom-gzla`, `beadloom-ywff`) |
| branches | cli-commands | `reindex`: 1 branch(es), 0 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | mcp-server | `_ensure_fresh_index`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — `ba9w.31` (#338 clause 3) changed `mcp_server.py` (the MCP `why` tool carries `edge_from_tests`) |
| branches | tui | `action_reindex`: 1 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |

### `src/beadloom/infrastructure/repository.py`


> **Derived by:** `beadloom impact src/beadloom/infrastructure/repository.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 7 name-defined-more-than-once, 1 no-seed, 1 node-owns-unread-files

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | agent-prime | 2 — `src/beadloom/onboarding/scanner/expo_layout.py:206` | none | yes | S4 work site — #362 (`r9t5`) changed `prime.py` |
| callers | cache | 1 — `src/beadloom/context_oracle/cache.py:26` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:493` | none | yes | S4 work site — #362 changed `gate.py` |
| callers | cli-commands | 7 — `src/beadloom/services/commands/docsync.py:545` | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| callers | code-indexer | 2 — `src/beadloom/context_oracle/code_indexer.py:582` | none | yes | S4 work site — `rq15` (#338) declares it |
| callers | console-streams | 1 — `src/beadloom/infrastructure/console_streams.py:233` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | context-builder | 1 — `src/beadloom/context_oracle/builder.py:383` | none | yes | S4 work site — #338 changed `builder.py` (`rq15`: `ctx --json` carries `from_tests`; `ba9w.31`: `ctx` lists test edges under `### Test edges`) |
| callers | context-oracle | 1 — `src/beadloom/context_oracle/vue_sfc.py:53` | none | yes | S4 work site — `ba9w.31` declares it |
| callers | debt-report | 3 — `src/beadloom/application/debt_report/collect.py:50` | none | yes | S4 work site — #362 changed `collect.py`, `render.py` |
| callers | doc-generator | 1 — `src/beadloom/onboarding/doc_generator.py:801` | none | yes | S4 work site — `ba9w.31` (#338 clause 3) declares it |
| callers | doc-indexer | 1 — `src/beadloom/doc_sync/doc_indexer.py:216` | none | yes | the owner's ruling of 2026-10-21 on #370: every freshness hash comes from one function over the bytes, and `_insert_document` writes `docs.hash` from the document's text — `beadloom-tvap` routes it through `content_digest` (ruled in 2026-10-21) |
| callers | doc-sync | 1 — `src/beadloom/doc_sync/surface.py:228` | none | yes | S4 work site — #346 added `symbol_surface.py` |
| callers | file-owner | 2 — `src/beadloom/infrastructure/file_owner.py:83` | none | yes | S4 work site — #342 (`kela`) created the component |
| callers | flow-guards | 1 — `src/beadloom/application/guards/firing.py:160` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | flow-manifest | 1 — `src/beadloom/onboarding/flow_manifest.py:67` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | gate-ownership | 1 — `src/beadloom/application/gate_ownership.py:353` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | graph | 2 — `src/beadloom/graph/expo_modules.py:172` | none | yes | S4 work site — `ba9w.31` declares it |
| callers | health | 1 — `src/beadloom/infrastructure/health.py:32` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | ignore-block | 1 — `src/beadloom/onboarding/ignore_block.py:301` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | impact | 2 — `src/beadloom/application/impact/boundary.py:70` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | import-resolver | 6 — `src/beadloom/graph/import_resolver.py:714` | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| callers | mcp-server | 1 — `src/beadloom/services/mcp_server.py:189` | none | yes | S4 work site — `ba9w.31` (#338 clause 3) changed `mcp_server.py` (the MCP `why` tool carries `edge_from_tests`) |
| callers | mutation-scope | 2 — `src/beadloom/application/mutation_scope/change.py:164` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | reindex | 9 — `src/beadloom/application/reindex/enrichment.py:137` | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| callers | review-brief | 2 — `src/beadloom/application/review_brief/assembly.py:59` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | route-extraction | 12 — `src/beadloom/context_oracle/route_extractor.py:177` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | rule-engine | 5 — `src/beadloom/graph/rules/attribution.py:105` | none | yes | S4 work site — `rq15` (#338) declares it: the `test_edges` key |
| callers | sdl | 1 — `src/beadloom/graph/sdl.py:87` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | site-generation | 8 — `src/beadloom/application/site/architecture_view.py:257` | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| callers | status | 1 — `src/beadloom/application/status.py:91` | none | yes | S4 work site — #362 changed `status.py` |
| callers | sync-check | 7 — `src/beadloom/doc_sync/engine.py:52` | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| callers | test-mapping | 4 — `src/beadloom/context_oracle/test_binding.py:148` | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| callers | tui | 20 — `src/beadloom/tui/app.py:186` | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| callers | version-surface | 1 — `src/beadloom/doc_sync/version_surface.py:290` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | wave-plan | 3 — `src/beadloom/application/waves/independence.py:47` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | why | 1 — `src/beadloom/context_oracle/why.py:242` | none | yes | S4 work site — #362 changed `why.py` |
| branches | repository | `_node`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_all_nodes`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_node`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_node_with_source`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_nodes_by_kind`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_source_paths`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_node_sources`: 2 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_all_edges`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_part_of_children`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_part_of_containers`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_outgoing_edges`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_incoming_edges`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `count_edges_touching`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_doc_ref_ids`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `count_docs`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `count_docs_for_ref`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_docs_for_ref`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `_recorded`: 0 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `count_stale_pairs`: 4 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `count_unfresh_pairs`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `stale_node_refs`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_stale_pairs_for_ref`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_symbols_for_source`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `posix_spelling`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `covering_prefix`: 2 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `source_covers`: 2 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `most_specific_owner`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `label_test_kind`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `read_test_layout`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `count_test_files_by_placement`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `read_unbound_test_files`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_beside_code_test_files`: 2 branch(es), 3 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `count_other_kind_test_files`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_owning_ref_id`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `owns_file`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `_owned_file_clause`: 3 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `count_symbols_owned_by_node`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `count_files_owned_by_node`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_owned_code_files`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `get_owned_symbols`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `search_nodes_like`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `of_pairs`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `of_nodes`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `stale_word`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `phrase`: 0 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `label`: 0 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `count`: 0 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `phrase`: 0 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `stale_label`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `missing_label`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | repository | `encode`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #349, #342, #362 changed `repository.py`; `su66`, `ba9w.30` declare it |
| branches | debt-report | `_count_stale`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `collect.py`, `render.py` |
| branches | debt-report | `_count_dormant`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `collect.py`, `render.py` |
| branches | debt-report | `_count_untested`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `collect.py`, `render.py` |
| branches | ci-gate | `_sync_summary`: 5 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `gate.py` |
| branches | gate-ownership | `of_node`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | flow-guards | `_line_count`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | impact | `owner_of`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | impact | `_unread_files_of`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | mutation-scope | `plan_change`: 2 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | mutation-scope | `survivors_by_node`: 2 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | reindex | `_store_git_activity`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `_hash`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `is_test_index_current`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `index_test_files`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `_declarations_binding_nothing`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `placement_counts`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `kind_counts`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `unbound_test_files`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `describe_placements`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | review-brief | `_spec_documents`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | review-brief | `_change_inventory`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | site-generation | `_symbol_count`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | site-generation | `_build_alerts`: 5 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | site-generation | `_docs_metrics`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | site-generation | `_stale_doc_recommendations`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | site-generation | `_docs_card`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | site-generation | `_compute_health`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | site-generation | `public_symbol_names`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | site-generation | `_digest`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | status | `gather_status`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `status.py` |
| branches | wave-plan | `_dependency_detail`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | wave-plan | `_expand_part_of`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | wave-plan | `resolve_scope`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | context-builder | `build_context`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #338 changed `builder.py` (`rq15`: `ctx --json` carries `from_tests`; `ba9w.31`: `ctx` lists test edges under `### Test edges`) |
| branches | cache | `compute_etag`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | code-indexer | `_component_symbols`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `rq15` (#338) declares it |
| branches | code-indexer | `extract_symbols`: 2 branch(es), 3 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `rq15` (#338) declares it |
| branches | route-extraction | `_extract_fastapi_regex`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_flask_regex`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_graphql_python_regex`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_express_regex`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_nestjs_regex`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_typegraphql_regex`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_spring_regex`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_gin_regex`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_echo_regex`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_fiber_regex`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_graphql_schema`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | route-extraction | `_extract_grpc_proto`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | test-mapping | `bind_test_file`: 9 branch(es), 9 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_beside_code`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_flat`: 4 branch(es), 3 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `describe_unbound`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | context-oracle | `script_blocks`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `ba9w.31` declares it |
| branches | why | `analyze_node`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `why.py` |
| branches | doc-indexer | `_insert_document`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | none | yes | the same ruling: `_insert_document` takes the digest the one function computed (`beadloom-tvap`, ruled in 2026-10-21) |
| branches | sync-check | `_compute_symbols_hash`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_code_files_of`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `build_sync_state`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_unchecked_reason`: 3 branch(es), 3 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_hash_text`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `_indexed_code_paths_by_owner`: 2 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `check_source_coverage`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | doc-sync | `_digest`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346 added `symbol_surface.py` |
| branches | version-surface | `_read_source_of_truth`: 4 branch(es), 9 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | graph | `refresh_bridge_edges`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `ba9w.31` declares it |
| branches | graph | `_digest`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `ba9w.31` declares it |
| branches | import-resolver | `extract_imports`: 11 branch(es), 11 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_component_imports`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `resolve_go_import`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `resolve_swift_import`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `resolve_jvm_import`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_index_one_file`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | rule-engine | `candidates`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `rq15` (#338) declares it: the `test_edges` key |
| branches | rule-engine | `evaluate_cardinality_rules`: 9 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `rq15` (#338) declares it: the `test_edges` key |
| branches | rule-engine | `evaluate_slice_public_api_rules`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `rq15` (#338) declares it: the `test_edges` key |
| branches | rule-engine | `_kinds_not_judged`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `rq15` (#338) declares it: the `test_edges` key |
| branches | rule-engine | `_legs`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `rq15` (#338) declares it: the `test_edges` key |
| branches | sdl | `_consume_body`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | console-streams | `write_whole`: 2 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | file-owner | `claim_of`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | file-owner | `get_file_owner`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | health | `take_snapshot`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | doc-generator | `_detect_symbol_changes_with_conn`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `ba9w.31` (#338 clause 3) declares it |
| branches | flow-manifest | `digest`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | ignore-block | `_append_lines`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | agent-prime | `expo_nodes`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 (`r9t5`) changed `prime.py` |
| branches | agent-prime | `_candidates`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 (`r9t5`) changed `prime.py` |
| branches | cli-commands | `_build_sync_report`: 3 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_lint_commit_scope`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_read_stdin`: 3 branch(es), 3 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_format_markdown`: 17 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `setup_branch_protection`: 4 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_graph_nodes_now`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | cli-commands | `_graph_input`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| branches | mcp-server | `handle_get_status`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — `ba9w.31` (#338 clause 3) changed `mcp_server.py` (the MCP `why` tool carries `edge_from_tests`) |
| branches | tui | `_start_file_watcher`: 2 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `action_sync_check`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `get_node`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `get_node_with_source`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `get_hierarchy`: 2 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `get_doc_ref_ids`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `get_source_paths`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `get_symbols`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `refresh`: 0 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `on_node_selected`: 2 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `_load_status_bar`: 4 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `action_open_source`: 5 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `compute_doc_rows`: 6 branch(es), 2 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `coverage_header`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `load_domains`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `_build_tree`: 6 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `_render_node_detail`: 12 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `_search_nodes`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |
| branches | tui | `render`: 5 branch(es), 1 exit form(s), over every call, from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | yes | S4 work site — #362 changed five TUI modules |

### `src/beadloom/infrastructure/file_owner.py`


> **Derived by:** `beadloom impact src/beadloom/infrastructure/file_owner.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 name-defined-more-than-once, 1 no-seed, 3 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | doctor | 1 — `src/beadloom/application/doctor.py:353` | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| callers | git-activity | 1 — `src/beadloom/infrastructure/git_activity.py:569` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | impact | 1 — `src/beadloom/application/impact/axes.py:114` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | import-resolver | 4 — `src/beadloom/graph/import_resolver.py:862` | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| callers | sync-check | 2 — `src/beadloom/doc_sync/engine.py:152` | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | file-owner | `file_annotation`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | file-owner | `claim_of`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | file-owner | `_node_sources`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | file-owner | `_annotations`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | file-owner | `read_file_claims`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | file-owner | `decided_owners`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | file-owner | `get_file_owner`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | file-owner | `decided`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | file-owner | `owner`: 0 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 (`kela`) created the component |
| branches | doctor | `_check_file_owner`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | impact | `commands_in`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | sync-check | `build_sync_state`: 1 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | sync-check | `check_source_coverage`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #348, #342, #362 changed `engine.py`; `zl7e`, `su66`, `ba9w.30` declare it |
| branches | import-resolver | `resolve_relative_import`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_find_node_for_file`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `resolve_import_to_node`: 5 branch(es), 4 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_resolve_import`: 7 branch(es), 6 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | git-activity | `_own_tallies`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |

### `src/beadloom/graph/import_resolver.py`


> **Derived by:** `beadloom impact src/beadloom/graph/import_resolver.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 name-defined-more-than-once, 1 no-seed, 28 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | agent-prime | 1 — `src/beadloom/onboarding/scanner/import_scan.py:82` | none | yes | S4 work site — #362 (`r9t5`) changed `prime.py` |
| callers | reindex | 4 — `src/beadloom/application/reindex/full.py:80` | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| callers | site-generation | 2 — `src/beadloom/application/site/scaffold.py:219` | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | import-resolver | `_walk`: 1 branch(es), 0 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_python_imports`: 5 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_get_ts_import_source`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_dynamic_import_source`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_ts_imports`: 3 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_go_import_spec`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_go_imports`: 5 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_get_rust_use_path`: 4 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_rust_imports`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_kotlin_imports`: 3 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_java_imports`: 2 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_swift_imports`: 2 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_c_cpp_imports`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_objc_imports`: 7 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `extract_imports`: 11 branch(es), 11 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_read_source`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_extract_component_imports`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_import_path_to_file_paths`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_normalize_ts_import`: 2 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_mapped_file`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `resolve_relative_import`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_find_node_by_source_prefix`: 2 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_find_node_for_file`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `resolve_import_to_node`: 5 branch(es), 4 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `resolve_go_import`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_swift_module`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `resolve_swift_import`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `resolve_jvm_import`: 2 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_import_language`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `scan_path_languages`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_scan_paths_for`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_collect_source_files`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_part_of_ancestors`: 2 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `delete_derived_import_edges`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `refresh_import_edges`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_imports_by_edge_end`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_cross_import_facts`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `create_import_edges`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_read_import_tree`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_record_manifests`: 1 branch(es), 0 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_resolve_import`: 7 branch(es), 6 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_index_one_file`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_reresolve_stored_imports`: 3 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `index_imports`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `reindex_file_imports`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | import-resolver | `_supported_extensions`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #342 changed it; `rq15` declares it |
| branches | reindex | `reindex`: 7 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `_refresh_imports`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `_memoised_resolver`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `resolve`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | site-generation | `_walk`: 4 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | site-generation | `shipped_files`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | agent-prime | `_quick_import_scan`: 5 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 (`r9t5`) changed `prime.py` |

### `src/beadloom/context_oracle/test_binding.py`


> **Derived by:** `beadloom impact src/beadloom/context_oracle/test_binding.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 3 name-defined-more-than-once, 1 no-seed, 15 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | cli-commands | 1 — `src/beadloom/services/commands/query.py:54` | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| callers | context-builder | 1 — `src/beadloom/context_oracle/builder.py:383` | none | yes | S4 work site — #338 changed `builder.py` (`rq15`: `ctx --json` carries `from_tests`; `ba9w.31`: `ctx` lists test edges under `### Test edges`) |
| callers | debt-report | 1 — `src/beadloom/application/debt_report/collect.py:207` | none | yes | S4 work site — #362 changed `collect.py`, `render.py` |
| callers | mutation-scope | 1 — `src/beadloom/application/mutation_scope/change.py:243` | none | no | reached as callers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| callers | reindex | 3 — `src/beadloom/application/reindex/test_index.py:208` | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| callers | test-layout | 1 — `src/beadloom/context_oracle/test_layout.py:278` | none | yes | the owner's ruling of 2026-10-21 on #375: `pattern_matches` moved down to `infrastructure/path_patterns.py` and is re-exported here (`beadloom-m9b6`, ruled in 2026-10-21) |
| branches | test-mapping | `is_test_file`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `name_frameworks`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `bind_test_file`: 9 branch(es), 9 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_beside_code`: 2 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_flat`: 4 branch(es), 3 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_modules_named`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `mirrored_code_path`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `mirror_resolutions`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_choose_resolution`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_resolve_in_root`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `tree_mirrored_code_path`: 2 branch(es), 3 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_subject_stem`: 2 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_module_stem`: 3 branch(es), 3 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_code_roots`: 2 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_directories_holding`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `union_over_descendants`: 2 branch(es), 3 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `estimate_coverage`: 0 branch(es), 3 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `describe_unplaced`: 3 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `describe_mirror_ambiguity`: 1 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_all_of`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `_either`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `describe_test_file_recognition`: 2 branch(es), 3 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `describe_unbound`: 3 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `summarize_tests`: 1 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | test-mapping | `collect`: 2 branch(es), 2 exit form(s), over every call | none | yes | S4 work site — #339 (`5xrz`) changed `test_binding.py` |
| branches | debt-report | `_count_untested`: 2 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #362 changed `collect.py`, `render.py` |
| branches | mutation-scope | `describe_change`: 6 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | reached as branches only; no S4 bead edits its files — blast radius to re-measure at S4T |
| branches | reindex | `_is_test_path`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `index_test_files`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | reindex | `_rebuild_extra_tests`: 2 branch(es), 0 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| branches | context-builder | `build_context`: 3 branch(es), 2 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #338 changed `builder.py` (`rq15`: `ctx --json` carries `from_tests`; `ba9w.31`: `ctx` lists test edges under `### Test edges`) |
| branches | test-layout | `layout_from_config`: 3 branch(es), 3 exit form(s), over every call, from a caller's seat | none | yes | the same ruling: the module re-exports the pattern reader the untracked check and the test index share (`beadloom-m9b6`, ruled in 2026-10-21) |
| branches | cli-commands | `_format_markdown`: 17 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |

### `src/beadloom/application/doctor.py`


> **Derived by:** `beadloom impact src/beadloom/application/doctor.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 1 dynamic-dispatch, 1 name-defined-more-than-once, 12 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | S4 work site — #362 (`r9t5`) changed `prime.py` |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:258` | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | yes | S4 work site — `ba9w.31` (#338 clause 3) declares it |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | reached as co-writers only; no S4 bead edits its files — blast radius to re-measure at S4T |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | yes | S4 work site — #346, #348, #339 changed `incremental.py`, `models.py`, `sync_state.py`, `test_index.py`; `rq15` writes the test-edge marker in both reindex paths |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:107` | none | yes | S4 work site — #362 changed `gate.py` |
| callers | cli-commands | 1 — `src/beadloom/services/commands/index_ops.py:150` | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |
| callers | site-generation | 1 — `src/beadloom/application/site/dashboard/gate_metrics.py:109` | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | doctor | `_check_empty_summaries`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_unlinked_docs`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_docs_absent_reason`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_nodes_without_docs`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_isolated_nodes`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_symbol_drift`: 0 branch(es), 4 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_stale_sync`: 0 branch(es), 3 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_index_separator`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_git_root`: 1 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_file_owner`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_claim_sentence`: 0 branch(es), 3 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_source_coverage`: 0 branch(es), 4 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_extract_version_claim`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_extract_package_claims`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `get_actual_version`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_get_actual_cli_commands`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_get_actual_mcp_tool_count`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_agent_instructions`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_stack_claim`: 0 branch(es), 4 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_check_test_framework_claim`: 0 branch(es), 4 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `_declared_stack`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | doctor | `run_checks`: 1 branch(es), 1 exit form(s) | none | yes | S4 work site — #342, #362 changed `doctor.py` |
| branches | ci-gate | `_run_doctor_checks`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #362 changed `gate.py` |
| branches | site-generation | `_doctor_metrics`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #362 changed `generate.py`, `dashboard/alerts.py`, `dashboard/status_cards.py` |
| branches | cli-commands | `doctor`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #346, #349, #362 changed `docsync.py`, `query.py`, `status.py`; `ba9w.30` declares it |

### `src/beadloom/doc_sync/axes_section.py`


> **Derived by:** `beadloom impact src/beadloom/doc_sync/axes_section.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 4 name-defined-more-than-once, 5 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | no | reached as co-writers only; the change edits nothing of this node — blast radius to re-measure at S4T |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:258` | none | yes | S4 work site — #316 (`zuby`) changed `impact.py` (`axes_read` in the JSON, the clause on every verdict line) |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | no | reached as co-writers only; the change edits nothing of this node — blast radius to re-measure at S4T |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | reached as co-writers only; the change edits nothing of this node — blast radius to re-measure at S4T |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | reached as co-writers only; the change edits nothing of this node — blast radius to re-measure at S4T |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | no | reached as co-writers only; the change edits nothing of this node — blast radius to re-measure at S4T |
| callers | agent-prime | 2 — `src/beadloom/onboarding/scanner/jvm_layout.py:411` | none | no | reached as callers only; the change edits nothing of this node — blast radius to re-measure at S4T |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:742` | none | yes | S4 work site — #316 (`zuby`) changed `gate.py` (the scope-check summary carries the axes it read) |
| callers | cli-commands | 2 — `src/beadloom/services/commands/impact.py:103` | none | yes | S4 work site — #316 (`zuby`) changed `impact.py` (`axes_read` in the JSON, the clause on every verdict line) |
| callers | declared-scope | 3 — `src/beadloom/application/declared_scope.py:134` | none | yes | S4 work site — #316 (`zuby`) changed `declared_scope.py` (`0 axes read` as a NOT CHECKED reason) |
| callers | flow-guards | 3 — `src/beadloom/application/guards/invocation.py:510` | none | no | reached as callers only; the change edits nothing of this node — blast radius to re-measure at S4T |
| callers | impact | 4 — `src/beadloom/application/impact/section.py:55` | none | yes | S4 work site — #316 (`zuby`) changed `services/commands/impact.py` |
| callers | planning-report | 1 — `src/beadloom/application/planning_report.py:136` | none | yes | S4 work site — #316 (`zuby`) changed `planning_report.py` (the empty-section finding deduplicated against the structural check) |
| callers | wave-plan | 1 — `src/beadloom/application/waves/media_checks.py:241` | none | yes | S4 work site — `ovc9` (#368) declares it: the seed rendered per derivation block |
| callers | work-item-type | 1 — `src/beadloom/doc_sync/work_item_type.py:121` | none | no | reached as callers only; the change edits nothing of this node — blast radius to re-measure at S4T |
| branches | axes-section | `_scope_of`: 0 branch(es), 3 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `_named`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `read_axes_section`: 1 branch(es), 2 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `_read_section`: 1 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `_union`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `_is_axes_table`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `_read_body`: 1 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `_fields`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `_row`: 1 branch(es), 2 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `derived_targets`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `refs_line`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `check_axes_section`: 1 branch(es), 3 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `_reads_no_rows`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `unread_count`: 0 branch(es), 3 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `names_a_seed`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `kept`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | axes-section | `column`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #316 (`zuby`) changed `axes_section.py` (the reader walks the `###` subsections, one derivation block per heading, the empty-section finding) |
| branches | declared-scope | `scope_of_branch`: 1 branch(es), 6 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `declared_scope.py` (`0 axes read` as a NOT CHECKED reason) |
| branches | declared-scope | `_target_nodes`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `declared_scope.py` (`0 axes read` as a NOT CHECKED reason) |
| branches | declared-scope | `_section_of`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `declared_scope.py` (`0 axes read` as a NOT CHECKED reason) |
| branches | ci-gate | `_step_doc_spaces`: 1 branch(es), 3 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `gate.py` (the scope-check summary carries the axes it read) |
| branches | flow-guards | `_could_not_run`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | reached as branches only; the change edits nothing of this node — blast radius to re-measure at S4T |
| branches | flow-guards | `_error_verdict`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | reached as branches only; the change edits nothing of this node — blast radius to re-measure at S4T |
| branches | flow-guards | `build_liveness`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | reached as branches only; the change edits nothing of this node — blast radius to re-measure at S4T |
| branches | impact | `render_axes_section`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `services/commands/impact.py` |
| branches | impact | `_rows`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `services/commands/impact.py` |
| branches | impact | `_population_rows`: 2 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `services/commands/impact.py` |
| branches | impact | `_command_row`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `services/commands/impact.py` |
| branches | planning-report | `planning_report`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `planning_report.py` (the empty-section finding deduplicated against the structural check) |
| branches | wave-plan | `_graph_drift_detail`: 2 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — `ovc9` (#368) declares it: the seed rendered per derivation block |
| branches | work-item-type | `_collect`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | reached as branches only; the change edits nothing of this node — blast radius to re-measure at S4T |
| branches | agent-prime | `_root_module_clusters`: 2 branch(es), 1 exit form(s), from a caller's seat | none | no | reached as branches only; the change edits nothing of this node — blast radius to re-measure at S4T |
| branches | agent-prime | `_module_cluster`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | reached as branches only; the change edits nothing of this node — blast radius to re-measure at S4T |
| branches | cli-commands | `axes`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `impact.py` (`axes_read` in the JSON, the clause on every verdict line) |
| branches | cli-commands | `_lines`: 1 branch(es), 5 exit form(s), from a caller's seat | none | yes | S4 work site — #316 (`zuby`) changed `impact.py` (`axes_read` in the JSON, the clause on every verdict line) |

### `src/beadloom/site_scaffold/.vitepress/theme` (written by hand)


> **Derived by:** `beadloom impact src/beadloom/site_scaffold/.vitepress/theme/entities/graph-edges/index.js` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 1 node-owns-unread-files, 1 unreadable-target

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — this derivation reads Python source and could not read src/beadloom/site_scaffold/.vitepress/theme/entities/graph-edges/index.js, so nothing that file defines was read and no caller or writer of it was found | — | no | the derivation cannot read JavaScript (`unreadable-target`), so this row names no node; the rows below are written by hand from the files `ba9w.31` changed |
| callers | — | unresolved — this derivation reads Python source and could not read src/beadloom/site_scaffold/.vitepress/theme/entities/graph-edges/index.js, so nothing that file defines was read and no caller or writer of it was found | — | no | the derivation cannot read JavaScript (`unreadable-target`), so this row names no node; the rows below are written by hand from the files `ba9w.31` changed |
| by hand | vitepress-site | `src/beadloom/site_scaffold/.vitepress/theme` | none | yes | S4 work site — `ba9w.31` (#338 clause 3) changed the viewer: the `from_tests` edge kind, adjacency, the node card's group, the legend entry and the e2e specs; written by hand because `beadloom impact` reads Python only |
| by hand | site-graph-edges | `src/beadloom/site_scaffold/.vitepress/theme` | none | yes | S4 work site — `ba9w.31` (#338 clause 3) changed the viewer: the `from_tests` edge kind, adjacency, the node card's group, the legend entry and the e2e specs; written by hand because `beadloom impact` reads Python only |
| by hand | site-node-card | `src/beadloom/site_scaffold/.vitepress/theme` | none | yes | S4 work site — `ba9w.31` (#338 clause 3) changed the viewer: the `from_tests` edge kind, adjacency, the node card's group, the legend entry and the e2e specs; written by hand because `beadloom impact` reads Python only |

### `src/beadloom/application/instrument.py`


> **Derived by:** `beadloom impact src/beadloom/application/instrument.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 2 name-defined-more-than-once, 1 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | yes | co-writer of the YAML sink only; approved already under #338 (the prime readers), nothing of #374 edits it |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:266` | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:29` | none | yes | co-writer of the YAML sink only; approved already under #338 (the generated node document), nothing of #374 edits it |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | co-writer of the YAML sink only; no S4 bead edits its files — blast radius to re-measure at S4T |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | co-writer of the YAML sink only; no S4 bead edits its files — blast radius to re-measure at S4T |
| co-writers | reindex | 1 — `src/beadloom/application/reindex/indexing.py:40` | none | yes | co-writer of the YAML sink only; approved already under #348 and #370, nothing of #374 edits it |
| callers | ci-gate | 1 — `src/beadloom/application/gate.py:227` | none | yes | S4 work site — #374: the Gate verdict names its instrument (`beadloom-ub74`); approved already under #360 and #371 |
| callers | cli-commands | 15 — `src/beadloom/services/commands/_root.py:150` | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | application | `running_instrument`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `project_environment_beadloom`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `measure_instrument`: 1 branch(es), 2 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `_environment_layout`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `_is_running_environment`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `_imported_from`: 1 branch(es), 4 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `_package_dir`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `payload`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `line`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `measured`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `mismatch_line`: 0 branch(es), 2 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | application | `payload`: 0 branch(es), 1 exit form(s) | none | yes | S4 work site — #374: `instrument.py` is the module `beadloom-ub74` adds, owned by `application` because the verdict-room node sources `rooms.py` alone (ruled in 2026-10-21) |
| branches | ci-gate | `run_ci_gate`: 2 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #374: the Gate verdict names its instrument (`beadloom-ub74`); approved already under #360 and #371 |
| branches | cli-commands | `announce_instrument`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `docs_quality`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `sync_check`: 4 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `lint`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `_with_instrument`: 0 branch(es), 3 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `_with_commit_scope`: 0 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `_format_gate_json`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `scope_check`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `_scope_payload`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `doctor`: 1 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `landing_check`: 2 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `_brief_as_dict`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `config_check`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `_render`: 0 branch(es), 0 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |
| branches | cli-commands | `waves`: 1 branch(es), 2 exit form(s), from a caller's seat | none | yes | S4 work site — #374: every verdict surface names its instrument and `announce_instrument` prints the mismatch line (`beadloom-ub74`) |

### Derived for `beadloom-w2dq` (#490) on 2026-10-27

Derived by the Explore role at `753f7852`, read-only on the tree, under the owner's ruling of 2026-10-27 (question 16, rule (a): the stack overlay rows are facts read through §0.1's readers and dropped where the project declares nothing). Ten targets: the composer, the setup command, the two §0.1 readers, the `declared_dependency_names` symbol and the five Python overlay templates (which `impact` cannot read — `unreadable-target` — so their reach shows only through `compose`). The `In scope`/`Why` cells are the coordinator's rulings under that rule, confirmed with the owner's blanket acceptance of 2026-10-27; the rest is the verbatim `impact --section` output (it prints no `measured by` suffix). Nodes touched: `flow-composer`, `agent-prime`, `onboarding`, `agentic-flow-setup` (SPEC only) — all in the onboarding bounded context. What the ruling did not foresee is recorded in `beadloom-w2dq`'s notes (E1–E7): the compositions that run with no project root, the fact rows frozen at compose time in carriers without auto-regions, `uv` without a reader, the Python tooling the stack-neutral CORE composes for every stack.

### `src/beadloom/onboarding/agentic_flow_setup.py`


> **Derived by:** `beadloom impact src/beadloom/onboarding/agentic_flow_setup.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `persist_flow_config` (effect `serialises-yaml`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 4 name-defined-more-than-once, 29 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`, `persist_flow_config`); the change writes no YAML |
| co-writers | agentic-flow-setup | 1 — `src/beadloom/onboarding/agentic_flow_setup.py:432` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`, `persist_flow_config`); the change writes no YAML |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`, `persist_flow_config`); the change writes no YAML |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`, `persist_flow_config`); the change writes no YAML |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`, `persist_flow_config`); the change writes no YAML |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`, `persist_flow_config`); the change writes no YAML |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`, `persist_flow_config`); the change writes no YAML |
| callers | ai-techwriter-setup | 6 — `src/beadloom/onboarding/ai_techwriter_setup.py:54` | none | no | the match is the tech-writer's own `templates_root` (`ai_techwriter_setup.py:49`), which reads `templates/ai_techwriter`, no stack overlay |
| callers | bd-seam | 1 — `src/beadloom/services/bd_seam/population.py:115` | none | no | `shipped_templates` lists the template files for the `bd`-call sweep; the fact rows hold no `bd` call |
| callers | cli-commands | 2 — `src/beadloom/services/commands/setup.py:265` | none | no | `setup_agentic_flow` forwards to `scaffold`, whose signature does not change |
| callers | config-check | 5 — `src/beadloom/onboarding/config_sync.py:356` | none | no | compares files against `composed_command`/`composed_claude_md`, whose signatures do not change; the drift a manifest edit then causes is under Not derivable |
| callers | role-adapters | 1 — `src/beadloom/onboarding/role_adapters.py:76` | none | no | `generate_adapters` composes through `compose_all_roles(config, project_root)`; the facts reach it through `compose` |
| callers | site-generation | 1 — `src/beadloom/application/site/generate.py:532` | none | no | caller's seat over an unchanged signature |
| branches | agentic-flow-setup | `templates_root`: 1 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | agentic-flow-setup | `_write`: 0 branch(es), 0 exit form(s) | none | no | same node, a function the change does not edit |
| branches | agentic-flow-setup | `composed_command`: 1 branch(es), 1 exit form(s) | none | no | forwards `project_root` to `compose` already (`agentic_flow_setup.py:195`, `:220`, `:477`, `:482`); the facts are rendered where the stack layer is read, so this function is not edited |
| branches | agentic-flow-setup | `composed_claude_md`: 1 branch(es), 1 exit form(s) | none | no | forwards `project_root` to `compose` already (`agentic_flow_setup.py:195`, `:220`, `:477`, `:482`); the facts are rendered where the stack layer is read, so this function is not edited |
| branches | agentic-flow-setup | `cursor_rules`: 1 branch(es), 1 exit form(s) | none | no | forwards `project_root` to `compose` already (`agentic_flow_setup.py:195`, `:220`, `:477`, `:482`); the facts are rendered where the stack layer is read, so this function is not edited |
| branches | agentic-flow-setup | `_claude_md_base`: 1 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | agentic-flow-setup | `_hand_edit_note`: 0 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | agentic-flow-setup | `_unverified_note`: 0 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | agentic-flow-setup | `_scaffold_composed`: 1 branch(es), 1 exit form(s) | none | no | forwards `project_root` to `compose` already (`agentic_flow_setup.py:195`, `:220`, `:477`, `:482`); the facts are rendered where the stack layer is read, so this function is not edited |
| branches | agentic-flow-setup | `orphaned_flow_files`: 0 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | agentic-flow-setup | `_scaffold_core`: 1 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | agentic-flow-setup | `_scaffold_claude_md`: 1 branch(es), 1 exit form(s) | none | no | forwards `project_root` to `compose` already (`agentic_flow_setup.py:195`, `:220`, `:477`, `:482`); the facts are rendered where the stack layer is read, so this function is not edited |
| branches | agentic-flow-setup | `scaffold`: 2 branch(es), 1 exit form(s) | none | no | forwards `project_root` to `compose` already (`agentic_flow_setup.py:195`, `:220`, `:477`, `:482`); the facts are rendered where the stack layer is read, so this function is not edited |
| branches | agentic-flow-setup | `_scaffold_cursor_rules`: 1 branch(es), 2 exit form(s) | none | no | same node, a function the change does not edit |
| branches | site-generation | `generate_site`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | ai-techwriter-setup | `_read_asset`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | ai-techwriter-setup | `_scaffold_github`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | ai-techwriter-setup | `_scaffold_gitlab`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | ai-techwriter-setup | `_scaffold_guide`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | ai-techwriter-setup | `_scaffold_recipe`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | ai-techwriter-setup | `_scaffold_provision_runner`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | config-check | `_claude_md_body_drift`: 1 branch(es), 4 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | config-check | `_agentic_flow_drifts`: 3 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | config-check | `_cursor_rule_drifts`: 2 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | config-check | `_composed_corpus`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | config-check | `refresh_agentic_flow_files`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-adapters | `generate_adapters`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | bd-seam | `shipped_templates`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | cli-commands | `setup_ai_techwriter`: 1 branch(es), 0 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | cli-commands | `setup_agentic_flow`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |



### `src/beadloom/onboarding/composer.py`


> **Derived by:** `beadloom impact src/beadloom/onboarding/composer.py` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 3 name-defined-more-than-once, 4 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| callers | agentic-flow-setup | 3 — `src/beadloom/onboarding/agentic_flow_setup.py:183` | none | no | `composed_command`/`composed_claude_md` forward `project_root` already; their signatures do not change |
| callers | config-check | 2 — `src/beadloom/onboarding/config_sync.py:308` | none | no | `_comparison`/`_project_layer_drift` compare what `compose` returns and are not edited; the drift a manifest edit then causes is under Not derivable |
| callers | doc-shape-requirements | 1 — `src/beadloom/application/doc_shape.py:161` | none | no | `_composed_templates` reads the fenced blocks of `templates`; the STACK fragment (`templates.md.txt:1-26`) holds none |
| callers | doc-templates | 2 — `src/beadloom/onboarding/doc_templates.py:100` | none | no | `planning_skeletons` reads fenced blocks only and the STACK fragment holds none; `doc_template` composes the `docs` kind, which ships no stack overlay |
| callers | review-brief | 2 — `src/beadloom/application/review_brief/reachability.py:124` | none | no | caller's seat over an unchanged signature; the fact rows are prose in the composed text it reads |
| callers | role-composer | 3 — `src/beadloom/onboarding/role_composer.py:95` | none | no | `compose_role`/`compose_all_roles` forward `project_root` (default `None`); the signatures do not change |
| callers | role-duties | 3 — `src/beadloom/onboarding/role_duties.py:166` | none | no | caller's seat over an unchanged signature; the fact rows are prose in the composed text it reads |
| callers | role-map | 3 — `src/beadloom/onboarding/role_map.py:175` | none | no | caller's seat over an unchanged signature; the fact rows are prose in the composed text it reads |
| callers | tool-reach | 2 — `src/beadloom/onboarding/tool_reach.py:237` | none | no | caller's seat over an unchanged signature; the fact rows are prose in the composed text it reads |
| callers | work-item-routing | 1 — `src/beadloom/application/work_item_routing.py:299` | none | no | caller's seat over an unchanged signature; the fact rows are prose in the composed text it reads |
| branches | flow-composer | `templates_dir`: 1 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | flow-composer | `_artifact_kinds`: 1 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | flow-composer | `_read_layer`: 0 branch(es), 3 exit form(s) | none | no | same node, a function the change does not edit |
| branches | flow-composer | `project_fragment_path`: 0 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | flow-composer | `_project_layer`: 0 branch(es), 2 exit form(s) | none | no | same node, a function the change does not edit |
| branches | flow-composer | `_project_layer_label`: 0 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | flow-composer | `compose`: 1 branch(es), 2 exit form(s) | none | yes | S4 work site — the stack overlay loop (`composer.py:297-304`) is where a stack fragment's fact rows are rendered for `project_root` and dropped where the project declares nothing (#490) |
| branches | flow-composer | `text`: 0 branch(es), 1 exit form(s) | none | no | same node, a function the change does not edit |
| branches | doc-shape-requirements | `_composed_templates`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | review-brief | `_command_names`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | review-brief | `_composed_prompts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | work-item-routing | `task_init_routing`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agentic-flow-setup | `templates_root`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agentic-flow-setup | `composed_command`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agentic-flow-setup | `composed_claude_md`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | config-check | `_comparison`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | config-check | `_project_layer_drift`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doc-templates | `doc_template`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doc-templates | `planning_skeletons`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-composer | `roles_templates_root`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-composer | `compose_role`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-composer | `compose_all_roles`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-duties | `_fragment_label`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-duties | `_compose_all`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-duties | `_marked_files`: 2 branch(es), 0 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-map | `_claude_map`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-map | `_cursor_map`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | role-map | `_fragment_label`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | tool-reach | `_display`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | tool-reach | `_layers_read`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |


Not derivable: whether a fact rendered at composition time is refreshed when the manifest changes. The commands and roles carry no auto-region (`render_auto_regions`, `claude_md.py:359`, runs only on the core carriers at `agentic_flow_setup.py:243`, `:406` and `composed_core.py:93`), so `_agentic_flow_drifts` (`config_sync.py:768-777`) and `_adapter_states` (`config_sync.py:1264-1265`) compare a stored rendering against a fresh one, and the shipped-only alternates composed with `project_root=None` (`config_sync.py:407`, `:774`, `:799`, `:1265`) read no project.


### `src/beadloom/onboarding/scanner/claude_md.py`


> **Derived by:** `beadloom impact src/beadloom/onboarding/scanner/claude_md.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 name-defined-more-than-once, 1 no-seed, 12 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | unresolved: no declared sink is reached, so there is no commit point to co-write; the change adds none |
| callers | agentic-flow-setup | 2 — `src/beadloom/onboarding/agentic_flow_setup.py:226` | none | no | `cursor_rules`/`_scaffold_core` call `render_auto_regions`/`refresh_auto_regions`, which do not change |
| callers | composed-core | 3 — `src/beadloom/onboarding/composed_core.py:58` | none | no | `core_digest`/`refresh_core_regions` blank and re-render the §0.1 regions, which do not change |
| callers | node-source | 1 — `src/beadloom/infrastructure/node_source.py:44` | none | no | the match is infrastructure's own `_normalised` (`node_source.py:44`), a name defined more than once; not this module |
| branches | agent-prime | `_parse_markers`: 1 branch(es), 1 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_auto_insert_markers`: 3 branch(es), 2 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_declared_flow`: 1 branch(es), 2 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_normalised`: 1 branch(es), 1 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_tool_lines`: 4 branch(es), 1 exit form(s), over every call | none | yes | S4 work site — the one place the §0.1 readers become tool rows (`claude_md.py:158-194`); the overlay rows read the same answer, so it is shared rather than copied, and §0.1 stays byte-identical |
| branches | agent-prime | `_render_project_info_section`: 5 branch(es), 1 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_doc_language`: 3 branch(es), 5 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_render_doc_language_section`: 1 branch(es), 1 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `blank_auto_regions`: 1 branch(es), 2 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `render_auto_regions`: 4 branch(es), 1 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `refresh_auto_regions`: 2 branch(es), 2 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `refresh_claude_md`: 1 branch(es), 1 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `default`: 0 branch(es), 1 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | node-source | `__init__`: 1 branch(es), 0 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agentic-flow-setup | `cursor_rules`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agentic-flow-setup | `_scaffold_core`: 6 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | composed-core | `core_digest`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | composed-core | `core_state`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | composed-core | `refresh_core_regions`: 1 branch(es), 1 exit form(s), over every call, from a caller's seat | none | no | caller's seat over an unchanged signature |



### `src/beadloom/onboarding/scanner/tool_configuration.py`


> **Derived by:** `beadloom impact src/beadloom/onboarding/scanner/tool_configuration.py` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 5 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — no declared effect rule found a sink this target reaches, so there is no commit point to ask who else writes through | — | no | unresolved: no declared sink is reached, so there is no commit point to co-write; the change adds none |
| callers | agent-prime | 1 — `src/beadloom/onboarding/scanner/claude_md.py:158` | none | yes | the caller is `_tool_lines` (`claude_md.py:158`), the S4 work site of the `claude_md.py` table |
| branches | agent-prime | `configured_ruff_modes`: 1 branch(es), 1 exit form(s), over every call | none | no | read, not edited: the overlay rows take the answer #488 already gives (ruff's modes, mypy's `--strict`) |
| branches | agent-prime | `_modes_in_configuration`: 3 branch(es), 2 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_names_mode`: 1 branch(es), 1 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_ruff_sections`: 3 branch(es), 4 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_toml_preamble`: 1 branch(es), 1 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `configures_mypy_strict`: 1 branch(es), 1 exit form(s), over every call | none | no | read, not edited: the overlay rows take the answer #488 already gives (ruff's modes, mypy's `--strict`) |
| branches | agent-prime | `_strict_in_configuration`: 3 branch(es), 3 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_holds_mypy_table`: 1 branch(es), 2 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_ini`: 1 branch(es), 2 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_ini_strict`: 1 branch(es), 2 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_is_true`: 1 branch(es), 1 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_pre_commit_hooks`: 2 branch(es), 2 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_mappings`: 1 branch(es), 2 exit form(s), over every call | none | no | same node, a function the change does not edit |
| branches | agent-prime | `_tool_lines`: 4 branch(es), 1 exit form(s), over every call, from a caller's seat | none | yes | `_tool_lines` is the S4 work site of the `claude_md.py` table |


Not derivable: a reader for `uv` (the `Package manager`, `Virtual environment` and `uv run` rows). None exists in `project_facts.py` or `tool_configuration.py`; the only `uv.lock` reader is `src/beadloom/application/waves/room_distribution.py:48` (wave-plan, application layer), which the onboarding domain may not import under `architecture-layers`.


### `declared_dependency_names`


> **Derived by:** `beadloom impact declared_dependency_names` over `src/beadloom`
> **Seed:** `each_graph_file` (effect `reads-a-yaml-directory`), `write_yaml_atomic` (effect `serialises-yaml`), under rule `reaches-an-effect-sink`
> **Unresolved:** 1 call-through-a-variable, 4 name-defined-more-than-once, 1 node-owns-unread-files, 5 unresolved-terminator-name

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | agent-prime | 4 — `src/beadloom/onboarding/scanner/bootstrap.py:65` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | cli-commands | 4 — `src/beadloom/services/commands/index_ops.py:267` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | doc-generator | 2 — `src/beadloom/onboarding/doc_generator.py:31` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-layout | 1 — `src/beadloom/onboarding/graph_layout.py:185` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | graph-loader | 1 — `src/beadloom/graph/loader.py:323` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| co-writers | reindex | 2 — `src/beadloom/application/reindex/indexing.py:60` | none | no | co-writer through the YAML sinks the module reaches (`write_yaml_atomic`, `each_graph_file`); the change writes no YAML |
| callers | agent-prime | 9 — `src/beadloom/onboarding/scanner/claude_md.py:158` | none | yes | the first site is `_tool_lines` (`claude_md.py:158`), the S4 work site of the `claude_md.py` table; the reader itself is not edited |
| callers | bd-seam | 5 — `src/beadloom/services/bd_seam/population.py:85` | none | no | reached through a reader the change calls and does not edit |
| callers | cli-commands | 3 — `src/beadloom/services/commands/guard.py:87` | none | no | reached through a reader the change calls and does not edit |
| callers | doc-spaces | 1 — `src/beadloom/application/doc_spaces.py:362` | none | no | reached through a reader the change calls and does not edit |
| callers | doc-sync | 4 — `src/beadloom/doc_sync/audit_self_surface.py:48` | none | no | reached through a reader the change calls and does not edit |
| callers | doctor | 5 — `src/beadloom/application/doctor.py:488` | none | no | `_check_test_framework_claim` audits only §0.1's `**Tests:**` line; the change adds no audit |
| callers | document-pairs | 1 — `src/beadloom/doc_sync/document_pairs.py:561` | none | no | reached through a reader the change calls and does not edit |
| callers | file-owner | 2 — `src/beadloom/infrastructure/file_owner.py:201` | none | no | reached through a reader the change calls and does not edit |
| callers | graph | 4 — `src/beadloom/graph/go_modules.py:185` | none | no | reached through a reader the change calls and does not edit |
| callers | import-resolver | 5 — `src/beadloom/graph/import_resolver.py:863` | none | no | reached through a reader the change calls and does not edit |
| callers | reindex | 2 — `src/beadloom/application/reindex/test_index.py:135` | none | no | reached through a reader the change calls and does not edit |
| callers | rule-engine | 2 — `src/beadloom/graph/rules/doc_area.py:522` | none | no | reached through a reader the change calls and does not edit |
| callers | site-generation | 4 — `src/beadloom/application/site/generate.py:131` | none | no | reached through a reader the change calls and does not edit |
| callers | sync-check | 3 — `src/beadloom/doc_sync/engine.py:706` | none | no | reached through a reader the change calls and does not edit |
| callers | tui | 16 — `src/beadloom/tui/app.py:69` | 4 — `src/beadloom/tui/styles/app.tcss` | no | reached through a reader the change calls and does not edit. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | agent-prime | `_table_body`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_read`: 0 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_manifest_text`: 0 branch(es), 3 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_json_object`: 0 branch(es), 3 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_toml_version`: 0 branch(es), 3 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_pyproject_version`: 1 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_package_json_version`: 0 branch(es), 3 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_cargo_version`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_attribute_reader`: 0 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_module_version`: 0 branch(es), 4 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_hatch_default_version`: 0 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_hatch_own_pattern`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_hatch_code_source`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_hatch_source_reason`: 0 branch(es), 3 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_hatch_pointer`: 0 branch(es), 5 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_version_modules`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_group_version`: 1 branch(es), 5 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_declares_dynamic_version`: 0 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_no_pointer_reason`: 0 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_dynamic_python_version`: 1 branch(es), 3 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_read_version`: 0 branch(es), 3 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `detect_project_version`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `unread_version_manifests`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `unfollowed_dynamic_version`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `detect_source_packages`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `detect_requires_python`: 0 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `detect_declared_dependencies`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_pyproject_dependencies`: 0 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_package_json_dependencies`: 0 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_package_json_kind`: 0 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_toml_headers`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_toml_tables`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_array_strings`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_requirement_names`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_pyproject_arrays`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_declares_dependencies`: 0 branch(es), 2 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_pyproject_names`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_package_json_names`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_cargo_names`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_go_mod_directives`: 0 branch(es), 0 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_go_mod_names`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_pom_names`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_gemfile_names`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_gradle_names`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `_read_declarations`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `declared_dependency_names`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `unread_manifests`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `__init__`: 0 branch(es), 0 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | agent-prime | `read`: 0 branch(es), 1 exit form(s) | none | no | same node, a reader the change calls and does not edit |
| branches | doc-spaces | `_read_declaration`: 0 branch(es), 3 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doctor | `_check_file_owner`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doctor | `_check_agent_instructions`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doctor | `_unknown_version_source`: 0 branch(es), 3 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doctor | `_check_version_claim`: 0 branch(es), 4 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doctor | `_check_test_framework_claim`: 0 branch(es), 5 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | reindex | `discover_test_files`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | reindex | `_memoised_resolver`: 2 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `read_markdown`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `build_published_docs`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | site-generation | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doc-sync | `declared_project_name`: 0 branch(es), 3 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | document-pairs | `_compare_pair`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | sync-check | `run_sync_check`: 3 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | sync-check | `_source_coverage`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | sync-check | `check_doc_coverage`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doc-sync | `_project_names`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doc-sync | `_from_pyproject`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | doc-sync | `_from_cargo`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | graph | `_declarations`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | graph | `_module_texts`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | import-resolver | `resolve_relative_import`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | import-resolver | `resolve_import_to_node`: 1 branch(es), 4 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | import-resolver | `resolve_go_import`: 1 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | import-resolver | `_derived_edge_importers`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | import-resolver | `_read_import_tree`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | rule-engine | `_readings`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | rule-engine | `load_rules`: 1 branch(es), 3 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | graph | `_chain`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | graph | `_options_of`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | file-owner | `read_file_claims`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | file-owner | `decided_owners`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_tool_lines`: 0 branch(es), 1 exit form(s), from a caller's seat | none | yes | `_tool_lines` is the S4 work site of the `claude_md.py` table |
| branches | agent-prime | `_render_project_info_section`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `expo_router_routes`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_ruff_sections`: 0 branch(es), 4 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_toml_preamble`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_strict_in_configuration`: 0 branch(es), 3 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_holds_mypy_table`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_ini`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | agent-prime | `_pre_commit_hooks`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | bd-seam | `flow_artifacts`: 0 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | bd-seam | `shipped_templates`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | bd-seam | `shell_scripts`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | bd-seam | `hook_scripts`: 0 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | bd-seam | `package_python`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | cli-commands | `_read_stdin`: 2 branch(es), 3 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | cli-commands | `landing_check`: 2 branch(es), 2 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | cli-commands | `_emit_filter`: 1 branch(es), 1 exit form(s), from a caller's seat | none | no | caller's seat over an unchanged signature |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |
| branches | tui | `__init__`: 0 branch(es), 0 exit form(s), from a caller's seat | 4 — `src/beadloom/tui/styles/app.tcss` | no | caller's seat over an unchanged signature. The TUI's 4 unread stylesheet files style a widget and carry no tool row |



### `src/beadloom/onboarding/templates/commands/stack/python/templates.md.txt`


> **Derived by:** `beadloom impact src/beadloom/onboarding/templates/commands/stack/python/templates.md.txt` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 1 node-owns-unread-files, 1 unreadable-target

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — this derivation reads Python source and could not read src/beadloom/onboarding/templates/commands/stack/python/templates.md.txt, so nothing that file defines was read and no caller or writer of it was found | — | no | unresolved: the derivation reads Python only; the fragment is written by no code and read by `_read_layer` through `compose` |
| callers | — | unresolved — this derivation reads Python source and could not read src/beadloom/onboarding/templates/commands/stack/python/templates.md.txt, so nothing that file defines was read and no caller or writer of it was found | — | yes | unresolved by derivation; this fragment's fixed rows are what #490 turns into facts, and its one reader, `compose` (`composer.py:297-304`), is ruled in the `composer.py` table |



### `src/beadloom/onboarding/templates/claude/stack/python/CLAUDE.md.txt`


> **Derived by:** `beadloom impact src/beadloom/onboarding/templates/claude/stack/python/CLAUDE.md.txt` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 1 node-owns-unread-files, 1 unreadable-target

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — this derivation reads Python source and could not read src/beadloom/onboarding/templates/claude/stack/python/CLAUDE.md.txt, so nothing that file defines was read and no caller or writer of it was found | — | no | unresolved: the derivation reads Python only; the fragment is written by no code and read by `_read_layer` through `compose` |
| callers | — | unresolved — this derivation reads Python source and could not read src/beadloom/onboarding/templates/claude/stack/python/CLAUDE.md.txt, so nothing that file defines was read and no caller or writer of it was found | — | yes | unresolved by derivation; this fragment's fixed rows are what #490 turns into facts, and its one reader, `compose` (`composer.py:297-304`), is ruled in the `composer.py` table |



### `src/beadloom/onboarding/templates/roles/stack/python/dev.md.txt`


> **Derived by:** `beadloom impact src/beadloom/onboarding/templates/roles/stack/python/dev.md.txt` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 1 node-owns-unread-files, 1 unreadable-target

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — this derivation reads Python source and could not read src/beadloom/onboarding/templates/roles/stack/python/dev.md.txt, so nothing that file defines was read and no caller or writer of it was found | — | no | unresolved: the derivation reads Python only; the fragment is written by no code and read by `_read_layer` through `compose` |
| callers | — | unresolved — this derivation reads Python source and could not read src/beadloom/onboarding/templates/roles/stack/python/dev.md.txt, so nothing that file defines was read and no caller or writer of it was found | — | yes | unresolved by derivation; this fragment's fixed rows are what #490 turns into facts, and its one reader, `compose` (`composer.py:297-304`), is ruled in the `composer.py` table |



### `src/beadloom/onboarding/templates/roles/stack/python/review.md.txt`


> **Derived by:** `beadloom impact src/beadloom/onboarding/templates/roles/stack/python/review.md.txt` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 1 node-owns-unread-files, 1 unreadable-target

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — this derivation reads Python source and could not read src/beadloom/onboarding/templates/roles/stack/python/review.md.txt, so nothing that file defines was read and no caller or writer of it was found | — | no | unresolved: the derivation reads Python only; the fragment is written by no code and read by `_read_layer` through `compose` |
| callers | — | unresolved — this derivation reads Python source and could not read src/beadloom/onboarding/templates/roles/stack/python/review.md.txt, so nothing that file defines was read and no caller or writer of it was found | — | yes | unresolved by derivation; this fragment's fixed rows are what #490 turns into facts, and its one reader, `compose` (`composer.py:297-304`), is ruled in the `composer.py` table |



### `src/beadloom/onboarding/templates/roles/stack/python/test.md.txt`


> **Derived by:** `beadloom impact src/beadloom/onboarding/templates/roles/stack/python/test.md.txt` over `src/beadloom`
> **Seed:** none — no name the target reaches performs a declared effect under rule `reaches-an-effect-sink`, so every axis below is unresolved and not empty
> **Unresolved:** 1 no-seed, 1 node-owns-unread-files, 1 unreadable-target

| Axis | Node | Sites | Owns unread | In scope | Why |
|---|---|---|---|---|---|
| co-writers | — | unresolved — this derivation reads Python source and could not read src/beadloom/onboarding/templates/roles/stack/python/test.md.txt, so nothing that file defines was read and no caller or writer of it was found | — | no | unresolved: the derivation reads Python only; the fragment is written by no code and read by `_read_layer` through `compose` |
| callers | — | unresolved — this derivation reads Python source and could not read src/beadloom/onboarding/templates/roles/stack/python/test.md.txt, so nothing that file defines was read and no caller or writer of it was found | — | yes | unresolved by derivation; this fragment's fixed rows are what #490 turns into facts, and its one reader, `compose` (`composer.py:297-304`), is ruled in the `composer.py` table |

## Decisions

### D1 — A gate that did not run is a failure, in the hook and in the Gate (S1; rulings 3, 2)

The composed pre-push hook exits non-zero with one sentence when `beadloom` is not on PATH
(today `exit 0` at the hook's head), and prints the Gate's verdict line or the words "the Gate
did not run" — never a sentence about stale documents for a crash. The pre-commit hook runs
`beadloom lint --strict` over the nodes that own a staged path (incremental reindex first;
measured budget: seconds on this repository, recorded in the bead), and its ruff leg stops hiding
stderr, tells `command not found` (exit 127) from violations (exit 1), and reads the
configuration of the Python project that owns the staged file (the nearest `pyproject.toml` or
`ruff.toml` above it). The Gate gains a per-step exception boundary: a step that raises becomes
`GateStep(status=ERROR)` with the exception's name and the step's name, the run continues, and
the verdict is red with "1 step(s) crashed" in its summary (#318). The `ci` command writes its
output through a writer that survives `EAGAIN` on a non-blocking pipe (retry on
`BlockingIOError`, the descriptor set blocking for the write), measured by a test that hands it a
non-blocking pipe (#226). The adopter's proposed `guard architecture` on `PostToolUse` is a
feature, filed as a bead outside this epic by the PRD's non-goal.

### D2 — Liveness tells "cannot match" from "nothing to ban now" (S1)

For `forbid_import` the liveness verdict has two sentences. A `to:` glob is *unmatchable* when
no path can satisfy it: syntax, or a literal prefix that is a source root of the project (the
project's own modules, which the rule's `from:` already covers). A `to:` glob that is matchable
but matches 0 of N indexed import paths is *live with nothing to ban*: the verdict reads
"0 imports of `os/**` in the project; the rule is live", at `info`, never `warn`. The test for
matchability is the matcher itself on a synthetic path built from the glob's literal prefix
(`os/**` → `os`, `bcrypt*` → `bcrypt`), so liveness and the matcher cannot disagree on "/"
again (#328). The same two sentences apply to `test_import_boundary`'s `to:`.

### D3 — Ownership by the files a bead changed (S1; amended 2026-10-19)

`derive_gate_ownership` attributes a finding to a bead by the files the bead's commits on the
branch changed, and by nothing else. A `refs:` declaration names graph nodes and no file, so it
attributes nothing (the clause "the paths its `refs:` name as files" of the approved text was
unimplementable as written and is withdrawn by the owner's ruling of 2026-10-19, S1R Minor 1).
A finding on a path no in-flight bead's commits changed is `unattributed`, never owned by the
neighbour whose node covers the directory. The summary line prints the rule: "owned by <bead>:
N finding(s), by the files the commits carrying `Bead: <id>` changed" (#329; D10 names the
binding). The branch's older commits (a parent branch not yet merged) are excluded by D4's base.

### D4 — The base is the merge-base with the parent branch (S1; ruling 4)

`trunk_ref` becomes `scope_base(project_root, *, explicit: str | None)`: `--base <ref>` when
given; else the merge-base with the branch the working branch was cut from, found as the
nearest branch (other than the working one) that contains the branch point, from
`git for-each-ref` and `git merge-base`; else the trunk (`origin/<trunk>` or `<trunk>`). The
header of `scope-check`, of the Gate's step and of `review-brief` prints the base and how many
files were attributed to the parent branch (#330, #344). In CI, the branch is resolved from the
pull request (`GITHUB_HEAD_REF`, GitLab's `CI_MERGE_REQUEST_SOURCE_BRANCH_NAME`) before the
checkout's own name, closing #300 (`beadloom-tsqz`).

### D5 — `issue-number check` exits as the Gate step does (S1)

A declared log that is missing or unreadable is exit 1 with the same sentence the Gate prints;
"no log declared" stays exit 0 with its sentence. The two surfaces share one function so they
cannot diverge again (#331).

### D6 — A monorepo's rooms and environment come from the project the census finds (S2)

`rooms` reads two sources of legs: `.github/workflows/*.yml` (today) and `.gitlab-ci.yml`
(jobs, `image:`, `script:` lines that install — `uv sync`, `pip install`, `npm ci`), each leg
carrying its source file. Python projects are found as every `pyproject.toml` under
`scan_paths` (the root included), each a *distribution* with its own `uv.lock` when present;
`clean-room` builds the environment of the distribution that owns the carried files, from its
`uv.lock` with `uv sync --frozen` (#311 at the root is the same rule), and derives the
"Measure in the room" hint from that distribution's test command (its `pyproject.toml`'s pytest
configuration or the leg's `script:`), never from a template. A project whose CI the census
cannot read gets "rooms: not derived — no readable pipeline" as a named skip in `ci`, not
`0 of 0`. A carried path the tree no longer holds is deleted in the room, and the room reports
the files where the tree differs from HEAD by more than this bead's commits (#335). A project
root below the git root is refused by `init` and `doctor` in words (#325, `beadloom-7pd6`).

Amended 2026-10-19 (owner's ruling on S2a's judgement call): which pipeline files the census
reads is declared, never guessed. `config.yml` carries `rooms.pipelines`, a list of `github`
and/or `gitlab`. Unset, the census reads every pipeline file the tree holds, each room carrying
its source; set, it reads the named ones only and lists a present file the key excludes as set
aside, naming the key; a name the key gives with no file in the tree is a named line in the
room block, not an error. The ordering S2a shipped (GitHub first, GitLab set aside when both
exist) is withdrawn. This repository declares `[github]` because its `.gitlab-ci.yml` is a
BDL-050 mirror no run takes, so its room set stays 33; the fixture declares nothing and keeps its
2 rooms. Measured by three tests: both files and no key → both sets; `[github]` → the GitLab file
set aside with the key named; `[gitlab]` with no `.gitlab-ci.yml` → the named line. A project
with both files and no key gains the GitLab rooms it never had: a finding-set move, additive.

### D7 — `config-check` names its inputs and gives one verdict wherever it runs (S2)

The composed `CLAUDE.md` is compared against a composition built from `flow.yml` and the
templates with the project's *declared* name (`config.yml`'s project name), never the
directory's name; a room, a worktree and the main checkout give the same verdict for the same
files; the finding names the file it composed from and the file it compared against (#334).
`sync-check` in a room without `.git` keeps #273's named skip.

### D8 — The version is MAJOR (ruling 5)

Three moves on inputs 9.0.0 accepts, each measured by a test that is red first: (1) the
pre-push hook without `beadloom` on PATH returns non-zero (was 0); (2) `issue-number check` on a
declared but missing log returns 1 (was 0); (3) `scope-check` on a branch cut from an unmerged
branch judges a different file set (the parent's files leave the diff). By the public-API guide
an exit-code move on an accepted input is MAJOR; the CHANGELOG names the three under Changed
with their measurements. Additive: `--base`, the `ERROR` step status, the `source` of a room, the
`measured_on` field of an issue-log entry (S7).

### D9 — Re-measurement is a slice with a protocol (S3; rulings 2, 7, 8)

Every open entry is re-run by its own `Command` on the version S2 ships, on this repository or on
the fixture its context names. Three outcomes, each written: *closed* — the issue is gone, the
archive gets the entry with a dated line of evidence (what was run, what it printed); *live* — a
bead under `beadloom-ba9w` with the entry's number in its title, the entry stays open until the
bead closes; *won't fix* — the owner's ruling with a reason, archived as a close. The slice's
output is the bead lists of S4–S7 and the stub lines for numbers 262 and higher; #196 and #288
are accounted for in the archive. Each surviving entry gains `measured_on: <date> <version>`,
read by the issue-log leg from S7 on.

### D10 — A commit is a bead's by its `Bead:` trailer (S1; owner's ruling 2026-10-19)

A commit belongs to a bead when its message carries the git trailer `Bead: <bead-id>`, and
only then; a bead id mentioned anywhere else in the message (a landing-lock note, a test bead
naming what it measured) binds nothing (S1R Minor 3). The composed commit format gains the
trailer — `[{ISSUE-KEY}] <type>: <description>` with `Bead: <bead-id>` in the trailer block —
in the flow template, so every adopter's `CLAUDE.md` and role files carry it after
`setup-agentic-flow`; this repository recomposes its own. Commits without the trailer are
`unattributed` under D3, which is the honest reading of a branch written before the rule.
Clarified 2026-10-19 (S1R second pass): git reads trailers from the message's final paragraph
only, so the trailer sits in the last paragraph beside any other trailer (`Co-Authored-By`, ...),
with no blank line between them and nothing after them; the composed format, both landing
fragments and the coordinator checklist say so and the example shows the two together. When a
claimed bead has no bound commit and a `Bead: <id>` line stands where git reads no trailer (outside
the final paragraph, or in a final paragraph git does not read as a trailer block), the
ownership report names those commits and where the line sits instead of denying the line
("N commit(s) carry `Bead: <id>` outside the message's final paragraph, where git reads no
trailer"). The reading needs git 2.22 or later; the gate-ownership DOC names it.
The JSON report's and the MCP tool's `claims` entry carries the same fact as a count and the
commit hashes (owner's ruling 2026-10-19), so a machine reader does not see `commits: 0` and nothing
else where the text surface names the misplaced line.

### D11 — Indexed paths are POSIX on every platform, and the surface ledger names its pairs (S2; added 2026-10-19 for #353)

The index writes a file's path as `Path.relative_to(root).as_posix()` at every write site
(`application/reindex/change_detection.py`, `application/reindex/indexing.py`), and every site
that matches a node's `source:` against the index normalises the declaration the same way before
it compares (`infrastructure/repository.py` `_owned_file_clause` and `source_covers`,
`doc_sync/engine.py` `_unchecked_reason`). On POSIX nothing changes; on Windows a directory
`source:` covers its files and a file `source:` matches its file, which today it does not (the
first outside adopter's teammate measured 167 declared pairs against 347 for one commit). The
index built by an older version is rebuilt by `reindex --full`, and `doctor` names an index
whose paths carry a backslash as one to rebuild. `.beadloom/sync-surface.json` carries the pair
list `(doc, file)` beside `declared_pairs`, so `sync-check` can name the pairs a platform or a
commit dropped instead of printing a smaller number. One test feeds backslash paths through the
three match sites; one indexes the monorepo fixture under a simulated Windows separator. The
Windows CI leg stays withdrawn (owner's decision of BDL-074); the two tests are the measurement.

### D12 — The landing lock's release reaches the trunk with the landing (S2; added 2026-10-19 for #354)

The slot is tracker state, exported into `.beads/issues.jsonl`, so its truth on the trunk is
whatever commit last exported it. The composed landing instruction says acquire before the
commit and release after, and says nothing about the push; an agent that releases after its push
leaves the trunk exporting a slot held by a closed bead, and the next clone's `acquire` is refused
with a holder nobody can wait on (the first outside adopter's second clone, 2026-10-19). The rule:
the sequence in the composed landing fragments and the coordinator checklist is acquire → commit
→ release → `bd export` → the export landed in the same landing (the bead's own last commit,
amended under the lock it still holds, or one more commit by path) → push. The pre-push hook
refuses to push a tree whose exported `issues.jsonl` holds the slot for the bead being pushed, and
names the sequence; `beadloom waves`'s `landing-order` medium reports a slot held by a closed bead
with the one remedy (`release --holder <closed-bead>`), because bd's own refusal offers `--wait`, a
queue nothing drains. One test pushes a tree whose export holds the slot and reads the refusal;
one plans a wave over a slot held by a closed bead and reads the remedy.

### D13 — The second tool reads the composed flow the first one reads (S2; added 2026-10-19 for #356)

The composer gains a `cursor` artifact kind beside `roles`, `commands`, `claude` and `docs`:
for a project whose `flow.yml` names Cursor, `setup-agentic-flow` composes the core, the project
layer and the STACK overlay — the same text `CLAUDE.md` carries — and the four commands into
`.cursor/rules/` as `alwaysApply` rules, replacing the stub; the role files stay shared. The
project layer's reach is stated in the flow documentation per kind: `roles` reaches every tool;
`.beadloom/flow/claude/CLAUDE.md` is the one copy of the project layer and reaches the composed core
of BOTH tools, so one definition of done is written once; `.beadloom/flow/cursor/` reaches Cursor
alone (amended 2026-10-20 by the owner's ruling on S2h: one copy, not one per tool); and `config-check` reports a tool whose
composition lacks a layer the other tool has, and stops naming `.claude/agents/<role>.md` as
missing on a project composed for Cursor alone. `setup-mcp` and `init --bootstrap` write a
portable MCP command (`beadloom` on PATH, as the composed instructions assume) and never
`shutil.which`'s absolute path; the composed `task-init` text names an absolute path outside the
document folder for the plan file, as the MCP `task_init` already does. Measured by a test that
byte-compares the rule bodies composed for the two tools, a test over a PATH without `beadloom`,
and a `config-check` red on a composition that lacks a layer. The refusals of (b) — a bead closed
with no COMPLETED measurement — are a behaviour rule agreed with the owner before code
(`beadloom-ujm0`, placed by S3); (c), (d) and (f) are features outside this epic.

## Public API (MAJOR)

- Exit codes: the pre-push hook without `beadloom` (0 → 1), `issue-number check` on a declared
  missing log (0 → 1), `scope-check`'s judged set on a branch cut from a branch.
- CLI: `scope-check --base <ref>` (additive); `ci` summary lines gain the base, the attribution
  rule, the room's source and the open-entry count by severity (additive text).
- `GateStep` gains the status `ERROR` (additive; consumers that switch on `passed`/`skipped`
  read it as not passed).
- `rooms` JSON gains `source` per room and a `not_derived` reason (additive).
- `config.yml` gains `rooms.pipelines` (additive); a project holding both pipeline files and declaring no key gains the GitLab rooms (a finding-set move, additive; D6 amended 2026-10-19).
- The MCP tool `complete_bead` no longer returns the verdict `unowned`; the ownership shape is the
  `ci` JSON's (`owned` / `unattributed`, S1c) — a vocabulary move (added 2026-10-19 from S1W).
- `config-check` exits 1 instead of 0 on role files composed before this release, because the
  flow template's commit format changed (D10): adopters re-run `setup-agentic-flow` — an
  exit-code move measured on the `0f1cb9a3` tree (added 2026-10-19 from S1W).
- The pre-push hook exits 1 on a tree whose export holds the slot for the pushed bead (an
  exit-code move on an input 9.0.0 accepted, D12).
- `sync-surface.json` gains the pair list beside `declared_pairs` (additive); indexed paths are
  POSIX on every platform (a finding-set move on Windows only, D11).
- `setup-agentic-flow` writes `.cursor/rules/` rules in place of the stub on a project naming Cursor (a file-set move, D13); `config-check` exits 1 on a composition that lacks a layer the other tool has (an exit-code move on an input 9.0.0 accepted); `setup-mcp` and `init --bootstrap` write `beadloom` instead of an absolute path (a text move in a generated file).
- `waves` exits 1 on a landing slot held by a bead the tracker lists closed, naming the release (an
  exit-code move, D12; added 2026-10-20 from S2g).
- `clean-room --carry <path>` where HEAD holds the path and the tree does not builds the room with
  the path deleted (2 → 0/1, also for a path `--rebuild` remembers; D6); `--json` gains `deleted`,
  `not_carried` and a third `limits` entry (additive; added 2026-10-20 from S2d).
- `clean-room` on a distribution below the root (`backend/pyproject.toml` + `uv.lock`) builds the
  room's environment and exits 0 where 9.0.0 exited 1 (an exit-code move, D6; #333, S2b; added
  2026-10-20 from S2W).
- `config-check` and `ci` in a worktree or a room exit 0 instead of 1 on a project whose root
  manifest does not name it (an exit-code move, D7); `config.yml` gains `project_name:` (additive);
  the verdict names the composed-from and compared-against files (additive text; added 2026-10-20
  from S2c). The owner's ruling 2026-10-20 on S2c's calls: the key stays, the root manifest the second
  source; a project declaring neither keeps the name its last composition wrote and the verdict reports
  it as not compared; the directory's name serves the first composition only; `init` writing the key
  and `prime` reading it are a feature outside this epic.
- `init`, `doctor` and `sync-check --since` exit 1 on a project root below the git root (an
  exit-code move on an input 9.0.0 accepted; #325, S2e).
- `doctor` exits 1 on any `ERROR` row, not only the git-root one (an exit-code move generalised
  in S2e; accepted by the owner's ruling 2026-10-20, S2R Minor 1).
- `rules.yml`: no vocabulary change in S1–S2; liveness findings for `forbid_import` change
  level from `warn` to `info` when live with nothing to ban (a finding-set move, named).
- The issue-log entry format gains `measured_on` (S7, additive); the leg's summary adds the
  count by severity and the age rule.

## Slices

- **S1 — gates that lie** (D1–D5, D8): dev beads: hooks (#326, #327); liveness (#328);
  ownership (#329); base (#330, #300, #344); Gate boundary and the pipe-safe writer (#318,
  #226); `issue-number check` exit (#331); the adopter fixture (`backend/pyproject.toml` +
  `uv.lock`, `frontend/`, `.gitlab-ci.yml`, one domain and one feature with the same subpackage
  name, two spec files beside code) under `tests/fixtures/` for S1–S4 to measure on. Then test,
  review, tech-writer, PR.
- **S2 — the monorepo on GitLab** (D6, D7): dev beads: rooms from two sources and nested
  distributions (#332); the room's environment and hint (#333, #311); `config-check` (#334);
  carry deletions and the HEAD-difference report (#335); the nested-root refusal (#325); POSIX
  paths in the index and the pair list in the surface ledger (#353, D11); the lock's release
  landed before the push (#354, D12); the Cursor composition, the portable MCP command and the
  plan path (#356, D13). Then test, review, tech-writer, PR.
- **S3 — re-measurement** (D9): measurement beads by area — Gate and CI; doc-sync; rules and
  lint; init and scanning; site and viewer; the rest — each closing, filing or ruling its
  entries; one bead writes the archive and the stubs. Review, PR. No dev bead.
- **S4 — the false-stale family** (#338, #339, #342, #346–#349, `beadloom-r9t5`): designed from
  S3's result; its axes appended here.
- **S5 — the original debt A–D** (2026-10-08's measures): designed from S3's result.
- **S6 — the tooling baseline E–I** (bd 1.3.x with the claim / was / is table and the Dolt
  remote scenario; the agents' capability check; dependencies and their automation; context rot;
  `ctx` and the Gate's applicability): designed from S3's result; E first, because the team
  model's measurement 7 waits on it.
- **S7 — the rest and the recurrence** (goal 7's ruled beads; `measured_on` and the age rule in
  the issue-log leg; the count by severity in the summary; the release role's "tooling
  baseline" duty; the ROADMAP re-ranked; close-out).
