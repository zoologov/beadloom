# Verdict Room (component)

The rooms a verdict can be taken in: the one this run is in, the ones the project declares, and
the ones the run did not enter.

**Source:** `src/beadloom/application/rooms.py`, with `src/beadloom/application/gitlab_pipeline.py`
(the GitLab reader), `src/beadloom/application/pipeline_sources.py` (which pipeline files are
read) and `src/beadloom/application/instrument.py` (which beadloom took the verdict) beside it

---

## Overview

A measurement is true of the room it was taken in. Read as a claim about the product, it is the
defect this component reports, and this project has measured it four times:

- BDL-067 reported "green on the tree" nine times. All nine were measured on macOS, the CI legs
  are Ubuntu, and the tenth measurement was red on six of them.
- `beadloom-mr2l.61`: fifteen tests skip on Linux that do not skip on macOS.
- BDL-UX #227: `mypy --strict` ran against one interpreter locally and four in CI, and an
  unnecessary `type: ignore` landed as a red pull request in eighteen seconds.
- BDL-UX #181: a clean-room verdict is correct and structurally cannot see an interaction with a
  bead running beside it.

**Naming the room does not make a verdict stronger. It makes it answerable** — a reader can see
which rooms the run covers and which it does not. The Gate's `ok`, its exit code and its findings
are unchanged by the room, and `tests/test_gate_verdict_room.py` fails if that stops being true.

## The rooms are derived, never listed

| Source | What it declares |
|--------|------------------|
| `pyproject.toml` classifiers | the interpreter versions the project supports |
| `pyproject.toml` `requires-python` | the floor, kept as a floor |
| `.github/workflows/*.yml` | one room per matrix combination, per job, per file |
| `.gitlab-ci.yml` | one room per job: its `image`, and the `python` an official `python:X.Y` image names |
| a job's install step | the optional extras that leg's environment satisfies |
| the project distribution's installed metadata | the optional extras this run's interpreter has |

A hand-written room list satisfies every test written beside it and goes stale the first time a
leg changes — which happened three times to this repository's own `DEFAULT_STATUS_CHECK_CONTEXTS`.
Adding a leg to a workflow, or an interpreter to the classifiers, changes the answer by the same
act that added it.

**A monorepo is read where its project is** (BDL-083 S2a, BDL-UX #332). On 9.0.0 the census
opened `<root>/pyproject.toml` and `.github/workflows` and nothing else, so the monorepo fixture
— `backend/pyproject.toml`, `.gitlab-ci.yml`, nothing at the root — declared 0 rooms and `ci`
printed `0 of 0 declared room(s)`. Three rules replace that:

- **The packaging comes from the Python project found.** `infrastructure/python_projects.py`
  finds every `pyproject.toml` at the root, under a scan path, and between the root and a scan
  path (`scan_paths: [backend/src]` names the code, and `backend/` packages it). A root that
  holds one is read as before; otherwise the first project found is read, the others are named
  in an unresolved entry, and every entry about the packaging names its file
  (`backend/pyproject.toml`).
- **The pipeline files are declared, and chosen once by `pipeline_sources()`** (RFC D6 as
  amended on 2026-10-19; BDL-083 S2F1). `.beadloom/config.yml` carries `rooms.pipelines`, a
  list of `github` and/or `gitlab`. Unset, every pipeline file the tree holds is read, each
  room carrying its source. Set, the named ones only: a present file the key leaves out is an
  unresolved entry that names the key, and a name with no file in the tree is an unresolved
  entry as well, never an error. A name outside the vocabulary, a value that is not a list and
  a key `rooms:` does not read are refused by name; a value that is not a list leaves the
  census reading every file present. The GitHub-first ordering S2a shipped is withdrawn. This
  repository declares `[github]`, because its `.gitlab-ci.yml` is the BDL-050 mirror no run
  takes: 33 rooms with the key and 36 without it, measured on 2026-10-19. `gate-coverage` takes
  its files from the same function, so the key governs it too.
- **A census that derived no room says why.** `RoomCensus.not_derived` carries the reason —
  `no readable pipeline: …`, naming a `Jenkinsfile` or another pipeline from `UNREAD_PIPELINES`
  when one is there — and every surface prints `rooms: not derived — <reason>` instead of a
  count of zero.

A GitLab room carries an `image` dimension no run can describe, so it is never entered from a
host: a run on the host is not a run in the image. What the GitLab reader does not follow —
`include:`, `extends:`, `parallel: matrix` — is an unresolved entry, and a job with no `image:`
anywhere is unresolved rather than a room with nothing to compare.

**A floor is not a set.** `requires-python = ">=3.10"` counted upward would need a hardcoded
newest Python, so a project with a floor and no classifiers gets an unresolved entry rather than
an enumerated set that quietly ages.

**The packaging metadata is read without a TOML parser.** `tomllib` is 3.11+ and `tomli` is not a
runtime dependency, so a parse would answer differently on 3.10 than on 3.13 — a room-dependent
answer from the component whose subject is rooms. `scanner/project_facts.py` states the same
reasoning for the project version.

## One rule decides whether a run entered a leg

A run **enters** a declared leg only when every dimension of that leg is comparable and equal.
Every other outcome is *not entered*, with the dimension that decided it named:

- the runner label names another platform — `ubuntu-latest` is Linux and this run is Darwin;
- the leg names another interpreter;
- the leg's locale names another character encoding, or names one that did not apply here;
- the leg carries a dimension this run cannot describe at all;
- the leg installs optional extras this run has not, or this run has extras the leg does not;
- the runner label names no platform at all, such as a self-hosted job's label list.

The direction is deliberate. A comparison that cannot be made must never resolve to a match,
because a match manufactures coverage nobody has. The runner-label vocabulary
(`ubuntu` → Linux, `macos` → Darwin, `windows` → Windows) is a translation between names, not a
room list: a label outside it is reported as unresolved.

## The extras dimension

BDL-UX #236. Measured on this repository at `6c4d0a9`, in one clean room, over one code base at
one commit: `mypy src/` reports **0 errors under `.[all,dev]` and 82 under `.[dev]`**, and
under the second **the whole `tui` suite leaves the run** — three of its four modules skip and
the fourth stops the collection with an error. Nothing about the code differs between those two runs. The
environment does, and until this dimension existed no report said so — so two agents following
one convention returned different verdicts and neither was wrong.

Both sides are derived, and neither is a list this component owns.

- **What this run has** comes from the analysed project's own distribution as the running
  interpreter holds it: `Provides-Extra` names the extras, the `extra == "…"` markers on
  `Requires-Dist` name what each one needs, and an extra is *installed* when every distribution
  it needs is present. The project is read from `pyproject.toml`'s `name`, not assumed to be
  Beadloom, because under `uv tool install beadloom` those are different distributions.
- **What a leg installs** comes from the install step its job declares — `uv sync --extra …`,
  `--all-extras`, or a `pip install` of a local path with a bracket.

**The comparison is on what an environment SATISFIES, not on what somebody typed.** A leg
installing `dev,languages,tui,watch,graphql` also satisfies `all`, because `all`'s requirements
are the union of those five. Comparing the typed lists would report two identical environments
as two different rooms.

Three answers, never two. When the interpreter holds no distribution of that name, or the
packaging names none, the census carries **no `extras` dimension at all** and reports the reason
under Unresolved. A value spelling `unknown` would compare unequal to every leg and read as a
difference in the environment, when what happened is that nothing looked.

The current room's extras are computed from the project the census is taken over, so a bare
`current_room()` — the mutation score's room line, for one — carries no extras dimension.

**The same derivation answers about another environment.** `installed_extras(project_root,
search_path=...)` reads a named `site-packages` rather than this process's. Installed metadata
is files on disk, so it is read without importing anything that environment holds, and the
distribution name is matched canonically here rather than handed to the finder, whose own name
matching is not the same across every interpreter this project declares. A clean room builds an
interpreter of its own (BDL-UX #256), and recording this process's extras onto that room's
record would state the extras of an environment no verdict was taken in.

**And the typed names are a second, different answer.** `typed_extras_of_job(job)` returns what
a leg's install step NAMES, before the satisfied set is computed from it, and
`leg_installs(project_root)` is that read over every job of the pipeline files `pipeline_sources`
returns — the ones `rooms.pipelines` names, or every one present — so a room in a GitLab
monorepo finds the job that installs its project (BDL-083 S2b, BDL-UX #333). The census needs
the satisfied set so two identical environments are not reported as two rooms; a room BUILDER
needs the typed names, because an install command takes names and not a satisfied set — and it
cannot use the satisfied set at all for a project whose distribution the running interpreter
does not hold, which is the ordinary case. `declared_extra_names(project_root)` enumerates what
a leg spelling `--all-extras` names and does not list, read out of
`[project.optional-dependencies]` without a TOML parser for the reason above, and therefore a
lower bound rather than the whole of what a project declares.

## The locale dimension

BDL-UX #248 and #249. This project has been bitten by its `tests-locale` leg three times —
BDL-061 S2, PR #61 and PR #62 — and each time the reproduction was possible on a developer
machine and was not made, or was made in the wrong room. Until this dimension existed the census
could not help: it derived the platform and the interpreter and no locale, so `beadloom rooms`
answered "this run cannot describe the dimension `locale`" while the process genuinely was
running under an ASCII codec.

**The dimension is the codec, never the name.** `current_room()` derives
`codecs.lookup(locale.getpreferredencoding(False)).name` — the same two calls `ci.yml`'s own
anti-vacuity step makes, so the product and the pipeline answer one question the same way. A
leg's declared name is resolved the same way `ci.yml` resolves it: the codeset after the first
dot, with `C` and `POSIX` defined by POSIX over the portable character set and therefore ASCII.

**A room that silently becomes a different room is a phantom room.** Measured on macOS, Apple
silicon, under the interpreter this project is developed on, with `PYTHONUTF8=0` and
`PYTHONCOERCECLOCALE=0` — the two knobs the leg itself sets. The build numbers are deliberately
not quoted, for the reason the last section of this document states about `docs audit`:

| `LC_ALL` | preferred encoding | what it is |
|----------|--------------------|------------|
| `en_US.ISO-8859-1` | `ascii` | the name `ci.yml` publishes; macOS has no locale by it |
| `en_US.ISO8859-1` | `iso8859-1` | the same room, under the spelling that platform has |
| `C` | `ascii` | the other declared leg |

So a developer reproducing the 8-bit leg with the name CI publishes runs the `C` room a second
time and reports it as the other one. `ci.yml` already guards its own legs against this with an
anti-vacuity step; nothing guarded the reproduction, and reproduction is where this census claims
its value. The room now carries a second dimension, `locale_asked`, **only** when the locale the
environment asked for is not the one in force — its presence is itself the finding — and the room
line every verdict prints reads
`locale ascii (asked for en_US.ISO-8859-1, which did not apply here)`.

**A leg whose locale names no character encoding is unresolved rather than compared.**
`locale: [en_US]` declares a language and a territory and nothing about encoding, so the codec its
runs are taken under is declared nowhere this report can read.

**Nothing is normalised beyond what `codecs` itself does.** `locale -a` on glibc spells the same
codeset `en_US.iso88591`, which `codecs.lookup` refuses; guessing a normalisation would make this
component the owner of a spelling rule, and a spelling is what it is here to stop comparing. So
the report states what the name resolved to and does not offer a candidate name.

**The one CI dimension a developer machine can genuinely enter.** `tests/support/room_simulation.py`
fabricates the platform and the interpreter and carries the locale through unchanged, because a
laptop cannot be Ubuntu and can be under the leg's locale. `LC_ALL=C PYTHONUTF8=0
PYTHONCOERCECLOCALE=0` plus the simulation enters `tests-locale (C)` for real, and
`tests/self_check/process/test_room_locale.py::TestTheLegIsEnterableFromADeveloperMachine`
asserts both arms of it.
The filesystem half of the dimension stays CI-only: CPython forces a UTF-8 filesystem encoding on
macOS, so a defect in filename decoding is still invisible there.

## The unresolved population is part of the answer

A derivation that omits what it could not parse hands back a clean list, and a clean list is
trusted and stopped at. `UnresolvedRoom` carries the declaration and the reason: a workflow that
does not parse, a job with no `runs-on`, a `runs-on` expression over an input, a matrix using
`include` or `exclude` (which this report does not expand), and a matrix version left unquoted in
YAML, where `python-version: [3.10]` reaches the reader as the number `3.1`.

Three of them are about extras: a job that installs the project through a **local composite
action**, whose environment is declared somewhere this report does not follow; a job installing
an extra the **packaging does not declare**; and an extra whose requirements carry a **marker
beyond `extra ==`**, so whether this environment installed it cannot be decided from what is
present. A job that installs nothing runs no verdict and declares no environment, so it is not
reported as an absence.

## The instrument a verdict was measured by

The room names the machine a verdict was taken on; `instrument.py` names the beadloom that took
it, as `beadloom <version> from <import path>` (BDL-UX #374, `beadloom-ub74`). Measured on this
repository on 2026-10-21: a `uv tool install` of the released version put `~/.local/bin/beadloom`
ahead of `.venv/bin` on PATH, and for an hour every plain `beadloom` call measured the branch's
tree and index with the released code. Both copies reported one version, so only the import path
could tell them apart, and no verdict printed either.

- `running_instrument()` is the beadloom this process runs: `beadloom.__version__` and the
  resolved directory of the imported package.
- `measure_instrument(project_root)` adds the comparison. The project's own environment is
  `.venv` beside the project root. When it holds a `beadloom` (`bin/beadloom`, or
  `Scripts/beadloom.exe`), its interpreter is run as `python -I -c` with a probe that asks
  `importlib.util.find_spec("beadloom")` where the package would be imported from, without
  importing it. A different directory, or an answer that cannot be read, is an
  `OtherInstrument` on `Instrument.mismatch`.
- The probe is skipped when `sys.prefix` is that environment, which is the case of
  `uv run beadloom` and `.venv/bin/beadloom`; otherwise it costs one interpreter start, 25 ms
  measured on this repository's environment.
- `Instrument.measured(verdict)` appends `; measured by <instrument>` to a verdict line, its
  closing period dropped. `Instrument.payload()` is the JSON shape every verdict carries under
  `instrument`: `version`, `path`, and `mismatch`, which is `null` or
  `{executable, path, reason}`.
- `Instrument.mismatch_line` is the one line a command prints on stderr before its verdict when
  the project's environment resolves another beadloom. It moves no exit code: whether a mismatch
  should block is the owner's decision, and it was not taken here.

Not covered: an environment outside `.venv` (`UV_PROJECT_ENVIRONMENT`, a conda prefix) and the
beadloom a lockfile pins but no environment holds yet. The comparison reads what is installed,
because an installed copy is the one a call would run.

## Where a room is reported

```bash
beadloom rooms                            # the census, in full
beadloom rooms --json                     # the same facts for a monitor
beadloom rooms --dimension python         # one axis, one value per line
beadloom rooms --dimension extras         # the environments this project's legs declare
beadloom rooms --dimension locale         # the locales this project's legs declare
beadloom ci                               # the verdict, with the room beside it
```

`beadloom ci` prints the room under its verdict in all three formats, and names the instrument
inside the verdict line (`PASS — measured by <instrument> — gate clean`), in a `::notice::` of the
github format and under `instrument` in the JSON. The MCP `complete_bead`
tool carries it on the verdict a bead is closed on. `beadloom mutation` names the same room beside
its score through `describe_room`, which composes it here so both surfaces print one sentence.

`--dimension` exits **2** when no declared room carries the axis, naming the axes that exist. An
empty answer would read as "this project has no such axis", which is the clean list an agent
trusts and stops at.

`rooms --json` and `ci --format json` carry `not_derived` beside the census: `null` when a room
was derived, the reason otherwise (BDL-083 S2a). `--dimension` on a census that derived no room
exits 2 with the reason.

`WORKFLOW_DIR`, `load_jobs(path)` and `pipeline_sources(project_root)` are public rather than
private (BDL-068 S6, BDL-083 S2a). Since S2F1 the first and the last live in `pipeline_sources.py`
and `rooms` imports them, so `rooms.WORKFLOW_DIR` and `rooms.pipeline_sources` still resolve:
`gate-coverage`
reads the same workflow declaration for a different question — which verifications a gate run did
not perform — and one reader means one wording for "this workflow could not be parsed" instead of
two that can drift apart.

## Measured on this repository

Taken on 2026-09-08 on macOS, Apple silicon, under the interpreter this project is developed
on: 21 declared rooms across four workflow files, **0 entered** by a local run, four supported
interpreters each with a leg, and two unresolved jobs — the self-hosted `ai-techwriter` runner,
whose label list names no platform this report knows, and the `gate` job, which installs through
a local composite action.

The extras axis reports **four** distinct environments across those legs, and the local run
matched exactly one of them: this development environment carries `mutation`, which only
`mutation.yml` installs, so it differs from every `tests` leg by an extra nothing previously
named. That is the dimension doing its job on the machine that added it.

The room string itself is not quoted here. `docs audit` reads a version-like number beside the
word Python as a claim about the package version, and a document repeating one room's
interpreter build would go stale in a way that says nothing about this component. Run
`beadloom rooms` for the current answer.
