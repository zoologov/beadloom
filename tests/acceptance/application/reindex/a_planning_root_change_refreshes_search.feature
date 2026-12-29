@bead:beadloom-o3ks @node:reindex
Feature: Planning search follows the configured root after an incremental reindex

  @bead:beadloom-fvjb
  Scenario Outline: A newly listed plan stays searchable after an ordinary refresh
    Given a project with code and the planning pattern "<pattern>"
    When I add a matching plan without editing the code and run reindex
    Then search finds it on the first refresh, a repeat and a full build

    Examples:
      | pattern            |
      | ./outline/*/*.md   |
      | outline/[AB]*/*.md |
      | outline/*/*.md     |

  @bead:beadloom-fvjb
  Scenario: A plan removed after discovery does not hide the manual on retry
    Given a plan and a linked manual sharing one index key
    When the selected plan disappears before the index reads its text
    Then search and documentation sync recover the manual as in a full build

  @bead:beadloom-fvjb
  Scenario Outline: A readable plan omitted by the directory listing yields to the manual
    Given a plan and a linked manual sharing one index key
    When the listing omits that readable plan <change>
    Then search and documentation sync recover the manual as in a full build

    Examples:
      | change              |
      | with unchanged code |
      | with a source edit  |

  @bead:beadloom-9qbv
  Scenario: An edit to the plan alone changes search in a project with code
    Given a configured plan with an unchanged source file
    When I edit only the plan and refresh the index
    Then search returns the revised plan and forgets its previous wording

  @bead:beadloom-9qbv
  Scenario: Removing a plan restores the manual it displaced
    Given a plan and a linked manual sharing one index key
    When I delete the plan and edit the source without changing the binding
    Then search and documentation sync recover the manual as in a full build

  Scenario: Only the binding changes
    Given a searchable plan and a second plan in a different tree
    When I bind the project to the second tree and run reindex
    Then planning search finds only the second plan

  Scenario: An unreadable binding rules out implicit planning roots
    Given a searchable plan and a second plan in a different tree
    When I write invalid flow YAML and run reindex
    Then planning search finds neither plan

  Scenario: Removing a declaration changes both document directories
    Given a searchable plan and a second plan in a different tree
    And a configuration selecting the second plan and a custom reference directory
    When I remove the configuration and run reindex
    Then search finds the original plan and the default reference

  Scenario: An unreadable project configuration stops the rebuild
    Given a searchable plan and a second plan in a different tree
    When I break the project configuration
    Then both reindex modes report the failure and preserve the previous search results
    And repairing the configuration restores ordinary indexing

  Scenario: An explicit docs directory takes precedence
    Given a searchable plan and a second plan in a different tree
    And a configuration selecting the second plan and a custom reference directory
    When I run reindex with the default directory specified explicitly
    Then search finds the default reference and keeps the selected plan

  Scenario: A shared manual remains searchable across directory overrides
    Given a project configured to read a manual in a sibling directory
    When I build the full index and temporarily select the local documentation
    Then an ordinary reindex finds the shared manual again

  Scenario: A missing docs directory does not hide a missing guide
    Given a searchable plan and a second plan in a different tree
    And a declared guide in a missing docs directory
    When I bind the project to the second tree and run reindex
    Then sync-check reports the missing guide after refresh, repeat and full rebuild

  @bead:beadloom-2am1
  Scenario: A plan temporarily hides a manual whose pairing was attested
    Given a plan and a linked manual sharing one index key
    And the manual was attested before the plan took precedence
    When I change the code while the manual is hidden and remove the plan
    Then the restored manual is stale against its attested baseline

  @bead:beadloom-2am1 @node:doc-roots
  Scenario Outline: Discovery reads the same planning path as the workflow
    Given a configured plan with an unchanged source file
    When I move the plan and its binding to "<directory>"
    Then the plan is searchable at "<directory>" and ACTIVE uses the same folder

    Examples:
      | directory              |
      | Project Plans/features |
      | Планы/задачи           |

  @bead:beadloom-sa7s.33
  Scenario Outline: An attestation stays with its original documentation directory
    Given a plan and a linked manual sharing one index key
    And only the manual in the original directory was attested
    When a <mode> refresh changes the directory and selects the plan together
    Then removing the plan after a code edit leaves the replacement manual unverified

    Examples:
      | mode        |
      | full        |
      | incremental |

  @bead:beadloom-oul2 @node:doc-roots
  Scenario Outline: A literal planning directory can contain punctuation
    Given a configured plan with an unchanged source file
    When I move the plan and its binding to "<directory>"
    Then the plan is searchable at "<directory>" and ACTIVE uses the same folder

    Examples:
      | directory          |
      | plan+docs/features |
      | R&D/features       |

  @bead:beadloom-oul2
  Scenario Outline: A retry after a failed full search build preserves an attestation
    Given a plan and a linked manual sharing one index key
    And only the manual in the original directory was attested
    When full indexing fails during search with the manual <visibility>
    And I retry indexing after a code edit with the manual visible
    Then the restored manual is stale against its attested baseline

    Examples:
      | visibility       |
      | visible          |
      | hidden by a plan |
