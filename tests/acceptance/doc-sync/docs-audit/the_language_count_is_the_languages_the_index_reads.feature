# BDL-083 S4, BDL-UX #377 (`beadloom-ywff`). The `language_count` fact read a mapping of its
# own from extension to language, `doc_sync/audit._EXT_TO_LANGUAGE`, beside the index's. It
# had no `.mjs`, `.cjs`, `.vue`, `.kts` or `.mm`, and it had `.cc`, which the index does not
# read. Measured on a tree of one Python, one TypeScript, one ES module and one Vue file: the
# index read four languages and the audit counted two. The audit now reads the index's one
# mapping, `infrastructure/scan_paths.LANGUAGE_OF`.

@bead:beadloom-ywff @node:docs-audit
Feature: the docs audit counts the languages the index reads

  Scenario: a tree with an ES module and a Vue file is counted as the index reads it
    Given a project whose scan path holds "app/core.py", "web/main.ts", "web/build.mjs" and "web/Panel.vue"
    When the project is reindexed and the audit collects its facts
    Then the audit's language count is 4
    And the audit's language count equals the number of languages the index read
