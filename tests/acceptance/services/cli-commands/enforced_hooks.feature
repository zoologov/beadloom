@bead:beadloom-sa7s.3 @node:cli-commands
Feature: Optional hooks report their effective installation

  Scenario Outline: Git hook installation is observable and never grants acceptance
    Given <layout>
    When hook installation is requested
    Then the report shows <result>
    And an inaccessible hook cannot be reported as verified
    And no user hook is overwritten
    And the protected decision still verifies evidence independently

    Examples:
      | layout                                     | result                               |
      | a default Git checkout                     | the invocation probe at the real path |
      | a repository with a custom hooks directory | the effective path or a named refusal |
      | a linked worktree                          | the effective worktree path           |
      | a conflicting pre-existing hook            | an ownership conflict                 |
      | a project with no Git metadata             | no Git interception available         |
