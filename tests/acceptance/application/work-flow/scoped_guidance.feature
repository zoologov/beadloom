@bead:beadloom-sa7s.4 @node:work-flow
Feature: Every selected client executes the same project workflow
  Background:
    Given the trusted project binding determines enrolment independently of the caller
    And the contract separates guidance, required transitions and advisory checks

  Scenario Outline: A caller can use the full workflow with no client registration
    Given a new enrolled project with one verified authority and a pinned policy
    And all three mandatory controls pass without editor or skill configuration
    And the caller is "<surface>"
    When the caller requests the following four operations
      | entry       | selector                    | first observable result           |
      | task-init   | ORD-17 and the order module | Explore and a scope decision      |
      | coordinator | approved item ORD-18        | validated next wave and its owner |
      | checkpoint  | claimed task shop-93c       | version and proposed destinations |
      | templates   | BRIEF                       | a preview and source versions     |
    Then all four use the same policy digest as the portable reference
    And each authorised transition gives the same durable effects as the reference
    And the same blocked action has the same reason on every route
    And no operation installs or modifies a client configuration

    Examples:
      | surface            |
      | Claude Code shell  |
      | Codex shell        |
      | Cursor terminal    |
      | unknown shell tool |
      | human terminal     |
      | optional MCP only  |

  Scenario: Nothing reads the first instruction automatically
    Given the caller ignored AGENTS.md and has no editor hooks
    When the caller submits a claim without a context receipt
    Then no claim or file changes and the refusal names the scoped flow invocation
    When the caller reads the project and task by ID
    Then Beadloom returns the current obligations and a bound receipt
    And the receipt makes no claim that the caller understood the text

  Scenario: Bare commands discover the next input without side effects
    Given several ready assignments and no selected task
    When the operator invokes beadloom flow and each of the four bare verbs in JSON mode
    Then the root reports the project, capabilities and command registry
    And task-init, coordinator and checkpoint report the missing selectors
    And templates lists the available forms
    And the commands neither wait for input nor claim the first task

  Scenario Outline: The receipt cannot be used to authorise an unrelated write
    Given a scoped read of shop-93c under the current policy
    When a new mutation presents <receipt>
    Then Beadloom refuses the operation before any external write
    And the caller is told how to obtain the permitted context

    Examples:
      | receipt                          |
      | another actor's receipt          |
      | a receipt for a different task   |
      | a receipt for a retired policy   |
      | an expired receipt               |
      | a forged reference               |
      | a receipt from an old claim      |
      | a revoked workspace's receipt    |

  Scenario: A single policy change reaches all roles and callers
    Given all five roles have the project duty to record skipped checks
    When the maintainer changes that duty once in the common layer
    Then each caller resolves the new obligation and its source
    And omitting the evidence prevents role completion on CLI and MCP

  Scenario: Neutral setup leaves client settings alone
    Given a user-owned CLAUDE.md, AGENTS.md and existing editor settings
    When portable setup, refresh and config-check repair each run twice
    Then no vendor directory, skill registration or home-directory file is written
    And original human instructions and Beads sections are byte-identical
    And a CLI-only caller can start with none of those files present
