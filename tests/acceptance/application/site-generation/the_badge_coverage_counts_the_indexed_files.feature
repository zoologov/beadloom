# BDL-083 S4, BDL-UX #413, `beadloom-ect0`.
#
# Found by `beadloom-ndzb` on 2026-10-24 (finding 1) and measured at `2ea2b7cb` over a project
# of four nodes after a reindex: the badge's coverage figure counted only the `*.py` files
# directly in the node's source directory and read 100% when it found none, so a node of one
# `.vue` and one `.ts` file read `coverage 100% (`vue`)`, a figure over no file at all.
#
# The rule, the #181/#187 wording rule: the figure is computed over the files the index holds
# for the node, in every language it reads and at any depth, and its label names that
# population, so the number says what it counted.

@bead:beadloom-ect0 @node:site-generation
Feature: the portal badge's coverage figure counts the files the index holds for the node

  Scenario: a node whose Vue and TypeScript code sits a folder down is counted on its badge
    Given a project holding one node in each verdict sync-check prints
    And a node whose code is Vue and TypeScript a folder below its source documents a page
    And the project is reindexed, as the missing pair's remedy says
    When the project's portal is generated
    Then the non-Python node's badge counts the 2 files the index holds under its source

  Scenario: a Python node's badge names the population its coverage figure counted
    Given a project holding one node in each verdict sync-check prints
    When the project's portal is generated
    Then the badge of the node in ok reads "coverage 100% — 1 of 1 indexed files documented"
