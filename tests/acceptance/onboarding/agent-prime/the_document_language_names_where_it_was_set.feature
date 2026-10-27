# BDL-083 S4, BDL-UX #489, `beadloom-byad`.
#
# Measured on 2026-10-27 at `0b30d7f9` and at `fe90aed5`: over a `.beadloom/flow.yml` with no
# `language:` key, this repository's own, `setup-rules --refresh` wrote a doc-language region
# ending "set by `language: en` in `.beadloom/flow.yml`", and over a project with no flow.yml
# it wrote the same sentence. The region rendered Beadloom's default and named it as the
# project's setting. It now names the key when flow.yml sets one, and names the default and
# the reason when it does not.

@bead:beadloom-byad @node:agent-prime
Feature: the CLAUDE.md document-language sentence names where its language came from

  Scenario: a flow.yml that sets no language tag gets English named as Beadloom's default
    Given a project whose flow.yml is "this repository's, with no language key" and whose CLAUDE.md holds an empty doc-language region
    When beadloom setup-rules refreshes the document-language region
    Then the document-language region ends "English — Beadloom's default: `.beadloom/flow.yml` sets no `language:` tag."

  Scenario: a project with no flow.yml gets English named as the default of a missing file
    Given a project whose flow.yml is "absent" and whose CLAUDE.md holds an empty doc-language region
    When beadloom setup-rules refreshes the document-language region
    Then the document-language region ends "English — Beadloom's default: the project has no `.beadloom/flow.yml` file."

  Scenario: a flow.yml that sets language en keeps the sentence naming the key
    Given a project whose flow.yml is "setting language: en" and whose CLAUDE.md holds an empty doc-language region
    When beadloom setup-rules refreshes the document-language region
    Then the document-language region ends "English — set by `language: en` in `.beadloom/flow.yml`."

  Scenario: a flow.yml that sets language ru gets Russian and the key
    Given a project whose flow.yml is "setting language: ru" and whose CLAUDE.md holds an empty doc-language region
    When beadloom setup-rules refreshes the document-language region
    Then the document-language region ends "Russian — set by `language: ru` in `.beadloom/flow.yml`."

  Scenario: a flow.yml that does not validate gets the default and says no language was read
    Given a project whose flow.yml is "setting language: ru beside an unknown stack" and whose CLAUDE.md holds an empty doc-language region
    When beadloom setup-rules refreshes the document-language region
    Then the document-language region ends "English — Beadloom's default: `.beadloom/flow.yml` is not a valid flow configuration, so no language was read from it."
