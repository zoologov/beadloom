@bead:beadloom-sa7s.17 @node:work-flow
Feature: Authenticate the isolated GitHub App rehearsal

  Scenario: A delivery cannot choose a different installation
    Given a signed PR event from the disposable repository
    When the installation changes even with a valid delivery signature
    Then the receiver rejects the event before it becomes work

  Scenario: Revoke a verdict without changing the commit
    Given a current signed Gate decision for the disposable PR
    When its evidence generation is revoked
    Then the old success cannot grant admission
