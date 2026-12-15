# BDL-083 S4, BDL-UX #449, `beadloom-3x0f`.
#
# Measured by the coordinator at `e0ded298`: node `added` given `docs: [../NOTES.md, README.md]`,
# both files at the project root. `sync-check` printed a `missing` row for `docs/README.md` and
# nothing for `../NOTES.md`; `doctor` said `Node 'added' has no doc linked.` of a node that
# declares two. The owner ruled on 2026-10-25 that a declared document lives inside `docs_dir`:
# an entry resolving outside it is refused by name at reindex, doctor and lint. `README.md`
# keeps resolving to `docs/README.md`, the docs-relative contract.

@bead:beadloom-3x0f @node:reindex
Feature: a docs entry outside the docs directory is refused by name

  Scenario: reindex names the entry outside the docs directory and its node
    Given node added declaring ../NOTES.md and README.md with both files at the project root
    When beadloom reindex runs
    Then an error line names ../NOTES.md, the node added and docs/
    And the reindex exits 0 as it does for the graph's other errors

  Scenario: an absolute docs entry outside the docs directory is refused like a relative one
    Given node added declaring an absolute path to NOTES.md at the project root
    When beadloom reindex runs
    Then an error line names the absolute entry, the node added and docs/

  @node:doctor
  Scenario: doctor refuses the entry and no longer says the node has no doc linked
    Given node added declaring ../NOTES.md and README.md with both files at the project root
    And the project is indexed
    When beadloom doctor runs
    Then an error row names ../NOTES.md, the node added and docs/
    And no row says added has no doc linked
    And a warning says added declares 2 docs and names docs/README.md and ../NOTES.md
    And doctor exits 1

  @node:doctor
  Scenario: a docs entry spelled with ./ is the document under the docs directory it names
    Given node added declaring ./README.md with docs/README.md on disk
    And the project is indexed
    When beadloom doctor runs
    Then no row says added has no doc linked
    And no row says README.md has no ref_id

  @node:rule-engine
  Scenario: lint --strict refuses a docs entry outside the docs directory
    Given node added declaring ../NOTES.md and README.md with both files at the project root
    When beadloom lint --strict runs
    Then an error finding names ../NOTES.md, the node added and docs/
    And lint exits 1
