# Flow Config (`.beadloom/flow.yml`)

Document composition settings and the loader for earlier client configurations.

**Source:** `src/beadloom/onboarding/flow_config.py`

---

## Specification

### Purpose

`FlowConfig` validates the settings used for [graph page templates](../doc-templates/SPEC.md)
and for diagnosing older client installations. The workflow separately reads the
project declaration and [project fragments](../../../../guides/project-overlays.md)
through `application.work.policy.read_policy()`.

### Schema

```yaml
architecture: [ddd]
stack: [python, fastapi]
quality: [clean-code, tdd]
language: en
```

Omit `tools` for the shared workflow. `build_flow_config()` then produces `tools=()`.
A previous installation may still name `claude`, `cursor` or both. An explicit
empty list is invalid. With a `work` declaration even a valid old `tools` list
causes workflow discovery to refuse the mixed configuration. The
[offline migration](../../../../guides/workflow-upgrade.md) inventories the old
files before removing the selection.

A workflow declaration belongs in one place, either `.beadloom/config.yml` or
`.beadloom/flow.yml`. It includes `work.version` (integer `1`) and `work.project_id`.
The default planning root is `development/docs/features`. A declaration alone
cannot connect the trusted host or authorise a write. `FlowConfig` does not
validate this binding.

### `language` (BDL-061 S3, BDL-UX #136)

The document language defaults to `en`. The loader accepts two or three lowercase
letters, optionally followed by hyphen-separated alphanumeric subtags of two
to eight characters. For example, `ru` and `pt-BR` are valid.

- Each packaged composition layer prefers a `<name>.<lang>.md.txt` fragment, and a
  missing localisation falls back to the default **with a note** — the
  composition says which fragment it could not find, so a Russian-speaking team
  can identify the fallback.
- The `doc-language` auto-region in `CLAUDE.md` renders from it, replacing the
  unconditional "ALL documents MUST be written in English" the scaffolded flow
  used to state as a core rule. This region applies only to the earlier client files.

The workflow shows the project language separately from the language of the
packaged previews. The latter remains `en`.

### `overlays.suppress` (BDL-061 S3)

Overlays are append-only, so nothing in the project layer can delete core text.
A core rule can only be stood down by declaration, and `rule`, `reason` and
`until` are all mandatory — the same bar `guards.<name>.exclusions` holds.
Validation runs through `flow_suppression`; an unknown key under `overlays` is
rejected with the reminder that project *additions* are files under
`.beadloom/flow/`, not keys here. See the
[Flow Suppression SPEC](../flow-suppression/SPEC.md). This declaration applies
to the old compositions. An unresolved suppression blocks migration and cannot
waive any workflow control.

### The `guards:` block is a second reader of the same file

`.beadloom/flow.yml` also carries the flow guards (BDL-061 S1):

```yaml
guards:
  bead-claimed:
    strictness: { default: warn, epic: block, chore: off }
    exclusions:
      - path: "scripts/**"
        reason: "operational scripts are not bead-scoped"
        until: "The project adds a scripts node"
```

`build_flow_config` ignores `guards`. The independent reader
`application/guards/config.py:load_guards_config()` reads this block.
The block's schema, strictness resolution and exclusion
rules live in the
[flow-guards SPEC](../../../application/features/flow-guards/SPEC.md).

### The `waves:` block is a third reader (BDL-061 S6)

`.beadloom/flow.yml` also carries the wave overrides that let a human outrank
`beadloom waves`:

```yaml
waves:
  overrides:
    - beads: [proj-1, proj-2]
      decision: parallel        # or: serial
      reason: "the two touch one vocabulary module and nothing else"
      until: "2027-03-01"
```

`FlowConfig` neither validates nor carries it, on the same terms as `guards:`.
`application/waves/config.py:load_overrides()` reads the block on its own, and
every key is required **by content** — a key present but blank is a
`WaveConfigError`, because an override with no reason and no deadline outranks
the graph permanently by accident. A project with no `waves:` block is
unaffected. The block's semantics live in the
[wave-plan SPEC](../../../application/features/wave-plan/SPEC.md).

The mutation scope reader also uses this file. See the
[mutation example](../../../../guides/project-overlays.md#declaring-your-mutation-scope).

### Reading the shared file

`read_flow_yaml(project_root)` reads UTF-8 and parses the YAML before
individual readers interpret their sections. This lets a project declare
work or mutation targets without choosing legacy client settings. Only
`load_flow_config` applies the composition schema.

An absent file raises `FileNotFoundError`. The guards and mutation readers
handle absence explicitly. A read or parse failure raises `FlowReadError`,
a `FlowConfigError` with a safe reason and an optional one-based line number.
The same safe diagnostic covers errors constructing tagged values, including
invalid booleans, a mapping supplied as a timestamp, numeric overflow
and empty numeric values. A blank file preserves the default settings.
An explicit null or sequence cannot supply a configuration mapping.
The reader requires a regular file and rejects symbolic links at the file
or its immediate parent. Diagnostics omit file contents, YAML exception
text and operating-system details. If the parser supplies a problem mark,
the reason includes its one-based line and column.

### Modules

- **flow_config.py** — `FlowConfig` (frozen dataclass), `build_flow_config()`
  (validate a parsed mapping), `load_flow_config()` / `load_flow_config_or_default()`,
  `resolve_flow_config()` (flag-over-config-over-default precedence), and
  `detect_stack()` (best-effort default from source file extensions).

### Invariants

- `stack` must include at least one of `python`, `fastapi`, `javascript`, `typescript`
  or `vuejs`. Unknown selections and an explicitly empty `tools` raise `FlowConfigError`.
- `architecture` must name exactly one of `ddd` / `fsd` (peers).
- `tools`, `stack`, and `quality` are de-duplicated and sorted for deterministic
  composition.
- `load_flow_config_or_default()` falls back only for a missing file. The
  guarded reader handles file access directly so an inaccessible link
  target cannot raise a raw status-check error in document analysis.
  An invalid composition raises `FlowConfigError` in the loader. The inventory
  branch of `config-check` checks this format before conversion.
- Unknown **top-level** keys are ignored rather than rejected, which is what lets
  `guards:` and `waves:` live in the same file, each with its own reader and its
  own validation.

## API

Module `src/beadloom/onboarding/flow_config.py`:
- `FlowConfig` — frozen config (`tools`, `architecture`, `stack`, `quality`,
  `language`, `suppressions`).
- `FlowConfigError` — raised for malformed / unknown-value configs.
- `read_flow_yaml(project_root)` → `object`, with read failures reported as `FlowReadError`.
- `build_flow_config(data)` → `FlowConfig`
- `load_flow_config(project_root)` → `FlowConfig`
- `load_flow_config_or_default(project_root, *, default)` → `FlowConfig`
- `resolve_flow_config(project_root, *, tools, architecture, stack)` → `FlowConfig`
- `detect_stack(project_root)` → `tuple[str, ...]`
- `persist_flow_config(project_root, config)` → `Path | None`
- `SUPPORTED_TOOLS` / `SUPPORTED_ARCHITECTURES` / `SUPPORTED_STACKS` /
  `SUPPORTED_QUALITY` / `DEFAULT_LANGUAGE`

`resolve_flow_config()` is the older scaffold resolver. Its explicit arguments
override file values. It retains language and suppressions from the file. With
no file, it defaults to Claude, DDD and an inferred stack. Its validation passes
an explicit tools list, so it rejects an empty selection even when the loader
accepted a file without `tools`. The shared workflow uses `read_policy()` instead.

### Historical scaffold persistence (BDL-UX #187)

`persist_flow_config()` writes only when no file exists. It serialises architecture,
stack, quality and language, adding the tools list only when nonempty. It omits
suppressions. This helper is for the former scaffolder.

Before this, `setup-agentic-flow` composed every artifact from a selection it
resolved in memory and never recorded. Measured on a fresh TypeScript project:
`init` → `setup-agentic-flow` → `config-check` exited **1** with four errors,
one per role adapter, because the no-`flow.yml` branch expects the plain
vendored role files and the composed ones are not that. The command's own
closing advice pointed at `config-check`, and following it produced four errors
on an untouched repository — with a remediation that read *"Add a flow.yml
(`beadloom setup-agentic-flow`)"*, the command the reader had just run.

Persisting the selection also closed a divergence found while fixing it:
`scaffold()` re-resolved the config from disk **without the CLI flags**, so
`setup-agentic-flow --architecture fsd` composed the role adapters as `fsd` and
the slash commands and `CLAUDE.md` as `ddd`. The command subsequently passed its resolved config
into `scaffold(config=…)`.

## Testing

Tests: `tests/test_role_configurator.py`, `tests/test_flow_composition.py`
