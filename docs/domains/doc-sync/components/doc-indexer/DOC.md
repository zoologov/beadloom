# Doc Indexer (component)

Internal building block of the doc-sync domain.

**Source:** `src/beadloom/doc_sync/doc_indexer.py`

---

## Overview

Scans the project's Markdown documentation, chunks it, and populates the SQLite
`docs` / chunk tables. A `docs` row's hash is the digest of the document file's bytes as
stored, from `infrastructure/content_digest`, not of the text it chunks, so a pair's document
baseline is the content `sync-check` compares it with (BDL-UX #370). This index backs FTS5
search and is the doc half of every sync-check pair — the source-of-record for what
documentation exists and whether it has changed.

## Public surface

- `index_docs(...)` — scan the docs tree, chunk each file, and populate the
  `docs` / `chunks` tables in the `as_is` space; returns a `DocIndexResult`.
- `DOCUMENT_PATTERN` (`*.md`) — the files of the docs tree `index_docs` reads as
  documents. `sync-check` reads it too, to name a declared entry that matches no
  such file as `not a document type the index reads` (BDL-UX #455).
- `index_space_documents(paths, conn, *, project_root, space)` — index
  documents of another space, keyed by their PROJECT-relative path. The TO-BE
  space is indexed **in place** (BDL-061 CONTEXT Q4), so its rows cannot use
  the docs-dir-relative key `index_docs` uses: the two trees have no common
  root, and giving them one would mean moving the tree. `ref_id` is `NULL` by
  construction — a planning document describes intent, not one node's code.
- `chunk_markdown(text)` — split Markdown into section chunks by H2 heading
  (capped at `MAX_CHUNK_SIZE` = 2000 chars per chunk).
- `classify_section(heading)` — map a heading to a section label
  (`spec` / `invariants` / `constraints` / `api` / `tests` / `other`) via
  `_SECTION_RULES`.
- `DocIndexResult` — the dataclass summarizing an index run.

## Collaborators

Writes the `docs` / `chunks` tables consumed by the `search` (FTS5) feature and
the `context-builder` (chunk collection). It is the doc half of every
`sync-check` pair — the section labels it assigns drive chunk-priority ordering
in the context bundle.

> Component doc (BDL-051). Public surface verified against `doc_indexer.py`.
