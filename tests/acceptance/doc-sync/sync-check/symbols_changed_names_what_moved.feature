# BDL-083 S4, BDL-UX #346, `beadloom-qvmp`.
#
# Measured on 2026-10-20 on Beadloom 9.0.0 over a copy of the monorepo fixture: a new
# exported function in an annotated file of one node, and the node's document naming it,
# left three pairs `stale (symbols_changed)` over three runs. Two of the three were about
# files that did not change, and no output named the symbol or said that only
# re-attestation clears the reason.
#
# The repair has two halves. A pair whose own file changed names the symbols that moved
# and the command that clears the reason. A pair whose file did not change reads
# `sibling_symbols_changed`, including a file that holds no annotated symbol at all: the
# baseline now records that file's surface as empty, so empty is a recorded fact and no
# longer reads as a fact nobody recorded.

@bead:beadloom-qvmp @node:sync-check
Feature: symbols_changed names what moved and what clears it

  Scenario: the pair whose file gained a symbol names it and the command that clears it
    Given the monorepo fixture with the metric entity's two files annotated and attested
    When the model gains an exported function the document then names
    And the index is rebuilt and sync-check runs three times
    Then every run reports the model's pair stale on symbols_changed naming the function
    And the model's line says a document edit does not clear it and names the re-attestation

  Scenario: a file of the node that did not change reads sibling, not stale
    Given the monorepo fixture with the metric entity's two files annotated and attested
    When the model gains an exported function the document then names
    And the index is rebuilt and sync-check runs three times
    Then the entity's index pair is not verified because a sibling moved, naming the model
    And no pair of the entity other than the model's is stale

  Scenario: the re-attestation the line names clears the node
    Given the monorepo fixture with the metric entity's two files annotated and attested
    When the model gains an exported function the document then names
    And the index is rebuilt and sync-check runs three times
    And the re-attestation the line names is run
    Then sync-check reports every pair of the entity ok
