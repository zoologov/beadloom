# BDL-083 S4, BDL-UX #420, `beadloom-tnyn`.
#
# Found by `beadloom-vb4b` on 2026-10-24 and measured by this bead at 73564924. Over a git copy
# of the every-verdict project, which declares no reference document, `sync-check --ref NOPE`,
# `--ref NOPE --staged`, `--ref gone --staged` and a `--staged` run with nothing staged each
# printed `No sync pairs found; measured by ...`, naming neither the ref nor the staging, while
# `--json` said `"scope": "ref:NOPE"`. Over a project that declares reference documents the same
# flags printed the reference rows and `Sync check of NOPE: 0 row(s): ...`. `sync-update NOPE
# --check` printed `No sync pairs found for NOPE.` over both, in words of its own.
#
# The rule is #412's applied to the empty case: a narrowed run that matched no pair counts its
# zero rows under the lead `CheckPopulation` names, with the reach as the project's, whatever the
# project declares; `sync-update --check` prints the same line; the whole-project sentence over a
# project with no pair keeps its words, byte for byte.

@bead:beadloom-tnyn @node:sync-check
Feature: a narrowed sync-check that matched no pair names the rows it counted

  Scenario Outline: a narrowed sync-check that matched no pair counts zero rows under the lead that names them
    Given a project with <references>, committed to git with <staging>
    When sync-check is run with <arguments>
    Then no line says "No sync pairs found"
    And the closing line is led by "<lead>" and counts 0 row(s)
    And it states the reach the whole-project run read as the project's

    Examples:
      | references            | staging                           | arguments             | lead                                     |
      | no reference document | the stale node's document staged  | --ref NOPE            | Sync check of NOPE                       |
      | no reference document | the stale node's document staged  | --ref NOPE --staged   | Sync check of the staged pairs of NOPE   |
      | no reference document | the stale node's document staged  | --ref gone --staged   | Sync check of the staged pairs of gone   |
      | no reference document | nothing staged                    | --staged              | Sync check of the staged pairs           |
      | reference documents   | nothing staged                    | --ref NOPE            | Sync check of NOPE                       |
      | reference documents   | nothing staged                    | --ref NOPE --staged   | Sync check of the staged pairs of NOPE   |
      | reference documents   | nothing staged                    | --ref steady --staged | Sync check of the staged pairs of steady |
      | reference documents   | nothing staged                    | --staged              | Sync check of the staged pairs           |

  Scenario Outline: sync-update --check over a ref no pair names prints the closing line sync-check --ref prints
    Given a project with <references>, committed to git with nothing staged
    When sync-update NOPE is run with --check
    Then no line says "No sync pairs found"
    And its one line is the closing line sync-check --ref NOPE prints over the project

    Examples:
      | references            |
      | no reference document |
      | reference documents   |

  Scenario Outline: the report of a narrowed sync-check that matched no pair names its rows and withholds up to date
    Given a project with <references>, committed to git with nothing staged
    When the sync-check report is printed with --ref NOPE
    Then the report is headed "## Beadloom Doc Sync Report of NOPE"
    And it counts 0 row(s) the check judged and does not say the documentation is up to date

    Examples:
      | references            |
      | no reference document |
      | reference documents   |

  Scenario: the whole-project sync-check over a project with no pair keeps its sentence byte for byte
    Given a project with no node, outside git
    When sync-check is run over that project
    Then its one line is the sentence "No sync pairs found" and the instrument that measured it

  Scenario: a staged sync-check git cannot answer over a project with no pair keeps the whole-project sentence
    Given a project with no node, outside git
    When sync-check is run over that project with --staged
    Then its first line says git could not say what the commit stages
    And its last line is the sentence "No sync pairs found" and the instrument that measured it
