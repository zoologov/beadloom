# BDL-083 S4, BDL-UX #342, `beadloom-kela`.
#
# Measured on 2026-10-16 on an adopter's monorepo and on 2026-10-20 on the monorepo fixture:
# the import of a module annotated to one node inside another node's source directory became
# an edge to the directory's node, while the module's document pair followed the annotation.
#
# The rule is the entry's Expected: the annotation wins over the directory for pairs and edges
# alike. The pair is `doc-sync/sync-check/an_annotated_module_pairs_with_one_document.feature`.

@bead:beadloom-kela @node:import-resolver
Feature: an import of an annotated module lands on the node its annotation names

  Scenario: the edge to the module goes to the annotated node
    Given the monorepo fixture with entries.py annotated to fh-auth
    When the project is reindexed
    Then the digest use case depends on fh-auth
    And the digest use case does not depend on file-history
