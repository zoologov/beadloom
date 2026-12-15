# BDL-083 S4, BDL-UX #349, `beadloom-fvi6`.
#
# Measured on 2026-10-20 on Beadloom 9.0.0 over a copy of the monorepo fixture: one line
# appended to the KPI panel's spec file beside its code made the node's document
# `stale (hash_changed)`, and `sync-update --pair` answered `attested 3 pair(s)` without
# naming any of them. The spec file was paired with the document as if it were code, so a
# test edit asked for an attestation of a document that does not describe the test.
#
# The rule is the "not at all" branch of the entry's Expected: a test file the test index
# read beside the code, outside every test root, is the node's test and not its code. It
# pairs with no document and is no untracked file of the node, and the test binding still
# holds it. A re-attestation names every pair it attests, one per line, under its count.

@bead:beadloom-fvi6 @node:sync-check
Feature: a test file beside the code pairs with no document

  Scenario: an edit to a spec file beside the code leaves the node's document fresh
    Given the monorepo fixture indexed and committed
    When one expectation is added to the KPI panel's spec file and the index is rebuilt
    Then sync-check exits 0
    And no pair and no untracked file of the KPI panel names the spec file
    And the spec file is still bound to the KPI panel as its test

  Scenario: a re-attestation names every pair it attests
    Given the monorepo fixture indexed and committed
    When the KPI panel's code changes and the index is rebuilt
    And the KPI panel's document is attested with --pair
    Then the output names each pair it attested, one per line, as many as it counted
    And the spec file is not among them
