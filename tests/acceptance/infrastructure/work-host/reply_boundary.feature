@bead:beadloom-2no4 @node:work-host
Feature: A host reply belongs to the request that produced it

  Scenario: The client times out before a reply arrives
    Given a connected host socket
    When the client times out after sending its first command
    And the host replies late
    Then a second command cannot consume that reply

  Scenario: Another exchange's acknowledgement cannot confirm an operation
    Given a connected host socket
    When a response for the wrong exchange arrives
    Then the client refuses the mismatched response
