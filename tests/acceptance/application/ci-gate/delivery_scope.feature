@node:ci-gate @bead:beadloom-bfnu
Feature: The 10.0.0 scope decision applies only to the reviewed pair

  Scenario: The exact pair remains visible in the original findings
    Given the approved version and flow signature changes
    When the release check applies the reviewed scope decision
    Then the two original findings remain visible
    And the pair leaves no outstanding finding

  Scenario: An extra source change still needs a decision
    Given the approved version and flow signature changes
    And a new file beside the signature reader
    When the release check applies the reviewed scope decision
    Then the two original findings remain visible
    And the adjacent file blocks the delivery
