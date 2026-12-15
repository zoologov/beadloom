# BDL-083 S4, BDL-UX #377 (`beadloom-ywff`). `beadloom watch` watched four fixed folders,
# `docs`, `src`, `lib` and `app`, beside the graph directory, rather than the scan paths the
# index reads. On the monorepo fixture, whose code lives under `backend/src` and
# `frontend/src` as it does in the first client's repository, it watched the graph and the
# documents and no code folder, and an edit to a frontend file started no reindex. Its first
# line read `Watching: .beadloom/_graph, docs`, which named the paths and not how many there
# were, and a project with nothing to watch printed an error instead of a count.
#
# The watcher now watches the graph directory, the docs directory and every scan path in
# `.beadloom/config.yml` that exists on disk, and its first line says how many paths it
# watches and which, zero included. The TUI's file watcher reads the same paths through the
# same function.

@bead:beadloom-ywff @node:watcher
Feature: beadloom watch watches the paths the index reads and names them in its first line

  Scenario: on the monorepo, the watcher names the two projects' scan paths
    Given the monorepo fixture
    When the watcher starts
    Then its first line reads "4 path(s) watched: .beadloom/_graph, docs, backend/src, frontend/src"

  Scenario: an edit to a TypeScript file under frontend/ starts a reindex
    Given the monorepo fixture
    When "frontend/src/shared/lib/percent.ts" changes while the watcher runs
    Then the watcher runs one incremental reindex over 1 file

  Scenario: a project with nothing on disk to watch says so in its first line
    Given a project with no graph directory, no docs directory and no scan path on disk
    When the watcher starts
    Then its first line reads "0 path(s) watched: none"
