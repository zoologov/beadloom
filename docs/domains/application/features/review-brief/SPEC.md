# Review Brief

Give a reviewer the assignment, specification and change. Withhold the requested
bead's comment text until the reviewer asks for it after a recorded verdict.

**Source:** `src/beadloom/application/review_brief/`

---

## Specification

### Purpose

A review that reads what the author said it did is not an independent check. In
hidden-profile tasks — where the facts needed for the right answer are split
across a group — groups scored **17-36% accuracy against ~100%** for a single
agent holding all the facts, because consensus silences dissenting evidence
(BDL-UX #155 C). The scaffolded review role told the reviewer, in its first step,
to read the bead comments before looking at anything, so the reviewer met the
author's framing before the code.

The BDL-061 epic supplied six of its own instances. Each was an honesty note that
understated what the code did, and each was caught by a reader who opened the
code instead of the note: a defect closed "for one spelling only", structural
pins that were spelling-deep, a `config-check` verifying nothing about a file's
body, an anti-vacuity guard blind to a per-kind hole, a population's third exit
found by planting a directory, and one clause of a stated guarantee that was a
constant tuple. In several the comment was accurate about what its bead set out
to do and simply silent about what it had missed, which is why reading it first
is a handicap rather than a help.

`beadloom review-brief <bead>` assembles what a reviewer sees.

### Before and after a verdict

The brief includes the bead's title and description. It lists comment authors and
dates so the reviewer can see what has been withheld. Measurements and opinions
can share a sentence, so the command withholds each comment's entire text.

After recording a verdict, use `beadloom review-brief BEAD --release` to read
measurements and deliberate deferrals. Each invocation checks only the requested
bead. A verdict already there allows another release. A verdict on a review bead
cannot release comments on a developer's or tester's bead, or vice versa.
The ordinary brief always omits comment text.

### What the brief carries

| Part | Source | Why it is not the author's account |
|---|---|---|
| Assignment | the bead's title and description | what the bead was asked to do, written before the work |
| Declared scope | the `refs:` token, read from anywhere in the bead | a machine token, not prose |
| Specification | the graph's documents for those nodes | authored against the design, held to the code by `sync-check` |
| Scenarios | the acceptance suite's `@bead:` tags | executable; it either runs or it does not |
| Change | `git diff <base>...HEAD`, the working tree, and the untracked files | measured from the repository |
| Withheld | a count, a reason, a release condition, a defeat notice | the account itself is not printed; carried on the brief and read by `--release`, while the before half prints the reachability statement instead |
| Reachability | four channels, each inspected or named as uninspectable | what the reviewer can reach, which is a different question from what this command holds |

The `refs:` token is read from the title, the description, the design field and
the `notes` field, because this epic's own beads declare their scope in `notes`
as often as in the description. The **assignment** is composed from the title and
the description alone, because `notes` is also where a dev appends progress. One
string is scanned for a token; the other is handed to a reader.

The scope is resolved by `waves.scope.resolve_scope`, the one parser of that
grammar. A second reader of the same declaration is the two-sources-of-truth
defect this epic met three times (BDL-UX #171, #177, #179).

### Absence is never silence

A withheld input is reported with its count, and the count names the bead it was
taken over. `6 withheld` says there is an account on THIS bead and that it is
deliberately later; `0 withheld` says this bead carries none, and says nothing
about the beads that made the change. It used to say that a reviewer seeing `0
withheld` learns the author wrote nothing, which was measured false by 31,544
characters on this feature's own S2 review — the brief was for a review bead, and
the account sat on the two beads that made the change (BDL-068 S2 review, Major
1(a)). The same rule makes a suppressed lint crossing and an excused document
printable rather than implicit.

A change nobody could measure — no repository, no git, a base ref that does not
resolve — comes back as `change_measured: false` with a finding, never as an
empty change set. "Nothing changed" and "nobody looked" reaching a reviewer as
the same brief is the silent false-green the command exists to remove.

A changed file owned by a node the bead never declared is named as outside the
declared scope. A changed file no node owns — a test, a document, a workflow — is
reported as unowned and is **not** a finding: conflating the two would file a
finding against every changed test file and drown the one that matters.

Ownership is answered from the nodes' declared sources, not from the file index,
because a file added by the change under review is not in the index yet.

The change is three git questions, not one. `git diff` never lists an untracked
path, so a brief built from diffs alone showed a reviewer every file the change
touched and none of the files it added — the half of a change most worth reading.
Ignored files stay out: git does not track them, so git has no opinion about
them, and inventing one would put an index and a build directory in front of a
reviewer as work.

### What is reachable, per channel

`0 withheld` is true of bead comments and is read as a statement about the
reviewer's knowledge. It is not one. Three defeats of the withholding were
measured, and every one of them was known only because a reviewer declared it
unprompted:

| Finding | The channel that defeated it |
|---|---|
| BDL-UX #212 | `ACTIVE.md`, which the launch prompt named because the playbook says a role subagent gets `CONTEXT.md` and `ACTIVE.md` |
| BDL-UX #219 | the commit bodies of the reviewed range, which the review protocol itself sends the reviewer to |
| BDL-UX #204 | the launch prompt, which this command cannot see at all |

So the report states what is REACHABLE rather than what was withheld, over four
channels:

| Channel | Inspected from | When it cannot be inspected |
|---|---|---|
| bead comments | the tracker's answer for THIS bead, named in the statement — the beads that made the change are neither read nor counted (widening it is BDL-UX #229) | never; a tracker that will not answer is exit `2` |
| the work item's documents | the folder the branch's work item names | no project root, no branch, a branch naming no work item in the planning corpus, or a `flow.yml` that will not parse |
| the commit bodies of the reviewed range | `git log <base>..HEAD` | git gave no answer |
| the launch prompt | nothing | always — nothing in this process can observe one |

**A channel is DERIVED, never listed.** The document names come from the composed
prompts themselves: every role in `ROLE_NAMES` (itself derived from the shipped
CORE fragments) and every command fragment the package ships, composed for this
project's `flow.yml` and **including its project layer**, then matched by shape —
an upper-case name ending in `.md`. A team that names `DECISIONS.md` in
`.beadloom/flow/roles/review.md` moves this report by that act and by no other. A
hand-written list would satisfy every report test and go stale the first time a
role file gained a document.

The folder those documents live in comes from `work_item_of_branch`, whose
population is the project's own planning corpus rather than this repository's
convention, and the commit range comes from the review's own base ref.

**A channel that was inspected and found empty never reads like one nobody could
inspect.** `NOT INSPECTED — <reason>` and `0 item(s)` are different sentences, the
same rule `beadloom impact` follows for a `Population` it could not resolve.

**The report raises detectability and closes nothing.** The review protocol sends
the reviewer to the diff and the commit bodies come with it — the better the
commit message, the more completely the withholding is defeated. What the report
buys is that a reviewer knows what to declare.

**A commit body is counted, never quoted.** The channel carries each commit's
subject and the number of non-empty body lines, so a report about a leak is not
itself one.

### The channels the report does not name

Four channels is what the report states, not what exists. Two more are measured
and filed, and a reader who takes the four for the whole list has the same wrong
picture `0 withheld` used to give.

**The tracker export inside the reviewed diff** (BDL-UX #229). Where a project
commits its tracker, the diff under review carries the author's comments as data.
Measured on this feature's own S2 review: `git diff main...HEAD -- .beads/issues.jsonl`
added 16 record lines carrying 30 author comments and 81,270 characters of comment
text. The brief's own change inventory lists that file and prints
`read it: git diff <base>...HEAD -- <path>` beneath it, so the report sends the
reviewer to a channel it does not count — BDL-UX #219's mechanism one step further
along, where the report names the commit bodies its protocol sends the reviewer to
and not the export it sends the reviewer to in the same breath. The population is
derivable exactly as the commit range is, from the change inventory the brief
already holds, and counting comment records in the added lines needs no comment
text. Behind it sit the slice's sibling beads, reachable through `waves`. Neither
widening was taken here.

**A branch whose name carries a suffix after the work-item key** (BDL-UX #230).
Measured on this feature's own development branch: the documents channel read
`NOT INSPECTED — the branch 'features/BDL-068-S2S3' names no work item among the
project's planning documents` while the reviewer was reading `RFC.md` and
`CONTEXT.md` out of exactly that folder, which is step 4 of the review protocol.
The report failed to name a channel the reviewer had reached, and it is the
channel BDL-UX #212 is about. The brief contradicts itself inside one page there:
its change inventory lists `.claude/development/docs/features/BDL-068/ACTIVE.md`.

### Exit codes

| Code | Brief | `--release` |
|---|---|---|
| `0` | Assembled without findings | Comments released without identity or ordering findings |
| `1` | Missing or ambiguous scope, unknown ref, unmeasured change, out-of-scope change or no bound scenario | Comments released with a finding about identity, assignments or verdict order |
| `2` | Missing index or failed tracker read | Failed tracker read, invalid response shape or mismatched bead ID |
| `3` | Unused | No recognised verdict on the requested bead. Comments stay withheld. |

**Exit 0 can accompany `REVIEW ISSUES`.** The report cannot authenticate the reviewer,
verify the candidate SHA or approve integration. The managed workflow requires
separate evidence for those decisions.

### How a verdict is recognised

The first non-blank line of a comment must open with `REVIEW PASSED:`,
`REVIEW ISSUES:` or `REVIEW FINDINGS:`, including the colon. The parser ignores
case and strips leading spaces, tabs and the characters `#*->` from each line
before skipping empty lines. It ignores a marker below a checkpoint heading.
`REVIEW ISSUES are still open` lacks the colon and keeps the text withheld.

The CLI checks the requested ID against the bead and each comment's `issue_id`.
Each comment must contain a text string. A foreign or malformed comment aborts
the read with exit `2`. With no recognised marker, the CLI reports the count and
the known assignee in JSON, releases nothing and skips contributor lookups.

### Who recorded the verdict

The command checks **every** verdict author against the current tracker records.
Names are compared after trimming surrounding whitespace and folding case.
Missing authors or assignees produce a finding. A later pass cannot erase a
finding from an earlier round.

- **Ordinary work**, including older tasks without a role, treats the assignee
  as the author. A verdict by the same account produces a finding.
- **Dedicated review** treats the assignee as the expected reviewer. Each verdict
  author must match that assignee and differ from every developer and tester
  whose work the assignment covers.

A standalone `role: review` line in the description or a `beadloom_role` value
of `review` in the metadata object identifies a dedicated review. Description
roles ignore case and surrounding whitespace. Structured roles use exact names.
The title, notes, assignee and mentions in prose cannot select the review role.
Conflicting, empty or unknown declarations and malformed metadata yield a finding
instead of falling back to the ordinary comparison.

### Which assignments count

Starting at the review, `resolve_reviewed_work` follows all explicit `blocks`
dependencies to developers, either directly or through one test assignment.
It reads each distinct contributor once, stops at developers and checks their
listed edges for cycles within the observed graph. It never searches for
reviews that depend on the requested bead. It reads linked assignments
without requesting their comments.

The resolver checks expanded dependencies against fetched records. It rejects
missing, repeated or unexpected rows, incomplete blocker counts, ambiguous links,
cycles, missing contributors, conflicting roles or assignees and invalid paths.
An unresolved set produces a finding and no partial contributor list. Failure
to read the tracker or decode its response aborts the command instead.

Older records can omit metadata. When present, the following bindings apply
across the review and its contributors, including expanded assignment snapshots.

| Binding | Rule |
|---|---|
| `beadloom_format` | The supported version is the string `"1"`. |
| `beadloom_role` | Use a supported role name. It must agree with any description role on that assignment. |
| `beadloom_project`, `beadloom_item`, `beadloom_operation` | Each supplied value must agree across the paths. Formal `epic:` and `feature:` lines in the title, description, design or notes must agree on the same item, even on older records. |
| `beadloom_assignment` | Each task and assignment ID must identify one another consistently. Shared paths can reach the same task again. |

Metadata identifiers start with an ASCII letter or digit. Remaining characters
may also include underscores, hyphens and dots. Item keys exclude dots.

### Which verdict ended withholding and which came last

One recognised verdict fills both positions, even without a timestamp. For
multiple verdicts the command compares timezone-aware ISO timestamps as instants.
It never breaks a tie with the comment ID or the order returned by the tracker.

| Times for three verdicts, in UTC | First | Latest | Ordering finding |
|---|---|---|---|
| 09:00, 10:00, 11:00 | 09:00 | 11:00 | No |
| 09:00, 09:00, 11:00 | Unknown | 11:00 | Yes |
| 09:00, 11:00, 11:00 | 09:00 | Unknown | Yes |
| 09:00, 09:00, 09:00 | Unknown | Unknown | Yes |
| 09:00, missing or invalid, 11:00 | Unknown | Unknown | Yes |

A tie between intermediate verdicts leaves both unique endpoints visible and
still produces a finding. A missing timezone also prevents ordering. An unknown
endpoint appears as `UNKNOWN` in text, with a null marker and empty author, time
and comment ID in JSON. Released comments retain the tracker's original order.

### Honest limits

**The reachability report is a statement, not a check.** No channel makes a
finding and no exit code moved: the launch prompt can never be inspected, so
treating an uninspected channel as a finding would put every brief on exit `1`
and the code would stop meaning anything.

**The report cannot see whether a reachable channel was read.** It says
`ACTIVE.md` is in the folder and that the composed role prompts send a reviewer
there. Whether that reviewer opened it is observable only by the reviewer, which
is why the duty to declare stays where the observation is.

**A branch whose name is not exactly the work item's key inspects no documents.**
`work_item_of_branch` matches a `/`-separated segment against the planning
corpus, so `features/BDL-068` names the work item and `features/BDL-068-S2S3`
names none. The channel states that rather than reporting an empty folder, and
the rule is not restated here: a second reader of the branch-to-work-item
convention is the two-sources-of-truth defect this epic exists to remove, so the
convention is fixed in one place or not at all. That one place is
`application/declared_scope.py`, and BDL-UX #230 is the filing — the suffixed
shape is the ordinary one, so the limit is a real blind spot rather than a
notational choice.

**This withholds an input; it does not lock a door.** A reviewer with a shell can
run `bd comments` directly, and a coordinator can paste the author's summary into
the launch prompt — which is what happened throughout this epic's own S5 wave,
deliberately, to save cycles. What the command changes is the **default**: the
cheap path is the independent one, the withholding is counted and visible, and
the brief carries a notice telling the reviewer to report the paste in its
verdict, because the reviewer is the only party that can observe it.

**A `git` that answers slowly enough to hit the 30-second timeout is reported as
unmeasured**, the same as an absent one. That is deliberate — the brief says
nobody looked rather than guessing — and it means a very large repository can
report unmeasured for a reason that is not a defect.

**The scenarios are matched by tag, not verified to assert anything.** A scenario
that binds to the bead and asserts nothing appears in the brief as specification.
Judging that is the reviewer's work, and `scenario-coverage` reports the binding,
not the content. `N bound scenario(s)` is therefore a count the reviewer must
still open.

**The change is measured over the branch, not over the bead.**
`git diff <base>...HEAD` plus the working tree plus the untracked files is
everything the whole branch did, and no per-bead attribution exists in the
commits. On a branch carrying five beads all five briefs report the same files,
so the `changed-outside-scope` finding names its window
(`measured over the branch since <ref>`) instead of claiming an attribution it
cannot make.
`--since <the sibling's landing point>` narrows the window when a caller knows
one.

**The withholding models the author's comments and the coordinator's paste of
them; it does not model the coordinator's own observations.** A launch prompt
carrying a directed hint is not a pasted summary and nothing counts it, yet it
converges a reviewer the same way — two findings of this feature's own first
review came from one. The duty the brief places on the reviewer therefore covers
anything in the prompt the reviewer did not derive itself.

**"Description-against-comment is structural" holds for a bead written before the
work.** It does not hold for a fix bead, whose description *is* the previous
review handed over as the assignment. That is correct — it is the assignment —
and it also means a fix bead's reviewer is converged on the previous reviewer's
framing by design. The mechanism cannot separate those two and does not claim to.

**The findings go to stderr while the brief goes to stdout.** A reviewer piping
the brief to a file keeps the body and loses the findings. Every other command
here does the same, and on this one the findings are the part a reviewer is least
able to re-derive.

## Modules

| Module | Responsibility |
|---|---|
| `models.py` | Defines `ReviewBrief`, `AuthorNote`, `WithheldNotes`, `ChangedFile`, `SpecDocument`, `BoundScenario`, `ReviewedAssignment`, `ReviewedWork`, `ReleaseOutcome`, `Channel`, `Reachability`, `Commit` and the finding names. |
| `assembly.py` | Builds the brief from the graph, change inventory and scenario suite. |
| `assignments.py` | Resolves the developer and tester assignments for a dedicated review and checks their bindings. |
| `release.py` | Recognises verdicts, checks authors and determines the first and latest verdicts. |
| `reachability.py` | Describes each channel and names any it could not inspect. |

## Public API

The `beadloom.application.review_brief` package exports the following functions.

- `assemble_brief(...)` returns a `ReviewBrief` with a `Reachability` report.
- `verdict_recorded(notes)` returns the first matching marker in **input order**
  or `None`. Use it to decide whether to look up assignments.
- `resolve_reviewed_work(bead, lookup)` returns `None` for ordinary work.
  Otherwise it returns `ReviewedWork` with a tuple of `ReviewedAssignment`
  records or a finding. The lookup takes a tuple of linked IDs.
- `release_notes(notes, *, bead_author="", reviewed_work=None)` accepts
  `AuthorNote(text, author, created, comment_id)` records. Pass the requested
  bead's assignee as `bead_author` and the resolver's result as `reviewed_work`.
  The `ReleaseOutcome` carries the released notes or a refusal, the assignee,
  reviewed work, both verdicts and any `independence_note`.
- `reachability_of(...)` reports four channels. `prompts_naming_documents(...)`
  maps document names to prompts or returns `None` for an unreadable flow config.

`assemble_brief` takes the author's notes, the change inventory, the scenario
suite and the commit range as **data**, so the decision runs without `bd`,
without git and without a repository, and so the application layer never reaches
up into `services`. `commits` follows the change inventory's convention: `None`
is *git gave no answer* and an empty sequence is *the range holds no commits*.

`reachability.py` reaches sideways into `onboarding` to compose the prompts and
into `declared_scope` to find the work item, the same join
`work_item_routing.py` makes for `/task-init`: the composed prompts live in
`onboarding`, the planning corpus is read in `application`, and neither domain
may import the other.

## Tests

- `tests/unit/application/review_brief/test_reviewer_identity.py` checks the
  assignment graph, legacy records, bindings, identity comparisons and ordering.
- `tests/integration/application/review_brief/test_release.py` exercises linked
  assignments and comment isolation on a temporary tracker.
- `tests/test_cli_review_brief.py` checks terminal and JSON output and exit codes.
- `tests/acceptance/application/review-brief/review_brief.feature` covers an
  assigned reviewer recording issues before accepting a correction.

## Related

- [CLI examples and JSON fields](../../../../services/cli.md#beadloom-review-brief)
- `wave-plan` — decides which beads may run at once.
- `cli-commands` — reads tracker and Git data and renders the report.
