# Flow Manifest

Digests for the previous client installation.

Preserve the manifest for the [offline inventory](../../../../guides/workflow-upgrade.md).
Its presence alongside a declared workflow is a blocking sign of incomplete conversion.
The comparisons below apply before conversion.

**Source:** `src/beadloom/onboarding/flow_manifest.py`

---

## Specification

### Purpose

The old writers recorded SHA-256 digests in `.beadloom/flow-manifest.json`.
A file matching a recorded digest can be distinguished from an unrecorded local
change even when both differ from the current composition. For core files the
digest excludes [rendered regions](../../components/composed-core/DOC.md).
The inventory leaves the files intact.

### States

| state | meaning | severity in `config-check` |
|-------|---------|---------------------------|
| `clean` | byte-identical to the expected composition | — |
| `stale` | matches what Beadloom last wrote (or a shipped body) — the composition moved | `error` |
| `hand_edited` | differs from both — a human changed a file Beadloom wrote | `error`, and **never** rewritten |
| `missing` | recorded, or in a project that accounts for its writes, and gone from disk | `error` |
| `unverified` | nothing accounts for it — no manifest, no provenance stamp | `warn` |

`unverified` warns when evidence is missing. A verified hand edit still blocks
the check. In either case, preserve additions during migration (BDL-UX #139, #152).

The word is `sync-check`'s (BDL-061 `.46`/`.47`), on purpose: *unverifiable is
not clean*, and two surfaces that mean the same thing must not spell it two
ways. It replaced `unmanaged` in `.57`.

`alternates` lets a caller pass other bodies Beadloom itself could have written
(the shipped core without the project layer), so a repo that predates the
manifest and was never edited still reads `stale` rather than `unverified`.

### Absence is not evidence

`classify` takes `accounted`: whether Beadloom's writes to this artifact are
accounted for **at all**. Without it, `rm .beadloom/flow-manifest.json` turned a
hand edit from `error` into `warn` and `config-check` from exit 1 into exit 0 —
measured on a scaffolded temp project, same edit, same file (BDL-061 `.57`,
review `.11` MAJOR 2). The gate is not satisfied by having less to check
(BDL-UX #174).

A project is accounted for when it keeps a **usable** manifest (present, parseable,
with a `written` map) *or* when the artifact itself carries the provenance stamp
only a manifest-era composer writes. A body that is then absent from the record
was not written by us, and reads `hand_edited`. Only a project with neither
signal is genuinely pre-manifest, and only that one reads `unverified`.

A corrupt manifest counts as *not* accounted for, deliberately: a file we cannot
read tells us nothing about what we wrote, and treating it otherwise would make
an unreadable manifest stricter than a missing one.

Earlier releases tracked the manifest in Git so another clone could distinguish
recorded files from unverified ones. Keep that evidence with the original backup.

### Ownership boundary

`config-check` verifies a `CLAUDE.md` body only when the file is Beadloom's: it
has a manifest entry, or it carries the `<!-- beadloom:composed` provenance
stamp the shipped core now begins with. A project's own hand-written
`CLAUDE.md` is not ours to JUDGE — the same boundary `_is_beadloom_adapter`
draws for IDE adapter files, and the reason the BDL-UX #73 false-positive class
does not return.

It is a boundary on the VERDICT, not on the reporting. In a project that adopted
the flow, a `CLAUDE.md` with neither signal is named and reported `unverified` at
`warn` rather than passed over in silence — see the config-check SPEC, *Ownership
boundary* and *The honest floor*.

## API

Module `src/beadloom/onboarding/flow_manifest.py`:
- `digest(text)`, `load_manifest(root)`, `record(root, entries)`
- `read_manifest(root)` → `(entries, usable)` — the map, and whether this project
  keeps a usable manifest (the `accounted` input)
- `classify(*, on_disk, expected, recorded, alternates=(), accounted=False)` →
  `ArtifactState`
- `state_of(root, relpath, *, expected, manifest=None, alternates=(), accounted=None)`
- `FLOW_MANIFEST_RELPATH` — `.beadloom/flow-manifest.json`

## Testing

Tests: `tests/test_flow_composition.py`, `tests/test_config_sync.py`.
