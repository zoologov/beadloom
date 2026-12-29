@bead:beadloom-sa7s.2 @node:work-flow
Feature: A verified project-wide upgrade

  Scenario: Upgrade preserves the previously shared project rules
    Given the legacy Claude project fragment also supplies shared rules to Cursor
    When the maintainer performs the verified project-wide conversion
    Then every common rule is resolved once without requiring a Claude client
    And the converted project runs without old client files or the migration tool
    And a second conversion of the same version changes nothing

  Scenario: One cutover preserves existing tasks and all planning documents
    Given the planning tree includes a roadmap, features, archived work and an issue log
    And an unfinished task has a claim, dependencies, comments and uncommitted changes
    When the converter switches the project to the neutral planning root
    Then every document has one destination and every active link resolves
    And all task IDs, dependencies, owners, comments, decisions and pending edits survive
    And a fresh inspection by ID returns the same next step with a new authority epoch
    And an attempt to write with the old authority cannot change the project

  Scenario Outline: An unsafe conversion cannot begin
    Given the conversion inventory reports <gap>
    When an operator requests the project-wide switch
    Then no new installation is activated and the failing prerequisite is named
    And the old project data remains intact

    Examples:
      | gap                                                         |
      | a backup containing Git history but missing untracked work    |
      | a tracker export that disagrees with the live tracker         |
      | a failed restore on the isolated copy                         |
      | two source paths map to the same destination                  |
      | a managed setting mixed with an unidentified manual edit      |
      | another writer still able to change the project               |
      | a source file changed since the approved preview              |

  Scenario Outline: Conflicting or unowned issue data prevents conversion
    Given the conversion inventory reports <gap>
    When an operator requests the project-wide switch
    Then no new installation is activated and the failing prerequisite is named
    And the old project data remains intact

    Examples:
      | gap                                                          |
      | a private file would appear in the managed Issues collection  |
      | the log and archive disagree on an issue's disposition        |
      | the log and archive describe different issues with one number |

  Scenario Outline: Interrupted conversion never enables two writers
    Given a frozen project with a verified backup and a recorded conversion
    When the process stops <point>
    Then both installations refuse normal writes until verified recovery
    When the operator resumes that conversion from recorded effects
    Then exactly one root and one writer become active after all controls pass
    And the same task graph, approvals and local edits are present exactly once

    Examples:
      | point                                          |
      | after staging documents but before rebinding    |
      | after rebinding but before activation           |
      | after activation but before final verification  |

  Scenario: Rollback restores the original installation from the backup
    Given conversion failed and a newer local edit exists
    When the operator fences all writers and restores the verified backup
    Then the newer edit is preserved separately for reconciliation
    And the original release, working tree, configuration and tracker agree
    And external changes are reconciled before one writer is allowed to resume
    And the new release has no switch for running the old process

  Scenario: A fresh and a converted installation expose the same workflow
    Given equivalent policies and the installed release without the converter
    When the operator lists commands and MCP tools and runs setup, refresh and repair
    Then both installations expose the same four workflow commands
    And the generic bridge has only work_inspect and work_apply for this workflow
    And old process tools, client setup commands and managed editor hooks stay absent
    And unrelated commands, user files and human-owned settings remain intact

  Scenario Outline: Conflicting configuration cannot silently weaken the workflow
    Given <condition>
    When an adopter requests an upgrade
    Then setup names the conflict and preserves all disputed files
    And a mandatory obligation cannot be removed by the upgrade

    Examples:
      | condition                                                      |
      | the legacy and proposed project rule fragments differ            |
      | a managed file has changed since its last recorded generation    |
      | a local override attempts to waive a required review             |
      | an inherited instruction has no disposition or owner             |
      | a Python-only rule appears in an unrelated stack                 |
      | a project-only rule appears in the shipped core                  |
      | a legacy command still requires a shared writable checkout       |
      | the proposed project fragment would discard a human addition     |
      | an unresolved mandatory guard would become a warning             |

  Scenario: Every migration group is traceable after a neutral upgrade
    Given the baseline instructions, project overlays, four commands and five role files
    When the maintainer runs a read-only migration preview against a copy
    Then every baseline line belongs to a migration group
    And each obligation names its source, destination and verification method
    And the report separates approved replacements from unresolved conflicts
    And the original source bytes, tracker state and client settings are unchanged

  Scenario: Historical information cannot override a current capability
    Given a legacy example says export version 1 and the installed exporter declares 2
    When a caller asks for current federation guidance
    Then the active reference uses version 2 and identifies the implementation source
    And the historical example remains available only as migration evidence

  Scenario: Conversion preserves issues that predate allocation
    Given old descriptions, separate number reservations and an archive
    And some original entries predate reservations
    When the operator converts them into the common Issues collection
    Then historical numbers, bodies, dispositions and work links survive
    And no invented owner or duplicate reservation appears
    And the index agrees with the canonical records after regeneration
