# Ref Attestation (component)

How one ref is attested, the same way on every surface that attests.

**Source:** `src/beadloom/application/ref_attestation.py`

---

## Overview

An attestation records that somebody read a document against its code. The owner's rule of
2026-10-24 (BDL-UX #395) says what it may record: only a `stale` pair, whose document was read
against the moved code, and an `unverified` pair, whose baseline is being recorded. Every
other row is named with what clears it and left, and no `sync_state` row is written for it. A
`missing` pair has no code to hash, an `exempt` pair is declared outside freshness, a
`doc_changed` pair is recorded by `beadloom reindex`, and an `incomplete` document needs a
section that a hash cannot add.

Two surfaces attest: `beadloom sync-update` and the MCP `mark_synced` tool. They are peer
services, and the layer rule forbids either to import the other. Until BDL-UX #403 the rule
lived in the command module, and the tool attested every pair of the ref through
`mark_synced_by_ref`. Measured on `28a45c20` over `tests/support/every_verdict_project.py`, the
tool raised `sqlite3.IntegrityError` over the missing pair and recorded the exempt,
doc_changed, incomplete and ok pairs as attested. The doc_changed pair then read ok without
the reindex that records it. So the reader, the claim and the sentences that report them live
here, one layer below both surfaces, and each surface prints or returns what they produce.

## Public surface

- `read_pairs(conn, project_root)` — the one reader: `run_sync_check` with the section
  requirements `sync-check` passes, so a surface that reads through it sees every verdict the
  check sees. The attesting surfaces read through it, and so, since BDL-UX #396, do the MCP
  `sync_check` tool and the doc baseline of `beadloom waves`.
- `attest_ref_rows(conn, project_root, run, ref_id, *, named_pairs=None, all_pairs=False)` —
  claims the ref's attestable pairs in the scope and attests exactly those through
  `attest_ref`. The scope is the pairs `named_pairs` holds (`--pair`, `--code`), every
  attestable pair under `all_pairs`, or by default every one but a sibling's `unverified`,
  which a run that names no pair leaves to the attestation of the file that moved (BDL-UX
  #163). Returns a `RefAttestation`: the rows read, the scope, the `Attestation`, the
  unclaimed pairs, the named rows and whether the run wrote.
- `ATTESTABLE`, `is_attestable(row)`, `claimed_by_default(row)`, `is_named(row)` and
  `pair_of(row)` — the vocabulary of the claim.
- `why_named(row)` — the sentence a row left is named with, by verdict and reason.
- `closing_line(population, *, attested, named, unclaimed, rows, reach, of_one_ref)` — the
  line an attesting run closes with: what it attested, named and left unclaimed, then every
  row by verdict after the run. `of_one_ref` has no default, so every caller states whether
  `rows` are one ref's or the project's.
- `population_line(results, reach, *, lead, narrowed=False)`, `count_by_verdict(results)`
  and `POPULATION_STATUSES` — the count by verdict, zero included, that `sync-check`'s closing
  line, `sync-update --check` and `closing_line` are built on. `closing_line` passes its
  `of_one_ref` as `narrowed`.
- `REACH_CLAUSE` and `PROJECT_REACH_CLAUSE` — the words the reach is stated under. The
  untracked-file check reads every source of the project in one run, so a line whose rows are
  fewer than the project's (`narrowed=True`: one ref's, or the pairs a commit stages) states it
  as `untracked check read across the project: …`, and a line of the project's rows as
  `untracked check read: …` (BDL-UX #410, #412).
- `CheckPopulation(ref_id=None, staged=False)` and `CHECK_LEAD` — the rows a `sync-check` line
  counts. Its `lead` is `Sync check`, `Sync check of <ref>`, `Sync check of the staged pairs`
  or `Sync check of the staged pairs of <ref>`. Its `narrowed` flag determines how
  `population_line` labels the reach. The `scope` property renders `summary.scope`
  once for JSON, with `ref` set to the selected ID or null and `staged` set to
  the boolean result of applying the commit filter (BDL-UX #412, #439).
  A failed Git lookup leaves `staged` false and preserves the ref. The lead
  and the JSON object use the same fields. Its `of_clause` follows `Sync check`,
  empty for the project's rows, ` of <ref>`, ` of the staged pairs` or
  ` of the staged pairs of <ref>`. The `sync-check --report` heading carries the same clause
  after `## Beadloom Doc Sync Report` (BDL-UX #419). Its `references_of(rows, references)`
  is the reference rows its words speak of: every one for the project's rows, and for narrowed
  rows each reference row whose `declared_by` and `pair_doc_path` — the node the graph
  declares the document for and the document as its pairs spell it, both named by
  `check_reference_drift` — are the `ref_id` and `doc_path` of one of *rows*. A ref's own
  declared document that watches a surface is that ref's, and a commit's that stages its
  pair; a reference document no node declares is the project's alone (BDL-UX #445, #442).

## Where it is called

`services/commands/docsync.py` imports every name above under the private names it has always
used (`_read_pairs`, `_why_named`, `_population_line`, …). Its `--yes`, `--pair`, `--code`,
`--all-pairs` and `--all` modes claim through `attest_ref_rows`, and its interactive mode and
`--check` read through `read_pairs`. The MCP server's `handle_mark_synced` reads through
`read_pairs`, claims through `attest_ref_rows` with the default scope, the claim of
`sync-update <ref> --yes`, and returns `why_named` and `closing_line` in its result, so the tool
and the command name one row with one sentence and close with one line. `sync-update <ref>`
in every mode and the tool pass `of_one_ref=True` to `closing_line`; `sync-update --all`
passes `False`, because its line counts the project's rows. `sync-update <ref> --check` leads
its line with `CheckPopulation(ref_id=<ref>).lead` and passes its `narrowed`, over the ref's
rows or over none when no pair names the ref, and `sync-check` builds one `CheckPopulation`
from `--ref` and a `--staged` narrowing that happened and takes its lead, its `narrowed` and its
`summary.scope` from it. `sync-update <ref>` asks the same `CheckPopulation(ref_id=<ref>)` for
`references_of` over the ref's pair rows in every single-ref mode, prints those rows and holds
its `All docs for <ref> are up to date.` to them, as `sync-check --report --ref` holds its
sentence (BDL-UX #447). A narrowed `sync-check` that matched no pair prints that lead over zero
rows too: the bare `No sync pairs found` is printed only when the population is the project's,
and both commands' empty runs print one line (BDL-UX #420). A test holds both
surfaces to the same function objects:
`tests/integration/application/ref_attestation/test_one_reader_and_one_attestation_for_every_surface.py`.

Two surfaces read through `read_pairs` and attest nothing. The MCP server's
`handle_sync_check` returns the reader's rows through `public_row`, and `beadloom waves`
(`services/commands/waves.py`) counts them with `count_by_verdict` for its doc-baseline
check. Both called `check_sync` before BDL-UX #396: the tool passed the section requirements
only when it was given a project root, and `waves` passed none, so a document `sync-check`
reads incomplete was fresh to its plan.

## Constraints

- The module prints nothing. The CLI echoes and the MCP tool returns JSON, so the words are
  shared and the medium is each surface's own.
- The closing line returned here carries no instrument clause. `sync-update` appends
  `; measured by beadloom …` through `Instrument.measured`, and no MCP tool names its
  instrument.
