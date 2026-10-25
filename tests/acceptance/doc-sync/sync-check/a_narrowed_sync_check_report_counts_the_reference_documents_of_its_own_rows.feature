# BDL-083 S4, BDL-UX #445, `beadloom-f4ij`.
#
# Found by `beadloom-i72n` (hand-off finding F1, read from the code) and measured by the
# coordinator at 9b11e922 and by this bead at 73b85df4 over a git copy of a project with one
# ok pair and two reference documents. The document the graph declares for the ok node,
# `docs/steady.md`, was given the line `<!-- beadloom:watches=graph -->`, baselined, and the
# graph then gained a node. `sync-check --report --ref steady` named
# `[warn] docs/steady.md (surface drift: …)` under `surface_drift` and closed
# `All documentation of steady is up to date.` with exit code 0. `--staged` and
# `--ref steady --staged` over that document staged closed with the same sentence of the staged
# pairs beside the same row.
#
# The rule: a reference document that is the document of one of a narrowed report's own pair
# rows belongs to the rows the report counts. The report names it, with its verdict, under the
# project's reference table, and its drift withholds the narrowed sentence as the project's
# reference rows withhold the project's. A reference document of no row of the report is the
# project's alone and still decides the whole-project sentence only (#442).

@bead:beadloom-f4ij @node:sync-check
Feature: a narrowed sync-check report counts the reference documents of its own rows

  Scenario Outline: a narrowed sync-check report withholds its up-to-date sentence while a document of its own rows drifted from the surface it watches
    Given a project whose ok node's own document watches the graph, committed to git with that document staged, after the graph moved
    When the narrowed sync-check report is printed with <arguments>
    Then the report exits 0 and no line of it says that any documentation is up to date
    And the line after the project's reference table is "<line>"
    And the report names docs/steady.md under surface_drift

    Examples:
      | arguments             | line                                                                                  |
      | --ref steady          | 1 of the 3 is a document of steady: `docs/steady.md` (surface_drift).                 |
      | --staged              | 1 of the 3 is a document of the staged pairs: `docs/steady.md` (surface_drift).       |
      | --ref steady --staged | 1 of the 3 is a document of the staged pairs of steady: `docs/steady.md` (surface_drift). |

  Scenario: a sync-check report narrowed to a ref says up to date of it once the ref's own reference document is baselined, beside the project's drifted one
    Given a project whose ok node's own document watches the graph, committed to git with that document staged, after the graph moved
    And the ok node's own document is baselined against the surface it watches
    When the narrowed sync-check report is printed with --ref steady
    Then the report exits 0 and its last line before the instrument is "All documentation of steady is up to date."
    And the line after the project's reference table is "1 of the 3 is a document of steady: `docs/steady.md` (ok)."
    And the report names docs/overview.md under surface_drift
