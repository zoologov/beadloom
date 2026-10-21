# BDL-083 S4, BDL-UX #347, `beadloom-su66`.
#
# Measured on 2026-10-17 on an adopter's monorepo and on 2026-10-20 on the monorepo fixture:
# a file that is the `source:` of its own node, inside the source directory of another node,
# made every pair of the directory's node stale with `untracked_files`, and the output named
# neither the file's owner nor why it was counted.
#
# The rule is the entry's Expected with the one-owner rule of #342: a file is an untracked
# file of the node that owns it and of no other, and the reason's details name that owner.
# The annotation half is `an_annotated_module_pairs_with_one_document.feature`.

@bead:beadloom-su66 @node:sync-check
Feature: a file with its own node is not an untracked file of the directory that holds it

  Scenario: the directory's node reads no untracked file for a file another node owns
    Given the monorepo fixture with auth.py the source of fh-auth inside file-history, indexed
    Then every pair of file-history is ok
    And sync-check pairs auth.py with fh-auth's document alone
    And sync-check exits 0

  Scenario: an untracked file's details name the node that owns it
    Given a node whose source holds a module no pair holds, indexed
    Then the module's untracked_files details name the node as its owner
