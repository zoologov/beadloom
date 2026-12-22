@bead:beadloom-sa7s.11 @node:config-check
Feature: Invalid workflow YAML blocks configuration checks without exposing the source

  Scenario: Reading and repairing an unreadable flow
    Given an indexed project with private text beside a YAML syntax error
    When the owner checks the configuration with and without repair
    Then both checks name the location without disclosing the line or changing the project
    And the invalid declaration still prevents the old client writer

  Scenario: An invalid flow is a configuration finding
    Given an indexed project with private text beside a YAML syntax error
    When the Gate checks the project
    Then the Gate identifies the file and blocks without a checker crash
    And correcting the YAML clears the configuration finding

  @bead:beadloom-thy5
  Scenario: An invalid flow cannot crash documentation checks in a configured project
    Given an indexed project with private text beside a YAML syntax error
    And the project has a Beadloom configuration file
    When the Gate checks the project
    Then the Gate identifies the file and blocks without a checker crash
    And correcting the YAML clears the configuration finding
