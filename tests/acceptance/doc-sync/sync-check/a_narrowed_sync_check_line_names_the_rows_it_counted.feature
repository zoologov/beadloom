# BDL-083 S4, BDL-UX #412, `beadloom-vb4b`.
#
# Found by `beadloom-3z7d` on 2026-10-24 and measured at 95552230 over a project holding one
# node in each verdict `sync-check` prints. `sync-check --ref gone` counted one row under the
# lead `Sync check:`, which names no ref, and stated the untracked check's reach over the whole
# project unlabelled in the same sentence:
# `Sync check: 1 row(s): ...; untracked check read: 6 file(s) under 7 source(s), ...`.
# `--staged` did the same over the pairs a commit stages, and `--json` put `total` 1 beside
# `untracked_check.files` 6 and `declared_docs` 7 with no field saying the rows were narrowed.
#
# The rule is the standing wording rule (#181, #187), as #410 applied it to `sync-update`: a
# line states the population it ran over. A narrowed line names its rows in its lead and the
# reach as the project's, through the one function #410 introduced; the whole-project line keeps
# its words, byte for byte.

@bead:beadloom-vb4b @node:sync-check
Feature: a sync-check line narrowed by --ref or --staged names the rows it counted

  Scenario Outline: a narrowed sync-check line names its rows in its lead and the reach as the project's
    Given a project holding one node in each verdict, committed to git with the moved node's document staged
    When sync-check is run with <arguments>
    Then the closing line is led by "<lead>" and counts <rows> row(s)
    And it states the reach the whole-project run read as the project's

    Examples:
      | arguments            | lead                                    | rows |
      | --ref gone           | Sync check of gone                      | 1    |
      | --staged             | Sync check of the staged pairs          | 1    |
      | --ref moved --staged | Sync check of the staged pairs of moved | 1    |

  Scenario Outline: the JSON summary of a narrowed sync-check names its scope beside the project's reach
    Given a project holding one node in each verdict, committed to git with the moved node's document staged
    When sync-check is run with <arguments> --json
    Then the summary's scope is <scope> and its total is <rows>
    And its untracked check and declared documents are the whole-project run's

    Examples:
      | arguments            | scope                            | rows |
      | --ref gone           | {"ref": "gone", "staged": false} | 1    |
      | --staged             | {"ref": null, "staged": true}    | 1    |
      | --ref moved --staged | {"ref": "moved", "staged": true} | 1    |

  Scenario: the whole-project sync-check line keeps its words byte for byte
    Given a project holding one node in each verdict, outside git
    When sync-check is run over the whole project
    Then the closing line reads the words it read before the narrowed lines were named
    And the JSON summary's scope is {"ref": null, "staged": false}

  Scenario: a staged sync-check that git cannot answer counts the project's rows in the whole-project words
    Given a project holding one node in each verdict, outside git
    When sync-check is run with --staged
    Then the closing line reads the words it read before the narrowed lines were named
    And the JSON summary's scope is {"ref": null, "staged": false}

  Scenario: when Git cannot narrow the commit, the ref filter still applies
    Given a project holding one node in each verdict, outside git
    When sync-check is run with --ref gone --staged --json
    Then the summary's scope is {"ref": "gone", "staged": false} and its total is 1
    And its untracked check and declared documents are the whole-project run's
