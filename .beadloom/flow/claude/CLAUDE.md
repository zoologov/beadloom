
---

## Project layer — Beadloom's own rules (`.beadloom/flow/claude/CLAUDE.md`)

Everything above is the shipped CORE plus the overlays `.beadloom/flow.yml`
selects. Everything below is true of **this repository only** and is never
distributed. Before BDL-061 S3 there was nowhere to put it, so it went into the
core and shipped verbatim — including a bead id and a claim about this repo's
branch protection that is false for an adopter (BDL-UX #177).

### Branch protection and the optional documentation writer

On 2026-12-16 the owner retired the self-hosted writer. Both repository pipelines
disable the job. The GitHub workflow uses a read-only token. PR #110 passed all
eight hosted checks, and GitHub confirmed the same eight required on `main`.
The required set is the Gate, Python 3.10 through 3.13, both locales and the site
build. The local tech-writer role still owns documentation in the development flow.

Before applying protection, compare the current rules and the final PR revision.
`setup-branch-protection` replaces the configured set. Preserve any app bindings
and repository-specific settings.

    gh api repos/:owner/:repo/branches/main/protection --jq '.required_status_checks'
    gh pr checks <pull-request-number> --required

### Concurrent waves share one working tree

Commit only your own files, by explicit path — never `git add -A`. Take the
landing lock as `bd merge-slot acquire --holder <bead-id>` before committing and
`bd merge-slot release --holder <bead-id>` after, and treat a non-zero exit as
*you do not hold it*. The lock orders the COMMITS; what keeps two agents out of
one file is the disjoint scopes `beadloom waves` derived, and every wave this
project ran before 2026-09-04 relied on the second while believing it held the
first (BDL-UX #194, #237). Verify in a clean room built by
`beadloom clean-room <bead-id> --carry <path>...`, which derives the room's path
from the bead and refuses a directory it did not create, and say so in those
words: "green in a clean room over N files" is a different claim from "green on
the tree" (BDL-UX #181).

In this repository the export step of a landing is the coordinator's. bd rewrites
`.beads/issues.jsonl` after every command, so a role agent releases the slot and
leaves the export out of its commit; the coordinator's commit that records the
wave lands the export, after every release of the wave and before any push. The
pre-push hook's `beadloom landing-check` refuses a push whose export still holds
the slot for a bead the push carries (BDL-UX #354).

### The README pair: Russian is the source, English follows it

`README.ru.md` is where positioning is decided and reviewed. `README.md` is
brought into line with it afterwards. This is the opposite of the flow documents
— PRD, RFC, CONTEXT, PLAN, ACTIVE, BRIEF are English, which is Beadloom's
default: this repository's `.beadloom/flow.yml` sets no `language:` tag — and
the two rules are about different files. Do not merge them.

**The Gate checks the correspondence, and it blocks.** The leg is `readme-pair`,
and the pair it reads is declared in `.beadloom/config.yml` under
`document_pairs:` as a `source:`/`follower:` entry. It compares the two files by
SHAPE rather than by text, because they are two languages, and its summary line
states the population it ran over — how many pairs it held and how many blocks
it compared — so a green is readable as a measurement rather than as silence.
A project that declares no pair gets a named skip instead of a pass.

The comparison itself is written once, in `src/beadloom/doc_sync/document_pairs.py`.
This paragraph does not restate it: a rule spelled out in prose beside its
implementation is the copy that cannot go red.

Why the leg exists: on 2026-09-10 a structural comparison found a paragraph
present in Russian and absent in English — the punch line of a section, which
the English file had folded into the paragraph above it. Both files read
correctly on their own, which is exactly why reading them does not find this
class. Until BDL-069 nothing enforced it and the check happened when someone
ran it; `beadloom-y8mi` held that gap and this leg closed it.
