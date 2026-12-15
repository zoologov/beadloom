# Path Patterns (component)

Internal building block of the infrastructure domain.

**Source:** `src/beadloom/infrastructure/path_patterns.py`

---

## Overview

Answers one question: does a project path name a test by its name and folders. The test
index asks it of every file it reads, and since BDL-083 S4 (`beadloom-m9b6`, BDL-UX #375)
`sync-check` asks it of a file the index has not read yet. The untracked-file check reads
every file the index would read under a node's source, so it meets a test added beside the
code since the last reindex, which `test_files` does not hold. Without this answer such a
test read `untracked_files` until a reindex recorded it.

The matching lived in `context_oracle/test_layout.py` before. `doc_sync` may not import a
peer domain, so the rule moved down to the lowest layer, and the test layout re-exports
`pattern_matches` under its old import path. The test index and the freshness check now
reach one definition rather than one copy each.

A pattern matches the END of a path. One without a `/` matches the file name. One with a
`/` matches the path's last folders and its name, segment by segment, where a `**` segment
stands for any number of folders. Matching is case-sensitive on every platform. A path
inside `__pycache__`, `__snapshots__` or `node_modules` is no test whatever its name, as the
test index has always read it.

## Public surface

- `pattern_matches(pattern, path)` — whether *pattern* matches the end of the
  project-relative *path*.
- `is_test_path(path, patterns)` — whether *path* names a test by one of *patterns*, outside
  every folder of `TEST_SKIP_DIRS`.
- `TEST_SKIP_DIRS` — the folders the test index never reads a test in.

## Collaborators

- `context_oracle/test_layout.py` — `TestLayout.framework_of` matches each framework's
  patterns, and the module re-exports `pattern_matches`.
- `application/reindex/test_index.py` — `_is_test_path`, which decides the test files the
  index records, under a root and beside the code.
- `infrastructure/repository.py` — `RecordedTests`, which counts a file the recorded
  layout's patterns name as a test where that layout reads tests beside the code, so
  `sync-check` leaves a test the index has not read out of a node's untracked files.

> Component doc (BDL-083 S4, `beadloom-m9b6`). Public surface verified against
> `path_patterns.py`.
