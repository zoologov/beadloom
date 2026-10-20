# File Owner (component)

Internal building block of the infrastructure domain.

**Source:** `src/beadloom/infrastructure/file_owner.py`

---

## Overview

Answers one question: which node owns a file when the file's annotation and the graph's
`source:` declarations name different nodes. Before BDL-083 S4 (`beadloom-kela`,
BDL-UX #342) the two answers were given by two readers. The annotation decided a module's
document pair, and the enclosing `source:` directory decided its edges. On the monorepo
fixture, `# beadloom:component=fh-auth` on `backend/src/file_history/entries.py`, a module
inside `file-history`'s source, paired with both nodes' documents. The import edge to it
landed on `file-history`, and `doctor` named neither. The pairing, the import edges and
`doctor` now read this one rule.

- **The file's annotation** is every node any of its symbols is annotated to
  (`file_annotation`), the set the document pairing has always read. It is the union, not
  the names every symbol shares: a symbol-level annotation overrides the module-level one
  under the same key, so the shared names of `services/commands/docsync.py` were `doc-sync`
  alone, and the CLI module read as claimed by the domain it calls.
- **Agreement.** The annotation agrees with the directory when it names a node whose source
  holds the file: the file's owner, or a container of it. `domain=graph` beside
  `feature=import-resolver` on a helper module of the import resolver is that case, and so
  is a command module annotated to the CLI and, per command, to the domains it calls.
  Nothing is claimed, and the source decides.
- **A claim.** Otherwise each node the annotation names whose source does not hold the file
  claims it. One claimant owns the file, for its pairs and its edges alike. Two or more
  decide nothing, so the most specific source keeps the file.
- A name that is no node claims nothing, so a typo cannot take a file from its directory.

Measured on this repository's index on 2026-10-20: 4 files are claimed, all four helper
modules of `docs-audit` inside `doc-sync`'s source (`audit_coverage.py`,
`audit_self_surface.py`, `scanner.py`, `version_subjects.py`). Their pairs already went to
`docs-audit` alone, because `doc-sync` carries annotations elsewhere. Their edges moved from
`doc-sync` to `docs-audit`. Forty-three more files are annotated both to a node whose source
does not hold them and to one whose source does. They agree with the directory, and none of
them moved.

## Public surface

- `FileClaim(path, source_owner, claimants)` — a file whose annotation names nodes the
  source that holds it does not. `source_owner` is `None` when no source holds the file, and
  `claimants` are sorted.
- `FileClaim.decided` — whether one claimant decides the owner.
- `FileClaim.owner` — the one claimant when it decides, else the source owner.
- `file_annotation(symbols)` — the node names any symbol's annotations carries.
- `claim_of(path, named, sources)` — the claim an annotation naming `named` makes on `path`,
  or `None`. Pure: `sources` maps every node to its source, `''` for none.
- `read_file_claims(conn)` — every claimed file of the index, by path, in one pass.
- `decided_owners(conn)` — the files one claimant owns, by path.
- `get_file_owner(conn, file_path)` — the node that owns one file: its annotation's one
  claimant, else `repository.get_owning_ref_id`.

## Invariants

- **One rule, two readers.** `read_file_claims` and `get_file_owner` both call `claim_of`,
  so the bulk reader and the per-file lookup cannot answer differently.
- **Files only.** A Go package, a Swift module and a JVM package resolve to a directory, and
  a directory's owner is still the most specific source (`repository.get_owning_ref_id`).
- **Only pairs, edges and `doctor` read it.** The rule engine's file attribution, the impact
  boundary, the review brief and the mutation scope still attribute a file by its source.

## Collaborators

- `doc_sync/engine.py` — `build_sync_state` drops a claimed file from the directory's
  pairs, and `check_source_coverage` does not count it as the directory's untracked file.
- `graph/import_resolver.py` — the importing file and the imported file of an edge are
  owned by `get_file_owner`.
- `application/doctor.py` — the `file_owner` check: one `warning` row per file two nodes
  claim, naming both nodes and the owner.

> Component doc (BDL-083 S4, `beadloom-kela`). Public surface verified against
> `file_owner.py`.
