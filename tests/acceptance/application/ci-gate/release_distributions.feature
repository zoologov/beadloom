@node:ci-gate
Feature: A release contains the package without the maintainer's workspace

  @bead:beadloom-sa7s.7
  Scenario: Building from a project with private state
    Given the release source alongside private tracker, client and planning files
    When the release build makes a source archive and a wheel from it
    Then neither archive carries the private files
    And the wheel contains the public package and all its resources
    And the source archive contains the build inputs for that same package

  @bead:beadloom-lmhn
  Scenario: Recording a pair of distributions against the reviewed Git commit
    Given the release inputs in a local repository at a known commit
    When the release build makes a source archive and a wheel from it
    Then the offline check records that commit, both archives and the source-only kit
    And rebuilding with an uncommitted kit change fails the same check

  @bead:beadloom-zuht
  Scenario: A damaged source archive still lists every expected input
    Given the release inputs in a local repository at a known commit
    When the release build makes a source archive and a wheel from it
    And the source archive loses its gzip trailer
    Then the offline check refuses the pair without recording evidence
