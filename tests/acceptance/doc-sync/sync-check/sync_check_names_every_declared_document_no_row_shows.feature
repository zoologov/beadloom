# BDL-083 S4, BDL-UX #455, `beadloom-gy2n`.
#
# Measured at `af7019d6` over two projects. Node `added` declaring `[../NOTES.md, README.md]`,
# both files at the project root: `sync-check` printed `[missing] added: docs/README.md`, the
# closing line `2 row(s)`, and `--json` `declared_docs: 3` with nothing naming `../NOTES.md`,
# which `reindex` refuses by name since #449. Node `added` declaring `[x.txt]` with `docs/x.txt`
# on disk: one `[ok]` row, `1 row(s)`, `declared_docs: 2`, nothing naming `docs/x.txt`.
#
# The owner's rulings: a `docs:` entry is never dropped silently and the counts add up
# (2026-10-25, #449), and that covers `sync-check` — a number the reader cannot reconcile with
# the rows under it is a false number (2026-10-27, question 1). Every declared entry the count
# holds and no row shows is named with its reason, and `declared_docs` is the documents the rows
# show plus the entries named.

@bead:beadloom-gy2n @node:sync-check
Feature: sync-check names every declared document no row shows

  Scenario: the plain sync-check names a declared entry refused as outside the docs directory
    Given node added declaring ../NOTES.md and README.md with both files at the project root, indexed
    When the plain sync-check runs over the declared-entry project
    Then a line reads "  [warn] added: ../NOTES.md (refused: outside docs/)"
    And the closing line counts 2 row(s)
    And the declared-entry sync-check exits 2

  Scenario: the plain sync-check names an accepted entry that is no document type the index reads
    Given node added declaring x.txt with docs/x.txt on disk, indexed
    When the plain sync-check runs over the declared-entry project
    Then a line reads "  [warn] added: docs/x.txt (not a document type the index reads)"
    And the closing line counts 1 row(s)
    And the declared-entry sync-check exits 0

  Scenario Outline: the JSON sync-check counts the refused entries and names every entry no row shows
    Given <project>
    When the JSON sync-check runs over the declared-entry project
    Then the summary reads declared_docs <declared> and refused_docs <refused>
    And declared_without_row names <entry> of added with the reason "<why>"
    And declared_docs is the documents the rows show plus the entries named
    And the declared-entry sync-check exits <code>

    Examples:
      | project                                                                                   | declared | refused | entry       | why                                 | code |
      | node added declaring ../NOTES.md and README.md with both files at the project root, indexed | 3        | 1       | ../NOTES.md | refused: outside docs/              | 2    |
      | node added declaring x.txt with docs/x.txt on disk, indexed                                 | 2        | 0       | docs/x.txt  | not a document type the index reads | 0    |

  Scenario Outline: the sync-check report names every entry no row shows in a section of its own
    Given <project>
    When the sync-check report runs over the declared-entry project
    Then the report's section "Declared documents no row shows" holds "<line>"
    And the report says no documentation is up to date
    And the declared-entry sync-check exits <code>

    Examples:
      | project                                                                                   | line                                                         | code |
      | node added declaring ../NOTES.md and README.md with both files at the project root, indexed | [warn] added: ../NOTES.md (refused: outside docs/)              | 2    |
      | node added declaring x.txt with docs/x.txt on disk, indexed                                 | [warn] added: docs/x.txt (not a document type the index reads) | 0    |

  Scenario: a project whose every declared document has a row names no entry
    Given node added declaring README.md with docs/README.md on disk, indexed
    When the JSON sync-check runs over the declared-entry project
    Then the summary reads declared_docs 2 and refused_docs 0
    And declared_without_row is empty
    And declared_docs is the documents the rows show plus the entries named
