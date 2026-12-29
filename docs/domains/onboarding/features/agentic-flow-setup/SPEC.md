# Agentic Flow Setup

Historical client layout and fixture scaffolder.

**Source:** `src/beadloom/onboarding/agentic_flow_setup.py`

## Specification

### Purpose

The former `setup-agentic-flow` command installed client-specific files.
It is absent from the installed CLI. Use [workflow discovery](../../../../guides/agentic-flow.md)
for new projects and the [upgrade procedure](../../../../guides/workflow-upgrade.md)
for existing installations.

The module remains available for diagnostics and test fixtures. Its `scaffold()`
helper refuses a declared workflow with `ValueError("client_registration_retired")`
before writing, including with `force=True`. The following sections describe the
unbound fixtures and the history of the old files. Configuration repair never
calls this scaffolder.

### Composed, not snapshotted (BDL-061 S3, completed by BDL-068 `beadloom-iur5`)

The commands and `CLAUDE.md` used to be byte-identical snapshots of Beadloom's
own live `.claude/`, refreshed by `sync_agentic_flow`. That direction was the
defect: the distributed artifact could not differ from one project's local text
by construction, so a project-local paragraph — a bead id and a claim about this
repo's branch protection that is false for an adopter — reached the shipped
template, was corrected, and was re-propagated over the correction by the very
next run (BDL-UX #177).

BDL-061 S3 reversed it for two artifact kinds and left the third. Five
`templates/agentic_flow/agents/*.md.txt` assets remained a snapshot of this
repository's live `.claude/agents/`, refreshed by the same `sync_agentic_flow`
and asserted byte-identical by two tests. `beadloom-iur5` deleted the assets and
the function.

The historical fixture derives each output from package data.

- the shipped CORE is **authored package data** — `templates/agentic_flow/` for
  the commands and `CLAUDE.md`, `templates/roles/` for the role protocols;
- `.claude/CLAUDE.md`, `.claude/commands/*` and `.claude/agents/*` are all
  **composed** from it — `composed_claude_md()` / `composed_command()` /
  `role_composer.compose_all_roles()` call `composer.compose(...)` for the
  repo's `flow.yml` plus its `.beadloom/flow/` project layer;
- a local divergence is **reported** by `config-check`, not flowed outward;
- **no function in this module writes package data.** That is what makes the
  reversal structural rather than a convention: there is nothing left to run
  that could carry a local file outward.

Nothing writes the `CLAUDE.md` core, which also closes BDL-UX #132: a `--force`
run inside Beadloom's own repo can no longer overwrite the
`__BEADLOOM_PROJECT_NAME__` placeholder with the substituted name.

### Role files

`AGENT_FILES` is `role_composer.ROLE_NAMES` itself since BDL-068 S1.5, not a second literal beside it: the two used to be separate tuples whose comments each claimed to mirror the other, so a role added to one was present to the composer and absent from this module's scaffold and from `orphaned_flow_files`.

The former CLI delegated per-tool role files to `role_adapters.generate_adapters`
and used `scaffold(..., include_agents=False)` for the other files. The default,
`include_agents=True`, creates a single `.claude/agents/` set in an unbound
fixture. The bodies come from `compose_all_roles(config, project_root)` and
the scaffold records their digests. This removed a dependency on a snapshot
of this repository's own DDD and Python selection.

### One policy for every artifact the command writes

The retired command wrote role adapters, slash commands and the core. The table
summarises its historical treatment of file bodies. The Python fixture still
uses `_scaffold_composed()` for role and command bodies, and `_scaffold_core()`
for core files. A separate call to `generate_adapters()` respects only the paths
the caller explicitly supplies in `preserve`.

| state | action |
|-------|--------|
| `clean` | nothing |
| `stale` — matches what Beadloom last wrote | recomposed in place |
| `hand_edited` | **skipped**, reported with the `.beadloom/flow/<kind>/<name>.md` path the edit belongs in |
| `unverified` — nothing accounts for it | existing files skipped unless forced |
| `missing` — recorded and gone from disk | recomposed in place |

Core auto-regions were rendered separately even when the file body was skipped.

#### The role adapters were the exception until BDL-068 `.67` (BDL-UX #191)

They were composed through `generate_adapters(config, project_root)` with no
`preserve` argument, so one command answered one hand edit two ways and nothing
an adopter could read said which was intended. Measured before the fix, on a
scratch project scaffolded by the shipped command, with the same two lines
appended to one file of each kind and one re-run with no flags:

| file | outcome | what the run printed |
|------|---------|----------------------|
| `.claude/agents/dev.md` | edit destroyed | `Wrote .claude/agents/dev.md (claude)` |
| `.claude/commands/coordinator.md` | edit preserved | `Skipped …` + the migration note |
| `.claude/CLAUDE.md` | edit preserved | `Skipped …` + the migration note |

The old repair and setup commands eventually shared the declined paths from
`config_sync.declined_adapter_rewrites()`. The former CLI passed them to
`generate_adapters(..., preserve=...)` (BDL-UX #186 and #191). The current
[config check](../config-check/SPEC.md) uses that information only for reporting.
The generated `.gitignore` block has always had its own write-once policy.

### Cross-major re-init (BDL-UX #137)

`orphaned_flow_files(project_root)` reports files from a previous layout, including
role names and `epic-init.md` under `.claude/commands/`. It never removes them.
BDL-061 S3b surfaced `ScaffoldResult.orphans` and `migration_notes` in the former
command (BDL-UX #188). Treat any cleanup text returned by the fixture as historical
output. Preserve old files for the offline inventory.

### The second tool reads the same flow (BDL-083 S2h, BDL-UX #356)

For a flow declaring `cursor`, `scaffold()` writes the rules a Cursor agent reads the
composed flow from: `.cursor/rules/beadloom-flow.mdc`, the core, and
`.cursor/rules/beadloom-<cmd>.mdc` for each of the four commands. Each is an `alwaysApply`
rule. Without Cursor-specific additions its body matches `.claude/CLAUDE.md` (auto-regions rendered for the
project by the same renderer) or to `.claude/commands/<cmd>.md`. `cursor_rules(config,
project_root)` returns them; the write goes through the same policy as every other
composed file, so a hand-edited rule is reported with the project-layer file the edit
belongs in (`.beadloom/flow/cursor/CLAUDE.md` for the core, `.beadloom/flow/commands/` for
a command) and left alone. `ScaffoldResult.cursor_rules_written` and
`cursor_rules_skipped` name them.

The core rule is written through the same function as `.claude/CLAUDE.md`,
`_scaffold_core` (BDL-083 S2R pass 1 Major 1): the body is compared with every auto-region
body blanked, the digest recorded in the flow manifest is taken over the blanked text, and
the regions are re-rendered on every run, a skipped hand-edited body included. Until then
the rule went through the command path, compared whole, so a release that moved
`project-info` read as a composition that had moved and a re-run was the only repair.
See the [composed-core component](../../components/composed-core/DOC.md).

Up to 9.0.0 a project naming Cursor received the role files and a 17-line pointer, and the
core and commands were written under `.claude/` only. A pointer left by 9.0.0,
`.cursor/rules/beadloom-flow.md`, is reported by `orphaned_flow_files()` with its `rm -f`
command and kept. The `.claude/` files are still written for every flow, Cursor-only
included.

The composed `task-init` text names the plan file for `bd create --graph` as
`plan="$(mktemp -d)/plan.json"`, an absolute path outside the project, as the retired MCP
`task_init` tool did. The relative `plan.json` it named three times was written
into the document folder and left there (BDL-UX #356 g).

### What a composed file states about the project (BDL-UX #490)

A composed file names the project's tools only where they are read from the project and
refreshed when the project changes. The two files that carry the composed core hold them in
auto-regions: section 0.1's `project-info` lines and, for a Python flow, the `stack-commands`
region of the STACK section, which the fixture renders along with the others. The
slash commands and the role files carry no auto-region, so they state no tool: they point at
those regions, and the coordinator's permission posture names one `Bash(<tool>:*)` per tool
the project's own commands run. This module is not edited by that: `scaffold` already renders
the regions of both core files after it writes them, and `composed_command` and
`compose_all_roles` already receive the project root. See the
[flow-composer SPEC](../flow-composer/SPEC.md) for the rule, the rows it moved and the
measured population.

### The configuration is recorded, not just resolved (BDL-UX #187)

A first scaffold writes `.beadloom/flow.yml` — the selection every composed
artifact is built from — through `persist_flow_config()`, and never over an
existing one. See the flow-config SPEC for why a virgin scaffold used to leave
`config-check` at exit 1.

## Invariants

- A workflow declaration prevents the fixture writer from installing any client files.
- On an unbound fixture, the manifest records composed bodies and ignores rendered
  core regions in their digests. Unforced writes preserve hand-edited bodies.
- The helper reports older files and leaves them in place.

## API

Module `src/beadloom/onboarding/agentic_flow_setup.py`:

- `scaffold(project_root, *, force=False, include_agents=True, config=None) -> ScaffoldResult`
  — `config` is the caller's resolved selection. Omitting it re-resolves from disk.
- `composed_command(name, config, project_root) -> str`
- `composed_claude_md(config, project_root, *, project_name, kind="claude") -> str` —
  `kind="cursor"` composes the core a Cursor agent reads. The scaffold, `cursor_rules`
  and `config-check` pass the name
  [`composition_project_name`](../../components/project-name/DOC.md) reads, never the
  directory's, so a worktree or a clean room composes what the checkout composed
  (BDL-UX #334, RFC D7)
- `cursor_rules(config, project_root) -> dict[str, str]` — `{relpath: text}` of the
  Cursor rules
- `orphaned_flow_files(project_root) -> list[str]`
- `ScaffoldResult` — files written/skipped, the CLAUDE.md path and changed
  sections, `cursor_rules_written`/`cursor_rules_skipped`, plus `orphans`,
  `migration_notes` and `flow_config_written`
- `COMMAND_FILES` — the composer's `COMMAND_NAMES`, re-exported
- `SUPERSEDED_COMMAND_FILES` — what a prior layout left in `.claude/commands/`

## Testing

`tests/integration/services/commands/test_neutral_installation.py` checks the
missing CLI command and the refusal on a declared workflow.
`tests/test_cli_setup_agentic_flow.py` and `tests/test_flow_composition.py` cover
the historical formats.
