# BDL-083 S4, BDL-UX #376 (`beadloom-gzla`). The onboarding scanner kept its own list of code
# extensions: `.rb` in, and `.mjs`, `.cjs`, `.kts`, `.swift` and the C family out. So `init`
# wrote no scan path for a folder of ES modules or of C code although the index reads both,
# and wrote one for a folder of Ruby although the index reads no Ruby. The scanner now reads
# the index's one list, `infrastructure/scan_paths.CODE_EXTENSIONS`.
#
# Swift keeps the rule BDL-076 R2 finding 7 decided: it is read through the Package.swift
# target that holds it, and a Swift file outside every target is named as unread rather than
# guessed into a folder node.

@bead:beadloom-gzla @node:agent-prime
Feature: init scans the files the index reads, by the index's own list of code extensions

  Scenario: a folder holding only ES modules or C code is a scan path, and the index reads it
    Given a project with the files "src/app/core.py", "tools/build.mjs", "native/add.c"
    When beadloom init is run without prompts
    And beadloom reindex is run
    Then the scan paths init writes are exactly "native", "src", "tools"
    And the languages init writes include ".c", ".mjs", ".py"
    And the index reads the code files "native/add.c", "src/app/core.py", "tools/build.mjs"

  Scenario: a folder holding only Ruby is no scan path, since the index reads no Ruby
    Given a project with the files "src/app/core.py", "legacy/tool.rb"
    When beadloom init is run without prompts
    Then the scan paths init writes are exactly "src"
    And the languages init writes include ".py"

  Scenario: a Swift file outside every Package.swift target stays unread and is named
    Given a project with the files "src/app/core.py", "ios/Bridge.swift"
    When beadloom init is run without prompts
    Then the scan paths init writes are exactly "src"
    And init says it did not read 1 .swift file
