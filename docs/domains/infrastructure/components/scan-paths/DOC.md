# Scan Paths (component)

Internal building block of the infrastructure domain.

**Source:** `src/beadloom/infrastructure/scan_paths.py`, `src/beadloom/infrastructure/python_projects.py`

---

## Overview

A small, domain-agnostic reader of what the code index scans: the source scan
directories for a project, the extensions it reads in them and the files that gives. It reads `scan_paths` from `.beadloom/config.yml`
and falls back to `["src", "lib", "app"]` when the config is absent or has no
`scan_paths`.

It lives in `infrastructure` (the lowest layer) so that domains — notably
`graph` (the import resolver) — and the `application` reindex orchestrator can
both resolve scan directories without a domain reaching UP into `application`.
This closes the historic `graph -> application.reindex` layering inversion
(BDL-059 S3): the dependency now points DOWN into infrastructure, satisfying the
`architecture-layers` rule without any lazy-import workaround.

## Public surface

- `resolve_scan_paths(project_root)` — return the list of scan directory names
  for the project, read from `config.yml` (or the default fallback).
- `CODE_EXTENSIONS` (BDL-083 S4, BDL-UX #375) — the extensions the index reads as code under
  a scan path, whether or not a grammar for one is installed: the index's one list, moved here
  from `application/reindex/models.py`, which re-exports it as `_CODE_EXTENSIONS`.
- `LANGUAGE_OF` (BDL-UX #377) — the language each extension of `CODE_EXTENSIONS` is written in,
  by its own name (`.mjs` → `JavaScript`, `.vue` → `Vue`): the index's one mapping, moved here
  from `application/reindex/unread_code.py` so that the docs audit, a domain, reads the mapping
  the index reads. Its keys are `CODE_EXTENSIONS`, asserted by a test.
- `scan_code_files(project_root)` — every file the index reads as code, project-relative and
  sorted: each scan directory on disk walked at any depth, a file read when its extension is in
  `CODE_EXTENSIONS`. The reindex fills `file_index` from it, and `sync-check`'s untracked-file
  check reads it under each node's source, so a file added since the last reindex is judged as
  the reindex will judge it.
- `find_python_projects(project_root)` (BDL-083 S2a, BDL-UX #332) — every Python project the
  project holds: a `pyproject.toml` at the root, between the root and a scan path, or under a
  scan path, with `node_modules`, `site-packages`, `venv`, `__pycache__` and hidden directories
  not entered and a scan path outside the root not followed. The root's project comes first.
- `census_packaging(project_root)` — the packaging the room census reads: the root's when the
  root holds a `pyproject.toml`, else the first project found, with the others named in a note.

## Collaborators

- `application/reindex/` uses it for the full/incremental scan and re-exports
  it for backward-compatible import paths; `change_detection._scan_project_files` reads the
  code files through `scan_code_files`, and since BDL-UX #376 so does
  `indexing._index_code_files`, which fills `code_symbols` and walked the scan paths itself.
- `onboarding/scanner/constants.py` reads `CODE_EXTENSIONS` (BDL-UX #376) and leaves out the
  `.swift` that `init` reads through `Package.swift` only. It crosses to infrastructure under a
  stated `onboarding-no-direct-infra` exemption.
- `application/watcher.py` watches `CODE_EXTENSIONS` beside the graph's YAML and the documents
  (`WATCH_EXTENSIONS`, BDL-UX #376), and the TUI's file watcher reads that set through the
  application's `filter_relevant`. Since BDL-UX #377 both watchers watch the scan paths
  `resolve_scan_paths` returns, beside the graph and the docs directory.
- `application/reindex/unread_code.py` and `doc_sync/audit.py` (the `language_count` fact) read
  `LANGUAGE_OF` (BDL-UX #377).
- `doc_sync/source_reach.py` reads `scan_code_files` and `CODE_EXTENSIONS` for the
  untracked-file check and the population `sync-check` states beside its verdict.
- `graph/import_resolver.py` uses it to enumerate source files for import
  indexing.
- `application/rooms.py` reads the packaging `census_packaging` chooses, so a monorepo whose
  Python project is `backend/pyproject.toml` declares its interpreters and distribution.

> Component doc (BDL-059 S3; BDL-083 S4, `beadloom-m9b6`, `beadloom-gzla`, `beadloom-ywff`). Public surface
> verified against `scan_paths.py`.
