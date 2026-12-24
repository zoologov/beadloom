# BDL-085 — Migration of CLAUDE.md

> **Status:** Approved design, 2026-12-16. Unresolved conversions still block activation.
> **Baseline:** Beadloom at `2f71bfa4`. No cutover has taken place.

**Owner decision, 2026-12-16.** Convert the entire project once. The new
release runs only the common workflow. Restore the original installation from a
verified backup if necessary. There is no permanent compatibility layer.

Keep [the current instructions](../../../../../.claude/CLAUDE.md) intact during
design. Migrate their sources once. Render the relevant instructions from
the same policy that governs the [four commands](agent-flow.md#four-entry-points),
the five roles, the writer and the Gate. A root AGENTS.md can point to that policy.
Its presence, length and readership establish no guarantee.

## What exists today

The 527-line file is assembled by the
[composer](../../../../../src/beadloom/onboarding/composer.py). Its raw SHA-256
is `18a9bbdc35b6c319ca18f08d7b67b1d95244757b4a8cf401e0068ddd6eded803`.
The [manifest](../../../../../.beadloom/flow-manifest.json) uses a different
[fingerprint](../../../../../src/beadloom/onboarding/composed_core.py) for
this file. It blanks the contents of generated regions before hashing.

| Rendered lines | Input in composition order | Future owner |
|---|---|---|
| 1–416 | [Shipped core](../../../../../src/beadloom/onboarding/templates/agentic_flow/CLAUDE.md.txt) with the project name, project facts and document language resolved | Versioned common workflow, role views and generated reference |
| 417–454 | [Python fragment](../../../../../src/beadloom/onboarding/templates/claude/stack/python/CLAUDE.md.txt) with expanded stack commands | Stack profile and project verification configuration |
| 455–527 | [Shared repository fragment](../../../../../.beadloom/flow/claude/CLAUDE.md), including its leading separator | This project's policy and `.beadloom/flow/project.md` only |

The [layer selection](../../../../../.beadloom/flow.yml) also enables DDD, clean
code and TDD. Those selections can affect other artifacts. These three inputs
are the actual contributors to this file. Recomposition agrees outside
`project-info` (119–126), `doc-language` (258–260) and `stack-commands` (432–440).
All ten files match their recorded fingerprints. This checks provenance only.

## Destination rules

- **Control** means a named, versioned rule with an enforcement point, required
  evidence and a refusal case. Required human judgement needs a recorded decision
  by an authorised person. A prompt or acknowledgement cannot substitute for it.
- **View** means instructions, examples and rationale, available on demand with
  their source. Deliver applicable details to the role at the relevant step.
  Preserve the full authorised text even when the first response is short.
- **Generated** means resolve the fact from its owner at inspection time. Record
  the source version and flag missing values. Never guess a default success.
- **Retire** applies to client-specific wiring. Preserve its history in the
  backup and remove the verified managed binding in the same cutover. Its
  underlying duties must have working neutral replacements.
- **Review** means a conflict or risky instruction. Resolve it explicitly before
  switching. Do not silently drop it, package it for adopters or grant a permission.

## Line map

The ranges are inclusive and include headings, separators and blank lines.
The IDs identify migration groups. A group can contain several obligations.
Each obligation still needs its own mapping and behavioural proof before cutover.

| Lines | ID | Destination | What must survive or change |
|---|---|---|---|
| 1–5 | M01 | Control, view | Preserve layer ownership, upgrade safety and detection of manual edits. Show each effective rule's origin. |
| 6–15 | M02 | Generated, retire | Resolve workflow and tracker capabilities by version. Retire the old client layout. |
| 16–42 | M03 | Control, retire | Route Explore before typing, approvals before allocation, then dependency waves and checkpoints. Allow sequential execution. Keep model names, Agent calls and slash invocation out of the common contract. |
| 43–55 | M04 | Control, view | Check tracker identity and privileges, actual hooks when requested and suite coverage separately. Never silently assign maintainer rights. |
| 56–62 | M05 | Control | Check Git root and project binding together. Refuse an inconsistent path frame even when it would report zero stale pairs. |
| 63–85 | M06 | Control, view | Supply prime, readiness, claim, refs, impact, decisions and active work. Confirm scope with the owner. Never infer comprehension from issuing context. |
| 86–94 | M07 | Control | Preserve significant updates and the five-step or thirty-minute checkpoint. One writer confirms the comment, note and ACTIVE row. |
| 95–116 | M08 | Control, retire | Require suite, lint, types, reindex, freshness, architecture checks, final comment, verified close and renewed readiness. Use authority-issued identities. Retire vendor session variables. |
| 117–129 | M09 | Generated | Resolve project identity, version, architecture, dependencies, tests and tooling from the actual project and selected profile. |
| 130–146 | M10 | Generated, retire | Present four commands and five responsibilities from one registry. Preserve the situation-to-command guide without requiring native registration. |
| 147–179 | M11 | Control, view, review | Preserve details, history, append-only checkpoints and edge direction. Read back both IDs and titles. Reconcile truncated listing examples before reuse. |
| 180–199 | M12 | Control | Carry swarm dependencies, waits, verified slot holder, release before export, landing checks and live readiness. A close suggestion alone cannot start a task. |
| 200–228 | M13 | Generated, review | Derive context, search, validation, diff, snapshots, links and federation reference from the CLI and schema owner. Review the obsolete export version below. |
| 229–255 | M14 | Control, view, retire | Preserve documentation discovery, reindex, freshness, repair and strict lint. Retire editor setup instructions and client hook registration. |
| 256–261 | M15 | Generated | Resolve the planning language. This project's work documents are English. Keep README pairing independent. |
| 262–281 | M16 | Control, view | Load CONTEXT and PLAN or BRIEF, ACTIVE and authorised history by key. Rebind every item to one neutral root during cutover. Withhold author conclusions from Review until its verdict. |
| 282–305 | M17 | Control, retire | Preserve five duties, read-only Review and filtered coordinator inputs. The coordinator drives the process. Restrict its role view to approved summaries. Retire client spawn syntax. |
| 306–322 | M18 | Control | Recheck dependencies and priorities at claim. Reject lower-priority work while P0 or P1 work exists under the inherited scheduling policy. |
| 323–337 | M19 | Control, view | Preserve branch naming guidance, commits by wave, one PR per deliverable, protected target, final-head checks and separate merge authority. |
| 338–368 | M20 | Control, view | Preserve the commit convention and attribution. Verify the parsed Bead trailer in the final paragraph alongside other trailers. Reject an unbound commit. |
| 369–382 | M21 | Control, view | Compare actual protection and proposed changes, including administrator rules and review count. Require approval before changing protection. Never reset live settings on setup. |
| 383–391 | M22 | Control | Verify planning approval, notify the owner of dependency changes, renew affected approvals and prevent premature allocation. |
| 392–402 | M23 | Control | Require context, one active assignment per executor, timely checkpoints, completion comment, verified closure and passing required checks. |
| 403–414 | M24 | Control, view | Resolve paths via the graph. Reindex after graph changes and require fresh documentation and architecture evidence. Keep stack details in profiles. |
| 415–419 | M25 | Generated, retire | Render the shortcut reminder from the same registry as M10. Retire the previous slash-command pointer. |
| 420–441 | M26 | Generated, control | Resolve pytest, Ruff, strict mypy and every configured Python room. Record each result separately from the Beadloom Gate. Refuse missing required providers. |
| 442–451 | M27 | Control, view | Retain typing and suppression reasons, logging, exception and import conventions, safe defaults, pathlib, SQL parameters and safe YAML. Map each requirement to a checker or explicit review duty. |
| 452–457 | M28 | Review | Preserve the non-interactive intent. Quarantine blanket force flags for copy, move and removal pending explicit replacement with scoped, authorised operations. |
| 458–465 | M29 | Control, view | Enforce repository-only distribution. Preserve the history of the old leak and test a fresh unrelated project for contamination. |
| 466–480 | M30 | Control, generated | Retain branch protection, app bindings and read-only workflow permissions. The historical baseline is eight hosted checks. Resolve the live required set. Keep the remote writer disabled and the local Tech Writer duty active. |
| 481–494 | M31 | Control, review | Replace shared writable trees with isolated workspaces. Keep disjoint waves, explicit staging, verified slot ownership and release. Report clean-room file count separately from combined-tree results. |
| 495–501 | M32 | Control | The coordinator's writer alone lands the tracker export after every holder releases. Verify the exported state before pushing even if no Git hook ran. |
| 502–527 | M33 | Control, view | Review README.ru.md first, then align README.md. Reuse readme-pair and report pairs and blocks. Retain the historical rationale. Shape checks cannot certify meaning. |

### Conflicts to resolve explicitly

- **M06, M11 and M12.** Short ready examples omit the complete-list option.
  Require `bd ready --limit 0` for scheduling and verify full history separately.
  Audit live dependencies again at claim. The writer owns tracker mutations.
- **M13.** Line 226 advertises export v1. The
  [export implementation](../../../../../src/beadloom/graph/federation/export.py)
  sets `EXPORT_SCHEMA_VERSION = 2`. Generate this value from the installed
  implementation. Keep the earlier claim in history.
- **M28.** Non-interactive operation must never authorise deletion or overwriting.
  On ambiguous ownership, stop and preserve both versions.
- **M31.** The owner requires isolation. Replace the shared-tree assumption in
  every dependent role and command before migration. Retain the landing order,
  independent checks and evidence of what was actually tested.

### Worked example for M33

For a documentation task that changes the README pair, the proposed
`beadloom flow --task <id>` view for Tech Writer should give the following
information without requiring the agent to know where CLAUDE.md lived.

```text
Duty        Verify the Russian source before aligning the English README.
Source      .beadloom/config.yml → document_pairs and project guidance
Scope       README.ru.md → README.md
Current     Source changed, follower comparison pending
Required    Source review and a fresh readme-pair result for this candidate
Next        Resolve the source review before editing the follower
```

The document pair is declared once. The existing
[comparison](../../../../../src/beadloom/doc_sync/document_pairs.py) owns the
structural verdict. The writer checks for the source decision and the Gate
checks the current comparison evidence. A missing paragraph blocks the change.
Equal shapes with different meanings still need human judgement. A changed
source invalidates the earlier comparison. Other projects inherit the checking
mechanism without inheriting these filenames or this language order.

## Adjacent sources

The following surfaces need their own clause-level comparison. A complete line
map of CLAUDE.md alone does not establish parity.

| Source | Migration obligation |
|---|---|
| `.claude/commands/{task-init,coordinator,checkpoint,templates}.md` | Preserve approval sequence, retries, templates, required fields and failure paths. Exercise each portable command from a shell without client configuration. |
| `.claude/agents/{explore,dev,test,review,tech-writer}.md` | Resolve inputs, allowed tools, prohibited actions, hand-off evidence and stop conditions for each duty. Verify role views and separation of review. |
| [Test overlay](../../../../../.beadloom/flow/roles/test.md) | Keep checkout-contact guards, self-check fixtures, shared test helpers, shrinking exemptions and mutation-pool maintenance specific to Beadloom. |
| `.claude/settings.json` and `.claude/hooks/beadloom-guard.sh` | Remove only the verified managed entries and script at cutover. The old hook permits some unresolved results. Mandatory guards must stop advancement on any unresolved result. |
| Coordinator feedback instructions and the configured issue log | Replace the product-specific feedback policy with mandatory [ROADMAP and Issues](agent-flow.md#roadmap-and-issues) maintenance for all projects. Preserve the actual configured records. |
| Effective Git hooks and project CI | Inventory pre-commit, pre-push and post-merge ownership separately. Preserve foreign hooks. Prove independent protected checks with hooks absent. |
| Root AGENTS.md, [existing project instructions](../../../../../.beadloom/AGENTS.md) and other client overlays | Preserve human sections, Beads text, shared rules inherited by Cursor under D13 and any client-only additions. Never import credentials or private client settings. |

## One project-wide conversion

The converter belongs to the release migration kit. It may read the former
formats offline. Keep vendor discovery, generation, repair, dispatch and file
lookup out of the installed workflow. Every migrated project must run with
the converter absent. Fresh projects use the same schema from the outset.

| Before conversion in this repository | After the single switch |
|---|---|
| `.claude/development/` | `development/`, including ROADMAP, feature documents and archives. Use `development/docs/features` for item bindings. Convert the old log as described below. |
| Shared project fragment and client-specific overlays | Resolve common rules once into project policy and `.beadloom/flow/project.md`. Classify every additional instruction individually. |
| Client selection, generated agents, commands and client hook entries | Remove selection and retire demonstrably owned artifacts. Preserve unrelated files, settings and human sections. Never delete a client directory recursively. |
| Existing tracker IDs, claims, edges, decisions, ACTIVE and open changes | Preserve original IDs and history. Reconcile actual owners and all references, revoke old write access and require fresh context. |
| Multiple ways to mutate workflow state | One writer using the [four command protocols](agent-flow.md#four-entry-points). The optional generic transport uses the same service. |

The proposed path is specific to this repository. Honour an existing neutral
root in another project. Inventory every old path and its intended destination.
Fail on collisions, unowned changes, unresolved links or competing live roots.
Update live readers, configuration, graph paths, test fixtures, CI, templates,
task bindings, entry instructions and navigation together. Preserve historical
quotations and approval evidence with their original digests. Record each
approved path rewrite and revalidate affected decisions. Never use a symlink,
dual writes or a fallback lookup to simulate a completed move.

### Converting the project records

The current coordinator template recommends `.claude/development/UX-Issues.md`
and targets feedback about its own tools. The repository actually binds
`BDL-UX-Issues.md` and `BDL-UX-Issues/` through `issue_log` in
`.beadloom/config.yml`. The current directory holds number reservations.
The open descriptions and archived dispositions live elsewhere. Detect
conflicting sources, including manual files at the suggested path, before
writing. Never create an empty second log to make the check pass.

1. Preserve the roadmap's human decisions and priority order in
   `development/ROADMAP.md`. Bind active work to stable outcome IDs. Confirm
   ambiguous mappings with the owner. Preserve earlier roadmap revisions.
2. Join each verified numbered entry with its allocation, open description,
   archived history and tracker references. Write one project-local
   `development/Issues/<number>.md` record. Keep the existing padded filename
   where available. Never invent an allocation for a historical issue or
   attribute a number mentioned in prose to a new issue.
3. Preserve duplicate, excluded and retired numbers and their reasons. Retain
   the original archive as historical evidence under a neutral archive name.
   Generate `development/Issues.md` from the records. Rebind the configured
   paths, links, readers, templates, number allocation and Gate together.
   Old product-specific names remain only in conversion inputs and history.
4. Compare IDs, date and holder when present, body, disposition, evidence and
   inbound references. Report historical gaps explicitly. Any lost body,
   unexplained ID conflict or ambiguous assignment blocks activation.
   Test setup and repair in an unrelated repository without importing local
   language, naming conventions, issue numbers or priorities.

On 2026-12-16 the existing `issue-number check` reported 340 numbered entries
and 282 reservations with a floor of 262. The 58 older entries have no
reservation. This is a measurement of the number check, not an open issue count.
Repeat on the frozen inputs including the archive.

### Planning tree rehearsal

On 2026-12-16 at `2f71bfa4`, an in-memory path rehearsal covered 652 tracked
files plus 10 untracked BDL-085 drafts under `.claude/development/`. It removed
the leading `.claude/` component, checked for duplicate names after Unicode
normalisation and case folding and compared SHA-256 after archive read-back.
All 662 files matched. No destination existed and no path collided. This
earlier rehearsal covered the root move only. The record conversion above
requires a separate semantic comparison within the same cutover.

A limited scan of relative Markdown links starting with `../` found 17 references
in four documents that need review after the move. Some point to inputs due
for retirement. Resolve those to the corresponding historical revision or
approved replacement. Check inbound links, code, configuration and tracker
references separately. Repeat on the frozen tree. This exercise did not create
a recovery backup, move any live file or test restoration of the tracker.

## Cutover and rollback

Use a single maintenance window. Treat preparation and recovery as operator
work outside routine task commands. Only one installation may own writes at
a time. The switch is atomic from users' perspective. The underlying filesystem,
tracker and remote configuration can fail independently.

1. **Preview on a copy.** Map every source, owner, raw and managed hash, hook,
   root and required change. Expand M01–M33 and the adjacent sources into
   obligations with destinations and tests or review decisions. Compare against
   the original release on fixtures and record intentional differences. Verify
   the new release on an unrelated project. Discovery changes no live files.
2. **Freeze and back up.** Stop writers across all clones and reconcile any
   partial operations or pending transfers. Capture the consistent recovery set
   below outside the migration target. Recheck the preview against the frozen
   inputs. A changed input, missing artifact or failed restore blocks the switch.
3. **Prove recovery.** Restore that set on an isolated copy using the original
   release, without remote writes. Compare Git references, local edits, document
   counts and hashes, tracker IDs, statuses, claims, dependencies, comments,
   bindings and evidence. Verify that an unfinished task can be inspected with
   its original next step. Keep a recovery report alongside the backup.
4. **Stage and activate once.** With old credentials fenced, apply the accepted
   manifest to a staged tree and verify all bindings. Record progress outside
   the tree by project, source digest and destination version. Publish a single
   active version through the trusted authority. Rotate its epoch. Keep normal
   writes blocked until the final checks pass. An interrupted conversion can
   resume only from verified effects. Repeating a completed one changes nothing.
5. **Verify before reopening.** Confirm one installed command inventory, one
   root, no retired registration or alternate writer, and all three controls.
   Reindex and compare references, role views, approval history, outstanding
   work and Gate decisions. Run the [process scenarios](agent-flow.feature)
   with client directories absent. Allow new work only after verification.
6. **Restore on failure.** Fence every writer and archive any newer work
   separately. Restore the complete verified set and original release together
   on an isolated target. Reconcile newer changes and any external effects
   explicitly. Check ownership and access again before reopening a single
   installation. Never reset shared history, silently reverse a published
   change, overwrite newer work or revive stale write credentials.

### Recovery set

- **Repository.** Include Git objects, references, index, stashes, local
  configuration, managed hooks, working trees, staged and unstaged edits,
  untracked work and necessary ignored files. Include any external Git common
  directory and linked worktrees in scope. Protect sensitive local files in
  the recovery store and keep them out of source control and reports.
- **Live state.** Capture a consistent tracker snapshot and export. In this
  checkout Git tracks `.beads/issues.jsonl`, while
  [Beads ignores](../../../../../.beads/.gitignore) `.beads/embeddeddolt/` and
  `.beads/backup/`. Verify the live store against the export. Include any
  existing journal, patches, approvals and evidence outside the checkout.
  Record explicitly when a proposed store does not yet exist.
- **Environment.** Record original tool versions, reproducible installation
  inputs, the trusted project binding and external protection settings. Protect
  any required recovery secrets separately. A repository restore cannot undo a
  change to a remote service. Reconcile that service before enabling writes.
