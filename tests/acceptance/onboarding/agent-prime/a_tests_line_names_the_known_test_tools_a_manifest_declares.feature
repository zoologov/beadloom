# BDL-083 S4, BDL-UX #506, `beadloom-7dsh`.
#
# Measured on 2026-10-28 at `2f5ee3cd` over the monorepo fixture: `setup-rules --refresh` wrote
# a `**Tests:**` line for one name, `pytest`, so a package.json declaring jest and a go.mod
# requiring testify got none. The renderer and doctor's test-framework sub-check now read one
# list of the test tools Beadloom knows, so the line names every known tool the manifests
# declare and doctor reads it `ok`.

@bead:beadloom-7dsh @node:agent-prime
Feature: a tests line in CLAUDE.md names the known test tools a manifest declares

  Scenario: a package.json declaring jest gets a tests line doctor reads ok
    Given the monorepo fixture whose root package.json declares "express" and the dev dependency "jest", indexed
    When beadloom setup-rules refreshes the known test tools and doctor runs
    Then the refreshed project-info region reads "- **Stack:** TypeScript — express / - **Tests:** jest"
    And doctor's row over the refreshed tests line reads "[ok] Test framework claim is declared by this project: jest"

  Scenario: a go.mod requiring testify gets a tests line doctor reads ok
    Given the monorepo fixture whose root go.mod requires "github.com/spf13/cobra" and "github.com/stretchr/testify", indexed
    When beadloom setup-rules refreshes the known test tools and doctor runs
    Then the refreshed project-info region reads "- **Stack:** TypeScript / - **Tests:** testify"
    And doctor's row over the refreshed tests line reads "[ok] Test framework claim is declared by this project: testify"

  Scenario: a package.json declaring no known test tool gets no tests line
    Given the monorepo fixture whose root package.json declares "express" and the dev dependency "eslint", indexed
    When beadloom setup-rules refreshes the known test tools and doctor runs
    Then the refreshed project-info region reads "- **Stack:** TypeScript — express"
    And doctor has no row over the refreshed tests line
