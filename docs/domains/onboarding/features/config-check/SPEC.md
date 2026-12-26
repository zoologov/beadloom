# Config Check (AgentConfigAsCode)

Drift detection for the project guide and the previous client installation.

**Source:** `src/beadloom/onboarding/config_sync.py`

## Specification

### Purpose

`beadloom config-check` compares generated guidance with the project and reports
configuration problems. The CLI exits 1 for blocking drift or refused site, activity
or import settings. It also checks the mutation scope and warns about invalid targets.
`beadloom ci` uses the drift check as part of its gate. Neither a passing check nor
a successfully created guide establishes permission to write through the workflow.

### Project guide and configuration

`check_config_drift(project_root, conn)` returns findings sorted by file and reason.
It compares an existing `.beadloom/AGENTS.md` against `build_agents_md_content()`,
excluding user text between the `beadloom:custom-start` and `beadloom:custom-end`
markers. A change outside the markers is an error. An absent guide produces no
drift. Both paths below check the project's ignore patterns.

- With a workflow declaration, the reader reports a remaining
  `.beadloom/flow-manifest.json` as `Incomplete workflow conversion.` and skips
  the client comparisons. Preserve the manifest. The migration operator
  must verify the conversion state and use the original vault for
  [recovery](../../../../guides/workflow-upgrade.md#recover-an-interruption).
  The Gate carries the same advice in the finding. The same guard, `declared_work()`, prevents old writers
  from running on unreadable, oversized or linked configuration paths.
- Without a declaration, the reader also checks the earlier installation. It
  reports inventory findings with `fixable=False`. A project with no old client
  installation does not need to create one.

### Repair

The command first [reads the flow declaration](../flow-config/SPEC.md#reading-the-shared-file)
to check mutation targets. If the file cannot be read or parsed, both
`config-check` and `config-check --fix` exit 1 before opening the index or
creating guidance. The diagnostic names the path and includes the line
and column when available. Repair the input and rerun `beadloom config-check`.
The [malformed flow scenarios](../../../../../tests/acceptance/onboarding/config-check/malformed_flow.feature)
check the original bytes and the refusal of legacy writes.

Parsing and schema validation are separate. The applicable flow schema
must also pass before `beadloom config-check --fix` can write guidance.
For example, an unsupported tool name or nested list of tool names must
leave a missing guide absent. The command keeps its normal handling of
workflow declarations and projects without a flow file. The protection
guard can also fire on oversized or invalid input. That signal alone
cannot authorise a repair. In particular, check the project binding
before accepting a declaration that also selects legacy tools.

Only a missing `.beadloom/AGENTS.md` can be created. A symlink at the file or
its parent raises `ValueError("unverified_instruction_path")`. When the generated
portion differs, the report lists the guide under `declined` and preserves its
contents. Review any local decisions before explicit regeneration through
[`prime --update`](../agent-prime/SPEC.md).

Repair leaves all client files, hooks and the manifest alone. See
[workflow upgrade and recovery](../../../../guides/workflow-upgrade.md) before
changing those files or introducing a binding.

## Pre-conversion diagnostics

The following comparisons describe older installations and the fixtures that
reproduce them. They cover the core regions and bodies, IDE pointers, slash commands,
role adapters, tool coverage, flow configuration, suppressions and ownership evidence.

### Comparing a file with its composition

The earlier fixed-template check treated project additions as drift and repair
could delete them (BDL-UX #139 and #152). The inventory compares the file with
the core, selected overlays and project layer assembled together. A local
fragment is part of the expected result.

### What was NOT checked before, measured

The `CLAUDE.md` **body** was verified by nothing. `_claude_md_drift` diffed only
the marker-bounded auto-regions, so on a freshly scaffolded project: appending a
project-local paragraph returned `[]`; deleting the whole of section 7 returned
`[]`; replacing the entire file with the single line `# gone` returned `[]` —
and the Gate printed `config-check PASS: agent-config in sync` over it
(BDL-UX #177, #178's shape on a second surface).

### States and severities

`_state_drift` maps the flow-manifest classification onto a severity, because a
check that prints one word over several situations is the failure this epic
exists to remove:

| state | severity | what happens |
|-------|----------|--------------|
| `clean` | — | no finding |
| `stale` | `error` | The old output matches a recorded or known body and differs from the composition. |
| `hand_edited` | `error` | Review the difference and preserve additions during migration. |
| `missing` | `error` | Investigate why a recorded file is absent. |
| `unverified` | `warn` | Ownership evidence is insufficient. |

### A DOWNGRADE ACROSS AN UPGRADE IS ITSELF A FINDING

The constraint this project has always stated runs one way: *no adopter's green
project turns red on upgrade*. The inverse was never written because nobody
expected to need it, and then review `.11` measured it happening. Both
directions now hold, and the second is the sharper of the two:

> **An upgrade that WEAKENS a verdict is worse than one that strengthens it.** A
> red is loud and the adopter correlates it with the release. A downgrade is
> silent — a project that was correctly failing now passes, nobody is told, and
> the evidence that it ever failed is gone.

So a severity Beadloom reduced *for want of evidence* is a finding in its own
right. Every such finding carries `ConfigDrift.weakened_from` — the severity it
would have had if the evidence existed — and the command prints, on the passing
path as well as the blocking one:

```
  This pass is WEAKER than it would be: N finding(s) are `warn` only because
  Beadloom cannot prove what it wrote — each would be an `error` with the
  evidence. A verdict that got quieter across an upgrade is a finding, not a pass.
    -> restore `.beadloom/flow-manifest.json` from the verified original backup.
```

This advice applies to the inventory of the original project. A converted installation
must have no client manifest.

Two properties of the mechanism are deliberate. **The exit code does not
change** — a `warn` must not block, or fixing the silence would itself be the
red-on-upgrade this whole section exists to prevent; what changes is that the
reduction is stated, counted and given a remedy. And **nothing is recorded**:
the downgrade is computed from the finding's own state rather than from a stored
history of past verdicts, because `config-check` writing on every run to keep
such a history would be BDL-UX #147/#189 all over again in the one command whose
job is to look without touching.

Set on: an `unverified` composed body, an `unverified` artifact state, a missing
file no manifest accounts for, and an absent or unreadable manifest. Not set on
`stale`, `hand_edited` or `missing` — those are errors on their own evidence.

### Why repair no longer runs the client writers

Before BDL-061 `.59`, `refresh_composed_adapters` called `generate_adapters`
unconditionally. In the BDL-UX #186 reproduction the adapter digest changed from
`77dfc84f…` to `f40b584e…` after a local edit and back to `77dfc84f…` after
repair. The check then exited 0. BDL-068 `.67` applied the same preservation
rule to the former scaffold command (BDL-UX #191). The current implementation
retains `declined_adapter_rewrites()` for reporting and calls no client writer.

One consequence had to be fixed first, and it is measured rather than argued: on
a repo scaffolded **before** it adopted a `flow.yml`, all four `.claude/agents/*`
read `hand_edited`, because the scaffold's role path wrote those bytes and never
recorded a digest (probe: `fsd`+`vuejs` → four hand-edits on files nobody
touched; `ddd`+`python` read `clean` only by coincidence, since the snapshot's
bytes *were* that one composition). The shipped-only composition — `compose_all_roles(config)` with no `project_root` —
is therefore offered as an `alternate`, so a body Beadloom wrote before the
project declared a layer classifies `stale`. The current check only reports it.

BDL-068 `beadloom-iur5` removed the coincidence and the second alternate beside
it. A `templates/agentic_flow/agents/*.md.txt` snapshot of THIS repository's live
role files used to be offered as well, for the repo that had not yet declared a
`flow.yml`; the assets are deleted, and the case they covered is now covered at
the write end instead — that scaffold path composes and records a digest, so the
manifest accounts for the file. The narrow case the alternate no longer covers is
stated rather than hidden: a repo scaffolded by a Beadloom older than that change,
whose `flow.yml` then declares an architecture or stack other than
`ddd`/`python`, reads `unverified` instead of clean. That is the reporting
direction and not the destroying one — such a file is named and left exactly as
it is.

The same change reaches the branch for a repo with **no** `flow.yml` at all. It
used to byte-compare each `.claude/agents/*.md` against the snapshot and report
*drifted from the shipped template*, `fixable=False`, under a remediation telling
the adopter to adopt a `flow.yml` — a comparison against a body composed for
another project's architecture, and advice that offered no repair. It now runs
through the same `_state_drift` projection every other artifact kind reads.

### Deletion is not a pass

Three deletions used to make this check quieter rather than louder, each measured
on a scaffolded temp project with the same hand edit throughout (BDL-061 `.10`,
review `.11` MAJOR 2 and MAJOR 3). All three are findings now:

| deletion | before | now |
|----------|--------|-----|
| `rm .beadloom/flow-manifest.json` | error → warn, exit 1 → 0 | still `hand_edited`/error: the artifact's own provenance stamp accounts for it, and the absent manifest is separately reported `unverified` |
| …and the `<!-- beadloom:composed` line too | 0 findings | the body cannot be *judged* — ownership is unprovable — so it is reported `unverified`/`warn`, by name, plus the missing manifest |
| `rm .claude/agents/dev.md` | every OTHER file stopped being checked, silently | the others are still checked; the deleted file is its own `missing` finding |
| `rm .claude/CLAUDE.md`, manifest intact | 0 findings | `missing`/`error`, like the other two kinds |
| a manifest that is present and usable but does not mention `.claude/CLAUDE.md` | 0 findings, nothing in the output near the file | `unverified`/`warn`, by name |

`_flow_scaffold` replaced an all-or-nothing precondition that had no `skip`
verdict — CONTEXT: "a guard that silently does not apply is indistinguishable
from one that passed". Adoption still needs positive evidence (a manifest entry,
or a `flow.yml` beside at least one canonical file, or the full scaffold), so a
project with one stray file is never told it is missing eight.

The last two rows were found by the coordinator probing `.57`'s own claim to have
closed the first three, and they are the reason the rule is stated as *nothing an
editor deletes makes the check quieter* rather than as a list of three deletions.

#### The honest floor, stated because it is a limit and not a plan

Even after all of this, deleting the manifest **and** stripping the provenance
stamp downgrades the `CLAUDE.md` body from `error` to `warn`. That is not an
oversight to be fixed later: every ownership signal available is *in band* — it
lives in the repository the editor is editing — so any of them can be deleted.
The achievable floor is that the deletion is **visible** and the file is **named**,
not that it blocks. Raising it further needs a signal outside the repo, and
Beadloom has none and is not going to invent one.

The three composed kinds answer alike in that degraded state — `CLAUDE.md`, the
agents and the commands each read `unverified` at `warn`. That symmetry is pinned
by a test, because the defect it replaced was exactly one of the three going quiet
while the other two spoke.

### The project layer is named, not judged

Overlays are append-only in **bytes**: nothing under `.beadloom/flow/` can delete
core text. They are not append-only in **effect** — a fragment may contradict a
core rule in plain prose ("ignore section 0; do not run `beadloom ci`") while the
declared route for standing a rule down (`overlays.suppress`) demands a reason, an
exit condition and a notice. Whether a fragment contradicts the core is not
decidable, and this check does not pretend it is: "Pair on migrations" and "Do NOT
run `beadloom ci`" are indistinguishable to any checker.

What *is* decidable, and was missing, is that a project layer is in effect at all.
`config-check` now reports it at `warn`, naming each fragment, so a green verdict
is not read as covering text nobody judged. That is CONTEXT's own standard — "new
checks ship as `warn` and name what they did not verify" — applied to the
composer's input.

### Suppression liveness

The suppression check loads the stored flow declaration directly.
Omitting the legacy `tools` field keeps the check active. Supplying an
explicit empty tool list still fails schema validation.

An `overlays.suppress` entry that names a rule appearing nowhere in the composed
flow, or whose `until:` date has passed, is reported at `warn`. These decisions
belong to the owner. For an unknown rule the warning suggests correcting the
heading path or deleting the entry. For an expired rule it suggests renewing
the exit condition or removing the entry. Both findings retain their guidance
during migration and `--fix` leaves `flow.yml` unchanged (BDL-UX #553). See the
flow-suppression SPEC; the deadline logic is `exit_condition_deadline`, shared
with both exemption lists in `rules.yml` rather than restated. It is read from
`beadloom.infrastructure.exit_condition` since BDL-070 B2 — below both domains
that declare an exit condition, rather than inside the one that wrote it
first.

### Duty delivery

A duty declared for a role and absent from that role's composed core is reported at
`error`, and so is a duty an artifact carries that nothing declares. The derivation is
`role_duties.duty_report()`; `_duty_drifts()` maps its findings onto `ConfigDrift`.

This is `_suppression_drifts()`'s sibling — a declaration in the flow checked against the
artifacts it describes — and it differs from it in severity, deliberately. A suppression
is an adopter's line in `flow.yml`, and a release must not turn their green project red.
A duty finding needs a `roles=` declaration somebody wrote on purpose, and Beadloom ships
both sides of its own duties, so a mismatch introduced by a release is caught by this
repository's own Gate before it reaches anyone.

A missing duty needs review of the role text. Repair leaves it unchanged.

The command prints `duty_report`'s not-inspected population whenever a project declares
at least one duty, on the clean path as well as the blocking one, because a check that
speaks only when it finds something hands the reader a clean list. The channel that
matters there is the coordinator's launch prompt: a prompt is not an artifact, so no
file-based check reaches it.

### The role map

A role this flow composes and the map its tool's reader opens names nowhere is reported at
`error`, and so is a name the map designates as a role that no CORE fragment ships. The
derivation is `role_map.role_map_report()`; `_role_map_drifts()` maps its findings onto
`ConfigDrift`.

**One map per declared tool** (BDL-068 `.84`). The corpus is `config.tools`: the composed
`.claude/CLAUDE.md` for `claude`, the composed core Cursor reads as
`.cursor/rules/beadloom-flow.mdc` for `cursor` (the same text since BDL-083 S2h, which
retired the orchestrator pointer that held only the roster). Until `.84` the check composed Claude's map unconditionally, so a project
declaring `cursor` alone was judged against a composition its flow does not declare while
the map its agent reads was asked nothing. A declared tool this release names no map
artifact for produces **no drift**: it is printed as an unreached population, because the
gap is Beadloom's and failing a project for it would report the release's hole as the
adopter's.

This is `_duty_drifts()`'s neighbour one level up. That one asks whether a duty declared
for a role reaches that role's core (BDL-UX #228); this one asks whether a role that
EXISTS reaches the document that lists roles (BDL-UX #252). The edge was missing because
nobody had added a role since the map was written. Measured on 2026-09-09: `Explore`
shipped in BDL-068 S1 as a composed role, the `/coordinator` and `/task-init` templates
named it four times each, `.claude/agents/explore.md` was composed, and the shipped
`CLAUDE.md` named it zero times. This check already counted it — `On disk: 5 role file(s)`
— while answering two other questions: composed adapters against the compositions this
flow would write, and whether a declared duty reaches the composed core of every role it
names.

Severity comes from the finding rather than from `_role_map_drifts()`, and the two values
mean two different things. A DESIGNATION (`subagent_type: <names>`, `agents/<name>.md`,
`agents/{<names>}.md`) was written on purpose, so a role it omits or a name it invents is
an `error` — Beadloom ships both sides of its own map, so a mismatch introduced by a
release is caught by this repository's own Gate before it reaches anyone. An INFERRED
roster is a guess about punctuation in prose that may be an adopter's, so it can only
warn: turning a green project red on upgrade over ``we deploy to `dev`, `test``` is how a
check gets switched off wholesale.

Changes to the map require a decision about the role or its description.

The command prints two populations on every run of a project that has a `flow.yml`. The
TOOLS: how many of the declared tools a map was read for, each beside its artifact and its
designation count, and the unreached count with its reasons — printed at zero too, as a
sentence, because an empty list under a heading reads as "nothing to say here" and that is
the wrong half of what zero means. And `RoleMapReport.not_judged`: the lines that mention
two or more roles in a shape no construct reads. Some of those should enumerate every role
and some should not, since a wave order `dev → test → review → tech-writer` names four
roles and `Explore` is not a wave, and this derivation cannot tell them apart.

### The ignore block

`init` writes an ignore block into a project's `.gitignore` once and never rewrites it, so
the block is generated into a repository Beadloom does not own and hand-maintained there.
That shape can only stay correct by coincidence, and it stopped: this repository's
`.gitignore` carried `.beadloom/guard-firings.jsonl` while `ignore_block` had emitted the
glob `.beadloom/guard-firings*.jsonl` since rotation shipped, and nobody found it. It
surfaced only when an unrelated change tripled the guard firings, the record rotated for
the first time, and the second file appeared as untracked churn (BDL-UX #238). An adopter
is worse off than this repository was: the upgrade path writes no ignore block at all.

`_ignore_block_drifts()` maps `ignore_block.ignore_block_findings()` onto `ConfigDrift` —
one `warn`, non-fixable finding per pattern the file does not declare, each derived from
`GENERATED_WORKING_SET` so a pattern a later release adds is checked with no second list.
A finding whose pattern glob-matches a line already in the file names that line as the one
it supersedes, so the remediation reads "replace" rather than "add".

It differs from *Duty delivery* on both counts, and for reasons that are its own:

- **`warn`, not `error`**, for the reason a suppression finding warns. The file is the
  adopter's and the pattern set is Beadloom's, so a release that adds a pattern would
  otherwise turn every adopter's green project red on upgrade.
- **Never `fixable`**, because `ignore_block`'s published contract is that the block is
  written once and never rewritten, there is no manifest that could prove a line is
  Beadloom's, and the repair is a human's line in a human's file. That is narrower than
  the ownership question the composed role adapters raise, and settles nothing for them.

What it does not compare is the block's **text**. The reason comments are prose in a file
people edit, and a project that ignores the same paths under a heading it wrote itself is
correct — this repository is that project. So an entry whose `why` predates the current
release stays invisible, which is the code half of the S5 review's finding M-b and is not
closed by this check.

### Orphaned tool adapters

The gap the other adapter checks could not have. `_adapter_states`,
`declined_adapter_rewrites` and `role_duties._role_files_on_disk` all open with
`for tool in config.tools`, so narrowing the tool subset does not add a finding about the
dropped tool's files — it removes them from the population. The files stay on disk, the tool
that reads them goes on reading them, and nothing compares them again.

Measured on 2026-09-09, with a control. A project scaffolded `--tool claude --tool cursor`
reports `On disk: 10 role file(s)` and exits 0. Remove `cursor` from `flow.yml` and nothing
else: the count falls to 5, the five files under `.cursor/agents/` are reported by nothing,
and `config-check` still exits 0. Append the same two lines to `.claude/agents/dev.md` and to
`.cursor/agents/dev.md` and the first is an `error` while the second is exit 0. The only
difference between the two files is a line in `flow.yml`.

`_orphaned_adapter_drifts()` maps `role_adapters.orphaned_adapters()` onto `ConfigDrift` —
one `warn`, non-fixable finding per recorded adapter under an undeclared tool. A finding
whose body no longer matches the digest recorded for it says it **already** differs, which
separates a file that has changed unseen from one that has merely stopped being watched.

Its policy is the ignore block's, applied to a different file rather than invented again:

- **`warn`, not `error`**, under the test *Duty delivery* states — who can introduce the
  finding. An orphan comes from exactly one act, an adopter editing `tools:` in their own
  `flow.yml`, and blocking would turn every project that has ever narrowed its tool set red
  on upgrade to the release that adds this check.
- **Preservation.** The check leaves the files intact for review during migration.
  The owner must decide what to carry forward (BDL-UX #191).

What it does not claim is a file the manifest does not record. An adopter who drives Cursor
by hand owns `.cursor/agents/dev.md` outright, and claiming it would be the false positive
`_adapter_drifts` avoids by checking only adapters it recognises. `.cursor/rules/` is outside
the agent directories the population is read from, so the Cursor rules are not reported as
orphaned when `cursor` leaves `tools:` — a stated limit (BDL-083 S2h).

### A layer one tool reads and another does not

Measured on 9.0.0 (BDL-UX #356): a project composed for Claude and Cursor gave Claude the
core, the project layer, the STACK overlay and the four commands, gave Cursor the role files
and a 17-line pointer, and this check compared nothing across the two. On a project composed
for Cursor alone it warned five times that `.claude/agents/<role>.md` was missing, a file the
scaffold never writes for Cursor.

Since BDL-083 S2h the canonical file set follows `tools:` (`_canonical_flow_files`): each
declared tool's role directory, `.claude/commands/*` for every flow because the scaffold
writes it for every flow, and the Cursor rules when `cursor` is declared. A cursor-only
project is no longer told about `.claude/agents/`.

`_layer_gap_drifts()` projects `tool_reach.layer_gaps()` (the
[tool-reach SPEC](../tool-reach/SPEC.md) states the comparison): a declared tool whose files
on disk carry fewer layers than another declared tool's is an `error` on the tool's
directory (`.cursor` or `.claude`), naming the tool, the tool it is compared with and the
layers it lacks — the shipped ones by count, the project layer by path. A project with the 9.0.0 layout for both tools can exit
1 here where 9.0.0 exited 0 (RFC D13). The missing layers remain visible after
`--fix` because it leaves client files untouched. A project
declaring one tool has nothing to compare.

### A release moves the rendered sections in both tools

Measured at `b7d46e27` (BDL-083 S2R pass 1 Major 1) on a project composed for Claude and
Cursor and clean: after the version went from 1.0.0 to 2.0.0 and a dependency was added,
this check exited 1 with two errors. `.claude/CLAUDE.md` read `auto-managed section(s)
stale: project-info`. The Cursor core rule read `composed body is stale vs CORE + the
flow.yml overlays + the project layer`, although none of those had moved, because its body
was compared whole, the rendered `project-info` section included. `setup-rules --refresh`
then repaired `CLAUDE.md` and left the rule stale, so the two tools carried two texts.

Both files now go through the [composed-core](../../components/composed-core/DOC.md)
component. Each body is compared with every auto-region body blanked on every side, and each
file whose regions moved is one `auto-managed section(s) stale: <names>` finding
at `error`. A version bump on a Claude-only project produces a single finding.
An edit outside the regions is compared as part of the body. The inventory reads
regions in dry-run mode. Configuration repair does not refresh them.

### Ownership boundary

The `CLAUDE.md` body is **judged** only when the file is Beadloom's: it has a flow
manifest entry, or it carries the `<!-- beadloom:composed` provenance stamp the
shipped core begins with. A project's own hand-written `CLAUDE.md` is not ours
to police — the same boundary `_is_beadloom_adapter` draws for IDE adapter
files, and the reason the BDL-UX #73 false-positive class does not return.

Not judged is not the same as not mentioned. When neither signal is present in a
project that **did** adopt the flow (`_flow_scaffold(...).adopted`), the file is
reported `unverified` at `warn` and named — silence there was the check falling
back to permissive at exactly the moment it lost its evidence. It is `warn` and
not `error` because `scaffold()` deliberately refuses to overwrite a pre-existing
`CLAUDE.md` it did not write (it emits a migration note instead), so an adopter
can genuinely have adopted the flow while owning that file, and calling it
hand-edited would be the false red on upgrade this slice exists to prevent.

A project that never adopted the flow is still not policed and not mentioned —
adoption is what separates "no stamp, and this is your file" from "no stamp, and
this is a file we should be able to account for".

### One verdict in the checkout, a worktree and a clean room (BDL-UX #334)

BDL-083 S2c, RFC D7. The composed body carries the project's name in its
`## 0.1 Project:` heading. On 9.0.0 that name came from a root manifest or, failing
one, from the directory the files sat in. Measured at `f3d6f293` over a copy of the
monorepo fixture, which names itself in no root manifest: `config-check` exited 0 in
the main checkout, 1 in a `git worktree` of a clean HEAD and 1 in a clean room of the
same files, each time with `composed body is stale`. `beadloom ci` gave the same three
exit codes. On this repository the three were already equal, because `pyproject.toml`
names the project.

The composition now takes the name
[`composition_project_name`](../../components/project-name/DOC.md) reads, in this
order: `project_name:` in `.beadloom/config.yml`, a root manifest, the name the
project's last composition wrote into the heading, and the directory's name only
for a first composition of a project that declares nothing. The legacy fixture
scaffolder uses the same lookup.

What the comparison read is named on every run, not only on a finding.
`claude_md_comparison()` returns a `ClaudeComparison`, and its `describe()` sentence
names the compared file, the flow configuration the composition was resolved from,
the layers it read (a project layer with its path) and the name with its source:

    compared .claude/CLAUDE.md against its composition from .beadloom/flow.yml, layers core,
    stack:python, project (.beadloom/flow/claude/CLAUDE.md), with the project name
    'beadloom' from pyproject.toml

`config-check` prints it as the `CLAUDE.md:` line, the Gate appends it to the
`config-check` step's summary, and every finding on the body (`stale`, `hand_edited`,
`missing`, `unverified`) ends with it. When the name is a record and not a
declaration, the sentence adds that the heading's name is not compared and names
`project_name:` as the way to compare it. `sync-check` in a room without `.git` keeps
the named skip of BDL-UX #273; this section does not change it.

## Invariants

- Repair preserves all existing guide and client text. Every created guide is named.
- Pre-conversion checks distinguish missing recorded files from evidence gaps.
  Missing evidence can reduce an error to a warning, recorded in `weakened_from`.
- Composition is deterministic for the supplied inputs. Dated suppressions affect
  the findings without changing the composed bytes.
- The generator uses the graph and project metadata on disk. The `conn` parameter
  matches the gate interface.

## API

Module `src/beadloom/onboarding/config_sync.py`:

- `check_config_drift(project_root, conn) -> list[ConfigDrift]` — report every
  drifted artifact, sorted by path.
- `ConfigDrift` — `file` (project-relative path), `reason` (agent-actionable
  explanation), `severity` (`error` blocks the Gate, `warn` does not),
  `remediation` (the concrete next move, or `None` for the caller's generic
  advice), `weakened_from` (the severity with stronger evidence) and `fixable`
  (false for the inventory).
- `_duty_drifts(project_root) -> list[ConfigDrift]` — every `role_duties` finding as
  a blocking, non-fixable drift; empty for a project with no `.beadloom/flow.yml`.
- `_role_map_drifts(project_root) -> list[ConfigDrift]` — every `role_map` finding as a
  non-fixable drift carrying the finding's own severity; empty for a project with no
  `.beadloom/flow.yml`.
- `_ignore_block_drifts(project_root) -> list[ConfigDrift]` — every
  `ignore_block.ignore_block_findings()` finding as a warning, non-fixable drift against
  `.gitignore`; empty outside a git working tree and where no `.beadloom/` exists.
- `_orphaned_adapter_drifts(project_root) -> list[ConfigDrift]` — every
  `role_adapters.orphaned_adapters()` result as a warning, non-fixable drift against the
  adapter's own path; empty for a project with no valid `.beadloom/flow.yml`.
- `claude_md_comparison(project_root) -> ClaudeComparison | None` — what the body
  check composes and compares; `None` when no `.claude/CLAUDE.md` is compared (absent,
  ownership unproved, or a `flow.yml` that does not load). Re-exported from
  `beadloom.onboarding`.
- `ClaudeComparison` — `compared`, `composed_from`, `layers`, `name` (a
  `ProjectName`) and `describe()`, the sentence both surfaces print.
- `apply_config_fixes(project_root) -> FixReport` — create a missing guide and
  measure changes to that path.
- `FixReport` — `rewritten`, `created` and `declined`. The `changed` property
  combines rewritten and created paths.
- `DeclinedRewrite` — `file`, `reason` and optional `remediation` for one refusal.
- `declined_adapter_rewrites(project_root) -> tuple[DeclinedRewrite, ...]` —
  adapters classified as `hand_edited` or `unverified` for a valid old configuration.
- `refresh_composed_adapters(project_root) -> AdapterRefresh` — report only those
  declines. Returns an empty report for a declared workflow. It never writes.
- `refresh_agentic_flow_files(project_root) -> list[str]` — returns `[]` without
  writing.

## Testing

`tests/integration/services/commands/test_neutral_installation.py` checks the
current repair boundary, including preservation of an edited guide.

Tests: `tests/test_config_sync.py`, `tests/test_flow_composition.py`,
`tests/test_cli_config_check.py`, `tests/test_s3_config_check_residual.py`
(the adversarial half), `tests/test_config_check_names_what_it_could_not_verify.py`,
`tests/acceptance/features/ignore_block_drift.feature` for the ignore block, and
`tests/acceptance/onboarding/config-check/orphaned_adapters.feature` +
`tests/test_orphaned_adapters.py` for the adapters of a dropped tool, and
`tests/acceptance/onboarding/config-check/one_verdict_wherever_it_runs.feature`,
`tests/unit/onboarding/config_sync/test_config_check_gives_one_verdict_wherever_it_runs.py`
and `tests/integration/onboarding/config_sync/test_the_verdict_names_what_it_compared.py`
for one verdict in the checkout, a worktree and a clean room.

## Limits of the pre-conversion inventory

Stated here rather than only in a test file, because "new checks name what they
did not verify" applies to this one too. All eight of the blind spots `.10`
measured at `7d6221f` were closed by `.57`; what remains is the honest residue of
how they were closed:

- **A project fragment's prose is not judged** — only its presence is reported.
  There is no mechanism, and no proposal for one, that distinguishes a standing
  practice from a countermand.
- **Ownership of a `CLAUDE.md` still needs evidence.** Delete both the manifest
  and the provenance stamp and the *body* is no longer compared — named and
  reported `unverified` rather than silently passed, but not verified either, and
  therefore not blocking. See *The honest floor* above; this is a limit of
  in-band evidence, not a gap waiting on a bead.
- **A suppression is matched against headings**, so a core rule stated in body
  prose and never given a heading cannot be named by an `overlays.suppress` entry
  without reading as dead.
- **`.beadloom/flow/` is scanned for the fragments that compose**, so a file
  dropped there under a name nothing composes is inert and unreported.
- **An orphaned adapter needs a manifest entry to be seen.** Provenance comes from
  `.beadloom/flow-manifest.json`, so a project whose manifest was deleted has none and its
  orphans go unreported. Deliberate rather than pending: absent information must not
  manufacture a claim about somebody's file. The cost is small in practice, because the
  manifest is source rather than derived state and the generated ignore block does not list
  it.
- **The ignore block's reason text is not compared** — only its patterns are. A block
  carrying an entry's `why` from an earlier release reads as clean, and a `.gitignore`
  written entirely by hand that happens to declare the same patterns reads as clean too,
  which is the intended answer for the second and the unclosed half of M-b for the first.
