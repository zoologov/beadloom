# BDL-083 S4, BDL-UX #376 (`beadloom-gzla`). `beadloom watch` kept its own list of the
# extensions it reacts to: seven of the index's twenty code extensions beside the graph's YAML
# and the documents. An edit to a `.vue`, `.mjs`, `.kt` or `.swift` file under a watched
# folder started no reindex, although the reindex reads that file. The watcher now watches the
# index's one list, `infrastructure/scan_paths.CODE_EXTENSIONS`, and the TUI watches the
# watcher's set.

@bead:beadloom-gzla @node:watcher
Feature: beadloom watch starts a reindex on an edit to any file the index reads

  Scenario Outline: an edit to a code file of an extension the old list missed starts a reindex
    Given a project whose source folder holds "src/app/<file>"
    When the watcher sees "src/app/<file>" change
    Then the watcher runs one incremental reindex over 1 file

    Examples:
      | file          |
      | Panel.vue     |
      | build.mjs     |
      | Screen.kt     |
      | Bridge.swift  |
      | add.c         |

  Scenario: an edit to a file the index does not read starts nothing
    Given a project whose source folder holds "src/app/tool.rb"
    When the watcher sees "src/app/tool.rb" change
    Then the watcher runs no reindex
