# BDL-083 S4, BDL-UX #366, `beadloom-ba9w.30`.
#
# Measured on 2026-10-21 on the S4 code (`6218a4ef`). This repository declares
# `src/beadloom/site_scaffold/e2e` a test root, inside the source of `vitepress-site`, and
# the 54 files under it (33 Playwright specs, their configuration and 20 helpers) were pairs
# of `services/vitepress-site.md`: one line appended to a spec read `stale (hash_changed)`
# and `sync-check` exited 2. The #349 rule reached tests outside every root and left a root
# declared inside a source pairing as code. On a copy of the monorepo fixture the same held
# for a root declared inside the dashboard page's source, a node whose only file is a spec
# read "every file belongs to a nested node", and a Python test beside the code was a module
# the document had to name (`missing_modules`).
#
# The rule is the owner's ruling of 2026-10-20: a file under a declared test root is a test
# wherever the root lies. It pairs with no document, it is no untracked file and no module
# of its node, and the test binding still holds it. A node whose only files are tests reads
# a reason of its own.

@bead:beadloom-ba9w.30 @node:sync-check
Feature: a file under a test root is a test wherever the root lies

  Scenario: an edit under a test root inside a source leaves the node's document fresh
    Given the monorepo fixture with a test root inside the dashboard page's source
    And sync-check has recorded its verdict over that tree
    When the spec and its helper under that root are edited and the index is rebuilt
    Then sync-check exits 0
    And no pair of the dashboard page names a file under the test root
    And the spec under the test root is still bound to the dashboard page as its test

  Scenario: a node whose only files are tests says so
    Given the monorepo fixture with a node whose only file is a spec beside the code
    Then sync-check names the node unchecked because every file under it is a test

  Scenario: a Python test beside the code is not a module its document must name
    Given the monorepo fixture with a Python test beside the file history's code
    Then sync-check exits 0
    And no pair of the file history reads a missing module
