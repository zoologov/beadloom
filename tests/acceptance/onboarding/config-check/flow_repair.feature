@bead:beadloom-sa7s.28 @node:config-check
Feature: Check the flow before creating project guidance

  Scenario Outline: Reject invalid client selections before repair
    Given a flow with the tools setting "<tools>"
    When the owner requests configuration repair
    Then the error names "<error>" in the flow
    And the project still contains only its original flow file

    Examples:
      | tools      | error           |
      | [unknown]  | unknown tool    |
      | [[claude]] | list of strings |

  Scenario Outline: Treat invalid tagged scalars as unreadable configuration
    Given a flow with the tools setting "<tools>"
    When the owner requests configuration repair
    Then the error names "invalid YAML" in the flow
    And the project still contains only its original flow file
    And the old client writer remains blocked

    Examples:
      | tools                       |
      | !!bool private-fixture      |
      | !!timestamp private-fixture |
      | !!int ''                    |
      | !!float ''                  |

  @bead:beadloom-bvtq
  Scenario Outline: An unreadable or ambiguous declaration grants no write permission
    Given the workflow file contains <defect>
    When the owner requests configuration repair
    Then the error names "<error>" in the flow
    And the project still contains only its original flow file
    And the old client writer remains blocked

    Examples:
      | defect                          | error        |
      | a mapping tagged as a timestamp | invalid YAML |
      | an overflowing number           | invalid YAML |
      | more than one MiB               | 1 MiB        |
      | a sequence at the root          | top-level    |
      | work and legacy tools together  | tools        |
