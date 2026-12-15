# BDL-083 S4, BDL-UX #342, `beadloom-kela`.
#
# Measured on 2026-10-16 on an adopter's monorepo and on 2026-10-20 on the monorepo fixture:
# a module annotated to one node inside another node's source directory paired with both
# nodes' documents, because a node that claims nothing by annotation kept every file its
# source owns, annotated elsewhere or not.
#
# The rule is the entry's Expected: one owner per file, the annotation winning over the
# directory. The edges are `graph/import-resolver/an_import_lands_on_the_annotated_owner`,
# and doctor's row is `application/doctor/a_file_two_nodes_claim_is_named.feature`.

@bead:beadloom-kela @node:sync-check
Feature: an annotated module pairs with the document of the node its annotation names

  Scenario: the annotation decides the pair, and the directory's node reads no untracked file
    Given the monorepo fixture with entries.py annotated to fh-auth, indexed
    Then sync-check pairs entries.py with fh-auth's document alone
    And file-history keeps its other files
    And sync-check exits 0
