@bead:beadloom-odvo @node:cli-commands
Feature: Bare workflow commands in a project without client files
  Scenario: A terminal can discover the workflow and project records without writing
    Given a project with no editor or tracker configuration
    When I inspect the workflow and its four entries without selecting a task
    Then each entry reports the same project policy and grants no write permission
    And the CLI names missing inputs and offers the project record templates
    And the project directory remains empty
