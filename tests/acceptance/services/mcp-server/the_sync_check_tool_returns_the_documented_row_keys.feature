# BDL-083 S4, the pbi2 verdict on BDL-UX #375 (Major), `beadloom-j93v`.
#
# Measured on 2026-10-22 at a5a81ed8 over a node with two pairs and a TypeScript file written
# under its source with no reindex: the MCP `sync_check` tool returned rows with the keys
# baseline, code_path, details, doc_path, reason, ref_id, status, unread and untracked, while
# `sync-check --json` gave the same pairs the first seven only. `unread` (#348) and `untracked`
# (#375) are the engine's internal channels to the remedy, and the keys an MCP tool returns are
# public (docs/guides/public-api.md, item 4).
#
# The ruling: the tool returns exactly the keys its reference documents, through the one key
# selection `sync-check --json` uses.

@bead:beadloom-j93v @node:mcp-server
Feature: the sync_check tool returns its rows in the keys its reference documents

  Scenario: an untracked file the index has not read reaches the tool in the documented keys
    Given a node with two pairs indexed and committed
    When a TypeScript file is written under the node's source with no reindex
    Then every row the sync_check tool returns carries only keys its reference documents
    And every row the sync_check tool returns is the pair sync-check --json gives
