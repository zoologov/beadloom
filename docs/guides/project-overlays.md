# Project Overlays, Suppressions and Migration

<!-- beadloom:watches=cli,flow.yml -->

Use `.beadloom/flow/` to keep project guidance in version control. The workflow
reads common instructions, role duties, command descriptions and template additions
directly. The documentation generator reads a separate set of fragments for graph
pages. Neither needs an editor configuration.

For a project with an older client installation, start with the
[upgrade and recovery guide](workflow-upgrade.md). Preserve its files and manifest
as migration inputs. Installing the package alone does not convert the project.

## Adding your own rules

Choose the file by the audience for the text. All paths in the table are relative to
`.beadloom/flow/`.

| File | What reads it | Where to see the result |
|---|---|---|
| `project.md` | All workflow clients | `guidance` in `beadloom flow --json` |
| `roles/dev.md` | The developer's role description | `roles.dev` in the same response |
| `commands/checkpoint.md` | The checkpoint protocol's purpose | `purposes.checkpoint` in the same response |
| `templates/BRIEF.md` | The planning document preview | `beadloom flow templates --document BRIEF` |
| `docs/domain.md` | The domain README generator | New pages written by `beadloom docs generate` |

For example, add this paragraph to `.beadloom/flow/roles/dev.md` if developers own
the database migrations.

```markdown
## Schema changes

Include a reversible migration and a rollback note with every schema change.
```

If reviewers and testers also need the rule, put it in `project.md` instead. For
a field you want to see when drafting a BRIEF, add the following text to
`.beadloom/flow/templates/BRIEF.md`.

```markdown
## Rollback

Name the migration and the check that confirms the previous schema is usable.
```

Check the proposed text from the project root.

```bash
beadloom flow --json
beadloom flow templates
beadloom flow templates --document BRIEF
```

The preview should end with the new section. The command writes no document.
A template extension changes the preview. It does not create a new mandatory
workflow check or change existing plans. The same read is available through
[`work_inspect`](../services/mcp.md).

### Names and validation

The workflow reads the names in its [catalog](../domains/application/components/work-flow/DOC.md).
A file with an unrelated name has no effect on discovery.

- Roles are `explore`, `dev`, `test`, `review` and `tech-writer`.
- Commands are `task-init`, `coordinator`, `checkpoint` and `templates`.
- Document names are `BRIEF`, `PRD`, `RFC`, `CONTEXT`, `PLAN`, `ACTIVE`,
  `ROADMAP`, `ISSUE` and `ISSUES`. Keep the uppercase name in the filename and
  omit `.md` in the CLI selector. An unknown selector returns `invalid_selection` (exit 2).

Use regular UTF-8 files of at most 1 MiB. The reader rejects symbolic links in any
component of a workflow source path. It trims surrounding whitespace and appends
nonempty role, command and template fragments to the corresponding packaged text.
The project guidance is a separate field. The declared document language defaults
to `en`. The built-in previews are in English even if the project uses another language.

### What changes after an edit

Compare the effective text and `policy_digest` in the JSON before and after the edit.
A change to the effective workflow changes the digest. A host bound to the earlier
policy must verify the new one before work can continue. A local preview cannot grant
write access. The [workflow guide](agentic-flow.md) explains the three required controls.

A fragment adds prose. It cannot grant a role, create an action, waive a required
review or change the protected target. Have the rule's owner check for conflicting
instructions, since the reader does not interpret the meaning of the text.

## The four layers

The [document generator](../domains/onboarding/features/doc-templates/SPEC.md) uses
`compose("docs", name, config=..., project_root=...)`. It reads the packaged core,
an available architecture overlay, each available stack overlay in sorted order and
the project fragment. The project owns the last layer. A package upgrade can change
the preceding layers. The supported names are `overview`, `domain`, `service`,
`feature` and `beadloom-readme`.

For example, these choices in `.beadloom/flow.yml` select the DDD architecture
and the Python stack. Keep the project's other settings in the same mapping.

```yaml
architecture: [ddd]
stack: [python]
quality: [clean-code, tdd]
language: en
```

A missing translation of a packaged fragment falls back to the default text with
a composition note. The project fragment keeps its ordinary `.md` filename.

### Required sections in graph pages

Adding a literal heading in `.beadloom/flow/docs/domain.md` extends the expected
shape of a domain README. For example, this fragment adds a Runbook section.

```markdown
## Runbook

List the on-call contact and the steps for restoring service.
```

`beadloom docs generate` creates missing pages and leaves existing files in place.
Review the changes to the graph and new pages, and update any existing READMEs
that need the new section. The section check in `beadloom sync-check` also depends
on how widely the heading occurs. If more than half of the pages of a given kind
carry the heading, the check identifies each page missing it. Otherwise the check
reports the gap once for that kind.

The planning report has a separate input. It still derives headings from fenced
skeletons in the composed `commands/templates` text. Adding a heading to
`templates/BRIEF.md` changes the workflow preview independently of that report.

## Declaring your mutation scope

`mutation.targets` in `.beadloom/flow.yml` lists the code your mutation runner
should exercise. The project selects and runs the tool.

```yaml
# .beadloom/flow.yml
mutation:
  targets:
    - src/acme/pricing/
```

`beadloom config-check` warns when a declared target is outside `scan_paths`,
absent or contains no files in an indexed language. These checks cover whether a
runner could exercise the target. A passing gate alone cannot establish that the
runner actually measured it (BDL-UX #246).

Use [`beadloom mutation`](../services/cli.md#beadloom-mutation) to report actual
results. For a run over the declared scope, provide `--stats` with the runner's
counters and repeat `--target` for the paths covered. Missing counters are reported
as missing. Read `--only` results as a measurement of the selected targets.

## Declaring a wave override

Record a scheduling decision in `.beadloom/flow.yml` when the dependency graph
alone does not explain which assignments may run together. This example tells
`beadloom waves` that two assignments may run in parallel.

```yaml
# .beadloom/flow.yml
waves:
  overrides:
    - beads: [proj-1, proj-2]
      decision: parallel        # or: serial
      reason: "the two touch one vocabulary module and nothing else"
      until: "2027-03-01"
```

Supply every key with a nonempty value. The command reports an override that
changes no decision as inert. See the [Parallel waves guide](parallel-waves.md).
A scheduling override grants no workflow permissions.

## Standing a core rule down

Older client installations could declare a suppression in `.beadloom/flow.yml`.
The following example identifies a historical entry you may encounter during
inventory.

```yaml
overlays:
  suppress:
    - rule: "Anti-patterns / Shell"
      reason: "The team runs on Windows and the -f idiom does not apply"
      until: "A Windows stack overlay ships"
```

The [suppression reader](../domains/onboarding/features/flow-suppression/SPEC.md)
requires `rule`, `reason` and `until`. It keeps the original text and appends a notice
to the old agent compositions. Generated graph pages omit those notices. Before
conversion, `config-check` warns when a dated suppression has expired or a rule
does not match the headings in the project's composition. For example,
`Anti-patterns / Shell` can match `### Anti-patterns (shell)` in a Python overlay
and fail to match on a TypeScript project. Expiry leaves the composed bytes intact.

A nonempty suppression list blocks the offline conversion with
`unresolved_suppression`. Review the original decision and its exit condition with
the owner. Record how each requirement will be met before repeating the inventory.
Suppressions cannot disable the workflow's controls.

## Migrating a hand-edited vendored file

1. Preserve the old installation and verify the backup as described in the
   [upgrade and recovery guide](workflow-upgrade.md). Use `beadloom config-check`
   to inspect drift before conversion. It cannot prove who owns every file.
2. Compare each changed file with the exact version the project received. Check
   the source fragments, the old manifest and the repository history. Record
   the owner and destination for each rule. A generated heading alone does not
   establish ownership.
3. Review the proposed mapping on a copy. The kit maps the shared fragment
   `.beadloom/flow/claude/CLAUDE.md` to `.beadloom/flow/project.md`.
   If both files exist with different contents, it reports `conflicting_rules`.
   Check the role and command additions against the names above.
4. Resolve every inventory gap before conversion. The kit flags other files such as
   `cursor/CLAUDE.md` and `docs/domain.md` under `.beadloom/flow/` as
   `unclassified_overlay`, even though the documentation generator can read the
   latter. Preserve the content and its owner in the migration plan.
5. Compare the project guidance, role text, command purposes and document previews
   on the converted copy. Follow the operator procedure for verification, cutover
   and recovery. Keep the original backup available.

### Files an older layout left behind

A pre-BDL-048 installation may have role files and `epic-init.md` under
`.claude/commands/`. Later layouts used `.claude/agents/` and `task-init.md`.
Cursor installations may retain a `.cursor/rules/beadloom-flow.md` pointer or
`.mdc` rules. Include them in the inventory even if a newer installation no
longer reads them. Do not delete files based on their names.

## What an upgrade does

The old [flow manifest](../domains/onboarding/features/flow-manifest/SPEC.md)
recorded digests for generated client files. Before conversion the diagnostics
distinguish `clean`, `stale`, `hand_edited`, `missing` and `unverified`.
An unverified file can leave the check at exit 0. Review warnings as well as errors.
A workflow declaration alongside the old manifest reports incomplete conversion.

`beadloom config-check --fix` can create a missing `.beadloom/AGENTS.md`.
It leaves existing instructions and client files intact. Reinstalling a package
or running repair cannot migrate an installation. The workflow uses the package
catalog and project fragments directly. No editor setup step is required.

## See also

- [Flow configuration](../domains/onboarding/features/flow-config/SPEC.md)
- [Layer composition](../domains/onboarding/features/flow-composer/SPEC.md)
- [Tool coverage in older installations](../domains/onboarding/features/tool-reach/SPEC.md)
- [Configuration checks and limitations](../domains/onboarding/features/config-check/SPEC.md)
- [CLI reference](../services/cli.md)
