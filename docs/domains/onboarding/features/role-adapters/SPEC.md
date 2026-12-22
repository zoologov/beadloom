# Role Adapters

Legacy Python helpers for per-tool role files (BDL-052 S3).

**Source:** `src/beadloom/onboarding/role_adapters.py`

## Specification

### Purpose

The former setup command installed client adapters. For an unbound fixture,
`generate_adapters()` composes each role once from the selected architecture,
stack and project fragment, then writes the sets below. A declared workflow
raises `ValueError("client_registration_retired")` before composition.
`config-check` inventories older files before conversion and never installs them.

For the shared workflow, see [project overlays](../../../../guides/project-overlays.md).
The [offline inventory](../../../../guides/workflow-upgrade.md) must resolve any
unknown manifest row.

### Tool adapter sets

- **claude** → `.claude/agents/<role>.md` (the Claude-Code subagent files). The
  slash-command set (`.claude/commands/*`) is composed separately by
  `agentic_flow_setup` and is not regenerated here.
- **cursor** → `.cursor/agents/<role>.md` (Cursor subagents — same composed
  body).

Until BDL-083 S2h this writer also wrote `.cursor/rules/beadloom-flow.md`, a 17-line
pointer that named the roles and carried no core, no project layer and no command, so a
Cursor agent ran the flow without them (BDL-UX #356). The pointer is retired: the scaffold
writes the composed core and the four commands as `alwaysApply` rules under
`.cursor/rules/`, and [`tool-reach`](../tool-reach/SPEC.md) states what each tool reads.
`AdapterResult.extra` stays and is empty. `cursor_rules_body()` and `cursor_rules_relpath()`
are gone with the pointer.

### Orphaned adapters — a tool that leaves `flow.yml`

`generate_adapters` writes for the tools `config.tools` names, and so does every reader of
what it wrote. So narrowing the tool subset does not report the files the dropped tool left
behind; it removes them from the check. Measured on 2026-09-09 with a control: in a project
scaffolded for `claude` and `cursor` and then narrowed to `claude`, the same two lines
appended to `.claude/agents/dev.md` are an `error` and the same two appended to
`.cursor/agents/dev.md` are exit 0.

`orphaned_adapters(project_root, config)` names them. Its population is the **flow
manifest**, not `TOOL_AGENT_DIRS` crossed with `ROLE_NAMES`, and both consequences are
wanted: a file Beadloom never recorded writing belongs to somebody else — an adopter who
drives Cursor by hand owns `.cursor/agents/dev.md` outright — and a role a later release
renames or retires is still reported, because the record of the write does not depend on the
roles this release composes. `diverged` says the body no longer matches the digest recorded
for it, which tells a file that has already changed apart from one that has merely stopped
being watched. An undecodable body counts as diverged: `_write` writes UTF-8, so a body that
will not decode as UTF-8 is not the one Beadloom wrote.

`.cursor/rules/` is **not** in this population: the rules sit outside the agent directory
the population is read from. When `cursor` leaves `tools:`, the `.cursor/rules/*.mdc` files
are therefore not reported as orphaned; that is a stated limit, not a decision about them.

Stated limit: provenance comes from the manifest, so a project whose
`.beadloom/flow-manifest.json` was deleted has none and is under-reported here.

### Modules

- **role_adapters.py** — `generate_adapters(config, project_root, preserve=…)`,
  `AdapterResult`, `TOOL_AGENT_DIRS`, `orphaned_adapters()`, `OrphanedAdapter`
  and `ORPHAN_MARKER`.

### Invariants

- The fixture writer records a digest for every adapter it writes.
- Paths passed in `preserve` are neither written nor recorded. The caller must
  supply that set. An omitted path can be overwritten even if the body contains
  a local edit.
- The former setup and repair commands shared `declined_adapter_rewrites()`
  after BDL-UX #186 and #191. Current repair only reports declines.
  See [historical setup](../agentic-flow-setup/SPEC.md#one-policy-for-every-artifact-the-command-writes).
- The old Cursor pointer is outside this writer. The fixture scaffolder handles
  its replacement core and command rules (BDL-083 S2h).

## API

Module `src/beadloom/onboarding/role_adapters.py`:
- `generate_adapters(config, project_root, *, preserve=frozenset())` →
  `AdapterResult` — `preserve` names project-relative paths to leave exactly as
  they are
- `AdapterResult` — `agents: dict[str, list[str]]`, `extra: list[str]`,
  `preserved: list[str]`
- `TOOL_AGENT_DIRS` — `{claude: .claude/agents, cursor: .cursor/agents}`
- `orphaned_adapters(project_root, config)` → `tuple[OrphanedAdapter, ...]` — the
  manifest-recorded role adapters that sit under a tool `config.tools` does not
  name, sorted by path; empty when every recorded tool is declared
- `OrphanedAdapter` — `file`, `tool`, `diverged`, plus the `why` and
  `remediation` `config-check` prints for it
- `ORPHAN_MARKER` — the phrase every orphan finding carries, so a caller
  recognises one without matching a sentence a reword would break

Writes are fingerprinted through `flow_manifest.record()`.

## Testing

Tests: `tests/test_role_configurator.py`, `tests/test_flow_composition.py`,
`tests/test_orphaned_adapters.py`, and
`tests/acceptance/onboarding/config-check/orphaned_adapters.feature` for what an adopter is shown.
