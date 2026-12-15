# BDL-083 S4, BDL-UX #531, `beadloom-7kn9`.
#
# Measured on 2026-11-22 at `ccf1f2b0` over fresh fixtures: a Gemfile heredoc naming
# `gem "rspec"` made doctor confirm an rspec claim and `setup-rules --refresh` write
# `- **Tests:** rspec`; POM CDATA naming a testng dependency did the same for testng and
# rendered `- **Tests:** junit, testng`. Heredoc and CDATA bodies are data, not declarations.

@bead:beadloom-7kn9 @node:agent-prime
Feature: literal text in a dependency manifest declares no dependency

  Scenario: a Gemfile heredoc naming rspec adds no test tool to either surface
    Given the monorepo fixture whose root Gemfile declares rails and whose heredoc names rspec, indexed
    When beadloom setup-rules refreshes literal manifest facts and doctor runs
    Then the refreshed project-info region has no tests line
    And doctor has no test framework row for the literal-only claim

  @bead:beadloom-dni5
  Scenario: a quoted heredoc delimiter containing a hyphen encloses literal gem text
    Given the indexed root Gemfile declares rails and names rspec inside a quoted RUBY-1 heredoc
    When beadloom setup-rules refreshes literal manifest facts and doctor runs
    Then the refreshed project-info region has no tests line
    And doctor has no test framework row for the literal-only claim

  @bead:beadloom-ba9w.32
  Scenario Outline: physical Ruby lines and interpolated openers keep heredoc text literal
    Given the indexed root Gemfile names rspec inside a heredoc with <shape>
    When beadloom setup-rules refreshes literal manifest facts and doctor runs
    Then the refreshed project-info region has no tests line
    And doctor has no test framework row for the literal-only claim

    Examples:
      | shape                    |
      | a form feed in its body  |
      | an interpolated opener   |

  Scenario: POM CDATA naming testng adds no test tool beside declared junit
    Given the monorepo fixture whose root POM declares junit and whose CDATA names testng, indexed
    When beadloom setup-rules refreshes literal manifest facts and doctor runs
    Then the refreshed project-info tests lines read "- **Tests:** junit"
    And doctor's literal manifest row reads "[ok] Test framework claim is declared by this project: junit"
