# Flow Guards

The named-guard primitive the enforced agentic flow binds to.

**Source:** `src/beadloom/application/guards/`

---

## Specification

### Purpose

A guard answers one process question about one situation — "is this edit covered
by a claimed work item?", "is this happening off the protected trunk?" — and
returns a verdict a harness can act on without parsing anything. The primitive
exists so that the flow's rules stop being prose a model may ignore: the
condition is declared in `.beadloom/flow.yml`, evaluated by Beadloom, and bound
to a tool by an adapter that contains no logic of its own.

### Verdict

`evaluate_guard(name, *, project_root, context, probes, config)` returns a
`GuardVerdict`:

| Field | Meaning |
|---|---|
| `guard` | the registered guard name |
| `outcome` | `pass` / `warn` / `block` / `skip` / `error` / `unresolved` |
| `why` | what was observed — never a restatement of the outcome |
| `not_covered` | what this evaluation did **not** verify |
| `remediation` | the command that resolves a `warn` / `block` |
| `context` | the evaluation context echoed back |

The [CLI exit table](../../../../services/cli.md#beadloom-guard) applies to
standalone guard calls and existing hook integrations. A shell receives
`0` for `pass` or `skip`, `1` for `warn`, `2` for `block` or `error` and
`3` for `unresolved`. The hook receives `1` for `unresolved` so it can
allow an edit that repairs the guard. A managed transition still needs
all mandatory controls to be verifiable.

**Two outcomes mean "the guard did not answer", and the difference between them
is what it could not answer about.** That one question decides whether an edit
stops, and it is not how severe the failure looks.

- **About this EDIT** — a hook payload that cannot be decoded or parsed, a target
  whose shape the guard refuses to resolve. The guard ran and has a real answer:
  it does not know which file is being written. That is an `error` verdict at
  exit `2`. It stops this edit and stops nothing else — a different target clears
  it, and no repair anywhere is waiting on it.
- **About ITSELF** — its own code will not import, its `guards:` block will not
  parse, an exclusion carries no reason, a guard name is not registered, the
  command line could not be used, no project could be located, the evaluation
  crashed, exited or was interrupted. The guard has no answer about anything.
  That is an `unresolved` verdict: it **warns and permits**, at `1` under a
  harness and `3` from a shell.

An absent `.beadloom/flow.yml` selects the shipped guard defaults.
If the [flow reader](../../../onboarding/features/flow-config/SPEC.md#reading-the-shared-file)
cannot decode or parse the file, `load_guards_config` raises
`GuardConfigError` with the safe location and reason. The operator can
run `beadloom config-check` to identify the blocking input. This
diagnostic does not grant a managed transition or enable earlier writers.

**Why the second class permits (BDL-UX #254).** Every inability in it is repaired
by a **file write**, and the guard is bound to every tool that makes one —
`Bash` included since BDL-UX #170 was closed. Measured live in BDL-068 S5: a
`git mv` left `services/bd_seam` a package with no `__init__.py`,
`services/guard_probes.py:79` imports it to reach the tracker, so every guard
raised `ImportError` and answered `error` at `2`. Two independent sessions found
`Bash`, `Write` and `Edit` all blocked and only `Read` outside the surface, and a
read repairs nothing. The remediation printed on every attempt read "fix the
reported error, then re-run" — the write the same verdict had just disabled. The
owner cleared it by typing a heredoc in a shell outside the session, because
nothing inside one could. A gate that blocks on its own inability is not strict,
it is unavailable.

**The surface is not narrowed, and that is the point.** Widening the matcher to
include `Bash` closed a real coverage hole — before it, a shell write slipped
past the guard, which is the whole of BDL-UX #170. Closing it removed the last
exit, and the cost of that is worth stating rather than treating the improvement
as regrettable. What moved is the verdict on inability, never the coverage.

**Permitting is not passing.** `unresolved` has its own outcome name, its own
line on stderr carrying `PERMITTED_UNGUARDED` — "this edit was NOT checked and
was allowed through" — its own firing record, and it does not clear `never-fired`
in `--liveness`. A guard that keeps failing to run keeps reading as a dead gate.
`1` from an escaping exception, which is what BDL-061.27 (F2) closed, and `1`
from an `unresolved` verdict are not the same answer: one was a traceback nobody
recorded, the other names itself in three places.

**Which caller gets `3` (BDL-061.33, revised by BDL-UX #254).** The code for this
class has moved twice, and both moves are measurements rather than positions.

1. It was `3` unconditionally. The adapter this project emits binds to a harness
   that stops the tool call on exit `2` and on nothing else, so `3` was loud on
   stderr and let the edit through. Measured through the real binary, five cases
   answered at `3`: an unregistered guard name, a `guards:` block that will not
   parse, `--liveness` given a name, a malformed `--context` pair, and an
   unsupported `--hook` harness. The second is the one an adopter meets, because
   `.beadloom/flow.yml` is the one file of this feature edited by hand: a mistyped
   line there disabled every bound guard while each invocation printed that it
   could not answer. That is fail-open, and BDL-061.33 sent the class to `2`.
2. `2` made the repair unreachable, measured above. The class is now `unresolved`
   at **`1` under `--hook` and `3` from a shell**.

What made `3` fail-open was never the permission — it was the silence. `3` said
"I could not answer" in a vocabulary the harness had no entry for, so an adopter
saw a green session. The verdict is now named, printed and recorded, so the same
permission is answerable.

The split by caller keeps both true things:

- the distinction `3` draws — a guard that could not run against a guard that
  fired — survives for the caller it means something to, and stays out of Click's
  `2`;
- nothing that cannot answer reaches a harness with a code that harness ignores.

Mapping the whole class to one code was the other candidate. It is simpler, but
it spends the distinction on a caller that has a use for it. Having the *emitted
script* map instead was the third: it puts logic in an adapter, which is the one
thing this feature forbids, and every future harness would re-implement it — the
same fail-open, one tool later. The adapter already declares its harness; that
declaration selects the mapping, and the mapping stays in Beadloom where it is
tested.

A harness whose name Beadloom cannot translate is `unresolved` too: an
unsupported `--hook` is a defect in the binding itself, and the repair is an edit
to the binding, which a block forbids. The limit is stated because it is real —
Beadloom cannot learn the exit vocabulary of a tool it does not support, so it
cannot know that such a tool carries on past `1` either. What it knows is that
every harness it does support does, and that a code which stops work makes the
defect unrepairable in every harness at all.

This is not a green project turning red on upgrade. A project whose `flow.yml`
parses sees no change at all; a project whose `flow.yml` does not parse had no
enforcement to lose. There is deliberately **no per-harness table**: every
harness Beadloom supports blocks on `2` and carries on past `1`, and a one-entry
table with a default reads as a capability that exists. The day a harness
disagrees, its non-blocking code becomes an entry beside its payload translator.

### Configuration

```yaml
guards:
  bead-claimed:
    strictness: { default: warn, epic: block, chore: off }
    exclusions:
      - path: "scripts/**"
        reason: "operational scripts are not bead-scoped"
        until: "BDL-0xx introduces a scripts node"
```

Strictness is resolved per work kind (`--context work_kind=epic`), falling back
to `default` and then to `warn`. Exclusion patterns follow POSIX glob semantics
where `**` crosses directories and `*` does not, so `src/*.py` cannot silently
exempt a subtree.

**A key this loader does not read is a configuration error** — `strictness`,
`exclusions` and `options` in a guard body, `path`, `reason` and `until` in an
exclusion entry, and nothing else (BDL-061.34). Unknown guard *names* and unknown
strictness *values* were already errors for one reason: a gate must not be
switched off by a spelling. An unknown *key* was the hole in that reasoning, and
it is not symmetric. `exclude:` for `exclusions:` parses to zero exclusions, so
the guard over-guards — the safe direction. `option:` for `options:` drops the
declared `trunk`, and `working-branch` then compares against the shipped default
`main`: measured through the real binary on a project whose trunk is `develop`,
an edit made directly **on `develop`** answered `PASS — on working branch
'develop' (trunk is 'main')` at exit `0`, which is the one situation that guard
exists to catch.

It is an error rather than a warning because the mitigation that exists — the
verdict names the trunk it compared against — travels on the stream and the exit
code a hook harness discards: a `pass` at `0` is shown to nobody, so in the case
that matters the evidence is never read. It costs no adopter a green build: a
block using only keys the loader reads is unaffected, `flow.yml` files with no
`guards:` block are unaffected, and the feature is unreleased, so no published
project has such a block at all. The same rule after release would be a breaking
change and would need the `warn` route instead.

An absent `guards:` block is not an error: every registered guard runs at the
shipped default (`warn`), so upgrading Beadloom adds warnings that name what
they did not check — never a new red build.

**There is no `on:` key, and event routing is not Beadloom's today.** Which tool
invocations count as an edit is decided entirely by the harness adapter — in
Claude Code, the `Edit|Write|MultiEdit|NotebookEdit|Bash` matcher in
`.claude/settings.json` —
and which guards run is one settings entry per guard name. Beadloom is told
"evaluate this guard for this context"; it is not told, and does not decide, what
happened. An `on:` key was shipped in the S1 schema and read by no code path, so
it was deleted rather than quoted: a documented key with no consumer teaches an
incantation that has never done anything. It returns, wired to a selector, in S3
when composition and adapters are reworked.

### The enforcement surface

A guard answers about the events the harness sends it, so what the harness never
sends is what the guard never guards. The emitted adapter is registered on
`PreToolUse` with the matcher `Edit|Write|MultiEdit|NotebookEdit|Bash`, one entry
per guard name.

`Bash` was absent until BDL-068 S4, and its absence is BDL-UX #170. A file edited
through the shell — `sed -i`, a heredoc, `python3 - <<EOF` — matched nothing in
the list, so no guard was asked about it, no verdict existed and no firing was
recorded. It was found by dogfooding S1 on this repository, where a session
working under an instruction to prefer `Bash` for edits left a whole class of
writes to this very tree unguarded, and `--liveness` could not tell that session
apart from a compliant one: the report is computed from the firing record, the
configuration and the project's files, and an edit nobody was asked about leaves
nothing in any of the three.

Three things close it, and only the third generalises past this one matcher.

**A shell command's write set is a lower bound, never a set.**
`shell_targets.read_shell_command` reads the targets a declared set of write
shapes names — a `>`/`>>`/`>|` redirection, `tee`, `touch`, `truncate`, `sed -i`,
the destination of `cp`/`mv`/`install`/`ln`, and `dd of=` — over a `shlex`
tokenization, so `>f`, `> f` and `1> f` are one shape rather than three
spellings. What `sh -c "$CMD"` or an interpreter reading a heredoc writes is not
derivable, and the module says so rather than reporting an empty set.

**A shell command line is reduced before it is stored, and the line is not stored.**
`hook_payload.shell_command_context` is the one door a model-supplied command line
goes through — from the harness payload and from `--context command=...` alike — and
what comes out is the three facts the guard reasons about: `command_name` (the
program, with any leading `VAR=value` dropped), `command_writes` (the derived
targets) and `command_unreadable` (why a line could not be tokenized). The context is
echoed into the verdict and appended to the firing record, so a key admitted here is a
value written to a plaintext file inside the project directory.

Until `beadloom-0mdo.43` the line was stored verbatim, bounded only at 2 000
characters. Widening the binding to `Bash` had changed what the record HOLDS and not
only how often it is written, and nothing said so: `COMMAND_LIMIT`'s comment argued
about verdict quality where the question was disclosure, this document described a
record of paths, and the shipped `.gitignore` entry told every adopter that "a team
that wants the audit trail deletes this line, once". Measured on this repository's own
record: one rotated generation held 1 927 command lines in 1 999 firings, 2.0 MB of
one machine's shell history; the same firings replayed through the reduction are 557
bytes a record rather than 1 007, and 370 of them still name a write target.

Reduction rather than redaction, and the choice is stated because either is defensible.
Masking `KEY=value` and `--header`-shaped operands is a denylist, and a denylist is the
spellings somebody thought of — the next credential is a positional argument, a heredoc
body, or a flag nobody enumerated. Keeping only the derived facts decides what is kept,
so an unanticipated spelling is outside it by construction. The cost: a human reading a
firing sees which program ran, not how it was invoked. Nothing in Beadloom read the
rest — `read_shell_command` was the line's only consumer.

**It does not reach a record already written.** Lines appended before the change keep
their command lines until the cap rotates them out and a second rollover replaces the
archive; nothing rewrites them, because a check that edits its own evidence is what
this feature refuses to be. A project that wants them gone deletes
`guard-firings.jsonl` and `guard-firings.1.jsonl`, losing the carried counts with them.

**A shell edit therefore resolves to `PathScope.UNDETERMINED`.** `relative` stays
`None`, which is what makes `GuardSpec.exclusion_for` return nothing, so a
derived target never grants an exemption: `sed -i docs/a.md && python3
write_src.py` names one write this project can see and performs one it cannot,
and an exclusion applied to the visible half would exempt the invisible one. The
derived targets travel in `not_covered` instead, together with the statement that
the rest was not derived. Widening the matcher without this would have made the
false green *wider*, because more events would then report `pass` on a target
nobody resolved.

**`--liveness` reports the surface, not only the firings.** `surface.py` derives
three facts and compares them: the matchers registered under the hook event, read
back out of `.claude/settings.json` rather than out of `EDIT_MATCHER`, because
the file on disk is what the harness obeys; the tool population, read out of the
`tools:` line of every emitted role adapter, so a tool granted to a role later
enters the report with no edit to the code; and which of those tools write, which
is the one thing the module declares. A tool the declaration does not classify is
reported as **unclassified**, never counted as a non-writer — a closed-world
table would reproduce #170 exactly one tool later. A source that could not be
read is reported as **unresolved** and suppresses the coverage fraction outright:
"100% of the zero tools I found" is the most confident way to state the failure
this section is about.

**Three states, because an empty population is not an unreadable one.** The
report above got the unreadable case right and printed the empty one as `0 of 0
write path(s) bound` — the same false green one step later, in the instrument
built to report that class (BDL-UX #239). Role adapters that exist and grant no
write path are reached without doing anything wrong: a `tools:` grant written as
a YAML block sequence, which this reader takes only in the comma form; a role
file with no front matter; a project emitting read-only roles. So
`BindingSurface.describe` prints `NOT CHECKED`, `NOTHING TO CHECK` or a fraction,
in the vocabulary `typed_surface.SurfacePartition` established for the identical
distinction, and `covered` is `None` in both of the first two — `0 of 0` is not a
fraction, it is the absence of a denominator. `unresolved` and
`nothing_to_check` are what tell the two apart, in the text report and in
`--liveness --json` alike.

**And the report names the question it answered.** This one is about the
artifacts ON DISK, and a `read from:` line says so on every run. The neighbouring
question — does the COMPOSITION Beadloom would write carry the thing? — is
answered by `role_duties.duty_report` behind `config-check`. Both instruments
landed in one wave of BDL-068 S4 answering "does a declared thing reach the role
that must carry it?" of two different corpora, and neither said which, so on a
project holding no role file one reported a duty delivered to five roles while
the other reported the artifacts missing (BDL-UX #241). The divergence is kept —
both questions are legitimate — and each report now states its own.

**What none of that closes.** `scaffold_guard_hooks` merges on the command
string, so a project scaffolded before this release keeps its narrower matcher
across the upgrade — re-running the scaffolder adds nothing, because the command
it would add is already registered. That is deliberate: the module does not
rewrite an adopter's settings, and it is why the surface is derived from the file
on disk. A stale matcher is a reported gap on the next `--liveness` rather than a
silence, which is the whole difference this section is about.

Making Beadloom own an event vocabulary, so the adapter forwards *what happened*
instead of *which guard to run*, remains S3's work — the same gap the review
recorded as M3, seen from the other end.

**The surface has only ever been exercised on a POSIX harness**, and that is the
same class of unknown one axis further out. The adapter, the matcher and every
firing recorded to date come from macOS and Linux sessions; the path rules below
answer for a Windows harness and no harness on that platform has ever produced
one of these events. A `windows-latest` leg was built for exactly this in
BDL-061.39 and withdrawn on cost by the owner in `beadloom-mr2l.64`, so the gap
is now permanent by decision rather than pending — see *Windows: unverified by
decision* below, which states what is derived, what is measured by proxy and what
nobody will look at.

### The project a guard answers about

With no `--project`, the project root is the **nearest directory at or above the
working directory that contains `.beadloom/`**. With `--project`, that directory
is the root and no search happens — and it must carry the marker itself.

This is a decision with a live alternative, so both sides are stated. Until
BDL-061.29 the root was `Path.cwd()`, and the shipped adapter passes no
`--project`, so the root was wherever the harness happened to have chdir'd.
Measured from `<root>/src/beadloom` in a project whose `flow.yml` declares
`block`: the declared strictness was gone (`block`, exit 2 → the shipped default
`warn`, exit 1, non-blocking), every declared exclusion was gone with it, and the
firing was written to a new `src/beadloom/.beadloom/` that `--liveness` at the
real root never reads — the report showed the guard as never having fired *after
a real evaluation had happened*. It also manufactured a second project root
inside the first, so the next invocation from that directory would find the stray
marker and keep using it: self-entrenching, not one-shot.

**Walking up** was chosen over **refusing to run outside a project root**, which
would have been the consistent extension of "narrow the input" one section below.
The trade-off is what each failure costs. Refusing turns an agent that merely
changed directory into an agent that cannot edit anything, for a reason it cannot
fix from inside the harness; and it does not remove the "cannot locate the
project" path, it only makes it the common case. Walking up is also not the kind
of guess this feature removed elsewhere: that was about repairing a
*model-supplied string*, where every normalisation is a bet on what the harness
will write. A directory tree is not model-supplied, `.beadloom/` is evidence
rather than an inference, and there is exactly one nearest ancestor carrying it.

The marker is `.beadloom/` and not `.git/`, because it is the directory the
guard's own configuration and its own record live in — so the directory that
answers "where does this firing belong" is the one that answers "which `flow.yml`
governs this edit". `.git/` nests (submodules, worktrees) and would name a root
Beadloom knows nothing about.

**A guard that cannot locate a project answers `unresolved` and writes nothing.**
It does not create `.beadloom/` where it stands, and it does not create one where
it was pointed: a silent `skip` at exit 0 was the shape of this defect, and
manufacturing the directory was its self-entrenching half. Not finding a project
is an inability about the guard itself and not an answer about the edit — no
configuration says this tree is guarded at all, and the repair (`beadloom init`,
or a `--project` a hook's fixed command line has no way to add) is a write. The
outcome moved from `error` to `unresolved` at BDL-UX #254; the "writes nothing"
half is BDL-061.32's and never moved.

**`--project` must name a directory that carries the marker** (BDL-061.31).
Until then any `is_dir()` was honoured, and that made the flag a second route to
the failure this section exists to close: measured through the real binary,
`--project <an ordinary directory>` found no `flow.yml`, silently traded the
project's declared `block` for the shipped default `warn` — a non-blocking exit
1 — and then created `.beadloom/` there when the firing was written, while the
real project's record stayed empty. A missing path, a file, and a directory
with no `.beadloom/` are now one refusal — "the project could not be located" —
which is also the refusal the discovery path gives, not a separate spelling of
it. This removes the case where Click's own validation exited on the block code
with no verdict at all.

A directory the process **may not read** is that same refusal (BDL-061.32).
`click.Path` defaults `readable=True`, and that check runs in Click, so
`--project <an unreadable directory>` was a usage error at exit 2 with no
verdict, no record, and nothing on stdout for `--json` to parse. The option now
declares `readable=False`, which is not a relaxation: the directory is refused
by the boundary, as a verdict a reader and a harness can both act on, instead of
by the argument parser.

**That refusal now states its cause instead of quoting an exception**
(BDL-061.34). `Path.is_dir()` re-raises `EACCES` rather than answering `False`,
so the unreadable directory reached the boundary's last-resort handler and the
verdict read `the guard could not be evaluated: PermissionError: [Errno 13]
Permission denied: '<dir>/.beadloom'`, with `not_covered` claiming an evaluation
had not completed when none had been attempted. Locating a project is not
evaluating a guard: the refusal is answered where the condition is known — *the
directory `<dir>` could not be read (PermissionError: …), so the guard cannot
tell whether it is a Beadloom project* — and the verdict then carries the
project-location `not_covered` note and the `--project` remediation. The
filesystem's own words are kept as the parenthetical detail, because which layer
spoke is what tells a reader where to look; what is removed is an interpreter
repr standing where a stated cause belongs. Both entry paths are covered — the
declared directory and any directory met while walking up — because fixing this
class in one place and not the other is how it has come back three times.

The cost, stated because it is real: `--project` can no longer point at a
directory before `beadloom init` has run there. That is the intended reading —
there is no `flow.yml` in such a directory to answer from, so any verdict it
produced would be about the shipped defaults rather than about that project.

This sentence — "the guard manufactures no root" — has now been an understated
honesty note three times in this slice, true of the walk and false through the
flag on each of them. It is therefore quantified rather than asserted: the
claim is checked over **every** way a root can be named (discovery from inside a
project, discovery from outside one, and `--project` naming the project, an
ordinary directory, a subdirectory of the project, a missing path, or a file),
and no row may leave a `.beadloom/` behind that did not already exist.

The residual, named: a **nested** `.beadloom/` — a fixture project checked into a
tree — makes the inner directory the root for every invocation beneath it. That
is what a nested project is, and the verdict names the root it used.

### One boundary per invocation

Every invocation of `beadloom guard` — however it arrives, however it fails —
returns through one function, which produces a verdict and, where there is one to
write, a firing record. A failure anywhere inside it, including in argument
parsing and in the stdin read (i.e. before a guard name is even known), becomes a
recorded verdict of "I could not tell" rather than a traceback. New failure modes
will still appear; the requirement is that they appear in `--liveness` instead of
in a traceback.

The boundary exists because the invariant below was, for three fix cycles,
honoured case by case: each entry path decided for itself whether to record, and
each new one was a fresh place to forget — one of the holes was introduced by the
fix that closed the previous one. The CLI now terminates the process in exactly
one place, and the boundary returns in exactly one statement, which is the step
that records.

**Nothing raised inside the boundary leaves it — the last-resort handler is
`BaseException`, and that has a price** (BDL-061.31). `SystemExit` was caught
from the first version, because a lower layer that terminates the process
without a verdict is the shape of every hole this feature closed.
`KeyboardInterrupt` is the other `BaseException` a running guard actually meets,
and it was not caught: measured, an interrupt during an evaluation escaped to
Click, which turned it into exit **1** — the *warn* code the shipped adapter
reads as "carry on" — with no verdict and no record. That is the one combination
this slice exists to prevent, in a different exception class.

What catching it buys is a **verdict and a record** where there was a traceback:
the interrupt becomes a recorded `unresolved` that names itself on stderr, rather
than the silent exit 1 an escaping `KeyboardInterrupt` produced. BDL-061.31 also
made it BLOCK, at exit 2, and stated the cost — an interrupt is the operator's
escape hatch, and turning it into a blocking verdict takes an escape hatch away.
BDL-UX #254 measured what blocking on any inability of the guard's own costs and
moved the whole class, this row with it: an interrupted guard could not evaluate
itself, so it warns and permits. That row was never the expensive half — SIGINT
is delivered to the whole foreground process group, so the harness's own tool
call is interrupted along with the guard and there is usually no edit left to
decide about. The sentence that had to survive did survive: an interrupt is still
not indistinguishable from a passing `warn`, because `unresolved` is its own
outcome, is recorded, and does not clear `never-fired`. `_record`'s handler is as
wide, for the same reason: an interrupt landing on the write is a missing record
either way, and the difference is only whether the reader is told.

**The render step cannot choose the exit code.** Printing the verdict happens
after the boundary has decided and recorded, so it is wrapped: a failure there
is reported on stderr and the process still exits on the verdict's code. This
was previously a claim resting on one round's failure to break it — attacked
with a non-UTF-8 stream, a lone surrogate, a closed `fd 1` and a truncated pipe,
none of which reached a raising case — and a claim nobody could break is not a
guarantee.

**The structural pin is as wide as the invariant it is about.** "An exit added
without a record is a diff that reddens" was pinned as calls *named* `exit` in
*one* module, and that is not the same sentence: measured, `sys.exit(0)` placed
inside the boundary function shipped the entire guard suite and all four pins
green while `beadloom guard ""` exited 0, printed nothing and recorded nothing.
The pin now (a) derives its scope from the package rather than listing modules,
so a new module is covered on the day it is added, (b) recognises terminators by
measured effect — every construct it flags is run in a real subprocess and shown
to end one — rather than by name, and (c) asserts, over a generated matrix run
in a subprocess, that every result carries the witness that the recording step
ran: exactly one of `recorded` / `not_recorded_because` is set on every result
the boundary returns.


**A firing is written when the invocation produced a verdict, a project was
located, and the caller named a registered guard.** The four exceptions are
intrinsic rather than convenient, and each is *reported* on the result (and shown
as `not recorded: <reason>` on stderr, or as `recorded` / `not_recorded_because`
under `--json`) instead of being left to be inferred from a missing line:

| Exception | Why it cannot be otherwise |
|---|---|
| a successful `--liveness` report | it evaluates nothing, so there is no verdict to record, and recording one would inflate the count it prints |
| no project could be located | there is nowhere to write it, and creating a project root is the failure this rule exists to prevent |
| no guard was named | nothing was asked about, so there is nothing to attribute a row to |
| the name is not a registered guard | there is nothing to attribute the row to, and an invented row is a lie in the one report whose product is honesty |

The last two were **one row until BDL-061.34**, and the fold was visible in the
output: `beadloom guard` with no name reported `'(no guard named)' is not a
registered guard`, quoting a placeholder the caller had never typed — and
byte-identical to what `beadloom guard "(no guard named)"`, an invocation that
*did* name a guard, reported. The routing is now on the name the caller supplied
rather than on the verdict's display form, so the two are distinguishable and
neither borrows the other's words.

A fourth case is a failure rather than an exception: if the record cannot be
written (a read-only filesystem, say), the verdict still reaches the reader and
carries the reason the record is missing.

**The hook payload is read as bytes and decoded here, with the error handler
stated** (BDL-061.36). It used to arrive as text from `sys.stdin`, which means it
had already been decoded under whatever error handler the interpreter was
started with — and that is ambient: measured on 3.10.1 and 3.13.7, a UTF-8
locale gives `strict` (an undecodable byte raises, and the refusal below fires),
while `LC_ALL=C` or `PYTHONUTF8=1` turns on UTF-8 Mode and gives
`surrogateescape` (the bytes become lone surrogates, the JSON parses, and the
guard evaluates a file name this process invented). `C` is the default locale of
most container images, so the refusal held in development and not in the common
deployment: the same binary that answered `error` at exit 2 under our locale
answered `warn` at exit 1 under `C`, about a path built from bytes it could not
read. JSON is defined as UTF-8 (RFC 8259 §8.1), so bytes that are not UTF-8 are
not a hook event at all and there is nothing to interpret — the decode is one
call with `errors='strict'` inside the boundary, and the ambient environment no
longer participates in the decision.

Note which layer this is about: a **path** that carries lone surrogates is still
accepted (see the shape below), because on POSIX those denote a real byte
sequence that `os.fsencode` round-trips exactly — the guard and the writer are
then looking at the same file. A **payload** that is not UTF-8 denotes nothing;
the two are different questions and only the second is refused here.

What remains outside the boundary, named rather than implied: an argv **Click
itself** cannot parse — an unknown option — never reaches the callback, so it
exits 2 with Click's usage message and no record. It is fail-closed (the harness
blocks), it fails identically on every invocation, and the reachable cases that
used to hide there (`--project` pointing at a missing directory, and at one this
process may not read) have been moved inside.

**No parameter of the command declares a conversion that can refuse an argv
string** (BDL-061.32) — that is what keeps the paragraph above true as options
are added. A conversion Click can fail is applied *before* the callback, so an
option typed `click.Choice([...])` (the shape `--work-kind` would plausibly
take) would answer a typo with a usage message rather than a verdict. The rule
is therefore quantified over every parameter Click converts on the way in, the
group's options as well as the command's, and is measured through Click's own
parse rather than matched by constructor name — the narrower form of this pin
was blind to `click.Choice`, to `int`, and to the `readable=True` default it
never had to type.

### The path a guard is asked about

`--context KEY=VALUE` is repeatable, and where the same key is supplied more
than once **the last occurrence wins** — the ordinary shell reading of a
repeated scalar flag. It is stated rather than left to be discovered because
"which `path` was the guard actually asked about" is the question every verdict
in this feature is an answer to.

The evaluation context carries `path` from the harness (`tool_input.file_path`),
which means it is model-supplied. It is **resolved** — `..` collapsed and
symlinks followed — against the project root before any exclusion is matched
against it. Unresolved, every exclusion was a skeleton key: with `scripts/**`
declared, `scripts/../src/app.py` matched the pattern and skipped, while the
write landed on `src/app.py` and the printed reason was true about the string and
false about the file.

#### The accepted shape, and what happens outside it

**A well-formed edit target is a string that contains no C0 control character
and no `DEL` (`U+0000`–`U+001F`, `U+007F`), contains no directory separator this
platform does not use, does not begin with `~`, contains no component this
platform's own name layer would rewrite, and can be encoded for this filesystem
(`os.fsencode`); it is judged exactly as supplied, with nothing removed first.**
Anything else is refused, unresolved, with a stated reason. (An absent or empty
target is not a refusal at all: it is "the harness supplied no path", which the
guard states in `not_covered` — "no path supplied" and "a malformed path" are
different facts and the verdict says which one it saw.) Each rule removes a
spelling that means one file to this guard and a different one to whoever
performs the write: a NUL ends the name in the C layer beneath the writer, `~` is
expanded by a shell and not here, and a string the filesystem cannot encode names
nothing at all. Deliberately not part of the shape: a length limit (a long path
resolves to exactly what it says, and the OS enforces its own maximum) and
percent-encoding (nothing here decodes it, so `%2e%2e` names a directory called
`%2e%2e`).

**Two of those clauses are about the platform, and both used to be one
character.** Until `beadloom-mr2l.60` was answered the rule refused a backslash
unconditionally, and said why: it "separates directories on the harness's
platform and is an ordinary file-name character on this one". Both clauses are
true and they describe two different platforms, while the guard runs in the
harness's own process tree, where there is one. The consequence was measured
rather than argued — `paths.py` reads no `sys.platform` and no `os.name`, and the
refusal returns before `os.fsencode` (monkeypatched to raise, and the verdict
still came back), so it was one code path on every operating system: on Windows,
where `os.path.join` produces exactly that spelling, **every** edit target was
`MALFORMED` and every guarded edit an `error` at exit 2, with a remediation
("supply the target as a POSIX path") the harness there cannot carry out.

What the rule is about is the **separator**. A spelling this platform reads as
one names the file the writer will touch; a spelling it does not names a file
whose reading the guard cannot settle, and it refuses rather than choose. So the
refused set is every separator spelling Python's own path modules declare
(`ntpath.sep`, `ntpath.altsep`, `posixpath.sep`) minus this platform's own, taken
from `os.sep` and `os.altsep`. On a POSIX machine that is the same single
character as before, so nothing about this project's own behaviour moves; on
Windows it is nothing, and `src\sub/app.py` — the mixed form a Windows harness
produces when a POSIX-spelled relative path is joined onto a native one — is one
unambiguous path there and is treated as one.

**What the shape gate then owes on Windows, and never asked.** The Win32 name
layer does not merely parse a name, it **rewrites** one: it strips a trailing dot
or a trailing space, and it resolves a reserved device name (`CON`, `PRN`, `AUX`,
`NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`) to a character device in whatever directory
it appears and whatever extension follows — `docs/CON.md` is the console. Each is
exactly the condition this module exists for, the guard recording one file while
the writer touches another or none, and each is a stronger argument for a refusal
than the backslash ever was. Deliberately **not** refused: the characters Win32
forbids outright (`<>:"|?*`). A write to such a name fails, loudly, with nothing
created, so the guard and the writer never end up looking at different files —
and refusing it here would be the guard inventing a naming policy nobody
declared. The boundary is *silent rewriting*, not *illegality*.

**The platform is an argument, which is the only reason any of this is
measured.** `rejection_reason` and `resolve_edit_path` take a `PathFlavour` — the
stdlib's parser for a platform, the separator spellings that platform declares,
and whether its name layer rewrites names — defaulting to the one derived from
`os.sep`. Every rule above is therefore exercised for both platforms on whatever
machine runs the suite, in `tests/unit/application/guards/test_windows_dimension.py` and in
`tests/acceptance/application/flow-guards/guard_path_shape.feature`, and the Windows answers are
measurements rather than predictions. There is no `tests-windows` leg and there
will not be one; what the substitution cannot reach is written down under
*Windows: unverified by decision* below.

The shape is narrow because normalising was tried twice and failed twice, in the
same place both times: the first fix taught the resolver about `..` and opened a
NUL crash, and each new normalisation is another guess about what the harness
will write. Refusing is cheaper to reason about than guessing, and it is the
version that stops generating cases.

**Nothing is stripped before the judgement, and that is a correction.** An
earlier version removed surrounding whitespace as "a transport artifact", and
`str.strip()` removes every character Python calls whitespace — which includes
nine code points (`\t \n \v \f \r` and `U+001C`–`U+001F`) inside the C0 range
this same paragraph refuses. Two sentences of this document disagreed and the
code resolved the disagreement in the accepting direction: measured with
`src/*.py` excluded and strictness `block`, `'src/app.py\n'` reached `skip`,
quoting an exclusion that does not cover the file the writer would create. Every
character the strip removed is a legal file-name character on this platform, so
removing any of them was the same guess the shape exists to stop making. The
cost, named: a target that arrives with a stray trailing newline is refused
rather than evaluated — the over-guarding direction, with a stated reason and a
way out.

A refused path produces an **`error` verdict**, which blocks — never a `skip`
("not applicable", and the edit proceeds), never a `warn` (exit 1, which the
harness reads as non-blocking), and never a traceback. It is decided *after*
`strictness: off`, because an opt-out is a deliberate human decision recorded in
`flow.yml` and an inactive guard never looks at the path, and *before* exclusions,
because matching a pattern against a string the guard has refused to interpret is
the bypass this order removes. The verdict names the offending rule, echoes the
target (escaped and bounded at 120 characters), and states the way out: spell the
path POSIX-style, or set the guard's strictness to `off` if such a name is
legitimate in this project.

What remains outside the shape check, named rather than implied: a bare drive
letter (`C:/Users/...`) is well-formed POSIX and is read as a relative directory
called `C:` **on a POSIX platform** — measured end to end, and it is the
platform that decides it, not a property of this build: the same string is
relative to `PurePosixPath` and absolute to `PureWindowsPath`, so on Windows the
other branch is taken and the documented answer above is not the answer; and a
homoglyph or a Unicode look-alike names a *different* file, which the guard then
reports accurately — the over-guarding direction, and not a bypass.

**A resolution that refuses is a refusal with a reason, on every interpreter**
(BDL-061.36). `Path.resolve()` does not behave the same across the versions this
project supports — measured on real interpreters with `a -> b -> a`: 3.10.1,
3.11.13 and 3.12.12 raise `RuntimeError("Symlink loop from ...")`, while 3.13.7
returns the path unresolved and raises nothing. The handler here caught
`(OSError, ValueError)` under a comment calling the case unreachable, so on three
of the four versions a symlink loop left the guard as a traceback; the suite ran
on the fourth and was green. The handler is now as wide as the sentence it
holds — *no supplied path ends in a traceback* — and catches `Exception`, not a
list of classes that would need extending on the next surprise. It stops short of
`BaseException` deliberately: an interrupt arriving mid-resolution is the process
being stopped, not this path being refused, and it belongs to the invocation
boundary, which says so. The consequence, stated because it is a real difference
between adopters: on an interpreter that raises, an edit through a symlink loop
is an `error` at exit 2 with the cause named; on 3.13 the same edit is evaluated
normally. Both are verdicts.

A path that resolves **outside the project root** is matched against no
exclusion, and the verdict says so in `not_covered`, naming the resolved target.
The guard still runs on its other evidence. An exclusion is written about this
project's tree and cannot speak for anything else, and inheriting a pattern would
give an out-of-project write the same reassuring `skip` as an in-project one.
What is deliberately **not** claimed: no shipped guard decides whether editing
outside the project is acceptable at all.

#### Windows: unverified by decision

**Every statement this document makes about Windows is derived, not observed.**
Nothing in this project has ever executed on a Windows machine, and by an owner
decision taken on 2026-08-24 (`beadloom-mr2l.64`) nothing will: a
`windows-latest` CI leg was built and priced at ~16-28 runner-minutes per pull
request, and — unlike the two locale legs, which finish inside the ubuntu legs'
shadow — it becomes the pipeline's critical path and roughly triples PR-to-merge
latency. Windows is not in this project's target audience. That is a third
state, and it is written here because the other two would both be lies: this is
not *verified*, and it is not *known broken* either.

What **is** measured, without a Windows kernel and on every run of the suite
(`tests/unit/application/guards/test_windows_dimension.py`): `PureWindowsPath` implements Windows
path parsing on every platform, and `pathlib.Path` *is* that class on a real Windows build. So
`os.path.join("src", "app.py")` there is `src\app.py`, which names exactly the file a Windows writer
would touch. Since `beadloom-0mdo.33` the platform is also an **argument** rather than an ambient
fact — a `PathFlavour` carrying that platform's parser, its declared separator spellings and whether
its name layer rewrites names — so every rule of the shape gate is exercised for both platforms on
whatever machine runs the suite: the separator rule in both directions, the trailing dot and space,
all twenty-two reserved device names, the case-insensitivity of that match, and the names that
merely start with a device name and must **not** be refused. `src/` contains no `sys.platform` and
no `os.name` branch anywhere, asserted through the module's syntax tree rather than its text, which
is what keeps the flavour a value the suite can substitute rather than a branch only a Windows
runner could enter.

**What this replaced, recorded because the defect is more instructive than the
fix.** Until that bead the gate refused every backslash unconditionally, so on a
Windows harness every edit target was `MALFORMED` and every guarded edit an
`error` at exit 2 — fail-closed, so not a bypass, and unusable there all the
same, with a remediation ("supply the target as a POSIX path") the harness cannot
carry out. It shipped for a release because the rule was decidable by reading and
nobody read it: a check whose stated reason is false on the one platform where it
bites teaches its readers to stop reading reasons.

What is **not** measured and now will not be: everything that needs the operating
system rather than the path parser. `Path.resolve` over real Windows links and
junctions; the filesystem's own case-folding (a property of the volume);
`os.fsencode`'s codec; whether a Windows harness in fact hands the hook a
backslashed `tool_input.file_path`; whether the Win32 layer strips a trailing dot
and space in exactly the way the rule above assumes, and whether a write to
`CON.md` reaches the console on that machine as documented rather than failing.
One more, added with the flavour and belonging to it: a target the gate
**refuses** is settled anywhere, because the refusal is lexical and returns before
anything touches the filesystem, but a target it **accepts** under the Windows
flavour is then resolved by whatever kernel is running — so `resolve_edit_path`'s
answer for an accepted Windows spelling is measured only as far as the parse.
No mark in the suite pins any of it: a strict `xfail` that no runner can ever flip
is a pin nobody can close, which reads like a tracked question and is not one, so
the residue is written down here instead.

### Shipped guards

| Guard | Guards that… | Skips when |
|---|---|---|
| `bead-claimed` | an edit happens under a claimed work item | the tracker is unavailable |
| `working-branch` | work happens off the protected trunk (`options.trunk`, default `main`) | no branch is checked out |

### Liveness

Every CLI evaluation appends one line to `.beadloom/guard-firings.jsonl`.
`beadloom guard --liveness` reports, per guard, its effective strictness, how
often it fired, its last outcome, and four ways a gate stops protecting
anything — a gate that cannot demonstrate it ran is treated as not having run.

A line holds the verdict and the evaluation context: for a file edit the path the
harness named, for a shell edit the program and the derived write targets, never the
command line — see the reduction above.

The record is **gitignored by default** (BDL-061.35): it is machine-local and
append-only, so committing it makes every guarded edit a working-tree change and
every branch a conflict on the same last line. It is evidence, and a team may
reasonably want that evidence committed — so the default is overridable, by
deleting the line from the ignore block Beadloom wrote once and never rewrites.
Ignoring a file settles nothing about its size, and until BDL-061.56 nothing did:
the record grew without bound and `--liveness` parsed it whole on every run.

**The record is bounded by FIRINGS, and rotation loses no count.** The active
file rolls over at `ACTIVE_FIRINGS_CAP` (2000) records into
`guard-firings.1.jsonl`, so the parse is bounded and the disk cost is bounded at
twice the cap. What is bounded is the number of records rather than bytes or
age: a byte cap truncates mid-record, and an age cap loses "how often" on a
long-lived project and makes a quiet month read like a dead guard.

Nothing `--liveness` reads is lost. The firings that leave the active file are
folded into a carried summary that keeps, per guard, the count, how many of
those reached a verdict, and the first and last moment and outcome — so
`fired_count`, `never-fired` and the last outcome are the same numbers after a
rotation as before it. What rotation costs is per-firing `why` text older than
one generation: the detail stays readable in `guard-firings.1.jsonl` until the
next rollover replaces it, and after that only the counts remain. A row whose
count rests on a summary rather than on readable lines says so —
`carried_count`, printed as `N carried from rotated records`.

| Flag | Means | Computed from |
|---|---|---|
| `never-fired` | no firing that reached a verdict (an `error` or `unresolved` record does not count) | the firing record |
| `excluded-everywhere` | every strictness is `off`, or nothing escapes the exclusions | the configuration alone |
| `matches no file in the project: '<pattern>'` | a declared exclusion matches nothing that exists right now | the project's files |
| `exit condition has passed: '<pattern>'` | a declared exclusion's `until:` names a date that is behind us | the configuration alone |

The two exclusion flags answer different questions and neither pretends to
answer the other. `excluded-everywhere` asks whether the **exclusion list**
covers everything, by matching it against a fixed representative set of paths
rather than comparing spellings to a list of known catch-alls — the spelling
comparison was wrong in both directions, missing `**/**` and calling `*` a
catch-all though `*` does not cross directories. It is asked of the list and not
of one pattern at a time because `*` and `*/**` are each narrow and together
exempt every path there is. Because it reads the patterns only, it does **not**
report `src/**` in a project whose code is entirely under `src/`; the report
could walk the tree to answer that, and does not, for a measured reason —
declaring an exclusion requires a `.beadloom/flow.yml`, which no realistic
exclusion covers, so a whole-tree flag computed from real files would be `False`
in every project that has one.

`never-fired` counts only firings that reached a verdict. An `error` or an
`unresolved` is recorded and shown as the last outcome, so a broken guard is
visible, but neither clears the flag: a gate that has run three times and
answered none of them is not a live gate. `unresolved` matters here more than
`error` does, because it is the outcome that PERMITS the edit — if it cleared
this flag, a guard nothing can run would read as a live one, which is the exact
silence this report exists to break. The two outcomes are separated by one
predicate, `is_unanswered`, rather than by two comparisons in two modules: an
outcome added to the liveness rule and not to the rotation summary is how a
guard that never answered starts reading as one that did.

`exit condition has passed` is the half a tree cannot answer (BDL-061.49). An
`until:` that LEADS with an ISO date (`2026-09-01`, optionally followed by the
prose that explains it) is a deadline and is parsed by
`beadloom.graph.rules.exit_condition_deadline` — the same function the
`forbid_import` exemptions of `rules.yml` use, because the two surfaces make the
identical promise and restating it here is how they would come to mean different
things. Anything else names an EVENT (`BDL-0xx introduces a scripts node`), which
stays legal and is reported as prose rather than quietly treated as satisfied:
what retires a real exclusion is usually a landed change, not a day. A passed
deadline is REPORTED, never enforced — the exclusion keeps applying, because a
guard that starts blocking with no commit behind it is a worse failure than the
silence being fixed. It is said in two places: on the row in `--liveness`, and in
the `skip` reason itself (`… (until 2024-01-01 — EXPIRED)`), because the reader
who most needs it is the one being told their edit was let through.

`matches no file in the project` is the project-dependent half: a typo'd
`scrpits/**` exempts nothing, which is the safe direction but was silent until
someone reread `flow.yml`. It is a statement about the tree **right now**, not a
claim that the pattern can never match; a directory added tomorrow revives it.
Vendor and build trees (`.git`, `.venv`, `node_modules`, `build`, `dist`, …) are
not walked, and the walk stops at 20 000 files — both make the report quieter,
never louder.

## Invariants

- **Read-only with respect to the index.** No guard writes to the index it
  inspects. The firing record is the one deliberate write, it is not the index,
  and it goes to the project's own `.beadloom/` — a guard never creates a project
  root as a side effect of recording.
- **`skip` always carries a reason.** A guard that silently does not apply is
  indistinguishable from one that passed.
- **A `warn` always names what it did not check** (`not_covered` is never empty).
- **An exclusion carries `reason` and `until`.** One without either is a
  configuration error, because an unnamed, undated exclusion disables a gate
  permanently by accident. An `until:` that names a DATE is checked and reported
  once it passes; one that names an event is prose, and is reported as prose.
  Neither ever changes what the exclusion covers.
- **A guard name with no implementation is a configuration error**, not a no-op,
  so a typo in `flow.yml` cannot quietly switch a gate off.
- **A key the loader does not read is a configuration error** at either level of
  the block, for the same reason and measured: `option:` for `options:` cost
  `working-branch` its declared trunk and passed an edit made on it.
- **Unavailable evidence skips, never passes.** A probe that cannot answer
  returns `None`, and the guard reports why.
- **A probe's answer does not depend on the image it runs on** (BDL-061.37).
  Both probes run their child with `encoding="utf-8", errors="surrogateescape"`
  instead of `text=True`, which decodes with the ambient locale: on a container
  whose locale is not UTF-8, a branch name or a bead title carrying one non-ASCII
  byte either raised — and a `UnicodeDecodeError` is a `ValueError`, so it was
  caught by neither `OSError` nor `subprocess.SubprocessError` and reached the
  boundary as `error`/exit 2, blocking the edit for a reason that is not the real
  one — or came back as a name nobody had checked out. `surrogateescape` because
  it is the only one of the handlers that is injective: it round-trips to the
  bytes the tool holds, so no comparison a guard makes can be given a wrong
  answer by an undecodable byte, and a legal-but-not-UTF-8 name does not switch a
  guard off the way `strict` would. The probes' handlers are as wide as the
  sentence they hold (`Exception`, deliberately never `BaseException`); the
  reasons are in the `guard-probes` and `bd-seam` component docs.
- **A probe reads all of its evidence.** `bd list` paginates at 50 rows by
  default; the tracker probe lifts the limit and asks bd for the claimed beads
  rather than filtering its first page, because a guard reporting a violation of
  a condition that holds is the failure this primitive exists to remove.
- **An exclusion is matched against a resolved path** that is inside the
  accepted shape and inside the project root — never against a refused string
  and never against a target elsewhere on the machine.
- **No invocation ends without a verdict, and none that names a registered guard
  in a located project ends without a firing record.** A failure that leaves no
  record is invisible to the one report whose whole product is honesty about dead
  gates. Held by one boundary rather than case by case — see *One boundary per
  invocation* for the four exceptions, each reported on the result rather than
  inferred from its absence, and each in its own words rather than borrowing a
  neighbour's.
- **The record is the project's.** The root is discovered by walking up for
  `.beadloom/`, never taken from the working directory and never created: a
  firing written somewhere `--liveness` does not read is indistinguishable from
  no firing at all. `--project` states the root instead of searching for it, and
  must name a directory that carries the marker — a guard manufactures no root
  by any route.
- **Every result carries the witness that the recording step ran.** Exactly one
  of `recorded` / `not_recorded_because` is set on every result the boundary
  returns, so "did this path record?" is a fact about the returned object rather
  than an inference from a line that is not there.
- **Nothing raised inside the boundary leaves it, and nothing after it chooses
  the exit code.** The last-resort handler is `BaseException`, so an interrupt
  is a recorded `error` that blocks rather than an escape at the `warn` code;
  and the render step is wrapped, so a failure while printing cannot move the
  code the harness reads.
- **A guard that cannot answer says so and blocks.** "I could not tell" is a
  verdict (`error`), not an exception; it never borrows the `warn` code; and
  every code it can exit with, in the harness it is bound to, stops the edit.
  The second half was not true until BDL-061.33: the configuration and
  command-line class exited `3`, which that harness does not block on, so a
  `flow.yml` that would not parse switched every bound guard off. That class now
  exits the blocking code whenever `--hook` names a harness, and keeps `3` for a
  shell caller, where nothing is waiting on the answer. See *Verdict*.
- **One decision point.** The CLI, the hook adapter and (from S2) the Gate all
  call `evaluate_guard`, so their verdicts cannot diverge.
- **The surface is bounded by the harness, and the bound is stated.** Guards see
  the tool calls the adapter's matcher names and nothing else, and no report
  distinguishes an unguarded write from a compliant session — see *The
  enforcement surface*.

## Structure

| Module | Responsibility |
|---|---|
| `models.py` | the verdict and the exit-code contract |
| `contract.py` | what a check receives (request, probes) and returns (finding) |
| `config.py` | the `guards:` block of `flow.yml` — parsing and validation |
| `evaluation.py` | check outcome + strictness + exclusions → verdict |
| `invocation.py` | one invocation end to end: decide, then record or say why not |
| `project_root.py` | locating the project a guard answers about and records into |
| `paths.py` | the accepted shape of an edit path, and resolving it against the project root |
| `firing.py` | the append-only firing record |
| `liveness.py` | which guards are actually protecting something |
| `hook_payload.py` | the context vocabulary, and translating a harness hook event into it |
| `shell_targets.py` | what a shell command line says about itself: its program, and the files it is seen to write |
| `checks/` | the shipped guards, one module each |

Checks read the world exclusively through the ports in `contract.py`. The
concrete probes live in `services/guard_probes.py` because the `bd` seam is in
the services layer, which the application layer must not import.

`ClaimedBead` carries a third field beside `id` and `title`: `declaration`,
everything the bead says about itself, joined by the wave planner's own
`compose_declaration`. It was added for the Gate's ownership report (BDL-068 S6),
which asks what NODES a claim covers and cannot answer that from an id and a
title. No shipped guard reads it — `bead-claimed` deliberately still decides
nothing about whether the claimed bead's scope covers the path, which is the
`not_covered` clause it has carried since BDL-061 S1 — and the field is empty
when the adapter had nothing to compose, which reads as a bead that declares no
scope rather than one whose scope is everything.

## Related

- `docs/services/components/guard-probes/DOC.md` — the real `bd` / `git` probes
- `docs/domains/onboarding/components/guard-hooks/DOC.md` — the emitted adapter
- `docs/services/cli.md` — `beadloom guard`
