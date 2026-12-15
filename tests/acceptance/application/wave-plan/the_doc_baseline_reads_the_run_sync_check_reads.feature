# BDL-083 S4, BDL-UX #396, `beadloom-xr2i`.
#
# Found by `beadloom-9r6o` on 2026-10-24. `beadloom waves` read the doc baseline through
# `check_sync` with no section requirements and counted only its stale rows, so a document
# `sync-check` reads incomplete was fresh to the plan: measured on 1d83de6d over a project
# whose only rows are ok, exempt and one document lacking a section its peers carry,
# `sync-check` printed `[warn] thin: thin.md (missing sections: Features)` and the plan printed
# `doc-baseline: passed — no doc pair is stale before the wave starts` and nothing else.
#
# The rule is derived from the owner's #390 ruling, that a surface and `sync-check` are one
# code path: the plan reads the doc baseline through the reader `sync-check`'s other surfaces
# read it through, with the section requirements. The check still fails only on a stale pair,
# and it names every other verdict the run reads, in `sync-check`'s own counts. An incomplete
# row stays a warning, as it is in `sync-check`, which exits 0 over it.

@bead:beadloom-xr2i @node:wave-plan
Feature: the wave plan's doc baseline is the run sync-check reads

  Scenario: the doc baseline names a document sync-check reads incomplete and still passes
    Given a project whose rows are ok, exempt and one document lacking a section its peers carry
    And a bead "a" declaring the node whose document lacks the section
    When the wave plan is derived for the bead "a"
    Then the doc-baseline check passes
    And the doc-baseline check names 1 incomplete and 1 exempt
    And sync-check reads that document incomplete and exits 0

  Scenario: the doc baseline fails on a stale pair and names every other verdict in sync-check's counts
    Given a project holding one node in each verdict sync-check prints, for the wave plan
    And a bead "a" declaring the node whose code moved
    When the wave plan is derived for the bead "a"
    Then the doc-baseline check fails on 1 stale pair
    And the doc-baseline check names every verdict but ok and stale in sync-check's own counts
