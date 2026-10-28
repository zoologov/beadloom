# Flow Composer

`compose(core, architecture, stack, project)` — the one layered assembly behind
every flow artifact (BDL-061 S3).

**Source:** `src/beadloom/onboarding/composer.py`

---

## Specification

### Purpose

BDL-052 S3 composed *role files* from three shipped layers. S3 of BDL-061
generalises that in two directions at once, because both were needed to make
`CLAUDE.md` "modular and compact, and adaptable to a specific project without
breaking the Beadloom gate":

1. **Every** flow artifact composes — role files, slash commands, and
   `CLAUDE.md`. `CLAUDE.md` in particular used to be a byte-snapshot of
   Beadloom's own live file, which is why one project's local text kept
   reaching every adopter (BDL-UX #177).
2. A fourth, **project** layer is appended from `.beadloom/flow/<kind>/`, so an
   adopting team has a supported place for its standing practices instead of
   hand-editing a drift-guarded file (BDL-UX #139, #152).

### Layers

`compose(kind, name, *, config, project_root)` concatenates, in fixed order:

| # | Layer | Source | Optional |
|---|-------|--------|----------|
| 1 | `core` | the shipped CORE fragment for the kind | no |
| 2 | `core:<shared>` | a CORE fragment **every** artifact of the kind carries | yes |
| 3 | `architecture:<a>` | one methodology overlay (`ddd` \| `fsd`) | yes |
| 4 | `stack:<s>` | each stack overlay, **sorted** | yes |
| 5 | `project` | `.beadloom/flow/<kind>/<name>.md` in the adopting repo | yes |

**Shared CORE fragments** (`ArtifactKind.shared`, BDL-061 S4) are how one text
reaches several artifacts without being copied into each. There are four —
`SHARED_ROLE_FRAGMENTS = ("_writing", "_rooms", "_landing", "_tracker")` — and all of them
exist for the same reason: several copies of one rule drift the moment one of
them is edited.

`_writing` is the writing standard. It used to live inside the `tech-writer`
core, so the roles that produce the TO-BE documents were held to no standard at
all. `_landing` (BDL-068 S5) is what the merge slot grants and what it does not,
for every role that lands a commit in a tree it shares — the statement that was
prose in one slash command while every launch prompt mandated the primitive it
describes. `_rooms` (BDL-068 S3.2) is the statement every role that reports a
MEASUREMENT is held to: name the room a result was taken in, report a clean-room
result in the words that say it was one, and read a room-naming verdict as
answerable rather than as stronger. It also carries the limit of a clean room —
that it is blind by construction to an interaction with a bead running beside
you — which until then was stated only in the coordinator command, read by the
loop that orchestrates rather than by the roles that measure.

`_tracker` (BDL-068 S5, BDL-UX #187 and #97) is which population each of bd's
answers covers: `bd list` omits every closed bead silently and caps the rest at
50 with a notice on stderr only, `bd ready` caps at 100 the same way, and
`bd close --suggest-next` names beads that are still blocked — measured at
sixteen of twenty-three dependency shapes on bd 1.0.4. It is a fragment rather
than four edits because three of the four role cores instructed
`--suggest-next` while the caveat lived only in `CLAUDE.md`, and a role core is
what a subagent reads on its own. Every `bd` call form the fragment shows is
spelled in its secured form: an instruction that explains a cap while
demonstrating the capped call is the phantom gate this epic removes.

A shared fragment is a **layer and not a role**: it has no front matter, is
never written as an adapter, and `compose_role("_writing", …)` raises. Being a
normal layer, each is language-selectable like every other one
(`_writing.ru.md.txt`, `_rooms.ru.md.txt`, `_landing.ru.md.txt` and
`_tracker.ru.md.txt` ship).

### Artifact kinds

| kind | core fragment | overlay root | project fragment |
|------|---------------|--------------|------------------|
| `roles` | `templates/roles/core/<role>.md.txt` | `templates/roles/` | `.beadloom/flow/roles/<role>.md` |
| `commands` | `templates/agentic_flow/commands/<cmd>.md.txt` | `templates/commands/` | `.beadloom/flow/commands/<cmd>.md` |
| `claude` | `templates/agentic_flow/CLAUDE.md.txt` | `templates/claude/` | `.beadloom/flow/claude/CLAUDE.md` |
| `cursor` | `templates/agentic_flow/CLAUDE.md.txt` | `templates/claude/` | `.beadloom/flow/claude/CLAUDE.md`, then `.beadloom/flow/cursor/CLAUDE.md` |
| `docs` | `templates/docs/core/<kind>.md.txt` | `templates/docs/` | `.beadloom/flow/docs/<kind>.md` |

`cursor` (BDL-083 S2h, RFC D13) is the core a Cursor agent reads: the same core and
overlays as `claude`, and the project folders `ArtifactKind.project_kinds` names, in that
order. The `claude` fragment is labelled `project` and reaches both tools from one copy;
the `cursor` fragment is labelled `project:cursor` and holds text for Cursor alone. Every
other kind reads its own folder, which is what an empty `project_kinds` means.

`docs` (BDL-061 S4b) is the only kind with `carries_suppressions=False`: a
declared suppression stands down a rule addressed to an AGENT, and a generated
README has no rules to stand down, so appending the notice would publish flow
configuration as documentation. See
[`doc-templates`](../doc-templates/SPEC.md).

The commands and `CLAUDE.md` keep their vendored location as the CORE and gain
an overlay root beside it; moving them would have churned the whole scaffold for
no signal.

### Overlays are append-only

Nothing in the composer can remove core text. A project that must stand down a
core rule *declares* it (see `flow-suppression`), and the declaration is
appended as a visible notice — the core text stays, so drift on it is still
detectable and a reader is told what was stood down, by whom and until when.

### Language

A layer prefers `<name>.<lang>.md.txt` when `flow.yml` declares a non-default
`language`. A missing localisation falls back to the default **and records why
in `Composition.notes`** — a fallback to English is never silent (BDL-UX #136).

### Why `config-check` verifies the composition RESULT

Byte-guarding a generated file against a fixed template makes extension
impossible: any project addition is drift, and `--fix` deletes it. Verifying the
*result* keeps both properties — a project extension is part of the expected
output, while a change to a shipped fragment still differs from it and is
reported. The three-way classification that makes this safe lives in
`flow-manifest`.

### What a stack overlay states about the project (BDL-UX #490)

A stack overlay states no fact about the project as fixed text. A row that names the
project's tooling (its language version, package manager, test framework, linter, type
checker, or a command that runs one of them) is read from the project, and a tool the
project does not declare is not named. This is the owner's rule of 2026-10-27 (BDL-083
question 16, rule (a)): the overlay rows are facts about the project, read through the
readers section 0.1 of `CLAUDE.md` reads, and dropped where the project declares nothing.

The facts live only in the files that refresh. A command and a role carry no auto-region,
so a fact rendered into them when they are composed would stay there until the next
`setup-agentic-flow`, while `config-check` reported the file stale against the edited
manifest. The composed core carries regions, and `setup-rules --refresh` re-renders them.
So the Python overlay of the core (`templates/claude/stack/python/CLAUDE.md.txt`) holds the
`stack-commands` region, which the agent-prime renderer fills from the reading the
project-info tool lines take. The commands and roles name no tool and point at that region
and at section 0.1. `compose` itself renders nothing: it concatenates the layers as before,
and a composition that read no project (`project_root=None`) carries the region's shipped
body, a sentence saying the region is generated on the next `setup-agentic-flow` or
`config-check --fix`, and no command. `config-check` compares the core with every region
body blanked, and checks each region against its rendering for the project, so that body
reads as a stale region on disk and never as the project's commands.

Measured on 2026-10-28, before at `599c4980` and after with the change applied, over eight
fixtures each declaring Claude and Cursor and composed by `setup-agentic-flow`. Each command
exited 0 in every case, and `config-check` read `Agent-config in sync — no blocking drift`
before and after.

| Carrier | Row | Before | After |
|---|---|---|---|
| The core, Python overlay (`.claude/CLAUDE.md`, `.cursor/rules/beadloom-flow.mdc`) | test command | `uv run pytest` | `stack-commands`: `pytest` where pytest is declared, else a comment saying it is not among the names read |
| same | lint command | `uv run ruff check src/ tests/` with `(same check as CI)` | `ruff check` for ruff's lint mode, `ruff format --check` for its format mode, the `src/` and `tests/` directories the project has, else a comment |
| same | type-check command | `uv run mypy src/` with `(strict)` | `mypy src/` where mypy is declared and `src/` exists, `(strict)` only where configured, then the loop over `beadloom rooms --dimension python`, else a comment |
| same | runner prefix | `uv run` | `uv run` where a `uv.lock` or a `[tool.uv]` table is present, else none |
| `templates` command, Python overlay | language, package manager, environment, framework, linter, typing | `Python 3.10+`, `uv`, `uv venv`, `pytest + pytest-cov`, `ruff (lint + format)`, `mypy --strict` | none; a paragraph naming section 0.1 and the `stack-commands` region as the source |
| `dev` role, Python overlay | language, commands | `Python 3.10+.`, `uv run pytest`, `uv run ruff check src/ tests/`, `uv run mypy src/`, the rooms loop | none; a paragraph naming the region, the Beadloom commands kept |
| `test` role, Python overlay | commands, coverage floor | `uv run pytest`, `--cov=src`, `--cov-fail-under=80`, a single file | none; the region's test command, `--cov` where `pytest-cov` is declared, the floor read from the project's own `fail_under` |
| `review` role, Python overlay | checks | `mypy --strict` clean, `ruff check src/ tests/` clean | the region's lint and type-check commands clean |
| `coordinator` command, core, every stack | permissions, checklist | `Bash(uv:*)`, `Bash(pytest:*)`, `Bash(ruff:*)`, `Bash(mypy:*)`, `□ uv run pytest — all pass` | one `Bash(<tool>:*)` per tool the project's commands run; `□ The project's test suite — all pass` |
| `dev` role, JavaScript, TypeScript and Vue overlays | commands | `npm install`, `npm run lint # eslint`, `npm test`, `npx tsc --noEmit # type-check (strict)`, `npx vue-tsc --noEmit`, `npx vitest run` | none; the project's own `package.json` scripts named as the source, the Beadloom commands kept |
| `dev` role, FastAPI overlay; `explore` and `tech-writer` roles, Python overlay | none | no tooling row | unchanged |

The `stack-commands` region over the eight fixtures, after:

| Fixture | Region |
|---|---|
| `pytest` in Poetry's dev group, a `poetry.lock` | `pytest`, a lint comment, a type-check comment, `beadloom ci` |
| `pytest`, `pytest-cov`, `ruff`, `mypy`; `[tool.ruff.lint]`, `[tool.ruff.format]`, `[tool.mypy] strict = true`; `src/`, `tests/`; no uv | `pytest`, `ruff check src/ tests/`, `ruff format --check src/ tests/`, `mypy src/` with `(strict)`, the rooms loop, `beadloom ci` |
| `pytest`, `ruff`, `mypy`; `[tool.ruff.lint]`; `uv.lock` and `[tool.uv]`; `src/`, `tests/` | `uv run pytest`, `uv run ruff check src/ tests/`, `uv run mypy src/` with no `(strict)`, the loop, `beadloom ci` |
| nothing but `[project]` | three comments, `beadloom ci` |
| `fastapi`, `pytest` (Python and FastAPI overlays) | `pytest`, two comments, `beadloom ci` |
| JavaScript (`jest`, `eslint`), TypeScript (`typescript`, `vitest`, `eslint`), Vue (`vue`, `vitest`, `vue-tsc`) | no region: these stacks ship no overlay of the core |

Three kinds of text the rule leaves alone, because each is the flow's prescription rather than
a fact about the project. The coverage floor of the core's CONTEXT template (`minimum 80%`)
and of the `test` and `review` cores (`coverage >= 80%`) is a target the flow sets. The
core's sentence that `uv run pytest` is not every project's suite names the command to say it
is not the project's. The FSD overlay's `npm run lint:fsd` names a script `beadloom init`
writes itself.

### Invariants

- Deterministic: same `(kind, name, config, project layer)` → same bytes.
- An unknown `kind`, or a missing CORE fragment, raises `FlowConfigError` —
  loud, not a silently-empty file.
- A layer that contributes nothing is absent from `fragments`; a layer that
  could not do what was asked says so in `notes`.

## API

Module `src/beadloom/onboarding/composer.py`:
- `compose(kind, name, *, config, project_root=None)` → `Composition`
- `Composition.text` → the composed body
- `templates_dir()`, `project_fragment_path(kind, name, project_root)`
- `ARTIFACT_KINDS` (`roles`, `commands`, `claude`, `cursor`, `docs`), `CLAUDE_ARTIFACT_NAME`,
  `COMPOSED_MARKER`, `PROJECT_FLOW_DIRNAME`
- `COMMAND_NAMES` — the four slash commands the `commands` kind composes, declared here so
  the scaffold and `tool-reach` read one population

## Testing

Tests: `tests/test_flow_composition.py`, `tests/test_role_configurator.py`,
`tests/test_role_configurator_hardening.py`,
`tests/unit/onboarding/composer/test_no_composed_command_or_role_states_a_tool_as_the_projects.py`
and the scenarios of
`tests/acceptance/onboarding/flow-composer/no_command_or_role_names_a_tool_as_the_projects.feature`.
