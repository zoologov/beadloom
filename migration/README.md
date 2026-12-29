# Offline workflow conversion

This kit ships in the Beadloom source distribution (`.tar.gz`). Verify the
archive against the approved release digest, unpack it in a private directory
and change into the directory containing `pyproject.toml` and `migration/`.
Use an interpreter with the matching Beadloom version and its dependencies.
Installing either distribution leaves the kit outside the installed package.
Run the preview from this unpacked directory against a separate, isolated copy.

```bash
python -m migration preview --source /private/project-copy --recipe /private/decisions.json
```

Exit 0 means the supplied inventory has no reported conflict. Exit 1 lists
blockers. Exit 2 means the input could not be read safely. A successful
preview cannot authorise writes. The report lists paths, hashes, dispositions
and gaps. Keep reports private. The preview intentionally traverses the
entire supplied directory including Git and ignored files. Do not run it
over a parent directory shared with other repositories.

## Reviewed inputs

The recipe names the original release's project and authority epoch, the
old development root, the one destination root and approved outcomes. The
default destination is `development`. A project with a neutral root may
keep it. Choose a single visible directory name. The same literal path
rules apply to the generated work root and the document readers. Names
such as `plan+docs` and `R&D` are valid. Glob characters `*?[]` block
the preview. If the declared log and ledger already use `Issues.md` and
`Issues/`, conversion archives the source log and incorporates each
reservation into its numbered record. The resulting `issue_log` always
points to the new index and its collection. Keep private notes and
subdirectories outside `Issues/`. The preview reports conflicting paths
and staging checks that the directory contains exactly the numbered
records in the project book. The JSON form below illustrates one source
with two lines.

```json
{
  "project": "shop",
  "old_epoch": "before",
  "old_home": ".claude/development",
  "home": "development",
  "outcomes": [{"id":"orders","title":"Accurate totals","priority":"P0","decision":"owner-1"}],
  "rules": [{
    "path":".claude/CLAUDE.md", "start":1, "end":2,
    "group":"M01", "destination":"work.claim", "owner":"shop-owner",
    "verification":"review-32"
  }],
  "rewrite": ["README.md"]
}
```

Classify every non-closed row. Bind active work through verified Items in
the operator API. The file-only CLI cannot provide these Items, so it
reports `unbound_open_task` when the export includes active work. A demo
without an export reports `tracker_export: false`. A switch needs the export.

For inactive work, the optional `backlog` array contains pairs of task ID
and `migration.storage.fingerprint(row)` for the entire parsed export row.
Use `migration.assignments.read_rows` to reject duplicate IDs and JSON keys.
Review each row before recording its digest. Only unassigned open or deferred
rows without a start marker, managed metadata, holder or waiters qualify.
Keep their status, dependencies and history. They receive no Item, lease or
journal entry. A future start requires a separately approved binding and
verification. A change to any field requires a new review.

For exceptional records use `holds` with an object per row. Each needs
`task`, `digest` (the same full-row fingerprint), `kind` and an external
`decision` reference. Choose `epic` for an explicitly paused umbrella
record, `returned` for a previously started task released to the open
backlog or `queue` for an unoccupied merge slot with its original waiters.
Supply `Operator.check_hold` to verify the owner's decision against the
exact row and kind. It must return true for each hold. A hold preserves
the record, including its claim and history, in the tracker. The private
state records the hold. It creates no Item, lease or dispatch permission.
Require an approved new binding to resume. Never turn a slot into work.

### Embedded Beads

Pin the canonical UUID in `Recipe.tracker_project_id` from an independently
verified native recovery. Require an embedded database, a matching
`metadata.json`, no redirect and no external remotes or backup destinations
in the prepared database. Inventory and preserve the original targets
separately. Never run maintenance on the original project to prepare a copy.

For a legacy store without a UUID, fence writers and preserve the native
files and history. On an isolated copy with private local backup paths,
use Beads to make a native backup. Restore into an empty repository with
`bd init --database NAME -p PREFIX --remote file:///absolute/backup`,
`--skip-agents --skip-hooks --non-interactive --sandbox`. Verify the
original name and prefix first. Record the UUID Beads adopts or creates.
If it created one with owner approval, make a second native backup from
that installation. Restore the second backup independently and require
the same UUID. Repeating the original import can mint another UUID.
Compare exports, history, claims, dependencies, comments and readiness.
Keep the original event log, private settings and Git state separately.

Use `functools.partial(migration.native_export, tracker_project_id=uuid)`
for `Operator.live` with this backend. Use private temporary storage
outside any Git checkout and clear inherited tracker overrides. The helper
copies and verifies the native database before invoking Beads. Even a
read-only export can update local files and the Git index. The physical
identity in a work journal is specific to one database location. The kit
verifies the source binding, imports the candidate's actual binding and
rejects a replaced store on retry. Never put the logical UUID into an
Item's physical binding.

Use `retain` only for reviewed fixtures or historical text in `tests/` or
`docs/`. Each entry is an array of the exact relative path, SHA-256 of
its bytes and a non-empty reason. Inspect the entire file, including paths
built from separate strings. For mixed files prepare edits to the live
references on the copy first, then pin the reviewed bytes. Compare relative
links and run the project's own checks against the proposed destinations.

For a moved roadmap, include its original file name in `rewrite` when it
contains a reference to the old root. The converter updates the strategy
before adding the managed sections. It recognises complete root prefixes
and relative paths that lead back to the project root. A neighbouring
directory named `nodev` stays unchanged when `dev` moves. Markdown inline
links and reference definitions use URL escaping for new path components,
including spaces, percent signs and number signs. Configuration paths
keep their literal names. External destinations such as HTTPS and `mailto:`
links keep their parameters and fragments. A local link following one of
them is checked separately, even without a space.
A link to a declared reservation such as `dev/Feedback/0002.md` moves to
`development/Issues/0002.md`. The numbered record includes the original claim.
In a roadmap listed in `rewrite`, local links to `Feedback.md` and
`archive/Feedback-closed.md` follow the historical files to
`archive/Issues-source.md` and `archive/Issues-history.md`. Links in
nested documents retain the relative path back to the planning root.
When keeping the same planning root, review references to renamed issue
files in the same consumers. A link to an unchanged file can stay in place.
In a roadmap moving from `.claude/development` to `development`, a separate
link to `../../Feedback/0002.md` becomes `../Feedback/0002.md`. It still
points to the independent file at the project root.

For an open or reopened issue, include the original log or reservation in
`rewrite` if its relative Markdown links need to move. The converter resolves
each target from the file containing the link before combining the issue and
its reservation in `Issues/<number>.md`. A missing target or an unreviewed
change blocks the preview. If an active issue uses a reference definition
outside its own entry, `shared_issue_reference` blocks the preview. Resolve the
reference within the entry on the reviewed copy before repeating the preview.
The converter checks the combined entry against both rewritten sources.
If combining them adds, removes or redirects a link, `changed_issue_links`
blocks the preview. Use distinct reference labels for distinct targets.
The archived log keeps its original bytes.

Check other forms of relative links on the staged copy. Moved regular files retain their
read, write and execute permissions. Special privilege bits are never
propagated to a new file. Retiring the only `tools` setting leaves a
valid empty YAML mapping.

The configuration rewrite updates scalar keys and values before installing
the canonical issue binding. It quotes each translated path as a string,
preserves adjacent comments and rejects collisions between keys. If a
literal or folded YAML block needs a link change, the new quoted value
retains its decoded line breaks. A comment on the block marker requires
manual review before staging (`review_block_configuration`).

Cover each recorded file with contiguous, non-overlapping ranges. A source
reference is not evidence that its replacement works. The operator must
validate the mapping and its evidence. A failed rule check names the
source path and group. Map a historical export example to
`federation.export` to generate the new guidance from the installed
exporter's schema constant. A manifest hash mismatch, unknown
adapter, missing source or ambiguous mixed hook blocks the operation.
The preview also checks the project guidance and active command, role and
template additions for conflicting instructions, even without replacements.
Only explicitly reviewed references may change. The kit preserves unrelated
settings, original logs, dated dispositions and the raw source in recovery
storage. For history explicitly listed as retired but present only in a dated
summary, `supplements` contains arrays of number, first line, last line and
SHA-256 of those exact archive lines, including line endings. A mere mention
does not create an allocation. Hash the original bytes before any newline
conversion, including both bytes of a CRLF ending. Headings inside fenced
code samples are text and cannot close a record or set the next status.

The importer reads level-two headings on numbered entries. It recognises
`Open`, `Unclosed`, `Reopened`, `Closed`, `Excluded`, `Deferred` and
`Retired`, with an optional `Issues` suffix. `Unclosed` and `Improvements`
mean open. Historical closed and retired number lists and dated release
groups in the closed archive retain their original meaning. Entries without
a section default to open in the log and closed in the archive. Resolve
unknown section names and conflicting disposition markers before conversion.
The level-two `Retired numbers` index is case-insensitive. It ends at the
next heading of the same or higher level. Resolve duplicate or ambiguous
indexes before retrying. Each listed number needs historical evidence.

When a number appears in both files, the dispositions must agree and the
record must have left the open list. Identical descriptions and a title
with its matching full report are safe to combine. The legacy `Closed
numbers that must stay written` section can also contain one-line
struck-through summaries marked `**CLOSED**`. If the enclosed title
differs from the full report, the operator must compare both originals
and record the exact association in the external recipe. Neither prose
nor a shared task, pull request or date proves that the reports match.

Use `issue_pairs` only for these confirmed one-line closed pointers. Each
entry is an array containing the positive integer issue number, the
lowercase SHA-256 of the index entry and the lowercase SHA-256 of the
archive entry. Hash the original UTF-8 bytes from the numbered line to
the next entry or heading (exclusive), including the entry's trailing
blank lines and original line endings. The source files and recipe are
also bound to the preview. Comparing descriptions treats LF, CRLF and CR
as line breaks. Hashes and archived files retain the original bytes.

A conflict between the main log and the archive blocks conversion. Repeated
numbers in `issue_pairs`, changed source bytes and unused associations also
block the switch. There is a separate legacy rule inside the archive:
a closed and an excluded entry sharing the first 64 characters of their
titles after stripping surrounding tildes are retained together as excluded.
Review these cases against both original sections before switching.

## Rehearsal and publication

Use the Python API from a privileged maintenance process. No client command
can trigger publication. The matching Git revision contains a disposable
example in `tests/support/work_migration.py`. The source archive omits the
test suite. The fixture providers are unsuitable as evidence for deployment.

1. Supply separate, non-overlapping absolute paths for a frozen repository,
   the external recovery inputs and a new private vault. Include the old
   installation, its verified release manifest in `release.txt`, protection
   settings, secret references, external journals, isolated changes and
   evidence in the recovery inputs. Keep secrets out of the recipe.
2. Build a `Recipe` that also contains the independently reconstructed,
   approved `Item` for each active work item. Verify scope, dependencies,
   checkpoint, actual owners and all original document digests. The preview
   requires the complete approved route, either BRIEF alone or PRD, RFC,
   CONTEXT and PLAN together. Staging reads the converted documents with
   the worker's scope checks before calling the tracker adapter. A differing
   ACTIVE image needs an explicit `active_preimages` digest. The writer keeps
   that original under `archive/work`. Account for inactive rows as described above.
   Resolve outstanding transfers first. If a maintainer withdrew an offer
   and the sender's workspace remains retired, finish the hand-off under
   the original authority before conversion.
3. Provide an `Operator`. Its fence must stop every previous writer, including
   linked clones and outstanding leases, for the entire operation. Its live
   reader must obtain a complete independent tracker export without changing
   the source. Its restore verifier must test the original release and compare
   restored state. Its approval, rule evidence and control callbacks must use
   trusted inputs outside the proposed checkout. Supply a staged-only tracker
   adapter to restore missing metadata or reopen assignments. On unfinished
   work, a prior finish or review decision requires fresh evidence under the
   new authority. The adapter reopens those assignments with the original
   IDs. The journal keeps the prior decisions, findings and checkpoint notes.
   Ongoing assignments retain their owners and receive new leases. The kit
   checks the original graph and verifies the exact staged export before
   binding it to the new journal.
4. Call `run = Switch(source, private, vault, recipe, operator)`. Review
   `run.preview().report()` and submit the approved digest to
   `run.apply(digest)`. The digest also binds the external recovery inputs.
   The source is never edited. A verified backup and independent restore
   precede staging. Only the final active epoch may open the new journal.
5. The trusted launcher must use only the installation returned by
   `run.active()`. Keep access closed while that result is absent. After an
   interruption, retry the same digest. Before calling the tracker adapter,
   the kit records the expected rows and the unchanged files by digest in
   the private vault. If the reply is lost, the live tracker and export must
   both match the original rows for a retry or the approved rows for the kit
   to continue without another write. The operator can resume an interrupted
   journal import before or after its publication record commits. The kit
   creates a new authority privately in the same vault and renames it into
   place after initialization. An interruption before that rename permits a
   fresh attempt in the same vault. The retry checks the ordered payloads
   and receipts. A pre-existing incomplete authority, a partial copy or
   conflicting bytes require reconciliation. Do not delete the vault or
   adopt a second one.
6. For recovery, fence all writers first. `run.restore()` closes publication
   before restoring the original repository and private material into a
   separate directory. It leaves the later candidate and journal intact.
   Reconcile newer work and remote changes before allowing a single original
   installation to run. No remote state is restored automatically.

If the original volumes are lost after a verified backup, use the
surviving private vault and the original absolute input paths with the
same `run.restore()` call. Keep the writers fenced. Do not recreate the
missing directories. Existing path components must remain physical and
the locations must still be separate. This path verifies the recorded
manifest and both backup trees before copying into `vault/restored/`.
Check the release and tracker on that restored copy. Leave conflicting
files untouched for reconciliation. Preview and conversion still need
both original directories. The vault alone cannot restore remote services
or supply the operator's independent evidence.

This implementation refuses unsupported external Git state, symlinks,
non-regular files and unknown ownership. Supply a self-contained recovery
copy and verify all external material separately before any live cutover.
It does not stop remote writers, choose an issuer or grant itself credentials.
