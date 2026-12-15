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

**One table per run** (`beadloom-swov`, the S4R verdict's Minor 3). The rule is read from
the index once, into a `FileOwnership`, and every reader asks that table. The per-file
lookup it replaced, `get_file_owner`, re-read every node and the file's annotations on each
call: 4495 calls in one full reindex of this repository, 2.83 s cumulative under cProfile.
After the change the same reindex asks `owner_of` 4495 times for 0.58 s and reads the table
five times for 0.15 s. Three full reindexes of the tree at `60f5408d`, interleaved with the
code before the change, measured 14.32 / 14.29 / 14.26 s before and 13.21 / 13.14 / 13.14 s
after, on a machine with a load average of 5.8 to 6.8 from other processes. The edges, the
sync pairs, the imports and the test index came out byte-identical.

**A part's claim.** The table carries each node's direct `part_of` children, because two
answers read them (BDL-UX #347). A file owned by a part is its container's concern too
(`owned_within`), and a claim by a part of the node whose source holds the file refines that
node rather than contradicting it (`refines`), so `doctor` names no such file. The four
docs-audit helpers above are that case: docs-audit is `part_of` doc-sync.

## Public surface

- `FileClaim(path, source_owner, claimants)` — a file whose annotation names nodes the
  source that holds it does not. `source_owner` is `None` when no source holds the file, and
  `claimants` are sorted.
- `FileClaim.decided` — whether one claimant decides the owner.
- `FileClaim.owner` — the one claimant when it decides, else the source owner.
- `file_annotation(symbols)` — the node names any symbol's annotations carries.
- `claim_of(path, named, sources)` — the claim an annotation naming `named` makes on `path`,
  or `None`. Pure: `sources` maps every node to its source, `''` for none.
- `FileOwnership(sources, claims, parts)` — the table: every node's source (`''` for none),
  the claimed files by path, and each node's direct `part_of` children by the container.
- `FileOwnership.read(conn)` — the table of an index, in one pass over its nodes, its
  symbols' annotations and its `part_of` edges.
- `FileOwnership.owner_of(path)` — the node that owns a file: its annotation's one claimant,
  else the most specific source (`repository.most_specific_owner`), kept per path once asked.
- `FileOwnership.owned_within(ref_id, path)` — whether the owner is `ref_id` or a direct part
  of it: the scope of a directory node's coverage checks (#347).
- `FileOwnership.refines(claim)` — whether one claimant decides and is a direct part of the
  node whose source holds the file.
- `FileOwnership.decided` — the files one claimant owns, by path.
- `read_file_claims(conn)` — every claimed file of the index, by path, from the table.
- `decided_owners(conn)` — the files one claimant owns, by path, from the table.

## Invariants

- **One rule, one reader.** `FileOwnership.read` is the only reader of the index, and it
  applies `claim_of` to every file; the per-file lookup that kept a second reader is gone.
- **One order.** Sources are read ordered by `ref_id`, the tie-break `most_specific_owner`
  applies when two sources cover a file equally, for the claims and for the fallback alike.
- **Read after its inputs.** A run reads the table after the symbols, nodes and `part_of`
  edges it answers from are written, and writes none of them while it asks.
- **Files only.** A Swift module and a declared JVM package resolve to a directory, and a
  directory's owner is still the most specific source (`repository.get_owning_ref_id`). A Go
  package resolves to its first non-test file, which the table answers (BDL-UX #383).
- **Only pairs, edges and `doctor` read it.** The rule engine's file attribution, the impact
  boundary, the review brief and the mutation scope still attribute a file by its source.

## Collaborators

- `doc_sync/engine.py` — `build_sync_state` drops a claimed file from the directory's
  pairs; `check_source_coverage` and `check_doc_coverage` read a file of a directory node's
  source only when `owned_within` it, and the untracked details name each file's `owner_of`.
- `graph/import_resolver.py` — the importing file and the imported file of an edge are
  owned by `owner_of`, from one table per run carried on the run's `_ImportTree` and one
  read for the edge derivation.
- `application/reindex/test_index.py` — the test index resolves a test's imports against
  one table for the run.
- `application/doctor.py` — the `file_owner` check: one `warning` row per file two nodes
  claim, naming both nodes, the owner and the remedy; a part's claim is no row, and the `OK`
  row states how many claims it judged.

> Component doc (BDL-083 S4, `beadloom-kela`; the table and the part's claim,
> `beadloom-swov`). Public surface verified against `file_owner.py`.
