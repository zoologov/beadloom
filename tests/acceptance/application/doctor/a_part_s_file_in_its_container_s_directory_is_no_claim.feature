# BDL-083 S4R, BDL-UX #342, `beadloom-swov` (the S4R verdict's Minor 4 on `beadloom-kela`).
#
# Measured on 2026-10-21 on this repository: doctor printed four "claimed by two nodes"
# warnings for docs-audit helpers that sit in doc-sync's directory, although docs-audit is
# `part_of` doc-sync, and the rows named no remedy. The rule of #347 decides it: a part's
# file in its container's directory belongs to the part, which is a refinement and no
# disagreement; a row that remains says what to change.

@bead:beadloom-swov @node:doctor
Feature: a part's file in its container's directory is no claim of two nodes

  Scenario: a module annotated to a part of the node whose source holds it is no warning
    Given the monorepo fixture with entries.py annotated to fh-auth, a part of file-history, indexed
    When beadloom doctor runs
    Then it exits 0
    And no row says entries.py is claimed by two nodes
    And the file-owner row says an annotation claims 1 file, for a part of the node whose source holds it

  Scenario: a row that remains names its remedy
    Given the monorepo fixture with entries.py annotated to fh-auth, a part of backend, indexed
    When beadloom doctor runs
    Then it exits 0
    And the warning about entries.py says to declare fh-auth part_of file-history or to remove the annotation
