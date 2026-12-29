@bead:beadloom-ugmd @node:work-flow
Feature: Recovery requires a current replacement grant

  Scenario: The host withdraws permission during the final inspection of the squash
    Given the tracker saved the completion marker but its acknowledgement was lost
    When the supervisor revokes replacement during the final forge observation
    Then the coordinator receives no permission to resume the pending operation

  Scenario Outline: A marker becomes visible while the writer checks permission
    Given the original writer is about to record a protected squash
    When the tracker reveals a <marker> completion marker during the last permission check
    Then the writer posts no comment and reports <outcome>

    Examples:
      | marker     | outcome |
      | matching   | ok      |
      | duplicate  | partial |
      | mismatched | partial |
