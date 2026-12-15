# Content Digest (component)

Internal building block of the infrastructure domain.

**Source:** `src/beadloom/infrastructure/content_digest.py`

---

## Overview

A doc-code pair is fresh when the hash of each file on disk equals the hash its baseline
recorded. The baseline is written by the reindex and the comparison is made by `sync-check`,
so the two must hash a file the same way. Until BDL-083 S4 they did not: the index stored the
sha256 of the bytes in `file_index` and the sha256 of the text `read_text()` returns after
newline translation in `code_symbols` and `docs`, and `sync-check` hashed that text. An
unchanged CRLF file reached through its node's `source:` never equalled its own baseline, so
a freshly indexed tree read it `stale (hash_changed)` on every run and exited 2, and a checkout
with `core.autocrlf` read every such code file stale forever (BDL-UX #370).

This component is the one definition both readers reach. A file's digest is the sha256 of its
bytes as stored, by the owner's ruling of 2026-10-21. Nothing is decoded, so no codec, error
handler or newline rule can make two readers disagree, and bytes that are not UTF-8 have a
digest like any others.

A line-ending conversion is therefore a change of content, as it is for git: a file converted
from LF to CRLF, or back, reads `stale (hash_changed)` until it is re-attested. A checkout that
switches `core.autocrlf` rewrites its files' bytes and re-attests its pairs once.

The other reading was rejected: a newline-normalised text on both sides would make a conversion
invisible, but it is a second notion of content beside git's, and every reader would have to
apply the same normalisation to stay in agreement, which is the drift this component removes.

## Public surface

- `content_digest(data)` — the sha256 of *data*, in hexadecimal.
- `file_digest(path)` — `content_digest` of the file's bytes; `OSError` when it cannot be read.

## Collaborators

- `application/reindex/change_detection.py` — `_compute_file_hash`, the `file_index` hash of
  every graph, document and code file.
- `context_oracle/code_indexer.py` — `extract_symbols`, the `file_hash` every symbol of a file
  carries in `code_symbols`, an annotated pair's code baseline.
- `doc_sync/doc_indexer.py` and `application/reindex/indexing.py` — the `docs.hash` of each
  document, a pair's document baseline, on the full and the incremental path.
- `doc_sync/engine.py` — `_file_hash`, which `check_sync`, `mark_synced` and `attest_ref`
  hash the working tree with, and `check_sync_since`, which hashes both the working tree and
  the bytes a checkout of the ref writes (`git cat-file --filters`).

> Component doc (BDL-083 S4, `beadloom-tvap`). Public surface verified against
> `content_digest.py`.
