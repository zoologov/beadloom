@bead:beadloom-sa7s.19 @node:work-flow
Feature: React to signed webhook deliveries on a supervised host

  Scenario: Redelivery after a restart
    Given a valid sandbox pull request delivery
    When the same delivery is received after reopening the durable inbox
    Then exactly one work item is available

  Scenario: Reject crossing the installation boundary
    Given a valid sandbox pull request delivery
    When the signed event belongs to another repository
    Then the receiver refuses it before writing any work
