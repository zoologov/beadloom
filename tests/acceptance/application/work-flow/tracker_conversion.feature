@bead:beadloom-sa7s.14 @node:work-flow
Feature: Preserve tracker records without granting authority

  Scenario: A reviewed hold survives a change of installation
    Given a claimed epic, a returned task and a free queue with waiting users
    When the operator verifies the owner's individual holds and converts the copy
    Then every row is unchanged and no held record is assigned work

  Scenario: A previously reviewed queue changes
    Given a claimed epic, a returned task and a free queue with waiting users
    When another user joins the queue after the review
    Then the stale decision prevents conversion

  Scenario: Restore needs the approved database identity
    Given an embedded database with the same export but another project UUID
    When the operator checks the restored project
    Then identity verification refuses the conversion
