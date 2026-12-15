# BDL-083 S4, BDL-UX #383, `beadloom-4epc`.
#
# Measured on 2026-10-24 by the third `beadloom-law7` review run over `60a1f566`, through
# `reindex` on a three-node Go project: with `berths.go` annotated `// beadloom:domain=anchor`
# the edges were `anchor -> ledger` (the file's own import, attributed by its annotation) and
# `ledger -> berths` (the import of that file's package, attributed by its source alone). One
# file had two owners in one graph, the class #342 closed for every other resolver.
#
# The rule is #342's, ruled by `beadloom-swov`: a file has one owner, its annotation's one
# claimant, else its most specific source, and a Go package import lands on the owner of the
# package's first non-test file.

@bead:beadloom-4epc @node:import-resolver
Feature: a Go package import lands on the node that owns the package's file

  Scenario: an annotated Go file has one owner for its own imports and for the imports of its package
    Given a Go project whose berths.go is annotated to the anchor node
    When the project is indexed
    Then the depends_on edges are exactly "anchor -> ledger", "ledger -> anchor"
    And no depends_on edge points at "berths"

  Scenario: without the annotation the package's directory decides both ends
    Given a Go project whose berths.go carries no annotation
    When the project is indexed
    Then the depends_on edges are exactly "berths -> ledger", "ledger -> berths"

  Scenario: an annotation added later moves the import of an untouched file too
    Given a Go project whose berths.go carries no annotation
    And the project is indexed
    When berths.go is annotated to the anchor node and the index is updated
    Then the depends_on edges are exactly "anchor -> ledger", "ledger -> anchor"
    And every resolved import and every derived edge equals a fresh index of the same tree
