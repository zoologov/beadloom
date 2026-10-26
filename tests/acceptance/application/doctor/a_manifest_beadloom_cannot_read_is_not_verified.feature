# BDL-083 S4, BDL-UX #478, `beadloom-atvb`.
#
# Measured on 2026-10-26 at `83790382` over the monorepo fixture with a root package.json
# whose first line inside the object is the comment `// the web client`: JSON has no comments,
# so the file does not parse, and the reader returned the empty declaration. Doctor read a
# `**Tests:** jest` claim as
# `[warn] Test framework claim names nothing this project declares: jest (declared: no dependency)`
# over a manifest that declares jest. A manifest that is present and that Beadloom could not
# read is now named as not read, and the claim reads as not verified. A UTF-8 byte-order mark
# made the same file fail to parse and hid a TOML manifest's first table; it is now read past.

@bead:beadloom-atvb @node:doctor
Feature: a dependency manifest Beadloom cannot read leaves a claim not verified

  Scenario: a package.json holding a comment leaves the test framework claim not verified, naming the file
    Given the monorepo fixture whose root package.json declares jest under the comment line "// the web client", with CLAUDE.md claiming "jest", indexed
    When beadloom doctor runs over the test framework claim
    Then the test framework row reads "[info] Test framework claim 'jest'; Beadloom could not read package.json (not JSON: Expecting property name enclosed in double quotes at line 2, column 3) — not verified."
    And the closing line counts no warning and 1 info

  Scenario: a package.json that begins with a byte-order mark declares its dependencies
    Given the monorepo fixture whose root package.json declares jest after a UTF-8 byte-order mark, with CLAUDE.md claiming "jest", indexed
    When beadloom doctor runs over the test framework claim
    Then the test framework row reads "[ok] Test framework claim is declared by this project: jest"
