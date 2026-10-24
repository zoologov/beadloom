# Doc Shape Requirements (component)

The shape a project's documents are held to.

**Source:** `src/beadloom/application/doc_shape.py`

---

## Overview

The shape a generated document must keep is derived from the composed doc templates, which live
in the **onboarding** domain. The check that reads a document back lives in **doc-sync**. The two
are peers and neither may import the other, so the join happens here, in the layer whose job is
that kind of orchestration.

The same module resolves the other input the document checks need from outside their domain: the
placeholder vocabulary, derived from the shipped `/templates` command.

## Public surface

- `section_requirements(project_root)` — required sections per **graph node kind**, or `None`
  when the flow config is malformed. `None` is returned rather than raised because a bad
  `flow.yml` is `config-check`'s finding by name, and raising here would turn one configuration
  error into a failing freshness gate that names the wrong file.
- `document_section_requirements(project_root)` — required sections per **planning document
  kind** (`BRIEF`, `RFC`, …), derived from the composed `/templates` command. Returns `{}` rather
  than raising for a malformed `flow.yml`, for the same reason its sibling returns `None`.
- `planning_document_globs(project_root)` / `planning_documents(project_root)` — where the
  writing-standard checks read from. Defaults to
  `.claude/development/docs/features/*/*.md`, the convention `/task-init` scaffolds into;
  overridable by `doc_quality.paths` in `.beadloom/config.yml`, because the flow ships to
  projects with their own layout and a hardcoded path would make the check true only here.
- `shipped_placeholders(project_root)` — the placeholder tokens the composed templates leave for
  an author, read from **fenced blocks only** and excluding anything wholly inside an inline code
  span.
- `shipped_decision_sections(project_root)` — the section titles the composed templates put a
  reason-carrying decision table under, read from the same fenced blocks and by the same reader
  `decision-reason` uses on a real document (`sections_with_a_decision_table`). On this
  repository: `architectural decisions`, `axes`, `non-behavioural declaration`. A table is
  placed against this list by its own heading, or by the nearest heading it is nested under
  whose whole title is one of these names, so a table under a subsection of `## Axes` is the
  Axes section's table (BDL-UX #367). A table nothing places and that names no `Decision`
  column is answered `not classified` rather than judged (BDL-UX #213). A malformed `flow.yml` yields
  `()`, the answer its two siblings give for the same reason.

## Where it is called

`section_requirements` is passed into `check_sync` by eight surfaces: the CI gate,
`beadloom sync-check`, every mode of `beadloom sync-update` (`--check` since BDL-UX #394, the
attesting and interactive modes since #395, so the rows of each are `sync-check`'s), the MCP
`sync_check` tool, the MCP `mark_synced` tool (since BDL-UX #403), the TUI dashboard, the
portal's published-docs badge (since BDL-UX #390, so the badge and `sync-check` are one code
path) and the doc baseline of `beadloom waves` (since BDL-UX #396). `sync-update`, both MCP
tools and `waves` pass it through one call, `read_pairs` in
[`ref-attestation`](../ref-attestation/DOC.md). The attesting and
interactive modes passed none until #395, because re-baselining cannot fix a missing section;
they now name the document's missing sections instead of leaving its row out.

`RUNS_WITHOUT_SECTION_REQUIREMENTS` names, keyed by the calling function and the run it calls,
every call of the run that passes nothing, each with its reason. It holds one entry: the
`--since` mode of `sync-check`, which calls `check_sync_since`, the ref-relative pair view that
takes no requirements and runs none of the current-tree phases. A self-check
(`tests/self_check/architecture/test_every_sync_check_run_reads_the_section_requirements.py`)
scans the package and holds every call of `check_sync`, `run_sync_check`, `check_sync_since`
and `read_pairs` to three answers: it passes this function's result, it reads through
`read_pairs`, or it is a key of the mapping. Before BDL-UX #396 nothing named a skip, and
`beadloom waves` passed nothing, so a document `sync-check` reads incomplete was fresh to it.

`planning_documents`, `shipped_placeholders` and `shipped_decision_sections` are called by
`beadloom docs quality` and by the `docs-quality` gate step, all three through
`planning_report()`.

## Configuration

```yaml
# .beadloom/config.yml
doc_quality:
  paths:
    - docs/rfcs/*.md
```

```yaml
# .beadloom/flow/docs/domain.md — the project layer, appended to the template
## Runbook
Who to page.
```

A section appended by the project layer becomes a required section of that doc kind. There is one
source of truth: the composed template. The same holds for the planning documents, whose project
layer is `.beadloom/flow/commands/templates.md` — a fragment declaring `## RUNBOOK.md` with its
own headings makes them required of every `RUNBOOK.md` in the corpus.
