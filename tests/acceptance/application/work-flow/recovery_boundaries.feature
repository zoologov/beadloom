@bead:beadloom-2no4 @node:work-flow
Feature: Recovery retains the original approved input and all accepted effects

  Scenario: A repeated check name cannot create an impossible plan
    Given an approved brief that requires the same check twice
    When the host tries to allocate the assignments
    Then it refuses the plan before reserving a graph or writing a file

  Scenario: An assignment identifies the original transport request
    Given a CLI creation interrupted after tracker allocation
    When a fresh planning authority resumes directly by one assignment
    Then MCP and the tracker confirm the same four IDs with no new allocation

  Scenario: The checkpoint survives loss of its transport response
    Given MCP lost the reply after writing a checkpoint comment
    When a fresh assignment authority resumes the pending command
    Then the CLI replays the original checkpoint without a second comment

  Scenario: A retired issue remains part of the history
    Given a retired number with a historical link to the work item
    When the work is created without claiming the retired number
    Then the original number remains reserved and does not prevent closure

  Scenario: A crash at first publication leaves a recoverable issue
    Given a project ready to record its first issue
    When the publishing process stops as soon as the issue appears
    Then retry verifies the same file without a second record

  Scenario: A role can recover the exact CLI request after losing the close reply
    Given the CLI lost a role completion reply
    When a fresh role authority resumes the pending close
    Then the original close receipt replays once through MCP

  @bead:beadloom-unmd
  Scenario Outline: An unreadable specification cannot be approved
    Given a proposed BRIEF with <defect>
    When the planner checks the draft and reports <reason>
    Then it refuses the plan before reserving a graph or writing a file

    Examples:
      | defect                       | reason              |
      | an extra byte above 8 MiB    | oversized_document  |
      | an empty decision reason     | incomplete_approval |
      | a partial decision record    | incomplete_approval |
      | a blank acceptance criterion | incomplete_approval |
