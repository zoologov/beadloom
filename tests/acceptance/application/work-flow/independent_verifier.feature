@bead:beadloom-sa7s.15 @node:work-flow
Feature: Independent workflow verification for a protected pull request

  Scenario: The independent check can run before any job finishes
    Given a real candidate with a separate authority and nine required issuers
    When the verifier evaluates the candidate without its own check run
    Then the application can report success on this exact revision
    And completion still needs all nine successful checks

  Scenario: An Actions job cannot impersonate the independent verifier
    Given a real candidate with a separate authority and nine required issuers
    When GitHub Actions reports success under the independent name
    Then the verifier rejects final acceptance
