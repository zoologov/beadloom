# BDL-083 S4, BDL-UX #447, `beadloom-m0eg`.
#
# Found by `beadloom-f4ij` (hand-off finding F2, read from `_attest_interactively`) and
# measured by the coordinator at e0ded298 and by this bead at 2f99ca11 over a git copy of a
# project with one ok pair and two reference documents. The document the graph declares for the
# ok node, `docs/steady.md`, was given the line `<!-- beadloom:watches=graph -->`, baselined,
# and the graph then gained a node. `sync-check --ref steady` printed
# `[warn] docs/steady.md (surface drift: …)`. `sync-update steady` with its standard input
# closed printed the ok pair row and `All docs for steady are up to date.`, exit code 0, and no
# row for that document; `sync-update steady --check` printed the pair row alone.
#
# The rule is #445's: a reference document that is the document of one of the ref's own pair
# rows belongs to the ref. `sync-update <ref>` prints it after the pair rows in the words
# `sync-check` prints it in, and the interactive sentence needs it `ok` as it needs every pair
# row `ok` (#395). A reference document of no row of the ref is the project's, and
# `sync-update <ref>` neither prints it nor reads it.

@bead:beadloom-m0eg @node:sync-check
Feature: sync-update over a ref prints and judges the reference documents of its own rows

  Scenario Outline: sync-update over a ref prints its own drifted reference document and does not call the ref's docs up to date
    Given a project whose ok node's own document watches the graph, after the graph moved
    When sync-update is run over the ok node <mode> with its standard input closed
    Then the run exits 0 and the line after the ok node's pair row is "[warn] docs/steady.md (surface drift: watches=graph; run `beadloom sync-update docs/steady.md`)"
    And no line of it says that the ok node's docs are up to date
    And it prints no row for docs/overview.md

    Examples:
      | mode          |
      | interactively |
      | with --check  |

  Scenario Outline: sync-update over a ref prints its own reference document as ok once it is baselined, and no row for the project's drifted one
    Given a project whose ok node's own document watches the graph, after the graph moved
    And the ok node's own document is baselined against the surface it watches
    When sync-update is run over the ok node <mode> with its standard input closed
    Then the run exits 0 and the line after the ok node's pair row is "[ok] docs/steady.md (watches=graph)"
    And it prints no row for docs/overview.md

    Examples:
      | mode          |
      | interactively |
      | with --check  |

  Scenario: an interactive sync-update says the ref's docs are up to date once its own reference document is baselined, beside the project's drifted one
    Given a project whose ok node's own document watches the graph, after the graph moved
    And the ok node's own document is baselined against the surface it watches
    When sync-update is run over the ok node interactively with its standard input closed
    Then the run exits 0 and its line before the closing line is "All docs for steady are up to date."

  Scenario: an interactive sync-update over a ref whose own document watches nothing is not withheld by a reference document no node declares
    Given a project whose reference document no node declares drifted from the graph
    When sync-update is run over the ok node interactively with its standard input closed
    Then the run exits 0 and its line before the closing line is "All docs for steady are up to date."
    And it prints no row for docs/overview.md
