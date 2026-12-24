@bead:beadloom-ct2e @node:work-flow
Feature: A fresh caller can recover only its authorised task context
  Scenario: The recipient of checkpoint 12 can reproduce the first failure by ID
    Given the authority confirms a pending offer of ORD-17 to the second developer
    When the recipient opens the assignment with its ID alone
    Then the view includes the reason for D1 and the measured 3 instead of 2
    And the outstanding checks are visible without transferring ownership

  Scenario: A fresh review starts without the author's conclusions
    Given the authority confirms a review of ORD-17 for an independent reviewer
    When the recipient opens the assignment with its ID alone
    Then the reviewer receives the approved scope and evidence without the author's progress

  Scenario: A revoked read cannot expose a partially verified decision
    Given the authority confirms a pending offer of ORD-17 to the second developer
    And the authority epoch changes before the answer is delivered
    When the recipient opens the assignment with its ID alone
    Then the reader receives a conflict without a decision, checkpoint or action
